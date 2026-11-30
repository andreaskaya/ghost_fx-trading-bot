# Application mobile Ghost FX (Flutter)

Application iOS / Android pour contrôler et surveiller le robot de trading à distance.

## Architecture

```
┌─────────────┐    REST API + clé API     ┌──────────────────────┐      MT5
│  App mobile │ ◄───────────────────────► │  Serveur (VPS Windows)│ ◄──────► Broker
│  (Flutter)  │  http://ip:8000            │  robot + API FastAPI  │          / Prop firm
└─────────────┘   header X-API-Key          └──────────────────────┘
```

L'API MetaTrader 5 ne fonctionne que sur Windows : le robot tourne donc sur un
serveur, et l'application mobile pilote et surveille ce serveur via l'API REST.

## Fonctionnalités de l'app

- Statut du robot en temps réel (actif / arrêté, dernier message)
- Balance, equity et P&L flottant rafraîchis toutes les 5 secondes
- Liste des positions ouvertes avec SL / TP et profit par position
- Boutons Démarrer / Arrêter le robot
- Bouton d'urgence pour fermer toutes les positions (POST /close-all)
- **Authentification par clé API obligatoire** sur toutes les requêtes

## Installation

### 1. Lancer le serveur (VPS Windows avec MT5 installé)

Générez une clé API secrète (à conserver hors du dépôt) :

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Définissez-la puis lancez le serveur :

```bash
# Windows (cmd)
set GHOSTFX_API_KEY=votre_cle_secrete
# Linux/macOS
export GHOSTFX_API_KEY=votre_cle_secrete

uvicorn server.api:app --host 0.0.0.0 --port 8000
```

Le serveur refuse de démarrer si la variable `GHOSTFX_API_KEY` n'est pas définie.

### 2. Compiler l'application mobile

```bash
cd mobile
flutter pub get
flutter run              # appareil connecté / émulateur
flutter build apk        # Android
flutter build ios        # iOS (macOS requis)
```

Au premier lancement, entrez l'adresse du serveur (`http://ip-de-votre-vps:8000`)
et la **clé API**. La connexion est testée via `/ping` avant d'ouvrir le dashboard.

## Sécurité

- ✅ Clé API obligatoire sur toutes les routes (header `X-API-Key`, comparaison à temps constant)
- ✅ Clé transmise par variable d'environnement, jamais commitée dans le dépôt
- En production, ajoutez HTTPS devant l'API (nginx + Let's Encrypt) et restreignez
  l'origine CORS. Sur Android, HTTPS supprime aussi le besoin de
  `usesCleartextTraffic` (requis en dev pour le HTTP en clair).
