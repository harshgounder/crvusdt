#!/usr/bin/env python3
"""br-peak-forensics.py — the EXACT dump at the peak: 1m structure around 0.2446.
Uses the 1m klines + funding + OI + taker + top-pos data."""
import gzip, json
import numpy as np
import datetime

def load(tf):
    with gzip.open(f"/home/liebert511/crvusdt/data/br/klines-{tf}-90d.json.gz", "rt") as f:
        rows = json.load(f)
    return rows

def ts_str(ms):
    return datetime.datetime.utcfromtimestamp(ms/1000).strftime("%m-%d %H:%M")

# 1m bars around the peak (08-13 02:30 UTC = 1786617000000 approx)
rows = load("1m")
ts = np.array([int(r[0]) for r in rows])
o = np.array([float(r[1]) for r in rows])
h = np.array([float(r[2]) for r in rows])
lo = np.array([float(r[3]) for r in rows])
c = np.array([float(r[4]) for r in rows])
v = np.array([float(r[5]) for r in rows])

# find the peak
peak_idx = int(np.argmax(h))
peak_ts = ts[peak_idx]
print(f"PEAK: {ts_str(peak_ts)} UTC  high={h[peak_idx]:.6f}")

# 30 bars before and after
start = max(0, peak_idx - 30)
end = min(len(ts), peak_idx + 30)
print(f"\n1m STRUCTURE AROUND PEAK ({ts_str(ts[start])} to {ts_str(ts[end-1])}):")
print(f"{'time':<14} {'open':>9} {'high':>9} {'low':>9} {'close':>9} {'vol':>10} {'dir':>4}")
for i in range(start, end):
    d = "▲" if c[i] > o[i] else ("▼" if c[i] < o[i] else "·")
    print(f"{ts_str(ts[i]):<14} {o[i]:>9.5f} {h[i]:>9.5f} {lo[i]:>9.5f} {c[i]:>9.5f} {v[i]:>10.0f} {d}")

# volume profile around peak
print(f"\nVOLUME: peak bar {v[peak_idx]:.0f} | 30-bar avg before {v[max(0,peak_idx-30):peak_idx].mean():.0f} | 30-bar avg after {v[peak_idx+1:min(len(v),peak_idx+31)].mean():.0f}")
print(f"  ratio before/after: {v[max(0,peak_idx-30):peak_idx].mean()/max(v[peak_idx+1:min(len(v),peak_idx+31)].mean(),1):.2f}")

# dump speed: how fast from peak to -10%, -20%
for target in [0.10, 0.20, 0.30]:
    tgt_price = h[peak_idx] * (1 - target)
    hit = np.where(c[peak_idx:] <= tgt_price)[0]
    if len(hit):
        bars = hit[0]
        print(f"  -{target*100:.0f}% from peak: {bars} bars ({bars} min) -> {ts_str(ts[peak_idx+bars])}")
    else:
        print(f"  -{target*100:.0f}% from peak: NOT HIT in 90d window")
