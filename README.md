# ghost_fx trading bot

Robot de trading automatisé en Python avec connexion directe au broker (MetaTrader 5), gestion du risque conforme aux règles prop firms, et **dashboard web** de contrôle à distance.

## Architecture

```
┌─────────────────────────┐  HTTPS   ┌──────────────────────────────┐      MT5
│ GitHub Pages (dashboard) │ ───────► │ VPS : nginx ─► uvicorn ─► MT5 │ ◄──────► Broker
│ andreaskaya.github.io    │  X-API-Key │ https://trading.votre-domaine │         / Prop firm
└─────────────────────────┘          └──────────────────────────────┘
```

L'API MetaTrader 5 ne fonctionne que sur Windows : le robot tourne sur un serveur,
le site web le pilote et le surveille à distance via l'API REST sécurisée.

## Fonctionnalités

- **Deux stratégies** : swing (EMA 20/50 H4 + RSI) et scalping (EMA 9/21 M5 + filtre ATR)
- **Connexion broker MT5** : ouverture/fermeture automatique des positions
- **Risk management** (règles prop firm) :
  - 1% du capital risqué par trade, sizing automatique
  - Stop quotidien à 4% (marge sous la limite prop firm de 5%)
  - Drawdown total max 8% (marge sous la limite de 10%)
  - Pause après 3 pertes consécutives
  - Objectif journalier de 2% → sécurisation des gains
- **SL/TP automatiques** basés sur l'ATR (ratio 2:1)
- **Dashboard web** (`web/index.html`) : statut temps réel, balance/equity/P&L,
  positions, démarrage/arrêt du robot, fermeture d'urgence, clé API

## Déploiement

- **Dashboard** : hébergé automatiquement sur **GitHub Pages** (workflow
  `.github/workflows/pages.yml`). Activez Pages dans *Settings → Pages →
  Source : GitHub Actions*.
- **Serveur** : VPS Windows avec MT5 + API FastAPI, sécurisée en HTTPS par nginx.
  Guide complet : [`deploy/HTTPS.md`](deploy/HTTPS.md)

## Installation

```bash
pip install -r requirements.txt
```

Prérequis : terminal MetaTrader 5 installé (Windows) sur le serveur.

## Configuration

Renseignez vos identifiants dans `config.yaml` (non versionné) :

```yaml
broker:
  type: mt5
  login: 12345678
  password: "votre_mdp"
  server: "VotreServeur-Demo"
```

## Lancement

**Robot seul (local)** :

```bash
python main.py
```

**Serveur API + dashboard web (recommandé, à lancer sur le VPS)** :

```bash
# 1. Générer une clé API (à conserver hors du dépôt)
python -c "import secrets; print(secrets.token_hex(32))"

# 2. Définir la clé puis lancer le serveur
#    En production derrière nginx : --host 127.0.0.1 uniquement
set GHOSTFX_API_KEY=votre_cle_secrete        # Windows
uvicorn server.api:app --host 127.0.0.1 --port 8000
```

Ouvrez ensuite le dashboard GitHub Pages, entrez
`https://trading.votre-domaine.com` et la clé API.

## Structure

```
├── config.yaml            # Configuration (broker, trading, risque) — non versionné
├── main.py                # Lancement local du robot
├── server/
│   └── api.py             # API REST sécurisée (clé API obligatoire)
├── web/
│   ├── index.html         # Site web : dashboard de contrôle
│   └── README.md
├── deploy/
│   ├── nginx/ghostfx.conf # Configuration nginx (HTTPS + proxy API)
│   └── HTTPS.md           # Guide de mise en production sécurisée
├── .github/workflows/
│   └── pages.yml          # Déploiement automatique du dashboard sur GitHub Pages
├── core/
│   ├── broker.py          # Interface abstraite broker
│   ├── risk.py            # Gestion du risque
│   ├── strategies.py      # Stratégies swing & scalping
│   └── bot.py             # Moteur du robot
├── connectors/
│   └── mt5_connector.py   # Connecteur MetaTrader 5
└── requirements.txt
```

## Sécurité

- ✅ Toutes les routes API exigent le header `X-API-Key` (comparaison à temps constant)
- ✅ Le serveur refuse de démarrer si `GHOSTFX_API_KEY` est absente
- ✅ Clés jamais commitées : `config.yaml` et la clé API restent sur le serveur
- ✅ Production : HTTPS via nginx + Let's Encrypt (voir `deploy/HTTPS.md`),
  uvicorn limité à `127.0.0.1`, CORS restreint à l'origine GitHub Pages

## Avertissement

Testez impérativement sur compte démo avant tout compte financé. Vérifiez les règles
de votre prop firm concernant le trading automatisé. Le trading comporte des risques.
