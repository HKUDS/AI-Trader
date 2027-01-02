"""Regression tests for Portfolio.can_afford slippage, Position accounting, and orders."""

import math

import pytest

from quant_backtest.core.order import Order, OrderSide, OrderStatus
from quant_backtest.core.portfolio import Portfolio, Position


class TestPortfolioCanAffordSlippage:
    def test_can_afford_accounts_for_slippage_and_matches_execute_order(self):
        # exec_price = 100.05, order_value = 10005.0, commission = 10.005 -> total = 10015.005
        exact_needed = 100 * 100.05 * 1.001

        # Cash sufficient for price + commission only (10010), but insufficient once slippage applies
        pf_short = Portfolio(
            initial_cash=10012.0, commission_rate=0.001, slippage_rate=0.0005
        )
        assert pf_short.can_afford("AAA", 100, 100.0) is False
        order = Order(symbol="AAA", side=OrderSide.BUY, quantity=100)
        assert pf_short.execute_order(order, 100.0) is False
        assert order.status == OrderStatus.REJECTED
        assert pf_short.cash == 10012.0
        assert pf_short.positions == {}

        # Exact boundary: can_afford is True and execute_order succeeds cleanly
        pf_exact = Portfolio(
            initial_cash=exact_needed, commission_rate=0.001, slippage_rate=0.0005
        )
        assert pf_exact.can_afford("AAA", 100, 100.0) is True
        order_ok = Order(symbol="AAA", side=OrderSide.BUY, quantity=100)
        assert pf_exact.execute_order(order_ok, 100.0) is True
        assert order_ok.status == OrderStatus.FILLED
        assert pf_exact.cash >= -1e-9

    @pytest.mark.parametrize("slippage_rate", [0.0, 0.0005, 0.005, 0.02])
    @pytest.mark.parametrize("commission_rate", [0.0, 0.001, 0.01])
    def test_can_afford_agrees_with_execute_order_across_rate_grid(
        self, slippage_rate, commission_rate
    ):
        price = 100.0
        qty = 25.0
        expected_cost = qty * (price + price * slippage_rate) * (1.0 + commission_rate)

        for delta in (-1e-6, 0.0, 1e-6):
            pf = Portfolio(
                initial_cash=expected_cost + delta,
                commission_rate=commission_rate,
                slippage_rate=slippage_rate,
            )
            afford = pf.can_afford("AAA", qty, price)
            executed = pf.execute_order(
                Order(symbol="AAA", side=OrderSide.BUY, quantity=qty), price
            )
            assert afford is executed

    @pytest.mark.parametrize(
        "qty,price",
        [
            (0, 100.0),
            (-10, 100.0),
            (10, -100.0),
            (float("nan"), 100.0),
            (10, float("nan")),
            (float("inf"), 100.0),
            (10, float("inf")),
        ],
    )
    def test_can_afford_rejects_invalid_inputs(self, qty, price):
        pf = Portfolio(initial_cash=1_000_000.0)
        assert pf.can_afford("AAA", qty, price) is False


class TestPositionAccounting:
    def test_short_position_unrealized_pnl_pct_has_correct_sign(self):
        # Short 10 shares @ 100, price drops to 90 -> +$100 profit = +10%
        winning_short = Position(
            symbol="AAA", quantity=-10, avg_cost=100.0, current_price=90.0
        )
        assert winning_short.unrealized_pnl == pytest.approx(100.0)
        assert winning_short.unrealized_pnl_pct == pytest.approx(10.0)

        # Short 10 shares @ 100, price rises to 110 -> -$100 loss = -10%
        losing_short = Position(
            symbol="AAA", quantity=-10, avg_cost=100.0, current_price=110.0
        )
        assert losing_short.unrealized_pnl == pytest.approx(-100.0)
        assert losing_short.unrealized_pnl_pct == pytest.approx(-10.0)

        # Long 10 shares @ 100, price rises to 110 -> +$100 profit = +10%
        winning_long = Position(
            symbol="AAA", quantity=10, avg_cost=100.0, current_price=110.0
        )
        assert winning_long.unrealized_pnl == pytest.approx(100.0)
        assert winning_long.unrealized_pnl_pct == pytest.approx(10.0)

    def test_remove_shares_ignores_non_positive_or_non_finite_quantities(self):
        pos = Position(symbol="AAA", quantity=10, avg_cost=100.0, current_price=120.0)

        assert pos.remove_shares(-5, 120.0) == 0.0
        assert pos.quantity == 10
        assert pos.avg_cost == 100.0
        assert pos.realized_pnl == 0.0

        assert pos.remove_shares(0, 120.0) == 0.0
        assert pos.remove_shares(float("nan"), 120.0) == 0.0
        assert pos.remove_shares(5, float("nan")) == 0.0
        assert pos.quantity == 10
        assert pos.realized_pnl == 0.0

    def test_add_shares_on_short_position_partial_full_and_flip(self):
        # Partial cover: -10 @ 100, buy 4 @ 90 -> -6 @ 100, realized +40
        pos = Position(symbol="AAA", quantity=-10, avg_cost=100.0)
        pos.add_shares(4, 90.0)
        assert pos.quantity == pytest.approx(-6.0)
        assert pos.avg_cost == pytest.approx(100.0)
        assert pos.realized_pnl == pytest.approx(40.0)

        # Flip from -6 @ 100 to long +4 @ 85: cover 6 (+90 realized) and open 4 @ 85
        pos.add_shares(10, 85.0)
        assert pos.quantity == pytest.approx(4.0)
        assert pos.avg_cost == pytest.approx(85.0)
        assert pos.realized_pnl == pytest.approx(130.0)

        # Add to long: +4 @ 85 + 6 @ 95 -> 10 @ 91
        pos.add_shares(6, 95.0)
        assert pos.quantity == pytest.approx(10.0)
        assert pos.avg_cost == pytest.approx(91.0)

        # Cover exact short to flat
        short = Position(symbol="BBB", quantity=-5, avg_cost=50.0)
        short.add_shares(5, 45.0)
        assert short.quantity == 0.0
        assert short.avg_cost == 0.0
        assert short.realized_pnl == pytest.approx(25.0)

    def test_add_shares_rejects_non_positive_and_non_finite(self):
        pos = Position(symbol="AAA", quantity=5, avg_cost=100.0)
        pos.add_shares(0, 100.0)
        pos.add_shares(-3, 100.0)
        pos.add_shares(float("nan"), 100.0)
        pos.add_shares(5, float("inf"))
        assert pos.quantity == 5
        assert pos.avg_cost == 100.0


