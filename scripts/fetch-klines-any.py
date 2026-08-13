#!/usr/bin/env python3
"""fetch-klines-any.py — pull klines WITH openTime for any symbol/interval.

Generic version of fetch-klines-1h-ts.py. Used for the zoo walk-forward:
RSRUSDT 1h, TRBUSDT 5m, 1INCHUSDT 5m (400d each).

Usage: python3 fetch-klines-any.py SYMBOL INTERVAL DAYS OUTPATH
Output columns: openTime,open,high,low,close,volume,quotevol
"""
import gzip, csv, json, sys, time, urllib.request

SYM = sys.argv[1]
IV = sys.argv[2]
DAYS = int(sys.argv[3])
OUT = sys.argv[4]
BASE = "https://fapi.binance.com/fapi/v1/klines"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

end = int(time.time() * 1000)
start = end - DAYS * 24 * 3600 * 1000
ms = {"1m": 60000, "5m": 300000, "15m": 900000, "1h": 3600000, "4h": 14400000, "1d": 86400000}[IV]
start = start - (start % ms)

rows = []
cur = start
while cur < end:
    url = f"{BASE}?symbol={SYM}&interval={IV}&startTime={cur}&limit=1500"
    batch = get(url)
    if not batch:
        break
    rows.extend(batch)
    cur = batch[-1][0] + ms
    if len(batch) < 1500:
        break
    time.sleep(0.2)

print(f"fetched {len(rows)} bars")
with gzip.open(OUT, "wt") as f:
    w = csv.writer(f)
    w.writerow(["openTime", "open", "high", "low", "close", "volume", "quotevol"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4], r[5], r[7]])
print(f"saved -> {OUT}")
print("first:", rows[0][0], "last:", rows[-1][0])
