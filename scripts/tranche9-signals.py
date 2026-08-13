#!/usr/bin/env python3
"""tranche9-signals.py : Phase 2i: NEW primitives + signals for tranche 9
(indicators 801-900). Extends the proven pipeline.

Actual catalog content of 801-900 (verified against MASTERLIST):
  - 801-813: 13 more "MA cross X filter" meta-entries. Base signal is
    the MA cross, already swept dead in tranche 1. SKIPPED honestly.
  - 814-852: entropy/complexity round 2. Tranche 7 already swept
    rolling entropy, differential, increment, joint. New here:
    permutation entropy, sample entropy, spectral entropy, Rényi
    (q=2), Tsallis (q=2), transfer entropy (returns -> volume),
    multifractal DFA, SVD entropy, slope entropy, statistical
    complexity (LMC).
  - 853-900: stochastic processes / econometrics (ARIMA, GARCH,
    copulas, survival models, Bayesian). NOT kline primitives, need
    estimation infrastructure. SKIPPED honestly.

Signals implemented (z-score of each, high/low):
  - perm_ent: permutation entropy (order 3)
  - samp_ent: sample entropy (m=2, r=0.2*std)
  - spec_ent: spectral entropy (FFT power distribution)
  - renyi2: Rényi entropy q=2
  - tsallis2: Tsallis entropy q=2
  - transfer: transfer entropy returns -> volume (symbolic, 2 bins)
  - mf_dfa: multifractal DFA (Hurst-like, q=2)
  - svd_ent: SVD entropy of delay embedding
  - slope_ent: slope entropy (3-symbol slopes)
  - lmc: statistical complexity (LMC: entropy x disequilibrium)

Usage: python3 tranche9-signals.py [--tfs 5m,1h] [--out results/sweep-t9/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t9"
FEE = 0.001
MIN_TRIG = 30

def _shannon(p):
    p = p[p > 0]
    return -np.sum(p * np.log(p)) if len(p) else 0.0

# ---------- entropy round 2 ----------
def perm_entropy(x, w=100, order=3):
    """Permutation entropy of ordinal patterns."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    from itertools import permutations
    pats = list(permutations(range(order)))
    idx = {p: i for i, p in enumerate(pats)}
    for i in range(w, len(x)):
        win = r[i - w:i]
        counts = np.zeros(len(pats))
        for j in range(len(win) - order + 1):
            seg = win[j:j + order]
            p = tuple(np.argsort(seg))
            counts[idx[p]] += 1
        counts = counts[counts > 0]
        p = counts / counts.sum()
        out[i] = -np.sum(p * np.log(p)) / np.log(len(pats))
    return out

def sample_entropy(x, w=100, m=2, r=0.2):
    """Sample entropy of returns (subsampled counting for speed)."""
    rets = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = rets[i - w:i]
        rr = r * np.std(win)
        if rr < 1e-12:
            continue
        # subsample to 40 points for the pairwise count
        n = len(win)
        if n > 40:
            idx = np.linspace(0, n - 1, 40).astype(int)
            win = win[idx]
        def count(k):
            m_ = len(win) - k
            cnt = 0
            for j in range(m_):
                for l in range(j + 1, m_):
                    if np.max(np.abs(win[j:j + k] - win[l:l + k])) <= rr:
                        cnt += 1
            return cnt
        c1 = count(m)
        c2 = count(m + 1)
        if c1 > 0 and c2 > 0:
            out[i] = -np.log(c2 / c1)
    return out

def spectral_entropy(x, w=100):
    """Spectral entropy: Shannon entropy of FFT power spectrum."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i] - r[i - w:i].mean()
        ps = np.abs(np.fft.rfft(win)) ** 2
        ps = ps[1:]  # drop DC
        s = ps.sum()
        if s > 0:
            p = ps / s
            out[i] = _shannon(p) / np.log(len(p))
    return out

def renyi2(x, w=100, b=10):
    """Rényi entropy q=2 of return distribution."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i]
        lo, hi = win.min(), win.max()
        if hi - lo < 1e-12:
            continue
        hist = np.histogram(win, bins=b, range=(lo, hi))[0].astype(float)
        p = hist / hist.sum()
        out[i] = -np.log(np.sum(p ** 2))
    return out

