"""Entry point: python -m trading-agent"""

import logging
import signal
import sys

from .agent import TradingAgent
from .config import TradingConfig
from .strategies import SMACrossoverStrategy


def main():
    config = TradingConfig()
    logging.basicConfig(
        level=getattr(logging, config.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    strategy = SMACrossoverStrategy(short_window=20, long_window=50)
    agent = TradingAgent(config, strategy)

    def shutdown(_sig, _frame):
        logging.info("Shutting down…")
        agent.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    agent.run()


if __name__ == "__main__":
    main()
