#!/usr/bin/env python3
"""quantum-suite-directional.py — Rank-7 test: directional-change extrema vs
fixed-window extrema. DC thresholds (0.01%-5.05% per Glattfelder), overshoot
scaling, and whether DC-detected troughs/crests predict next-trade side better
than fixed-window extrema."""
import json, glob, os
import numpy as np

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

def load_l2():
    ts, b1, a1 = [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/l2/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                    b, a = d.get("b", []), d.get("a", [])
                    if not b or not a: continue
                    bb, ba = float(b[0][0]), float(a[0][0])
                    if bb <= 0 or ba <= 0: continue
                    ts.append(d["t"]); b1.append(float(b[0][1])); a1.append(float(a[0][1]))
                except Exception: pass
    return np.array(ts), np.array(b1), np.array(a1)

def dc_events(series, threshold):
    """Directional-change events on a price series.
    Returns (trough_events, crest_events) as indices where a DC event confirmed.
    Algorithm: track running extremum; when price moves threshold away from
    extremum, an event fires at the extremum index."""
    n = len(series)
    troughs, crests = [], []
    if n < 2: return np.array([]), np.array([])
    trend = 1  # 1 = up, -1 = down
    ext_idx = 0
    ext_val = series[0]
    for i in range(1, n):
        if trend == 1:
            if series[i] > ext_val:
                ext_idx, ext_val = i, series[i]
            elif series[i] <= ext_val * (1 - threshold):
                # crest confirmed at ext_idx
                crests.append(ext_idx)
                trend = -1
                ext_idx, ext_val = i, series[i]
        else:
            if series[i] < ext_val:
                ext_idx, ext_val = i, series[i]
            elif series[i] >= ext_val * (1 + threshold):
                # trough confirmed at ext_idx
                troughs.append(ext_idx)
                trend = 1
                ext_idx, ext_val = i, series[i]
    return np.array(troughs), np.array(crests)

def bootstrap_ci(vals, n_resamples=2000, ci=0.99):
    if len(vals) < 30: return (np.nan, np.nan)
    rng = np.random.default_rng(42)
    means = np.array([rng.choice(vals, len(vals), replace=True).mean() for _ in range(n_resamples)])
    return (np.percentile(means, (1-ci)/2*100), np.percentile(means, (1+ci)/2*100))

def main():
    print("="*70)
    print("QUANTUM SUITE — DIRECTIONAL CHANGE (Rank-7)")
    print("="*70)
    ts, p, m = load_trades()
    buy = ~m
    n = len(ts)
    ts_l2, b1, a1 = load_l2()
    mids = (b1 + a1) / 2
    print(f"trades: {n}  l2: {len(mids)}  base buy: {buy.mean():.3f}")

    # map l2 -> trade index
    t_idx = np.clip(np.searchsorted(ts, ts_l2), 0, n-1)

    results = []

    # ── 1. DC on mid-price, multiple thresholds ──
    print("\n[1] DC EXTREMA on mid-price (threshold sweep)")
    for th in [0.0001, 0.0003, 0.001, 0.003, 0.01]:
        troughs, crests = dc_events(mids, th)
        for name, idx in [("TROUGH", troughs), ("CREST", crests)]:
            ti = t_idx[idx]
            ti = ti[ti + 1 < n]
            if len(ti) < 30: continue
            rates = buy[ti+1].astype(float)
            ci = bootstrap_ci(rates)
            lift = rates.mean() / buy.mean()
            results.append({"test": "1", "th": th, "side": name, "n": len(ti),
                            "rate": rates.mean(), "base": buy.mean(), "lift": lift,
                            "ci99_lo": ci[0], "ci99_hi": ci[1]})
            print(f"  th={th:.4f} {name}: n={len(ti)} next-buy {rates.mean():.4f} "
                  f"lift {lift:.3f} ci99=[{ci[0]:.4f},{ci[1]:.4f}]")

    # ── 2. DC vs fixed-window (W=5) comparison ──
    print("\n[2] DC vs FIXED-WINDOW (W=5) — same horizon")
    W = 5
    n_l2 = len(mids)
    fw_trough, fw_crest = [], []
    for i in range(W, n_l2 - W):
        win = mids[i-W:i+W+1]
        if mids[i] <= win.min() + 1e-12: fw_trough.append(i)
        if mids[i] >= win.max() - 1e-12: fw_crest.append(i)
    fw_trough = np.array(fw_trough); fw_crest = np.array(fw_crest)
    for th in [0.0003, 0.001]:
        troughs, crests = dc_events(mids, th)
        for name, dc_idx, fw_idx in [("TROUGH", troughs, fw_trough), ("CREST", crests, fw_crest)]:
            dc_ti = t_idx[dc_idx]; dc_ti = dc_ti[dc_ti+1 < n]
            fw_ti = t_idx[fw_idx]; fw_ti = fw_ti[fw_ti+1 < n]
            if len(dc_ti) < 30 or len(fw_ti) < 30: continue
            dc_r = buy[dc_ti+1].astype(float)
            fw_r = buy[fw_ti+1].astype(float)
            dc_ci = bootstrap_ci(dc_r); fw_ci = bootstrap_ci(fw_r)
            print(f"  {name}: DC(th={th}) n={len(dc_ti)} rate={dc_r.mean():.4f} "
                  f"lift={dc_r.mean()/buy.mean():.3f} | FW n={len(fw_ti)} "
                  f"rate={fw_r.mean():.4f} lift={fw_r.mean()/buy.mean():.3f}")
            results.append({"test": "2", "side": name, "th": th, "method": "DC",
                            "n": len(dc_ti), "rate": dc_r.mean(), "lift": dc_r.mean()/buy.mean(),
                            "ci99_lo": dc_ci[0], "ci99_hi": dc_ci[1]})
            results.append({"test": "2", "side": name, "th": th, "method": "FW",
                            "n": len(fw_ti), "rate": fw_r.mean(), "lift": fw_r.mean()/buy.mean(),
                            "ci99_lo": fw_ci[0], "ci99_hi": fw_ci[1]})

    # ── 3. overshoot scaling (Glattfelder: overshoot ~1x threshold) ──
    print("\n[3] OVERSHOOT SCALING (Glattfelder law check)")
    for th in [0.0003, 0.001, 0.003]:
        troughs, crests = dc_events(mids, th)
        # overshoot = distance from extremum to confirmation
        overshoots = []
        # recompute with tracking
        n_l2 = len(mids)
        trend = 1; ext_idx = 0; ext_val = mids[0]
        for i in range(1, n_l2):
            if trend == 1:
                if mids[i] > ext_val:
                    ext_idx, ext_val = i, mids[i]
                elif mids[i] <= ext_val * (1 - th):
                    if ext_val > 0:
                        overshoots.append((ext_val - mids[i]) / ext_val)
                    trend = -1; ext_idx, ext_val = i, mids[i]
            else:
                if mids[i] < ext_val:
                    ext_idx, ext_val = i, mids[i]
                elif mids[i] >= ext_val * (1 + th):
                    if ext_val > 0:
                        overshoots.append((mids[i] - ext_val) / ext_val)
                    trend = 1; ext_idx, ext_val = i, mids[i]
        if overshoots:
            os_arr = np.array(overshoots)
            print(f"  th={th:.4f}: n={len(os_arr)} mean overshoot={os_arr.mean()/th:.2f}x threshold "
                  f"(Glattfelder: ~1x)")
            results.append({"test": "3", "th": th, "n": len(os_arr),
                            "overshoot_ratio": float(os_arr.mean()/th)})

    with open(f"{OUT}/directional-results.json", "w") as f:
        json.dump(results, f, indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else o)
    print(f"\nsaved {len(results)} rows -> {OUT}/directional-results.json")

if __name__ == "__main__":
    main()
