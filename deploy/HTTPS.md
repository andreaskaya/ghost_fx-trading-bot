# Mise en production sécurisée (HTTPS) — Ghost FX

Ce guide verrouille l'installation pour un usage réel sur compte financé :

```
┌─────────────────────────┐         ┌──────────────────────────────┐
│ GitHub Pages (dashboard) │  HTTPS  │ VPS : nginx ─► uvicorn ─► MT5 │
│ andreaskaya.github.io    │ ──────► │ https://trading.votre-domaine │
└─────────────────────────┘         └──────────────────────────────┘
```

> ⚠️ **Important** : le dashboard GitHub Pages est servi en HTTPS. Un navigateur
> interdit à une page HTTPS d'appeler une API en HTTP (mixed content). L'API du
> VPS doit donc **aussi** être en HTTPS — c'est exactement ce que fait nginx ci-dessous.

## 1. Héberger le dashboard sur GitHub Pages

1. Allez dans **Settings → Pages** du dépôt.
2. **Source** : sélectionnez **GitHub Actions**.
3. Le workflow `.github/workflows/pages.yml` déploie automatiquement le dossier
   `web/` à chaque push sur `main`.
4. Le dashboard sera disponible sur :
   `https://andreaskaya.github.io/ghost_fx-trading-bot/`

> Note : GitHub Pages n'est gratuit que sur les dépôts **publics**. Si le dépôt
> est privé, passez-le en public (Settings → Danger Zone → Change visibility)
> ou utilisez un compte GitHub Pro/Team.

## 2. Préparer le serveur (VPS)

```bash
# 1. Pointez un (sous-)domaine (type A) vers l'IP du VPS
#    Ex. : trading.votre-domaine.com  ->  203.0.113.10

# 2. Installez nginx et certbot (Linux ; sur un VPS Windows, utilisez
#    un petit VPS Linux devant, ou un reverse proxy local)
sudo apt update && sudo apt install -y nginx certbot python3-certbot-nginx

# 3. Copiez la configuration nginx du dépôt
sudo cp deploy/nginx/ghostfx.conf /etc/nginx/sites-available/ghostfx
sudo ln -s /etc/nginx/sites-available/ghostfx /etc/nginx/sites-enabled/
# Remplacez trading.votre-domaine.com par votre domaine dans ce fichier
sudo nano /etc/nginx/sites-available/ghostfx
sudo nginx -t && sudo systemctl reload nginx
```

## 3. Obtenir le certificat HTTPS (Let's Encrypt, gratuit)

```bash
sudo mkdir -p /var/www/certbot
sudo certbot certonly --webroot -w /var/www/certbot \
  -d trading.votre-domaine.com --non-interactive --agree-tos -m votre@email.com

# Renouvellement automatique (déjà planifié par le paquet certbot) :
sudo systemctl status certbot.timer
```

## 4. Lancer l'API (accessible UNIQUEMENT via nginx)

```bash
export GHOSTFX_API_KEY=votre_cle_secrete
uvicorn server.api:app --host 127.0.0.1 --port 8000
```

`--host 127.0.0.1` : l'API n'est plus joignable en direct sur Internet, uniquement
à travers nginx en HTTPS. Ne lancez plus avec `--host 0.0.0.0`.

## 5. Connecter le dashboard

1. Ouvrez `https://andreaskaya.github.io/ghost_fx-trading-bot/`
2. Adresse du serveur : `https://trading.votre-domaine.com`
3. Clé API : votre `GHOSTFX_API_KEY`

Tout passe désormais en HTTPS de bout en bout : dashboard → API → broker.

## Checklist finale avant compte financé

- [ ] Dépôt public (ou GitHub Pro) + Pages activé (Source : GitHub Actions)
- [ ] Domaine pointant vers le VPS + certificat Let's Encrypt actif
- [ ] uvicorn lancé avec `--host 127.0.0.1` uniquement
- [ ] Clé `GHOSTFX_API_KEY` forte (64 caractères hexadécimaux)
- [ ] CORS restreint dans `server/api.py` :
      `allow_origins=["https://andreaskaya.github.io"]`
- [ ] Au moins 2 semaines de test sans incident sur compte démo
- [ ] Règles du bot vérifiées contre les limites exactes de votre prop firm
