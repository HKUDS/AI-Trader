"""Run offline from AI-Trader with python -m unittest discover -s quant_backtest/tests."""

import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from quant_backtest import cli
from quant_backtest.data import DataFetcher


def candle(day, **overrides):
    return {"trade_date": f"2025-05-{day:02d}", "open": "10", "high": "12",
            "low": "9", "close": "11", "volume": "42.125", **overrides}


def page(*bars, status=200, code=0, cursor=None, warnings=()):
    body = {"code": code, "data": {"candles": bars},
            "pagination": {"next_cursor": cursor}, "warnings": warnings}
    response = io.BytesIO(json.dumps(body).encode())
    response.status = status
    return response


@patch.dict(os.environ, {"SOSO_API_KEY": "fixture-key"}, clear=True)
class SoSoValueTests(unittest.TestCase):
    def setUp(self):
        conn = patch("quant_backtest.data.providers.sosovalue_provider.HTTPSConnection")
        self.host = conn.start()
        self.addCleanup(conn.stop)
        self.connection = self.host.return_value
        self.fetch = DataFetcher().fetch_sosovalue

    def test_inclusive_sessions_and_pagination(self):
        self.connection.getresponse.side_effect = [
            page(candle(6), candle(5, bar_start_at="2025-05-05T00:00:00Z"), cursor="2025-05-07"),
            page(candle(7), candle(8, provisional=True)),
        ]
        result = self.fetch("AAPL", "2025-05-05", "2025-05-08")["AAPL"]
        self.assertEqual([r["date"] for r in result], ["2025-05-05", "2025-05-06", "2025-05-07"])
        self.assertEqual(result[0]["volume"], 42.125)
        self.host.assert_called_with("openapi.sosovalue.com", timeout=15)
        first, second = self.connection.request.call_args_list
        self.assertEqual(first.kwargs["headers"], {"x-soso-api-key": "fixture-key"})
        url = urlsplit(first.args[1])
        self.assertEqual(url.path, "/openapi/v3/instruments/AAPL.US/candles")
        self.assertEqual(parse_qs(url.query), {
            "interval": ["1d"], "order": ["asc"], "limit": ["2000"],
            "from": ["2025-05-05"], "to": ["2025-05-08"],
            "adjust": ["back"], "adjust_scope": ["split"],
        })
        self.assertIn("from=2025-05-07", second.args[1])

    def test_bad_inputs_make_no_request(self):
        with self.assertRaises(ValueError):
            self.fetch("../AAPL", "2025-05-05", "2025-05-06")
        with self.assertRaises(ValueError):
            self.fetch("AAPL", "2025-05-06", "2025-05-05")
        del os.environ["SOSO_API_KEY"]
        with self.assertRaisesRegex(ValueError, "SOSO_API_KEY"):
            self.fetch("AAPL", "2025-05-05", "2025-05-06")
        self.host.assert_not_called()

    def test_reject_bad_bars_cursors_and_service_errors(self):
        for response in (
            page(candle(5, provisional=True)), page(candle(5), candle(5)),
            page(candle(5, close="nan")), page(candle(5, high="8")), page(candle(5, volume=True)),
            page(candle(5), cursor="2025-05-05"), page(code=400003), page(status=302),
        ):
            self.connection.getresponse.return_value = response
            with self.assertRaises((ValueError, RuntimeError)):
                self.fetch("AAPL", "2025-05-05", "2025-05-07")
        self.assertEqual(self.connection.request.call_count, 8)

    def test_service_warnings_are_visible_but_sanitized(self):
        self.connection.getresponse.return_value = page(candle(5), warnings=["gap fixture-key"])
        with self.assertWarnsRegex(UserWarning, "AAPL.US") as warning:
            result = self.fetch("AAPL", "2025-05-05", "2025-05-05")
        self.assertEqual(len(result["AAPL"]), 1)
        self.assertNotIn("fixture-key", str(warning.warning))

    def test_no_partial_universe_or_key_in_errors(self):
        self.connection.getresponse.side_effect = [page(candle(5)), TimeoutError("fixture-key")]
        with self.assertRaisesRegex(RuntimeError, "MSFT") as error:
            self.fetch(["AAPL", "MSFT.US"], "2025-05-05", "2025-05-06")
        self.assertNotIn("fixture-key", str(error.exception))

    def test_cli_runs_real_backtest_with_mock_transport(self):
        self.connection.getresponse.return_value = page(*(candle(i) for i in range(5, 10)))
        args = ["cli", "--data-source", "sosovalue", "--symbols", "AAPL",
                "--start", "2025-05-05", "--end", "2025-05-09"]
        with patch("sys.argv", args), redirect_stdout(io.StringIO()) as output:
            cli.main()
        self.assertIn("Backtest complete!", output.getvalue())
        self.assertIn("SoSoValue (https://sosovalue.com/developer)", output.getvalue())
        self.assertNotIn("fixture-key", output.getvalue())
        self.connection.request.assert_called_once()

    def test_default_does_not_contact_provider(self):
        args = ["cli", "--start", "2025-05-05", "--end", "2025-05-09"]
        with patch("sys.argv", args), redirect_stdout(io.StringIO()) as output:
            cli.main()
        self.assertIn("Data Source: sample", output.getvalue())
        self.assertIn("Backtest complete!", output.getvalue())
        self.host.assert_not_called()
