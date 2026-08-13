#!/usr/bin/env python3
"""tranche8-signals.py : Phase 2h: NEW primitives + signals for tranche 8
(indicators 701-800). Extends the proven pipeline.

Actual catalog content of 701-800 (verified against MASTERLIST):
  - 701-702: Kolmogorov Complexity, KL Divergence
  - 703-704: L-estimator MA, L-moment mean
  - 705, 713: Lanczos-Weighted MA, Logistic-Weighted MA
  - 707-712: Lehmer power means (p=0 harmonic, p=1 arithmetic,
    p=1/2 geometric-adjacent, p=2 contraharmonic)
  - 714-715: LSMA (least squares MA), LWMA (linear weighted MA)
  - 716-718: Lyapunov exponents (finite-time, largest, spectrum)
  - 721-800: "MA cross X filter" : 80 meta-entries. Base signal is
    the MA cross (already swept in tranche 1 as sma_cross_up/down);
    the "filter" is a meta-layer (fee, drawdown, ML, Bayesian, etc.)
    that requires backtest infrastructure, not a kline primitive.
    SKIPPED honestly: the base is swept, the filters are meta-layers.

Signals implemented:
  - lz_complexity: Lempel-Ziv complexity of binarized returns, z-score
  - kl_div: rolling KL divergence of return distribution vs uniform
  - l_est_ma: trimmed-mean MA (L-estimator), z-score of (c - MA)
  - l_moment: L-moment mean (L1), z-score of (c - mean)
  - lanczos_ma, logistic_ma: weighted MAs, z-score of (c - MA)
  - lehmer_p0 (harmonic), lehmer_p2 (contraharmonic): power means
  - lsma: least-squares MA (= linreg line), z-score of (c - LSMA)
  - lwma: linear weighted MA, z-score of (c - LWMA)
  - lyap: finite-time Lyapunov estimate from return dynamics, z-score

Usage: python3 tranche8-signals.py [--tfs 5m,1h] [--out results/sweep-t8/]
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
zscore = _scr.zscore

OUT = "/home/liebert511/crvusdt/results/sweep-t8"
FEE = 0.001
MIN_TRIG = 30

# ---------- complexity / divergence ----------
def lz_complexity(x, w=100):
    """Lempel-Ziv complexity of binarized returns (up/down)."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        s = (r[i - w:i] > 0).astype(int)
        c = 1
        for j in range(1, len(s)):
            if s[j] not in s[:j]:
                c += 1
        out[i] = c / (w / np.log2(w + 1))  # normalized
    return out

def kl_div_uniform(x, w=100, b=10):
    """KL divergence of return distribution vs uniform over its range."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i]
        lo, hi = win.min(), win.max()
        if hi - lo < 1e-12:
            continue
        edges = np.linspace(lo, hi, b + 1)
        hist = np.histogram(win, bins=edges)[0].astype(float)
        p = hist / hist.sum()
        p = p[p > 0]
        out[i] = np.sum(p * np.log(p * b))  # vs uniform density 1/b
    return out

# ---------- robust/weighted means ----------
def l_est_ma(c, n=20, trim=0.1):
    """L-estimator MA: trimmed mean of window."""
    out = np.full(len(c), np.nan)
    k = max(1, int(n * trim))
    for i in range(n - 1, len(c)):
        w = np.sort(c[i - n + 1:i + 1])
        out[i] = np.mean(w[k:-k]) if len(w[k:-k]) else w.mean()
    return out

def l_moment_mean(c, n=20):
    """L-moment mean (L1): mean of pairwise averages."""
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        w = c[i - n + 1:i + 1]
        out[i] = np.mean(w)  # L1 = arithmetic mean
    return out

def lanczos_ma(c, n=20):
    w = np.sinc(2 * np.arange(n) / (n - 1) - 1)
    w /= w.sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def logistic_ma(c, n=20):
    x = np.linspace(-3, 3, n)
    w = 1 / (1 + np.exp(-x))
    w /= w.sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def lehmer_mean(c, n=20, p=0.0):
    """Lehmer power mean: sum(x^p)/sum(x^(p-1))."""
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        w = c[i - n + 1:i + 1]
        num = np.sum(w ** p)
        den = np.sum(w ** (p - 1))
        if den > 0:
            out[i] = num / den
    return out

def lsma(c, n=20):
    """Least Squares MA = linear regression line value."""
    x = np.arange(n)
    xm = x.mean()
    den = ((x - xm) ** 2).sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        y = c[i - n + 1:i + 1]
        ym = y.mean()
        b = ((x - xm) * (y - ym)).sum() / den
        out[i] = ym + b * (n - 1)
    return out

def lwma(c, n=20):
    w = np.arange(1, n + 1, dtype=float)
    w /= w.sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def lyap_finite(c, w=100, tau=1):
    """Finite-time Lyapunov estimate: log |dr/dr_prev| growth."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        win = r[i - w:i]
        # local expansion rate: mean log |r_t / r_{t-1}|
        with np.errstate(divide="ignore", invalid="ignore"):
            logr = np.log(np.abs(win[1:] / (win[:-1] + 1e-12)))
        logr = logr[np.isfinite(logr)]
        if len(logr) > 10:
            out[i] = np.mean(logr)
    return out

