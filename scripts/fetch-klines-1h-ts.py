#!/usr/bin/env python3
"""fetch-klines-1h-ts.py — re-pull CRVUSDT 1h klines WITH openTime timestamps.

The original klines-1h-400d.csv.gz dropped the timestamp column, which made
the walk-forward unable to align bars to funding history (the funding gate
never fired). This pulls the same 400d window with openTime as column 0.

Output: /home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz
Columns: openTime,open,high,low,close,volume,quotevol
"""
import gzip, csv, json, time, urllib.request

SYM = "CRVUSDT"
OUT = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
BASE = "https://fapi.binance.com/fapi/v1/klines"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

# 400 days back from now (2026-08-11) in ms
end = int(time.time() * 1000)
start = end - 400 * 24 * 3600 * 1000
# align start to hour boundary
start = start - (start % 3600000)

rows = []
cur = start
while cur < end:
    url = f"{BASE}?symbol={SYM}&interval=1h&startTime={cur}&limit=1500"
    batch = get(url)
    if not batch:
        break
    rows.extend(batch)
    cur = batch[-1][0] + 3600000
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
