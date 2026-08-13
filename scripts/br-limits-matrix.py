#!/usr/bin/env python3
"""br-limits-matrix.py — limits matrix for BRUSDT (adapted from CRV limits-matrix)."""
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

FEE = 0.001
print("=" * 70)
print("BRUSDT LIMITS MATRIX (90d)")
print("=" * 70)

for tf in ["1m", "5m", "15m", "1h", "4h", "1d"]:
    o, h, lo, c, v = load(tf)
    n = len(o)
    o2h = (h - o) / o
    o2l = (lo - o) / o
    o2c = (c - o) / o
    rng = (h - lo) / o
    tradable = o2h > FEE
    print(f"\n{tf} ({n} bars):")
    print(f"  tradeable (long-side > 0.1%): {tradable.mean()*100:.1f}%")
    print(f"  open->high:  mean {o2h.mean()*100:+.3f}%  median {np.median(o2h)*100:+.3f}%  p95 {np.percentile(o2h,95)*100:+.3f}%")
    print(f"  open->low:   mean {o2l.mean()*100:+.3f}%  median {np.median(o2l)*100:+.3f}%  p5 {np.percentile(o2l,5)*100:+.3f}%")
    print(f"  open->close: mean {o2c.mean()*100:+.3f}%  median {np.median(o2c)*100:+.3f}%")
    print(f"  range:       mean {rng.mean()*100:.3f}%  median {np.median(rng)*100:.3f}%")
    print(f"  high->close: mean {((c-h)/h).mean()*100:+.3f}%  low->close: mean {((c-lo)/lo).mean()*100:+.3f}%")
