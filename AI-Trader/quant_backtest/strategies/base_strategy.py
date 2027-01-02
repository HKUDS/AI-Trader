"""
Base Strategy class - Abstract base for all trading strategies.

Extend this class to create custom trading strategies. Override the
`on_bar()` method to implement your trading logic.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, TYPE_CHECKING
from dataclasses import dataclass, field

if TYPE_CHECKING:
    from ..core.backtest_engine import BacktestEngine, MarketData


class BaseStrategy(ABC):
    """
    Abstract base class for trading strategies.

    To create a custom strategy:
    1. Inherit from BaseStrategy
    2. Define your parameters in __init__
    3. Override on_bar() with your trading logic
    4. Optionally override initialize() and finalize()

    Example:
        ```python
        class MyStrategy(BaseStrategy):
            def __init__(self, lookback: int = 20):
                super().__init__()
                self.lookback = lookback

            def on_bar(self, data: MarketData):
                for symbol in self.symbols:
                    prices = self.get_historical_prices(symbol, self.lookback)
                    if len(prices) < self.lookback:
                        continue

                    # Your trading logic here
                    avg_price = sum(prices) / len(prices)
                    current_price = data.get_price(symbol)

                    if current_price < avg_price * 0.95:
                        self.buy(symbol, amount=10000)
                    elif current_price > avg_price * 1.05:
                        self.sell(symbol, percent=100)
        ```
    """

    def __init__(self, symbols: Optional[List[str]] = None):
        """
        Initialize the strategy.

        Args:
            symbols: List of symbols to trade (if None, trades all available)
        """
        self._engine: Optional["BacktestEngine"] = None
        self.symbols = list(symbols) if symbols else []
        self._auto_symbols: bool = False
        self._last_auto_symbols: Optional[List[str]] = None
        self._initialized = False

    def set_engine(self, engine: "BacktestEngine") -> None:
        """Set the backtesting engine (called internally)."""
        self._engine = engine
        if not self.symbols or (
            self._auto_symbols and self.symbols == self._last_auto_symbols
        ):
            self.symbols = list(engine.data.keys())
            self._last_auto_symbols = list(self.symbols)
            self._auto_symbols = True
        else:
            self._auto_symbols = False

    @property
    def engine(self) -> "BacktestEngine":
        """Get the backtesting engine."""
        if self._engine is None:
            raise RuntimeError("Strategy not attached to an engine")
        return self._engine

    @property
    def portfolio(self):
        """Get the portfolio."""
        return self.engine.portfolio

    @property
    def cash(self) -> float:
        """Get available cash."""
        return self.portfolio.cash

    @property
    def equity(self) -> float:
        """Get total portfolio equity."""
        return self.portfolio.total_equity

    def get_position(self, symbol: str) -> float:
        """Get current position quantity for a symbol."""
        return self.portfolio.get_position_quantity(symbol)

    def has_position(self, symbol: str) -> bool:
        """Check if we have a position in a symbol."""
        return self.get_position(symbol) > 0

    def get_historical_data(self, symbol: str, lookback: int = 100) -> List[dict]:
        """
        Get historical OHLCV data for a symbol.

        Args:
            symbol: Ticker symbol
            lookback: Number of bars to retrieve

        Returns:
            List of OHLCV dictionaries
        """
        return self.engine.get_historical_data(symbol, lookback)

    def get_historical_prices(self, symbol: str, lookback: int = 100,
                              price_type: str = "close") -> List[float]:
        """
        Get historical prices for a symbol.

        Args:
            symbol: Ticker symbol
            lookback: Number of prices to retrieve
            price_type: Type of price (open, high, low, close)

        Returns:
            List of prices
        """
        data = self.get_historical_data(symbol, lookback)
        return [d.get(price_type, 0) for d in data]

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol."""
        return self.engine.get_current_price(symbol)

    # ==================== Order Methods ====================

    def buy(
        self,
        symbol: str,
        quantity: Optional[float] = None,
        amount: Optional[float] = None,
    ):
        """
        Place a market buy order.

        Args:
            symbol: Ticker symbol
            quantity: Number of shares (mutually exclusive with amount)
            amount: Dollar amount to invest
        """
        return self.engine.buy(symbol, quantity=quantity, amount=amount)

    def sell(
        self,
        symbol: str,
        quantity: Optional[float] = None,
        percent: Optional[float] = None,
    ):
        """
        Place a market sell order.

        Args:
            symbol: Ticker symbol
            quantity: Number of shares (mutually exclusive with percent)
            percent: Percentage of position to sell (0-100)
        """
        return self.engine.sell(symbol, quantity=quantity, percent=percent)

    def close_position(self, symbol: str):
        """Close entire position in a symbol."""
        return self.sell(symbol, percent=100)

    def close_all_positions(self):
        """Close all open positions."""
        for symbol in list(self.portfolio.positions.keys()):
            self.close_position(symbol)

    # ==================== Signal Recording ====================

    def record_signal(self, signal_type: str, symbol: str, details: dict = None):
        """Record a signal for later analysis."""
        self.engine.record_signal(signal_type, symbol, details)

    # ==================== Lifecycle Methods ====================

    def initialize(self) -> None:
        """
        Called once before the backtest starts.
        Override to set up indicators, state, etc.
        """
        self._initialized = True

    @abstractmethod
    def on_bar(self, data: "MarketData") -> None:
        """
        Called on each bar of data.
        Override this method with your trading logic.

        Args:
            data: MarketData object with current prices
        """
        pass

    def finalize(self) -> None:
        """
        Called once after the backtest completes.
        Override to clean up resources, calculate final stats, etc.
        """
        pass

    # ==================== Utility Methods ====================

    def get_parameters(self) -> dict:
        """
        Get strategy parameters as a dictionary.
        Override to include custom parameters.
        """
        return {
            "symbols": self.symbols,
        }

    @classmethod
    def get_parameter_info(cls) -> Dict[str, dict]:
        """
        Get information about strategy parameters for UI.
        Override to provide parameter metadata.

        Returns:
            Dictionary of parameter_name -> {type, default, min, max, description}
        """
        return {}

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.get_parameters()})"


