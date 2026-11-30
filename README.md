# ghost_fx trading bot

Robot de trading automatisé en Python avec connexion directe au broker (MetaTrader 5) et gestion du risque conforme aux règles prop firms.

## Fonctionnalités

- **Deux stratégies** : swing (EMA 20/50 H4 + RSI) et scalping (EMA 9/21 M5 + filtre ATR)
- **Connexion broker MT5** : ouverture/fermeture automatique des positions via l'API MetaTrader 5
- **Risk management** :
  - 1% du capital risqué par trade
  - Stop quotidien à 4% (marge sous la limite prop firm de 5%)
  - Drawdown total max 8% (marge sous la limite de 10%)
  - Pause après 3 pertes consécutives
  - Objectif journalier de 2% -> sécurisation des gains
  - Sizing automatique selon la distance du stop loss
- **SL/TP automatiques** basés sur l'ATR (ratio 2:1)

## Installation

```bash
pip install -r requirements.txt
```

Prérequis : terminal MetaTrader 5 installé (Windows).

## Configuration

Renseignez vos identifiants dans `config.yaml` :

```yaml
broker:
  type: mt5
  login: 12345678
  password: "votre_mdp"
  server: "VotreServeur-Demo"
```

## Lancement

```bash
python main.py
```

## Structure

```
├── config.yaml            # Configuration (broker, trading, risque)
├── main.py                # Point d'entrée
├── core/
│   ├── broker.py          # Interface abstraite broker
│   ├── risk.py            # Gestion du risque
│   ├── strategies.py      # Stratégies swing & scalping
│   └── bot.py             # Moteur du robot
└── connectors/
    └── mt5_connector.py   # Connecteur MetaTrader 5
```

## Avertissement

Testez impérativement sur compte démo avant tout compte financé. Vérifiez les règles de votre prop firm concernant le trading automatisé. Le trading comporte des risques.
