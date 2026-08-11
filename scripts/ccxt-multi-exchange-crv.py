#!/usr/bin/env python3
"""
ccxt-multi-exchange-crv.py — pull CRV candles across every CEX that lists it.

Venues: binance (spot+usdm), bybit, okx, kucoin, gateio, mexc, htX, coinex,
krakenfutures, phemex, whitebit. Saves gzip CSVs per venue + a coverage report.

Usage: uv run --with ccxt python3 ccxt-multi-exchange-crv.py [days]  (default 400)
"""
import ccxt, gzip, json, os, sys, time

OUT = "/home/liebert511/crvusdt/data/multi-exchange"
os.makedirs(OUT, exist_ok=True)

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 400
SINCE = int(time.time() * 1000) - DAYS * 86400000

VENUES = {
    "binance":      {"symbol": "CRV/USDT", "kind": "spot", "cls": "binance"},
    "binanceusdm":  {"symbol": "CRV/USDT", "kind": "perp", "cls": "binanceusdm"},
    "bybit":        {"symbol": "CRV/USDT", "kind": "spot", "cls": "bybit"},
    "bybit-perp":   {"symbol": "CRV/USDT:USDT", "kind": "perp", "cls": "bybit"},
    "okx":          {"symbol": "CRV/USDT", "kind": "spot", "cls": "okx"},
    "okx-perp":     {"symbol": "CRV/USDT:USDT", "kind": "perp", "cls": "okx"},
    "kucoin":       {"symbol": "CRV/USDT", "kind": "spot", "cls": "kucoin"},
    "gate":         {"symbol": "CRV/USDT", "kind": "spot", "cls": "gate"},
    "mexc":         {"symbol": "CRV/USDT", "kind": "spot", "cls": "mexc"},
    "htx":          {"symbol": "CRV/USDT", "kind": "spot", "cls": "htx"},
    "coinex":       {"symbol": "CRV/USDT", "kind": "spot", "cls": "coinex"},
    "krakenfutures": {"symbol": "CRV/USD", "kind": "perp", "cls": "krakenfutures"},
    "phemex":       {"symbol": "CRV/USDT", "kind": "perp", "cls": "phemex"},
    "whitebit":     {"symbol": "CRV/USDT", "kind": "spot", "cls": "whitebit"},
}

def fetch_all(ex, symbol, timeframe):
    allc = []
    since = SINCE
    while True:
        try:
            c = ex.fetch_ohlcv(symbol, timeframe, since=since, limit=1000)
        except Exception as e:
            print(f"  [{timeframe}] err: {str(e)[:80]}", flush=True)
            break
        if not c:
            break
        allc += c
        since = c[-1][0] + 1
        time.sleep(max(ex.rateLimit, 50) / 1000)
        if len(c) < 1000:
            break
    return allc

report = {}
for venue, cfg in VENUES.items():
    try:
        ex_cls = getattr(ccxt, cfg["cls"])
        ex = ex_cls({"enableRateLimit": True})
        if not ex.has.get("fetchOHLCV"):
            print(f"{venue}: no fetchOHLCV", flush=True)
            report[venue] = "NO_OHLCV"
            continue
        symbol = cfg["symbol"]
        n = 0
        for tf in ["5m", "1h"]:
            bars = fetch_all(ex, symbol, tf)
            if bars:
                fn = f"{OUT}/{venue}-{tf}.csv.gz"
                with gzip.open(fn, "wt") as fh:
                    fh.write("ts,open,high,low,close,volume\n")
                    for b in bars:
                        fh.write(f"{b[0]},{b[1]},{b[2]},{b[3]},{b[4]},{b[5]}\n")
                n += len(bars)
        report[venue] = f"{n} bars ({cfg['kind']})"
        print(f"{venue}: {report[venue]}", flush=True)
    except Exception as e:
        report[venue] = f"ERR {str(e)[:60]}"
        print(f"{venue}: {report[venue]}", flush=True)

json.dump(report, open(f"{OUT}/coverage.json", "w"), indent=1)
print("\nCOVERAGE:", json.dumps(report, indent=1))
