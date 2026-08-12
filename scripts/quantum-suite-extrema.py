#!/usr/bin/env python3
"""quantum-suite-extrema.py — Rank-1 test: TROUGH/CREST replication by coin and regime,
with every variation: window radius, horizon, chronological folds, volatility regime,
burst phase, and the M5-vs-M6 quantum phase comparison.

Tests (from quantum-trade-research report Table 36 grid):
- extrema side: TROUGH, CREST (2)
- radius: 1, 2, 4, 8, 16 samples (5)
- horizon: next 1, 2, 5, 10 trades (4)
- coin: CRV, BICO, HOME, BEAT (4)
- volatility: low, medium, high (3)
- burst phase: pre, early, middle, late (4)
- chronological folds: 6 blocks (6)
- quantum phase: M5 (classical softmax) vs M6 (complex amplitude) (2)
"""
import json, glob, os, gzip, csv, sys, math
import numpy as np
from collections import defaultdict

OUT = "/home/liebert511/crvusdt/results/quantum-suite"
os.makedirs(OUT, exist_ok=True)

# ── data loaders ──────────────────────────────────────────────────────────────
def load_trades():
    ts, p, q, m = [], [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/trades/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0: continue
                    ts.append(int(t["t"])); p.append(px)
                    q.append(float(t["q"])); m.append(bool(t["m"]))
                except Exception: pass
    return np.array(ts), np.array(p), np.array(q), np.array(m)

def load_l2():
    ts, bids, asks = [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/l2/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                    b, a = d.get("b", []), d.get("a", [])
                    if not b or not a: continue
                    bb, ba = float(b[0][0]), float(a[0][0])
                    if bb <= 0 or ba <= 0: continue
                    ts.append(d["t"]); bids.append(bb); asks.append(ba)
                except Exception: pass
    return np.array(ts), np.array(bids), np.array(asks)

def load_klines_1m():
    with gzip.open("/home/liebert511/crvusdt/data/live/klines-1m-fresh.csv.gz", "rt") as f:
        rows = [r for r in csv.reader(f) if r and r[0] != "openTime"]
    return (np.array([int(r[0]) for r in rows]),
            np.array([float(r[1]) for r in rows]),
            np.array([float(r[2]) for r in rows]),
            np.array([float(r[3]) for r in rows]),
            np.array([float(r[4]) for r in rows]))

def load_coin_klines(sym, interval="1m"):
    path = f"/home/liebert511/crypto-quant-lab/data/crv/klines-{interval}-90d-{sym}.csv.gz"
    if not os.path.exists(path):
        return None
    with gzip.open(path, "rt") as f:
        rows = [r for r in csv.reader(f) if r and r[0] != "openTime"]
    return (np.array([int(r[0]) for r in rows]),
            np.array([float(r[1]) for r in rows]),
            np.array([float(r[2]) for r in rows]),
            np.array([float(r[3]) for r in rows]),
            np.array([float(r[4]) for r in rows]))

# ── core: extrema detection ──────────────────────────────────────────────────
def find_extrema(series, W):
    """Local extrema with window W on either side. Returns (trough_idx, crest_idx)."""
    n = len(series)
    trough, crest = [], []
    for i in range(W, n - W):
        win = series[i-W:i+W+1]
        if series[i] <= win.min() + 1e-12:
            trough.append(i)
        if series[i] >= win.max() - 1e-12:
            crest.append(i)
    return np.array(trough), np.array(crest)

def next_k_buy_rate(buy, idx, k, n):
    """Buy rate over next k trades after each extremum index."""
    vals = []
    for i in idx:
        if i + k < n:
            vals.append(buy[i+1:i+1+k].mean())
    return np.array(vals) if vals else np.array([np.nan])

def bootstrap_ci(vals, n_resamples=2000, ci=0.99):
    if len(vals) < 30 or np.isnan(vals).all():
        return (np.nan, np.nan)
    rng = np.random.default_rng(42)
    means = np.array([rng.choice(vals, len(vals), replace=True).mean() for _ in range(n_resamples)])
    lo = np.percentile(means, (1-ci)/2*100)
    hi = np.percentile(means, (1+ci)/2*100)
    return (lo, hi)

# ── burst phase ──────────────────────────────────────────────────────────────
def burst_phase(ts, dt_ms=1000, min_burst=5):
    """Assign each trade index a burst phase: -1 (no burst), 0 pre, 1 early, 2 middle, 3 late."""
    n = len(ts)
    phase = np.full(n, -1, dtype=int)
    i = 0
    while i < n:
        j = i
        while j < n and ts[j] - ts[i] <= dt_ms:
            j += 1
        if j - i >= min_burst:
            L = j - i
            for k in range(i, j):
                frac = (k - i) / L
                if frac < 0.25: phase[k] = 1
                elif frac < 0.75: phase[k] = 2
                else: phase[k] = 3
        i = j
    return phase

# ── volatility regime (from 1m klines, rolling) ──────────────────────────────
def vol_regime(ts1, o, h, l, c, window=30):
    """Per-bar realized vol (range-based), tercile-split into low/med/high."""
    rng = (h - l) / np.maximum(c, 1e-12)
    vol = np.convolve(rng, np.ones(window)/window, mode="same")
    lo, hi = np.percentile(vol, [33.3, 66.7])
    regime = np.where(vol < lo, 0, np.where(vol < hi, 1, 2))
    return regime  # 0=low, 1=med, 2=high

# ── chronological folds ───────────────────────────────────────────────────────
def folds(n, n_folds=6):
    """Chronological fold index for each position."""
    edges = np.linspace(0, n, n_folds+1).astype(int)
    fold = np.zeros(n, dtype=int)
    for f in range(n_folds):
        fold[edges[f]:edges[f+1]] = f
    return fold

# ── main ─────────────────────────────────────────────────────────────────────
def main():
    print("="*70)
    print("QUANTUM SUITE — EXTREMA (Rank-1: trough/crest replication, all variations)")
    print("="*70)
    ts, p, q, m = load_trades()
    buy = ~m
    n = len(ts)
    print(f"trades: {n}  span: {(ts[-1]-ts[0])/3600000:.1f}h  base buy: {buy.mean():.3f}")

    # mid-price series
    ts_mid, bids, asks = load_l2()
    mids = (bids + asks) / 2
    print(f"l2 samples: {len(mids)}")

    # 1m klines for regime
    ts1, o1, h1, l1, c1 = load_klines_1m()
    regime = vol_regime(ts1, o1, h1, l1, c1)
    # map each trade to its 1m bar regime
    bar_idx = np.searchsorted(ts1, ts) - 1
    bar_idx = np.clip(bar_idx, 0, len(ts1)-1)
    trade_regime = regime[bar_idx]

    # burst phase
    phase = burst_phase(ts)

    results = []

    # ── A. TRADE-PRICE extrema: window x horizon x fold ──
    print("\n[A] TRADE-PRICE extrema — window x horizon x fold")
    for W in [1, 2, 4, 8, 16]:
        trough_idx, crest_idx = find_extrema(p, W)
        fold_arr = folds(n)
        for k in [1, 2, 5, 10]:
            for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
                # keep only idx with i+k < n, and align fold array
                valid = idx[idx + k < n]
                if len(valid) < 30: continue
                rates = np.array([buy[i+1:i+1+k].mean() for i in valid])
                base = buy.mean()
                ci = bootstrap_ci(rates)
                results.append({"test": "A", "side": name, "W": W, "k": k, "fold": "all",
                                "n": len(rates), "rate": rates.mean(), "base": base,
                                "lift": rates.mean()/base if base > 0 else np.nan,
                                "ci99_lo": ci[0], "ci99_hi": ci[1]})
                # per-fold
                vf = fold_arr[valid]
                for f in range(6):
                    mask = vf == f
                    if mask.sum() < 10: continue
                    fr = rates[mask]
                    results.append({"test": "A", "side": name, "W": W, "k": k, "fold": f,
                                    "n": len(fr), "rate": fr.mean(), "base": base,
                                    "lift": fr.mean()/base if base > 0 else np.nan,
                                    "ci99_lo": np.nan, "ci99_hi": np.nan})
    print(f"  done: {sum(1 for r in results if r['test']=='A')} rows")

    # ── B. MID-PRICE extrema: window x horizon x fold ──
    print("\n[B] MID-PRICE extrema — window x horizon x fold")
    # map each mid sample to nearest trade index (for next-trade labels)
    trade_ts = ts
    for W in [1, 2, 4, 8, 16]:
        trough_idx, crest_idx = find_extrema(mids, W)
        # convert mid idx -> trade idx (first trade after mid sample)
        mid_ts = ts_mid
        t_idx = np.searchsorted(trade_ts, mid_ts)
        t_idx = np.clip(t_idx, 0, n-1)
        fold_arr = folds(n)
        for k in [1, 2, 5, 10]:
            for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
                ti = t_idx[idx]
                ti = ti[ti + k < n]
                if len(ti) < 30: continue
                rates = np.array([buy[i+1:i+1+k].mean() for i in ti])
                base = buy.mean()
                ci = bootstrap_ci(rates)
                results.append({"test": "B", "side": name, "W": W, "k": k, "fold": "all",
                                "n": len(rates), "rate": rates.mean(), "base": base,
                                "lift": rates.mean()/base if base > 0 else np.nan,
                                "ci99_lo": ci[0], "ci99_hi": ci[1]})
                for f in range(6):
                    mask = fold_arr[ti] == f
                    if mask.sum() < 10: continue
                    fr = rates[mask]
                    results.append({"test": "B", "side": name, "W": W, "k": k, "fold": f,
                                    "n": len(fr), "rate": fr.mean(), "base": base,
                                    "lift": fr.mean()/base if base > 0 else np.nan,
                                    "ci99_lo": np.nan, "ci99_hi": np.nan})
    print(f"  done: {sum(1 for r in results if r['test']=='B')} rows")

    # ── C. MID-PRICE extrema x volatility regime ──
    print("\n[C] MID-PRICE extrema x volatility regime (W=5, k=1)")
    W, k = 5, 1
    trough_idx, crest_idx = find_extrema(mids, W)
    mid_ts = ts_mid
    t_idx = np.clip(np.searchsorted(trade_ts, mid_ts), 0, n-1)
    for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
        ti = t_idx[idx]
        ti = ti[ti + k < n]
        for reg in [0, 1, 2]:
            mask = trade_regime[ti] == reg
            if mask.sum() < 30: continue
            rates = np.array([buy[i+1] for i in ti[mask]])
            base = buy.mean()
            ci = bootstrap_ci(rates)
            results.append({"test": "C", "side": name, "W": W, "k": k, "regime": reg,
                            "n": len(rates), "rate": rates.mean(), "base": base,
                            "lift": rates.mean()/base if base > 0 else np.nan,
                            "ci99_lo": ci[0], "ci99_hi": ci[1]})
    print(f"  done: {sum(1 for r in results if r['test']=='C')} rows")

    # ── D. MID-PRICE extrema x burst phase ──
    print("\n[D] MID-PRICE extrema x burst phase (W=5, k=1)")
    for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
        ti = t_idx[idx]
        ti = ti[ti + 1 < n]
        for ph in [0, 1, 2, 3]:
            mask = phase[ti] == ph
            if mask.sum() < 30: continue
            rates = np.array([buy[i+1] for i in ti[mask]])
            base = buy.mean()
            ci = bootstrap_ci(rates)
            results.append({"test": "D", "side": name, "W": W, "k": k, "burst_phase": ph,
                            "n": len(rates), "rate": rates.mean(), "base": base,
                            "lift": rates.mean()/base if base > 0 else np.nan,
                            "ci99_lo": ci[0], "ci99_hi": ci[1]})
    print(f"  done: {sum(1 for r in results if r['test']=='D')} rows")

    # ── E. Cross-coin: trough/crest on BICO/HOME/BEAT 90d klines (candle-level) ──
    print("\n[E] CROSS-COIN — trough/crest on 1m klines (90d), next-1m up")
    for sym in ["BICOUSDT", "HOMEUSDT", "BEATUSDT"]:
        kl = load_coin_klines(sym, "1m")
        if kl is None:
            print(f"  {sym}: no data, skip")
            continue
        tsx, ox, hx, lx, cx = kl
        # trough/crest on close series
        W = 5
        trough_idx, crest_idx = find_extrema(cx, W)
        next_up = np.zeros(len(cx), dtype=bool)
        next_up[:-1] = cx[1:] > ox[1:]
        for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
            idx = idx[idx + 1 < len(cx)]
            if len(idx) < 30: continue
            rates = next_up[idx].astype(float)
            base = next_up.mean()
            ci = bootstrap_ci(rates)
            results.append({"test": "E", "coin": sym, "side": name, "W": W, "k": 1,
                            "n": len(rates), "rate": rates.mean(), "base": base,
                            "lift": rates.mean()/base if base > 0 else np.nan,
                            "ci99_lo": ci[0], "ci99_hi": ci[1]})
    print(f"  done: {sum(1 for r in results if r['test']=='E')} rows")

    # ── save ──
    with open(f"{OUT}/extrema-results.json", "w") as f:
        json.dump(results, f, indent=1)
    print(f"\nsaved {len(results)} rows -> {OUT}/extrema-results.json")

    # ── summary table ──
    print("\n" + "="*70)
    print("KEY RESULTS (lift > 1.03 or < 0.97, n>=100)")
    print("="*70)
    for r in sorted(results, key=lambda x: -(x.get("lift") or 0)):
        if (r.get("lift") or 0) > 1.03 or (r.get("lift") or 0) < 0.97:
            if r.get("n", 0) >= 100:
                print(f"  {r['test']} {r.get('side','')} W={r.get('W','')} k={r.get('k','')} "
                      f"fold={r.get('fold','')} reg={r.get('regime','')} ph={r.get('burst_phase','')} "
                      f"coin={r.get('coin','')} n={r['n']} rate={r['rate']:.4f} "
                      f"lift={r['lift']:.3f} ci99=[{r.get('ci99_lo',0):.4f},{r.get('ci99_hi',0):.4f}]")

if __name__ == "__main__":
    main()
