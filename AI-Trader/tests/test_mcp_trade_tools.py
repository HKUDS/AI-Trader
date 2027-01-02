import asyncio
import json
import os
import tempfile
import threading
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
from pydantic import ValidationError

from agent_tools import tool_crypto_trade, tool_trade


class _TrackingLock:
    """In-process reentrant tracking lock to verify atomic lock coverage."""

    def __init__(self):
        self._lock = threading.RLock()
        self.active_holds = 0
        self.entries = 0

    @contextmanager
    def acquire(self, signature):
        with self._lock:
            self.entries += 1
            self.active_holds += 1
            try:
                yield
            finally:
                self.active_holds -= 1


class TestMCPTradeTools(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.log_dir = self.tmp / "custom_agent_data"
        self.signature = "test_agent"
        self.pos_dir = self.log_dir / self.signature / "position"
        self.pos_dir.mkdir(parents=True, exist_ok=True)
        self.pos_file = self.pos_dir / "position.jsonl"

        self._saved_env = {
            k: os.environ.get(k)
            for k in ("RUNTIME_ENV_PATH", "LOG_PATH", "SIGNATURE", "TODAY_DATE")
        }
        os.environ["RUNTIME_ENV_PATH"] = str(self.tmp / "runtime.json")
        os.environ["LOG_PATH"] = str(self.log_dir)
        os.environ["SIGNATURE"] = self.signature
        os.environ["TODAY_DATE"] = "2025-10-16"

    def tearDown(self):
        for k, v in self._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmpdir.cleanup()

    def _write_initial_position(self, positions: dict, date: str = "2025-10-15"):
        with open(self.pos_file, "w", encoding="utf-8") as f:
            f.write(
                json.dumps({"date": date, "id": 0, "positions": positions}) + "\n"
            )

    def test_stock_sell_rejects_none_price_without_type_error(self):
        self._write_initial_position({"CASH": 5000.0, "AAPL": 10})
        with patch.object(
            tool_trade, "get_open_prices", return_value={"AAPL_price": None}
        ):
            res = tool_trade.sell.fn("AAPL", 5)
        self.assertIn("error", res)
        self.assertIn("Price data not available", res["error"])
        self.assertEqual(res["symbol"], "AAPL")

    def test_stock_buy_and_sell_hold_lock_during_read_and_write(self):
        self._write_initial_position({"CASH": 10000.0, "AAPL": 5})
        tracker = _TrackingLock()
        held_during_write = []

        real_latest = tool_trade.get_latest_position

        def checked_latest(*args, **kwargs):
            self.assertGreater(tracker.active_holds, 0)
            return real_latest(*args, **kwargs)

        real_open = open

        def checked_open(file, mode="r", *args, **kwargs):
            if str(file).endswith("position.jsonl") and "a" in mode:
                held_during_write.append(tracker.active_holds > 0)
            return real_open(file, mode, *args, **kwargs)

        with (
            patch.object(tool_trade, "_position_lock", side_effect=tracker.acquire),
            patch.object(
                tool_trade, "get_latest_position", side_effect=checked_latest
            ),
            patch.object(
                tool_trade, "get_open_prices", return_value={"AAPL_price": 100.0}
            ),
            patch("builtins.open", side_effect=checked_open),
        ):
            buy_res = tool_trade.buy.fn("AAPL", 5)
            sell_res = tool_trade.sell.fn("AAPL", 3)

        self.assertEqual(buy_res["AAPL"], 10)
        self.assertEqual(sell_res["AAPL"], 7)
        self.assertEqual(tracker.entries, 2)
        self.assertEqual(held_during_write, [True, True])

    def test_stock_buy_and_sell_reject_invalid_and_non_finite_amounts(self):
        self._write_initial_position({"CASH": 10000.0, "AAPL": 10})
        for bad_amount in (None, True, False, "abc", 1.5, float("nan"), float("inf"), -5, 0):
            res_buy = tool_trade.buy.fn("AAPL", bad_amount)
            res_sell = tool_trade.sell.fn("AAPL", bad_amount)
            self.assertIn("error", res_buy, f"buy should reject {bad_amount!r}")
            self.assertIn("error", res_sell, f"sell should reject {bad_amount!r}")

    def test_mcp_rejects_boolean_before_numeric_coercion(self):
        self._write_initial_position({"CASH": 5000.0, "AAPL": 10, "BTC-USDT": 10})
        before = self.pos_file.read_bytes()
        for tool, symbol in [
            (tool_trade.buy, "AAPL"), (tool_trade.sell, "AAPL"),
            (tool_crypto_trade.buy_crypto, "BTC-USDT"), (tool_crypto_trade.sell_crypto, "BTC-USDT"),
        ]:
            with self.subTest(tool=tool.name), self.assertRaises(ValidationError):
                asyncio.run(tool.run({"symbol": symbol, "amount": True}))
        self.assertEqual(self.pos_file.read_bytes(), before)

    def test_bad_quotes_cannot_change_stock_or_crypto_positions(self):
        self._write_initial_position({"CASH": 5000.0, "AAPL": 10, "BTC-USDT": 10})
        before = self.pos_file.read_bytes()
        for module, symbol, actions in [
            (tool_trade, "AAPL", (tool_trade.buy, tool_trade.sell)),
            (tool_crypto_trade, "BTC-USDT", (tool_crypto_trade.buy_crypto, tool_crypto_trade.sell_crypto)),
        ]:
            for price in (float("nan"), float("inf"), -1.0, 1e308):
                with patch.object(module, "get_open_prices", return_value={f"{symbol}_price": price}):
                    for action in actions:
                        self.assertIn("error", action.fn(symbol, 2))
                        self.assertEqual(self.pos_file.read_bytes(), before)

    def test_crypto_buy_new_symbol_and_missing_cash_and_none_price(self):
        # Symbol not yet present in positions dict must not raise KeyError.
        self._write_initial_position({"CASH": 10000.0})
        with patch.object(
            tool_crypto_trade,
            "get_open_prices",
            return_value={"BTC-USDT_price": 50000.0},
        ):
            res = tool_crypto_trade.buy_crypto.fn("BTC-USDT", 0.1)
        self.assertNotIn("error", res)
        self.assertAlmostEqual(res["BTC-USDT"], 0.1, places=4)
        self.assertAlmostEqual(res["CASH"], 5000.0, places=4)

        # Missing CASH key must return an error dict, not UnboundLocalError.
        self._write_initial_position({})
        with patch.object(
            tool_crypto_trade,
            "get_open_prices",
            return_value={"BTC-USDT_price": 50000.0},
        ):
            res_no_cash = tool_crypto_trade.buy_crypto.fn("BTC-USDT", 0.1)
        self.assertIn("error", res_no_cash)
        self.assertIn("Failed to compute cash", res_no_cash["error"])

        # None price must return an error dict, not UnboundLocalError/TypeError.
        self._write_initial_position({"CASH": 10000.0, "BTC-USDT": 0.5})
        with patch.object(
            tool_crypto_trade, "get_open_prices", return_value={"BTC-USDT_price": None}
        ):
            res_buy_none = tool_crypto_trade.buy_crypto.fn("BTC-USDT", 0.1)
            res_sell_none = tool_crypto_trade.sell_crypto.fn("BTC-USDT", 0.1)
        self.assertIn("error", res_buy_none)
        self.assertIn("Price data not available", res_buy_none["error"])
        self.assertIn("error", res_sell_none)
        self.assertIn("Price data not available", res_sell_none["error"])

    def test_crypto_rejects_nan_inf_and_bool_amounts(self):
        self._write_initial_position({"CASH": 10000.0, "BTC-USDT": 0.5})
        for bad_amount in (
            float("nan"),
            float("inf"),
            float("-inf"),
            None,
            True,
            False,
            0,
            -0.1,
        ):
            res_buy = tool_crypto_trade.buy_crypto.fn("BTC-USDT", bad_amount)
            res_sell = tool_crypto_trade.sell_crypto.fn("BTC-USDT", bad_amount)
            self.assertIn(
                "error", res_buy, f"buy_crypto should reject {bad_amount!r}"
            )
            self.assertIn(
                "error", res_sell, f"sell_crypto should reject {bad_amount!r}"
            )

    def test_crypto_position_lock_respects_log_path(self):
        lock = tool_crypto_trade._position_lock(self.signature)
        expected = self.log_dir / self.signature / ".position.lock"
        self.assertEqual(Path(lock.lock_file), expected)


if __name__ == "__main__":
    unittest.main()
