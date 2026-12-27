import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

QUANT_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = QUANT_DIR.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from quant_backtest.core.backtest_engine import BacktestEngine
from quant_backtest.core.metrics import PerformanceMetrics
from quant_backtest.core.order import Order, OrderSide
from quant_backtest.core.portfolio import Portfolio
from quant_backtest.strategies.base_strategy import BaseStrategy


class PortfolioAccountingTests(unittest.TestCase):
    def test_filled_price_applies_slippage_once(self):
        portfolio = Portfolio(initial_cash=10000.0, commission_rate=0.001, slippage_rate=0.0005)

        buy = Order(symbol="AAA", side=OrderSide.BUY, quantity=10)
        self.assertTrue(portfolio.execute_order(buy, 100.0))
        self.assertAlmostEqual(buy.filled_price, 100.0 * 1.0005)
        self.assertAlmostEqual(buy.slippage, 100.0 * 0.0005)
        expected_cash = 10000.0 - buy.filled_price * 10 * 1.001
        self.assertAlmostEqual(portfolio.cash, expected_cash)

        sell = Order(symbol="AAA", side=OrderSide.SELL, quantity=10)
        self.assertTrue(portfolio.execute_order(sell, 120.0))
        self.assertAlmostEqual(sell.filled_price, 120.0 * (1 - 0.0005))
        self.assertAlmostEqual(sell.slippage, -120.0 * 0.0005)
        self.assertAlmostEqual(portfolio.cash, expected_cash + sell.filled_price * 10 * 0.999)

    def test_realized_pnl_survives_closing_position(self):
        portfolio = Portfolio(initial_cash=10000.0, commission_rate=0.0, slippage_rate=0.0)

        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=10), 120.0)

        self.assertEqual(portfolio.positions, {})
        self.assertAlmostEqual(portfolio.total_realized_pnl, 200.0)
        self.assertAlmostEqual(portfolio.total_equity, 10200.0)

        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=4), 110.0)

        self.assertAlmostEqual(portfolio.positions["AAA"].realized_pnl, 40.0)
        self.assertAlmostEqual(portfolio.total_realized_pnl, 240.0)

    def test_trade_history_cost_basis_drives_trade_statistics(self):
        portfolio = Portfolio(initial_cash=10000.0, commission_rate=0.0, slippage_rate=0.0)

        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=10), 120.0)
        portfolio.execute_order(Order(symbol="BBB", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="BBB", side=OrderSide.SELL, quantity=10), 90.0)

        trades = portfolio.get_trade_history_df()
        sells = [trade for trade in trades if trade["side"] == "sell"]
        self.assertEqual([trade["avg_cost"] for trade in sells], [100.0, 100.0])

        metrics = PerformanceMetrics(
            equity_curve=[(datetime(2024, 1, 1), 10000.0), (datetime(2024, 1, 2), 10200.0)],
            trades=trades,
        )
        self.assertEqual(metrics.winning_trades, 1)
        self.assertEqual(metrics.losing_trades, 1)
        self.assertAlmostEqual(metrics.win_rate, 50.0)
        self.assertAlmostEqual(metrics.profit_factor, 2.0)
        self.assertAlmostEqual(metrics.avg_trade_return, 5.0)


class _RoundTripStrategy(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.bar = 0

    def on_bar(self, data):
        self.bar += 1
        if self.bar == 2:
            self.buy("AAA", quantity=10)
        elif self.bar == 4:
            self.close_position("AAA")


class BacktestEngineAccountingTests(unittest.TestCase):
    def test_engine_reports_trade_statistics_from_entry_cost(self):
        start = datetime(2024, 1, 1)
        prices = [100.0, 100.0, 110.0, 120.0]
        data = {
            "AAA": [
                {
                    "date": (start + timedelta(days=index)).strftime("%Y-%m-%d"),
                    "open": price,
                    "high": price,
                    "low": price,
                    "close": price,
                    "volume": 1000,
                }
                for index, price in enumerate(prices)
            ]
        }

        engine = BacktestEngine(initial_cash=10000.0, commission_rate=0.0, slippage_rate=0.0)
        engine.load_data(data)
        engine.set_strategy(_RoundTripStrategy())
        results = engine.run()

        self.assertEqual(results.metrics.winning_trades, 1)
        self.assertAlmostEqual(results.metrics.win_rate, 100.0)
        self.assertAlmostEqual(results.metrics.avg_trade_return, 20.0)
        self.assertAlmostEqual(results.portfolio.total_realized_pnl, 200.0)


if __name__ == "__main__":
    unittest.main()
