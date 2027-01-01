import math
import unittest
from datetime import date, datetime

import pandas as pd

from quant_backtest.core import BacktestEngine
from quant_backtest.core.metrics import PerformanceMetrics
from quant_backtest.strategies.base_strategy import BaseStrategy


class _BuyOnceStrategy(BaseStrategy):
    def __init__(self, symbol: str, quantity: float = 1.0):
        super().__init__(symbols=[symbol])
        self._symbol = symbol
        self._quantity = quantity
        self._bought = False

    def initialize(self) -> None:
        super().initialize()
        self._bought = False

    def on_bar(self, data) -> None:
        if not self._bought and data.get_price(self._symbol) is not None:
            self.buy(self._symbol, quantity=self._quantity)
            self._bought = True


class TestBacktestEngineDataLoading(unittest.TestCase):
    def test_load_data_from_df_preserves_multiple_symbols_and_updates(self):
        engine = BacktestEngine()
        df_aapl = pd.DataFrame([
            {
                "Date": "2025-01-02",
                "Open": 100.0,
                "High": 102.0,
                "Low": 99.0,
                "Close": 101.0,
                "Volume": 1000,
            },
            {
                "Date": "2025-01-03",
                "Open": 101.0,
                "High": 104.0,
                "Low": 100.0,
                "Close": 103.0,
                "Volume": 1200,
            },
        ])
        df_googl = pd.DataFrame([
            {
                "Date": "2025-01-02",
                "Open": 140.0,
                "High": 143.0,
                "Low": 139.0,
                "Close": 142.0,
                "Volume": 2000,
            },
            {
                "Date": "2025-01-06",
                "Open": 142.0,
                "High": 145.0,
                "Low": 141.0,
                "Close": 144.0,
                "Volume": 2500,
            },
        ])

        engine.load_data_from_df(df_aapl, "AAPL")
        engine.load_data_from_df(df_googl, "GOOGL")

        self.assertEqual(sorted(engine.data.keys()), ["AAPL", "GOOGL"])
        self.assertEqual(len(engine.data["AAPL"]), 2)
        self.assertEqual(len(engine.data["GOOGL"]), 2)
        self.assertEqual(
            engine.timestamps,
            [datetime(2025, 1, 2), datetime(2025, 1, 3), datetime(2025, 1, 6)],
        )

        # Updating an existing symbol must not drop other loaded symbols.
        df_aapl_updated = pd.DataFrame([
            {
                "Date": "2025-01-03",
                "Open": 101.0,
                "High": 106.0,
                "Low": 100.0,
                "Close": 105.0,
                "Volume": 1500,
            },
        ])
        engine.load_data_from_df(df_aapl_updated, "AAPL")

        self.assertEqual(sorted(engine.data.keys()), ["AAPL", "GOOGL"])
        self.assertEqual(len(engine.data["AAPL"]), 1)
        self.assertEqual(engine.data["AAPL"][0]["close"], 105.0)
        self.assertEqual(len(engine.data["GOOGL"]), 2)

    def test_load_data_from_df_handles_nan_values_and_datetime_index(self):
        engine = BacktestEngine()
        df = pd.DataFrame(
            {
                "Open": [100.0, float("nan")],
                "High": [102.0, 105.0],
                "Low": [99.0, 101.0],
                "Close": [101.0, 104.0],
                "Volume": [1000, 2000],
            },
            index=pd.to_datetime(["2025-01-02", "2025-01-03"]),
        )

        engine.load_data_from_df(df, "MSFT")

        self.assertEqual(len(engine.data["MSFT"]), 2)
        self.assertEqual(engine.data["MSFT"][1]["open"], 0.0)
        self.assertEqual(engine.data["MSFT"][1]["close"], 104.0)

    def test_load_data_accepts_date_objects_and_mixed_iso_utc_strings(self):
        engine = BacktestEngine()
        engine.load_data({
            "AAPL": [
                {"date": date(2025, 1, 2), "close": 100.0},
                {"date": "2025-01-03T00:00:00Z", "close": 102.0},
            ]
        })

        self.assertEqual(len(engine.data["AAPL"]), 2)
        self.assertEqual(
            engine.timestamps,
            [datetime(2025, 1, 2), datetime(2025, 1, 3)],
        )

    def test_run_clears_stale_pending_orders(self):
        engine = BacktestEngine(initial_cash=10000.0)
        engine.load_data({
            "AAPL": [
                {"date": "2025-01-02", "close": 100.0},
                {"date": "2025-01-03", "close": 105.0},
            ]
        })
        engine.set_strategy(_BuyOnceStrategy("AAPL", quantity=1))
        # Simulate stale pending orders left over before run()
        from quant_backtest.core.order import Order, OrderSide

        engine._pending_orders.append(
            Order(symbol="AAPL", side=OrderSide.BUY, quantity=5)
        )

        result = engine.run()
        # Only the single order generated on bar 0 should execute, not the stale order.
        self.assertEqual(len(result.get_trades()), 1)
        self.assertEqual(result.get_trades()[0]["filled_quantity"], 1)


class TestPerformanceMetrics(unittest.TestCase):
    def test_monthly_returns_include_inter_month_gains_and_reconcile(self):
        metrics = PerformanceMetrics([
            (datetime(2025, 1, 2), 100000.0),
            (datetime(2025, 1, 31), 100000.0),
            (datetime(2025, 2, 3), 110000.0),
            (datetime(2025, 2, 28), 110000.0),
            (datetime(2025, 3, 3), 121000.0),
            (datetime(2025, 3, 31), 121000.0),
        ])

        self.assertEqual(metrics.monthly_returns, {
            "2025-01": 0.0,
            "2025-02": 10.0,
            "2025-03": 10.0,
        })
        compounded = 1.0
        for ret_pct in metrics.monthly_returns.values():
            compounded *= 1.0 + ret_pct / 100.0
        self.assertAlmostEqual(
            (compounded - 1.0) * 100.0, metrics.total_return, places=6
        )

    def test_monthly_returns_include_full_wipeout_month(self):
        metrics = PerformanceMetrics([
            (datetime(2025, 1, 2), 100000.0),
            (datetime(2025, 1, 31), 100000.0),
            (datetime(2025, 2, 3), 110000.0),
            (datetime(2025, 2, 28), 110000.0),
            (datetime(2025, 3, 3), 0.0),
        ])

        self.assertEqual(metrics.monthly_returns, {
            "2025-01": 0.0,
            "2025-02": 10.0,
            "2025-03": -100.0,
        })

    def test_annualized_return_stays_real_on_wipeout_and_negative_equity(self):
        zero_metrics = PerformanceMetrics([
            (datetime(2025, 1, 1), 100000.0),
            (datetime(2025, 7, 1), 0.0),
        ])
        self.assertEqual(zero_metrics.annualized_return, -100.0)
        self.assertIsInstance(zero_metrics.annualized_return, float)

        negative_metrics = PerformanceMetrics([
            (datetime(2025, 1, 1), 100000.0),
            (datetime(2025, 7, 1), -5000.0),
        ])
        self.assertEqual(negative_metrics.annualized_return, -100.0)
        self.assertIsInstance(negative_metrics.annualized_return, float)
        summary = negative_metrics.get_summary()
        self.assertEqual(summary["annualized_return"], -100.0)
        self.assertTrue(math.isfinite(summary["sharpe_ratio"]))


if __name__ == "__main__":
    unittest.main()
