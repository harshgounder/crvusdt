#!/usr/bin/env python3
"""tranche24-signals.py : Chaikin, A/D line, NVI/PVI, and EOM family
mean sweep for tranche 24 (catalog entries 3501-3600).

Catalog content (verified against MASTERLIST and RESEARCH-NOTES-T24.md):
  - 49 needs-other-data entries are kline-computable proxies: SWEEP.
  - 2 not-a-signal entries (NVI, PVI base indices): documented skip,
    the variants below are the signals.
  - ~36 genuinely new primitives (chaikin div/cross/zc/band/pct/z/slope/
    acc/breakout/breakdown/support/resistance/reversion/ride/touch,
    adl div/acc/breakout/support/resistance/pct/z, nvi/pvi ema/pct/z,
    eom ema/div/breakout/support/resistance/pct/z): SWEEP.

Each metric is a window-local rolling statistic, then z-scored (window
20) and thresholded at +/-2.0. Signal at bar i-1 predicts bar i, no
lookahead, via the proven evaluate().

Usage: python3 tranche24-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t24/]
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

OUT = "/tmp/sweep-t24"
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

def _adl(h, lo, c, v):
    """A/D line: cumulative sum of ((c-lo)-(h-c))/(h-lo)*v, guard h==lo."""
    hl = h - lo
    with np.errstate(divide="ignore", invalid="ignore"):
        mfm = np.where(hl == 0, 0.0, ((c - lo) - (h - c)) / np.where(hl == 0, 1.0, hl))
    mfm = np.nan_to_num(mfm) * v
    return np.cumsum(mfm)

def _chaikin(h, lo, c, v):
    """Chaikin Oscillator: EMA(ADL,3) - EMA(ADL,10)."""
    adl = _adl(h, lo, c, v)
    return _ema(adl, 3) - _ema(adl, 10)

def _ema(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < 2:
        return out
    a = 2.0 / (n + 1)
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out

def _nvi(c, v):
    """NVI: cumulative product of (1 + return) on down-volume days."""
    ret = np.zeros(len(c))
    ret[1:] = (c[1:] - c[:-1]) / c[:-1]
    out = np.ones(len(c))
    for i in range(1, len(c)):
        out[i] = out[i - 1]
        if v[i] < v[i - 1]:
            out[i] = out[i - 1] * (1 + ret[i])
    return out

def _pvi(c, v):
    """PVI: cumulative product of (1 + return) on up-volume days."""
    ret = np.zeros(len(c))
    ret[1:] = (c[1:] - c[:-1]) / c[:-1]
    out = np.ones(len(c))
    for i in range(1, len(c)):
        out[i] = out[i - 1]
        if v[i] > v[i - 1]:
            out[i] = out[i - 1] * (1 + ret[i])
    return out

def _eom(h, lo, v):
    """EOM: ((h+lo)/2 - prev(h+lo)/2) / (volume / (high-low)), guard div0."""
    mid = (h + lo) / 2.0
    prev = np.roll(mid, 1)
    prev[0] = np.nan
    dm = mid - prev
    hl = h - lo
    with np.errstate(divide="ignore", invalid="ignore"):
        box = np.where(hl == 0, np.nan, v / np.where(hl == 0, 1.0, hl))
    out = np.full(len(v), np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        out[1:] = dm[1:] / box[1:]
    return out

# ---------- signal registry ----------
SIGNALS = {}

def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

# Chaikin family
def _ch_base(o, h, lo, c, v):
    return _chaikin(h, lo, c, v)

def _ch_div(o, h, lo, c, v):
    return _roll_z(_chaikin(h, lo, c, v), W) - _roll_z(c, W)

def _ch_cross(o, h, lo, c, v):
    return _roll_cross_up(_chaikin(h, lo, c, v), 0, W).astype(float)

def _ch_zc(o, h, lo, c, v):
    return _roll_touch(_chaikin(h, lo, c, v), 0, W)

def _ch_band(o, h, lo, c, v):
    return _roll_z(_chaikin(h, lo, c, v), W)

def _ch_pct(o, h, lo, c, v):
    return _roll_pct(_chaikin(h, lo, c, v), W)

def _ch_z(o, h, lo, c, v):
    return _roll_z(_chaikin(h, lo, c, v), W)

def _ch_slope(o, h, lo, c, v):
    return _roll_slope(_chaikin(h, lo, c, v), W)

def _ch_acc(o, h, lo, c, v):
    return _roll_acc(_chaikin(h, lo, c, v), W)

def _ch_breakout(o, h, lo, c, v):
    return _roll_cross_up(_chaikin(h, lo, c, v), 0, W).astype(float)

def _ch_breakdown(o, h, lo, c, v):
    return _roll_cross_down(_chaikin(h, lo, c, v), 0, W).astype(float)

def _ch_support(o, h, lo, c, v):
    return (_chaikin(h, lo, c, v) > 0).astype(float)

def _ch_resistance(o, h, lo, c, v):
    return (_chaikin(h, lo, c, v) < 0).astype(float)

def _ch_reversion(o, h, lo, c, v):
    zz = _roll_z(_chaikin(h, lo, c, v), W)
    return ((zz > 2) | (zz < -2)).astype(float)

def _ch_ride(o, h, lo, c, v):
    return _roll_ride(_chaikin(h, lo, c, v), 0, W)

def _ch_touch(o, h, lo, c, v):
    return _roll_touch(_chaikin(h, lo, c, v), 0, W)

for _n in [
    ("chaikin", _ch_base), ("chaikin_div", _ch_div), ("chaikin_cross", _ch_cross),
    ("chaikin_zc", _ch_zc), ("chaikin_band", _ch_band), ("chaikin_pct", _ch_pct),
    ("chaikin_z", _ch_z), ("chaikin_slope", _ch_slope), ("chaikin_acc", _ch_acc),
    ("chaikin_breakout", _ch_breakout), ("chaikin_breakdown", _ch_breakdown),
    ("chaikin_support", _ch_support), ("chaikin_resistance", _ch_resistance),
    ("chaikin_reversion", _ch_reversion), ("chaikin_ride", _ch_ride),
    ("chaikin_touch", _ch_touch),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# A/D line family
def _adl_base(o, h, lo, c, v):
    return _adl(h, lo, c, v)

def _adl_div(o, h, lo, c, v):
    return _roll_z(_adl(h, lo, c, v), W) - _roll_z(c, W)

def _adl_acc(o, h, lo, c, v):
    return _roll_acc(_adl(h, lo, c, v), W)

def _adl_ma(o, h, lo, c, v):
    return _ema(_adl(h, lo, c, v), 9)

def _adl_breakout(o, h, lo, c, v):
    adl = _adl(h, lo, c, v)
    ma = _ema(adl, 9)
    return _roll_cross_up(adl, ma, W).astype(float)

def _adl_support(o, h, lo, c, v):
    adl = _adl(h, lo, c, v)
    ma = _ema(adl, 9)
    return (adl > ma).astype(float)

def _adl_resistance(o, h, lo, c, v):
    adl = _adl(h, lo, c, v)
    ma = _ema(adl, 9)
    return (adl < ma).astype(float)

def _adl_pct(o, h, lo, c, v):
    return _roll_pct(_adl(h, lo, c, v), W)

def _adl_z(o, h, lo, c, v):
    return _roll_z(_adl(h, lo, c, v), W)

for _n in [
    ("adl", _adl_base), ("adl_div", _adl_div), ("adl_acc", _adl_acc),
    ("adl_breakout", _adl_breakout), ("adl_support", _adl_support),
    ("adl_resistance", _adl_resistance), ("adl_pct", _adl_pct), ("adl_z", _adl_z),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# NVI/PVI family
def _nvi_ema(o, h, lo, c, v):
    return _ema(_nvi(c, v), 9)

def _nvi_pct(o, h, lo, c, v):
    return _roll_pct(_nvi(c, v), W)

def _nvi_z(o, h, lo, c, v):
    return _roll_z(_nvi(c, v), W)

def _pvi_ema(o, h, lo, c, v):
    return _ema(_pvi(c, v), 9)

def _pvi_pct(o, h, lo, c, v):
    return _roll_pct(_pvi(c, v), W)

def _pvi_z(o, h, lo, c, v):
    return _roll_z(_pvi(c, v), W)

for _n in [
    ("nvi_ema", _nvi_ema), ("nvi_pct", _nvi_pct), ("nvi_z", _nvi_z),
    ("pvi_ema", _pvi_ema), ("pvi_pct", _pvi_pct), ("pvi_z", _pvi_z),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(o, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(o, h, lo, c, v)))(_n[1])

# EOM family
def _eom_ema(o, h, lo, c, v):
    return _ema(np.nan_to_num(_eom(h, lo, v)), 9)

def _eom_div(o, h, lo, c, v):
    return _roll_z(np.nan_to_num(_eom(h, lo, v)), W) - _roll_z(c, W)

def _eom_breakout(o, h, lo, c, v):
    return _roll_cross_up(np.nan_to_num(_eom(h, lo, v)), 0, W).astype(float)

def _eom_support(o, h, lo, c, v):
    return (np.nan_to_num(_eom(h, lo, v)) > 0).astype(float)

def _eom_resistance(o, h, lo, c, v):
    return (np.nan_to_num(_eom(h, lo, v)) < 0).astype(float)

def _eom_pct(o, h, lo, c, v):
    return _roll_pct(np.nan_to_num(_eom(h, lo, v)), W)

def _eom_z(o, h, lo, c, v):
    return _roll_z(np.nan_to_num(_eom(h, lo, v)), W)

for _n in [
    ("eom_ema", _eom_ema), ("eom_div", _eom_div), ("eom_breakout", _eom_breakout),
    ("eom_support", _eom_support), ("eom_resistance", _eom_resistance),
    ("eom_pct", _eom_pct), ("eom_z", _eom_z),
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

    with open(f"{args.out}/tranche24-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche24-sweep.csv")

if __name__ == "__main__":
    main()
