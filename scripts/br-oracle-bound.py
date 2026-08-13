#!/usr/bin/env python3
"""br-oracle-bound.py — the theoretical ceiling for BRUSDT (adapted from CRV oracle-bound)."""
import gzip, json, math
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
print("BRUSDT ORACLE BOUND — perfect-execution ceiling per TF (90d)")
print("=" * 70)

for tf in ["1m", "5m", "15m", "1h", "4h", "1d"]:
    o, h, lo, c, v = load(tf)
    n = len(o)
    # oracle long: buy low, sell high (gross)
    gross = (h - lo) / lo
    # net of fees: 2 trades per candle
    net = gross - 2 * FEE
    # per-day
    bars_per_day = {"1m": 1440, "5m": 288, "15m": 96, "1h": 24, "4h": 6, "1d": 1}[tf]
    days = n / bars_per_day
    print(f"\n{tf} ({n} bars, {days:.0f}d):")
    print(f"  oracle gross: {gross.mean()*100:.3f}%/candle = {gross.mean()*bars_per_day*100:.1f}%/day")
    print(f"  oracle net:   {net.mean()*100:.3f}%/candle = {net.mean()*bars_per_day*100:.1f}%/day")
    print(f"  tradeable (gross > 2*FEE): {(gross > 2*FEE).mean()*100:.1f}% of candles")

# Hurst + autocorr (scale structure)
print("\n" + "=" * 70)
print("SCALE STRUCTURE (Hurst, lag-1 autocorr)")
print("=" * 70)

def hurst_rs(x, max_lag=200):
    lags = range(2, min(max_lag, len(x) // 4))
    tau = []
    for lag in lags:
        chunks = len(x) // lag
        if chunks < 2:
            break
        xx = x[: chunks * lag].reshape(chunks, lag)
        rs = (xx.max(axis=1) - xx.min(axis=1)) / (xx.std(axis=1) + 1e-12)
        tau.append(rs.mean())
    if len(tau) < 3:
        return float("nan")
    return float(np.polyfit(np.log(list(lags)[:len(tau)]), np.log(tau), 1)[0])

for tf in ["1m", "5m", "15m", "1h"]:
    o, h, lo, c, v = load(tf)
    rets = np.diff(c) / c[:-1]
    h_ = hurst_rs(rets)
    ac1 = float(np.corrcoef(rets[:-1], rets[1:])[0, 1])
    print(f"  {tf}: Hurst={h_:.3f}  lag-1 autocorr={ac1:+.4f}")
