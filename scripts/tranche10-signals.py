#!/usr/bin/env python3
"""tranche10-signals.py : Phase 2j: NEW primitives + signals for tranche 10
(indicators 901-1000). Extends the proven pipeline. FINAL catalog tranche.

Actual catalog content of 901-1000 (verified against MASTERLIST):
  - 901-939: copulas (dependence structures). On a single coin the
    kline-computable subset is: tail dependence of consecutive returns
    (938), lag-1 autocorrelation (copula correlation proxy, 916/942).
    Multi-asset copulas (vine, mixture, forest, network) need a
    second series: SKIPPED honestly.
  - 940-1000: stochastic processes / econometrics. Kline-computable
    subset: Holt-Winters smoothing (993), Hill tail index (986, 981),
    cross-covariance of returns vs volume (942-946), lag-1
    autocorrelation (942-946). HMM regime (989, 992) is redundant
    with vol_runz (tranche-3 candidate) and TWO-STATE-SOFTMAX
    (existing repo finding): SKIPPED honestly.
    GARCH/diffusion/jump/frailty/survival/DSGE/Bayesian/GP: need
    estimation infrastructure, not kline primitives: SKIPPED.

Signals implemented (10 cells):
  - hw_z_high/low: Holt-Winters triple smoothing, z-score of (c - HW)
  - hill_high/low: rolling Hill tail-index estimate of returns
  - xcov_high/low: rolling cross-covariance of (r_t, vol_t), z-score
  - taildep_high/low: rolling tail dependence of consecutive returns
  - ac1_high/low: rolling lag-1 autocorrelation of returns, z-score

Usage: python3 tranche10-signals.py [--tfs 5m,1h] [--out results/sweep-t10/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
sma = _scr.sma
zscore = _scr.zscore

OUT = "/home/liebert511/crvusdt/results/sweep-t10"
FEE = 0.001
MIN_TRIG = 30

# ---------- Holt-Winters (additive, single smoothing pass) ----------
def holt_winters(c, n=20):
    """Triple exponential smoothing (additive). Returns smoothed series."""
    out = np.full(len(c), np.nan)
    if len(c) < 2 * n:
        return out
    level = c[n]
    trend = (c[n] - c[0]) / n
    season = np.zeros(n)
    for i in range(n, len(c)):
        # simple additive HW with fixed alpha/beta/gamma
        a, b, g = 0.3, 0.1, 0.1
        s = i % n
        prev_level = level
        level = a * (c[i] - season[s]) + (1 - a) * (level + trend)
        trend = b * (level - prev_level) + (1 - b) * trend
        season[s] = g * (c[i] - level) + (1 - g) * season[s]
        out[i] = level + trend + season[s]
    return out

# ---------- Hill tail index ----------
def hill_tail(c, w=200, k=20):
    """Rolling Hill estimator of the tail index (alpha) of returns.
    alpha = 1 / mean(log(x / x_k)) over the k largest |returns|."""
    r = np.abs(np.diff(c) / c[:-1])
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        win = np.sort(r[i - w:i])[::-1]  # descending
        top = win[:k]
        if top[-1] > 0:
            out[i] = k / np.sum(np.log(top / top[-1]))
    return out

# ---------- cross-covariance returns vs volume ----------
def cross_cov(c, v, w=100):
    """Rolling cross-covariance of (r_t, vol_t) at lag 0."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        rw = r[i - w:i]
        vw = v[i - w:i]
        out[i] = np.mean((rw - rw.mean()) * (vw - vw.mean()))
    return out

# ---------- tail dependence of consecutive returns ----------
def tail_dep(c, w=200, q=0.05):
    """Rolling tail dependence: P(both |r| extreme | one extreme)."""
    r = np.abs(np.diff(c) / c[:-1])
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        win = r[i - w:i]
        thr = np.quantile(win, 1 - q)
        both = (win[:-1] > thr) & (win[1:] > thr)
        one = (win[:-1] > thr) | (win[1:] > thr)
        out[i] = both.sum() / one.sum() if one.sum() > 0 else 0.0
    return out

# ---------- lag-1 autocorrelation ----------
def autocorr1(c, w=100):
    """Rolling lag-1 autocorrelation of returns."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        rw = r[i - w:i]
        m = rw.mean()
        num = np.mean((rw[:-1] - m) * (rw[1:] - m))
        den = np.mean((rw - m) ** 2)
        out[i] = num / den if den > 0 else 0.0
    return out

# ---------- signal registry ----------
SIGNALS_T10 = {
    "hw_z_high": lambda o,h,lo,c,v: zscore(c - holt_winters(c), 20) > 2.0,
    "hw_z_low": lambda o,h,lo,c,v: zscore(c - holt_winters(c), 20) < -2.0,
    "hill_high": lambda o,h,lo,c,v: zscore(hill_tail(c), 20) > 2.0,
    "hill_low": lambda o,h,lo,c,v: zscore(hill_tail(c), 20) < -2.0,
    "xcov_high": lambda o,h,lo,c,v: zscore(cross_cov(c, v), 20) > 2.0,
    "xcov_low": lambda o,h,lo,c,v: zscore(cross_cov(c, v), 20) < -2.0,
    "taildep_high": lambda o,h,lo,c,v: zscore(tail_dep(c), 20) > 2.0,
    "taildep_low": lambda o,h,lo,c,v: zscore(tail_dep(c), 20) < -2.0,
    "ac1_high": lambda o,h,lo,c,v: zscore(autocorr1(c), 20) > 2.0,
    "ac1_low": lambda o,h,lo,c,v: zscore(autocorr1(c), 20) < -2.0,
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
        for name, fn in SIGNALS_T10.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche10-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche10-sweep.csv")

if __name__ == "__main__":
    main()
