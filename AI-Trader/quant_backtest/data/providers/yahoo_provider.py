"""
Yahoo Finance Provider - FREE, No API Key Required

Best for: US Stocks, ETFs, Indices, Basic Crypto
Rate Limit: ~2000 requests/hour
Data: OHLCV, Dividends, Splits, Financials

This is the RECOMMENDED provider for most use cases.
"""

import itertools
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
from dataclasses import dataclass

_DAILY_INTERVALS = frozenset({"1d", "5d", "1wk", "1mo"})
_MIN_4DIGIT_YEAR_SEC = -62135596800   # 0001-01-01T00:00:00
_MAX_4DIGIT_YEAR_SEC = 253402300799   # 9999-12-31T23:59:59


def _round2_series(series) -> List[float]:
    """Vectorized 2-decimal rounding bit-identical to Python's round(float(x), 2)."""
    import numpy as np

    f64 = series.to_numpy(dtype=np.float64, copy=False, na_value=np.nan)
    if f64.size == 0:
        return []

    rounded = np.round(f64, 2)
    abs_x = np.abs(f64)
    with np.errstate(invalid="ignore"):
        over = abs_x > 1e12
        in_mid = (abs_x >= 1e-4) & (~over)
        suspect = over
        if np.any(in_mid):
            mid_vals = f64[in_mid] * 100.0
            frac = np.abs(mid_vals - np.floor(mid_vals))
            suspect_mid = np.abs(frac - 0.5) < 1e-6
            if np.any(suspect_mid):
                suspect = in_mid
                suspect[in_mid] = suspect_mid

    out = rounded.tolist()
    if np.any(suspect):
        for idx in np.flatnonzero(suspect).tolist():
            out[idx] = round(float(f64[idx]), 2)
    return out


