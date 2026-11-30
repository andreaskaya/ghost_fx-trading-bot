"""API REST sécurisée du robot Ghost FX.

À exécuter sur le serveur (VPS Windows avec MT5) :

    # Générer une clé : python -c "import secrets; print(secrets.token_hex(32))"
    set GHOSTFX_API_KEY=votre_cle_secrete
    uvicorn server.api:app --host 0.0.0.0 --port 8000

L'application mobile se connecte ensuite à http://<ip-du-serveur>:8000
en fournissant la même clé API (header X-API-Key).
"""
import os
import secrets

import yaml
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from connectors.mt5_connector import MT5Connector
from core.bot import TradingBot

# ------------------------------------------------------------------
# Authentification : la clé est lue depuis la variable d'environnement
# GHOSTFX_API_KEY (jamais commitée dans le dépôt).
# ------------------------------------------------------------------
API_KEY = os.environ.get("GHOSTFX_API_KEY", "")
if not API_KEY:
    raise RuntimeError(
        "Variable d'environnement GHOSTFX_API_KEY manquante.\n"
        "Générez une clé : python -c \"import secrets; print(secrets.token_hex(32))\"\n"
        "Puis définissez-la avant de lancer le serveur."
    )


async def require_key(x_api_key: str = Header(default=None)) -> None:
    """Toutes les routes exigent le header X-API-Key avec la clé valide."""
    if not x_api_key or not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=401, detail="Clé API invalide ou absente")


app = FastAPI(
    title="Ghost FX Bot API", version="1.1",
    dependencies=[Depends(require_key)],  # appliqué à toutes les routes
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en production : origine exacte de votre app
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("config.yaml", encoding="utf-8") as f:
    CFG = yaml.safe_load(f)

broker = MT5Connector(CFG["broker"])
bot = TradingBot(broker, CFG)


def _safe_float(fn, default=None):
    try:
        v = fn()
        return float(v) if v is not None else default
    except Exception:
        return default


@app.get("/ping")
def ping():
    """Test de connexion (nécessite aussi la clé API)."""
    return {"status": "ok"}


@app.post("/start")
def start_bot():
    import threading
    if bot.running:
        return {"status": "already_running"}
    broker.connect()
    threading.Thread(target=bot.run, daemon=True).start()
    return {"status": "started"}


@app.post("/stop")
def stop_bot():
    bot.running = False
    return {"status": "stopped"}


@app.get("/status")
def status():
    try:
        positions = [
            {
                "ticket": p.ticket, "symbol": p.symbol,
                "type": "buy" if p.type == 0 else "sell",
                "volume": p.volume, "profit": round(p.profit, 2),
                "open_price": p.price_open, "sl": p.sl, "tp": p.tp,
            }
            for p in (broker.get_open_positions() or [])
        ]
    except Exception:
        positions = []
    equity = _safe_float(broker.get_equity)
    balance = _safe_float(broker.get_account_balance)
    return {
        "running": bot.running,
        "balance": balance,
        "equity": equity,
        "open_positions": positions,
        "positions_count": len(positions),
        "total_floating_pnl": round(sum(p["profit"] for p in positions), 2),
        "message": bot.last_message,
    }


@app.post("/close-all")
def close_all():
    """Fermeture d'urgence de toutes les positions."""
    try:
        broker.connect()
        broker.close_all()
        return {"status": "all_positions_closed"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
