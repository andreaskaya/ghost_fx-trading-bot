import logging, yaml
from connectors.mt5_connector import MT5Connector
from core.bot import TradingBot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("bot.log"), logging.StreamHandler()],
)

with open("config.yaml", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

BROKERS = {"mt5": MT5Connector}
bot = TradingBot(BROKERS[cfg["broker"]["type"]](cfg["broker"]), cfg)
bot.run()
