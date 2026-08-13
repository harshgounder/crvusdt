#!/usr/bin/env python3
"""br-aftermath.py — what happened AFTER each dump: recovery, new lows, time to base.
Uses 1d klines (91 bars, covers all events)."""
import gzip, json
import numpy as np
import datetime

with gzip.open("/home/liebert511/crvusdt/data/br/klines-1d-90d.json.gz", "rt") as f:
    rows = json.load(f)
ts = np.array([int(r[0]) for r in rows])
o = np.array([float(r[1]) for r in rows])
h = np.array([float(r[2]) for r in rows])
lo = np.array([float(r[3]) for r in rows])
c = np.array([float(r[4]) for r in rows])

def ds(ms):
    return datetime.datetime.utcfromtimestamp(ms/1000).strftime("%m-%d")

# events: (pump_day_idx, pump_high, dump_low_idx)
events = []
for i in range(len(ts) - 1):
    ret = (c[i] - o[i]) / o[i] * 100
    if ret > 8:
        # find dump low: min low over next 10 days (bounded)
        end = min(len(ts), i + 10)
        if end > i + 2:
            j = i + np.argmin(lo[i+1:end])
            # guard: in-progress if the dump low is the last bar (trough not confirmed)
            in_progress = (j >= len(ts) - 1)
            events.append((i, h[i], j, in_progress))
        else:
            # dump window too short: mark in-progress with current low
            events.append((i, h[i], len(ts) - 1, True))

print("=" * 80)
print("BRUSDT AFTERMATH — what happened after each dump (1d)")
print("=" * 80)
print(f"{'pump':<8} {'pump%':>7} {'dump low':<10} {'depth':>7} {'30d later':<10} {'recovered?':<12} {'next pump':<10}")
for i, pk_hi, j, in_prog in events:
    d = (lo[j] / pk_hi - 1) * 100
    # 30 days later price
    k = min(len(ts) - 1, j + 30)
    later = c[k]
    rec = "YES" if later >= pk_hi * 0.9 else ("partial" if later >= pk_hi * 0.5 else "NO")
    # next pump after trough
    next_pump = None
    for kk in range(j + 1, len(ts)):
        if (c[kk] - o[kk]) / o[kk] * 100 > 8:
            next_pump = ds(ts[kk])
            break
    depth_str = f"{d:>6.1f}%*" if in_prog else f"{d:>7.1f}%"
    print(f"{ds(ts[i]):<8} {((c[i]-o[i])/o[i]*100):>6.1f}% {ds(ts[j]):<10} {depth_str} {ds(ts[k]):<10} {rec:<12} {next_pump or 'none':<10}")
print("\n* = dump in progress (window runs off data end), depth not final")

# base retest: did price return to pre-pump base after each dump?
print("\nBASE RETEST ANALYSIS:")
for i, pk_hi, j, in_prog in events:
    base = o[i]  # pre-pump open
    end = min(len(ts), j + 30)
    hit = np.where(lo[j+1:end] <= base)[0]
    hit_d = "YES" if len(hit) else "NO"
    if in_prog:
        hit_d = "TBD (in progress)"
    print(f"  pump {ds(ts[i])}: base {base:.4f} -> retested within 30d: {hit_d}")
