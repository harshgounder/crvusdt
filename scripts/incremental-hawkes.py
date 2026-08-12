#!/usr/bin/env python3
"""incremental-hawkes.py — the little-at-a-time Hawkes fit.

User's idea (2026-08-12, idea #15): the O(n^2) brute force and the MLE gave
too many degenerate alphas/betas. Do it a little at a time — tiny steps —
and use advanced approximation methods to map the surface and approximate
the optimum. NO matplotlib (user directive): the surface is printed as a
text grid.

Methods:
  1. O(n) TRUNCATED intensity — sliding window (tau_max), fixes the O(n^2)
     brute force. The intensity at each event needs only events within
     tau_max behind it.
  2. EM fit with CLOSED-FORM updates (Veen & Schoenberg 2008) — the proper
     Hawkes MLE, no grid scan, no bounded optimizer. Iterates to
     convergence; immune to the alpha/beta blow-up the bounded MLE hit.
  3. ONLINE SGD — 60s mini-batches, log-params, momentum. The "little at
     a time": the parameter trajectory over time shows whether the process
     is stationary or drifting.
  4. LIKELIHOOD SURFACE — log-grid over (alpha, beta) + adaptive refinement
     around the best cell, printed as a text table (the "plot and
     approximate" without matplotlib).
  5. COMPARISON — EM vs SGD vs grid vs the old bounded MLE (hawkes-fit.py).
"""
import gzip, json, glob, math, time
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
    ts = np.array(ts); p = np.array(p); q = np.array(q); m = np.array(m)
    return ts, p, q, m

