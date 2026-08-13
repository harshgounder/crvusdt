#!/usr/bin/env python3
"""tranche20-signals.py : OBV and up/down volume bootstrap sweep for
tranche 20 (catalog entries 3101-3200).

Catalog content of 3101-3200 (verified against MASTERLIST and
RESEARCH-NOTES-T20.md):
  - 2 needs-other-data entries are kline-computable: SWEEP.
  - 80+ meta entries (means/transform variants of OBV and the up/down
    volume ratio) are DOCUMENTED SKIP (same class as t19 skips).
  - ~7 genuinely new primitives are swept here: OBV level, OBV z, OBV
    SMA, OBV EMA, OBV slope, OBV/price divergence, and a block-bootstrap
    mean of the up/down volume ratio.

OBV here is the signed cumulative volume sum, sign = +1 if close > open,
-1 if close < open, 0 if equal. Each metric is a window-local rolling
statistic (window 20) of that series, then z-scored (window 20) and
thresholded at +/-2.0.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche20-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t20/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore
sma = _scr.sma
ema = _scr.ema

OUT = "/tmp/sweep-t20"
FEE = 0.001
MIN_TRIG = 30
W = 20

# ---------- primitives (rolling, NaN-aware, window n) ----------
def _roll_apply(x, n, fn):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        try:
            out[i] = fn(win)
        except Exception:
            continue
    return out

def _roll_apply2(x, y, n, fn):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        wx = x[i - n + 1:i + 1]
        wy = y[i - n + 1:i + 1]
        if np.isnan(wx).any() or np.isnan(wy).any():
            continue
        try:
            out[i] = fn(wx, wy)
        except Exception:
            continue
    return out

# ---------- window-local metric helpers ----------
def _rng(n):
    return np.arange(n, dtype=float)

def _slope(win):
    """linear regression slope of the window."""
    x = _rng(len(win))
    m = np.polyfit(x, win, 1)[0]
    return float(m)

def _ratio(up, down):
    mu, md = np.mean(up), np.mean(down)
    if md == 0:
        return np.nan
    return mu / md

def _bootstrap_mean(win):
    """mean of 20 resampled means of the window."""
    rng = np.random.default_rng(0)
    n = len(win)
    if n == 0:
        return np.nan
    samples = rng.integers(0, n, size=(20, n))
    means = win[samples].mean(axis=1)
    return float(np.mean(means))

def _w_updown_bootmean(win_up, win_down):
    """bootstrap mean of the up/down ratio series within the window."""
    r = np.array([_ratio(win_up[:i + 1], win_down[:i + 1]) for i in range(len(win_up))])
    r = r[~np.isnan(r)]
    if len(r) == 0:
        return np.nan
    return _bootstrap_mean(r)

# ---------- signal registry ----------
SIGNALS = {}

def _obv(o, c, v):
    sign = np.where(c > o, 1.0, np.where(c < o, -1.0, 0.0))
    return np.cumsum(sign * v)

def _make_obv_roll(fn):
    def f(o, h, lo, c, v):
        base = _roll_apply(_obv(o, c, v), W, fn)
        return zscore(base, 20)
    return f

# 1. obv_high/low
SIGNALS["obv_high"] = lambda o, h, lo, c, v: zscore(_obv(o, c, v), 20) > 2.0
SIGNALS["obv_low"] = lambda o, h, lo, c, v: zscore(_obv(o, c, v), 20) < -2.0
# 2. obv_z_high/low
SIGNALS["obv_z_high"] = lambda o, h, lo, c, v: zscore(zscore(_obv(o, c, v), 20), 20) > 2.0
SIGNALS["obv_z_low"] = lambda o, h, lo, c, v: zscore(zscore(_obv(o, c, v), 20), 20) < -2.0
# 3. obv_ma_high/low
SIGNALS["obv_ma_high"] = lambda o, h, lo, c, v, _f=_make_obv_roll(np.mean): _f(o, h, lo, c, v) > 2.0
SIGNALS["obv_ma_low"] = lambda o, h, lo, c, v, _f=_make_obv_roll(np.mean): _f(o, h, lo, c, v) < -2.0
# 4. obv_ema_high/low
SIGNALS["obv_ema_high"] = lambda o, h, lo, c, v, _f=_make_obv_roll(lambda x: ema(x, 20)[-1]): _f(o, h, lo, c, v) > 2.0
SIGNALS["obv_ema_low"] = lambda o, h, lo, c, v, _f=_make_obv_roll(lambda x: ema(x, 20)[-1]): _f(o, h, lo, c, v) < -2.0
# 5. obv_slope_high/low
SIGNALS["obv_slope_high"] = lambda o, h, lo, c, v, _f=_make_obv_roll(_slope): _f(o, h, lo, c, v) > 2.0
SIGNALS["obv_slope_low"] = lambda o, h, lo, c, v, _f=_make_obv_roll(_slope): _f(o, h, lo, c, v) < -2.0
# 6. obv_div_high/low
def _obv_div(o, h, lo, c, v):
    obvz = zscore(_obv(o, c, v), 20)
    pz = zscore(c, 20)
    return zscore(obvz - pz, 20)
SIGNALS["obv_div_high"] = lambda o, h, lo, c, v, _f=_obv_div: _f(o, h, lo, c, v) > 2.0
SIGNALS["obv_div_low"] = lambda o, h, lo, c, v, _f=_obv_div: _f(o, h, lo, c, v) < -2.0
# 7. vol_updown_bootmean_high/low
def _make_updown_boot():
    def f(o, h, lo, c, v):
        up = np.where(c > o, v, 0.0)
        dn = np.where(c < o, v, 0.0)
        base = _roll_apply2(up, dn, W, _w_updown_bootmean)
        return zscore(base, 20)
    return f
SIGNALS["vol_updown_bootmean_high"] = lambda o, h, lo, c, v, _f=_make_updown_boot(): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_bootmean_low"] = lambda o, h, lo, c, v, _f=_make_updown_boot(): _f(o, h, lo, c, v) < -2.0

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

    with open(f"{args.out}/tranche20-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche20-sweep.csv")

if __name__ == "__main__":
    main()
