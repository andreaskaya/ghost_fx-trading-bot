# Site web Ghost FX

Dashboard web pour contrôler et surveiller le robot de trading à distance.

## Architecture

```
┌──────────────┐    REST API + clé API    ┌──────────────────────┐      MT5
│  Navigateur  │ ◄──────────────────────► │  Serveur (VPS Windows)│ ◄──────► Broker
│  (site web)  │  http://ip:8000           │  robot + API FastAPI  │           / Prop firm
└──────────────┘  header X-API-Key          └──────────────────────┘
```

L'API MetaTrader 5 ne fonctionne que sur Windows : le robot tourne donc sur un
serveur, et le site web pilote et surveille ce serveur via l'API REST.

## Fonctionnalités

- Statut du robot en temps réel (actif / arrêté, dernier message)
- Balance, equity et P&L flottant rafraîchis toutes les 5 secondes
- Liste des positions ouvertes avec direction, volume, SL / TP et profit par position
- Boutons Démarrer / Arrêter le robot
- Bouton d'urgence « Tout fermer » (POST /close-all) avec confirmation
- Authentification par clé API obligatoire (header X-API-Key)
- Connexion mémorisée (localStorage) + bouton de déconnexion

## Utilisation

Aucune installation : le site est un simple fichier HTML/JS.

1. Ouvrez `web/index.html` directement dans un navigateur, **ou** hébergez-le
   (nginx, GitHub Pages, `python -m http.server 8080`).
2. Entrez l'adresse du serveur (`http://ip-de-votre-vps:8000`) et la clé API
   (celle définie dans la variable `GHOSTFX_API_KEY` du serveur).
3. Le site teste `/ping` avant d'ouvrir le dashboard.

## Lancer le serveur (VPS Windows avec MT5)

```bash
# Générer une clé API : python -c "import secrets; print(secrets.token_hex(32))"
set GHOSTFX_API_KEY=votre_cle_secrete        # Windows
uvicorn server.api:app --host 0.0.0.0 --port 8000
```

## Sécurité

- ✅ Clé API obligatoire sur toutes les routes (header `X-API-Key`)
- ✅ Clé transmise par variable d'environnement sur le serveur, jamais commitée
- ✅ Clé stockée uniquement dans le localStorage du navigateur de l'utilisateur
- En production : servez le site ET l'API en HTTPS (nginx + Let's Encrypt) et
  restreignez l'origine CORS dans `server/api.py` au lieu de `allow_origins=["*"]`.
