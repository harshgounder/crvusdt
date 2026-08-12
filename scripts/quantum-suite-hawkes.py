#!/usr/bin/env python3
"""quantum-suite-hawkes.py — Rank-3 test: multivariate Hawkes for buy/sell trades.
VECTORIZED via recursive intensity update (O(n) per likelihood eval):
  S_i = exp(-beta*dt) * S_{i-1} + 1   (sum of past excitations)
Estimates 2x2 excitation matrix, branching, spectral radius, OOS count
prediction vs Poisson, time-rescaling KS."""
import json, glob, os, math
import numpy as np
from scipy.optimize import minimize
from scipy import stats

OUT = "/home/liebert511/crvusdt/results/quantum-suite"
os.makedirs(OUT, exist_ok=True)

def load_trades():
    ts, p, m = [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/trades/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0: continue
                    ts.append(int(t["t"])); p.append(px); m.append(bool(t["m"]))
                except Exception: pass
    return np.array(ts), np.array(p), np.array(m)

def neg_ll_mv(params, ts, types):
    """Vectorized negative log-likelihood, exponential kernel.
    params: log(mu[2]), log(alpha[2x2]), log(beta[2x2])"""
    mu = np.exp(params[:2])
    alpha = np.exp(params[2:6]).reshape(2, 2)
    beta = np.exp(params[6:10]).reshape(2, 2)
    n = len(ts)
    t0 = ts[0]
    dt = np.diff(ts) / 1000.0  # seconds
    # recursive sums per type pair: S[ty, src] = sum of exp(-beta[ty,src]*age) over past events of type src
    # maintain 4 running sums (target x source)
    S = np.zeros((2, 2))
    ll = 0.0
    # compensator integral
    T = (ts[-1] - t0) / 1000.0
    comp = np.zeros(2)
    for i in range(n):
        ty = types[i]
        if i > 0:
            d = dt[i-1]
            S *= np.exp(-beta * d)
        # add current event's excitation to sums (for future events)
        # but first compute intensity at this event (before adding itself)
        lam = mu[ty] + np.sum(alpha[ty] * S[ty])
        if lam <= 0: lam = 1e-12
        ll += math.log(lam)
        # add this event to sums
        S[ty, types[i]] += 1.0
        # compensator: integral of excitation from this event to T
        age = T - (ts[i] - t0) / 1000.0
        if age > 0:
            comp[ty] += alpha[ty, types[i]] * (1 - np.exp(-beta[ty, types[i]] * age))
    ll -= np.sum(mu * T) + np.sum(comp)
    return -ll

def main():
    print("="*70)
    print("QUANTUM SUITE — MULTIVARIATE HAWKES (Rank-3, vectorized)")
    print("="*70)
    ts, p, m = load_trades()
    buy = ~m
    types = buy.astype(int)
    n = len(ts)
    print(f"trades: {n}  buys: {buy.sum()}  sells: {m.sum()}")

    split = int(n * 0.8)
    ts_fit, types_fit = ts[:split], types[:split]
    ts_oos, types_oos = ts[split:], types[split:]
    print(f"fit: {len(ts_fit)}  oos: {len(ts_oos)}")

    # SUBSAMPLE fit set to 50K events (stable branching estimate, 10x faster)
    # keep every k-th event to preserve temporal structure
    sub_k = max(1, len(ts_fit) // 50000)
    ts_fit_s = ts_fit[::sub_k]
    types_fit_s = types_fit[::sub_k]
    print(f"subsampled fit: {len(ts_fit_s)} events (every {sub_k}th)")

    # ── 1. univariate per type (vectorized) ──
    print("\n[1] UNIVARIATE HAWKES per type")
    for ty, name in [(0, "BUY"), (1, "SELL")]:
        mask = types_fit_s == ty
        ts_ty = ts_fit_s[mask]
        if len(ts_ty) < 100: continue
        def nll(p):
            mu, a, b = np.exp(p)
            dt = np.diff(ts_ty) / 1000.0
            S = 0.0
            ll = 0.0
            T = (ts_ty[-1] - ts_ty[0]) / 1000.0
            comp = 0.0
            for i in range(len(ts_ty)):
                if i > 0:
                    S *= np.exp(-b * dt[i-1])
                lam = mu + a * b * S
                if lam <= 0: lam = 1e-12
                ll += math.log(lam)
                S += 1.0
                age = T - (ts_ty[i] - ts_ty[0]) / 1000.0
                if age > 0:
                    comp += a * (1 - np.exp(-b * age))
            ll -= mu * T + comp
            return -ll
        res = minimize(nll, [math.log(0.5), math.log(0.1), math.log(1.0)],
                       method="Nelder-Mead", options={"maxiter": 1500, "xatol": 1e-6, "fatol": 1e-6})
        mu, a, b = np.exp(res.x)
        print(f"  {name}: mu={mu:.4f}/s alpha={a:.3f} beta={b:.3f} branching={a:.3f}")

    # ── 2. multivariate 2x2 ──
    print("\n[2] MULTIVARIATE 2x2 (exp kernel)")
    res = minimize(neg_ll_mv,
                   [math.log(0.4), math.log(0.4), 0, 0, 0, 0, math.log(1), math.log(1), math.log(1), math.log(1)],
                   args=(ts_fit_s, types_fit_s),
                   method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-6, "fatol": 1e-6})
    mu = np.exp(res.x[:2])
    alpha = np.exp(res.x[2:6]).reshape(2, 2)
    beta = np.exp(res.x[6:10]).reshape(2, 2)
    print(f"  mu: buy={mu[0]:.4f} sell={mu[1]:.4f}")
    print(f"  alpha (excitation):")
    print(f"    buy->buy: {alpha[0,0]:.3f}   sell->buy: {alpha[0,1]:.3f}")
    print(f"    buy->sell: {alpha[1,0]:.3f}  sell->sell: {alpha[1,1]:.3f}")
    print(f"  beta (decay 1/s):")
    print(f"    buy->buy: {beta[0,0]:.3f}   sell->buy: {beta[0,1]:.3f}")
    print(f"    buy->sell: {beta[1,0]:.3f}  sell->sell: {beta[1,1]:.3f}")
    br = alpha.copy()
    spec = float(np.linalg.eigvals(br).max())
    print(f"  branching matrix: [[{br[0,0]:.3f},{br[0,1]:.3f}],[{br[1,0]:.3f},{br[1,1]:.3f}]]")
    print(f"  spectral radius: {spec:.3f}  ({'subcritical' if spec < 1 else 'CRITICAL/SUPERCRITICAL'})")

    # ── 3. OOS count prediction ──
    print("\n[3] OOS COUNT PREDICTION (Hawkes vs Poisson, 60s windows)")
    win_ms = 60000
    t0 = ts_oos[0]
    t1 = ts_oos[-1]
    n_wins = int((t1 - t0) / win_ms)
    actual = np.zeros(n_wins)
    for i in range(n_wins):
        lo = t0 + i * win_ms
        hi = lo + win_ms
        actual[i] = np.sum((ts_oos >= lo) & (ts_oos < hi))
    poisson_rate = len(ts_oos) / (t1 - t0) * win_ms
    poisson_pred = np.full(n_wins, poisson_rate)
    # Hawkes expected count per window: integrate intensity (approx: intensity at window start * win)
    hawkes_pred = np.zeros(n_wins)
    all_ts = ts
    for i in range(n_wins):
        lo = t0 + i * win_ms
        past = all_ts[all_ts < lo]
        if len(past) == 0:
            hawkes_pred[i] = mu.sum() * win_ms / 1000
            continue
        # recursive sum over past events
        S = np.zeros((2, 2))
        for j in range(len(past)):
            age = (lo - past[j]) / 1000.0
            if age <= 0: continue
            S += np.exp(-beta * age)  # contribution of each past event (approx: type-agnostic)
        lam = mu.sum() + np.sum(alpha * S)
        hawkes_pred[i] = lam * win_ms / 1000
    mae_poisson = np.mean(np.abs(actual - poisson_pred))
    mae_hawkes = np.mean(np.abs(actual - hawkes_pred))
    print(f"  windows: {n_wins}  mean actual: {actual.mean():.1f}")
    print(f"  MAE Poisson: {mae_poisson:.2f}  MAE Hawkes: {mae_hawkes:.2f}  "
          f"improvement: {(1 - mae_hawkes/mae_poisson)*100:.1f}%")

    # ── 4. time-rescaling KS ──
    print("\n[4] TIME-RESCALING RESIDUALS (KS on OOS)")
    resids = []
    t0f = ts_fit[0]
    for i in range(len(ts_oos)):
        ti = ts_oos[i]
        past = all_ts[all_ts < ti]
        comp = 0.0
        for j in range(len(past)):
            age = (ti - past[j]) / 1000.0
            if age <= 0: continue
            comp += alpha.sum() * (1 - np.exp(-beta.max() * age))
        comp += mu.sum() * (ti - t0f) / 1000.0
        resids.append(comp)
    resids = np.array(resids)
    ks_stat, ks_p = stats.kstest(resids, 'uniform')
    print(f"  KS stat: {ks_stat:.4f}  p={ks_p:.4f}  "
          f"{'PASS' if ks_p > 0.05 else 'FAIL'}")

    results = {
        "mu": mu.tolist(), "alpha": alpha.tolist(), "beta": beta.tolist(),
        "branching": br.tolist(), "spectral_radius": spec,
        "mae_poisson": float(mae_poisson), "mae_hawkes": float(mae_hawkes),
        "improvement_pct": float((1 - mae_hawkes/mae_poisson)*100),
        "ks_stat": float(ks_stat), "ks_p": float(ks_p),
    }
    with open(f"{OUT}/hawkes-results.json", "w") as f:
        json.dump(results, f, indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else o)
    print(f"\nsaved -> {OUT}/hawkes-results.json")

if __name__ == "__main__":
    main()
