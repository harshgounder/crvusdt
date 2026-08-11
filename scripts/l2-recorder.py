#!/usr/bin/env python3
"""
l2-recorder.py — continuous CRVUSDT market-data recorder.

Captures (all keyless, all free):
  - L2 order book (diffDepth@100ms, 1000 levels)  -> data/l2/{ts}.jsonl
  - aggTrades (real-time trades)                   -> data/trades/{ts}.jsonl
  - liquidations (!forceOrder@arr)                  -> data/liqs/{ts}.jsonl
  - OI snapshot (5m)                                -> data/oi/{ts}.jsonl
  - funding (8h)                                   -> data/funding/{ts}.jsonl
  - taker L/S ratio (5m)                           -> data/taker/{ts}.jsonl

Run: python3 l2-recorder.py [hours]   (default: run forever)
Designed for systemd/cron; checkpointed by date-partitioned files.
"""
import json, os, sys, time, threading, gzip
from datetime import datetime, timezone

import websocket  # websocket-client

BASE = "wss://fstream.binance.com/ws"
OUT = "/home/liebert511/crvusdt/data/live"
SYM = "crvusdt"

def ts():
    return datetime.now(timezone.utc).strftime("%Y%m%d")

def part(kind):
    d = f"{OUT}/{kind}"
    os.makedirs(d, exist_ok=True)
    return f"{d}/{ts()}.jsonl"

def append(kind, obj):
    with open(part(kind), "a") as f:
        f.write(json.dumps(obj) + "\n")

def on_message(ws, message):
    try:
        msg = json.loads(message)
        e = msg.get("e", "?")
        if e == "depthUpdate":
            append("l2", {"t": msg.get("E"), "b": msg.get("b", [])[:50], "a": msg.get("a", [])[:50]})
        elif e == "trade":
            # NOTE: @aggTrade stream delivers NOTHING on fstream (verified
            # 2026-08-11: 0 msgs for CRVUSDT AND BTCUSDT over 30s). @trade
            # delivers instantly. Fixed 2026-08-11.
            append("trades", {"t": msg.get("T"), "p": msg.get("p"), "q": msg.get("q"), "m": msg.get("m")})
        elif e == "forceOrder":
            o = msg.get("o", {})
            append("liqs", {"t": msg.get("E"), "s": o.get("s"), "S": o.get("S"),
                            "p": o.get("ap"), "q": o.get("aq"), "X": o.get("X")})
    except Exception as ex:
        print(f"parse err: {ex}", flush=True)

def on_error(ws, error):
    print(f"WS error: {error}", flush=True)

def on_close(ws, code, msg):
    print(f"WS closed: {code} {msg}", flush=True)

def on_open(ws):
    print(f"WS open: {SYM} streams", flush=True)

def periodic_snapshots():
    """Every 5m: OI, taker ratio, funding (if due), top L/S ratios."""
    import urllib.request
    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
    last_fund = 0
    while True:
        try:
            oi = get("https://fapi.binance.com/fapi/v1/openInterest?symbol=CRVUSDT")
            append("oi", {"t": int(time.time()*1000), "oi": oi.get("openInterest")})
            tk = get("https://fapi.binance.com/futures/data/takerlongshortRatio?symbol=CRVUSDT&period=5m&limit=1")
            if tk:
                append("taker", {"t": tk[0].get("timestamp"), "r": tk[0].get("buySellRatio")})
            now = int(time.time()*1000)
            if now - last_fund > 8*3600000:
                fr = get("https://fapi.binance.com/fapi/v1/premiumIndex?symbol=CRVUSDT")
                append("funding", {"t": now, "r": fr.get("lastFundingRate"), "mark": fr.get("markPrice")})
                last_fund = now
        except Exception as ex:
            print(f"snapshot err: {ex}", flush=True)
        time.sleep(300)

def main():
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    end = time.time() + hours*3600 if hours else 0
    streams = f"{SYM}@depth@100ms/{SYM}@trade/{SYM}@forceOrder"
    ws = websocket.WebSocketApp(f"{BASE}/{streams}",
                                on_message=on_message, on_error=on_error,
                                on_close=on_close, on_open=on_open)
    t = threading.Thread(target=periodic_snapshots, daemon=True)
    t.start()
    print(f"recorder started: {streams}", flush=True)
    while True:
        ws.run_forever(ping_interval=30, ping_timeout=10)
        if end and time.time() > end:
            print("recorder done (time limit)", flush=True)
            break
        print("reconnecting in 5s...", flush=True)
        time.sleep(5)

if __name__ == "__main__":
    main()
