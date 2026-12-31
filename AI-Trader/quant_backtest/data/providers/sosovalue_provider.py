"""SoSoValue daily equity candles for the local backtester."""

import json
import math
import os
import re
import warnings
from datetime import date, datetime
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlencode


def _page(ref, start, end, key):
    query = urlencode({
        "interval": "1d", "from": start, "to": end, "order": "asc", "limit": 2000,
        "adjust": "back", "adjust_scope": "split",
    })
    # A fixed HTTPS origin and no redirect handling keep the key on this host.
    conn = HTTPSConnection("openapi.sosovalue.com", timeout=15)
    try:
        conn.request("GET", f"/openapi/v3/instruments/{ref}/candles?{query}",
                     headers={"x-soso-api-key": key})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"SoSoValue HTTP {response.status} for {ref}")
        body = json.load(response)
    except (HTTPException, OSError, ValueError):
        raise RuntimeError(f"Unable to read SoSoValue candles for {ref}") from None
    finally:
        conn.close()

    if not isinstance(body, dict) or str(body.get("code")) != "0":
        raise RuntimeError(f"SoSoValue rejected {ref}. Check the key, quota and date range.")
    if body.get("warnings"):
        warnings.warn(f"SoSoValue reported warnings for {ref}. Verify coverage and adjustments.")
    return body


def fetch_daily(symbol, start, end):
    """Return daily OHLCV records in the engine's float format."""
    start = start.date() if isinstance(start, datetime) else date.fromisoformat(start)
    end = end.date() if isinstance(end, datetime) else date.fromisoformat(end)
    if start > end:
        raise ValueError("Start date must not be after end date.")
    ticker = symbol.upper().removesuffix(".US")
    if not re.fullmatch(r"[A-Z][A-Z0-9]*(?:[.-][A-Z])?", ticker):
        raise ValueError("Expected a US stock symbol such as AAPL or AAPL.US.")
    ref = ticker + ".US"
    key = os.environ.get("SOSO_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise ValueError("Set SOSO_API_KEY to use the SoSoValue source.")

    records = {}
    while start <= end:
        body = _page(ref, start, end, key)
        try:
            candles = body["data"]["candles"]
            if not isinstance(candles, list):
                raise ValueError
            for bar in candles:
                if bar.get("provisional"):
                    continue
                session = date.fromisoformat(bar["trade_date"])
                if not start <= session <= end or session in records:
                    raise ValueError
                fields = ("open", "high", "low", "close", "volume")
                if any(isinstance(bar[k], bool) for k in fields):
                    raise ValueError
                row = {k: float(bar[k]) for k in fields}
                if not all(map(math.isfinite, row.values())) or row["volume"] < 0:
                    raise ValueError
                if not (0 < row["low"] <= min(row["open"], row["close"])
                        <= max(row["open"], row["close"]) <= row["high"]):
                    raise ValueError
                records[session] = {"date": session.isoformat(), **row}

            cursor = (body.get("pagination") or {}).get("next_cursor")
            if not cursor:
                break
            # For ascending daily bars the cursor is already the next inclusive start.
            next_start = date.fromisoformat(cursor)
            if next_start <= start:
                raise ValueError
            start = next_start
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
            raise RuntimeError(f"Invalid SoSoValue daily candles or cursor for {ref}") from None

    if not records:
        raise ValueError(f"No finalized SoSoValue daily bars for {ref} in this range.")
    return [records[day] for day in sorted(records)]
