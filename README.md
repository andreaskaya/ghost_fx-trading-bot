# ghost_fx trading bot

Robot de trading automatisé en Python avec connexion directe au broker (MetaTrader 5), gestion du risque conforme aux règles prop firms, et **dashboard web** de contrôle à distance.

## Architecture

```
┌──────────────┐    REST API + clé API    ┌──────────────────────┐      MT5
│  Site web    │ ◄──────────────────────► │  Serveur (VPS Windows)│ ◄──────► Broker
│ (navigateur) │  http://ip:8000           │  robot + API FastAPI  │           / Prop firm
└──────────────┘  header X-API-Key          └──────────────────────┘
```

L'API MetaTrader 5 ne fonctionne que sur Windows : le robot tourne sur un serveur,
le site web le pilote et le surveille à distance via l'API REST.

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
set GHOSTFX_API_KEY=votre_cle_secrete        # Windows
uvicorn server.api:app --host 0.0.0.0 --port 8000
```

Ouvrez ensuite `web/index.html` dans un navigateur, entrez
`http://ip-de-votre-vps:8000` et la clé API.

## Structure

```
├── config.yaml            # Configuration (broker, trading, risque) — non versionné
├── main.py                # Lancement local du robot
├── server/
│   └── api.py             # API REST sécurisée (clé API obligatoire)
├── web/
│   ├── index.html         # Site web : dashboard de contrôle
│   └── README.md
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
- En production : HTTPS (nginx + Let's Encrypt) et CORS restreint dans `server/api.py`

## Avertissement

Testez impérativement sur compte démo avant tout compte financé. Vérifiez les règles
de votre prop firm concernant le trading automatisé. Le trading comporte des risques.
