#!/usr/bin/env python3
"""tranche28-signals.py : order-flow / volume-flow indicator transforms
mean sweep for tranche 28 (catalog needs-other-data entries 3901-4000).

Families: Twiggs/Accumulation/Distribution, Up-Down/Delta/CVD, Order Flow
Imbalance, VPIN, Trade Imbalance (taker-ratio proxy), and Aggressor/Passive/
Maker/Taker flow. Each metric is z-scored (window 20) and thresholded at
+/-2.0. Signal at bar i-1 predicts bar i, no lookahead, via the shared
evaluate().

Helpers, evaluate(), FEE/MIN_TRIG/W are imported from tranche27-signals.py
to keep one source of truth.

Usage: python3 tranche28-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t28/]
"""
import os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "tranche27_signals", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tranche27-signals.py"))
t27 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t27)

_roll_z = t27._roll_z
_roll_pct = t27._roll_pct
_roll_slope = t27._roll_slope
_roll_acc = t27._roll_acc
_roll_cross_up = t27._roll_cross_up
_roll_cross_down = t27._roll_cross_down
_roll_max = t27._roll_max
_roll_min = t27._roll_min
_roll_mean = t27._roll_mean
_roll_curv = t27._roll_curv
_ema = t27._ema
evaluate = t27.evaluate
FEE = t27.FEE
MIN_TRIG = t27.MIN_TRIG
W = t27.W
load = t27.load
zscore = t27.zscore

import gzip, csv

OUT = "/tmp/sweep-t28"
SIGNALS = {}
TAKER_PATH = "/home/liebert511/crvusdt/data/needs-data/taker-1h.csv"
_TAKER = None

# ---------- additional rolling helpers ----------
def _roll_rank(series, n=W):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win <= series[i]).mean()
    return out

def _roll_norm(series, n=W):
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

# ---------- threshold wrappers ----------
def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

def _reg(name, fn):
    SIGNALS[f"{name}_high"] = (lambda f: lambda o, h, lo, c, v: _thr_high(f(o, h, lo, c, v)))(fn)
    SIGNALS[f"{name}_low"] = (lambda f: lambda o, h, lo, c, v: _thr_low(f(o, h, lo, c, v)))(fn)

# ---------- shared order-flow bases ----------
def _prev(c):
    prev = np.roll(c, 1)
    prev[0] = np.nan
    return prev

def _range_ratio(c, lo, h):
    num = (c - lo) - (h - c)
    den = h - lo
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den == 0, 0.0, num / np.where(den == 0, 1.0, den))

def _updown(o, c, v):
    up = np.where(c > o, v, 0.0)
    dn = np.where(c < o, v, 0.0)
    return up, dn

def _delta(o, c, v):
    up, dn = _updown(o, c, v)
    return up - dn

def _ofi(o, h, lo, c, v):
    up, dn = _updown(o, c, v)
    num = up - dn
    den = up + dn
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den == 0, 0.0, num / np.where(den == 0, 1.0, den))

def _sign_flow(o, h, lo, c, v):
    p = _prev(c)
    sgn = np.sign(np.nan_to_num(c - p))
    return v * sgn

