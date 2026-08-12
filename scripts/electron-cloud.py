#!/usr/bin/env python3
"""electron-cloud.py — the atom/time-plane model of the market.

User's idea (2026-08-12, idea #14): the atom is a TIME PLANE; the electron
is the quantum variable unit in which a trade is placed (its location =
(time, price)). Trades are NOT placed in the same interval. The quanta are
influenced by a few main categories (human error/feelings, news, machine
error) + subcategories. Put them in an equation, solve it with Runge-Kutta
or Simpson 3/8, get the approximate location of the varying quanta on the
time plane.

Data: data/live/trades/*.jsonl — the quantum level (ms timestamps, price,
qty, maker flag). ~278k trades, 22.2h.

Tests:
1. THE CLOUD — 2D density of trades on (time, price). Price SHELLS (levels
   where trades cluster, like electron shells) + time ORBITS (session
   structure) + stability across days.
2. ARRIVAL STRUCTURE — inter-trade gaps: exponential (Poisson, no memory)
   vs power-law (bursty, self-exciting). CV = 1 -> memoryless.
3. INFLUENCES — the "few main categories": self-excitation (recent rate),
   imbalance (buy/sell), size (large trades), hour. Which move the rate?
4. THE EQUATION — lambda = a + b*rate + c*|imb| + d*size + e*hour, fit on
   train, R2 on OOS.
5. NUMERICAL SOLVE — Simpson 3/8 integration of the intensity (predict
   next-5m trade count OOS) + RK4 on a price ODE (predict next-1m price
   change OOS vs persistence baseline).
6. THE LOCATION — next-trade arrival time (1/lambda) + price direction.
"""
import json, glob
import numpy as np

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

def simpson38(x, y):
    """Composite Simpson 3/8 over the first 3k+1 points (correct truncation)."""
    n = len(x)
    if n < 4:
        return np.trapezoid(y, x)
    m = n - 1  # intervals
    k = m // 3  # full panels
    use = 3 * k + 1  # points used
    h = (x[use-1] - x[0]) / (3 * k)
    s = y[0] + y[use-1]
    for i in range(1, use - 1):
        w = 2 if i % 3 == 0 else 3
        s += w * y[i]
    return s * 3 * h / 8

def rk4(f, y0, t0, t1, dt):
    """4th-order Runge-Kutta: integrate dy/dt = f(t, y) from t0 to t1."""
    t, y = t0, y0
    while t < t1 - 1e-12:
        h = min(dt, t1 - t)
        k1 = f(t, y)
        k2 = f(t + h/2, y + h*k1/2)
        k3 = f(t + h/2, y + h*k2/2)
        k4 = f(t + h, y + h*k3)
        y = y + h*(k1 + 2*k2 + 2*k3 + k4)/6
        t += h
    return y

