#!/usr/bin/env python3
"""tranche23-signals.py : VWAP, MFI, and CMF family mean sweep for
tranche 23 (catalog entries 3401-3500).

Catalog content (verified against MASTERLIST and RESEARCH-NOTES-T23.md):
  - 18 options greeks (zomma, vega d/d, etc): DOCUMENTED SKIP (no CRV
    options market).
  - ~39 needs-other-data entries are kline-computable proxies: SWEEP.
  - ~30 genuinely new primitives (VWAP roll/pct/z/acc/breakout/support/
    resistance/reversion, MFI div/obos/band/pct/z/slope/acc/breakout/
    breakdown/support/resistance/reversion/ride/touch, CMF div/pct/z/
    acc/breakout/breakdown/support/resistance): SWEEP.

Each metric is a window-local rolling statistic, then z-scored (window
20) and thresholded at +/-2.0. Signal at bar i-1 predicts bar i, no
lookahead, via the proven evaluate().

Usage: python3 tranche23-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t23/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore
atr = _scr.atr
mfi = _scr.mfi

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

OUT = "/tmp/sweep-t23"
FEE = 0.001
MIN_TRIG = 30
W = 20

def _anchor_vwap(close, volume, day_idx):
    """Session-anchored VWAP: anchored at the first bar of each UTC day."""
    pv = close * volume
    out = np.full(len(close), np.nan)
    for d in np.unique(day_idx):
        sel = np.where(day_idx == d)[0]
        start = sel[0]
        c = np.cumsum(pv[start:])
        q = np.cumsum(volume[start:])
        with np.errstate(divide="ignore", invalid="ignore"):
            vw = c / q
        out[start:] = vw
    return out

def _roll_vwap(close, volume, n=W):
    """Rolling VWAP: sum(price*volume)/sum(volume) over window n."""
    out = np.full(len(close), np.nan)
    pv = close * volume
    for i in range(n - 1, len(close)):
        p = pv[i - n + 1:i + 1].sum()
        q = volume[i - n + 1:i + 1].sum()
        if q > 0:
            out[i] = p / q
    return out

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

def _roll_touch(series, lo, hi, n=W):
    """Count of times the value crossed either threshold within window."""
    out = np.zeros(len(series), dtype=float)
    prev = np.roll(series, 1)
    prev[0] = np.nan
    for i in range(n - 1, len(series)):
        seg = series[i - n + 1:i + 1]
        pseg = prev[i - n + 1:i + 1]
        if np.isnan(seg).any() or np.isnan(pseg).any():
            continue
        cross = ((seg > hi) & (pseg <= hi)) | ((seg < lo) & (pseg >= lo))
        out[i] = cross.sum()
    return out

def _cmf(h, lo, c, v, n=W):
    """Chaikin money flow: sum(volume*(2c-h-l)/(h-l))/sum(volume), n."""
    out = np.full(len(c), np.nan)
    hl = h - lo
    with np.errstate(divide="ignore", invalid="ignore"):
        mfm = np.where(hl > 0, v * (2 * c - h - lo) / np.where(hl == 0, np.nan, hl), 0.0)
    mfm = np.nan_to_num(mfm)
    for i in range(n - 1, len(c)):
        q = v[i - n + 1:i + 1].sum()
        if q > 0:
            out[i] = mfm[i - n + 1:i + 1].sum() / q
    return out

def _mfi(close, h, lo, c, v):
    return mfi(h, lo, c, v, 14)

# ---------- signal registry ----------
SIGNALS = {}

def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

# VWAP family
def _vwap_maker(fn):
    def make(day_idx):
        def f(o, h, lo, c, v):
            return _thr_high(fn(c, v, day_idx))
        return f
    return make

def _vwap_maker_low(fn):
    def make(day_idx):
        def f(o, h, lo, c, v):
            return _thr_low(fn(c, v, day_idx))
        return f
    return make

def _vw_roll(c, v, day_idx):
    return _roll_vwap(c, v, W)

def _vw_pct(c, v, day_idx):
    return _roll_pct(c / _roll_vwap(c, v, W), W)

def _vw_z(c, v, day_idx):
    rv = _roll_vwap(c, v, W)
    sd = _roll_z(c - rv, W)
    return sd

def _vw_acc(c, v, day_idx):
    return _roll_acc(_roll_vwap(c, v, W), W)

def _vw_breakout(c, v, day_idx):
    rv = _roll_vwap(c, v, W)
    return _roll_cross_up(c, rv, W).astype(float)

def _vw_support(c, v, day_idx):
    rv = _roll_vwap(c, v, W)
    return (c > rv).astype(float)

def _vw_resistance(c, v, day_idx):
    rv = _roll_vwap(c, v, W)
    return (c < rv).astype(float)

SIGNALS["vwap_roll_high"] = _vwap_maker(_vw_roll)
SIGNALS["vwap_roll_low"] = _vwap_maker_low(_vw_roll)
SIGNALS["vwap_pct_high"] = _vwap_maker(_vw_pct)
SIGNALS["vwap_pct_low"] = _vwap_maker_low(_vw_pct)
SIGNALS["vwap_z_high"] = _vwap_maker(_vw_z)
SIGNALS["vwap_z_low"] = _vwap_maker_low(_vw_z)
SIGNALS["vwap_acc_high"] = _vwap_maker(_vw_acc)
SIGNALS["vwap_acc_low"] = _vwap_maker_low(_vw_acc)
SIGNALS["vwap_breakout_high"] = _vwap_maker(_vw_breakout)
SIGNALS["vwap_breakout_low"] = _vwap_maker_low(_vw_breakout)
SIGNALS["vwap_support_high"] = _vwap_maker(_vw_support)
SIGNALS["vwap_support_low"] = _vwap_maker_low(_vw_support)
SIGNALS["vwap_resistance_high"] = _vwap_maker(_vw_resistance)
SIGNALS["vwap_resistance_low"] = _vwap_maker_low(_vw_resistance)

def _make_vwap_rev(day_idx, high=True):
    def f(o, h, lo, c, v):
        rv = _roll_vwap(c, v, W)
        a = atr(h, lo, c, 14)
        base = (c - rv) / a
        return _thr_high(base) if high else _thr_low(base)
    return f

def _make_vwap_rev_high(day_idx):
    return _make_vwap_rev(day_idx, True)

def _make_vwap_rev_low(day_idx):
    return _make_vwap_rev(day_idx, False)

SIGNALS["vwap_reversion_high"] = _make_vwap_rev_high
SIGNALS["vwap_reversion_low"] = _make_vwap_rev_low

# MFI family
def _mfi_z(close, h, lo, c, v):
    m = _mfi(close, h, lo, c, v)
    return _roll_z(m, W)

def _mfi_base(close, h, lo, c, v):
    return _mfi(close, h, lo, c, v)

def _mfi_div(close, h, lo, c, v):
    m = _mfi(close, h, lo, c, v)
    pz = _roll_z(c, W)
    return _roll_z(m, W) - pz

def _mfi_obos(close, h, lo, c, v):
    m = _mfi(close, h, lo, c, v)
    return (m > 80) | (m < 20)

def _mfi_band(close, h, lo, c, v):
    return _mfi_z(close, h, lo, c, v)

def _mfi_pct(close, h, lo, c, v):
    return _roll_pct(_mfi(close, h, lo, c, v), W)

def _mfi_slope(close, h, lo, c, v):
    return _roll_slope(_mfi(close, h, lo, c, v), W)

def _mfi_acc(close, h, lo, c, v):
    return _roll_acc(_mfi(close, h, lo, c, v), W)

def _mfi_breakout(close, h, lo, c, v):
    return _roll_cross_up(_mfi(close, h, lo, c, v), 80, W).astype(float)

def _mfi_breakdown(close, h, lo, c, v):
    return _roll_cross_down(_mfi(close, h, lo, c, v), 20, W).astype(float)

def _mfi_support(close, h, lo, c, v):
    return (_mfi(close, h, lo, c, v) > 50).astype(float)

def _mfi_resistance(close, h, lo, c, v):
    return (_mfi(close, h, lo, c, v) < 50).astype(float)

def _mfi_reversion(close, h, lo, c, v):
    return ((_roll_z(_mfi(close, h, lo, c, v), W) > 2) |
            (_roll_z(_mfi(close, h, lo, c, v), W) < -2)).astype(float)

def _mfi_ride(close, h, lo, c, v):
    out = np.zeros(len(close), dtype=float)
    m = _mfi(close, h, lo, c, v)
    for i in range(W - 1, len(close)):
        seg = m[i - W + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = (seg > 50).mean()
    return out

def _mfi_touch(close, h, lo, c, v):
    return _roll_touch(_mfi(close, h, lo, c, v), 20, 80, W)

for _n in [
    ("mfi_div", _mfi_div), ("mfi_obos", _mfi_obos), ("mfi_band", _mfi_band),
    ("mfi_pct", _mfi_pct), ("mfi_z", _mfi_z), ("mfi_slope", _mfi_slope),
    ("mfi_acc", _mfi_acc), ("mfi_breakout", _mfi_breakout),
    ("mfi_breakdown", _mfi_breakdown), ("mfi_support", _mfi_support),
    ("mfi_resistance", _mfi_resistance), ("mfi_reversion", _mfi_reversion),
    ("mfi_ride", _mfi_ride), ("mfi_touch", _mfi_touch),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(c, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(c, h, lo, c, v)))(_n[1])

# CMF family
def _cmf_z(close, h, lo, c, v):
    return _roll_z(_cmf(h, lo, c, v), W)

def _cmf_div(close, h, lo, c, v):
    return _cmf_z(close, h, lo, c, v) - _roll_z(c, W)

def _cmf_pct(close, h, lo, c, v):
    return _roll_pct(_cmf(h, lo, c, v), W)

def _cmf_acc(close, h, lo, c, v):
    return _roll_acc(_cmf(h, lo, c, v), W)

def _cmf_breakout(close, h, lo, c, v):
    return _roll_cross_up(_cmf(h, lo, c, v), 0, W).astype(float)

def _cmf_breakdown(close, h, lo, c, v):
    return _roll_cross_down(_cmf(h, lo, c, v), 0, W).astype(float)

def _cmf_support(close, h, lo, c, v):
    return (_cmf(h, lo, c, v) > 0).astype(float)

def _cmf_resistance(close, h, lo, c, v):
    return (_cmf(h, lo, c, v) < 0).astype(float)

for _n in [
    ("cmf_div", _cmf_div), ("cmf_pct", _cmf_pct), ("cmf_z", _cmf_z),
    ("cmf_acc", _cmf_acc), ("cmf_breakout", _cmf_breakout),
    ("cmf_breakdown", _cmf_breakdown), ("cmf_support", _cmf_support),
    ("cmf_resistance", _cmf_resistance),
]:
    SIGNALS[f"{_n[0]}_high"] = (lambda fn: lambda o, h, lo, c, v: _thr_high(fn(c, h, lo, c, v)))(_n[1])
    SIGNALS[f"{_n[0]}_low"] = (lambda fn: lambda o, h, lo, c, v: _thr_low(fn(c, h, lo, c, v)))(_n[1])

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
        day_idx = _load_ts(tf)
        SIGNALS["vwap_roll_high"] = _vwap_maker(_vw_roll)(day_idx)
        SIGNALS["vwap_roll_low"] = _vwap_maker_low(_vw_roll)(day_idx)
        SIGNALS["vwap_pct_high"] = _vwap_maker(_vw_pct)(day_idx)
        SIGNALS["vwap_pct_low"] = _vwap_maker_low(_vw_pct)(day_idx)
        SIGNALS["vwap_z_high"] = _vwap_maker(_vw_z)(day_idx)
        SIGNALS["vwap_z_low"] = _vwap_maker_low(_vw_z)(day_idx)
        SIGNALS["vwap_acc_high"] = _vwap_maker(_vw_acc)(day_idx)
        SIGNALS["vwap_acc_low"] = _vwap_maker_low(_vw_acc)(day_idx)
        SIGNALS["vwap_breakout_high"] = _vwap_maker(_vw_breakout)(day_idx)
        SIGNALS["vwap_breakout_low"] = _vwap_maker_low(_vw_breakout)(day_idx)
        SIGNALS["vwap_support_high"] = _vwap_maker(_vw_support)(day_idx)
        SIGNALS["vwap_support_low"] = _vwap_maker_low(_vw_support)(day_idx)
        SIGNALS["vwap_resistance_high"] = _vwap_maker(_vw_resistance)(day_idx)
        SIGNALS["vwap_resistance_low"] = _vwap_maker_low(_vw_resistance)(day_idx)
        SIGNALS["vwap_reversion_high"] = _make_vwap_rev_high(day_idx)
        SIGNALS["vwap_reversion_low"] = _make_vwap_rev_low(day_idx)
        for name, fn in SIGNALS.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche23-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche23-sweep.csv")

if __name__ == "__main__":
    main()
