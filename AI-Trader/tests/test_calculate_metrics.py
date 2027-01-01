import math
import unittest

import pandas as pd

from tools.calculate_metrics import (
    calculate_metrics,
    calculate_portfolio_values,
    get_price_at_date,
)


class TestCalculateMetrics(unittest.TestCase):
    def test_mdd_includes_initial_equity_peak(self):
        # Drops 20% from initial value, then partially recovers to 90.
        df_dip_recover = pd.DataFrame({
            "date": ["2025-01-01", "2025-01-02", "2025-01-03"],
            "total_value": [100.0, 80.0, 90.0],
        })
        metrics = calculate_metrics(df_dip_recover)
        self.assertAlmostEqual(metrics["MDD"], -0.2, places=9)

        # Monotonically declines 20% from initial value.
        df_monotonic = pd.DataFrame({
            "date": ["2025-01-01", "2025-01-02", "2025-01-03"],
            "total_value": [100.0, 90.0, 80.0],
        })
        metrics_mono = calculate_metrics(df_monotonic)
        self.assertAlmostEqual(metrics_mono["MDD"], -0.2, places=9)

        # Rises to peak then drops 25% from peak.
        df_peak_later = pd.DataFrame({
            "date": ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04"],
            "total_value": [100.0, 120.0, 90.0, 108.0],
        })
        metrics_later = calculate_metrics(df_peak_later)
        self.assertAlmostEqual(metrics_later["MDD"], -0.25, places=9)

    def test_average_loss_excludes_flat_zero_return_periods(self):
        df = pd.DataFrame({
            "date": [
                "2025-01-01",
                "2025-01-02",
                "2025-01-03",
                "2025-01-04",
                "2025-01-05",
            ],
            "total_value": [100.0, 98.0, 98.0, 98.0, 102.0],
        })
        metrics = calculate_metrics(df)
        self.assertAlmostEqual(metrics["Average Loss"], -0.02, places=9)
        self.assertAlmostEqual(metrics["Average Win"], (102.0 - 98.0) / 98.0, places=9)
        self.assertAlmostEqual(metrics["Win Rate"], 0.25, places=9)

    def test_empty_and_single_row_dataframes_do_not_crash(self):
        df_empty = pd.DataFrame(columns=["date", "total_value"])
        m_empty = calculate_metrics(df_empty)
        self.assertEqual(m_empty["Total Positions"], 0)
        self.assertEqual(m_empty["MDD"], 0.0)
        self.assertEqual(m_empty["Initial Value"], 0.0)
        self.assertEqual(m_empty["Date Range"], "")

        df_single = pd.DataFrame({
            "date": ["2025-01-01"],
            "total_value": [10000.0],
        })
        m_single = calculate_metrics(df_single)
        self.assertEqual(m_single["Total Positions"], 1)
        self.assertEqual(m_single["MDD"], 0.0)
        self.assertEqual(m_single["CR"], 0.0)
        self.assertEqual(m_single["Initial Value"], 10000.0)
        self.assertEqual(m_single["Final Value"], 10000.0)

    def test_zero_initial_equity_and_wipeout_stay_finite(self):
        df_zero_start = pd.DataFrame({
            "date": ["2025-01-01", "2025-01-02", "2025-01-03"],
            "total_value": [0.0, 100.0, 110.0],
        })
        m_zero = calculate_metrics(df_zero_start)
        self.assertEqual(m_zero["CR"], 0.0)
        self.assertAlmostEqual(m_zero["MDD"], 0.0, places=9)
        self.assertTrue(math.isfinite(m_zero["Sharpe Ratio"]))

        df_wipeout = pd.DataFrame({
            "date": ["2025-01-01", "2025-01-02"],
            "total_value": [100.0, 0.0],
        })
        m_wipeout = calculate_metrics(df_wipeout)
        self.assertAlmostEqual(m_wipeout["CR"], -1.0, places=9)
        self.assertEqual(m_wipeout["Annualized Return"], -1.0)
        self.assertAlmostEqual(m_wipeout["MDD"], -1.0, places=9)

    def test_empty_positions_and_zero_price_handling(self):
        df_pos = calculate_portfolio_values([], {})
        self.assertTrue(df_pos.empty)
        self.assertEqual(
            list(df_pos.columns),
            ["date", "cash", "stock_value", "total_value"],
        )

        price_data = {
            "XYZ": {
                "Time Series (Daily)": {
                    "2025-01-01": {"4. close": 0.0},
                    "2025-01-02": {"4. close": "0.0"},
                }
            }
        }
        self.assertEqual(get_price_at_date(price_data, "XYZ", "2025-01-01"), 0.0)
        self.assertEqual(get_price_at_date(price_data, "XYZ", "2025-01-02"), 0.0)


if __name__ == "__main__":
    unittest.main()
