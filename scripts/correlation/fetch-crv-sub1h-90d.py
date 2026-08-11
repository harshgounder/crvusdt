#!/usr/bin/env python3
"""fetch-crv-sub1h-90d.py — re-pull CRV 1m/5m/15m for 90d (the 400d sub-1h
files are garbage: median close 36,313 for a 0.27 coin — corrupted at fetch
time. Verified 2026-08-11.)"""
import gzip, csv, json, time, urllib.request

BASE = "https://fapi.binance.com/fapi/v1/klines"
OUT = "/home/liebert511/crypto-quant-lab/data/crv"
SYM = "CRVUSDT"
END = int(time.time() * 1000)
START = END - 90 * 24 * 3600 * 1000

def fetch(interval):
    bars = []
    start = START
    while start < END:
        url = f"{BASE}?symbol={SYM}&interval={interval}&startTime={start}&limit=1500"
        with urllib.request.urlopen(url, timeout=30) as r:
            batch = json.loads(r.read().decode())
        if not batch:
            break
        bars.extend(batch)
        start = batch[-1][0] + 1
        time.sleep(0.15)
    return bars

for interval in ["1m", "5m", "15m"]:
    bars = fetch(interval)
    path = f"{OUT}/klines-{interval}-90d.csv.gz"
    with gzip.open(path, "wt") as f:
        f.write("openTime,open,high,low,close,volume,quotevol\n")
        for b in bars:
            f.write(f"{b[0]},{b[1]},{b[2]},{b[3]},{b[4]},{b[5]},{b[7]}\n")
    print(f"{interval}: {len(bars)} bars -> {path}")
