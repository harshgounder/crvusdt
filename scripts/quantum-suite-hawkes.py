#!/usr/bin/env python3
"""quantum-suite-hawkes.py — Rank-3 test: multivariate Hawkes for buy/sell trades.
Estimates the 2x2 excitation matrix (buy->buy, buy->sell, sell->buy, sell->sell),
compares kernels (exp vs sum-exp vs power-law), time-rescaling residuals,
and OOS count prediction vs Poisson."""
import json, glob, os, math
import numpy as np
from scipy.optimize import minimize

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

def exp_kernel(t, alpha, beta):
    return alpha * beta * np.exp(-beta * t)

def sumexp_kernel(t, a1, b1, a2, b2):
    return a1*b1*np.exp(-b1*t) + a2*b2*np.exp(-b2*t)

def neg_ll_exp(params, ts, types, n_types=2):
    """Negative log-likelihood of marked Hawkes with exponential kernel.
    params: mu[2], alpha[2x2], beta[2x2] (beta shared per target? no, per pair)."""
    mu = np.exp(params[:n_types])  # positivity via exp
    alpha = np.exp(params[n_types:n_types+n_types*n_types]).reshape(n_types, n_types)
    beta = np.exp(params[n_types+n_types*n_types:]).reshape(n_types, n_types)
    T = ts[-1] - ts[0]
    n = len(ts)
    ll = 0.0
    for i in range(n):
        ti = ts[i] - ts[0]
        ty = types[i]
        # baseline
        lam = mu[ty]
        # excitation from past events
        for j in range(i):
            dt = ti - (ts[j] - ts[0])
            if dt <= 0: continue
            lam += alpha[ty, types[j]] * beta[ty, types[j]] * np.exp(-beta[ty, types[j]] * dt)
        if lam <= 0: lam = 1e-12
        ll += math.log(lam)
    # compensator
    for ty in range(n_types):
        # integral of mu over T
        comp = mu[ty] * T
        # integral of excitation: sum_j alpha[ty, types[j]] * (1 - exp(-beta[ty,types[j]] * (T - t_j)))
        for j in range(n):
            dt = T - (ts[j] - ts[0])
            if dt <= 0: continue
            comp += alpha[ty, types[j]] * (1 - np.exp(-beta[ty, types[j]] * dt))
        ll -= comp
    return -ll

