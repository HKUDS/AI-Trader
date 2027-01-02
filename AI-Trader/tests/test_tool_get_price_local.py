import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agent_tools import tool_get_price_local as mod


class TestLocalPriceTool(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self._tmpdir.name)
        (self.root / "data" / "A_stock").mkdir(parents=True)
        (self.root / "data" / "crypto").mkdir(parents=True)

        self.astock_file = self.root / "data" / "A_stock" / "merged.jsonl"
        self.astock_file.write_text(
            "corrupted-json-line\n"
            + json.dumps(
                {
                    "Meta Data": {"2. Symbol": "600519.SH"},
                    "Time Series (Daily)": {
                        "2025-10-30": {
                            "1. buy price": "1500.0",
                            "2. high": "1520.0",
                            "3. low": "1490.0",
                            "4. sell price": "1510.0",
                            "5. volume": "10000",
                        }
                    },
                    "Time Series (60min)": {
                        "2025-10-30 14:30:00": {
                            "1. buy price": "1505.0",
                            "2. high": "1515.0",
                            "3. low": "1500.0",
                            "4. sell price": "1510.0",
                            "5. volume": "3000",
                        }
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )

        self.crypto_file = self.root / "data" / "crypto" / "crypto_merged.jsonl"
        self.crypto_file.write_text(
            json.dumps(
                {
                    "Meta Data": {"2. Symbol": "BTC-USDT"},
                    "Time Series (60min)": {
                        "2025-10-30 14:30:00": {
                            "1. buy price": "68000.0",
                            "2. high": "68200.0",
                            "3. low": "67900.0",
                            "4. sell price": "68100.0",
                            "5. volume": "120.5",
                        }
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )

        self._saved_today = os.environ.get("TODAY_DATE")
        os.environ.pop("TODAY_DATE", None)

    def tearDown(self):
        if self._saved_today is not None:
            os.environ["TODAY_DATE"] = self._saved_today
        self._tmpdir.cleanup()

    def _fake_workspace_path(self, filename: str, symbol: str | None = None) -> Path:
        if symbol and (symbol.endswith(".SH") or symbol.endswith(".SZ")):
            return self.root / "data" / "A_stock" / filename
        if symbol and symbol.endswith("-USDT"):
            crypto_filename = (
                "crypto_merged.jsonl" if filename == "merged.jsonl" else filename
            )
            return self.root / "data" / "crypto" / crypto_filename
        return self.root / "data" / filename

    def test_get_price_local_function_validates_and_reads_data(self):
        with patch.object(
            mod, "_workspace_data_path", side_effect=self._fake_workspace_path
        ):
            res = mod.get_price_local_function("600519.SH", "2025-10-30")
            bad = mod.get_price_local_function("600519.SH", "not-a-date")

        self.assertNotIn("error", res)
        self.assertEqual(res["ohlcv"]["buy price"], "1500.0")
        self.assertEqual(res["ohlcv"]["sell price"], "1510.0")
        self.assertIn("error", bad)

    def test_get_price_local_hourly_resolves_symbol_specific_paths(self):
        with patch.object(
            mod, "_workspace_data_path", side_effect=self._fake_workspace_path
        ):
            astock_res = mod.get_price_local_hourly("600519.SH", "2025-10-30 14:30:00")
            crypto_res = mod.get_price_local_hourly("BTC-USDT", "2025-10-30 14:30:00")

        self.assertNotIn("error", astock_res)
        self.assertEqual(astock_res["ohlcv"]["open"], "1505.0")
        self.assertNotIn("error", crypto_res)
        self.assertEqual(crypto_res["ohlcv"]["open"], "68000.0")

    def test_get_price_local_accepts_iso_t_timestamp_for_hourly_lookup(self):
        with patch.object(
            mod, "_workspace_data_path", side_effect=self._fake_workspace_path
        ):
            res = mod.get_price_local.fn("600519.SH", "2025-10-30T14:30:00")

        self.assertNotIn("error", res)
        self.assertEqual(res["ohlcv"]["open"], "1505.0")
        self.assertEqual(res["ohlcv"]["close"], "1510.0")

    def test_separate_astock_hourly_file_and_current_bar_mask(self):
        hourly = self.astock_file.with_name("merged_hourly.jsonl")
        self.astock_file.rename(hourly)
        self.astock_file.write_text("{}\n", encoding="utf-8")
        with patch.object(mod, "__file__", str(self.root / "agent_tools" / "tool_get_price_local.py")), \
             patch.object(mod, "get_config_value", return_value="2025-10-30T14:30:00"):
            result = mod.get_price_local.fn("600519.SH", "2025-10-30 14:30:00")
            legacy = mod.get_price_local_function("600519.SH", "2025-10-30T14:30:00")
        self.assertEqual(result["ohlcv"]["open"], "1505.0")
        self.assertEqual(legacy["ohlcv"]["buy price"], "1505.0")
        self.assertIn("can not", result["ohlcv"]["close"])
        self.assertIn("can not", legacy["ohlcv"]["sell price"])

    def test_malformed_jsonl_lines_are_skipped_in_daily_and_hourly_lookups(self):
        with patch.object(
            mod, "_workspace_data_path", side_effect=self._fake_workspace_path
        ):
            daily_res = mod.get_price_local_daily("600519.SH", "2025-10-30")
            hourly_res = mod.get_price_local_hourly("600519.SH", "2025-10-30 14:30:00")

        self.assertNotIn("error", daily_res)
        self.assertEqual(daily_res["ohlcv"]["open"], "1500.0")
        self.assertNotIn("error", hourly_res)
        self.assertEqual(hourly_res["ohlcv"]["open"], "1505.0")


if __name__ == "__main__":
    unittest.main()
