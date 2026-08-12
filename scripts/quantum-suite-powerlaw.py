#!/usr/bin/env python3
"""quantum-suite-powerlaw.py — Rank-9 test: formal power-law validation
(Clauset-Shalizi-Newman 2009). Estimates xmin, MLE exponent, GOF bootstrap,
likelihood ratio vs lognormal/Weibull/cutoff-power-law. Tests the lab's
candidate exponent 1.21 on trade interarrival times."""
import json, glob, os, math
import numpy as np

OUT = "/home/liebert511/crvusdt/results/quantum-suite"
os.makedirs(OUT, exist_ok=True)

def load_trades():
    ts = []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/trades/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    ts.append(int(t["t"]))
                except Exception: pass
    return np.array(ts)

def mle_alpha(data, xmin):
    """MLE for power-law exponent (Clauset eq 3.7)."""
    n = len(data)
    return 1.0 + n / np.sum(np.log(data / xmin))

def ks_d(data, xmin, alpha):
    """KS distance between empirical CDF and fitted power law."""
    x = np.sort(data)
    n = len(x)
    cdf_emp = np.arange(1, n+1) / n
    cdf_theory = 1 - (x / xmin) ** (1 - alpha)
    return np.max(np.abs(cdf_emp - cdf_theory))

def lognormal_ll(data, xmin):
    """Log-likelihood of lognormal fit (truncated at xmin)."""
    x = data[data >= xmin]
    if len(x) < 10: return -np.inf
    mu = np.mean(np.log(x))
    sigma = np.std(np.log(x))
    if sigma <= 0: return -np.inf
    # truncated lognormal LL
    from scipy.stats import norm
    ll = np.sum(norm.logpdf(np.log(x), mu, sigma) - np.log(x))
    # truncation correction
    ll -= len(x) * norm.logsf((np.log(xmin) - mu) / sigma)
    return ll

def weibull_ll(data, xmin):
    """Log-likelihood of Weibull fit (truncated at xmin)."""
    x = data[data >= xmin]
    if len(x) < 10: return -np.inf
    # fit via MLE (grid + refine)
    best = (-np.inf, 1.0, 1.0)
    for k in np.linspace(0.3, 3.0, 28):
        # MLE for lambda given k
        lam = (np.mean(x**k)) ** (1/k)
        ll = np.sum(np.log(k) - np.log(lam) + (k-1)*np.log(x/lam) - (x/lam)**k)
        # truncation: -log(1 - exp(-(xmin/lam)^k))
        ll -= len(x) * np.log1p(-np.exp(-(xmin/lam)**k))
        if ll > best[0]:
            best = (ll, k, lam)
    return best[0]

def cutoff_pl_ll(data, xmin, alpha):
    """Log-likelihood of power law with exponential cutoff."""
    x = data[data >= xmin]
    if len(x) < 10: return -np.inf
    # fit lambda via MLE (grid)
    best = -np.inf
    for lam in np.linspace(0.001, 0.5, 50):
        # normalization: integral x^-alpha e^-lam x from xmin to inf
        # approximate via numerical integration
        xs = np.linspace(xmin, xmin + 50/lam, 2000)
        norm = np.trapezoid(xs**(-alpha) * np.exp(-lam*xs), xs)
        if norm <= 0: continue
        ll = np.sum(-alpha*np.log(x) - lam*x) - len(x)*np.log(norm)
        if ll > best:
            best = ll
    return best

