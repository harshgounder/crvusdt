#!/usr/bin/env python3
"""tranche26-signals.py : VWRSI, VWStoch, VWCCI, VWATR families and their
transforms mean sweep for tranche 26 (catalog entries 3701-3800).

Each family is a volume-weighted indicator built on vwc = close * volume /
mean(volume) (same as t25's _vwclose). Each metric is a window-local
rolling statistic (window 20), then z-scored and thresholded at +/-2.0.
Signal at bar i-1 predicts bar i, no lookahead, via the shared evaluate().

Helpers, evaluate(), FEE/MIN_TRIG/W are imported from tranche25-signals.py
to keep one source of truth.

Usage: python3 tranche26-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t26/]
"""
import os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "tranche25_signals", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tranche25-signals.py"))
t25 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t25)

_roll_z = t25._roll_z
_roll_pct = t25._roll_pct
_roll_slope = t25._roll_slope
_roll_acc = t25._roll_acc
_roll_cross_up = t25._roll_cross_up
_roll_cross_down = t25._roll_cross_down
_roll_touch = t25._roll_touch
_roll_ride = t25._roll_ride
_vwclose = t25._vwclose
_rsi = t25._rsi
_ema = t25._ema
evaluate = t25.evaluate
FEE = t25.FEE
MIN_TRIG = t25.MIN_TRIG
W = t25.W
load = t25.load
zscore = t25.zscore

import gzip, csv

OUT = "/tmp/sweep-t26"
SIGNALS = {}

# ---------- new rolling helpers ----------
def _roll_max(series, n=W):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = win.max()
    return out

def _roll_min(series, n=W):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = win.min()
    return out

def _roll_mean(series, n=W):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = win.mean()
    return out

def _roll_rank(series, n=W):
    """Rolling rank: fraction of the window at or below current value."""
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win <= series[i]).mean()
    return out

def _roll_norm(series, n=W):
    """Rolling normalized: (x - min) / (max - min) over the window."""
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        rng = win.max() - win.min()
        if rng <= 0 or np.isnan(rng):
            continue
        out[i] = (series[i] - win.min()) / rng
    return out

def _roll_std(series, n=W):
    """Rolling standardized: (x - mean) / std over the window."""
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        sd = win.std()
        if sd <= 0 or np.isnan(sd):
            continue
        out[i] = (series[i] - win.mean()) / sd
    return out

def _roll_curv(series, n=W):
    """Rolling curvature: slope of the slope of the slope."""
    return _roll_slope(_roll_slope(_roll_slope(series, n), n), n)

