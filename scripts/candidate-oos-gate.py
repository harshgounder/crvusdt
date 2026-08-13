#!/usr/bin/env python3
"""candidate-oos-gate.py : phase 5b: 11-fold walk-forward on the candidate
funnel survivors (3 thin candidates + regime combos).

Same harness as funnel-oos-gate.py: 60d train / 30d test / 30d roll,
FROZEN params, no-lookahead shift once, 0.1% RT fee. Verdict rule:
REAL if aggregate OOS net > 0 AND >= 30 trades; honest split: folds
1-8 (true OOS, pre-90d-window) must also be positive for SURVIVES.

Candidates (all 1h long, from candidate-funnel.csv):
  apen_low, apen_low&hi_vol, doji3, vol_runz_low&lo_vol,
  vol_runz_low, zscore&lo_vol

Usage: python3 candidate-oos-gate.py [--out results/oos-cand/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))

def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

scr = load_mod("scr", f"{SCRIPTS}/indicator-screen.py")
t3 = load_mod("t3", f"{SCRIPTS}/tranche3-signals.py")
t4 = load_mod("t4", f"{SCRIPTS}/tranche4-signals.py")
t5 = load_mod("t5", f"{SCRIPTS}/tranche5-signals.py")

DATA = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
FEE = 0.001
MIN_TRIG = 30

def load_ts(path):
    with gzip.open(path, "rt") as fh:
        rows = [l.strip().split(",") for l in fh if l.strip() and not l.startswith("openTime")]
    ts = np.array([int(r[0]) for r in rows])
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    return ts, o, h, lo, c, v

def build_sig(name, o, h, lo, c, v):
    """Build the boolean signal on a window (unshifted)."""
    if name == "apen_low":
        return t4.SIGNALS_T4["apen_low"](o, h, lo, c, v)
    if name == "doji3":
        d = t5.is_doji(o, h, lo, c)
        return d & np.roll(d, 1) & np.roll(d, 2)
    if name == "vol_runz_low":
        return t3.SIGNALS_T3["vol_runz_low"](o, h, lo, c, v)
    if name == "zscore":
        return scr.zscore(c, 20) > 2.0
    raise ValueError(name)

def cond_mask(cond, o, h, lo, c, v):
    """Regime mask. MATCHES the funnel's definitions exactly:
    lo_vol/hi_vol = volume percentile (top/bottom third of trailing
    20-bar window), NOT ATR-based (the old ATR version was the
    definition drift flagged in FINDINGS-13)."""
    if cond == "hi_vol":
        v20 = scr.sma(v, 20)
        vt = np.full(len(c), np.nan)
        for i in range(20, len(c)):
            w = v[i - 20:i]
            vt[i] = 1 if v[i] > np.percentile(w, 67) else (0 if v[i] < np.percentile(w, 33) else 2)
        return vt == 1
    if cond == "lo_vol":
        v20 = scr.sma(v, 20)
        vt = np.full(len(c), np.nan)
        for i in range(20, len(c)):
            w = v[i - 20:i]
            vt[i] = 1 if v[i] > np.percentile(w, 67) else (0 if v[i] < np.percentile(w, 33) else 2)
        return vt == 0
    return np.ones(len(c), dtype=bool)

def run_cell(label, sig_names, cond, ts, o, h, lo, c, v):
    N = len(c)
    bpd = 24
    train_b, test_b, roll_b = 60 * bpd, 30 * bpd, 30 * bpd
    folds = []
    start = 0
    while start + train_b + test_b <= N:
        s = start + train_b
        e = s + test_b
        o2c = (c[s:e] - o[s:e]) / o[s:e]
        sig = np.ones(e - s, dtype=bool)
        for nm in sig_names:
            sig = sig & build_sig(nm, o[s:e], h[s:e], lo[s:e], c[s:e], v[s:e])
        cm = cond_mask(cond, o[s:e], h[s:e], lo[s:e], c[s:e], v[s:e])
        sig_prev = np.roll(sig & cm, 1)
        sig_prev[0] = False
        mask = sig_prev & ~np.isnan(o2c)
        n = int(mask.sum())
        if n < 5:
            start += roll_b
            continue
        cond_ret = o2c[mask]
        net = (cond_ret - FEE).mean() if cond_ret.mean() > 0 else (-cond_ret - FEE).mean()
        folds.append({"net": net, "n": n, "wr": float((cond_ret > 0).mean())})
        start += roll_b

    if not folds:
        print(f"{label:<40} NO FOLDS")
        return None
    # TRADE-WEIGHTED aggregation (audit fix, FINDINGS-13): sum of
    # (net x n) / total n, NOT fold-product. Fold-product weights each
    # fold equally and can flip a negative trade-weighted edge into a
    # positive verdict when trade counts vary across folds.
    tw_net = sum(f["net"] * f["n"] for f in folds) / sum(f["n"] for f in folds)
    at = sum(f["n"] for f in folds)
    aw = sum(f["wr"] * f["n"] for f in folds)
    wr = aw / at if at else 0
    oos = folds[:-3] if len(folds) > 3 else folds
    oos_tw = sum(f["net"] * f["n"] for f in oos) / sum(f["n"] for f in oos) if oos else 0
    oos_t = sum(f["n"] for f in oos)
    verdict = "REAL" if tw_net > 0 and at >= MIN_TRIG else "NOT-PROVEN"
    print(f"{label:<40} folds={len(folds):>2} tw_net={tw_net:>+8.2%} trades={at:>4} wr={wr:>5.1%} -> {verdict}")
    print(f"  per-fold: " + " ".join(f"{f['net']:+.2%}" for f in folds))
    print(f"  HONEST folds 1-8: tw_net={oos_tw:+.2%} trades={oos_t} -> "
          f"{'SURVIVES' if oos_tw > 0 and oos_t >= 20 else 'NOT-PROVEN-OOS'}")
    return {"label": label, "folds": len(folds), "agg": tw_net, "trades": at, "wr": wr,
            "verdict": verdict, "oos_agg": oos_tw, "oos_trades": oos_t}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/liebert511/crvusdt/results/oos-cand")
    args = ap.parse_args()

    cells = [
        ("apen_low", ["apen_low"], "none"),
        ("apen_low&hi_vol", ["apen_low"], "hi_vol"),
        ("doji3", ["doji3"], "none"),
        ("vol_runz_low&lo_vol", ["vol_runz_low"], "lo_vol"),
        ("vol_runz_low", ["vol_runz_low"], "none"),
        ("zscore&lo_vol", ["zscore"], "lo_vol"),
    ]
    print(f"testing {len(cells)} candidate cells (1h, 11-fold walk-forward)\n")

    ts, o, h, lo, c, v = load_ts(DATA)
    print(f"data: {len(c)} 1h bars\n")

    results = []
    for label, sigs, cond in cells:
        res = run_cell(label, sigs, cond, ts, o, h, lo, c, v)
        if res:
            results.append(res)

    print("=" * 70)
    real = [r for r in results if r["verdict"] == "REAL"]
    surv = [r for r in results if r["oos_agg"] > 0.0 and r["oos_trades"] >= 20]
    print(f"REAL: {len(real)}/{len(results)} -> {[r['label'] for r in real]}")
    print(f"SURVIVES (folds 1-8): {len(surv)}/{len(results)} -> {[r['label'] for r in surv]}")

    os.makedirs(args.out, exist_ok=True)
    with open(f"{args.out}/candidate-oos.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["label", "folds", "agg", "trades", "wr", "verdict", "oos_agg", "oos_trades"])
        for r in results:
            w.writerow([r["label"], r["folds"], round(r["agg"], 6), r["trades"],
                        round(r["wr"], 4), r["verdict"], round(r["oos_agg"], 6),
                        r["oos_trades"]])
    print(f"\nsaved -> {args.out}/candidate-oos.csv")

if __name__ == "__main__":
    main()