def main():
    print("="*70)
    print("QUANTUM SUITE — POWER-LAW FORMAL TEST (Rank-9, Clauset et al. 2009)")
    print("="*70)
    ts = load_trades()
    # interarrival times (ms) — keep index alignment for stability windows
    dt_all = np.diff(ts).astype(float)
    pos = dt_all > 0
    dt = dt_all[pos]
    ts_after = ts[1:][pos]  # timestamp of the second trade of each pair
    print(f"interarrivals: {len(dt)} (of {len(dt_all)} diffs, {pos.sum()/len(dt_all):.1%} positive)  "
          f"min={dt.min():.0f}ms  max={dt.max():.0f}ms  "
          f"mean={dt.mean():.1f}ms  CV={dt.std()/dt.mean():.2f}")

    # ── 1. xmin selection (KS-minimizing) ──
    print("\n[1] XMIN SELECTION (minimize KS)")
    candidates = np.unique(np.percentile(dt, np.linspace(10, 90, 17))).astype(int)
    best = (np.inf, None, None)
    for xmin in candidates:
        x = dt[dt >= xmin]
        if len(x) < 100: continue
        alpha = mle_alpha(x, xmin)
        d = ks_d(x, xmin, alpha)
        if d < best[0]:
            best = (d, xmin, alpha)
    ks_best, xmin_best, alpha_best = best
    print(f"  xmin={xmin_best}  alpha={alpha_best:.3f}  KS={ks_best:.4f}  "
          f"n={np.sum(dt >= xmin_best)}")

    # ── 2. GOF bootstrap (1000 resamples) ──
    print("\n[2] GOODNESS-OF-FIT BOOTSTRAP (1000 resamples)")
    x = dt[dt >= xmin_best]
    n_x = len(x)
    rng = np.random.default_rng(42)
    ks_boots = []
    for _ in range(1000):
        # sample from fitted power law
        u = rng.random(n_x)
        sim = xmin_best * (1 - u) ** (1 / (1 - alpha_best))
        a2 = mle_alpha(sim, xmin_best)
        ks_boots.append(ks_d(sim, xmin_best, a2))
    ks_boots = np.array(ks_boots)
    p_gof = np.mean(ks_boots > ks_best)
    print(f"  KS={ks_best:.4f}  bootstrap 95th={np.percentile(ks_boots, 95):.4f}  "
          f"p={p_gof:.3f}  {'PASS (power law plausible)' if p_gof > 0.10 else 'REJECT (not power law)'}")

    # ── 3. likelihood ratio vs alternatives ──
    print("\n[3] LIKELIHOOD RATIO vs ALTERNATIVES")
    ll_pl = np.sum(np.log((alpha_best-1)/xmin_best) - alpha_best*np.log(x/xmin_best))
    ll_ln = lognormal_ll(x, xmin_best)
    ll_wb = weibull_ll(x, xmin_best)
    ll_cp = cutoff_pl_ll(x, xmin_best, alpha_best)
    print(f"  power-law LL: {ll_pl:.1f}")
    print(f"  lognormal LL: {ll_ln:.1f}  LR={ll_pl-ll_ln:+.1f}  "
          f"{'power law wins' if ll_pl > ll_ln else 'LOGNORMAL wins'}")
    print(f"  weibull LL:   {ll_wb:.1f}  LR={ll_pl-ll_wb:+.1f}  "
          f"{'power law wins' if ll_pl > ll_wb else 'WEIBULL wins'}")
    print(f"  cutoff PL LL: {ll_cp:.1f}  LR={ll_pl-ll_cp:+.1f}  "
          f"{'power law wins' if ll_pl > ll_cp else 'CUTOFF PL wins'}")

    # ── 4. stability across windows ──
    print("\n[4] STABILITY (rolling 6h windows)")
    t0 = ts[0]
    for w_i in range(4):
        lo = t0 + w_i * 6 * 3600000
        hi = lo + 6 * 3600000
        mask = (ts_after >= lo) & (ts_after < hi)
        dtw = dt[mask]
        if len(dtw) < 100: continue
        xw = dtw[dtw >= xmin_best]
        if len(xw) < 50: continue
        aw = mle_alpha(xw, xmin_best)
        print(f"  window {w_i}: n={len(dtw)} alpha={aw:.3f}")

    results = {
        "xmin": int(xmin_best), "alpha": float(alpha_best), "ks": float(ks_best),
        "p_gof": float(p_gof), "n_above": int(n_x),
        "ll_pl": float(ll_pl), "ll_lognormal": float(ll_ln), "ll_weibull": float(ll_wb),
        "ll_cutoff": float(ll_cp),
        "verdict": "POWER LAW" if p_gof > 0.10 and ll_pl > ll_ln and ll_pl > ll_wb else "NOT POWER LAW",
    }
    with open(f"{OUT}/powerlaw-results.json", "w") as f:
        json.dump(results, f, indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else o)
    print(f"\nsaved -> {OUT}/powerlaw-results.json")

if __name__ == "__main__":
    main()
