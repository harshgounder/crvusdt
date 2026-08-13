#!/usr/bin/env python3
"""br-regime-map.py — regime decomposition for BRUSDT (adapted from CRV regime-map).
Regime classifier per bar (trend/range x vol) + per-regime limits."""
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

def atr_norm(h, l, c, p=14):
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    atr = np.full(len(c), np.nan)
    atr[p] = tr[:p].mean()
    for i in range(p + 1, len(tr)):
        atr[i] = (atr[i-1] * (p-1) + tr[i]) / p
    return atr

def regime_labels(c, h, l, trend_lb=24, atr_p=14):
    """trend up/down/range x vol high/mid/low per bar."""
    n = len(c)
    trend = np.full(n, "range", dtype=object)
    vol = np.full(n, "mid", dtype=object)
    atr = atr_norm(h, l, c, atr_p)
    atr_med = np.nanmedian(atr)
    for i in range(trend_lb, n):
        seg = c[i-trend_lb:i+1]
        ret = (seg[-1] - seg[0]) / seg[0]
        if ret > 0.005:
            trend[i] = "up"
        elif ret < -0.005:
            trend[i] = "down"
        else:
            trend[i] = "range"
        a = atr[i]
        if np.isnan(a):
            continue
        if a > atr_med * 1.5:
            vol[i] = "high"
        elif a < atr_med * 0.5:
            vol[i] = "low"
    return trend, vol

print("=" * 70)
print("BRUSDT REGIME MAP (90d)")
print("=" * 70)

for tf in ["5m", "15m", "1h"]:
    o, h, lo, c, v = load(tf)
    trend, vol = regime_labels(c, h, lo)
    o2h = (h - o) / o
    o2l = (lo - o) / o
    rng = (h - lo) / o
    print(f"\n{tf}:")
    for t in ["up", "down", "range"]:
        for vv in ["high", "mid", "low"]:
            mask = (trend == t) & (vol == vv)
            n = mask.sum()
            if n < 50:
                continue
            print(f"  {t:>5} x {vv:>4}: n={n:>6}  o2h={o2h[mask].mean()*100:+.3f}%  o2l={o2l[mask].mean()*100:+.3f}%  range={rng[mask].mean()*100:.3f}%")
