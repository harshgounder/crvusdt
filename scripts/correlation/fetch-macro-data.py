#!/usr/bin/env python3
"""fetch-macro-data.py — pull non-crypto entities for the CRV correlation study.

Sources (all keyless):
  - Yahoo Finance chart API: metals (GC=F gold, SI=F silver, PL=F platinum,
    PA=F palladium), macro (DX-Y.NYB dollar index, ^TNX 10y yield, ^VIX),
    equities (SPY, QQQ), oil (CL=F)
  - Binance fapi: PAXGUSDT (crypto-native gold), BTCUSDT (control)

Output: data/correlation/<symbol>.csv  (date,close)  — daily closes.
"""
import csv, json, os, time, urllib.request

OUT = "/home/liebert511/crvusdt/data/correlation"
os.makedirs(OUT, exist_ok=True)

YAHOO = {
    "GC=F": "gold-futures", "SI=F": "silver-futures", "PL=F": "platinum-futures",
    "PA=F": "palladium-futures", "DX-Y.NYB": "dollar-index", "^TNX": "us10y-yield",
    "^VIX": "vix", "SPY": "sp500-etf", "QQQ": "nasdaq-etf", "CL=F": "crude-futures",
}

def yahoo(symbol, days=400):
    """Daily closes for the last `days` days."""
    p2 = int(time.time())
    p1 = p2 - days * 86400
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
           f"?period1={p1}&period2={p2}&interval=1d")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode())
    res = d["chart"]["result"][0]
    ts = res["timestamp"]
    closes = res["indicators"]["quote"][0]["close"]
    rows = []
    for t, c in zip(ts, closes):
        if c is not None:
            rows.append((t, c))
    return rows

def binance_klines(symbol, days=400, interval="1d"):
    """Daily closes from Binance futures klines."""
    url = (f"https://fapi.binance.com/fapi/v1/klines?symbol={symbol}"
           f"&interval={interval}&limit=1000")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode())
    return [(k[0], float(k[4])) for k in d]  # openTime, close

def save(name, rows):
    path = f"{OUT}/{name}.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "close"])
        for t, c in rows:
            w.writerow([t, c])
    print(f"  {name}: {len(rows)} rows -> {path}")

print("== Yahoo ==")
for sym, name in YAHOO.items():
    try:
        save(name, yahoo(sym))
    except Exception as ex:
        print(f"  {name} ({sym}) FAILED: {ex}")
    time.sleep(0.5)

print("== Binance ==")
for sym, name in [("PAXGUSDT", "paxg"), ("BTCUSDT", "btc")]:
    try:
        save(name, binance_klines(sym))
    except Exception as ex:
        print(f"  {name} ({sym}) FAILED: {ex}")
    time.sleep(0.3)

print("done")
