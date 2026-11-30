from datetime import datetime, date

class RiskManager:
    def __init__(self, broker, cfg: dict):
        self.broker = broker
        self.cfg = cfg["risk"]
        self._day = date.today()
        self._day_start_equity = None
        self._consec_losses = 0
        self._peak_equity = 0

    def _reset_daily(self):
        if date.today() != self._day:
            self._day = date.today()
            self._day_start_equity = None
            self._consec_losses = 0

    def _get_day_start_equity(self) -> float:
        if self._day_start_equity is None:
            self._day_start_equity = self.broker.get_equity()
        return self._day_start_equity

    def update_consecutive_losses(self, deals):
        """À appeler à chaque boucle : compte les pertes du jour."""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        losses = [d for d in deals
                  if d.time >= int(today.timestamp())
                  and d.entry == 1 and d.profit < 0]
        self._consec_losses = min(len(losses), self.cfg["max_consecutive_losses"])

    def trading_allowed(self) -> tuple:
        self._reset_daily()
        equity = self.broker.get_equity()
        day_start = self._get_day_start_equity()
        self._peak_equity = max(self._peak_equity, equity)

        # 1. Perte quotidienne
        daily_pnl_pct = (equity - day_start) / day_start * 100
        if daily_pnl_pct <= -self.cfg["max_daily_loss_pct"]:
            return False, f"Perte journalière {daily_pnl_pct:.2f}% >= limite"
        # 2. Objectif quotidien atteint -> on sécurise
        if daily_pnl_pct >= self.cfg["daily_profit_target_pct"]:
            return False, f"Objectif journalier atteint (+{daily_pnl_pct:.2f}%)"
        # 3. Drawdown total (vs peak)
        if self._peak_equity > 0:
            dd_pct = (self._peak_equity - equity) / self._peak_equity * 100
            if dd_pct >= self.cfg["max_total_drawdown_pct"]:
                self.broker.close_all()
                return False, f"Drawdown total {dd_pct:.2f}% — positions clôturées"
        # 4. Pertes consécutives
        if self._consec_losses >= self.cfg["max_consecutive_losses"]:
            return False, f"{self._consec_losses} pertes consécutives — pause"
        return True, "OK"

    def can_open(self, symbol: str) -> bool:
        positions = self.broker.get_open_positions()
        if len(positions) >= self.cfg["max_open_positions"]:
            return False
        return not any(p.symbol == symbol for p in positions)

    def position_size(self, symbol: str, entry: float, sl: float) -> float:
        """Taille = risque% du capital / distance SL (value par point via tick_value)."""
        balance = self.broker.get_account_balance()
        risk_amount = balance * self.cfg["risk_per_trade"] / 100
        info = self.broker.symbol_info(symbol)
        sl_distance = abs(entry - sl)
        if sl_distance == 0 or info is None:
            return 0.0
        tick_size = info.trade_tick_size or info.point
        loss_per_lot = sl_distance / tick_size * info.trade_tick_value
        lots = risk_amount / loss_per_lot if loss_per_lot else 0.0
        step = info.volume_step or 0.01
        lots = max(info.volume_min, (lots // step) * step)
        return min(lots, info.volume_max)
