import MetaTrader5 as mt5
from core.broker import BrokerConnector, Order
from datetime import datetime, timedelta

TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1, "M5": mt5.TIMEFRAME_M5, "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4, "D1": mt5.TIMEFRAME_D1,
}

class MT5Connector(BrokerConnector):
    def __init__(self, cfg: dict):
        self.cfg = cfg

    def connect(self) -> bool:
        return mt5.initialize(
            login=self.cfg["login"], password=self.cfg["password"],
            server=self.cfg["server"], path=self.cfg.get("path", "")
        )

    def get_account_balance(self) -> float:
        return mt5.account_info().balance

    def get_equity(self) -> float:
        return mt5.account_info().equity

    def get_history(self, days: int = 1):
        since = datetime.now() - timedelta(days=days)
        return mt5.history_deals_get(since, datetime.now())

    def get_ohlc(self, symbol: str, timeframe: str, count: int = 300):
        return mt5.copy_rates_from_pos(symbol, TIMEFRAMES[timeframe], 0, count)

    def get_open_positions(self, symbol: str = None):
        return mt5.positions_get(symbol=symbol) if symbol else mt5.positions_get()

    def symbol_info(self, symbol: str):
        info = mt5.symbol_info(symbol)
        if info and not info.visible:
            mt5.symbol_select(symbol, True)
            info = mt5.symbol_info(symbol)
        return info

    def open_position(self, order: Order) -> bool:
        tick = mt5.symbol_info_tick(order.symbol)
        if tick is None:
            return False
        is_buy = order.side == "buy"
        req = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": order.symbol,
            "volume": order.volume,
            "type": mt5.ORDER_TYPE_BUY if is_buy else mt5.ORDER_TYPE_SELL,
            "price": tick.ask if is_buy else tick.bid,
            "sl": order.sl,
            "tp": order.tp,
            "deviation": 20,
            "magic": self.cfg.get("magic_number", 20261130),
            "comment": order.comment[:31],
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        result = mt5.order_send(req)
        return result is not None and result.retcode == mt5.TRADE_RETCODE_DONE

    def close_all(self, symbol: str = None):
        for pos in self.get_open_positions(symbol):
            tick = mt5.symbol_info_tick(pos.symbol)
            is_buy = pos.type == mt5.POSITION_TYPE_BUY
            req = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": pos.symbol, "position": pos.ticket,
                "volume": pos.volume,
                "type": mt5.ORDER_TYPE_SELL if is_buy else mt5.ORDER_TYPE_BUY,
                "price": tick.bid if is_buy else tick.ask,
                "deviation": 20, "magic": pos.magic,
                "comment": "bot_close", "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            mt5.order_send(req)

    def disconnect(self):
        mt5.shutdown()
