"""Contract equivalence, rounding exactness, and edge-case tests for Yahoo provider."""

import math
import struct
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from quant_backtest.data.providers.yahoo_provider import (
    YahooFinanceProvider,
    _dataframe_to_records,
    _format_dates_fast,
    _round2_series,
)


def _make_mock_provider(df: pd.DataFrame) -> YahooFinanceProvider:
    provider = object.__new__(YahooFinanceProvider)
    provider._yf = SimpleNamespace(
        Ticker=lambda symbol: SimpleNamespace(history=lambda **kwargs: df)
    )
    return provider


def _reference_historical(df: pd.DataFrame, interval: str = "1d"):
    if df.empty:
        return []
    records = []
    for idx, row in df.iterrows():
        records.append({
            "date": idx.strftime("%Y-%m-%d") if interval in ["1d", "5d", "1wk", "1mo"]
            else idx.strftime("%Y-%m-%d %H:%M:%S"),
            "open": round(float(row["Open"]), 2),
            "high": round(float(row["High"]), 2),
            "low": round(float(row["Low"]), 2),
            "close": round(float(row["Close"]), 2),
            "volume": int(row["Volume"]),
            "dividends": float(row.get("Dividends", 0)),
            "stock_splits": float(row.get("Stock Splits", 0)),
        })
    return records


def _reference_intraday(df: pd.DataFrame):
    if df.empty:
        return []
    records = []
    for idx, row in df.iterrows():
        records.append({
            "datetime": idx.strftime("%Y-%m-%d %H:%M:%S"),
            "open": round(float(row["Open"]), 2),
            "high": round(float(row["High"]), 2),
            "low": round(float(row["Low"]), 2),
            "close": round(float(row["Close"]), 2),
            "volume": int(row["Volume"]),
        })
    return records


