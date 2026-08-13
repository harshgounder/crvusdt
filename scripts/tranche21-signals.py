#!/usr/bin/env python3
"""tranche21-signals.py : volume profile primitives and OBV bootstrap
mean sweep for tranche 21 (catalog entries 3201-3300).

Catalog content (verified against MASTERLIST and RESEARCH-NOTES-T21.md):
  - 25 needs-other-data entries are kline-computable: SWEEP.
  - 70+ meta entries (means/transform variants) are DOCUMENTED SKIP.
  - ~14 genuinely new primitives are swept here: volume profile
    (POC/VAH/VAL/width), POC and VWAP distance, anchored VWAP, delta,
    cumulative delta, TPO, imbalance, excess, HVN, and the OBV
    bootstrap mean.

Each metric is a window-local rolling statistic, then z-scored (window
20) and thresholded at +/-2.0. Signal at bar i-1 predicts bar i, no
lookahead, via the proven evaluate().

Usage: python3 tranche21-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t21/]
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

OUT = "/tmp/sweep-t21"
FEE = 0.001
MIN_TRIG = 30
W = 20
WINDOW = 200
NBINS = 20
VAL_FRAC = 0.70

# ---------- volume profile helpers (rolling window 200, window-local) ----------
def _vp_bins(close, volume):
    """Return dict of POC, VAH, VAL, top-bin volume frac, per-bin volume,
    per-bin bar count, over a window-local series."""
    lo = close.min()
    hi = close.max()
    if hi <= lo:
        return None
    edges = np.linspace(lo, hi, NBINS + 1)
    idx = np.clip(np.digitize(close, edges) - 1, 0, NBINS - 1)
    vol = np.zeros(NBINS)
    cnt = np.zeros(NBINS)
    for b, vv in zip(idx, volume):
        vol[b] += vv
        cnt[b] += 1.0
    poc_bin = int(np.argmax(vol))
    total = vol.sum()
    if total <= 0:
        return None
    # value area: expand outward from POC until 70% of total volume
    in_va = np.zeros(NBINS, dtype=bool)
    in_va[poc_bin] = True
    va_vol = vol[poc_bin]
    lo_b = hi_b = poc_bin
    while va_vol < VAL_FRAC * total:
        below = lo_b - 1
        above = hi_b + 1
        take_below = take_above = False
        if below >= 0 and below < NBINS and not in_va[below]:
            take_below = True
        if above >= 0 and above < NBINS and not in_va[above]:
            take_above = True
        if take_below and take_above:
            if vol[below] >= vol[above]:
                lo_b = below
                in_va[below] = True
            else:
                hi_b = above
                in_va[above] = True
        elif take_below:
            lo_b = below
            in_va[below] = True
        elif take_above:
            hi_b = above
            in_va[above] = True
        else:
            break
        va_vol = vol[in_va].sum()
    vah = float(edges[hi_b + 1])
    val = float(edges[lo_b])
    top_vol = float(vol.max())
    top_cnt = float(cnt.max())
    return {
        "poc": float(edges[poc_bin + 1]),
        "vah": vah,
        "val": val,
        "total": float(total),
        "top_vol": top_vol,
        "vol": vol,
        "top_cnt": top_cnt,
    }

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

# ---------- rolling window application ----------
def _roll_vp(close, volume, key_fn):
    out = np.full(len(close), np.nan)
    for i in range(WINDOW - 1, len(close)):
        wc = close[i - WINDOW + 1:i + 1]
        wv = volume[i - WINDOW + 1:i + 1]
        try:
            vp = _vp_bins(wc, wv)
            if vp is None:
                continue
            out[i] = key_fn(vp)
        except Exception:
            continue
    return out

def _roll_obv_boot(obv):
    out = np.full(len(obv), np.nan)
    rng = np.random.default_rng(0)
    for i in range(W - 1, len(obv)):
        win = obv[i - W + 1:i + 1]
        if np.isnan(win).any():
            continue
        try:
            n = len(win)
            samples = rng.integers(0, n, size=(20, n))
            means = win[samples].mean(axis=1)
            out[i] = float(np.mean(means))
        except Exception:
            continue
    return out

def _obv(o, c, v):
    sign = np.where(c > o, 1.0, np.where(c < o, -1.0, 0.0))
    return np.cumsum(sign * v)

def _delta(close, open_, volume):
    up = np.where(close > open_, volume, 0.0)
    dn = np.where(close < open_, volume, 0.0)
    return up.sum() - dn.sum(), up.sum(), dn.sum()

def _roll_delta(close, open_, volume):
    out = np.full(len(close), np.nan)
    for i in range(WINDOW - 1, len(close)):
        wc = close[i - WINDOW + 1:i + 1]
        wo = open_[i - WINDOW + 1:i + 1]
        wv = volume[i - WINDOW + 1:i + 1]
        try:
            d, _, _ = _delta(wc, wo, wv)
            out[i] = d
        except Exception:
            continue
    return out

def _roll_imbalance(close, open_, volume):
    out = np.full(len(close), np.nan)
    for i in range(WINDOW - 1, len(close)):
        wc = close[i - WINDOW + 1:i + 1]
        wo = open_[i - WINDOW + 1:i + 1]
        wv = volume[i - WINDOW + 1:i + 1]
        try:
            d, up, dn = _delta(wc, wo, wv)
            tot = up + dn
            out[i] = abs(d) / tot if tot > 0 else np.nan
        except Exception:
            continue
    return out

def _roll_excess(close, volume):
    out = np.full(len(close), np.nan)
    for i in range(WINDOW - 1, len(close)):
        wc = close[i - WINDOW + 1:i + 1]
        wv = volume[i - WINDOW + 1:i + 1]
        try:
            vp = _vp_bins(wc, wv)
            if vp is None or vp["total"] <= 0:
                continue
            out[i] = vp["top_vol"] / vp["total"]
        except Exception:
            continue
    return out

# ---------- signal registry ----------
SIGNALS = {}

def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

# 1. vp_poc_high/low
SIGNALS["vp_poc_high"] = lambda o, h, lo, c, v: _thr_high(_roll_vp(c, v, lambda vp: vp["poc"]))
SIGNALS["vp_poc_low"] = lambda o, h, lo, c, v: _thr_low(_roll_vp(c, v, lambda vp: vp["poc"]))
# 2. vp_vah_high/low
SIGNALS["vp_vah_high"] = lambda o, h, lo, c, v: _thr_high(_roll_vp(c, v, lambda vp: vp["vah"]))
SIGNALS["vp_vah_low"] = lambda o, h, lo, c, v: _thr_low(_roll_vp(c, v, lambda vp: vp["vah"]))
# 3. vp_val_high/low
SIGNALS["vp_val_high"] = lambda o, h, lo, c, v: _thr_high(_roll_vp(c, v, lambda vp: vp["val"]))
SIGNALS["vp_val_low"] = lambda o, h, lo, c, v: _thr_low(_roll_vp(c, v, lambda vp: vp["val"]))
# 4. vp_va_width_high/low
SIGNALS["vp_va_width_high"] = lambda o, h, lo, c, v: _thr_high(_roll_vp(c, v, lambda vp: vp["vah"] - vp["val"]))
SIGNALS["vp_va_width_low"] = lambda o, h, lo, c, v: _thr_low(_roll_vp(c, v, lambda vp: vp["vah"] - vp["val"]))
# 5. vp_poc_dist_high/low
def _make_poc_dist():
    def f(o, h, lo, c, v):
        a = atr(h, lo, c, 14)
        poc = _roll_vp(c, v, lambda vp: vp["poc"])
        base = (c - poc) / a
        return _thr_high(base)
    return f
SIGNALS["vp_poc_dist_high"] = lambda o, h, lo, c, v, _f=_make_poc_dist(): _f(o, h, lo, c, v)
def _make_poc_dist_low():
    def f(o, h, lo, c, v):
        a = atr(h, lo, c, 14)
        poc = _roll_vp(c, v, lambda vp: vp["poc"])
        base = (c - poc) / a
        return _thr_low(base)
    return f
SIGNALS["vp_poc_dist_low"] = lambda o, h, lo, c, v, _f=_make_poc_dist_low(): _f(o, h, lo, c, v)
# 6. vp_vwap_high/low
def _make_vwap(day_idx):
    def f(o, h, lo, c, v):
        base = _anchor_vwap(c, v, day_idx)
        return _thr_high(base)
    return f
def _make_vwap_low(day_idx):
    def f(o, h, lo, c, v):
        base = _anchor_vwap(c, v, day_idx)
        return _thr_low(base)
    return f
# 7. vp_vwap_dist_high/low
def _make_vwap_dist(day_idx):
    def f(o, h, lo, c, v):
        a = atr(h, lo, c, 14)
        vw = _anchor_vwap(c, v, day_idx)
        base = (c - vw) / a
        return _thr_high(base)
    return f
def _make_vwap_dist_low(day_idx):
    def f(o, h, lo, c, v):
        a = atr(h, lo, c, 14)
        vw = _anchor_vwap(c, v, day_idx)
        base = (c - vw) / a
        return _thr_low(base)
    return f
# 8. vp_delta_high/low
SIGNALS["vp_delta_high"] = lambda o, h, lo, c, v: _thr_high(_roll_delta(c, o, v))
SIGNALS["vp_delta_low"] = lambda o, h, lo, c, v: _thr_low(_roll_delta(c, o, v))
# 9. vp_cumdelta_high/low
def _make_cumdelta():
    def f(o, h, lo, c, v):
        up = np.where(c > o, v, 0.0)
        dn = np.where(c < o, v, 0.0)
        cd = np.cumsum(up - dn)
        return _thr_high(cd)
    return f
def _make_cumdelta_low():
    def f(o, h, lo, c, v):
        up = np.where(c > o, v, 0.0)
        dn = np.where(c < o, v, 0.0)
        cd = np.cumsum(up - dn)
        return _thr_low(cd)
    return f
# 10. vp_tpo_high/low
SIGNALS["vp_tpo_high"] = lambda o, h, lo, c, v: _thr_high(_roll_vp(c, v, lambda vp: vp["top_cnt"]))
SIGNALS["vp_tpo_low"] = lambda o, h, lo, c, v: _thr_low(_roll_vp(c, v, lambda vp: vp["top_cnt"]))
# 11. vp_imbalance_high/low
SIGNALS["vp_imbalance_high"] = lambda o, h, lo, c, v: _thr_high(_roll_imbalance(c, o, v))
SIGNALS["vp_imbalance_low"] = lambda o, h, lo, c, v: _thr_low(_roll_imbalance(c, o, v))
# 12. vp_excess_high/low
SIGNALS["vp_excess_high"] = lambda o, h, lo, c, v: _thr_high(_roll_excess(c, v))
SIGNALS["vp_excess_low"] = lambda o, h, lo, c, v: _thr_low(_roll_excess(c, v))
# 13. vp_hvn_high/low
SIGNALS["vp_hvn_high"] = lambda o, h, lo, c, v: _thr_high(_roll_excess(c, v))
SIGNALS["vp_hvn_low"] = lambda o, h, lo, c, v: _thr_low(_roll_excess(c, v))
# 14. obv_bootmean_high/low
SIGNALS["obv_bootmean_high"] = lambda o, h, lo, c, v: _thr_high(_roll_obv_boot(_obv(o, c, v)))
SIGNALS["obv_bootmean_low"] = lambda o, h, lo, c, v: _thr_low(_roll_obv_boot(_obv(o, c, v)))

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
        SIGNALS["vp_vwap_high"] = _make_vwap(day_idx)
        SIGNALS["vp_vwap_low"] = _make_vwap_low(day_idx)
        SIGNALS["vp_vwap_dist_high"] = _make_vwap_dist(day_idx)
        SIGNALS["vp_vwap_dist_low"] = _make_vwap_dist_low(day_idx)
        SIGNALS["vp_cumdelta_high"] = _make_cumdelta()
        SIGNALS["vp_cumdelta_low"] = _make_cumdelta_low()
        for name, fn in SIGNALS.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche21-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche21-sweep.csv")

if __name__ == "__main__":
    main()