def _format_dates_fast(index, daily: bool) -> List[str]:
    """Format DatetimeIndex timestamps as YYYY-MM-DD or YYYY-MM-DD HH:MM:SS."""
    n = len(index)
    if n == 0:
        return []

    fmt = "%Y-%m-%d" if daily else "%Y-%m-%d %H:%M:%S"
    try:
        import numpy as np
        import pandas as pd
    except ImportError:
        return [ts.strftime(fmt) for ts in index]

    if not isinstance(index, pd.DatetimeIndex) or index.hasnans:
        if hasattr(index, "strftime"):
            return index.strftime(fmt).tolist()
        return [ts.strftime(fmt) for ts in index]

    naive = index.tz_localize(None) if index.tz is not None else index
    secs = naive.as_unit("s").to_numpy().view(np.int64)
    if int(secs.min()) < _MIN_4DIGIT_YEAR_SEC or int(secs.max()) > _MAX_4DIGIT_YEAR_SEC:
        return naive.strftime(fmt).tolist()

    # Proleptic Gregorian civil date from Unix days (Hinnant algorithm)
    days = secs // 86400
    z = days + 719468
    era = np.where(z >= 0, z, z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + np.where(mp < 10, 3, -9)
    y = y + (m <= 2)

    if daily:
        buf = np.empty((n, 10), dtype=np.uint8)
        buf[:, 0] = 48 + (y // 1000)
        buf[:, 1] = 48 + ((y // 100) % 10)
        buf[:, 2] = 48 + ((y // 10) % 10)
        buf[:, 3] = 48 + (y % 10)
        buf[:, 4] = 45
        buf[:, 5] = 48 + (m // 10)
        buf[:, 6] = 48 + (m % 10)
        buf[:, 7] = 45
        buf[:, 8] = 48 + (d // 10)
        buf[:, 9] = 48 + (d % 10)
        return list(map(bytes.decode, buf.view("S10").ravel().tolist()))

    rem = secs - days * 86400
    hours = rem // 3600
    mins = (rem % 3600) // 60
    sec = rem % 60

    buf = np.empty((n, 19), dtype=np.uint8)
    buf[:, 0] = 48 + (y // 1000)
    buf[:, 1] = 48 + ((y // 100) % 10)
    buf[:, 2] = 48 + ((y // 10) % 10)
    buf[:, 3] = 48 + (y % 10)
    buf[:, 4] = 45
    buf[:, 5] = 48 + (m // 10)
    buf[:, 6] = 48 + (m % 10)
    buf[:, 7] = 45
    buf[:, 8] = 48 + (d // 10)
    buf[:, 9] = 48 + (d % 10)
    buf[:, 10] = 32
    buf[:, 11] = 48 + (hours // 10)
    buf[:, 12] = 48 + (hours % 10)
    buf[:, 13] = 58
    buf[:, 14] = 48 + (mins // 10)
    buf[:, 15] = 48 + (mins % 10)
    buf[:, 16] = 58
    buf[:, 17] = 48 + (sec // 10)
    buf[:, 18] = 48 + (sec % 10)
    return list(map(bytes.decode, buf.view("S19").ravel().tolist()))


def _dataframe_to_records(
    df,
    date_key: str,
    daily: bool,
    include_actions: bool = False,
) -> List[dict]:
    """Convert an OHLCV DataFrame to records using column-level extraction."""
    if df.empty:
        return []

    import numpy as np

    dates = _format_dates_fast(df.index, daily=daily)
    n = len(dates)
    opens = _round2_series(df["Open"])
    highs = _round2_series(df["High"])
    lows = _round2_series(df["Low"])
    closes = _round2_series(df["Close"])

    vol_arr = df["Volume"].to_numpy(copy=False)
    if vol_arr.dtype == np.int64:
        vols = vol_arr.tolist()
    else:
        vols = vol_arr.astype(np.int64).tolist()

    if include_actions:
        cols = df.columns
        if "Dividends" in cols:
            divs = (
                df["Dividends"]
                .to_numpy(dtype=np.float64, copy=False, na_value=np.nan)
                .tolist()
            )
        else:
            divs = itertools.repeat(0.0, n)

        if "Stock Splits" in cols:
            splits = (
                df["Stock Splits"]
                .to_numpy(dtype=np.float64, copy=False, na_value=np.nan)
                .tolist()
            )
        else:
            splits = itertools.repeat(0.0, n)
        return [
            {
                "date": dt,
                "open": op,
                "high": hi,
                "low": lo,
                "close": cl,
                "volume": vol,
                "dividends": dv,
                "stock_splits": sp,
            }
            for dt, op, hi, lo, cl, vol, dv, sp in zip(
                dates, opens, highs, lows, closes, vols, divs, splits
            )
        ]

    return [
        {
            "datetime": dt,
            "open": op,
            "high": hi,
            "low": lo,
            "close": cl,
            "volume": vol,
        }
        for dt, op, hi, lo, cl, vol in zip(dates, opens, highs, lows, closes, vols)
    ]


@dataclass
class StockInfo:
    """Stock information container."""
    symbol: str
    name: str
    sector: str
    industry: str
    market_cap: float
    pe_ratio: float
    dividend_yield: float
    fifty_two_week_high: float
    fifty_two_week_low: float
    avg_volume: float


class YahooFinanceProvider:
    """
    Yahoo Finance data provider.

    FREE - No API key required!

    Usage:
        provider = YahooFinanceProvider()

        # Get historical data
        data = provider.get_historical("AAPL", "2023-01-01", "2024-01-01")

        # Get real-time quote
        quote = provider.get_quote("AAPL")

        # Get multiple stocks
        data = provider.get_multiple(["AAPL", "GOOGL", "MSFT"], "2023-01-01")
    """

    def __init__(self):
        """Initialize Yahoo Finance provider."""
        self._yf = None
        self._check_dependency()

    def _check_dependency(self):
        """Check if yfinance is installed."""
        try:
            import yfinance as yf
            self._yf = yf
        except ImportError:
            raise ImportError(
                "yfinance not installed. Install with: pip install yfinance"
            )

    def get_historical(
        self,
        symbol: str,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime] = None,
        interval: str = "1d",
    ) -> List[dict]:
        """
        Get historical OHLCV data.

        Args:
            symbol: Stock ticker (e.g., "AAPL")
            start_date: Start date (YYYY-MM-DD or datetime)
            end_date: End date (defaults to today)
            interval: Data interval - 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo

        Returns:
            List of OHLCV dictionaries
        """
        if end_date is None:
            end_date = datetime.now()

        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, "%Y-%m-%d")
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, "%Y-%m-%d")

        ticker = self._yf.Ticker(symbol)
        df = ticker.history(start=start_date, end=end_date, interval=interval)

        return _dataframe_to_records(
            df,
            date_key="date",
            daily=interval in _DAILY_INTERVALS,
            include_actions=True,
        )

    def get_intraday(
        self,
        symbol: str,
        period: str = "1d",
        interval: str = "5m",
    ) -> List[dict]:
        """
        Get intraday data.

        Args:
            symbol: Stock ticker
            period: How far back - 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
            interval: Data interval - 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h

        Returns:
            List of OHLCV dictionaries with timestamps
        """
        ticker = self._yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)

        return _dataframe_to_records(
            df,
            date_key="datetime",
            daily=False,
            include_actions=False,
        )

    def get_quote(self, symbol: str) -> dict:
        """
        Get real-time quote for a symbol.

        Args:
            symbol: Stock ticker

        Returns:
            Dictionary with current quote data
        """
        ticker = self._yf.Ticker(symbol)
        info = ticker.info

        return {
            "symbol": symbol,
            "price": info.get("currentPrice") or info.get("regularMarketPrice", 0),
            "change": info.get("regularMarketChange", 0),
            "change_percent": info.get("regularMarketChangePercent", 0),
            "volume": info.get("regularMarketVolume", 0),
            "avg_volume": info.get("averageVolume", 0),
            "market_cap": info.get("marketCap", 0),
            "pe_ratio": info.get("trailingPE", 0),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh", 0),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow", 0),
            "open": info.get("regularMarketOpen", 0),
            "high": info.get("regularMarketDayHigh", 0),
            "low": info.get("regularMarketDayLow", 0),
            "previous_close": info.get("regularMarketPreviousClose", 0),
        }

    def get_multiple(
        self,
        symbols: List[str],
        start_date: Union[str, datetime],
        end_date: Union[str, datetime] = None,
        interval: str = "1d",
    ) -> Dict[str, List[dict]]:
        """
        Get historical data for multiple symbols.

        Args:
            symbols: List of tickers
            start_date: Start date
            end_date: End date (defaults to today)
            interval: Data interval

        Returns:
            Dictionary of symbol -> OHLCV list
        """
        result = {}

        for symbol in symbols:
            try:
                data = self.get_historical(symbol, start_date, end_date, interval)
                if data:
                    result[symbol] = data
            except Exception as e:
                print(f"Error fetching {symbol}: {e}")

            # Small delay to avoid rate limiting
            time.sleep(0.1)

        return result

    def get_stock_info(self, symbol: str) -> StockInfo:
        """
        Get detailed stock information.

        Args:
            symbol: Stock ticker

        Returns:
            StockInfo object
        """
        ticker = self._yf.Ticker(symbol)
        info = ticker.info

        return StockInfo(
            symbol=symbol,
            name=info.get("longName", info.get("shortName", symbol)),
            sector=info.get("sector", "N/A"),
            industry=info.get("industry", "N/A"),
            market_cap=info.get("marketCap", 0),
            pe_ratio=info.get("trailingPE", 0),
            dividend_yield=info.get("dividendYield", 0) or 0,
            fifty_two_week_high=info.get("fiftyTwoWeekHigh", 0),
            fifty_two_week_low=info.get("fiftyTwoWeekLow", 0),
            avg_volume=info.get("averageVolume", 0),
        )

    def get_financials(self, symbol: str) -> dict:
        """
        Get financial statements.

        Args:
            symbol: Stock ticker

        Returns:
            Dictionary with income statement, balance sheet, cash flow
        """
        ticker = self._yf.Ticker(symbol)

        result = {
            "income_statement": {},
            "balance_sheet": {},
            "cash_flow": {},
        }

        # Income Statement
        try:
            income = ticker.financials
            if income is not None and not income.empty:
                result["income_statement"] = income.to_dict()
        except:
            pass

        # Balance Sheet
        try:
            balance = ticker.balance_sheet
            if balance is not None and not balance.empty:
                result["balance_sheet"] = balance.to_dict()
        except:
            pass

        # Cash Flow
        try:
            cash = ticker.cashflow
            if cash is not None and not cash.empty:
                result["cash_flow"] = cash.to_dict()
        except:
            pass

        return result

    def get_recommendations(self, symbol: str) -> List[dict]:
        """
        Get analyst recommendations.

        Args:
            symbol: Stock ticker

        Returns:
            List of recommendation dictionaries
        """
        ticker = self._yf.Ticker(symbol)

        try:
            recs = ticker.recommendations
            if recs is not None and not recs.empty:
                return recs.tail(10).to_dict("records")
        except:
            pass

        return []

    def search_symbols(self, query: str) -> List[dict]:
        """
        Search for symbols by name or ticker.

        Args:
            query: Search query

        Returns:
            List of matching symbols
        """
        # yfinance doesn't have native search, use Ticker lookup
        try:
            ticker = self._yf.Ticker(query.upper())
            info = ticker.info
            if info.get("symbol"):
                return [{
                    "symbol": info.get("symbol"),
                    "name": info.get("longName", info.get("shortName", "")),
                    "type": info.get("quoteType", ""),
                    "exchange": info.get("exchange", ""),
                }]
        except:
            pass

        return []


# Popular US Stock Lists
US_STOCKS = {
    "mega_cap": ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B"],
    "tech": ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "AMD", "INTC", "CRM"],
    "finance": ["JPM", "BAC", "WFC", "GS", "MS", "C", "BLK", "SCHW", "AXP", "V"],
    "healthcare": ["JNJ", "UNH", "PFE", "ABBV", "MRK", "TMO", "ABT", "DHR", "BMY", "LLY"],
    "consumer": ["WMT", "HD", "PG", "KO", "PEP", "COST", "MCD", "NKE", "SBUX", "TGT"],
    "industrial": ["CAT", "BA", "HON", "UPS", "RTX", "GE", "MMM", "DE", "LMT", "UNP"],
    "energy": ["XOM", "CVX", "COP", "SLB", "EOG", "MPC", "PSX", "VLO", "OXY", "KMI"],
    "sp500_top20": [
        "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B", "UNH", "JNJ",
        "V", "XOM", "JPM", "PG", "MA", "HD", "CVX", "MRK", "ABBV", "PFE"
    ],
    "nasdaq100_top20": [
        "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "AVGO", "COST", "PEP",
        "ADBE", "CSCO", "NFLX", "CMCSA", "AMD", "INTC", "QCOM", "TXN", "INTU", "AMGN"
    ],
    "etfs": ["SPY", "QQQ", "IWM", "DIA", "VTI", "VOO", "VEA", "VWO", "BND", "GLD"],
}


def get_stock_list(category: str) -> List[str]:
    """Get a predefined list of stocks by category."""
    return US_STOCKS.get(category, [])