def _sample_ohlcv_df(index: pd.Index, include_actions: bool = True) -> pd.DataFrame:
    rng = np.random.default_rng(2027)
    n = len(index)
    close = np.maximum(1.0, 150.0 + np.cumsum(rng.normal(0.0, 1.5, size=n)))
    open_ = close + rng.normal(0.0, 0.5, size=n)
    high = np.maximum(open_, close) + np.abs(rng.normal(0.0, 0.5, size=n))
    low = np.maximum(0.5, np.minimum(open_, close) - np.abs(rng.normal(0.0, 0.5, size=n)))
    vol = rng.integers(10_000, 50_000_000, size=n, dtype=np.int64)
    data = {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": vol}
    if include_actions:
        divs = np.zeros(n, dtype=np.float64)
        if n > 0:
            divs[::5] = 0.25
        splits = np.zeros(n, dtype=np.float64)
        if n > 10:
            splits[10] = 2.0
        data["Dividends"] = divs
        data["Stock Splits"] = splits
    return pd.DataFrame(data, index=index)


class TestYahooProviderEquivalence:
    @pytest.mark.parametrize(
        "index",
        [
            pd.date_range("2024-01-02", periods=30, freq="B", tz="America/New_York"),
            pd.date_range("2024-01-02", periods=30, freq="B", tz="UTC"),
            pd.date_range("2024-01-02", periods=30, freq="B"),
            pd.DatetimeIndex([
                pd.Timestamp("1969-12-31 23:59:59", tz="UTC"),
                pd.Timestamp("1970-01-01 00:00:00", tz="UTC"),
                pd.Timestamp("2024-02-28 23:59:00", tz="UTC"),
                pd.Timestamp("2024-02-29 09:30:00", tz="UTC"),
            ]),
            pd.DatetimeIndex([
                pd.Timestamp("2024-03-10 01:59:00", tz="America/New_York"),
                pd.Timestamp("2024-03-10 03:00:00", tz="America/New_York"),
                pd.Timestamp("2024-11-03 00:59:00-04:00", tz="America/New_York"),
                pd.Timestamp("2024-11-03 01:30:00-04:00", tz="America/New_York"),
                pd.Timestamp("2024-11-03 01:30:00-05:00", tz="America/New_York"),
                pd.Timestamp("2024-11-03 02:00:00-05:00", tz="America/New_York"),
            ]),
        ],
    )
    @pytest.mark.parametrize("interval", ["1d", "5d", "1wk", "1mo", "1h"])
    def test_get_historical_matches_reference_exactly(self, index, interval):
        df = _sample_ohlcv_df(index, include_actions=True)
        provider = _make_mock_provider(df)

        actual = provider.get_historical(
            "AAPL", "2024-01-01", "2025-01-01", interval=interval
        )
        expected = _reference_historical(df, interval=interval)

        assert actual == expected
        if actual:
            expected_keys = {
                "date", "open", "high", "low", "close", "volume",
                "dividends", "stock_splits",
            }
            assert set(actual[0].keys()) == expected_keys
            assert type(actual[0]["open"]) is float
            assert type(actual[0]["volume"]) is int
            assert type(actual[0]["dividends"]) is float
            assert type(actual[0]["stock_splits"]) is float

    def test_get_historical_missing_optional_actions_columns(self):
        index = pd.date_range("2026-01-02", periods=15, freq="B", tz="America/New_York")
        df = _sample_ohlcv_df(index, include_actions=False)
        provider = _make_mock_provider(df)

        actual = provider.get_historical(
            "MSFT", "2026-01-01", "2026-02-01", interval="1d"
        )
        expected = _reference_historical(df, interval="1d")
        assert actual == expected
        assert all(
            rec["dividends"] == 0.0 and rec["stock_splits"] == 0.0
            for rec in actual
        )

    @pytest.mark.parametrize("tz", ["America/New_York", "Asia/Shanghai", None])
    def test_get_intraday_matches_reference_exactly(self, tz):
        index = pd.date_range("2026-01-02 09:30:00", periods=120, freq="5min", tz=tz)
        df = _sample_ohlcv_df(index, include_actions=False)
        provider = _make_mock_provider(df)

        actual = provider.get_intraday("SPY", period="5d", interval="5m")
        expected = _reference_intraday(df)

        assert actual == expected
        assert set(actual[0].keys()) == {
            "datetime", "open", "high", "low", "close", "volume"
        }
        assert type(actual[0]["datetime"]) is str
        assert type(actual[0]["volume"]) is int

    def test_empty_dataframe_returns_empty_list(self):
        empty_df = pd.DataFrame(
            columns=[
                "Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"
            ],
            index=pd.DatetimeIndex([]),
        )
        provider = _make_mock_provider(empty_df)
        assert provider.get_historical("AAPL", "2026-01-01", "2026-01-10") == []
        assert provider.get_intraday("AAPL") == []
        assert _format_dates_fast(pd.DatetimeIndex([]), daily=True) == []
        assert _format_dates_fast(pd.DatetimeIndex([]), daily=False) == []

    def test_nat_and_non_datetime_index_fallback(self):
        nat_idx = pd.DatetimeIndex(["2026-01-02", "NaT", "2026-01-05"])
        df_nat = _sample_ohlcv_df(nat_idx, include_actions=True)
        recs_nat = _dataframe_to_records(
            df_nat, "date", daily=True, include_actions=True
        )
        assert len(recs_nat) == 3
        assert recs_nat[0]["date"] == "2026-01-02"
        assert recs_nat[2]["date"] == "2026-01-05"

        obj_idx = pd.Index([
            pd.Timestamp("2026-01-02").to_pydatetime(),
            pd.Timestamp("2026-01-03").to_pydatetime(),
        ])
        df_obj = _sample_ohlcv_df(obj_idx, include_actions=False)
        assert _dataframe_to_records(
            df_obj, "datetime", daily=False
        ) == _reference_intraday(df_obj)

    def test_non_int64_volume_column_casts_to_int(self):
        index = pd.date_range("2026-01-02", periods=3, freq="B")
        df = pd.DataFrame(
            {
                "Open": [10.0, 11.0, 12.0],
                "High": [11.0, 12.0, 13.0],
                "Low": [9.0, 10.0, 11.0],
                "Close": [10.5, 11.5, 12.5],
                "Volume": np.array([100.7, 200.2, 300.0], dtype=np.float64),
            },
            index=index,
        )
        recs = _dataframe_to_records(df, "date", daily=True, include_actions=True)
        assert [r["volume"] for r in recs] == [100, 200, 300]
        assert all(type(r["volume"]) is int for r in recs)


class TestBankersRoundingExactness:
    def test_round2_matches_python_round_bit_for_bit_on_midpoints_and_specials(self):
        midpoints = np.array(
            [k / 200.0 for k in range(-10000, 10001)], dtype=np.float64
        )
        specials = np.array(
            [
                0.0, -0.0, 1e-18, -1e-18, 0.005, -0.005, 1.005, 2.675, -49.995,
                0.145, 1.255, 35.855, 1e12, 1e13, 1e15, -1e15, np.nan,
                np.inf, -np.inf,
            ],
            dtype=np.float64,
        )
        values = np.concatenate([midpoints, specials])
        s = pd.Series(values)

        actual = _round2_series(s)
        expected = [round(float(x), 2) for x in values]

        assert len(actual) == len(expected)
        for val, got, exp in zip(values, actual, expected):
            assert type(got) is float
            if math.isnan(exp):
                assert math.isnan(got)
            else:
                assert struct.pack("!d", got) == struct.pack("!d", exp), (
                    val, got, exp
                )

    def test_round2_int_series_returns_python_floats(self):
        s = pd.Series(np.array([100, 200, 300], dtype=np.int64))
        actual = _round2_series(s)
        assert actual == [100.0, 200.0, 300.0]
        assert all(type(v) is float for v in actual)
