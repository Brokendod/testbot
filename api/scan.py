"""
Polymarket Arbitrage Scanner - Vercel Serverless Function
"""

from http.server import BaseHTTPRequestHandler
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from typing import Optional

GAMMA_API_URL = "https://gamma-api.polymarket.com"

class ArbitrageScanner:
    def __init__(self, min_profit: float = 0.3):
        self.min_profit = min_profit
    
    def fetch_json(self, url: str) -> list:
        """Fetch JSON from URL"""
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json"
            })
            with urllib.request.urlopen(req, timeout=10) as response:
                return json.loads(response.read().decode())
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return []
    
    def fetch_events(self, limit: int = 200) -> list:
        """Fetch events from Gamma API"""
        url = f"{GAMMA_API_URL}/events?limit={limit}&active=true&closed=false"
        return self.fetch_json(url)
    
    def fetch_markets(self, limit: int = 200) -> list:
        """Fetch markets from Gamma API"""
        url = f"{GAMMA_API_URL}/markets?limit={limit}&active=true&closed=false"
        return self.fetch_json(url)
    
    def parse_outcome_prices(self, market: dict) -> tuple:
        """Parse outcome prices from market"""
        try:
            outcome_prices = market.get('outcomePrices', '[]')
            if isinstance(outcome_prices, str):
                prices = json.loads(outcome_prices)
            else:
                prices = outcome_prices
            
            if len(prices) >= 2:
                yes_price = float(prices[0]) if prices[0] else 0
                no_price = float(prices[1]) if prices[1] else 0
                return yes_price, no_price
        except:
            pass
        return 0, 0
    
    def parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse date string"""
        if not date_str:
            return None
        
        for fmt in ["%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"]:
            try:
                return datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
            except:
                continue
        return None
    
    def days_until(self, end_date: Optional[datetime]) -> Optional[float]:
        """Calculate days until resolution"""
        if not end_date:
            return None
        now = datetime.now(timezone.utc)
        delta = end_date - now
        return max(0, delta.total_seconds() / 86400)
    
    def calculate_annualized(self, profit_pct: float, days: Optional[float]) -> Optional[float]:
        """Calculate annualized return"""
        if days is None or days <= 0:
            return None
        try:
            return min(((1 + profit_pct/100) ** (365/days) - 1) * 100, 9999)
        except:
            return None
    
    def analyze_events(self, events: list) -> list:
        """Analyze multi-outcome events for arbitrage"""
        opportunities = []
        
        for event in events:
            markets = event.get('markets', [])
            active_markets = [m for m in markets if m.get('active') and not m.get('closed')]
            
            if len(active_markets) < 2:
                continue
            
            total_yes = 0
            market_details = []
            total_volume = 0
            
            for market in active_markets:
                yes_price, no_price = self.parse_outcome_prices(market)
                
                if yes_price == 0:
                    yes_price = float(market.get('bestAsk', 0) or market.get('lastTradePrice', 0) or 0)
                if no_price == 0:
                    no_price = 1 - yes_price if yes_price > 0 else 0
                
                total_yes += yes_price
                total_volume += float(market.get('volume', 0) or 0)
                
                market_details.append({
                    'question': market.get('question', 'N/A')[:60],
                    'yes_price': round(yes_price, 4),
                    'no_price': round(no_price, 4)
                })
            
            # Arbitrage if sum(Yes) < 1.00
            if 0 < total_yes < 0.995:
                profit_pct = (1 - total_yes) * 100
                
                if profit_pct >= self.min_profit:
                    end_date = self.parse_date(event.get('endDate') or event.get('endDateIso'))
                    days = self.days_until(end_date)
                    slug = event.get('slug', event.get('id', ''))
                    
                    opportunities.append({
                        'id': event.get('id', ''),
                        'title': event.get('title', 'N/A')[:80],
                        'slug': slug,
                        'url': f"https://polymarket.com/event/{slug}",
                        'type': 'multi-yes',
                        'num_options': len(active_markets),
                        'total_yes': round(total_yes, 4),
                        'profit_pct': round(profit_pct, 2),
                        'end_date': end_date.isoformat() if end_date else None,
                        'days_until': round(days, 1) if days else None,
                        'annualized': round(self.calculate_annualized(profit_pct, days), 0) if days else None,
                        'volume': round(total_volume, 0),
                        'markets': market_details
                    })
        
        return opportunities
    
    def analyze_binary_markets(self, markets: list) -> list:
        """Analyze binary markets for arbitrage"""
        opportunities = []
        
        for market in markets:
            if market.get('closed') or not market.get('active'):
                continue
            
            yes_price, no_price = self.parse_outcome_prices(market)
            
            if yes_price == 0:
                yes_price = float(market.get('bestAsk', 0) or market.get('lastTradePrice', 0) or 0)
            if no_price == 0:
                no_price = 1 - yes_price if yes_price > 0 else 0
            
            total = yes_price + no_price
            
            if 0 < total < 0.995:
                profit_pct = (1 - total) * 100
                
                if profit_pct >= self.min_profit:
                    end_date = self.parse_date(market.get('endDate') or market.get('endDateIso'))
                    days = self.days_until(end_date)
                    slug = market.get('slug', market.get('conditionId', ''))
                    
                    opportunities.append({
                        'id': market.get('id', ''),
                        'title': market.get('question', 'N/A')[:80],
                        'slug': slug,
                        'url': f"https://polymarket.com/event/{slug}",
                        'type': 'binary',
                        'num_options': 2,
                        'total_yes': round(yes_price, 4),
                        'total_no': round(no_price, 4),
                        'profit_pct': round(profit_pct, 2),
                        'end_date': end_date.isoformat() if end_date else None,
                        'days_until': round(days, 1) if days else None,
                        'annualized': round(self.calculate_annualized(profit_pct, days), 0) if days else None,
                        'volume': round(float(market.get('volume', 0) or 0), 0),
                        'markets': [{
                            'question': 'Yes/No',
                            'yes_price': round(yes_price, 4),
                            'no_price': round(no_price, 4)
                        }]
                    })
        
        return opportunities
    
    def scan(self) -> dict:
        """Run full scan"""
        all_opportunities = []
        
        # Scan events
        events = self.fetch_events()
        if events:
            all_opportunities.extend(self.analyze_events(events))
        
        # Scan binary markets
        markets = self.fetch_markets()
        if markets:
            all_opportunities.extend(self.analyze_binary_markets(markets))
        
        # Deduplicate
        seen = set()
        unique = []
        for opp in all_opportunities:
            if opp['id'] not in seen:
                seen.add(opp['id'])
                unique.append(opp)
        
        # Sort by annualized return
        unique.sort(key=lambda x: x.get('annualized') or 0, reverse=True)
        
        return {
            'success': True,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'total_events_scanned': len(events),
            'total_markets_scanned': len(markets),
            'opportunities_found': len(unique),
            'opportunities': unique[:50]  # Top 50
        }


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Parse query params
        min_profit = 0.3
        if '?' in self.path:
            params = dict(p.split('=') for p in self.path.split('?')[1].split('&') if '=' in p)
            min_profit = float(params.get('min_profit', 0.3))
        
        # Run scan
        scanner = ArbitrageScanner(min_profit=min_profit)
        result = scanner.scan()
        
        # Send response
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result, indent=2).encode())
