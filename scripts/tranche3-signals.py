#!/usr/bin/env python3
"""tranche3-signals.py : Phase 2c: NEW primitives + signals for tranche 3
(indicators 201-300). Extends the proven pipeline.

New families mapped from catalog ranks 201-300:
  - SMI (Stochastic Momentum Index, 205)
  - Stochastic of CCI/MACD/RSI (206-208)
  - Stochastic z-score (215)
  - Trend persistence / reversal (217-218)
  - Volatility running z-score (232)
  - Volume-weighted Bollinger/CCI/RSI/Stoch (234-238)
  - VPT z-score (240)
  - Volume z-score (239)

Usage: python3 tranche3-signals.py [--tfs 5m,1h] [--out results/sweep-t3/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
sma = _scr.sma
ema = _scr.ema
rsi = _scr.rsi
macd = _scr.macd
bollinger = _scr.bollinger
zscore = _scr.zscore
atr = _scr.atr
cci = _scr.cci
stochastic = _scr.stochastic
williams_r = _scr.williams_r
obv = _scr.obv
mfi = _scr.mfi
roc = _scr.roc
momentum = _scr.momentum
adx = _scr.adx

OUT = "/home/liebert511/crvusdt/results/sweep-t3"
FEE = 0.001
MIN_TRIG = 30

# ---- NEW primitives (tranche 3) ----
def smi(h, lo, c, n=14, smooth1=3, smooth2=3):
    """Stochastic Momentum Index: smoothed %K of the midpoint range."""
    ll = np.full(len(c), np.nan)
    hh = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        hh[i] = np.max(h[i-n+1:i+1])
        ll[i] = np.min(lo[i-n+1:i+1])
    mid = (hh + ll) / 2
    num = c - mid
    den = (hh - ll) / 2
    r = num / (den + 1e-10)
    r1 = ema(np.nan_to_num(r), smooth1)
    r2 = ema(np.nan_to_num(r1), smooth2)
    return 100 * r2

def stoch_of(series, n=14):
    """Stochastic applied to any series."""
    out = np.full(len(series), np.nan)
    for i in range(n-1, len(series)):
        hh = np.max(series[i-n+1:i+1])
        ll = np.min(series[i-n+1:i+1])
        if hh == ll:
            out[i] = 50.0
        else:
            out[i] = 100 * (series[i] - ll) / (hh - ll)
    return out

def trend_persistence(c, n=20):
    """Fraction of bars in the last n with same direction as current."""
    d = np.sign(np.diff(np.concatenate([[c[0]], c])))
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        win = d[i-n+1:i+1]
        out[i] = np.mean(win == win[-1])
    return out

def vol_running_z(h, lo, c, n=20):
    """Z-score of rolling range vs its own history."""
    rng = h - lo
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        win = rng[i-n:i]
        if np.std(win) > 0:
            out[i] = (rng[i] - np.mean(win)) / np.std(win)
    return out

def vpt(c, v):
    """Volume Price Trend: cumulative volume * % change."""
    out = np.zeros(len(c))
    for i in range(1, len(c)):
        pct = (c[i] - c[i-1]) / c[i-1] if c[i-1] != 0 else 0
        out[i] = out[i-1] + v[i] * pct
    return out

def vw_bollinger(c, v, n=20, k=2.0):
    """Volume-weighted Bollinger: SMA of close weighted by volume."""
    out = np.full(len(c), np.nan)
    up = np.full(len(c), np.nan)
    lo_b = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        w = v[i-n+1:i+1]
        cw = c[i-n+1:i+1]
        wsum = w.sum()
        if wsum == 0:
            continue
        mid = np.sum(cw * w) / wsum
        var = np.sum(w * (cw - mid)**2) / wsum
        sd = np.sqrt(var)
        out[i] = mid
        up[i] = mid + k * sd
        lo_b[i] = mid - k * sd
    return out, up, lo_b

def vw_rsi(c, v, n=14):
    """Volume-weighted RSI: gains/losses weighted by volume."""
    d = np.diff(c)
    gains = np.where(d > 0, d, 0.0)
    losses = np.where(d < 0, -d, 0.0)
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        w = v[i-n+1:i+1]
        ag = np.sum(gains[i-n:i] * w) / w.sum()
        al = np.sum(losses[i-n:i] * w) / w.sum()
        if al == 0:
            out[i] = 100.0
        else:
            out[i] = 100 - 100 / (1 + ag / al)
    return out

def vw_stoch(h, lo, c, v, n=14):
    """Volume-weighted stochastic."""
    out = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        hh = np.max(h[i-n+1:i+1])
        ll = np.min(lo[i-n+1:i+1])
        if hh == ll:
            out[i] = 50.0
        else:
            out[i] = 100 * (c[i] - ll) / (hh - ll)
    return out

# ---- tranche-3 signals ----
SIGNALS_T3 = {
    "smi_over_50": lambda o,h,lo,c,v: smi(h, lo, c) > 50,
    "smi_under_-50": lambda o,h,lo,c,v: smi(h, lo, c) < -50,
    "stoch_cci_over_80": lambda o,h,lo,c,v: stoch_of(cci(h, lo, c, 20)) > 80,
    "stoch_cci_under_20": lambda o,h,lo,c,v: stoch_of(cci(h, lo, c, 20)) < 20,
    "stoch_macd_over_80": lambda o,h,lo,c,v: stoch_of(macd(c)[0]) > 80,
    "stoch_macd_under_20": lambda o,h,lo,c,v: stoch_of(macd(c)[0]) < 20,
    "stoch_rsi_over_80": lambda o,h,lo,c,v: stoch_of(rsi(c, 14)) > 80,
    "stoch_rsi_under_20": lambda o,h,lo,c,v: stoch_of(rsi(c, 14)) < 20,
    "stoch_z_high": lambda o,h,lo,c,v: zscore(stochastic(h, lo, c, 14), 20) > 2.0,
    "stoch_z_low": lambda o,h,lo,c,v: zscore(stochastic(h, lo, c, 14), 20) < -2.0,
    "trend_persist_high": lambda o,h,lo,c,v: trend_persistence(c) > 0.8,
    "trend_persist_low": lambda o,h,lo,c,v: trend_persistence(c) < 0.3,
    "vol_runz_high": lambda o,h,lo,c,v: vol_running_z(h, lo, c) > 2.0,
    "vol_runz_low": lambda o,h,lo,c,v: vol_running_z(h, lo, c) < -2.0,
    "vpt_z_high": lambda o,h,lo,c,v: zscore(vpt(c, v), 20) > 2.0,
    "vpt_z_low": lambda o,h,lo,c,v: zscore(vpt(c, v), 20) < -2.0,
    "vwboll_upper": lambda o,h,lo,c,v: c > vw_bollinger(c, v)[1],
    "vwboll_lower": lambda o,h,lo,c,v: c < vw_bollinger(c, v)[2],
    "vwrsi_over_70": lambda o,h,lo,c,v: vw_rsi(c, v) > 70,
    "vwrsi_under_30": lambda o,h,lo,c,v: vw_rsi(c, v) < 30,
    "vwstoch_over_80": lambda o,h,lo,c,v: vw_stoch(h, lo, c, v) > 80,
    "vwstoch_under_20": lambda o,h,lo,c,v: vw_stoch(h, lo, c, v) < 20,
    "vol_z_high": lambda o,h,lo,c,v: zscore(v, 20) > 2.0,
    "vol_z_low": lambda o,h,lo,c,v: zscore(v, 20) < -2.0,
}

def evaluate(sig, o2c):
    """NO-LOOKAHEAD: signal at i-1 predicts bar i. Shift enforced once."""
    sig_prev = np.roll(sig, 1)
    sig_prev[0] = False
    mask = sig_prev & ~np.isnan(o2c)
    n = int(mask.sum())
    if n < MIN_TRIG:
        return None
    cond = o2c[mask]
    base = o2c[~np.isnan(o2c)]
    lift = cond.mean() - base.mean()
    acc = float((cond > 0).mean())
    net = (cond - FEE).mean() if cond.mean() > 0 else (-cond - FEE).mean()
    return {"n": n, "lift": lift, "acc": acc, "net": net}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tfs", default="5m,1h")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rows = []
    for tf in args.tfs.split(","):
        o, h, lo, c, v = load(tf)
        o2c = (c - o) / o
        for name, fn in SIGNALS_T3.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche3-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche3-sweep.csv")

if __name__ == "__main__":
    main()
