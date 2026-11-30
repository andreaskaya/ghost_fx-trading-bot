"""API REST du robot Ghost FX.
À exécuter sur le serveur (VPS Windows avec MT5) :
    uvicorn server.api:app --host 0.0.0.0 --port 8000
L'application mobile se connecte ensuite à http://<ip-du-serveur>:8000
"""
import yaml
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from connectors.mt5_connector import MT5Connector
from core.bot import TradingBot

app = FastAPI(title="Ghost FX Bot API", version="1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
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
    try:
        broker.close_all()
        return {"status": "all_positions_closed"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