# ---------- local rolling helpers for mean-touch transforms ----------
def _touch_cnt_series(series, n=W):
    m = _roll_mean(series, n)
    above = (series >= m).astype(float)
    above_prev = np.roll(above, 1)
    above_prev[0] = np.nan
    cross = above != above_prev
    out = np.zeros(len(series), dtype=float)
    for i in range(n - 1, len(series)):
        seg = cross[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.sum()
    return out

def _touch_dur_series(series, n=W):
    m = _roll_mean(series, n)
    sd = _roll_std(series, n)
    near = (np.abs(series - m) < sd).astype(float)
    out = np.zeros(len(series), dtype=float)
    for i in range(n - 1, len(series)):
        seg = near[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.mean()
    return out

# ================= Twiggs / Accumulation / Distribution (5) =================
def _twiggs_mf(o, h, lo, c, v):
    return _ema(_range_ratio(c, lo, h) * v, 9)

def _twiggs_vol(o, h, lo, c, v):
    p = _prev(c)
    sgn = np.sign(np.nan_to_num(c - p))
    return _ema(v * sgn, 9)

def _vol_accum(o, h, lo, c, v):
    return np.cumsum(_range_ratio(c, lo, h) * v)

def _vol_dist(o, h, lo, c, v):
    return np.cumsum(-_range_ratio(c, lo, h) * v)

def _tick_vol(o, h, lo, c, v):
    return v

_twiggs_prims = [
    ("twiggs_mf", _twiggs_mf), ("twiggs_vol", _twiggs_vol),
    ("vol_accum", _vol_accum), ("vol_dist", _vol_dist), ("tick_vol", _tick_vol),
]

# ================= Up/Down / Delta / CVD (12) =================
def _cvd(o, h, lo, c, v):
    return np.cumsum(_delta(o, c, v))

def _cvd_acc(o, h, lo, c, v):
    return _roll_acc(_cvd(o, h, lo, c, v), W)

def _cvd_div(o, h, lo, c, v):
    return _roll_z(_cvd(o, h, lo, c, v), W) - _roll_z(c, W)

def _cvd_breakout(o, h, lo, c, v):
    d = _cvd(o, h, lo, c, v)
    return _roll_cross_up(d, _roll_max(d, W), W).astype(float)

def _cvd_support(o, h, lo, c, v):
    d = _cvd(o, h, lo, c, v)
    return (d > _roll_min(d, W)).astype(float)

def _cvd_resistance(o, h, lo, c, v):
    d = _cvd(o, h, lo, c, v)
    return (d < _roll_max(d, W)).astype(float)

def _cvd_pct(o, h, lo, c, v):
    return _roll_pct(_cvd(o, h, lo, c, v), W)

def _cvd_z(o, h, lo, c, v):
    return _roll_z(_cvd(o, h, lo, c, v), W)

def _cvd_breakdown(o, h, lo, c, v):
    d = _cvd(o, h, lo, c, v)
    return _roll_cross_down(d, _roll_min(d, W), W).astype(float)

def _up_vol(o, h, lo, c, v):
    return _updown(o, c, v)[0]

def _down_vol(o, h, lo, c, v):
    return _updown(o, c, v)[1]

def _delta_vol(o, h, lo, c, v):
    return _delta(o, c, v)

_cvd_prims = [
    ("up_vol", _up_vol), ("down_vol", _down_vol), ("delta_vol", _delta_vol),
    ("cvd", _cvd), ("cvd_acc", _cvd_acc), ("cvd_div", _cvd_div),
    ("cvd_breakout", _cvd_breakout), ("cvd_support", _cvd_support),
    ("cvd_resistance", _cvd_resistance), ("cvd_pct", _cvd_pct),
    ("cvd_z", _cvd_z), ("cvd_breakdown", _cvd_breakdown),
]

# ================= Order Flow Imbalance (22) =================
def _ofi_ma(o, h, lo, c, v):
    return _roll_mean(_ofi(o, h, lo, c, v), 20)

def _ofi_ema(o, h, lo, c, v):
    return _ema(_ofi(o, h, lo, c, v), 9)

def _ofi_z(o, h, lo, c, v):
    return _roll_z(_ofi(o, h, lo, c, v), W)

def _ofi_pct(o, h, lo, c, v):
    return _roll_pct(_ofi(o, h, lo, c, v), W)

def _ofi_rank(o, h, lo, c, v):
    return _roll_rank(_ofi(o, h, lo, c, v), W)

def _ofi_norm(o, h, lo, c, v):
    return _roll_norm(_ofi(o, h, lo, c, v), W)

def _ofi_std(o, h, lo, c, v):
    return _roll_std(_ofi(o, h, lo, c, v), W)

def _ofi_log(o, h, lo, c, v):
    return np.log(_ofi(o, h, lo, c, v) + 1)

def _ofi_sqrt(o, h, lo, c, v):
    return np.sqrt(_ofi(o, h, lo, c, v) + 1)

def _ofi_pow(o, h, lo, c, v):
    return _ofi(o, h, lo, c, v) ** 2

def _ofi_root(o, h, lo, c, v):
    return _ofi(o, h, lo, c, v) ** 0.5

def _ofi_slope(o, h, lo, c, v):
    return _roll_slope(_ofi(o, h, lo, c, v), W)

def _ofi_acc(o, h, lo, c, v):
    return _roll_acc(_ofi(o, h, lo, c, v), W)

def _ofi_curv(o, h, lo, c, v):
    return _roll_curv(_ofi(o, h, lo, c, v), W)

def _ofi_breakout(o, h, lo, c, v):
    x = _ofi(o, h, lo, c, v)
    return _roll_cross_up(x, _roll_max(x, W), W).astype(float)

def _ofi_breakdown(o, h, lo, c, v):
    x = _ofi(o, h, lo, c, v)
    return _roll_cross_down(x, _roll_min(x, W), W).astype(float)

def _ofi_support(o, h, lo, c, v):
    x = _ofi(o, h, lo, c, v)
    return (x > _roll_min(x, W)).astype(float)

def _ofi_resistance(o, h, lo, c, v):
    x = _ofi(o, h, lo, c, v)
    return (x < _roll_max(x, W)).astype(float)

def _ofi_reversion(o, h, lo, c, v):
    return -_roll_z(_ofi(o, h, lo, c, v), W)

def _ofi_ride(o, h, lo, c, v):
    x = _ofi(o, h, lo, c, v)
    return (x > _roll_mean(x, W)).astype(float)

def _ofi_touch_cnt(o, h, lo, c, v):
    return _touch_cnt_series(_ofi(o, h, lo, c, v), W)

def _ofi_touch_dur(o, h, lo, c, v):
    return _touch_dur_series(_ofi(o, h, lo, c, v), W)

_ofi_prims = [
    ("ofi_ma", _ofi_ma), ("ofi_ema", _ofi_ema), ("ofi_z", _ofi_z),
    ("ofi_pct", _ofi_pct), ("ofi_rank", _ofi_rank), ("ofi_norm", _ofi_norm),
    ("ofi_std", _ofi_std), ("ofi_log", _ofi_log), ("ofi_sqrt", _ofi_sqrt),
    ("ofi_pow", _ofi_pow), ("ofi_root", _ofi_root), ("ofi_slope", _ofi_slope),
    ("ofi_acc", _ofi_acc), ("ofi_curv", _ofi_curv),
    ("ofi_breakout", _ofi_breakout), ("ofi_breakdown", _ofi_breakdown),
    ("ofi_support", _ofi_support), ("ofi_resistance", _ofi_resistance),
    ("ofi_reversion", _ofi_reversion), ("ofi_ride", _ofi_ride),
    ("ofi_touch_cnt", _ofi_touch_cnt), ("ofi_touch_dur", _ofi_touch_dur),
]

# ================= VPIN (2) =================
BUCKET = 50

def _vpin(o, h, lo, c, v):
    up, dn = _updown(o, c, v)
    num = np.abs(up - dn)
    den = up + dn
    num_r = _roll_mean(num, BUCKET) * BUCKET
    den_r = _roll_mean(den, BUCKET) * BUCKET
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den_r == 0, 0.0, num_r / (2.0 * np.where(den_r == 0, 1.0, den_r)))

def _vpin_z(o, h, lo, c, v):
    return _roll_z(_vpin(o, h, lo, c, v), W)

_vpin_prims = [("vpin", _vpin), ("vpin_z", _vpin_z)]

# ================= Trade Imbalance proxy (1) =================
def _taker_imb(o, h, lo, c, v):
    if _TAKER is not None:
        return _TAKER
    return _ofi(o, h, lo, c, v)

_taker_prims = [("taker_imb", _taker_imb)]

# ================= Aggressor / Passive / Maker / Taker Flow (4) =================
def _aggressor_flow(o, h, lo, c, v):
    return _roll_z(_sign_flow(o, h, lo, c, v), W)

def _passive_flow(o, h, lo, c, v):
    p = _prev(c)
    sgn = np.sign(np.nan_to_num(c - p))
    return _roll_z(-v * sgn, W)

def _maker_flow(o, h, lo, c, v):
    p = _prev(c)
    same = np.where(c == p, v, 0.0)
    return _roll_z(same, W)

def _taker_flow(o, h, lo, c, v):
    return _roll_z(_sign_flow(o, h, lo, c, v), W)

_aggr_prims = [
    ("aggressor_flow", _aggressor_flow), ("passive_flow", _passive_flow),
    ("maker_flow", _maker_flow), ("taker_flow", _taker_flow),
]

for _p in _twiggs_prims:
    _reg(*_p)
for _p in _cvd_prims:
    _reg(*_p)
for _p in _ofi_prims:
    _reg(*_p)
for _p in _vpin_prims:
    _reg(*_p)
for _p in _taker_prims:
    _reg(*_p)
for _p in _aggr_prims:
    _reg(*_p)

# ---------- taker-ratio loader (1h only) ----------
def _open_times(tf):
    f = f"/home/liebert511/crypto-quant-lab/data/crv/klines-{tf}-90d.csv.gz"
    if tf == "1h":
        f = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
    with gzip.open(f, "rt") as fh:
        rows = [l.strip().split(",") for l in fh if l.strip() and not l.startswith("openTime")]
    return np.array([int(r[0]) for r in rows])

def _load_taker(tf):
    global _TAKER
    _TAKER = None
    if tf != "1h":
        return
    ot = _open_times(tf)
    tmap = {}
    with open(TAKER_PATH) as fh:
        r = csv.reader(fh)
        next(r)
        for ts, val in r:
            tmap[int(ts)] = float(val)
    _TAKER = np.array([tmap.get(t, np.nan) for t in ot])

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
        _load_taker(tf)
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

    with open(f"{args.out}/tranche28-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche28-sweep.csv")

    top = sorted(rows, key=lambda r: r[3]["net"], reverse=True)[:5]
    print("top 5 by net:")
    for tf, name, _, e in top:
        print(f"  {tf:>3s} {name:24s} n={e['n']:5d} lift={e['lift']:+.5f} "
              f"acc={e['acc']:.4f} net={e['net']:+.5f}")
    if errors:
        print(f"\n{len(errors)} errors")

if __name__ == "__main__":
    main()
