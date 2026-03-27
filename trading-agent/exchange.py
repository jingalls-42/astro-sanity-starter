import logging
from typing import Optional

import ccxt
import pandas as pd

from .config import TradingConfig

logger = logging.getLogger(__name__)


class ExchangeClient:
    """Wrapper around ccxt exchange for fetching data and placing orders."""

    def __init__(self, config: TradingConfig):
        self.config = config
        exchange_class = getattr(ccxt, config.exchange_name)
        self.exchange = exchange_class(
            {
                "apiKey": config.api_key,
                "secret": config.api_secret,
                "enableRateLimit": True,
            }
        )
        if config.dry_run:
            self.exchange.set_sandbox_mode(True)
            logger.info("Exchange running in sandbox/dry-run mode")

    def fetch_ohlcv(self, limit: int = 100) -> pd.DataFrame:
        """Fetch OHLCV candle data and return as a DataFrame."""
        raw = self.exchange.fetch_ohlcv(
            self.config.symbol, self.config.timeframe, limit=limit
        )
        df = pd.DataFrame(
            raw, columns=["timestamp", "open", "high", "low", "close", "volume"]
        )
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        return df

    def get_balance(self, currency: str = "USDT") -> float:
        balance = self.exchange.fetch_balance()
        return float(balance.get("free", {}).get(currency, 0))

    def get_position(self, symbol: Optional[str] = None) -> float:
        """Return current position size for the base asset."""
        symbol = symbol or self.config.symbol
        base = symbol.split("/")[0]
        balance = self.exchange.fetch_balance()
        return float(balance.get("free", {}).get(base, 0))

    def place_order(self, side: str, amount: float) -> dict:
        """Place a market order. Returns the order result dict."""
        if self.config.dry_run:
            logger.info(
                "[DRY RUN] Would place %s order for %.6f %s",
                side,
                amount,
                self.config.symbol,
            )
            return {"dry_run": True, "side": side, "amount": amount}

        order = self.exchange.create_market_order(
            self.config.symbol, side, amount
        )
        logger.info(
            "Placed %s order: id=%s amount=%.6f", side, order["id"], amount
        )
        return order
