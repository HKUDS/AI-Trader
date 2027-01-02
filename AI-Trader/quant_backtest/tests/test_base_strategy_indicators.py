"""Tests for BaseStrategy indicator helpers, complexity fixes, and engine binding."""

import math
import random
from types import SimpleNamespace

import pytest

from quant_backtest.strategies.base_strategy import (
    BaseStrategy,
    calculate_atr,
    calculate_bollinger_bands,
    calculate_ema,
    calculate_macd,
    calculate_rsi,
    calculate_sma,
)


def _reference_rsi(prices, period=14):
    if len(prices) < period + 1:
        return None
    gains = []
    losses = []
    for i in range(1, len(prices)):
        change = prices[i] - prices[i - 1]
        if change >= 0:
            gains.append(change)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(change))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def _reference_atr(highs, lows, closes, period=14):
    if len(highs) < period + 1:
        return None
    true_ranges = []
    for i in range(1, len(highs)):
        high_low = highs[i] - lows[i]
        high_close = abs(highs[i] - closes[i - 1])
        low_close = abs(lows[i] - closes[i - 1])
        true_ranges.append(max(high_low, high_close, low_close))
    return sum(true_ranges[-period:]) / period


def _reference_ema(prices, period):
    if len(prices) < period:
        return None
    multiplier = 2.0 / (period + 1)
    ema = sum(prices[:period]) / period
    for i in range(period, len(prices)):
        ema = (prices[i] - ema) * multiplier + ema
    return ema


def _reference_macd(prices, fast_period=12, slow_period=26, signal_period=9):
    macd_series = [
        _reference_ema(prices[:end], fast_period) - _reference_ema(prices[:end], slow_period)
        for end in range(slow_period, len(prices) + 1)
    ]
    macd_line = macd_series[-1]
    signal_line = _reference_ema(macd_series, signal_period)
    return macd_line, signal_line, macd_line - signal_line


class _DummyStrategy(BaseStrategy):
    def on_bar(self, data):
        pass


class TestBaseStrategySetEngine:
    def test_reusing_strategy_across_engines_refreshes_auto_symbols(self):
        strat = _DummyStrategy()
        engine1 = SimpleNamespace(data={"AAPL": []})
        engine2 = SimpleNamespace(data={"MSFT": [], "GOOGL": []})

        strat.set_engine(engine1)
        assert strat.symbols == ["AAPL"]

        strat.set_engine(engine2)
        assert strat.symbols == ["MSFT", "GOOGL"]

    def test_explicit_symbols_preserved_across_engines(self):
        strat = _DummyStrategy(symbols=["NVDA"])
        engine1 = SimpleNamespace(data={"AAPL": []})
        engine2 = SimpleNamespace(data={"MSFT": [], "GOOGL": []})

        strat.set_engine(engine1)
        assert strat.symbols == ["NVDA"]

        strat.set_engine(engine2)
        assert strat.symbols == ["NVDA"]

    def test_manual_symbol_override_after_auto_population_is_respected(self):
        strat = _DummyStrategy()
        engine1 = SimpleNamespace(data={"AAPL": []})
        engine2 = SimpleNamespace(data={"MSFT": []})

        strat.set_engine(engine1)
        assert strat.symbols == ["AAPL"]

        strat.symbols = ["TSLA"]
        strat.set_engine(engine2)
        assert strat.symbols == ["TSLA"]

    def test_inplace_mutation_of_auto_symbols_is_respected(self):
        strat = _DummyStrategy()
        engine1 = SimpleNamespace(data={"AAPL": []})
        engine2 = SimpleNamespace(data={"MSFT": []})

        strat.set_engine(engine1)
        strat.symbols.append("NVDA")
        strat.set_engine(engine2)
        assert strat.symbols == ["AAPL", "NVDA"]

    def test_empty_engine_then_populated_engine(self):
        strat = _DummyStrategy()
        empty_engine = SimpleNamespace(data={})
        populated_engine = SimpleNamespace(data={"SPY": []})

        strat.set_engine(empty_engine)
        assert strat.symbols == []

        strat.set_engine(populated_engine)
        assert strat.symbols == ["SPY"]


