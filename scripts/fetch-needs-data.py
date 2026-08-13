#!/usr/bin/env python3
"""fetch-needs-data.py : pull LONG-HISTORY needs-data series for CRVUSDT.

The monster-hunt wave-2 needs-data bucket needs series aligned to the
1h/5m kline bars. Binance fapi data endpoints support startTime/endTime
pagination. This fetches 400d of:

  - funding rate (8h interval, /fapi/v1/fundingRate)
  - open interest hist (1h + 5m, /futures/data/openInterestHist)
  - taker long/short ratio (1h + 5m, /futures/data/takerlongshortRatio)
  - global long/short account ratio (1h + 5m)
  - top trader long/short account ratio (1h + 5m)
  - top trader long/short position ratio (1h + 5m)

Output: data/needs-data/<name>-<period>.csv with columns
openTime,value (funding: rate; OI: sumOpenInterest; ratios: ratio).

Usage: python3 fetch-needs-data.py
"""
import csv, json, os, sys, time, urllib.request, urllib.parse

SYM = "CRVUSDT"
OUT = "/home/liebert511/crvusdt/data/needs-data"
DAYS = 400
# futures/data endpoints cap at 30 days of history per request AND total.
# fundingRate (fapi/v1) allows 400d. So: funding gets DAYS, the rest get 30.
DATA_DAYS = 30
BASE = "https://fapi.binance.com"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def fetch_paginated(path, params, limit=1000, max_calls=60, window_ms=None, days=None):
    """Fetch with startTime pagination. window_ms: fixed window per request
    (futures/data endpoints cap at 30 days = 2592000000 ms). days: total
    history span (defaults to DAYS)."""
    end = int(time.time() * 1000)
    span = days or DAYS
    start = end - span * 86400 * 1000
    out = []
    cur = start
    calls = 0
    while cur < end and calls < max_calls:
        p = dict(params)
        p["startTime"] = cur
        if window_ms:
            p["endTime"] = min(cur + window_ms - 1, end)
        else:
            p["endTime"] = end
        p["limit"] = limit
        qs = urllib.parse.urlencode(p)
        try:
            batch = get(f"{BASE}{path}?{qs}")
        except Exception as ex:
            print(f"  ERR {path} at {cur}: {ex}; retry in 3s")
            time.sleep(3)
            continue
        if not batch:
            # no data in this window, advance
            if window_ms:
                cur += window_ms
            else:
                break
            calls += 1
            time.sleep(0.15)
            continue
        out.extend(batch)
        # advance: last item's timestamp + 1ms
        last_ts = batch[-1].get("fundingTime") or batch[-1].get("timestamp") or batch[-1].get("calcTime")
        if last_ts is None:
            break
        cur = last_ts + 1
        calls += 1
        time.sleep(0.15)
    return out

def save(name, rows, ts_key, val_key):
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.csv"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["openTime", "value"])
        for r in rows:
            w.writerow([r[ts_key], r[val_key]])
    print(f"  {name}: {len(rows)} rows -> {path}")

def main():
    os.makedirs(OUT, exist_ok=True)

    print("funding rate (8h)...")
    rows = fetch_paginated("/fapi/v1/fundingRate", {"symbol": SYM}, limit=1000)
    save("funding-8h", rows, "fundingTime", "fundingRate")

    for period in ["1h", "5m"]:
        print(f"open interest hist ({period})...")
        rows = fetch_paginated("/futures/data/openInterestHist",
                               {"symbol": SYM, "period": period}, limit=500, max_calls=80,
                               window_ms=2592000000, days=DATA_DAYS)
        save(f"oi-{period}", rows, "timestamp", "sumOpenInterest")

        print(f"taker long/short ratio ({period})...")
        rows = fetch_paginated("/futures/data/takerlongshortRatio",
                               {"symbol": SYM, "period": period}, limit=500, max_calls=80,
                               window_ms=2592000000, days=DATA_DAYS)
        save(f"taker-{period}", rows, "timestamp", "buySellRatio")

        print(f"global long/short account ratio ({period})...")
        rows = fetch_paginated("/futures/data/globalLongShortAccountRatio",
                               {"symbol": SYM, "period": period}, limit=500, max_calls=80,
                               window_ms=2592000000, days=DATA_DAYS)
        save(f"gls-{period}", rows, "timestamp", "longShortRatio")

        print(f"top trader long/short account ratio ({period})...")
        rows = fetch_paginated("/futures/data/topLongShortAccountRatio",
                               {"symbol": SYM, "period": period}, limit=500, max_calls=80,
                               window_ms=2592000000, days=DATA_DAYS)
        save(f"tls-{period}", rows, "timestamp", "longShortRatio")

        print(f"top trader long/short position ratio ({period})...")
        rows = fetch_paginated("/futures/data/topLongShortPositionRatio",
                               {"symbol": SYM, "period": period}, limit=500, max_calls=80,
                               window_ms=2592000000, days=DATA_DAYS)
        save(f"tlp-{period}", rows, "timestamp", "longShortRatio")

    print("DONE")

if __name__ == "__main__":
    main()
