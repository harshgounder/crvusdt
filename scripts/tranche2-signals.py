#!/usr/bin/env python3
"""tranche2-signals.py — Phase 2b: NEW primitives + signals for tranche 2
(indicators 101-200). Extends the proven pipeline's SIGNALS dict.

New families mapped from the catalog top-1000 ranks 101-200:
  - QQE of RSI / QQE of stochastic (rank 105-106)
  - PVI / PVT z-score (103-104)
  - Outside reversal (102)
  - Robust Bollinger median/MAD (108)
  - RSI double-smoothed (112), RSI EMA-based (113), RSI HMA-based (116)
  - Reversal-dependent vol (107)
  - Order flow imbalance z-score (101) — needs L2, marked needs-data

Usage: python3 tranche2-signals.py [--tfs 5m,1h] [--out results/sweep-t2/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t2"
FEE = 0.001
MIN_TRIG = 30

# ---- NEW primitives (tranche 2) ----
def hma(x, n):
    """Hull moving average."""
    half = sma(x, max(2, n // 2))
    full = sma(x, n)
    sqrt_n = int(np.sqrt(n))
    h = 2 * half - full
    return sma(h, max(2, sqrt_n))

def qqe_rsi(c, n=14, smooth=5, qqe=4.238):
    """QQE of RSI: RSI smoothed, then Wilder-smoothed RSI-ATR bands.
    Proper QQE: ATR of RSI (Wilder), bands = smoothed RSI +/- qqe * atr_rsi.
    """
    r = rsi(c, n)
    rs = ema(np.nan_to_num(r), smooth)
    # RSI ATR: Wilder smoothing of |dRSI| (proper seed: first 14 diffs)
    d = np.abs(np.diff(rs))
    atr_r = np.full(len(c), np.nan)
    if len(d) > 14:
        atr_r[14] = np.mean(d[:14])
        for i in range(15, len(d)):
            atr_r[i] = (atr_r[i-1] * 13 + d[i]) / 14
    upper = rs + qqe * atr_r
    lower = rs - qqe * atr_r
    return rs, upper, lower

def pvi(c, v):
    """Positive Volume Index: cumulative, updates only on volume up days."""
    out = np.zeros(len(c))
    out[0] = 1000.0
    for i in range(1, len(c)):
        if v[i] > v[i-1]:
            out[i] = out[i-1] * (1 + (c[i] - c[i-1]) / c[i-1])
        else:
            out[i] = out[i-1]
    return out

def pvt(c, v):
    """Price Volume Trend: cumulative volume * % change."""
    out = np.zeros(len(c))
    for i in range(1, len(c)):
        pct = (c[i] - c[i-1]) / c[i-1] if c[i-1] != 0 else 0
        out[i] = out[i-1] + v[i] * pct
    return out

def robust_bollinger(c, n=20, k=2.0):
    """Median/MAD Bollinger (robust to outliers)."""
    mid = np.full(len(c), np.nan)
    up = np.full(len(c), np.nan)
    lo = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        win = c[i-n+1:i+1]
        med = np.median(win)
        mad = np.median(np.abs(win - med))
        mid[i] = med
        up[i] = med + k * 1.4826 * mad
        lo[i] = med - k * 1.4826 * mad
    return mid, up, lo

def outside_reversal(o, h, lo, c):
    """Outside reversal: bar engulfs prior bar AND closes opposite to prior close."""
    prev_range = np.roll(h - lo, 1)
    cur_range = h - lo
    engulfs = cur_range > prev_range
    up_rev = engulfs & (c > o) & (np.roll(c, 1) < np.roll(o, 1))
    dn_rev = engulfs & (c < o) & (np.roll(c, 1) > np.roll(o, 1))
    return up_rev, dn_rev

def rsi_double_smoothed(c, n=14):
    """RSI of RSI (double smoothing)."""
    return rsi(np.nan_to_num(rsi(c, n)), n)

def rsi_ema_based(c, n=14):
    """RSI with EMA-based smoothing instead of Wilder."""
    d = np.diff(c)
    gains = np.where(d > 0, d, 0.0)
    losses = np.where(d < 0, -d, 0.0)
    ag = ema(np.concatenate([[0.0], gains]), n)
    al = ema(np.concatenate([[0.0], losses]), n)
    rs = ag / (al + 1e-10)
    return 100 - 100 / (1 + rs)

def reversal_dep_vol(o, h, lo, c, n=20):
    """Vol after reversal bars vs vol after continuation bars."""
    up = c > o
    dn = c < o
    rng = h - lo
    rev = (up & np.roll(dn, 1)) | (dn & np.roll(up, 1))
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        rev_win = rng[rev & (np.arange(len(c)) < i) & (np.arange(len(c)) >= i-n)]
        cont_win = rng[~rev & (np.arange(len(c)) < i) & (np.arange(len(c)) >= i-n)]
        if len(rev_win) > 0 and len(cont_win) > 0:
            out[i] = rev_win.mean() / cont_win.mean()
    return out

# ---- tranche-2 signals (extend the proven SIGNALS dict) ----
# NOTE: QQE signals removed after recheck — standard 4.238 multiplier on
# CRV 5m RSI produces bands the RSI never crosses (within-bands = 1.0,
# 0 triggers in 25,920 bars). Tuning the multiplier until it fires would
# be p-hacking. Honest finding: QQE never triggers on this data.
SIGNALS_T2 = {
    "pvi_z_high": lambda o,h,lo,c,v: zscore(pvi(c, v), 20) > 2.0,
    "pvi_z_low": lambda o,h,lo,c,v: zscore(pvi(c, v), 20) < -2.0,
    "pvt_z_high": lambda o,h,lo,c,v: zscore(pvt(c, v), 20) > 2.0,
    "pvt_z_low": lambda o,h,lo,c,v: zscore(pvt(c, v), 20) < -2.0,
    "outside_rev_up": lambda o,h,lo,c,v: outside_reversal(o, h, lo, c)[0],
    "outside_rev_dn": lambda o,h,lo,c,v: outside_reversal(o, h, lo, c)[1],
    "robust_boll_upper": lambda o,h,lo,c,v: c > robust_bollinger(c)[1],
    "robust_boll_lower": lambda o,h,lo,c,v: c < robust_bollinger(c)[2],
    "rsi_ds_over_70": lambda o,h,lo,c,v: rsi_double_smoothed(c) > 70,
    "rsi_ds_under_30": lambda o,h,lo,c,v: rsi_double_smoothed(c) < 30,
    "rsi_ema_over_70": lambda o,h,lo,c,v: rsi_ema_based(c) > 70,
    "rsi_ema_under_30": lambda o,h,lo,c,v: rsi_ema_based(c) < 30,
    "rev_dep_vol_high": lambda o,h,lo,c,v: reversal_dep_vol(o, h, lo, c) > 1.2,
    "rev_dep_vol_low": lambda o,h,lo,c,v: reversal_dep_vol(o, h, lo, c) < 0.8,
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
        for name, fn in SIGNALS_T2.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche2-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche2-sweep.csv")

if __name__ == "__main__":
    main()