def _roll_dur(series, lo, hi, n=W):
    """Fraction of the window spent outside the [lo, hi] band."""
    out = np.zeros(len(series), dtype=float)
    band = (series > hi) | (series < lo)
    for i in range(n - 1, len(series)):
        seg = band[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.mean()
    return out

# ---------- volume-weighted indicator bases ----------
def _stoch(x, n=14, sm=3):
    """Stochastic %K of a single series, smoothed by EMA(sm)."""
    ll = _roll_min(x, n)
    hh = _roll_max(x, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        k = 100 * (x - ll) / (hh - ll)
    k = np.where(np.isfinite(k), k, np.nan)
    d = _ema(np.nan_to_num(k), sm)
    return k, d

def _cci(x, n=20):
    """CCI of a single series (typical-price style over window n)."""
    m = _roll_mean(x, n)
    md = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(m[i]):
            continue
        md[i] = np.mean(np.abs(win - m[i]))
    with np.errstate(divide="ignore", invalid="ignore"):
        return (x - m) / (0.015 * md)

def _atr(x, n=14):
    """ATR of a single series: EMA of |bar-to-bar change|."""
    prev = np.roll(x, 1)
    prev[0] = np.nan
    tr = np.abs(x - prev)
    return _ema(np.nan_to_num(tr), n)

# ---------- threshold wrappers ----------
def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

def _reg(name, fn):
    SIGNALS[f"{name}_high"] = (lambda f: lambda o, h, lo, c, v: _thr_high(f(o, h, lo, c, v)))(fn)
    SIGNALS[f"{name}_low"] = (lambda f: lambda o, h, lo, c, v: _thr_low(f(o, h, lo, c, v)))(fn)

# ================= VWRSI family (24) =================
def _vwrsib(o, h, lo, c, v):
    return _rsi(_vwclose(c, v), 14)

def _vwrsidiv(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return _roll_z(r, W) - _roll_z(c, W)

def _vwrsiobos(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return ((r > 80) | (r < 20)).astype(float)

def _vwrsi_band(o, h, lo, c, v):
    return _roll_z(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_env(o, h, lo, c, v):
    return _roll_z(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_pct(o, h, lo, c, v):
    return _roll_pct(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_z(o, h, lo, c, v):
    return _roll_z(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_rank(o, h, lo, c, v):
    return _roll_rank(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_norm(o, h, lo, c, v):
    return _roll_norm(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_std(o, h, lo, c, v):
    return _roll_std(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_log(o, h, lo, c, v):
    return np.log(_vwrsib(o, h, lo, c, v) + 1)

def _vwrsi_sqrt(o, h, lo, c, v):
    return np.sqrt(_vwrsib(o, h, lo, c, v))

def _vwrsi_pow(o, h, lo, c, v):
    return _vwrsib(o, h, lo, c, v) ** 2

def _vwrsi_root(o, h, lo, c, v):
    return _vwrsib(o, h, lo, c, v) ** 0.5

def _vwrsi_slope(o, h, lo, c, v):
    return _roll_slope(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_acc(o, h, lo, c, v):
    return _roll_acc(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_curv(o, h, lo, c, v):
    return _roll_curv(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_breakout(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return _roll_cross_up(r, _roll_max(r, W), W).astype(float)

def _vwrsi_breakdown(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return _roll_cross_down(r, _roll_min(r, W), W).astype(float)

def _vwrsi_support(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return (r > _roll_min(r, W)).astype(float)

def _vwrsi_resistance(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return (r < _roll_max(r, W)).astype(float)

def _vwrsi_reversion(o, h, lo, c, v):
    return -_roll_z(_vwrsib(o, h, lo, c, v), W)

def _vwrsi_ride(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return (r > _roll_mean(r, W)).astype(float)

def _vwrsi_touch_cnt(o, h, lo, c, v):
    r = _vwrsib(o, h, lo, c, v)
    return _roll_touch(r, 80, W) + _roll_touch(r, 20, W)

def _vwrsi_touch_dur(o, h, lo, c, v):
    return _roll_dur(_vwrsib(o, h, lo, c, v), 20, 80, W)

_vwrsi_prims = [
    ("vwrsi", _vwrsib), ("vwrsi_div", _vwrsidiv), ("vwrsi_obos", _vwrsiobos),
    ("vwrsi_band", _vwrsi_band), ("vwrsi_env", _vwrsi_env), ("vwrsi_pct", _vwrsi_pct),
    ("vwrsi_z", _vwrsi_z), ("vwrsi_rank", _vwrsi_rank), ("vwrsi_norm", _vwrsi_norm),
    ("vwrsi_std", _vwrsi_std), ("vwrsi_log", _vwrsi_log), ("vwrsi_sqrt", _vwrsi_sqrt),
    ("vwrsi_pow", _vwrsi_pow), ("vwrsi_root", _vwrsi_root), ("vwrsi_slope", _vwrsi_slope),
    ("vwrsi_acc", _vwrsi_acc), ("vwrsi_curv", _vwrsi_curv),
    ("vwrsi_breakout", _vwrsi_breakout), ("vwrsi_breakdown", _vwrsi_breakdown),
    ("vwrsi_support", _vwrsi_support), ("vwrsi_resistance", _vwrsi_resistance),
    ("vwrsi_reversion", _vwrsi_reversion), ("vwrsi_ride", _vwrsi_ride),
    ("vwrsi_touch_cnt", _vwrsi_touch_cnt), ("vwrsi_touch_dur", _vwrsi_touch_dur),
]

# ================= VWStoch family (10) =================
def _vwstoch(o, h, lo, c, v):
    return _stoch(_vwclose(c, v))[0]

def _vwstoch_div(o, h, lo, c, v):
    s = _vwstoch(o, h, lo, c, v)
    return _roll_z(s, W) - _roll_z(c, W)

def _vwstoch_cross(o, h, lo, c, v):
    s, d = _stoch(_vwclose(c, v))
    prev_s, prev_d = np.roll(s, 1), np.roll(d, 1)
    prev_s[0], prev_d[0] = np.nan, np.nan
    return ((s > d) & (prev_s <= prev_d)).astype(float)

def _vwstoch_pct(o, h, lo, c, v):
    return _roll_pct(_vwstoch(o, h, lo, c, v), W)

def _vwstoch_z(o, h, lo, c, v):
    return _roll_z(_vwstoch(o, h, lo, c, v), W)

def _vwstoch_acc(o, h, lo, c, v):
    return _roll_acc(_vwstoch(o, h, lo, c, v), W)

def _vwstoch_breakout(o, h, lo, c, v):
    s = _vwstoch(o, h, lo, c, v)
    return _roll_cross_up(s, _roll_max(s, W), W).astype(float)

def _vwstoch_support(o, h, lo, c, v):
    s = _vwstoch(o, h, lo, c, v)
    return (s > _roll_min(s, W)).astype(float)

def _vwstoch_resistance(o, h, lo, c, v):
    s = _vwstoch(o, h, lo, c, v)
    return (s < _roll_max(s, W)).astype(float)

def _vwstoch_reversion(o, h, lo, c, v):
    return -_roll_z(_vwstoch(o, h, lo, c, v), W)

def _vwstoch_breakdown(o, h, lo, c, v):
    s = _vwstoch(o, h, lo, c, v)
    return _roll_cross_down(s, _roll_min(s, W), W).astype(float)

_vwstoch_prims = [
    ("vwstoch", _vwstoch), ("vwstoch_div", _vwstoch_div), ("vwstoch_cross", _vwstoch_cross),
    ("vwstoch_pct", _vwstoch_pct), ("vwstoch_z", _vwstoch_z), ("vwstoch_acc", _vwstoch_acc),
    ("vwstoch_breakout", _vwstoch_breakout), ("vwstoch_support", _vwstoch_support),
    ("vwstoch_resistance", _vwstoch_resistance), ("vwstoch_reversion", _vwstoch_reversion),
    ("vwstoch_breakdown", _vwstoch_breakdown),
]

# ================= VWCCI family (26) =================
def _vwcci(o, h, lo, c, v):
    return _cci(_vwclose(c, v), 20)

def _vwcci_div(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return _roll_z(x, W) - _roll_z(c, W)

def _vwcci_obos(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return ((x > 100) | (x < -100)).astype(float)

def _vwcci_band(o, h, lo, c, v):
    return _roll_z(_vwcci(o, h, lo, c, v), W)

def _vwcci_env(o, h, lo, c, v):
    return _roll_z(_vwcci(o, h, lo, c, v), W)

def _vwcci_pct(o, h, lo, c, v):
    return _roll_pct(_vwcci(o, h, lo, c, v), W)

def _vwcci_z(o, h, lo, c, v):
    return _roll_z(_vwcci(o, h, lo, c, v), W)

def _vwcci_rank(o, h, lo, c, v):
    return _roll_rank(_vwcci(o, h, lo, c, v), W)

def _vwcci_norm(o, h, lo, c, v):
    return _roll_norm(_vwcci(o, h, lo, c, v), W)

def _vwcci_std(o, h, lo, c, v):
    return _roll_std(_vwcci(o, h, lo, c, v), W)

def _vwcci_log(o, h, lo, c, v):
    return np.log(_vwcci(o, h, lo, c, v) + 101)

def _vwcci_sqrt(o, h, lo, c, v):
    return np.sqrt(_vwcci(o, h, lo, c, v) + 101)

def _vwcci_pow(o, h, lo, c, v):
    return _vwcci(o, h, lo, c, v) ** 2

def _vwcci_root(o, h, lo, c, v):
    return _vwcci(o, h, lo, c, v) ** 0.5

def _vwcci_slope(o, h, lo, c, v):
    return _roll_slope(_vwcci(o, h, lo, c, v), W)

def _vwcci_acc(o, h, lo, c, v):
    return _roll_acc(_vwcci(o, h, lo, c, v), W)

def _vwcci_curv(o, h, lo, c, v):
    return _roll_curv(_vwcci(o, h, lo, c, v), W)

def _vwcci_breakout(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return _roll_cross_up(x, _roll_max(x, W), W).astype(float)

def _vwcci_breakdown(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return _roll_cross_down(x, _roll_min(x, W), W).astype(float)

def _vwcci_support(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return (x > _roll_min(x, W)).astype(float)

def _vwcci_resistance(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return (x < _roll_max(x, W)).astype(float)

def _vwcci_reversion(o, h, lo, c, v):
    return -_roll_z(_vwcci(o, h, lo, c, v), W)

def _vwcci_ride(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return (x > _roll_mean(x, W)).astype(float)

def _vwcci_touch_cnt(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    return _roll_touch(x, 100, W) + _roll_touch(x, -100, W)

def _vwcci_touch_dur(o, h, lo, c, v):
    return _roll_dur(_vwcci(o, h, lo, c, v), -100, 100, W)

def _vwcci_breakout2(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    ax = np.abs(x)
    return _roll_cross_up(ax, _roll_max(ax, W), W).astype(float)

def _vwcci_breakdown2(o, h, lo, c, v):
    x = _vwcci(o, h, lo, c, v)
    ax = np.abs(x)
    return _roll_cross_down(ax, _roll_min(ax, W), W).astype(float)

_vwcci_prims = [
    ("vwcci", _vwcci), ("vwcci_div", _vwcci_div), ("vwcci_obos", _vwcci_obos),
    ("vwcci_band", _vwcci_band), ("vwcci_env", _vwcci_env), ("vwcci_pct", _vwcci_pct),
    ("vwcci_z", _vwcci_z), ("vwcci_rank", _vwcci_rank), ("vwcci_norm", _vwcci_norm),
    ("vwcci_std", _vwcci_std), ("vwcci_log", _vwcci_log), ("vwcci_sqrt", _vwcci_sqrt),
    ("vwcci_pow", _vwcci_pow), ("vwcci_root", _vwcci_root), ("vwcci_slope", _vwcci_slope),
    ("vwcci_acc", _vwcci_acc), ("vwcci_curv", _vwcci_curv),
    ("vwcci_breakout", _vwcci_breakout), ("vwcci_breakdown", _vwcci_breakdown),
    ("vwcci_support", _vwcci_support), ("vwcci_resistance", _vwcci_resistance),
    ("vwcci_reversion", _vwcci_reversion), ("vwcci_ride", _vwcci_ride),
    ("vwcci_touch_cnt", _vwcci_touch_cnt), ("vwcci_touch_dur", _vwcci_touch_dur),
    ("vwcci_breakout2", _vwcci_breakout2), ("vwcci_breakdown2", _vwcci_breakdown2),
]

# ================= VWATR family (17) =================
def _vwatr(o, h, lo, c, v):
    return _atr(_vwclose(c, v), 14)

def _vwatr_band(o, h, lo, c, v):
    return _roll_z(_vwatr(o, h, lo, c, v), W)

def _vwatr_channel(o, h, lo, c, v):
    vwc = _vwclose(c, v)
    return (vwc - _vwatr(o, h, lo, c, v)) / vwc

def _vwatr_env(o, h, lo, c, v):
    return _roll_z(_vwatr(o, h, lo, c, v), W)

def _vwatr_stop(o, h, lo, c, v):
    vwc = _vwclose(c, v)
    return (vwc - 2 * _vwatr(o, h, lo, c, v)) / vwc

def _vwatr_pct(o, h, lo, c, v):
    return _roll_pct(_vwatr(o, h, lo, c, v), W)

def _vwatr_z(o, h, lo, c, v):
    return _roll_z(_vwatr(o, h, lo, c, v), W)

def _vwatr_rank(o, h, lo, c, v):
    return _roll_rank(_vwatr(o, h, lo, c, v), W)

def _vwatr_norm(o, h, lo, c, v):
    return _roll_norm(_vwatr(o, h, lo, c, v), W)

def _vwatr_std(o, h, lo, c, v):
    return _roll_std(_vwatr(o, h, lo, c, v), W)

def _vwatr_log(o, h, lo, c, v):
    return np.log(_vwatr(o, h, lo, c, v) + 1)

def _vwatr_sqrt(o, h, lo, c, v):
    return np.sqrt(_vwatr(o, h, lo, c, v))

def _vwatr_pow(o, h, lo, c, v):
    return _vwatr(o, h, lo, c, v) ** 2

def _vwatr_root(o, h, lo, c, v):
    return _vwatr(o, h, lo, c, v) ** 0.5

def _vwatr_slope(o, h, lo, c, v):
    return _roll_slope(_vwatr(o, h, lo, c, v), W)

def _vwatr_acc(o, h, lo, c, v):
    return _roll_acc(_vwatr(o, h, lo, c, v), W)

def _vwatr_curv(o, h, lo, c, v):
    return _roll_curv(_vwatr(o, h, lo, c, v), W)

def _vwatr_breakout(o, h, lo, c, v):
    x = _vwatr(o, h, lo, c, v)
    return _roll_cross_up(x, _roll_max(x, W), W).astype(float)

_vwatr_prims = [
    ("vwatr", _vwatr), ("vwatr_band", _vwatr_band), ("vwatr_channel", _vwatr_channel),
    ("vwatr_env", _vwatr_env), ("vwatr_stop", _vwatr_stop), ("vwatr_pct", _vwatr_pct),
    ("vwatr_z", _vwatr_z), ("vwatr_rank", _vwatr_rank), ("vwatr_norm", _vwatr_norm),
    ("vwatr_std", _vwatr_std), ("vwatr_log", _vwatr_log), ("vwatr_sqrt", _vwatr_sqrt),
    ("vwatr_pow", _vwatr_pow), ("vwatr_root", _vwatr_root), ("vwatr_slope", _vwatr_slope),
    ("vwatr_acc", _vwatr_acc), ("vwatr_curv", _vwatr_curv), ("vwatr_breakout", _vwatr_breakout),
]

for _p in _vwrsi_prims:
    _reg(*_p)
for _p in _vwstoch_prims:
    _reg(*_p)
for _p in _vwcci_prims:
    _reg(*_p)
for _p in _vwatr_prims:
    _reg(*_p)

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tfs", default="5m,1h")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rows = []
    errors = []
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
                msg = f"ERR {name} {tf}: {ex}"
                print(msg)
                errors.append(msg)
        print(f"  {tf}: done ({len(SIGNALS)} cells)")

    with open(f"{args.out}/tranche26-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche26-sweep.csv")

    top = sorted(rows, key=lambda r: r[3]["net"], reverse=True)[:5]
    print("top 5 by net:")
    for tf, name, _, e in top:
        print(f"  {tf:>3s} {name:24s} n={e['n']:5d} lift={e['lift']:+.5f} "
              f"acc={e['acc']:.4f} net={e['net']:+.5f}")
    if errors:
        print(f"\n{len(errors)} errors")

if __name__ == "__main__":
    main()
