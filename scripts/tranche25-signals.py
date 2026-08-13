#!/usr/bin/env python3
"""tranche25-signals.py : Force Index, VPT, PVT, VWMACD, and VWRSI family
mean sweep for tranche 25 (catalog entries 3601-3700).

Catalog content (verified against MASTERLIST and RESEARCH-NOTES-T25.md):
  - 35 needs-other-data entries (EOM/VPT/PVT/VWMACD transforms): SWEEP.
  - 19 not-a-signal entries (Force Index family): kline-computable, SWEEP.
  - ~45 genuinely new primitives: SWEEP.

Each metric is a window-local rolling statistic, then z-scored (window
20) and thresholded at +/-2.0. Signal at bar i-1 predicts bar i, no
lookahead, via the proven evaluate().

Usage: python3 tranche25-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t25/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore

DATA = _scr.DATA

def _load_ts(tf):
    """Return UTC day index (integer UTC day) per bar, from openTime col 0."""
    if tf == "1d":
        f = f"{DATA}/klines-1d-400d.csv.gz"
    elif tf == "4h":
        f = f"{DATA}/klines-4h-90d.csv.gz"
    elif tf == "1h":
        f = f"{DATA}/klines-1h-400d-ts.csv.gz"
    else:
        f = f"{DATA}/klines-{tf}-90d.csv.gz"
    with gzip.open(f, "rt") as fh:
        rows = [l.strip().split(",") for l in fh if l.strip() and not l.startswith("openTime")]
    ts = [int(r[0]) for r in rows]
    days = np.array([int(t / 86400000) for t in ts])
    return days

OUT = "/tmp/sweep-t25"
FEE = 0.001
MIN_TRIG = 30
W = 20

def _roll_z(series, n=W):
    """Rolling z-score over window n, NaN-safe."""
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        m = win.mean()
        sd = win.std()
        if sd <= 0 or np.isnan(sd):
            continue
        out[i] = (series[i] - m) / sd
    return out

def _roll_pct(series, n=W):
    """Rolling percentile: rank of current value within window / n."""
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win <= series[i]).mean()
    return out

def _roll_slope(series, n=W):
    """Rolling linear regression slope over window n."""
    out = np.full(len(series), np.nan)
    x = np.arange(n, dtype=float)
    xm = x.mean()
    denom = ((x - xm) ** 2).sum()
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        ym = win.mean()
        if denom <= 0:
            continue
        out[i] = ((x - xm) * (win - ym)).sum() / denom
    return out

def _roll_acc(series, n=W):
    """Rolling acceleration: slope of the slope."""
    return _roll_slope(_roll_slope(series, n), n)

def _roll_cross_up(series, thr, n=W):
    """1 where value crosses above threshold within window (any crossing)."""
    out = np.zeros(len(series), dtype=bool)
    prev = np.roll(series, 1)
    prev[0] = np.nan
    up = (series > thr) & (prev <= thr)
    for i in range(n - 1, len(series)):
        seg = up[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.any()
    return out

def _roll_cross_down(series, thr, n=W):
    """1 where value crosses below threshold within window (any crossing)."""
    out = np.zeros(len(series), dtype=bool)
    prev = np.roll(series, 1)
    prev[0] = np.nan
    dn = (series < thr) & (prev >= thr)
    for i in range(n - 1, len(series)):
        seg = dn[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.any()
    return out

def _roll_touch(series, thr, n=W):
    """Count of times the value crossed the threshold within window."""
    out = np.zeros(len(series), dtype=float)
    prev = np.roll(series, 1)
    prev[0] = np.nan
    for i in range(n - 1, len(series)):
        seg = series[i - n + 1:i + 1]
        pseg = prev[i - n + 1:i + 1]
        if np.isnan(seg).any() or np.isnan(pseg).any():
            continue
        cross = (seg > thr) & (pseg <= thr)
        out[i] = cross.sum()
    return out

def _roll_ride(series, thr, n=W):
    """Fraction of the window where value stayed above the threshold."""
    out = np.zeros(len(series), dtype=float)
    for i in range(n - 1, len(series)):
        seg = series[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = (seg > thr).mean()
    return out

def _ema(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < 2:
        return out
    a = 2.0 / (n + 1)
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out

def _force(c, v):
    """Force Index: volume * (close - prev close)."""
    prev = np.roll(c, 1)
    prev[0] = np.nan
    return v * (c - prev)

def _vpt(c, v):
    """VPT: cumulative sum of volume * ROC(1)."""
    prev = np.roll(c, 1)
    prev[0] = np.nan
    with np.errstate(divide="ignore", invalid="ignore"):
        roc1 = np.where(prev == 0, 0.0, (c - prev) / np.where(prev == 0, 1.0, prev))
    return np.cumsum(v * np.nan_to_num(roc1))

def _pvt(c, v):
    """PVT: cumulative sum of volume * (close - prev close)/prev close."""
    return _vpt(c, v)

def _vwclose(c, v):
    """Volume-weighted close: close * volume / mean(volume)."""
    return c * v / np.mean(v)

def _macd(x, fast=12, slow=26, sig=9):
    line = _ema(x, fast) - _ema(x, slow)
    sigline = _ema(np.nan_to_num(line), sig)
    return line, sigline

def _vwmacd(c, v):
    return _macd(_vwclose(c, v))

def _rsi(x, n=14):
    out = np.full(len(x), np.nan)
    if len(x) <= n:
        return out
    d = np.diff(x)
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    au = np.convolve(up, np.ones(n), "valid")
    ad = np.convolve(dn, np.ones(n), "valid")
    au = np.concatenate([np.full(n, np.nan), au])
    ad = np.concatenate([np.full(n, np.nan), ad])
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = au / ad
        r = 100 - 100 / (1 + rs)
    return r

def _vwrsi(c, v):
    return _rsi(_vwclose(c, v))

# ---------- signal registry ----------
SIGNALS = {}

def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

# Force family
def _force_base(o, h, lo, c, v):
    return _force(c, v)

def _force_ema(o, h, lo, c, v):
    return _ema(_force(c, v), 13)

def _force_div(o, h, lo, c, v):
    return _roll_z(_force(c, v), W) - _roll_z(c, W)

def _force_breakout(o, h, lo, c, v):
    return _roll_cross_up(_force(c, v), 0, W).astype(float)

def _force_breakdown(o, h, lo, c, v):
    return _roll_cross_down(_force(c, v), 0, W).astype(float)

def _force_support(o, h, lo, c, v):
    return (_force(c, v) > 0).astype(float)

def _force_resistance(o, h, lo, c, v):
    return (_force(c, v) < 0).astype(float)

def _force_pct(o, h, lo, c, v):
    return _roll_pct(_force(c, v), W)

def _force_z(o, h, lo, c, v):
    return _roll_z(_force(c, v), W)

for _n in [
    ("force", _force_base), ("force_ema", _force_ema), ("force_div", _force_div),
    ("force_breakout", _force_breakout), ("force_breakdown", _force_breakdown),
    ("force_support", _force_support), ("force_resistance", _force_resistance),
    ("force_pct", _force_pct), ("force_z", _force_z),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# VPT family
def _vpt_ma(o, h, lo, c, v):
    return _ema(_vpt(c, v), 9)

def _vpt_base(o, h, lo, c, v):
    return _vpt(c, v)

def _vpt_div(o, h, lo, c, v):
    return _roll_z(_vpt(c, v), W) - _roll_z(c, W)

def _vpt_acc(o, h, lo, c, v):
    return _roll_acc(_vpt(c, v), W)

def _vpt_breakout(o, h, lo, c, v):
    vpt = _vpt(c, v)
    ma = _ema(vpt, 9)
    return _roll_cross_up(vpt, ma, W).astype(float)

def _vpt_support(o, h, lo, c, v):
    vpt = _vpt(c, v)
    return (vpt > _ema(vpt, 9)).astype(float)

def _vpt_resistance(o, h, lo, c, v):
    vpt = _vpt(c, v)
    return (vpt < _ema(vpt, 9)).astype(float)

def _vpt_pct(o, h, lo, c, v):
    return _roll_pct(_vpt(c, v), W)

def _vpt_z(o, h, lo, c, v):
    return _roll_z(_vpt(c, v), W)

for _n in [
    ("vpt", _vpt_base), ("vpt_div", _vpt_div), ("vpt_acc", _vpt_acc),
    ("vpt_breakout", _vpt_breakout), ("vpt_support", _vpt_support),
    ("vpt_resistance", _vpt_resistance), ("vpt_pct", _vpt_pct), ("vpt_z", _vpt_z),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# PVT family
def _pvt_ma(o, h, lo, c, v):
    return _ema(_pvt(c, v), 9)

def _pvt_base(o, h, lo, c, v):
    return _pvt(c, v)

def _pvt_div(o, h, lo, c, v):
    return _roll_z(_pvt(c, v), W) - _roll_z(c, W)

def _pvt_acc(o, h, lo, c, v):
    return _roll_acc(_pvt(c, v), W)

def _pvt_breakout(o, h, lo, c, v):
    pvt = _pvt(c, v)
    ma = _ema(pvt, 9)
    return _roll_cross_up(pvt, ma, W).astype(float)

def _pvt_support(o, h, lo, c, v):
    pvt = _pvt(c, v)
    return (pvt > _ema(pvt, 9)).astype(float)

def _pvt_resistance(o, h, lo, c, v):
    pvt = _pvt(c, v)
    return (pvt < _ema(pvt, 9)).astype(float)

def _pvt_pct(o, h, lo, c, v):
    return _roll_pct(_pvt(c, v), W)

def _pvt_z(o, h, lo, c, v):
    return _roll_z(_pvt(c, v), W)

for _n in [
    ("pvt", _pvt_base), ("pvt_div", _pvt_div), ("pvt_acc", _pvt_acc),
    ("pvt_breakout", _pvt_breakout), ("pvt_support", _pvt_support),
    ("pvt_resistance", _pvt_resistance), ("pvt_pct", _pvt_pct), ("pvt_z", _pvt_z),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# VWMACD family
def _vwmacd_base(o, h, lo, c, v):
    return _vwmacd(c, v)[0]

def _vwmacd_hist(o, h, lo, c, v):
    line, sig = _vwmacd(c, v)
    return line - sig

def _vwmacd_sig(o, h, lo, c, v):
    return _vwmacd(c, v)[1]

def _vwmacd_div(o, h, lo, c, v):
    return _roll_z(_vwmacd(c, v)[0], W) - _roll_z(c, W)

def _vwmacd_cross(o, h, lo, c, v):
    line, sig = _vwmacd(c, v)
    prev_l, prev_s = np.roll(line, 1), np.roll(sig, 1)
    return ((line > sig) & (prev_l <= prev_s)).astype(float)

def _vwmacd_zc(o, h, lo, c, v):
    return _roll_touch(_vwmacd(c, v)[0], 0, W)

def _vwmacd_band(o, h, lo, c, v):
    return _roll_z(_vwmacd(c, v)[0], W)

def _vwmacd_pct(o, h, lo, c, v):
    return _roll_pct(_vwmacd(c, v)[0], W)

def _vwmacd_z(o, h, lo, c, v):
    return _roll_z(_vwmacd(c, v)[0], W)

def _vwmacd_slope(o, h, lo, c, v):
    return _roll_slope(_vwmacd(c, v)[0], W)

def _vwmacd_acc(o, h, lo, c, v):
    return _roll_acc(_vwmacd(c, v)[0], W)

def _vwmacd_breakout(o, h, lo, c, v):
    return _roll_cross_up(_vwmacd(c, v)[0], 0, W).astype(float)

def _vwmacd_breakdown(o, h, lo, c, v):
    return _roll_cross_down(_vwmacd(c, v)[0], 0, W).astype(float)

def _vwmacd_support(o, h, lo, c, v):
    return (_vwmacd(c, v)[0] > 0).astype(float)

def _vwmacd_resistance(o, h, lo, c, v):
    return (_vwmacd(c, v)[0] < 0).astype(float)

def _vwmacd_reversion(o, h, lo, c, v):
    zz = _roll_z(_vwmacd(c, v)[0], W)
    return ((zz > 2) | (zz < -2)).astype(float)

def _vwmacd_ride(o, h, lo, c, v):
    return _roll_ride(_vwmacd(c, v)[0], 0, W)

def _vwmacd_touch(o, h, lo, c, v):
    return _roll_touch(_vwmacd(c, v)[0], 0, W)

for _n in [
    ("vwmacd", _vwmacd_base), ("vwmacd_hist", _vwmacd_hist), ("vwmacd_sig", _vwmacd_sig),
    ("vwmacd_div", _vwmacd_div), ("vwmacd_cross", _vwmacd_cross), ("vwmacd_zc", _vwmacd_zc),
    ("vwmacd_band", _vwmacd_band), ("vwmacd_pct", _vwmacd_pct), ("vwmacd_z", _vwmacd_z),
    ("vwmacd_slope", _vwmacd_slope), ("vwmacd_acc", _vwmacd_acc),
    ("vwmacd_breakout", _vwmacd_breakout), ("vwmacd_breakdown", _vwmacd_breakdown),
    ("vwmacd_support", _vwmacd_support), ("vwmacd_resistance", _vwmacd_resistance),
    ("vwmacd_reversion", _vwmacd_reversion), ("vwmacd_ride", _vwmacd_ride),
    ("vwmacd_touch", _vwmacd_touch),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# VWRSI family
def _vwrsi_base(o, h, lo, c, v):
    return _vwrsi(c, v)

def _vwrsi_obos(o, h, lo, c, v):
    r = _vwrsi(c, v)
    return ((r > 70) | (r < 30)).astype(float)

def _vwrsi_pct(o, h, lo, c, v):
    return _roll_pct(_vwrsi(c, v), W)

def _vwrsi_z(o, h, lo, c, v):
    return _roll_z(_vwrsi(c, v), W)

for _n in [
    ("vwrsi", _vwrsi_base), ("vwrsi_obos", _vwrsi_obos),
    ("vwrsi_pct", _vwrsi_pct), ("vwrsi_z", _vwrsi_z),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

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
        for name, fn in SIGNALS.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche25-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche25-sweep.csv")

if __name__ == "__main__":
    main()