def main():
    ts, p, q, m = load_trades()
    print("=" * 70)
    print("ELECTRON CLOUD — the atom/time-plane model")
    print("=" * 70)
    print(f"trades: {len(ts)}  span: {(ts[-1]-ts[0])/3600000:.1f}h  "
          f"price {p.min():.4f} -> {p.max():.4f}")

    # ---------------------------------------------------------- 1. THE CLOUD
    print("\n1. THE CLOUD (2D density on the time-price plane):")
    # price shells: 1D density over price, smoothed, find peaks
    hist, edges = np.histogram(p, bins=200)
    cents = (edges[:-1] + edges[1:]) / 2
    # smooth with a 5-bin moving average
    k = np.ones(5) / 5
    sm = np.convolve(hist, k, mode="same")
    # find local maxima (shells)
    shells = []
    for i in range(2, len(sm) - 2):
        if sm[i] == sm[i-2:i+3].max() and sm[i] > sm.mean() * 1.5:
            shells.append((cents[i], sm[i]))
    shells.sort(key=lambda x: -x[1])
    print(f"   price shells (density peaks, top 8):")
    for c, d in shells[:8]:
        frac = d / hist.sum()
        print(f"     {c:.4f}  density {d:.0f}  ({100*frac:.2f}% of trades)")
    # time orbits: trades per hour-of-day UTC
    hrs = (ts // 3600000) % 24
    print("   time orbits (trades per hour UTC, top/bottom):")
    for hr in range(24):
        n = (hrs == hr).sum()
        if n > len(ts) / 24 * 1.3 or n < len(ts) / 24 * 0.7:
            print(f"     {hr:02d}:00  {n}  ({100*n/len(ts):.1f}%)")
    # stability: day 1 vs day 2 price density correlation
    d1 = ts < ts[0] + 24 * 3600000
    if d1.sum() > 100 and (~d1).sum() > 100:
        h1, _ = np.histogram(p[d1], bins=100)
        h2, _ = np.histogram(p[~d1], bins=100)
        r = np.corrcoef(h1, h2)[0, 1]
        print(f"   shell stability (day1 vs day2 price density corr): r={r:.3f}")

    # -------------------------------------------------- 2. ARRIVAL STRUCTURE
    print("\n2. ARRIVAL STRUCTURE (inter-trade gaps):")
    gaps = np.diff(ts) / 1000.0  # seconds
    gaps = gaps[gaps > 0]
    cv = gaps.std() / gaps.mean()
    print(f"   mean gap {gaps.mean():.3f}s  median {np.median(gaps):.3f}s  "
          f"CV={cv:.2f}  (CV=1 -> Poisson/memoryless, >1 -> bursty)")
    # exponential fit: P(gap > t) = exp(-t/mean)
    # power-law fit: P(gap > t) ~ t^-alpha (MLE alpha = 1 + n/sum(ln(t/tmin)))
    tmin = np.percentile(gaps, 10)
    g2 = gaps[gaps >= tmin]
    alpha = 1 + len(g2) / np.sum(np.log(g2 / tmin))
    # compare: fraction of gaps > 10x mean (exponential would be e^-10 = 0.0045%)
    frac_long = (gaps > 10 * gaps.mean()).mean()
    print(f"   power-law alpha (MLE, t>={tmin:.1f}s): {alpha:.2f}  "
          f"(alpha<3 -> heavy tail, bursty)")
    print(f"   fraction of gaps > 10x mean: {100*frac_long:.3f}%  "
          f"(exponential would give 0.0045%)")

    # ------------------------------------------------------ 3. INFLUENCES
    print("\n3. INFLUENCES (the few main categories -> arrival rate):")
    # per-minute bins
    t0 = ts[0]
    n_min = int((ts[-1] - t0) / 60000) + 1
    cnt = np.zeros(n_min); imb = np.zeros(n_min); sz = np.zeros(n_min)
    for i in range(len(ts)):
        k = int((ts[i] - t0) / 60000)
        if k >= n_min:
            continue
        cnt[k] += 1
        imb[k] += (1 if not m[i] else -1)  # buyer-maker = sell -> -1
        sz[k] += q[i]
    imb = np.abs(imb)  # imbalance magnitude
    sz = sz / np.maximum(cnt, 1)  # mean size per trade
    # features: lagged count (self-excitation), lagged |imb|, lagged size, hour
    hrs_all = ((t0 + np.arange(n_min) * 60000) // 3600000) % 24
    X = np.column_stack([cnt[:-1], imb[:-1], sz[:-1], hrs_all[:-1]])
    y = cnt[1:]
    # standardize
    Xm, Xs = X.mean(axis=0), X.std(axis=0) + 1e-12
    Xs_ = (X - Xm) / Xs
    # OLS
    Xd = np.column_stack([np.ones(len(Xs_)), Xs_])
    beta, *_ = np.linalg.lstsq(Xd, y, rcond=None)
    pred = Xd @ beta
    ss_res = ((y - pred) ** 2).sum()
    ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot
    names = ["const", "rate(t-1)", "|imb|(t-1)", "size(t-1)", "hour"]
    print(f"   lambda = a + b*rate + c*|imb| + d*size + e*hour  (per-minute)")
    for nm, b in zip(names, beta):
        print(f"     {nm:>12}: {b:+.4f}")
    print(f"   R2 (in-sample): {r2:.3f}")

    # -------------------------------------------------- 4. THE EQUATION OOS
    print("\n4. THE EQUATION — OOS (train first 80%, test last 20%):")
    n_tr = int(0.8 * n_min)
    Xtr, ytr = Xs_[:n_tr], y[:n_tr]
    Xte, yte = Xs_[n_tr:], y[n_tr:]
    Xd_tr = np.column_stack([np.ones(len(Xtr)), Xtr])
    Xd_te = np.column_stack([np.ones(len(Xte)), Xte])
    beta2, *_ = np.linalg.lstsq(Xd_tr, ytr, rcond=None)
    p_tr = Xd_tr @ beta2
    p_te = Xd_te @ beta2
    r2_tr = 1 - ((ytr - p_tr) ** 2).sum() / ((ytr - ytr.mean()) ** 2).sum()
    r2_te = 1 - ((yte - p_te) ** 2).sum() / ((yte - yte.mean()) ** 2).sum()
    print(f"   R2 train: {r2_tr:.3f}   R2 OOS: {r2_te:.3f}")
    # baseline: predict mean
    base_te = 1 - ((yte - yte.mean()) ** 2).sum() / ((yte - yte.mean()) ** 2).sum()
    print(f"   (baseline R2 = 0.0 — predicting the mean)")

    # ------------------------------------------- 5. NUMERICAL SOLVE
    print("\n5. NUMERICAL SOLVE (Simpson 3/8 + RK4):")
    # 5a. Simpson 3/8: integrate the fitted intensity over next 5 min
    #     predicted count = integral of lambda over the window
    #     use the OOS minutes; lambda(t) from the fitted model
    #     EVALUATE ON ACTIVE MINUTES ONLY (dead hours have 0 trades and
    #     would dominate the error — the recorder had gaps 20:00-02:00 UTC)
    lam = np.maximum(p_te, 0)
    active = yte > 0
    errs = []
    for i in range(0, len(lam) - 5, 6):
        if not active[i:i+6].any():
            continue
        x = np.arange(6)
        yb = lam[i:i+6]
        pred_c = simpson38(x, yb)
        act_c = yte[i:i+6].sum()
        errs.append(abs(pred_c - act_c) / max(act_c, 1))
    if errs:
        print(f"   Simpson 3/8: 6-min count prediction (active mins only), "
              f"mean |err| = {100*np.mean(errs):.1f}% of actual  (n={len(errs)} blocks)")
    # 5b. RK4: price ODE dP/dt = alpha*imb + beta*rate, fit on train, integrate
    #     per-minute price changes
    # build per-minute price series from trades (last trade price per minute)
    pmin = np.full(n_min, np.nan)
    for i in range(len(ts)):
        k = int((ts[i] - t0) / 60000)
        if k < n_min:
            pmin[k] = p[i]
    # forward-fill
    last = None
    for i in range(n_min):
        if np.isnan(pmin[i]) and last is not None:
            pmin[i] = last
        elif not np.isnan(pmin[i]):
            last = pmin[i]
    dp = np.diff(pmin)
    # features for the ODE: |imb| and rate at time t
    f_imb = imb[:-1]; f_rate = cnt[:-1]
    # fit alpha, beta on train (dp ~ alpha*imb + beta*rate)
    A = np.column_stack([f_imb[:n_tr], f_rate[:n_tr]])
    coef, *_ = np.linalg.lstsq(A, dp[:n_tr], rcond=None)
    # RK4 integrate forward 1 minute from each OOS minute
    rk_errs = []; base_errs = []
    for i in range(n_tr, n_min - 1):
        y0 = 0.0
        def f(t, y):
            return coef[0] * f_imb[i] + coef[1] * f_rate[i]
        pred_dp = rk4(f, y0, 0, 1, 0.25)
        rk_errs.append(abs(pred_dp - dp[i]))
        base_errs.append(abs(0 - dp[i]))  # persistence baseline (no change)
    if rk_errs:
        print(f"   RK4 price ODE: mean |err| {np.mean(rk_errs):.6f} vs "
              f"baseline (no-change) {np.mean(base_errs):.6f} "
              f"-> {'BEATS' if np.mean(rk_errs) < np.mean(base_errs) else 'LOSES TO'} baseline")
        print(f"   ODE coefs: alpha(imb)={coef[0]:+.6f} beta(rate)={coef[1]:+.6f}")

    # -------------------------------------------------- 6. THE LOCATION
    print("\n6. THE LOCATION (next-trade arrival + direction):")
    # 6a. next-trade arrival: expected gap = 1/lambda (per minute)
    #     compare to actual gaps in OOS
    lam_te = np.maximum(p_te, 0.01)
    exp_gap = 60.0 / lam_te  # seconds
    act_gap = np.diff(ts) / 1000.0
    # map actual gaps to minutes
    gap_errs = []
    for i in range(n_tr, n_min - 1):
        # actual gap = time to next trade after minute i
        t_end = t0 + (i + 1) * 60000
        j = np.searchsorted(ts, t_end)
        if j < len(ts) - 1:
            act = (ts[j] - t_end) / 1000.0
            gap_errs.append(abs(act - exp_gap[i - n_tr]))
    if gap_errs:
        print(f"   next-trade arrival: mean |err| {np.mean(gap_errs):.1f}s "
              f"(mean actual gap ~{np.mean(act_gap):.1f}s)")
    # 6b. direction: does the imbalance predict the next-minute price move?
    #     sign(imb) vs sign(dp)
    s_imb = np.sign(imb[:-1])
    s_dp = np.sign(dp)
    for s in [1, -1]:
        msk = s_imb[:n_min-1] == s
        if msk.sum() >= 30:
            r = (s_dp[msk] == s).mean()
            print(f"   |imb| sign {s:+d} -> same-direction next minute: {r:.1%} "
                  f"(n={msk.sum()})")

    print("\nDONE")

if __name__ == "__main__":
    main()