def tsallis2(x, w=100, b=10):
    """Tsallis entropy q=2 of return distribution."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i]
        lo, hi = win.min(), win.max()
        if hi - lo < 1e-12:
            continue
        hist = np.histogram(win, bins=b, range=(lo, hi))[0].astype(float)
        p = hist / hist.sum()
        out[i] = (1 - np.sum(p ** 2)) / (2 - 1)
    return out

def transfer_entropy(x, y, w=100):
    """Symbolic transfer entropy x -> y (2 bins, lag 1)."""
    rx = np.diff(x) / x[:-1]
    ry = np.diff(y) / y[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        wx = rx[i - w:i]
        wy = ry[i - w:i]
        sx = (wx > np.median(wx)).astype(int)
        sy = (wy > np.median(wy)).astype(int)
        # joint counts: (sy_t, sy_{t-1}, sx_{t-1})
        n = len(sy) - 1
        c3 = np.zeros((2, 2, 2))
        c2 = np.zeros((2, 2))
        for j in range(1, n + 1):
            c3[sy[j], sy[j - 1], sx[j - 1]] += 1
            c2[sy[j], sy[j - 1]] += 1
        te = 0.0
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    if c3[a, b, c] > 0 and c2[a, b] > 0:
                        p3 = c3[a, b, c] / n
                        p2 = c2[a, b] / n
                        p_c = np.sum(c3[:, b, c]) / n
                        if p_c > 0:
                            te += p3 * np.log(p3 * p_c / (p2 * (np.sum(c3[a, b, :]) / n)))
        out[i] = te
    return out

def mf_dfa(x, w=256, q=2, stride=1):
    """Multifractal DFA (q=2): same as DFA, generalized fluctuation."""
    out = np.full(len(x), np.nan)
    for i in range(w, len(x), stride):
        seg = x[i - w:i]
        y = np.cumsum(seg - seg.mean())
        scales = [w // 4, w // 2, w]
        fs, ns = [], []
        for s in scales:
            if s < 8:
                continue
            k = w // s
            vals = []
            for j in range(k):
                chunk = y[j * s:(j + 1) * s]
                t = np.arange(len(chunk))
                coef = np.polyfit(t, chunk, 1)
                trend = np.polyval(coef, t)
                vals.append(np.sqrt(np.mean((chunk - trend) ** 2)))
            if vals:
                fs.append(np.mean(vals))
                ns.append(s)
        if len(fs) >= 2:
            out[i] = np.polyfit(np.log(ns), np.log(fs), 1)[0]
    return out

def svd_entropy(x, w=100, m=10):
    """SVD entropy of delay embedding."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i]
        n = len(win) - m + 1
        if n < 2:
            continue
        H = np.stack([win[j:j + m] for j in range(n)])
        s = np.linalg.svd(H, compute_uv=False)
        p = s / s.sum()
        out[i] = _shannon(p) / np.log(len(p))
    return out

def slope_entropy(x, w=100):
    """Slope entropy: 3-symbol slopes (up/flat/down) of returns."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i]
        d = np.sign(np.diff(win))
        p_up = np.mean(d > 0)
        p_dn = np.mean(d < 0)
        p_fl = np.mean(d == 0)
        ps = np.array([p for p in (p_up, p_dn, p_fl) if p > 0])
        out[i] = _shannon(ps) / np.log(3)
    return out

def lmc_complexity(x, w=100, b=10):
    """LMC statistical complexity: entropy x disequilibrium."""
    r = np.diff(x) / x[:-1]
    out = np.full(len(x), np.nan)
    for i in range(w, len(x)):
        win = r[i - w:i]
        lo, hi = win.min(), win.max()
        if hi - lo < 1e-12:
            continue
        hist = np.histogram(win, bins=b, range=(lo, hi))[0].astype(float)
        p = hist / hist.sum()
        h = _shannon(p) / np.log(b)
        d = np.sum(np.abs(p - 1 / b)) / 2  # total variation distance
        out[i] = h * d
    return out

# ---------- signal registry ----------
SIGNALS_T9 = {
    "perm_ent_high": lambda o,h,lo,c,v: zscore(perm_entropy(c), 20) > 2.0,
    "perm_ent_low": lambda o,h,lo,c,v: zscore(perm_entropy(c), 20) < -2.0,
    "samp_ent_high": lambda o,h,lo,c,v: zscore(sample_entropy(c), 20) > 2.0,
    "samp_ent_low": lambda o,h,lo,c,v: zscore(sample_entropy(c), 20) < -2.0,
    "spec_ent_high": lambda o,h,lo,c,v: zscore(spectral_entropy(c), 20) > 2.0,
    "spec_ent_low": lambda o,h,lo,c,v: zscore(spectral_entropy(c), 20) < -2.0,
    "renyi2_high": lambda o,h,lo,c,v: zscore(renyi2(c), 20) > 2.0,
    "renyi2_low": lambda o,h,lo,c,v: zscore(renyi2(c), 20) < -2.0,
    "tsallis2_high": lambda o,h,lo,c,v: zscore(tsallis2(c), 20) > 2.0,
    "tsallis2_low": lambda o,h,lo,c,v: zscore(tsallis2(c), 20) < -2.0,
    "transfer_high": lambda o,h,lo,c,v: zscore(transfer_entropy(c, v), 20) > 2.0,
    "transfer_low": lambda o,h,lo,c,v: zscore(transfer_entropy(c, v), 20) < -2.0,
    "mfdfa_high": lambda o,h,lo,c,v: mf_dfa(c) > 0.6,
    "mfdfa_low": lambda o,h,lo,c,v: mf_dfa(c) < 0.4,
    "svd_ent_high": lambda o,h,lo,c,v: zscore(svd_entropy(c), 20) > 2.0,
    "svd_ent_low": lambda o,h,lo,c,v: zscore(svd_entropy(c), 20) < -2.0,
    "slope_ent_high": lambda o,h,lo,c,v: zscore(slope_entropy(c), 20) > 2.0,
    "slope_ent_low": lambda o,h,lo,c,v: zscore(slope_entropy(c), 20) < -2.0,
    "lmc_high": lambda o,h,lo,c,v: zscore(lmc_complexity(c), 20) > 2.0,
    "lmc_low": lambda o,h,lo,c,v: zscore(lmc_complexity(c), 20) < -2.0,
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
        for name, fn in SIGNALS_T9.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche9-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche9-sweep.csv")

if __name__ == "__main__":
    main()