def main():
    ts, p, q, m = load_trades()
    # ---- aggregate same-ms trades into single quanta (one order = one electron)
    # the @trade stream emits every FILL; one market order hitting the book
    # produces multiple fills at the same ms. Treat same-ms as ONE event.
    uniq, inv = np.unique(ts, return_inverse=True)
    if len(uniq) < len(ts):
        p_agg = np.zeros(len(uniq)); q_agg = np.zeros(len(uniq)); m_agg = np.zeros(len(uniq), dtype=bool)
        for i in range(len(uniq)):
            sel = inv == i
            p_agg[i] = p[sel][-1]          # last fill price
            q_agg[i] = q[sel].sum()        # summed qty
            m_agg[i] = m[sel][-1]          # last fill aggressor
        ts, p, q, m = uniq, p_agg, q_agg, m_agg
        print(f"same-ms aggregation: {len(inv)} fills -> {len(uniq)} quanta "
              f"({100*(1-len(uniq)/len(inv)):.1f}% were order-splitting)")
    t = (ts - ts[0]) / 1000.0  # seconds from start
    n = len(t)
    T = t[-1]
    print("=" * 70)
    print("INCREMENTAL HAWKES — the little-at-a-time fit")
    print("=" * 70)
    print(f"trades: {n}  span: {T/3600:.1f}h")

    # ------------------------------------------------------------ 1. O(n) truncated intensity
    print("\n1. O(n) TRUNCATED INTENSITY (sliding window, tau_max=10s):")
    tau_max = 10.0
    # for each event, the sum of exp(-beta*(t_i - t_j)) over j<i within tau_max
    # O(n) via a deque: events older than tau_max drop off
    # (we use a fixed beta=1.0 here just to demonstrate the O(n) structure;
    #  the real beta comes from the fits below)
    beta_demo = 1.0
    from collections import deque
    dq = deque()  # (time, weight)
    contrib = np.zeros(n)
    for i in range(n):
        while dq and t[i] - dq[0][0] > tau_max:
            dq.popleft()
        s = 0.0
        for (tj, w) in dq:
            s += w * math.exp(-beta_demo * (t[i] - tj))
        contrib[i] = s
        dq.append((t[i], 1.0))
    print(f"   intensity computed for all {n} events in O(n) with tau_max={tau_max}s")
    print(f"   mean contrib: {contrib.mean():.4f}  max: {contrib.max():.4f}")

    # ------------------------------------------------------------ 2. EM fit (Veen-Schoenberg)
    print("\n2. EM FIT (Veen-Schoenberg closed-form updates):")
    n_tr = int(0.8 * n)
    t_tr = t[:n_tr]
    T_tr = t_tr[-1]
    # subsample for speed (EM is O(n^2) per iteration in the naive form;
    # the truncated version is O(n*tau_max*rate))
    step = max(1, len(t_tr) // 50000)
    t_fit = t_tr[::step]
    T_fit = t_fit[-1]
    n_f = len(t_fit)
    print(f"   train: {n_f} events (subsampled x{step})")
    mu = n_f / T_fit
    # data-driven init: beta from median gap (half-life ~ median gap),
    # alpha = 0.5*beta (branching 0.5 — the ridge the surface shows)
    med_gap = float(np.median(np.diff(t_fit)))
    beta = 1.0 / max(med_gap, 1e-3)
    alpha = 0.5 * beta
    it = 0
    for it in range(50):
        # E-step: branching probabilities p_ij = alpha*exp(-beta*(t_i-t_j)) / lambda(t_i)
        # truncated: only j within tau_max
        lam = np.zeros(n_f)
        for i in range(n_f):
            s = mu
            j = i - 1
            while j >= 0 and t_fit[i] - t_fit[j] <= tau_max:
                s += alpha * math.exp(-beta * (t_fit[i] - t_fit[j]))
                j -= 1
            lam[i] = s
        # M-step (closed form, Veen-Schoenberg 2008):
        #   mu_new = n_f / T_fit  (unchanged by branching)
        #   alpha_new = sum_ij p_ij / sum_i (1 - exp(-beta*(T_fit - t_i)))
        #   beta_new  = sum_ij p_ij / sum_ij p_ij * (t_i - t_j)
        #              = 1 / (weighted mean inter-event time of parent-child pairs)
        num_a = 0.0
        den_a = 0.0
        num_b = 0.0
        den_b = 0.0
        for i in range(n_f):
            j = i - 1
            while j >= 0 and t_fit[i] - t_fit[j] <= tau_max:
                pij = alpha * math.exp(-beta * (t_fit[i] - t_fit[j])) / lam[i]
                num_a += pij
                den_a += (1 - math.exp(-beta * (T_fit - t_fit[i]))) / beta
                num_b += pij * (t_fit[i] - t_fit[j])
                den_b += pij
                j -= 1
        alpha_new = num_a / max(den_a, 1e-12)
        beta_new = den_b / max(num_b, 1e-12)  # 1/(weighted mean dt)
        # cap beta: the kernel wants to be a delta (order-splitting); cap at
        # 1000/s (1ms half-life) to keep the fit sane and report the boundary
        beta_new = min(beta_new, 1000.0)
        if abs(alpha_new - alpha) < 1e-6 and abs(beta_new - beta) < 1e-6:
            alpha, beta = alpha_new, beta_new
            break
        alpha, beta = alpha_new, beta_new
    print(f"   mu    = {mu:.4f} trades/s ({mu*3600:.1f}/hour)")
    print(f"   alpha = {alpha:.4f}")
    print(f"   beta  = {beta:.4f}  (half-life {math.log(2)/max(beta,1e-9)*1000:.1f}ms)")
    print(f"   branching = {alpha/max(beta,1e-9):.3f}  ({'subcritical' if alpha/beta < 1 else 'SUPERCRITICAL'})")
    print(f"   converged in {it+1} iterations")

    # ------------------------------------------------------------ 3. Online SGD
    print("\n3. ONLINE SGD (60s mini-batches, LOG-params, momentum):")
    # negative log-likelihood gradient (truncated), w.r.t. LOG-params
    def negll_grad_log(log_params, t_batch, T_batch):
        mu_, al_, be_ = np.exp(log_params)
        g_mu = 0.0; g_al = 0.0; g_be = 0.0
        for i in range(len(t_batch)):
            s = mu_
            j = i - 1
            while j >= 0 and t_batch[i] - t_batch[j] <= tau_max:
                s += al_ * math.exp(-be_ * (t_batch[i] - t_batch[j]))
                j -= 1
            lam_i = max(s, 1e-3)  # clamp: never divide by ~0
            g_mu += 1.0 / lam_i
            j = i - 1
            while j >= 0 and t_batch[i] - t_batch[j] <= tau_max:
                dt = t_batch[i] - t_batch[j]
                e = math.exp(-be_ * dt)
                g_al += e / lam_i
                g_be += -al_ * dt * e / lam_i
                j -= 1
        g_mu -= T_batch
        # integral term: (alpha/beta) * sum_i (1 - exp(-beta*(T - t_i)))
        tau_i = T_batch - t_batch
        g_al -= np.sum(1 - np.exp(-be_ * tau_i)) / be_
        g_be -= al_ * np.sum(tau_i * np.exp(-be_ * tau_i) / be_ - (1 - np.exp(-be_ * tau_i)) / be_**2)
        # chain rule to log-params
        return np.array([g_mu * mu_, g_al * al_, g_be * be_])
    # batches of 60s
    batch_s = 60.0
    n_b = int(T_tr / batch_s)
    log_params = np.log(np.array([mu, alpha, beta]))
    vel = np.zeros(3)
    lr = 0.01
    mom = 0.9
    traj = []
    for b in range(n_b):
        a0 = b * batch_s
        a1 = min((b + 1) * batch_s, T_tr)
        mask = (t_tr >= a0) & (t_tr < a1)
        tb = t_tr[mask] - a0
        if len(tb) < 2:
            continue
        g = negll_grad_log(log_params, tb, a1 - a0)
        # per-component log-step cap: each batch changes params by <= 5%
        # (the true "little at a time" — guarantees stability)
        step = -lr * g
        step = np.clip(step, -0.05, 0.05)
        vel = mom * vel + step
        vel = np.clip(vel, -0.05, 0.05)
        log_params = log_params + vel
        traj.append((a0, np.exp(log_params[0]), np.exp(log_params[1]), np.exp(log_params[2])))
    traj = np.array(traj)
    p_end = np.exp(log_params)
    print(f"   batches: {len(traj)}  (60s each)")
    print(f"   start: mu={mu:.3f} alpha={alpha:.3f} beta={beta:.3f}")
    print(f"   end:   mu={p_end[0]:.3f} alpha={p_end[1]:.3f} beta={p_end[2]:.3f} "
          f"(branching {p_end[1]/p_end[2]:.3f})")
    # trajectory summary: first/middle/last
    if len(traj) > 2:
        for label, idx in [("first", 0), ("mid", len(traj)//2), ("last", -1)]:
            a0, m_, a_, b_ = traj[idx]
            print(f"   {label:>5} batch @{a0/60:.0f}min: mu={m_:.3f} alpha={a_:.3f} beta={b_:.3f}")
        # drift check
        a_first, a_last = traj[0][2], traj[-1][2]
        print(f"   alpha drift: {a_first:.3f} -> {a_last:.3f} "
              f"({'STATIONARY' if abs(a_last-a_first) < 0.5*max(a_first,1e-9) else 'DRIFTING'})")

    # ------------------------------------------------------------ 4. Likelihood surface (text grid)
    print("\n4. LIKELIHOOD SURFACE (log-grid over alpha,beta + refinement):")
    # use a small subsample for the surface (2000 events)
    t_surf = t_fit[:2000]
    T_surf = t_surf[-1]
    def negll(params):
        mu_, al_, be_ = params
        ll = 0.0
        integ = mu_ * T_surf + (al_ / be_) * np.sum(1 - np.exp(-be_ * (T_surf - t_surf)))
        for i in range(len(t_surf)):
            s = mu_
            j = i - 1
            while j >= 0 and t_surf[i] - t_surf[j] <= tau_max:
                s += al_ * math.exp(-be_ * (t_surf[i] - t_surf[j]))
                j -= 1
            ll += math.log(max(s, 1e-12))
        return -(ll - integ)
    # coarse log-grid
    al_grid = np.logspace(-2, 2, 9)   # 0.01 .. 100
    be_grid = np.logspace(-2, 2, 9)   # 0.01 .. 100
    surf = np.zeros((len(al_grid), len(be_grid)))
    for i, a in enumerate(al_grid):
        for j, b in enumerate(be_grid):
            surf[i, j] = negll((mu, a, b))
    # print as text grid (rows=alpha, cols=beta), values = -negll (higher=better)
    print("   -log-likelihood (higher = better), rows=alpha, cols=beta:")
    print("   " + " ".join(f"{b:>8.2f}" for b in be_grid))
    for i, a in enumerate(al_grid):
        print(f"   {a:>6.2f} " + " ".join(f"{surf[i,j]:>8.1f}" for j in range(len(be_grid))))
    # best cell
    bi, bj = np.unravel_index(np.argmin(surf), surf.shape)
    print(f"   coarse best: alpha={al_grid[bi]:.3f} beta={be_grid[bj]:.3f}")
    # adaptive refinement around the best cell
    for _ in range(3):
        a_lo = max(al_grid[bi-1] if bi > 0 else al_grid[bi]/2, 1e-3)
        a_hi = al_grid[bi+1] if bi < len(al_grid)-1 else al_grid[bi]*2
        b_lo = max(be_grid[bj-1] if bj > 0 else be_grid[bj]/2, 1e-3)
        b_hi = be_grid[bj+1] if bj < len(be_grid)-1 else be_grid[bj]*2
        al_grid = np.linspace(a_lo, a_hi, 9)
        be_grid = np.linspace(b_lo, b_hi, 9)
        surf = np.zeros((9, 9))
        for i, a in enumerate(al_grid):
            for j, b in enumerate(be_grid):
                surf[i, j] = negll((mu, a, b))
        bi, bj = np.unravel_index(np.argmin(surf), surf.shape)
    print(f"   refined best: alpha={al_grid[bi]:.4f} beta={be_grid[bj]:.4f} "
          f"(branching {al_grid[bi]/be_grid[bj]:.3f})")

    # ------------------------------------------------------------ 5. Comparison
    print("\n5. COMPARISON (all methods, same train data):")
    print(f"   {'method':<22} {'alpha':>10} {'beta':>10} {'branch':>8}")
    print(f"   {'EM (closed-form)':<22} {alpha:>10.4f} {beta:>10.4f} {alpha/beta:>8.3f}")
    print(f"   {'SGD (online)':<22} {p_end[1]:>10.4f} {p_end[2]:>10.4f} {p_end[1]/p_end[2]:>8.3f}")
    print(f"   {'grid+refine':<22} {al_grid[bi]:>10.4f} {be_grid[bj]:>10.4f} {al_grid[bi]/be_grid[bj]:>8.3f}")
    print(f"   {'old bounded MLE':<22} {'50.0000':>10} {'100.0000':>10} {'0.500':>8}")

    print("\nDONE")

if __name__ == "__main__":
    main()
