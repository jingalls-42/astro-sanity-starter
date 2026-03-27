import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class TradingConfig:
    exchange_name: str = os.getenv("EXCHANGE_NAME", "binance")
    api_key: str = os.getenv("EXCHANGE_API_KEY", "")
    api_secret: str = os.getenv("EXCHANGE_API_SECRET", "")
    symbol: str = os.getenv("TRADING_SYMBOL", "BTC/USDT")
    timeframe: str = os.getenv("TRADING_TIMEFRAME", "1h")
    amount: float = float(os.getenv("TRADING_AMOUNT", "0.001"))
    max_position_size: float = float(os.getenv("MAX_POSITION_SIZE", "0.01"))
    stop_loss_pct: float = float(os.getenv("STOP_LOSS_PCT", "2.0"))
    take_profit_pct: float = float(os.getenv("TAKE_PROFIT_PCT", "4.0"))
    dry_run: bool = os.getenv("DRY_RUN", "true").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    poll_interval: int = int(os.getenv("POLL_INTERVAL_SECONDS", "60"))
