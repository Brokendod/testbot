# 🎯 Polymarket Arbitrage Scanner - Vercel Deployment

Dashboard web de détection d'arbitrage Polymarket, déployable gratuitement sur Vercel.

## 🚀 Déploiement en 5 minutes

### Étape 1: Créer un compte GitHub (si pas déjà fait)
1. Va sur [github.com](https://github.com)
2. Clique "Sign up" et crée ton compte

### Étape 2: Créer un nouveau repository
1. Clique le bouton **"+"** en haut à droite → **"New repository"**
2. Nom: `polymarket-arbitrage` (ou ce que tu veux)
3. Laisse en **Public**
4. Clique **"Create repository"**

### Étape 3: Uploader les fichiers

**Option A: Via l'interface web GitHub**
1. Sur ta page du repo, clique **"uploading an existing file"**
2. Drag & drop tous les fichiers de ce dossier:
   ```
   polymarket-vercel/
   ├── api/
   │   └── scan.py
   ├── public/
   │   └── index.html
   ├── vercel.json
   └── requirements.txt
   ```
3. Clique **"Commit changes"**

**Option B: Via Git (ligne de commande)**
```bash
git clone https://github.com/TON_USERNAME/polymarket-arbitrage.git
cd polymarket-arbitrage
# Copie les fichiers ici
git add .
git commit -m "Initial commit"
git push
```

### Étape 4: Déployer sur Vercel
1. Va sur [vercel.com](https://vercel.com)
2. Clique **"Sign Up"** → **"Continue with GitHub"**
3. Autorise Vercel à accéder à ton GitHub
4. Clique **"Add New..."** → **"Project"**
5. Sélectionne ton repo `polymarket-arbitrage`
6. Clique **"Deploy"**
7. Attends 1-2 minutes... ✅ C'est déployé!

### Étape 5: Accéder à ton dashboard
Vercel te donne une URL du type:
```
https://polymarket-arbitrage-xxx.vercel.app
```

🎉 **C'est tout!** Ton scanner d'arbitrage est en ligne!

---

## 📁 Structure du projet

```
polymarket-vercel/
├── api/
│   └── scan.py          # API serverless qui scanne Polymarket
├── public/
│   └── index.html       # Dashboard web
├── vercel.json          # Configuration Vercel
└── requirements.txt     # Dépendances Python (vide car stdlib)
```

## 🔧 Personnalisation

### Modifier le profit minimum par défaut
Dans `public/index.html`, ligne ~170:
```html
<input type="number" id="minProfit" value="0.3" ...>
```

### Augmenter le nombre de marchés scannés
Dans `api/scan.py`, modifier les limites:
```python
def fetch_events(self, limit: int = 200):  # Augmenter ici
def fetch_markets(self, limit: int = 200):  # Et ici
```

### Ajouter un scan automatique périodique
Dans `public/index.html`, ajouter à la fin du `<script>`:
```javascript
// Refresh toutes les 5 minutes
setInterval(() => scan(), 5 * 60 * 1000);
```

## ⚠️ Limitations Vercel (gratuit)

- **Timeout**: 10 secondes max par requête (suffisant pour ~500 marchés)
- **Invocations**: 100,000/mois (largement suffisant)
- **Bande passante**: 100GB/mois

Pour un usage plus intensif, upgrade vers Vercel Pro ($20/mois) pour 60s de timeout.

## 🔍 Comment ça marche

1. **Frontend** (`index.html`): Interface web qui affiche les résultats
2. **API** (`scan.py`): Fonction serverless qui:
   - Appelle l'API Gamma de Polymarket
   - Récupère tous les événements et marchés actifs
   - Calcule les opportunités d'arbitrage
   - Renvoie les résultats en JSON

3. **Détection d'arbitrage**:
   - **Multi-options**: Si `Σ(Yes prices) < 1.00` → Profit garanti
   - **Binaire**: Si `Yes + No < 1.00` → Profit garanti

## 📊 API Endpoints

### GET `/api/scan`

Paramètres:
- `min_profit` (float): Profit minimum en % (défaut: 0.3)

Exemple:
```bash
curl "https://ton-app.vercel.app/api/scan?min_profit=0.5"
```

Réponse:
```json
{
  "success": true,
  "timestamp": "2024-01-15T10:30:00Z",
  "opportunities_found": 12,
  "opportunities": [
    {
      "title": "Who will win...",
      "profit_pct": 2.5,
      "days_until": 3.2,
      "annualized": 285,
      "url": "https://polymarket.com/event/..."
    }
  ]
}
```

## 🤝 Support

Des questions? Ouvre une issue sur GitHub!

## ⚖️ Disclaimer

Ce projet est à but éducatif. Le trading comporte des risques. Les frais Polymarket (~2%) réduisent le profit réel. Utilisez à vos propres risques.
