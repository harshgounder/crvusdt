#!/usr/bin/env python3
"""quantum-suite-queue.py — Rank-2 test: queue imbalance + trough interaction.
Tests: (1) queue imbalance alone as next-trade predictor, (2) imbalance at trough
vs imbalance at crest, (3) imbalance x trough interaction (does imbalance add to
the trough signal?), (4) top-1 vs top-5 imbalance, (5) delta-imbalance (change)."""
import json, glob, os
import numpy as np

OUT = "/home/liebert511/crvusdt/results/quantum-suite"
os.makedirs(OUT, exist_ok=True)

def load_l2():
    ts, b1, a1, b5, a5 = [], [], [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/l2/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                    b, a = d.get("b", []), d.get("a", [])
                    if not b or not a: continue
                    bb, ba = float(b[0][0]), float(a[0][0])
                    if bb <= 0 or ba <= 0: continue
                    ts.append(d["t"])
                    b1.append(float(b[0][1])); a1.append(float(a[0][1]))
                    b5.append(sum(float(x[1]) for x in b[:5]))
                    a5.append(sum(float(x[1]) for x in a[:5]))
                except Exception: pass
    return (np.array(ts), np.array(b1), np.array(a1), np.array(b5), np.array(a5))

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

def bootstrap_ci(vals, n_resamples=2000, ci=0.99):
    if len(vals) < 30: return (np.nan, np.nan)
    rng = np.random.default_rng(42)
    means = np.array([rng.choice(vals, len(vals), replace=True).mean() for _ in range(n_resamples)])
    return (np.percentile(means, (1-ci)/2*100), np.percentile(means, (1+ci)/2*100))

def main():
    print("="*70)
    print("QUANTUM SUITE — QUEUE IMBALANCE (Rank-2)")
    print("="*70)
    ts_l2, b1, a1, b5, a5 = load_l2()
    ts, p, m = load_trades()
    buy = ~m
    n = len(ts)
    print(f"l2: {len(ts_l2)}  trades: {n}  base buy: {buy.mean():.3f}")

    # imbalance series
    imb1 = (b1 - a1) / np.maximum(b1 + a1, 1e-12)
    imb5 = (b5 - a5) / np.maximum(b5 + a5, 1e-12)
    mids = (b1 + a1) / 2

    # map each l2 sample to next trade index
    t_idx = np.searchsorted(ts, ts_l2)
    t_idx = np.clip(t_idx, 0, n-1)
    valid = t_idx + 1 < n

    results = []

    # ── 1. imbalance alone: quantile bins -> next-trade buy rate ──
    print("\n[1] IMBALANCE ALONE (top-1) — quantile bins -> next-trade buy")
    for q in [5, 10, 20]:
        edges = np.percentile(imb1[valid], np.linspace(0, 100, q+1))
        for qi in range(q):
            mask = valid & (imb1 >= edges[qi]) & (imb1 <= edges[qi+1])
            if mask.sum() < 30: continue
            rates = buy[t_idx[mask]+1]
            base = buy.mean()
            ci = bootstrap_ci(rates.astype(float))
            results.append({"test": "1", "q": q, "bin": qi, "n": mask.sum(),
                            "rate": rates.mean(), "base": base,
                            "lift": rates.mean()/base if base > 0 else np.nan,
                            "ci99_lo": ci[0], "ci99_hi": ci[1]})
    # print the extreme bins (lowest/highest imbalance)
    for q in [10]:
        edges = np.percentile(imb1[valid], np.linspace(0, 100, q+1))
        for qi in [0, q-1]:
            mask = valid & (imb1 >= edges[qi]) & (imb1 <= edges[qi+1])
            if mask.sum() < 30: continue
            rates = buy[t_idx[mask]+1]
            ci = bootstrap_ci(rates.astype(float))
            print(f"  q={q} bin={qi} (imb {edges[qi]:.3f}..{edges[qi+1]:.3f}): "
                  f"n={mask.sum()} buy {rates.mean():.4f} lift {rates.mean()/buy.mean():.3f} "
                  f"ci99=[{ci[0]:.4f},{ci[1]:.4f}]")

    # ── 2. imbalance at trough vs crest ──
    print("\n[2] IMBALANCE AT TROUGH vs CREST (W=5 mid-price)")
    W = 5
    n_l2 = len(mids)
    trough_idx, crest_idx = [], []
    for i in range(W, n_l2 - W):
        win = mids[i-W:i+W+1]
        if mids[i] <= win.min() + 1e-12: trough_idx.append(i)
        if mids[i] >= win.max() - 1e-12: crest_idx.append(i)
    trough_idx = np.array(trough_idx); crest_idx = np.array(crest_idx)
    for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
        ti = t_idx[idx]
        ti = ti[ti + 1 < n]
        if len(ti) < 30: continue
        rates = buy[ti+1].astype(float)
        ci = bootstrap_ci(rates)
        imb_at = imb1[idx]
        print(f"  {name}: n={len(ti)} next-buy {rates.mean():.4f} lift {rates.mean()/buy.mean():.3f} "
              f"ci99=[{ci[0]:.4f},{ci[1]:.4f}]  mean imb at extremum: {imb_at.mean():.3f}")
        results.append({"test": "2", "side": name, "n": len(ti), "rate": rates.mean(),
                        "base": buy.mean(), "lift": rates.mean()/buy.mean(),
                        "ci99_lo": ci[0], "ci99_hi": ci[1], "mean_imb": imb_at.mean()})

    # ── 3. interaction: trough x imbalance split ──
    print("\n[3] TROUGH x IMBALANCE interaction (W=5, k=1)")
    ti = t_idx[trough_idx]
    ti = ti[ti + 1 < n]
    imb_at_trough = imb1[trough_idx][:len(ti)]
    med = np.median(imb_at_trough)
    for label, mask in [("imb>med", imb_at_trough > med), ("imb<=med", imb_at_trough <= med)]:
        if mask.sum() < 30: continue
        rates = buy[ti[mask]+1].astype(float)
        ci = bootstrap_ci(rates)
        print(f"  TROUGH {label}: n={mask.sum()} next-buy {rates.mean():.4f} "
              f"lift {rates.mean()/buy.mean():.3f} ci99=[{ci[0]:.4f},{ci[1]:.4f}]")
        results.append({"test": "3", "split": label, "n": mask.sum(), "rate": rates.mean(),
                        "base": buy.mean(), "lift": rates.mean()/buy.mean(),
                        "ci99_lo": ci[0], "ci99_hi": ci[1]})

    # ── 4. top-1 vs top-5 imbalance ──
    print("\n[4] TOP-1 vs TOP-5 imbalance (extreme bins)")
    for name, imb in [("top1", imb1), ("top5", imb5)]:
        edges = np.percentile(imb[valid], [0, 10, 90, 100])
        for qi, lbl in [(0, "low10"), (2, "high10")]:
            mask = valid & (imb >= edges[qi]) & (imb <= edges[qi+1])
            if mask.sum() < 30: continue
            rates = buy[t_idx[mask]+1].astype(float)
            ci = bootstrap_ci(rates)
            print(f"  {name} {lbl}: n={mask.sum()} buy {rates.mean():.4f} "
                  f"lift {rates.mean()/buy.mean():.3f} ci99=[{ci[0]:.4f},{ci[1]:.4f}]")
            results.append({"test": "4", "level": name, "bin": lbl, "n": mask.sum(),
                            "rate": rates.mean(), "base": buy.mean(),
                            "lift": rates.mean()/buy.mean(), "ci99_lo": ci[0], "ci99_hi": ci[1]})

    # ── 5. delta-imbalance (change over last 10 samples) ──
    print("\n[5] DELTA-IMBALANCE (change over 10 samples)")
    d_imb = np.diff(imb1, prepend=imb1[0])
    d10 = imb1 - np.concatenate([[imb1[0]]*10, imb1[:-10]])
    for name, d in [("d1", d_imb), ("d10", d10)]:
        edges = np.percentile(d[valid], [0, 10, 90, 100])
        for qi, lbl in [(0, "low10"), (2, "high10")]:
            mask = valid & (d >= edges[qi]) & (d <= edges[qi+1])
            if mask.sum() < 30: continue
            rates = buy[t_idx[mask]+1].astype(float)
            ci = bootstrap_ci(rates)
            print(f"  {name} {lbl}: n={mask.sum()} buy {rates.mean():.4f} "
                  f"lift {rates.mean()/buy.mean():.3f} ci99=[{ci[0]:.4f},{ci[1]:.4f}]")
            results.append({"test": "5", "delta": name, "bin": lbl, "n": mask.sum(),
                            "rate": rates.mean(), "base": buy.mean(),
                            "lift": rates.mean()/buy.mean(), "ci99_lo": ci[0], "ci99_hi": ci[1]})

    with open(f"{OUT}/queue-results.json", "w") as f:
        json.dump(results, f, indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
    print(f"\nsaved {len(results)} rows -> {OUT}/queue-results.json")

if __name__ == "__main__":
    main()
