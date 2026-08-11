#!/usr/bin/env python3
"""limits-function.py — the limits of the candle function, both sides.

User's ask: define the limits — the most one can LOSE in a 1m candle and the
most one can WIN, same for the 5m (as the sum of 5 1m vectors), 15m, 1h.

Definition (long side, entered at open):
  max loss  = (open - low) / open   (price goes straight to the low)
  max win   = (high - open) / open  (price goes straight to the high)
Short side is the mirror: max loss = (high-open)/open, max win = (open-low)/open.

For an aggregated candle (5m = 5 1m vectors):
  max loss  = (open_first - min(all lows)) / open_first
  max win   = (max(all highs) - open_first) / open_first
The 5m limit is NOT the sum of the 5 1m limits — it's the ENVELOPE
(min of lows / max of highs). The path inside is what OHLC can't show.

Also computed:
  - AMPLIFICATION: 5m limit vs max of its 5 1m limits (how much the
    aggregation stretches risk beyond the worst single component)
  - FEE REALITY: fraction of candles where max win net of 0.1% round-trip
    fees is still positive — the "tradeable fraction" per timeframe
"""
import gzip, csv
import numpy as np

FILES = {
    "1m": "/home/liebert511/crypto-quant-lab/data/crv/klines-1m-90d.csv.gz",
    "5m": "/home/liebert511/crypto-quant-lab/data/crv/klines-5m-90d.csv.gz",
    "15m": "/home/liebert511/crypto-quant-lab/data/crv/klines-15m-90d.csv.gz",
    "1h": "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz",
}
FEE = 0.001  # 0.05% taker per side, round trip

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        o, h, l, c = [], [], [], []
        for r in rdr:
            o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4]))
    return np.array(o), np.array(h), np.array(l), np.array(c)

def report(o, h, l, label):
    n = len(o)
    loss_long = (o - l) / o
    win_long  = (h - o) / o
    print(f"\n--- {label} ({n} candles) ---")
    for side, arr in [("LONG  max loss", loss_long), ("LONG  max win ", win_long)]:
        ps = [1, 5, 25, 50, 75, 95, 99]
        vals = [float(np.percentile(arr, p)) for p in ps]
        print(f"  {side}: p1={vals[0]:+.2%} p5={vals[1]:+.2%} p25={vals[2]:+.2%} "
              f"med={vals[3]:+.2%} p75={vals[4]:+.2%} p95={vals[5]:+.2%} p99={vals[6]:+.2%} "
              f"max={arr.max():+.2%}")
    # worst/best single candle
    i = int(loss_long.argmax())
    j = int(win_long.argmax())
    print(f"  worst single candle: loss {loss_long[i]:+.2%} (bar {i})")
    print(f"  best single candle:  win {win_long[j]:+.2%} (bar {j})")
    # fee reality: fraction where max win net of fees > 0
    frac = float((win_long - FEE > 0).mean())
    print(f"  tradeable fraction (max win net of {FEE:.1%} fees > 0): {frac:.1%}")
    return loss_long, win_long

print("=" * 70)
print("LIMITS OF THE CANDLE FUNCTION — both sides, per native timeframe")
print("=" * 70)
res = {}
for tf, path in FILES.items():
    o, h, l, c = load(path)
    res[tf] = report(o, h, l, tf)

# ---- aggregation chain: 5m from 5 1m, 15m from 3 5m, 1h from 4 15m (90d window)
print("\n" + "=" * 70)
print("AGGREGATION CHAIN — the 5m limit as a function of its 5 1m vectors")
print("=" * 70)
o1, h1, l1, c1 = load(FILES["1m"])
o5, h5, l5, c5 = load(FILES["5m"])
o15, h15, l15, c15 = load(FILES["15m"])
o1h, h1h, l1h, c1h = load(FILES["1h"])

def chain(o_lo, h_lo, l_lo, o_hi, h_hi, l_hi, step, label):
    """Compare hi-candle limits vs the max of its step lo-component limits."""
    n = len(o_hi)
    # hi limits from the hi file (which IS the envelope of its components)
    loss_hi = (o_hi - l_hi) / o_hi
    win_hi = (h_hi - o_hi) / o_hi
    # component limits: reshape lo arrays into groups of `step`
    m = n * step
    o_lo_g = o_lo[:m].reshape(n, step)
    h_lo_g = h_lo[:m].reshape(n, step)
    l_lo_g = l_lo[:m].reshape(n, step)
    loss_lo_max = ((o_lo_g - l_lo_g) / o_lo_g).max(axis=1)   # worst single component loss
    win_lo_max = ((h_lo_g - o_lo_g) / o_lo_g).max(axis=1)    # best single component win
    # amplification: how much the aggregation stretches beyond the worst component
    amp_loss = loss_hi / np.maximum(loss_lo_max, 1e-12)
    amp_win = win_hi / np.maximum(win_lo_max, 1e-12)
    print(f"\n--- {label} ({n} candles, {step}× {label.split(' ')[0]} components) ---")
    print(f"  hi max loss:  med {np.median(loss_hi):+.2%}  p99 {np.percentile(loss_hi, 99):+.2%}  max {loss_hi.max():+.2%}")
    print(f"  hi max win:   med {np.median(win_hi):+.2%}  p99 {np.percentile(win_hi, 99):+.2%}  max {win_hi.max():+.2%}")
    print(f"  worst component loss: med {np.median(loss_lo_max):+.2%}  max {loss_lo_max.max():+.2%}")
    print(f"  AMPLIFICATION loss:  med {np.median(amp_loss):.2f}x  p99 {np.percentile(amp_loss, 99):.2f}x  max {amp_loss.max():.2f}x")
    print(f"  AMPLIFICATION win:   med {np.median(amp_win):.2f}x  p99 {np.percentile(amp_win, 99):.2f}x  max {amp_win.max():.2f}x")
    # how often the hi limit is NOT the first component (i.e., the extreme is inside, not at the start)
    first_loss = (o_lo_g[:, 0] - l_lo_g[:, 0]) / o_lo_g[:, 0]
    extreme_inside = float((loss_hi > first_loss).mean())
    print(f"  hi max loss exceeds the FIRST component's loss: {extreme_inside:.1%} of candles")
    return loss_hi, win_hi, amp_loss, amp_win

# 1m -> 5m (5 components)
chain(o1, h1, l1, o5, h5, l5, 5, "5m (from 1m)")
# 5m -> 15m (3 components)
chain(o5, h5, l5, o15, h15, l15, 3, "15m (from 5m)")
# 15m -> 1h (4 components, 90d window only: 2160 1h bars)
chain(o15, h15, l15, o1h[-2160:], h1h[-2160:], l1h[-2160:], 4, "1h (from 15m)")

# ---- CSV output
import os
os.makedirs("/home/liebert511/crvusdt/results", exist_ok=True)
with open("/home/liebert511/crvusdt/results/limits-function.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["timeframe", "med_loss", "p99_loss", "max_loss", "med_win", "p99_win", "max_win", "tradeable_frac"])
    for tf in ["1m", "5m", "15m", "1h"]:
        o, h, l, c = load(FILES[tf])
        loss = (o - l) / o
        win = (h - o) / o
        w.writerow([tf, f"{np.median(loss):.6f}", f"{np.percentile(loss, 99):.6f}", f"{loss.max():.6f}",
                    f"{np.median(win):.6f}", f"{np.percentile(win, 99):.6f}", f"{win.max():.6f}",
                    f"{(win - FEE > 0).mean():.6f}"])
print("saved -> results/limits-function.csv")

print("\nDONE")
