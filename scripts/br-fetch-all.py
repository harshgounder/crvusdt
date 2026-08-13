#!/usr/bin/env python3
"""br-fetch-all.py — pull all BRUSDT klines TFs + funding + OI + taker + book history."""
import json, urllib.request, gzip, os, time

HDRS = {"User-Agent": "Mozilla/5.0"}
OUT = "/home/liebert511/crvusdt/data/br"
os.makedirs(OUT, exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def fetch_klines(tf, ms, limit=1500):
    """Fetch klines in pages of 1500, return list."""
    all_rows = []
    end = int(time.time() * 1000)
    start = end - 90 * 24 * 3600 * 1000
    start = start - (start % ms)
    while start < end:
        url = f"https://fapi.binance.com/fapi/v1/klines?symbol=BRUSDT&interval={tf}&startTime={start}&limit={limit}"
        rows = get(url)
        if not rows:
            break
        all_rows.extend(rows)
        start = rows[-1][0] + ms
        time.sleep(0.15)
    return all_rows

# klines: 1m, 5m, 15m, 1h, 4h, 1d
for tf, ms in [("1m", 60000), ("5m", 300000), ("15m", 900000), ("1h", 3600000), ("4h", 14400000), ("1d", 86400000)]:
    rows = fetch_klines(tf, ms)
    with gzip.open(f"{OUT}/klines-{tf}-90d.json.gz", "wt") as f:
        json.dump(rows, f)
    print(f"{tf}: {len(rows)} bars")

# funding history
fund = get("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BRUSDT&limit=1000")
with open(f"{OUT}/funding.json", "w") as f:
    json.dump(fund, f)
print(f"funding: {len(fund)} records")

# OI history (futures/data endpoint)
try:
    oi = get("https://fapi.binance.com/futures/data/openInterestHist?symbol=BRUSDT&period=1h&limit=500")
    with open(f"{OUT}/oi-hist.json", "w") as f:
        json.dump(oi, f)
    print(f"OI hist: {len(oi)} records")
except Exception as e:
    print(f"OI hist: ERR {e}")

# taker flow
try:
    taker = get("https://fapi.binance.com/futures/data/takerlongshortRatio?symbol=BRUSDT&period=1h&limit=500")
    with open(f"{OUT}/taker.json", "w") as f:
        json.dump(taker, f)
    print(f"taker: {len(taker)} records")
except Exception as e:
    print(f"taker: ERR {e}")

# top trader position ratio
try:
    tt = get("https://fapi.binance.com/futures/data/topLongShortPositionRatio?symbol=BRUSDT&period=1h&limit=500")
    with open(f"{OUT}/top-pos.json", "w") as f:
        json.dump(tt, f)
    print(f"top-pos: {len(tt)} records")
except Exception as e:
    print(f"top-pos: ERR {e}")

# global L/S ratio
try:
    gls = get("https://fapi.binance.com/futures/data/globalLongShortAccountRatio?symbol=BRUSDT&period=1h&limit=500")
    with open(f"{OUT}/global-ls.json", "w") as f:
        json.dump(gls, f)
    print(f"global-ls: {len(gls)} records")
except Exception as e:
    print(f"global-ls: ERR {e}")

print("DONE")
