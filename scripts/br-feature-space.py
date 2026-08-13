#!/usr/bin/env python3
"""br-feature-space.py — volume discrimination + pattern stats for BRUSDT 5m."""
import gzip, json
import numpy as np

def load(tf):
    with gzip.open(f"/home/liebert511/crvusdt/data/br/klines-{tf}-90d.json.gz", "rt") as f:
        rows = json.load(f)
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    return o, h, lo, c, v

o, h, lo, c, v = load("5m")
n = len(o)
o2c = (c - o) / o
next_o2c = np.roll(o2c, -1)
next_o2c[-1] = 0

vol_med = np.median(v)
vol_hi = v > vol_med * 1.5
vol_lo = v < vol_med * 0.5

# ALL-DOWN / ALL-UP from 1m (reuse alignment)
with gzip.open("/home/liebert511/crvusdt/data/br/klines-1m-90d.json.gz", "rt") as f:
    rows1 = json.load(f)
t1 = np.array([int(r[0]) for r in rows1])
c1 = np.array([float(r[4]) for r in rows1])
t5 = np.array([int(r[0]) for r in rows1])  # placeholder
# rebuild 5m timestamps from the 5m file
with gzip.open("/home/liebert511/crvusdt/data/br/klines-5m-90d.json.gz", "rt") as f:
    rows5 = json.load(f)
t5 = np.array([int(r[0]) for r in rows5])

all_down = np.zeros(n, dtype=bool)
all_up = np.zeros(n, dtype=bool)
t1_set = {t: i for i, t in enumerate(t1)}
for i, t in enumerate(t5):
    j0 = t1_set.get(t)
    if j0 is None or j0 + 4 >= len(t1):
        continue
    if t1[j0+4] != t + 240000:
        continue
    seg = c1[j0:j0+5]
    d = np.diff(seg)
    if (d < 0).all():
        all_down[i] = True
    if (d > 0).all():
        all_up[i] = True

print("=" * 60)
print("BRUSDT FEATURE SPACE (5m, 90d)")
print("=" * 60)
print(f"baseline next-bar up: {(next_o2c > 0).mean()*100:.1f}%")
print(f"baseline next-bar mean: {next_o2c.mean()*100:.3f}%")

for name, mask in [("ALL-DOWN", all_down), ("ALL-UP", all_up),
                   ("vol_hi", vol_hi), ("vol_lo", vol_lo),
                   ("ALL-DOWN+vol_hi", all_down & vol_hi),
                   ("ALL-DOWN+vol_lo", all_down & vol_lo),
                   ("ALL-UP+vol_hi", all_up & vol_hi),
                   ("ALL-UP+vol_lo", all_up & vol_lo)]:
    nn = mask.sum()
    if nn < 30:
        continue
    up = (next_o2c[mask] > 0).mean() * 100
    mean = next_o2c[mask].mean() * 100
    print(f"  {name:<16} n={nn:>6}  next-up {up:>5.1f}%  next-mean {mean:+.3f}%")