class TestIndicatorValidation:
    @pytest.mark.parametrize("bad_period", [0, -1, -14])
    def test_non_positive_periods_raise_value_error(self, bad_period):
        sample = [100.0, 101.0, 102.0, 103.0, 104.0]
        with pytest.raises(ValueError):
            calculate_sma(sample, bad_period)
        with pytest.raises(ValueError):
            calculate_ema(sample, bad_period)
        with pytest.raises(ValueError):
            calculate_rsi(sample, bad_period)
        with pytest.raises(ValueError):
            calculate_bollinger_bands(sample, bad_period)
        with pytest.raises(ValueError):
            calculate_atr(sample, sample, sample, bad_period)

    @pytest.mark.parametrize(
        "fast,slow,signal",
        [
            (0, 26, 9),
            (12, 0, 9),
            (12, 26, 0),
            (-5, 26, 9),
            (12, 26, -1),
            (26, 26, 9),
            (30, 26, 9),
        ],
    )
    def test_macd_invalid_periods_raise_value_error(self, fast, slow, signal):
        prices = [100.0 + i for i in range(60)]
        with pytest.raises(ValueError):
            calculate_macd(prices, fast, slow, signal)

    def test_atr_mismatched_lengths_raise_value_error(self):
        with pytest.raises(ValueError):
            calculate_atr([10.0, 11.0, 12.0], [9.0, 10.0], [9.5, 10.5, 11.5], period=2)
        with pytest.raises(ValueError):
            calculate_atr([10.0, 11.0], [9.0, 10.0, 11.0], [9.5, 10.5, 11.5], period=2)


class TestRSIAndATRExactness:
    def test_rsi_bit_exact_against_full_history_reference(self):
        rng = random.Random(2027)
        prices = [100.0]
        for _ in range(500):
            prices.append(max(1.0, prices[-1] + rng.gauss(0.0, 1.5)))

        for period in (1, 5, 14, 50):
            assert calculate_rsi(prices[:period], period) is None
            for end in range(period + 1, len(prices) + 1, 7):
                actual = calculate_rsi(prices[:end], period)
                expected = _reference_rsi(prices[:end], period)
                assert actual == expected

    def test_rsi_all_gains_all_losses_and_flat_series(self):
        rising = [float(i) for i in range(1, 30)]
        falling = [float(30 - i) for i in range(1, 30)]
        flat = [100.0] * 30

        assert calculate_rsi(rising, 14) == 100.0
        assert calculate_rsi(falling, 14) == 0.0
        assert calculate_rsi(flat, 14) == 100.0
        assert calculate_rsi(flat, 14) == _reference_rsi(flat, 14)

    def test_atr_bit_exact_against_full_history_reference(self):
        rng = random.Random(2027)
        closes, highs, lows = [], [], []
        p = 200.0
        for _ in range(500):
            p = max(1.0, p + rng.gauss(0.0, 2.0))
            up = abs(rng.gauss(0.0, 1.0))
            dn = abs(rng.gauss(0.0, 1.0))
            closes.append(p)
            highs.append(p + up)
            lows.append(max(0.5, p - dn))

        for period in (1, 5, 14, 50):
            assert calculate_atr(highs[:period], lows[:period], closes[:period], period) is None
            for end in range(period + 1, len(closes) + 1, 7):
                actual = calculate_atr(highs[:end], lows[:end], closes[:end], period)
                expected = _reference_atr(highs[:end], lows[:end], closes[:end], period)
                assert actual == expected

    def test_atr_uses_true_range_gaps_not_only_high_minus_low(self):
        # Bar 1: H=105, L=95, C=100 -> TR=10
        # Bar 2: gap down H=85, L=80, C=82 -> max(5, |85-100|=15, |80-100|=20) = 20
        highs = [105.0, 85.0]
        lows = [95.0, 80.0]
        closes = [100.0, 82.0]
        assert calculate_atr(highs, lows, closes, period=1) == 20.0


