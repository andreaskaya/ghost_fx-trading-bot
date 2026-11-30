# VPS Windows gratuit pour Ghost FX — Guide AWS Free Tier

L'API MetaTrader 5 ne fonctionne que sur Windows. Ce guide installe le robot
sur un VPS Windows **gratuit** pendant 12 mois via l'offre AWS Free Tier
(750 heures/mois de machine virtuelle — largement assez pour tourner 24h/24).

## Alternatives gratuites

| Fournisseur | Offre | Durée |
|---|---|---|
| **AWS** (recommandé) | t3.micro Windows (1 Go RAM, 750 h/mois) | 12 mois |
| Google Cloud | 300 $ de crédit, VM Windows possible | 90 jours |
| Azure | 200 $ de crédit, VM Windows possible | 30 jours |
| Oracle Cloud Always Free | ❌ Linux/ARM uniquement — incompatible MT5 | — |

> ⚠️ Les essais demandent une carte bancaire pour vérification mais ne sont
> pas débités tant que vous restez dans le quota gratuit. À la fin des 12 mois,
passez sur un VPS payant (~10-15 €/mois) : indispensable pour un compte financé.

## 1. Créer le VPS Windows sur AWS

1. Créez un compte AWS : https://aws.amazon.com/free
2. Console → **EC2 → Launch Instance**
3. Configuration :
   - **AMI** : Microsoft Windows Server 2022 Base (Free Tier eligible)
   - **Type** : t2.micro ou t3.micro (Free Tier)
   - **Stockage** : 30 Go (gratuit)
   - **Security Group** : autoriser **RDP (3389)** depuis votre IP uniquement.
     Ne PAS ouvrir le port 8000 au public pour l'instant (dev local : tunnel,
     ou nginx en production — voir `deploy/HTTPS.md`)
4. Lancez, puis récupérez le **mot de passe administrateur**
   (EC2 → Instance → Connect → Get Windows Password, avec le fichier .pem)

## 2. Se connecter et installer

Sur votre PC : Bureau à distance (mstsc) → IP du VPS + mot de passe.

Dans le VPS (PowerShell) :

```powershell
# 1. MetaTrader 5 (téléchargez l'installeur chez votre broker/prop firm)
#    https://www.icmarkets.com/global/en/metatrader-5  (ou votre broker)
#    Installez, ouvrez une session, cochez « Autoriser le trading algorithmique »
#    dans Outils → Options → Expert Advisors

# 2. Python
winget install Python.Python.3.12

# 3. Le robot
git clone https://github.com/andreaskaya/ghost_fx-trading-bot.git
cd ghost_fx-trading-bot
pip install -r requirements.txt

# 4. Créez config.yaml (copiez le modèle du README et mettez vos identifiants MT5)
notepad config.yaml

# 5. Générez la clé API et notez-la
python -c "import secrets; print(secrets.token_hex(32))"

# 6. Démarrez le serveur
$env:GHOSTFX_API_KEY="votre_cle_secrete"
uvicorn server.api:app --host 0.0.0.0 --port 8000
```

## 3. Accéder depuis le dashboard

- **Option simple (test)** : ouvrez le port 8000 dans le Security Group
  (restreint à votre IP si possible), puis dans le dashboard entrez
  `http://ip-du-vps:8000` + la clé API.
- **Option sécurisée (production)** : suivez `deploy/HTTPS.md`
  (domaine + nginx + Let's Encrypt, port 8000 jamais exposé directement).

## 4. Lancer le robot au démarrage du VPS

Pour que le serveur redémarre tout seul après un reboot du VPS (Windows
Task Scheduler → Create Basic Task → « Au démarrage ») :

```powershell
$action = New-ScheduledTaskAction -Execute "powershell.exe" `
  -Argument "-Command cd C:\Users\Administrator\ghost_fx-trading-bot; `$env:GHOSTFX_API_KEY='votre_cle'; uvicorn server.api:app --host 0.0.0.0 --port 8000"
Register-ScheduledTask -TaskName "GhostFX API" -Action $action -Trigger (New-ScheduledTaskTrigger -AtStartup) -RunLevel Highest
```

## Limites et avertissements

- **t3.micro = 1 Go RAM** : MT5 + Python tournent, mais gardez uniquement
  1-2 graphiques ouverts et n'installez rien d'autre.
- **Fiabilité** : les essais gratuits conviennent pour la phase démo. Pour un
  compte financé prop firm, prenez un VPS payant dédié (latence et uptime garantis).
- **Facturation** : surveillez la console Billing AWS ; dépassez le quota et vous
  serez débité (quelques cents/heure). Un réveil d'alerte « Budget 0 $ » est recommandé.
- **MT5 doit rester ouvert** et connecté (login auto coché) : le robot pilote le
  terminal, il ne le remplace pas.
