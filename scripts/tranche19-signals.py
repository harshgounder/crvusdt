#!/usr/bin/env python3
"""tranche19-signals.py : vol-up/down metric sweep for tranche 19
(catalog entries 3001-3100).

Catalog content of 3001-3100 (verified against MASTERLIST and
RESEARCH-NOTES-T19.md):
  - 1 needs-other-data entry (Volume Bootstrap Mean, 3051) is
    kline-computable: SWEEP.
  - 90+ meta entries (means/transform variants of the same volume
    series) are DOCUMENTED SKIP (same class as t11 skips).
  - ~11 genuinely new primitives are swept here: up/down bar volume,
    their ratio/diff and window-local z, percentile, rank, normalized,
    standardized, log, and a block-bootstrap mean of volume.

Primitive honesty: up-bar volume is volume on bars with close > open
(0 elsewhere); down-bar volume is volume on bars with close < open
(0 elsewhere). Each metric is a window-local rolling statistic (window
20) of those series, then z-scored (window 20) and thresholded at +/-2.0.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche19-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t19/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore

OUT = "/tmp/sweep-t19"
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

# ---------- window-local metric helpers (operate on a window pair) ----------
def _rng(n):
    return np.arange(n, dtype=float)

def _ratio(up, down):
    """mean(up) / mean(down) over the window, guard divide by zero."""
    mu, md = np.mean(up), np.mean(down)
    if md == 0:
        return np.nan
    return mu / md

def _w_ratio(win_up, win_down):
    return _ratio(win_up, win_down)

def _w_diff(win_up, win_down):
    return np.mean(win_up) - np.mean(win_down)

def _w_z(win_up, win_down):
    """window-local z-score of the ratio series."""
    r = np.full(len(win_up), np.nan)
    for i in range(len(win_up)):
        r[i] = _ratio(win_up[:i + 1], win_down[:i + 1])
    r = r[~np.isnan(r)]
    if len(r) < 2 or np.std(r) == 0:
        return np.nan
    return (r[-1] - np.mean(r)) / np.std(r)

def _w_pct(win_up, win_down):
    """percentile of the current ratio within the window."""
    r = np.array([_ratio(win_up[:i + 1], win_down[:i + 1]) for i in range(len(win_up))])
    r = r[~np.isnan(r)]
    if len(r) == 0:
        return np.nan
    return (r <= r[-1]).mean()

def _w_rank(win_up, win_down):
    """rank of the current ratio within the window."""
    r = np.array([_ratio(win_up[:i + 1], win_down[:i + 1]) for i in range(len(win_up))])
    r = r[~np.isnan(r)]
    if len(r) == 0:
        return np.nan
    return (r < r[-1]).sum()

def _w_norm(win_up, win_down):
    """normalized ratio (min-max) over the window."""
    r = np.array([_ratio(win_up[:i + 1], win_down[:i + 1]) for i in range(len(win_up))])
    r = r[~np.isnan(r)]
    if len(r) < 2:
        return np.nan
    lo = np.min(r)
    hi = np.max(r)
    if hi - lo == 0:
        return np.nan
    return (r[-1] - lo) / (hi - lo)

def _w_std(win_up, win_down):
    """standardized ratio (mean/std) over the window."""
    r = np.array([_ratio(win_up[:i + 1], win_down[:i + 1]) for i in range(len(win_up))])
    r = r[~np.isnan(r)]
    if len(r) < 2 or np.std(r) == 0:
        return np.nan
    return (r[-1] - np.mean(r)) / np.std(r)

def _w_log(win_up, win_down):
    """log ratio, guard <= 0."""
    mu, md = np.mean(win_up), np.mean(win_down)
    if md == 0 or mu <= 0:
        return np.nan
    return np.log(mu / md)

def _w_bootmean(win):
    """mean of 20 resampled means of the window."""
    rng = np.random.default_rng(0)
    n = len(win)
    if n == 0:
        return np.nan
    samples = rng.integers(0, n, size=(20, n))
    means = win[samples].mean(axis=1)
    return float(np.mean(means))

# ---------- signal registry ----------
SIGNALS = {}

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



def _make_series(up_fn, use_down=False):
    """Build a z-scored signal series from a rolling metric on up volume
    (or down volume when use_down=True)."""
    def fn(o, h, lo, c, v):
        sel = np.where(c < o, v, 0.0) if use_down else np.where(c > o, v, 0.0)
        base = _roll_apply(sel, W, up_fn)
        return zscore(base, 20)
    return fn

def _make_pair(pair_fn):
    """Build a z-scored signal series from a rolling metric on (up, down)
    volume windows."""
    def fn(o, h, lo, c, v):
        up = np.where(c > o, v, 0.0)
        dn = np.where(c < o, v, 0.0)
        base = _roll_apply2(up, dn, W, pair_fn)
        return zscore(base, 20)
    return fn

# 1. vol_up_high/low
SIGNALS["vol_up_high"] = lambda o, h, lo, c, v, _f=_make_series(np.mean): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_up_low"] = lambda o, h, lo, c, v, _f=_make_series(np.mean): _f(o, h, lo, c, v) < -2.0
# 2. vol_down_high/low
SIGNALS["vol_down_high"] = lambda o, h, lo, c, v, _f=_make_series(np.mean, True): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_down_low"] = lambda o, h, lo, c, v, _f=_make_series(np.mean, True): _f(o, h, lo, c, v) < -2.0
# 3. vol_updown_ratio_high/low
SIGNALS["vol_updown_ratio_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_ratio): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_ratio_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_ratio): _f(o, h, lo, c, v) < -2.0
# 4. vol_updown_diff_high/low
SIGNALS["vol_updown_diff_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_diff): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_diff_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_diff): _f(o, h, lo, c, v) < -2.0
# 5. vol_updown_z_high/low
SIGNALS["vol_updown_z_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_z): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_z_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_z): _f(o, h, lo, c, v) < -2.0
# 6. vol_updown_pct_high/low
SIGNALS["vol_updown_pct_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_pct): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_pct_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_pct): _f(o, h, lo, c, v) < -2.0
# 7. vol_updown_rank_high/low
SIGNALS["vol_updown_rank_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_rank): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_rank_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_rank): _f(o, h, lo, c, v) < -2.0
# 8. vol_updown_norm_high/low
SIGNALS["vol_updown_norm_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_norm): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_norm_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_norm): _f(o, h, lo, c, v) < -2.0
# 9. vol_updown_std_high/low
SIGNALS["vol_updown_std_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_std): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_std_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_std): _f(o, h, lo, c, v) < -2.0
# 10. vol_updown_log_high/low
SIGNALS["vol_updown_log_high"] = lambda o, h, lo, c, v, _f=_make_pair(_w_log): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_updown_log_low"] = lambda o, h, lo, c, v, _f=_make_pair(_w_log): _f(o, h, lo, c, v) < -2.0
# 11. vol_bootmean_high/low
SIGNALS["vol_bootmean_high"] = lambda o, h, lo, c, v, _f=_make_series(_w_bootmean): _f(o, h, lo, c, v) > 2.0
SIGNALS["vol_bootmean_low"] = lambda o, h, lo, c, v, _f=_make_series(_w_bootmean): _f(o, h, lo, c, v) < -2.0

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

    with open(f"{args.out}/tranche19-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche19-sweep.csv")

if __name__ == "__main__":
    main()