class TestMACDCalculation:
    def test_macd_matches_true_signal_ema(self):
        rng = random.Random(12345)
        prices = [100.0]
        for _ in range(120):
            prices.append(max(1.0, prices[-1] + rng.gauss(0.05, 1.2)))

        for end in (35, 45, 70, 120):
            actual = calculate_macd(prices[:end], 12, 26, 9)
            expected = _reference_macd(prices[:end], 12, 26, 9)
            assert actual[0] == pytest.approx(expected[0], rel=1e-12, abs=1e-12)
            assert actual[1] == pytest.approx(expected[1], rel=1e-12, abs=1e-12)
            assert actual[2] == pytest.approx(expected[2], rel=1e-12, abs=1e-12)

    def test_macd_signal_is_not_hardcoded_0_9_approximation(self):
        prices = [100.0 + 2.0 * i for i in range(60)]
        macd_line, signal_line, histogram = calculate_macd(prices, 12, 26, 9)
        assert macd_line is not None and signal_line is not None and histogram is not None
        assert math.isclose(histogram, macd_line - signal_line, rel_tol=1e-12, abs_tol=1e-12)
        assert not math.isclose(signal_line, macd_line * 0.9, rel_tol=1e-3)

    def test_macd_bearish_crossover_while_macd_still_positive(self):
        # Strong rally followed by sharp pullback: MACD remains > 0, yet crosses below signal (histogram < 0).
        prices = [100.0 + 3.0 * i for i in range(40)] + [217.0 - 2.0 * i for i in range(1, 15)]
        macd_line, signal_line, histogram = calculate_macd(prices, 12, 26, 9)
        assert macd_line > 0.0
        assert histogram < 0.0
        assert signal_line > macd_line

    def test_macd_constant_series_returns_zeros(self):
        prices = [150.0] * 50
        macd_line, signal_line, histogram = calculate_macd(prices, 12, 26, 9)
        assert macd_line == 0.0
        assert signal_line == 0.0
        assert histogram == 0.0

    def test_macd_signal_period_one_tracks_latest_macd(self):
        prices = [100.0 + math.sin(i * 0.3) * 5.0 for i in range(40)]
        macd_line, signal_line, histogram = calculate_macd(prices, 5, 15, 1)
        assert math.isclose(signal_line, macd_line, rel_tol=1e-12, abs_tol=1e-12)
        assert math.isclose(histogram, 0.0, abs_tol=1e-12)

    def test_macd_insufficient_history_returns_nones(self):
        assert calculate_macd([100.0] * 34, 12, 26, 9) == (None, None, None)


class TestSMAEMAAndBollinger:
    def test_sma_ema_bollinger_basic_and_short_input(self):
        assert calculate_sma([1.0, 2.0], 3) is None
        assert calculate_sma([1.0, 2.0, 3.0], 3) == 2.0

        assert calculate_ema([1.0, 2.0], 3) is None
        assert calculate_ema([1.0, 2.0, 3.0], 3) == 2.0

        assert calculate_bollinger_bands([1.0, 2.0], 3) == (None, None, None)
        upper, mid, lower = calculate_bollinger_bands([10.0, 10.0, 10.0], 3, 2.0)
        assert upper == 10.0 and mid == 10.0 and lower == 10.0

        # Numerical stability for high price level with tiny spread
        upper_hi, mid_hi, lower_hi = calculate_bollinger_bands(
            [100000.01, 100000.02, 100000.03], 3, 2.0
        )
        assert math.isclose(mid_hi, 100000.02, rel_tol=1e-12)
        assert upper_hi > mid_hi > lower_hi