class TestExecuteOrderValidation:
    def test_overflowing_sell_leaves_account_unchanged(self):
        pf = Portfolio(initial_cash=1000.0)
        assert pf.execute_order(Order(symbol="AAA", side=OrderSide.BUY, quantity=2), 10)
        before = pf.to_dict()
        sell = Order(symbol="AAA", side=OrderSide.SELL, quantity=2)
        assert not pf.execute_order(sell, 1e308)
        assert sell.status == OrderStatus.REJECTED
        assert pf.to_dict() == before

    @pytest.mark.parametrize(
        "qty,price",
        [
            (0.0, 100.0),
            (-10.0, 100.0),
            (10.0, -50.0),
            (float("nan"), 100.0),
            (10.0, float("nan")),
            (float("inf"), 100.0),
            (10.0, float("inf")),
        ],
    )
    def test_execute_order_rejects_invalid_buy_and_sell(self, qty, price):
        for side in (OrderSide.BUY, OrderSide.SELL):
            pf = Portfolio(initial_cash=10_000.0, commission_rate=0.001, slippage_rate=0.0)
            if side == OrderSide.SELL:
                pf.execute_order(
                    Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0
                )
            cash_before = pf.cash
            pos_before = pf.get_position_quantity("AAA")

            bad_order = Order(symbol="AAA", side=side, quantity=qty)
            assert pf.execute_order(bad_order, price) is False
            assert bad_order.status == OrderStatus.REJECTED
            assert pf.cash == cash_before
            assert pf.get_position_quantity("AAA") == pos_before

    def test_execute_order_rejects_negative_exec_price_from_extreme_slippage(self):
        pf = Portfolio(initial_cash=10_000.0, commission_rate=0.0, slippage_rate=1.5)
        order = Order(symbol="AAA", side=OrderSide.SELL, quantity=1)
        assert pf.execute_order(order, 100.0) is False
        assert order.status == OrderStatus.REJECTED


class TestPortfolioHotPathConsistency:
    def test_update_prices_and_equity_metrics_match_position_properties(self):
        pf = Portfolio(initial_cash=100_000.0, commission_rate=0.001, slippage_rate=0.0005)
        assert pf.execute_order(
            Order(symbol="AAA", side=OrderSide.BUY, quantity=10), 100.0
        )
        assert pf.execute_order(
            Order(symbol="BBB", side=OrderSide.BUY, quantity=20), 50.0
        )

        pf.update_prices({"AAA": 110.0, "BBB": 45.0, "UNHELD": 999.0})
        assert "UNHELD" not in pf.positions

        expected_pos_val = sum(p.market_value for p in pf.positions.values())
        expected_unrl = sum(p.unrealized_pnl for p in pf.positions.values())
        expected_real = sum(p.realized_pnl for p in pf.positions.values())

        assert pf.total_positions_value == pytest.approx(expected_pos_val)
        assert pf.total_equity == pytest.approx(pf.cash + expected_pos_val)
        assert pf.total_unrealized_pnl == pytest.approx(expected_unrl)
        assert pf.total_realized_pnl == pytest.approx(expected_real)
        assert math.isfinite(pf.total_return)