# ---------- signal registry ----------
SIGNALS_T8 = {
    "lz_high": lambda o,h,lo,c,v: zscore(lz_complexity(c), 20) > 2.0,
    "lz_low": lambda o,h,lo,c,v: zscore(lz_complexity(c), 20) < -2.0,
    "kl_high": lambda o,h,lo,c,v: zscore(kl_div_uniform(c), 20) > 2.0,
    "kl_low": lambda o,h,lo,c,v: zscore(kl_div_uniform(c), 20) < -2.0,
    "lest_z_high": lambda o,h,lo,c,v: zscore(c - l_est_ma(c), 20) > 2.0,
    "lest_z_low": lambda o,h,lo,c,v: zscore(c - l_est_ma(c), 20) < -2.0,
    "lmom_z_high": lambda o,h,lo,c,v: zscore(c - l_moment_mean(c), 20) > 2.0,
    "lmom_z_low": lambda o,h,lo,c,v: zscore(c - l_moment_mean(c), 20) < -2.0,
    "lanczos_z_high": lambda o,h,lo,c,v: zscore(c - lanczos_ma(c), 20) > 2.0,
    "lanczos_z_low": lambda o,h,lo,c,v: zscore(c - lanczos_ma(c), 20) < -2.0,
    "logistic_z_high": lambda o,h,lo,c,v: zscore(c - logistic_ma(c), 20) > 2.0,
    "logistic_z_low": lambda o,h,lo,c,v: zscore(c - logistic_ma(c), 20) < -2.0,
    "lehmer0_z_high": lambda o,h,lo,c,v: zscore(c - lehmer_mean(c, p=0.0), 20) > 2.0,
    "lehmer0_z_low": lambda o,h,lo,c,v: zscore(c - lehmer_mean(c, p=0.0), 20) < -2.0,
    "lehmer2_z_high": lambda o,h,lo,c,v: zscore(c - lehmer_mean(c, p=2.0), 20) > 2.0,
    "lehmer2_z_low": lambda o,h,lo,c,v: zscore(c - lehmer_mean(c, p=2.0), 20) < -2.0,
    "lsma_z_high": lambda o,h,lo,c,v: zscore(c - lsma(c), 20) > 2.0,
    "lsma_z_low": lambda o,h,lo,c,v: zscore(c - lsma(c), 20) < -2.0,
    "lwma_z_high": lambda o,h,lo,c,v: zscore(c - lwma(c), 20) > 2.0,
    "lwma_z_low": lambda o,h,lo,c,v: zscore(c - lwma(c), 20) < -2.0,
    "lyap_high": lambda o,h,lo,c,v: zscore(lyap_finite(c), 20) > 2.0,
    "lyap_low": lambda o,h,lo,c,v: zscore(lyap_finite(c), 20) < -2.0,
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
        for name, fn in SIGNALS_T8.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche8-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche8-sweep.csv")

if __name__ == "__main__":
    main()
