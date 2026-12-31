import unittest
from datetime import datetime

from quant_backtest.core import BacktestEngine
from quant_backtest.core.metrics import PerformanceMetrics
from quant_backtest.core.order import Order, OrderSide
from quant_backtest.core.portfolio import Portfolio
from quant_backtest.strategies.base_strategy import BaseStrategy


class TestPortfolioAccounting(unittest.TestCase):
    def test_engine_preserves_weighted_basis_across_partial_and_final_sales(self):
        class ScaleInAndOut(BaseStrategy):
            def on_bar(self, data):
                quantity = [2, 3, -1, -4][data.timestamp.day - 1]
                if quantity > 0:
                    self.buy("AAA", quantity=quantity)
                else:
                    self.sell("AAA", quantity=-quantity)

        engine = BacktestEngine(initial_cash=10000, commission_rate=0, slippage_rate=0)
        engine.load_data({"AAA": [
            {"date": datetime(2026, 1, day), "close": price}
            for day, price in enumerate([100, 120, 140, 105], start=1)
        ]})
        engine.set_strategy(ScaleInAndOut())
        result = engine.run()
        # The first sale earns 28 and the last loses 4 * 7 on a basis of 112.
        self.assertEqual([t["avg_cost"] for t in result.get_trades()[2:]], [112, 112])
        self.assertEqual(result.portfolio.positions, {})
        self.assertEqual(result.portfolio.cash, 10000)
        self.assertEqual(result.get_summary()["portfolio"]["total_realized_pnl"], 0)
        self.assertEqual(result.metrics.win_rate, 50)
        self.assertEqual(result.metrics.profit_factor, 1)
        self.assertAlmostEqual(result.metrics.avg_trade_return, 9.375)

    def test_cash_reconciles_with_net_fills_and_commissions(self):
        portfolio = Portfolio(initial_cash=10000, commission_rate=0.001, slippage_rate=0.0005)
        self.assertTrue(portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100))
        self.assertTrue(portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=10), 120))
        buy, sell = portfolio.get_trade_history_df()
        self.assertAlmostEqual(sell["avg_cost"], buy["filled_price"])
        self.assertAlmostEqual(portfolio.to_dict()["total_realized_pnl"], 198.90)
        self.assertAlmostEqual(portfolio.cash, 10000 + 198.90 - 1.0005 - 1.1994)
        self.assertAlmostEqual(portfolio.cash - portfolio.initial_cash,
                               portfolio.total_realized_pnl - buy["commission"] - sell["commission"])

    def test_slippage_not_double_counted_on_buy_and_sell(self):
        portfolio = Portfolio(initial_cash=10000.0, commission_rate=0.0, slippage_rate=0.0005)
        buy = Order(symbol="AAA", side=OrderSide.BUY, quantity=10)
        self.assertTrue(portfolio.execute_order(buy, 100.0))
        self.assertAlmostEqual(buy.filled_price, 100.05)
        self.assertAlmostEqual(buy.slippage, 0.05)
        self.assertAlmostEqual(portfolio.cash, 10000.0 - 10 * 100.05)

        sell = Order(symbol="AAA", side=OrderSide.SELL, quantity=10)
        self.assertTrue(portfolio.execute_order(sell, 120.0))
        self.assertAlmostEqual(sell.filled_price, 119.94)
        self.assertAlmostEqual(sell.slippage, -0.06)

    def test_realized_pnl_preserved_after_full_close_and_reentry(self):
        portfolio = Portfolio(initial_cash=10000.0, commission_rate=0.0, slippage_rate=0.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=10), 120.0)
        self.assertEqual(portfolio.positions, {})
        self.assertAlmostEqual(portfolio.total_realized_pnl, 200.0)

        # Re-enter and partially close at a loss
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=5), 90.0)
        self.assertAlmostEqual(portfolio.total_realized_pnl, 150.0)

        portfolio.reset()
        self.assertEqual(portfolio.total_realized_pnl, 0.0)

    def test_trade_metrics_use_recorded_avg_cost(self):
        portfolio = Portfolio(initial_cash=10000.0, commission_rate=0.0, slippage_rate=0.0)
        # Winning round trip: +200 (+20%)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="AAA", side=OrderSide.SELL, quantity=10), 120.0)
        # Losing round trip: -100 (-10%)
        portfolio.execute_order(Order(symbol="BBB", side=OrderSide.BUY, quantity=10), 100.0)
        portfolio.execute_order(Order(symbol="BBB", side=OrderSide.SELL, quantity=10), 90.0)

        trades = portfolio.get_trade_history_df()
        metrics = PerformanceMetrics(
            [(datetime(2026, 1, 1), 10000.0), (datetime(2026, 1, 2), 10100.0)],
            trades,
        )
        self.assertEqual(metrics.winning_trades, 1)
        self.assertEqual(metrics.losing_trades, 1)
        self.assertAlmostEqual(metrics.win_rate, 50.0)
        self.assertAlmostEqual(metrics.profit_factor, 2.0)
        self.assertAlmostEqual(metrics.avg_trade_return, 5.0)


if __name__ == "__main__":
    unittest.main()
