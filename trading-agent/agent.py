import logging
import time

from .config import TradingConfig
from .exchange import ExchangeClient
from .strategies.base import Signal, Strategy

logger = logging.getLogger(__name__)


class TradingAgent:
    """Core trading agent that ties together exchange access and strategy."""

    def __init__(self, config: TradingConfig, strategy: Strategy):
        self.config = config
        self.strategy = strategy
        self.exchange = ExchangeClient(config)
        self.running = False

    def tick(self) -> Signal:
        """Run one analysis cycle: fetch data, get signal, act."""
        df = self.exchange.fetch_ohlcv()
        signal = self.strategy.analyze(df)
        logger.info(
            "Strategy %s signal: %s | last close: %.2f",
            self.strategy.name,
            signal.value,
            df["close"].iloc[-1],
        )

        if signal == Signal.BUY:
            self._handle_buy()
        elif signal == Signal.SELL:
            self._handle_sell()

        return signal

    def _handle_buy(self):
        position = self.exchange.get_position()
        if position >= self.config.max_position_size:
            logger.info("Already at max position (%.6f), skipping buy", position)
            return
        self.exchange.place_order("buy", self.config.amount)

    def _handle_sell(self):
        position = self.exchange.get_position()
        if position <= 0:
            logger.info("No position to sell, skipping")
            return
        sell_amount = min(position, self.config.amount)
        self.exchange.place_order("sell", sell_amount)

    def run(self):
        """Main loop — poll on the configured interval."""
        self.running = True
        logger.info(
            "Starting agent: strategy=%s symbol=%s interval=%ds dry_run=%s",
            self.strategy.name,
            self.config.symbol,
            self.config.poll_interval,
            self.config.dry_run,
        )

        while self.running:
            try:
                self.tick()
            except Exception:
                logger.exception("Error during tick")
            time.sleep(self.config.poll_interval)

    def stop(self):
        self.running = False
