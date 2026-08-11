#!/usr/bin/env python3
"""fetch-top20-ohlc.py — pull 90d 5m OHLCV for the top-20 correlated coins.

The 90d sweep only has close prices; the strategy zoo needs full OHLC for
high/low-based strategies (WR, stochastic, Donchian, ATR). Keyless Binance
fapi klines, paginated.
"""
import csv, gzip, json, os, time, urllib.request

OUT = "/home/liebert511/crvusdt/data/correlation/top20-ohlc"
os.makedirs(OUT, exist_ok=True)

TOP20 = ["SOLUSDT", "DOTUSDT", "ZENUSDT", "FILUSDT", "AVAXUSDT", "SANDUSDT",
         "KSMUSDT", "GRTUSDT", "ICXUSDT", "MASKUSDT", "1INCHUSDT", "RSRUSDT",
         "AAVEUSDT", "SUSHIUSDT", "ANKRUSDT", "UNIUSDT", "1000SHIBUSDT",
         "TRBUSDT", "EGLDUSDT", "CELRUSDT"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def fetch_5m(sym):
    """90d of 5m klines, paginated 1000 at a time."""
    end = int(time.time() * 1000)
    start = end - 90 * 24 * 3600 * 1000
    bars = []
    cur = start
    while cur < end:
        url = (f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}"
               f"&interval=5m&startTime={cur}&limit=1000")
        batch = get(url)
        if not batch:
            break
        bars.extend(batch)
        cur = batch[-1][0] + 1
        time.sleep(0.15)
    return bars

for sym in TOP20:
    path = f"{OUT}/{sym}.csv.gz"
    if os.path.exists(path):
        print(f"  {sym}: cached")
        continue
    try:
        bars = fetch_5m(sym)
        with gzip.open(path, "wt") as f:
            f.write("openTime,open,high,low,close,volume\n")
            for b in bars:
                f.write(f"{b[0]},{b[1]},{b[2]},{b[3]},{b[4]},{b[5]}\n")
        print(f"  {sym}: {len(bars)} bars")
    except Exception as ex:
        print(f"  {sym}: FAIL {ex}")
    time.sleep(0.3)
print("done")
