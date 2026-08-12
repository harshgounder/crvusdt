#!/usr/bin/env python3
"""fetch-oos-coins.py — pull 1m + 5m 90d klines for the 3 fresh OOS coins
(WLD, JST, RONIN) into the crvusdt data dir. Checkpointed, rate-limit aware.
These coins were NEVER touched in any discovery — true OOS for X1."""
import json, urllib.request, time, os, gzip, sys

BASE = "https://fapi.binance.com"
OUT = "/home/liebert511/crvusdt/data/oos"
os.makedirs(OUT, exist_ok=True)
COINS = ["WLDUSDT", "JSTUSDT", "RONINUSDT"]
DAYS = 90

def get(url, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if i == retries - 1:
                raise
            time.sleep(2 * (i + 1))

def fetch_interval(sym, interval):
    end = int(time.time() * 1000)
    start = end - DAYS * 86400000
    allk = []
    cur = start
    while cur < end:
        url = f"{BASE}/fapi/v1/klines?symbol={sym}&interval={interval}&startTime={cur}&limit=1500"
        k = get(url)
        if not k:
            break
        allk.extend(k)
        cur = k[-1][0] + 1
        time.sleep(0.15)
    return allk

for sym in COINS:
    for interval in ["1m", "5m"]:
        path = f"{OUT}/klines-{interval}-90d-{sym}.csv.gz"
        if os.path.exists(path):
            print(f"  {sym} {interval}: exists, skip")
            continue
        print(f"  {sym} {interval}: fetching...", flush=True)
        k = fetch_interval(sym, interval)
        with gzip.open(path, "wt") as f:
            f.write("ts,o,h,l,c,v\n")
            for r in k:
                f.write(f"{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]}\n")
        print(f"    -> {len(k)} bars saved", flush=True)

print("DONE")
