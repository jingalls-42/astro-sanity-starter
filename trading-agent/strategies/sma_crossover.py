import pandas as pd

from .base import Signal, Strategy


class SMACrossoverStrategy(Strategy):
    """Simple Moving Average crossover strategy.

    Generates a BUY signal when the short SMA crosses above the long SMA,
    and a SELL signal when the short SMA crosses below the long SMA.
    """

    def __init__(self, short_window: int = 20, long_window: int = 50):
        self.short_window = short_window
        self.long_window = long_window

    @property
    def name(self) -> str:
        return f"SMA_Crossover({self.short_window},{self.long_window})"

    def analyze(self, df: pd.DataFrame) -> Signal:
        if len(df) < self.long_window + 1:
            return Signal.HOLD

        close = df["close"]
        short_sma = close.rolling(window=self.short_window).mean()
        long_sma = close.rolling(window=self.long_window).mean()

        current_short = short_sma.iloc[-1]
        current_long = long_sma.iloc[-1]
        prev_short = short_sma.iloc[-2]
        prev_long = long_sma.iloc[-2]

        if prev_short <= prev_long and current_short > current_long:
            return Signal.BUY
        elif prev_short >= prev_long and current_short < current_long:
            return Signal.SELL

        return Signal.HOLD