# ==================== Technical Indicator Helpers ====================

def calculate_sma(prices: List[float], period: int) -> Optional[float]:
    """Calculate Simple Moving Average."""
    if period <= 0:
        raise ValueError("period must be positive")
    if len(prices) < period:
        return None
    return sum(prices[-period:]) / period


def calculate_ema(prices: List[float], period: int) -> Optional[float]:
    """Calculate Exponential Moving Average."""
    if period <= 0:
        raise ValueError("period must be positive")
    n = len(prices)
    if n < period:
        return None

    multiplier = 2.0 / (period + 1)
    ema = sum(prices[:period]) / period  # Start with SMA

    for i in range(period, n):
        ema = (prices[i] - ema) * multiplier + ema

    return ema


def calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
    """Calculate Relative Strength Index."""
    if period <= 0:
        raise ValueError("period must be positive")
    n = len(prices)
    if n < period + 1:
        return None

    total_gain = 0.0
    total_loss = 0.0
    prev = prices[n - period - 1]
    for cur in prices[n - period:]:
        change = cur - prev
        if change > 0.0:
            total_gain += change
        elif change < 0.0:
            total_loss -= change
        prev = cur

    avg_gain = total_gain / period
    avg_loss = total_loss / period

    if avg_loss == 0.0:
        return 100.0

    rs = avg_gain / avg_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))

    return rsi


def calculate_macd(
    prices: List[float],
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
) -> tuple:
    """
    Calculate MACD (Moving Average Convergence Divergence).

    Returns:
        Tuple of (macd_line, signal_line, histogram)
    """
    if fast_period <= 0 or slow_period <= 0 or signal_period <= 0:
        raise ValueError("fast_period, slow_period, and signal_period must be positive")
    if fast_period >= slow_period:
        raise ValueError("fast_period must be less than slow_period")

    n = len(prices)
    if n < slow_period + signal_period:
        return None, None, None

    fast_mult = 2.0 / (fast_period + 1)
    slow_mult = 2.0 / (slow_period + 1)
    signal_mult = 2.0 / (signal_period + 1)

    # Seed fast EMA at fast_period, then advance through slow_period - 1
    fast_ema = sum(prices[:fast_period]) / fast_period
    for i in range(fast_period, slow_period):
        fast_ema = (prices[i] - fast_ema) * fast_mult + fast_ema

    # At index slow_period - 1, slow EMA starts as SMA of first slow_period prices
    slow_ema = sum(prices[:slow_period]) / slow_period
    macd_line = fast_ema - slow_ema

    # Seed signal EMA with the SMA of the first signal_period MACD values
    signal_sum = macd_line
    for i in range(slow_period, slow_period + signal_period - 1):
        price = prices[i]
        fast_ema = (price - fast_ema) * fast_mult + fast_ema
        slow_ema = (price - slow_ema) * slow_mult + slow_ema
        macd_line = fast_ema - slow_ema
        signal_sum += macd_line

    signal_line = signal_sum / signal_period

    # Update MACD and signal EMA through the latest price
    for i in range(slow_period + signal_period - 1, n):
        price = prices[i]
        fast_ema = (price - fast_ema) * fast_mult + fast_ema
        slow_ema = (price - slow_ema) * slow_mult + slow_ema
        macd_line = fast_ema - slow_ema
        signal_line = (macd_line - signal_line) * signal_mult + signal_line

    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram


def calculate_bollinger_bands(
    prices: List[float],
    period: int = 20,
    std_dev: float = 2.0,
) -> tuple:
    """
    Calculate Bollinger Bands.

    Returns:
        Tuple of (upper_band, middle_band, lower_band)
    """
    if period <= 0:
        raise ValueError("period must be positive")
    if len(prices) < period:
        return None, None, None

    window = prices[-period:]
    sma = sum(window) / period

    # Calculate standard deviation
    variance = sum((p - sma) ** 2 for p in window) / period
    std = variance ** 0.5

    upper = sma + (std_dev * std)
    lower = sma - (std_dev * std)

    return upper, sma, lower


def calculate_atr(
    highs: List[float],
    lows: List[float],
    closes: List[float],
    period: int = 14,
) -> Optional[float]:
    """Calculate Average True Range."""
    if period <= 0:
        raise ValueError("period must be positive")
    n = len(highs)
    if not (n == len(lows) == len(closes)):
        raise ValueError("highs, lows, and closes must have the same length")
    if n < period + 1:
        return None

    total_tr = 0.0
    for i in range(n - period, n):
        high = highs[i]
        low = lows[i]
        prev_close = closes[i - 1]
        high_low = high - low
        high_close = abs(high - prev_close)
        low_close = abs(low - prev_close)
        total_tr += max(high_low, high_close, low_close)

    return total_tr / period
