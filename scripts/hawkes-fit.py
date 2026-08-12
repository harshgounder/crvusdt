#!/usr/bin/env python3
"""hawkes-fit.py — the proper equation for the electron cloud.

User's directive (2026-08-12, idea #14 follow-up): "dont just use simpsons
and the cloud model use the further higher advanced methods down that lane
i was just giving that as a example."

The electron-cloud finding: trade arrivals are MASSIVELY self-exciting
(CV=78, power-law alpha 1.21, rate(t-1) dominates the linear fit). The
proper math for self-excitation is the HAWKES process:

    lambda(t) = mu + sum_{t_i < t} alpha * exp(-beta * (t - t_i))

  mu    = baseline rate (the "quiet" arrival rate)
  alpha = excitation strength (how much each trade boosts the rate)
  beta  = decay rate (how fast the boost fades)

This is the "few main categories in an equation" the user described, in the
form the data demands. The linear fit was the crude version; Hawkes is the
advanced version.

Tests:
1. MLE FIT — fit (mu, alpha, beta) on train (first 80% of trades), report
   the branching ratio alpha/beta (the self-excitation strength; >1 =
   supercritical = cascades never die).
2. OOS COUNT PREDICTION — integrate lambda over 5-min windows in the test
   period (Simpson 3/8 + exact exponential integral), compare to actual
   counts vs the Poisson baseline (lambda = constant mean).
3. OOS ARRIVAL-TIME PREDICTION — the expected next-arrival time from the
   Hawkes intensity vs the naive 1/mean-rate.
4. THE LOCATION — does the Hawkes intensity predict the next trade's
   direction? (intensity high = momentum regime, low = quiet regime)
"""
import json, glob
import numpy as np
from scipy.optimize import minimize

TRADES = "/home/liebert511/crvusdt/data/live/trades"

