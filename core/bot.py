import time, logging
import pandas as pd
from core.broker import Order
from core.strategies import swing_signal, scalping_signal

log = logging.getLogger("bot")

class TradingBot:
    def __init__(self, broker, cfg: dict):
        self.broker = broker
        self.cfg = cfg
        from core.risk import RiskManager
        self.risk = RiskManager(broker, cfg)

    def _ohlc(self, symbol, tf):
        rates = self.broker.get_ohlc(symbol, tf)
        return pd.DataFrame(rates) if rates is not None and len(rates) else None

    def _execute(self, symbol, side, signal_tf, atr_mult):
        info = self.broker.symbol_info(symbol)
        if info is None:
            return
        df = self._ohlc(symbol, signal_tf if signal_tf != "scalp" else "M5")
        if df is None or len(df) < 60:
            return
        price = df.close.iloc[-1]
        atr = (df.high - df.low).rolling(14).mean().iloc[-1]
        sl_dist = atr * atr_mult
        sl = price - sl_dist if side == "buy" else price + sl_dist
        tp = price + sl_dist * self.cfg["risk"]["rr_ratio"] if side == "buy" \
             else price - sl_dist * self.cfg["risk"]["rr_ratio"]
        volume = self.risk.position_size(symbol, price, sl)
        if volume <= 0:
            log.warning(f"{symbol}: taille calculée nulle, trade ignoré")
            return
        ok = self.broker.open_position(Order(
            symbol=symbol, side=side, volume=round(volume, 2),
            sl=round(sl, info.digits), tp=round(tp, info.digits),
            comment=f"bot-{signal_tf}",
        ))
        log.info(f"{'OK' if ok else 'ECHEC'} {side.upper()} {symbol} "
                 f"vol={volume:.2f} sl={sl:.{info.digits}f} tp={tp:.{info.digits}f}")

    def run(self):
        log.info("Démarrage du robot...")
        self.broker.connect()
        symbols = self.cfg["trading"]["symbols"]
        mode = self.cfg["trading"]["mode"]
        while True:
            try:
                self.risk.update_consecutive_losses(self.broker.get_history(1))
                allowed, reason = self.risk.trading_allowed()
                if not allowed:
                    log.info(f"Trading bloqué : {reason}")
                    time.sleep(300)
                    continue
                for sym in symbols:
                    if not self.risk.can_open(sym):
                        continue
                    if mode in ("swing", "both"):
                        df = self._ohlc(sym, self.cfg["trading"]["timeframe_swing"])
                        sig = swing_signal(df) if df is not None else None
                        if sig:
                            self._execute(sym, sig, "swing", 2.0)
                    if mode in ("scalping", "both"):
                        df = self._ohlc(sym, self.cfg["trading"]["timeframe_scalping"])
                        sig = scalping_signal(df) if df is not None else None
                        if sig:
                            self._execute(sym, sig, "scalp", 1.0)
                time.sleep(60)
            except KeyboardInterrupt:
                log.info("Arrêt demandé.")
                break
            except Exception as e:
                log.error(f"Erreur boucle : {e}")
                time.sleep(30)
        self.broker.disconnect()
