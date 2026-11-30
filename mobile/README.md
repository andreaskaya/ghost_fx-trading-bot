# Application mobile Ghost FX (Flutter)

Application iOS / Android pour contrôler et surveiller le robot de trading à distance.

## Architecture

```
┌─────────────┐         REST API          ┌──────────────────────┐      MT5
│  App mobile │ ◄──────────────────────► │  Serveur (VPS Windows)│ ◄──────► Broker
│  (Flutter)  │   http://ip:8000          │  robot + API FastAPI  │   / Prop firm
└─────────────┘                          └──────────────────────┘
```

L'API MetaTrader 5 ne fonctionne que sur Windows : le robot tourne donc sur un
serveur, et l'application mobile pilote et surveille ce serveur via l'API REST.

## Fonctionnalités de l'app

- Statut du robot en temps réel (actif / arrêté, dernier message)
- Balance, equity et P&L flottant rafraîchis toutes les 5 secondes
- Liste des positions ouvertes avec SL / TP et profit par position
- Boutons Démarrer / Arrêter le robot
- Fermeture de toutes les positions (bouton d'urgence côté serveur : POST /close-all)

## Installation

### 1. Lancer le serveur (VPS Windows avec MT5 installé)

```bash
pip install -r requirements.txt
uvicorn server.api:app --host 0.0.0.0 --port 8000
```

### 2. Compiler l'application mobile

```bash
cd mobile
flutter pub get
flutter run              # appareil connecté / émulateur
flutter build apk        # Android
flutter build ios        # iOS (macOS requis)
```

Au premier lancement, entrez l'adresse du serveur : `http://ip-de-votre-vps:8000`.

## Sécurité (important avant utilisation réelle)

- L'API actuelle est ouverte (CORS `*`) pour le développement. Avant exposition
  publique : ajoutez une authentification (clé API / token), servez en HTTPS
  (nginx + Let's Encrypt) et restreignez les origines CORS.
- Android bloque le HTTP en clair par défaut : pour le développement, ajoutez
  `android:usesCleartextTraffic="true"` dans `AndroidManifest.xml`, ou utilisez HTTPS.