def load_trades():
    ts, p, q, m = [], [], [], []
    for f in sorted(glob.glob(f"{TRADES}/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0:
                        continue
                    ts.append(int(t["t"])); p.append(px)
                    q.append(float(t["q"])); m.append(bool(t["m"]))
                except Exception:
                    pass
    return (np.array(ts), np.array(p), np.array(q), np.array(m))

def hawkes_negll(params, t, T):
    """Negative log-likelihood of a univariate Hawkes process.
    t = event times (seconds, sorted), T = observation window end.
    lambda(t) = mu + sum alpha*exp(-beta*(t-t_i))."""
    mu, alpha, beta = params
    if mu <= 0 or alpha < 0 or beta <= 0:
        return 1e18
    n = len(t)
    # integral of lambda over [0, T]
    integ = mu * T + (alpha / beta) * np.sum(1 - np.exp(-beta * (T - t)))
    # sum of log lambda at event times (recursive)
    # NOTE: duplicate ms timestamps give dt=0 -> exp(0)=1 -> R accumulates
    # alpha and the intensity explodes. Clamp dt to >= 1e-6s.
    logl = 0.0
    R = 0.0
    for i in range(n):
        if i > 0:
            dt = max(t[i] - t[i-1], 1e-6)
            R = np.exp(-beta * dt) * (R + alpha)
        lam_i = mu + R
        if lam_i <= 0:
            return 1e18
        logl += np.log(lam_i)
    return integ - logl

def hawkes_intensity(t, events, mu, alpha, beta):
    """lambda(t) for a given time (vectorized over events)."""
    dt = t - events
    dt = dt[dt > 0]
    if len(dt) == 0:
        return mu
    return mu + alpha * np.sum(np.exp(-beta * dt))

def simpson38_int(x, y):
    """Composite Simpson 3/8 over the first 3k+1 points."""
    n = len(x)
    if n < 4:
        return np.trapezoid(y, x)
    m = n - 1
    k = m // 3
    use = 3 * k + 1
    h = (x[use-1] - x[0]) / (3 * k)
    s = y[0] + y[use-1]
    for i in range(1, use - 1):
        w = 2 if i % 3 == 0 else 3
        s += w * y[i]
    return s * 3 * h / 8

def main():
    ts, p, q, m = load_trades()
    # ---- same-ms aggregation (the order-splitting fix from idea #15)
    # the @trade stream emits every FILL; one market order hitting the book
    # produces multiple fills at the same ms. Treat same-ms as ONE event.
    uniq, inv = np.unique(ts, return_inverse=True)
    if len(uniq) < len(ts):
        p_agg = np.zeros(len(uniq)); q_agg = np.zeros(len(uniq)); m_agg = np.zeros(len(uniq), dtype=bool)
        for i in range(len(uniq)):
            sel = inv == i
            p_agg[i] = p[sel][-1]
            q_agg[i] = q[sel].sum()
            m_agg[i] = m[sel][-1]
        ts, p, q, m = uniq, p_agg, q_agg, m_agg
        print(f"same-ms aggregation: {len(inv)} fills -> {len(uniq)} quanta "
              f"({100*(1-len(uniq)/len(inv)):.1f}% were order-splitting)")
    print("=" * 70)
    print("HAWKES FIT — the proper equation for the electron cloud")
    print("=" * 70)
    print(f"trades: {len(ts)}  span: {(ts[-1]-ts[0])/3600000:.1f}h")

    # event times in seconds from first trade
    t = (ts - ts[0]) / 1000.0
    T = t[-1]
    n = len(t)

    # ---- 1. MLE FIT on train (first 80% of trades, subsampled to 50k for speed)
    n_tr = int(0.8 * n)
    t_tr = t[:n_tr]
    T_tr = t_tr[-1]
    # subsample for the fit (the intensity structure survives; 50k events is plenty)
    step = max(1, len(t_tr) // 50000)
    t_fit = t_tr[::step]
    T_fit = t_fit[-1]
    print("\n1. MLE FIT (train = first 80% of trades, subsampled "
          f"x{step} -> {len(t_fit)} events):")
    # init: mu = mean rate, alpha/beta from the linear fit's dominance
    mu0 = len(t_fit) / T_fit
    beta0 = 1.0 / max(np.median(np.diff(t_fit)), 1e-3)
    res = minimize(hawkes_negll, [mu0, 0.5 * beta0, beta0], args=(t_fit, T_fit),
                   method="L-BFGS-B",
                   bounds=[(1e-6, 10.0), (1e-6, 5000.0), (1e-4, 10000.0)],
                   options={"maxiter": 500})
    mu, alpha, beta = res.x
    print(f"   mu    = {mu:.4f} trades/s  ({mu*3600:.1f}/hour baseline)")
    print(f"   alpha = {alpha:.4f}  (excitation per trade)")
    print(f"   beta  = {beta:.4f}  (decay 1/s, half-life {np.log(2)/beta:.1f}s)")
    br = alpha / beta
    print(f"   branching ratio alpha/beta = {br:.3f}  "
          f"({'SUPERCRITICAL (>1 = cascades never die)' if br > 1 else 'subcritical (cascades die out)'})")
    print(f"   neg-LL: {res.fun:.1f}")

    # ---- 2. OOS COUNT PREDICTION
    print("\n2. OOS COUNT PREDICTION (test = last 20% of trades):")
    t_te = t[n_tr:]
    T_te = T
    # 5-min windows in the test period
    w0 = t_te[0]
    wins = []
    w = w0
    while w + 300 < T_te:
        wins.append((w, w + 300))
        w += 300
    # actual counts
    act = []
    for (a, b) in wins:
        act.append(((t_te >= a) & (t_te < b)).sum())
    act = np.array(act)
    # Hawkes prediction: integrate lambda over each window
    # lambda(t) = mu + sum_{events < t} alpha*exp(-beta*(t-t_i))
    # integral over [a,b] = mu*(b-a) + (alpha/beta)*sum_{t_i<a} (e^{-beta(a-t_i)} - e^{-beta(b-t_i)})
    #   + (alpha/beta)*sum_{a<=t_i<b} (1 - e^{-beta(b-t_i)})
    pred_h = []
    for (a, b) in wins:
        past = t_te[t_te < a]
        inside = t_te[(t_te >= a) & (t_te < b)]
        I = mu * (b - a)
        if len(past):
            I += (alpha / beta) * np.sum(np.exp(-beta * (a - past)) - np.exp(-beta * (b - past)))
        if len(inside):
            I += (alpha / beta) * np.sum(1 - np.exp(-beta * (b - inside)))
        pred_h.append(I)
    pred_h = np.array(pred_h)
    # Poisson baseline: constant rate = mean rate over test
    mu_te = len(t_te) / (T_te - t_te[0])
    pred_p = mu_te * 300 * np.ones(len(wins))
    err_h = np.abs(pred_h - act) / np.maximum(act, 1)
    err_p = np.abs(pred_p - act) / np.maximum(act, 1)
    abs_h = np.abs(pred_h - act)
    abs_p = np.abs(pred_p - act)
    print(f"   windows: {len(wins)}  (5-min each)")
    print(f"   actual counts: mean {act.mean():.0f}  median {np.median(act):.0f}  "
          f"min {act.min()}  max {act.max()}")
    print(f"   Hawkes  mean |err|: {100*np.mean(err_h):.1f}% of actual  "
          f"(abs {np.mean(abs_h):.0f} trades)")
    print(f"   Poisson mean |err|: {100*np.mean(err_p):.1f}% of actual  "
          f"(abs {np.mean(abs_p):.0f} trades)")
    print(f"   -> {'HAWKES BEATS POISSON' if np.mean(abs_h) < np.mean(abs_p) else 'POISSON BEATS HAWKES'} "
          f"(abs {np.mean(abs_h):.0f} vs {np.mean(abs_p):.0f} trades/window)")

    # ---- 3. OOS ARRIVAL-TIME PREDICTION
    print("\n3. OOS ARRIVAL-TIME PREDICTION:")
    # expected next arrival from Hawkes: solve integral(lambda) = 1 from each
    # window start; compare to actual first-arrival time
    # integral(a, a+tau) = mu*tau + (alpha/beta)*sum_{t_i<a}(e^{-beta(a-t_i)} - e^{-beta(a+tau-t_i)})
    #   + (alpha/beta)*sum_{a<=t_i<a+tau}(1 - e^{-beta(a+tau-t_i)})
    # binary search on tau (monotone increasing in tau)
    def hawkes_integral(a, tau):
        past = t_te[t_te < a]
        inside = t_te[(t_te >= a) & (t_te < a + tau)]
        I = mu * tau
        if len(past):
            I += (alpha / beta) * np.sum(np.exp(-beta * (a - past)) - np.exp(-beta * (a + tau - past)))
        if len(inside):
            I += (alpha / beta) * np.sum(1 - np.exp(-beta * (a + tau - inside)))
        return I
    errs_h = []; errs_p = []
    for (a, b) in wins:
        first = t_te[(t_te >= a) & (t_te < b)]
        if len(first) == 0:
            continue
        act_t = first[0] - a
        # binary search tau in [0.01, 300]
        lo, hi = 0.01, 300.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if hawkes_integral(a, mid) >= 1.0:
                hi = mid
            else:
                lo = mid
        tau = hi
        errs_h.append(abs(tau - act_t))
        errs_p.append(abs(1.0 / mu_te - act_t))
    if errs_h:
        print(f"   Hawkes  mean |err|: {np.mean(errs_h):.1f}s")
        print(f"   Poisson mean |err|: {np.mean(errs_p):.1f}s")
        print(f"   -> {'HAWKES BEATS POISSON' if np.mean(errs_h) < np.mean(errs_p) else 'POISSON BEATS HAWKES'}")

    # ---- 4. THE LOCATION (direction vs intensity)
    print("\n4. THE LOCATION (intensity vs next-trade direction):")
    # per-trade: intensity just before the trade, and the trade's direction
    # (buyer-maker = sell -> -1)
    dirs = np.where(m, -1, 1)
    # sample intensities at each trade (use the fitted params, full data)
    # intensity at trade i = mu + sum_{j<i} alpha*exp(-beta*(t_i - t_j))
    # (recursive, O(n))
    lam = np.zeros(n)
    R = 0.0
    for i in range(n):
        if i > 0:
            R = np.exp(-beta * (t[i] - t[i-1])) * (R + alpha)
        lam[i] = mu + R
    # terciles of intensity
    q1, q2 = np.percentile(lam, [33.3, 66.7])
    for name, msk in [("low intensity", lam <= q1), ("mid intensity", (lam > q1) & (lam <= q2)), ("high intensity", lam > q2)]:
        n_ = msk.sum()
        if n_ >= 100:
            buy_frac = (dirs[msk] > 0).mean()
            print(f"   {name:>14}: n={n_:<7} buy-fraction {buy_frac:.1%}")
    # does high intensity predict the NEXT trade's direction?
    # (momentum: high intensity -> same direction continues?)
    next_dir = np.roll(dirs, -1)
    next_dir[-1] = 0
    for name, msk in [("low intensity", lam <= q1), ("high intensity", lam > q2)]:
        n_ = msk.sum()
        if n_ >= 100:
            same = (next_dir[msk] == dirs[msk]).mean()
            print(f"   {name:>14}: next-trade same-direction {same:.1%} (n={n_})")

    print("\nDONE")

if __name__ == "__main__":
    main()
