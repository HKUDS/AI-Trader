"""Download 60min bars for all tracked stocks + QQQ into this folder (same format as data/)."""
import json, sys, time
from pathlib import Path
import yfinance as yf
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "data"))
from get_interdaily_price_yfinance import all_nasdaq_100_symbols, format_price, format_volume
START, END = "2026-08-28", "2026-12-29"  # END is exclusive

def fetch(sym):
    h = yf.Ticker(sym).history(start=START, end=END, interval="60m").dropna(subset=["Open", "Close"])
    if h.empty:
        raise RuntimeError("no data")
    h = h.tz_convert("US/Eastern")
    ts = {d.strftime("%Y-%m-%d %H:%M:%S"): {
        "1. open": format_price(r.Open), "2. high": format_price(r.High), "3. low": format_price(r.Low),
        "4. close": format_price(r.Close), "5. volume": format_volume(r.Volume)} for d, r in h.iterrows()}
    doc = {"Meta Data": {"1. Information": "Intraday (60min) open, high, low, close prices and volume",
        "2. Symbol": sym, "3. Last Refreshed": max(ts), "4. Interval": "60min",
        "5. Output Size": "Compact", "6. Time Zone": "US/Eastern"}, "Time Series (60min)": ts}
    name = "Adaily_prices_QQQ.json" if sym == "QQQ" else f"daily_prices_{sym}.json"
    (HERE / name).write_text(json.dumps(doc, indent=4), encoding="utf-8")
    return len(ts), min(ts), max(ts)

def run(s):
    err = None
    for attempt in range(3):
        try:
            return " ".join(map(str, (s, *fetch(s))))
        except Exception as e:
            err = e; time.sleep(2 * (attempt + 1))
    return f"FAILED {s} {err!r}"[:170]

if __name__ == "__main__":
    # Optional args: only these symbols. Small pool to avoid Yahoo rate limits.
    from concurrent.futures import ThreadPoolExecutor
    symbols = sys.argv[1:] or all_nasdaq_100_symbols + ["QQQ"]
    with ThreadPoolExecutor(4) as ex:
        for line in ex.map(run, symbols):
            print(line, flush=True)
