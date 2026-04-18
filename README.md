# PEA-PME Small Caps Scanner

Outil de scan automatique pour trouver les meilleures small caps éligibles au **PEA-PME** français.

## Fonctionnalités

- **Scan quotidien** automatique à 17h35 (heure de Paris), après la clôture d'Euronext
- **Score composite 0-100** basé sur 4 facteurs : Valeur (25%), Croissance (25%), Qualité (30%), Momentum (20%)
- **~95 small caps françaises** couvertes (Euronext Paris, Euronext Growth, Euronext Access)
- **Filtre PEA-PME** automatique selon l'article 163 quinquies D du CGI
- **Notifications Telegram** + alertes en temps réel dans l'interface
- **Dashboard React** avec leaderboard, screener filtrable, watchlist, historique des alertes

## Prérequis

- Python 3.11+
- Node.js 18+ (≥16 minimum)
- Un bot Telegram (optionnel, pour les notifications)

## Installation

### 1. Variables d'environnement

```bash
cp .env .env.local
# Éditez .env avec votre token Telegram et chat ID
```

### 2. Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Lancer le serveur
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

L'API sera disponible sur http://localhost:8000
Documentation auto-générée : http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

L'interface sera disponible sur http://localhost:5173

## Premier Scan

1. Ouvrez http://localhost:5173
2. Allez dans **Paramètres**
3. (Optionnel) Configurez votre bot Telegram
4. Cliquez **Lancer un Scan Manuel** — le premier scan prend ~5-10 min (récupère les données Yahoo Finance pour 95 tickers)
5. Le Dashboard affiche alors le Top 20 avec les scores

## Scoring

| Facteur | Poids | Métriques |
|---------|-------|-----------|
| Qualité | 30%   | ROE, ROIC, Dette/CP, Couverture intérêts, Marge brute |
| Valeur  | 25%   | P/E, P/B, EV/EBITDA, Prix/FCF |
| Croissance | 25% | Croissance CA, BPA, FCF |
| Momentum | 20%  | Perf. 3 mois, 6 mois, relative au CAC Small |

**Interprétation des scores :**
- 90-100 : Excellent (vert émeraude)
- 75-89  : Bon (vert)
- 60-74  : Moyen (jaune)
- 40-59  : Faible (orange)
- 0-39   : Médiocre (rouge)

## Configuration Telegram

1. Créez un bot via @BotFather → notez le **token**
2. Obtenez votre Chat ID via @userinfobot → notez le **chat_id**
3. Entrez ces informations dans Paramètres → Configuration Telegram
4. Cliquez "Envoyer un message test"

## Structure du Projet

```
small-caps-scanner/
├── backend/
│   └── app/
│       ├── fetchers/      # Yahoo Finance + Euronext scraper
│       ├── scoring/       # Moteur de scoring multi-facteurs
│       ├── filters/       # Filtre éligibilité PEA-PME
│       ├── notifications/ # Telegram + WebSocket
│       ├── scheduler/     # Jobs APScheduler (17h35 + 18h00)
│       ├── api/           # Routes FastAPI REST + WebSocket
│       ├── crud/          # Couche accès base de données
│       └── models/        # Modèles SQLAlchemy (SQLite)
└── frontend/
    └── src/
        ├── pages/         # Dashboard, Screener, Détail, Watchlist, Alertes, Paramètres
        ├── components/    # Layout, graphiques Recharts, composants UI
        ├── api/           # Hooks TanStack Query
        └── store/         # État notifications (Zustand)
```

## Avertissement

Cet outil est fourni à titre informatif uniquement. Il ne constitue pas un conseil en investissement. Vérifiez toujours l'éligibilité PEA-PME auprès de votre courtier avant tout investissement.