def main():
    print("="*70)
    print("QUANTUM SUITE — MULTIVARIATE HAWKES (Rank-3)")
    print("="*70)
    ts, p, m = load_trades()
    buy = ~m
    types = buy.astype(int)  # 0=buy, 1=sell
    n = len(ts)
    print(f"trades: {n}  buys: {buy.sum()}  sells: {m.sum()}")

    # split: 80% fit, 20% OOS
    split = int(n * 0.8)
    ts_fit, types_fit = ts[:split], types[:split]
    ts_oos, types_oos = ts[split:], types[split:]
    T_fit = ts_fit[-1] - ts_fit[0]

    # ── 1. univariate Hawkes per type (baseline) ──
    print("\n[1] UNIVARIATE HAWKES per type (exp kernel)")
    for ty, name in [(0, "BUY"), (1, "SELL")]:
        mask = types_fit == ty
        ts_ty = ts_fit[mask]
        if len(ts_ty) < 100: continue
        # fit mu, alpha, beta
        def nll(p):
            mu, a, b = np.exp(p)
            ll = 0.0
            for i in range(len(ts_ty)):
                ti = ts_ty[i] - ts_ty[0]
                lam = mu
                for j in range(i):
                    dt = ti - (ts_ty[j] - ts_ty[0])
                    if dt <= 0: continue
                    lam += a * b * np.exp(-b * dt)
                if lam <= 0: lam = 1e-12
                ll += math.log(lam)
            comp = mu * T_fit
            for j in range(len(ts_ty)):
                dt = T_fit - (ts_ty[j] - ts_ty[0])
                if dt <= 0: continue
                comp += a * (1 - np.exp(-b * dt))
            ll -= comp
            return -ll
        res = minimize(nll, [math.log(0.5), math.log(0.1), math.log(1.0)], method="Nelder-Mead",
                       options={"maxiter": 2000, "xatol": 1e-6, "fatol": 1e-6})
        mu, a, b = np.exp(res.x)
        branching = a  # for exp kernel, branching ratio = alpha
        print(f"  {name}: mu={mu:.4f}/s alpha={a:.3f} beta={b:.3f} branching={branching:.3f}")

    # ── 2. multivariate 2x2 (full fit, exp kernel) ──
    print("\n[2] MULTIVARIATE 2x2 (exp kernel, full fit)")
    # use a subsample for speed (every 2nd event)
    step = 2
    ts_s, types_s = ts_fit[::step], types_fit[::step]
    n_s = len(ts_s)
    T_s = ts_s[-1] - ts_s[0]
    print(f"  fitting on {n_s} events (step={step})...")

    def nll_mv(p):
        mu = np.exp(p[:2])
        alpha = np.exp(p[2:6]).reshape(2, 2)
        beta = np.exp(p[6:10]).reshape(2, 2)
        ll = 0.0
        for i in range(n_s):
            ti = ts_s[i] - ts_s[0]
            ty = types_s[i]
            lam = mu[ty]
            for j in range(i):
                dt = ti - (ts_s[j] - ts_s[0])
                if dt <= 0: continue
                lam += alpha[ty, types_s[j]] * beta[ty, types_s[j]] * np.exp(-beta[ty, types_s[j]] * dt)
            if lam <= 0: lam = 1e-12
            ll += math.log(lam)
        for ty in range(2):
            comp = mu[ty] * T_s
            for j in range(n_s):
                dt = T_s - (ts_s[j] - ts_s[0])
                if dt <= 0: continue
                comp += alpha[ty, types_s[j]] * (1 - np.exp(-beta[ty, types_s[j]] * dt))
            ll -= comp
        return -ll

    res = minimize(nll_mv, [math.log(0.4), math.log(0.4), 0, 0, 0, 0, math.log(1), math.log(1), math.log(1), math.log(1)],
                   method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-6, "fatol": 1e-6})
    mu = np.exp(res.x[:2])
    alpha = np.exp(res.x[2:6]).reshape(2, 2)
    beta = np.exp(res.x[6:10]).reshape(2, 2)
    print(f"  mu: buy={mu[0]:.4f} sell={mu[1]:.4f}")
    print(f"  alpha matrix (excitation):")
    print(f"    buy->buy: {alpha[0,0]:.3f}   sell->buy: {alpha[0,1]:.3f}")
    print(f"    buy->sell: {alpha[1,0]:.3f}  sell->sell: {alpha[1,1]:.3f}")
    print(f"  beta matrix (decay):")
    print(f"    buy->buy: {beta[0,0]:.3f}   sell->buy: {beta[0,1]:.3f}")
    print(f"    buy->sell: {beta[1,0]:.3f}  sell->sell: {beta[1,1]:.3f}")
    # branching matrix
    br = alpha.copy()
    print(f"  branching matrix: [[{br[0,0]:.3f},{br[0,1]:.3f}],[{br[1,0]:.3f},{br[1,1]:.3f}]]")
    print(f"  spectral radius: {np.linalg.eigvals(br).max():.3f}")

    # ── 3. OOS count prediction: Hawkes vs Poisson ──
    print("\n[3] OOS COUNT PREDICTION (Hawkes vs Poisson)")
    # window = 60s, predict counts in OOS
    win_ms = 60000
    t0 = ts_oos[0]
    t1 = ts_oos[-1]
    n_wins = int((t1 - t0) / win_ms)
    actual = np.zeros(n_wins)
    for i in range(n_wins):
        lo = t0 + i * win_ms
        hi = lo + win_ms
        actual[i] = np.sum((ts_oos >= lo) & (ts_oos < hi))
    # Poisson: rate = total/total_time
    poisson_rate = len(ts_oos) / (t1 - t0) * win_ms
    poisson_pred = np.full(n_wins, poisson_rate)
    # Hawkes: use fitted params, simulate expected count per window
    # (approximate: intensity at window start from history)
    hawkes_pred = np.zeros(n_wins)
    all_ts = ts  # full history
    for i in range(n_wins):
        lo = t0 + i * win_ms
        # intensity at lo from all past events
        past = all_ts[all_ts < lo]
        if len(past) == 0:
            hawkes_pred[i] = mu.sum() * win_ms / 1000
            continue
        lam = mu.sum()
        for j in range(len(past)):
            dt = (lo - past[j]) / 1000  # seconds
            if dt <= 0: continue
            # sum over all type pairs (approximate: use max alpha)
            lam += alpha.sum() * beta.max() * np.exp(-beta.max() * dt)
        hawkes_pred[i] = lam * win_ms / 1000
    mae_poisson = np.mean(np.abs(actual - poisson_pred))
    mae_hawkes = np.mean(np.abs(actual - hawkes_pred))
    print(f"  windows: {n_wins}  mean actual: {actual.mean():.1f}")
    print(f"  MAE Poisson: {mae_poisson:.2f}  MAE Hawkes: {mae_hawkes:.2f}  "
          f"improvement: {(1 - mae_hawkes/mae_poisson)*100:.1f}%")

    # ── 4. time-rescaling residuals (KS test) ──
    print("\n[4] TIME-RESCALING RESIDUALS (KS test on OOS)")
    # compute residuals for OOS events
    resids = []
    for i in range(len(ts_oos)):
        ti = ts_oos[i]
        # compensator from 0 to ti
        past = all_ts[all_ts < ti]
        comp = 0.0
        for j in range(len(past)):
            dt = (ti - past[j]) / 1000
            if dt <= 0: continue
            comp += alpha.sum() * (1 - np.exp(-beta.max() * dt))
        comp += mu.sum() * (ti - t0) / 1000
        resids.append(comp)
    resids = np.array(resids)
    # KS test vs uniform
    from scipy import stats
    ks_stat, ks_p = stats.kstest(resids, 'uniform')
    print(f"  KS stat: {ks_stat:.4f}  p-value: {ks_p:.4f}  "
          f"{'PASS (uniform)' if ks_p > 0.05 else 'FAIL (not uniform)'}")

    results = {
        "mu": mu.tolist(), "alpha": alpha.tolist(), "beta": beta.tolist(),
        "branching": br.tolist(), "spectral_radius": float(np.linalg.eigvals(br).max()),
        "mae_poisson": float(mae_poisson), "mae_hawkes": float(mae_hawkes),
        "improvement_pct": float((1 - mae_hawkes/mae_poisson)*100),
        "ks_stat": float(ks_stat), "ks_p": float(ks_p),
    }
    with open(f"{OUT}/hawkes-results.json", "w") as f:
        json.dump(results, f, indent=1)
    print(f"\nsaved -> {OUT}/hawkes-results.json")

if __name__ == "__main__":
    main()
