#!/usr/bin/env python3
"""quantum-suite-extrema-embargo.py — cross-coin re-test with NO lookahead:
trough confirmed at i+W (embargo), then predict bar i+W+1. Plus flat-close
artifact check (bars where close==open or series is flat)."""
import json, os, gzip, csv
import numpy as np

OUT = "/home/liebert511/crvusdt/results/quantum-suite"
os.makedirs(OUT, exist_ok=True)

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

def find_extrema(series, W):
    n = len(series)
    trough, crest = [], []
    for i in range(W, n - W):
        win = series[i-W:i+W+1]
        if series[i] <= win.min() + 1e-12:
            trough.append(i)
        if series[i] >= win.max() - 1e-12:
            crest.append(i)
    return np.array(trough), np.array(crest)

def bootstrap_ci(vals, n_resamples=2000, ci=0.99):
    if len(vals) < 30: return (np.nan, np.nan)
    rng = np.random.default_rng(42)
    means = np.array([rng.choice(vals, len(vals), replace=True).mean() for _ in range(n_resamples)])
    return (np.percentile(means, (1-ci)/2*100), np.percentile(means, (1+ci)/2*100))

results = []
for sym in ["BICOUSDT", "HOMEUSDT", "BEATUSDT"]:
    kl = load_coin_klines(sym, "1m")
    if kl is None:
        print(f"{sym}: no data"); continue
    tsx, ox, hx, lx, cx = kl
    n = len(cx)

    # flat-close artifact check
    flat = np.sum(np.abs(cx[1:] - cx[:-1]) < 1e-12)
    flat_oc = np.sum(np.abs(cx - ox) < 1e-12)
    print(f"\n{sym}: {n} bars, flat closes: {flat} ({flat/n:.1%}), close==open: {flat_oc} ({flat_oc/n:.1%})")

    for W in [3, 5, 8]:
        trough_idx, crest_idx = find_extrema(cx, W)
        # EMBARGO: trough at i confirmed at i+W. Predict bar i+W+1 (close > open).
        for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
            # signal bar = i+W (confirmation), label bar = i+W+1
            sig = idx + W
            lab = sig + 1
            valid = lab < n
            sig, lab = sig[valid], lab[valid]
            if len(sig) < 30: continue
            up = (cx[lab] > ox[lab]).astype(float)
            base = (cx[1:] > ox[1:]).mean()
            ci = bootstrap_ci(up)
            results.append({"coin": sym, "side": name, "W": W, "embargo": True,
                            "n": len(up), "rate": up.mean(), "base": base,
                            "lift": up.mean()/base if base > 0 else np.nan,
                            "ci99_lo": ci[0], "ci99_hi": ci[1]})
            print(f"  {name} W={W} embargo: n={len(up)} next-up {up.mean():.4f} "
                  f"base {base:.4f} lift {up.mean()/base:.3f} ci99=[{ci[0]:.4f},{ci[1]:.4f}]")

        # NO-EMBARGO comparison (the leaky version, for contrast)
        for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
            idx = idx[idx + 1 < n]
            if len(idx) < 30: continue
            up = (cx[idx+1] > ox[idx+1]).astype(float)
            base = (cx[1:] > ox[1:]).mean()
            results.append({"coin": sym, "side": name, "W": W, "embargo": False,
                            "n": len(up), "rate": up.mean(), "base": base,
                            "lift": up.mean()/base if base > 0 else np.nan,
                            "ci99_lo": np.nan, "ci99_hi": np.nan})

with open(f"{OUT}/extrema-embargo-results.json", "w") as f:
    json.dump(results, f, indent=1)
print(f"\nsaved {len(results)} rows")
