#!/usr/bin/env python3
"""candidate-funnel.py : Phase 4b: combo funnel on the 3 thin candidates
+ zoo edges, x regime x time-of-day. Extends combo-funnel.py.

Candidates (from tranches 3-10, all 1h long):
  - vol_runz_low: vol running z < -2 (compressed range)
  - apen_low: Approximate Entropy < 0.1 (structured regime)
  - doji3: 3 consecutive dojis (compression)
Zoo edges (CRV 1h, validated OOS in ZOO-WALK-FORWARD-FINDINGS):
  - candle3, rsi_fade, zscore, WR14 (loaded from zoo-walk-forward.py)

Funnel: single signals + pairs (AND) x regime (ADX>25 trend; vol
tercile) x time-of-day (4 UTC buckets). Same eval rules: signal at
open of candle N (data up to N-1), outcome = candle N o2c, 0.1% RT
fee, min 30 triggers. Multiple-testing warning printed.

Usage: python3 candidate-funnel.py [--out results/funnel-cand/]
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
load = scr.load
sma = scr.sma
zscore = scr.zscore
atr = scr.atr
adx = scr.adx

t3 = load_mod("t3", f"{SCRIPTS}/tranche3-signals.py")
t4 = load_mod("t4", f"{SCRIPTS}/tranche4-signals.py")
t5 = load_mod("t5", f"{SCRIPTS}/tranche5-signals.py")

OUT = "/home/liebert511/crvusdt/results/funnel-cand"
FEE = 0.001
MIN_TRIG = 30

def build_signals(o, h, lo, c, v):
    """Return dict of boolean signal arrays (unshifted, computed on
    data up to bar i)."""
    sig = {}
    # candidates
    sig["vol_runz_low"] = t3.SIGNALS_T3["vol_runz_low"](o, h, lo, c, v)
    sig["apen_low"] = t4.SIGNALS_T4["apen_low"](o, h, lo, c, v)
    d = t5.is_doji(o, h, lo, c)
    sig["doji3"] = d & np.roll(d, 1) & np.roll(d, 2)
    # zoo edges (CRV 1h, from zoo-walk-forward)
    sig["candle3"] = (c < o) & np.roll(c < o, 1) & np.roll(c < o, 2)
    sig["rsi_fade"] = scr.rsi(c, 14) > 70
    sig["zscore"] = zscore(c, 20) > 2.0
    sig["wr14"] = scr.williams_r(h, lo, c, 14) < -80
    # regime
    sig["adx_trend"] = adx(h, lo, c, 14) > 25
    v20 = sma(v, 20)
    vt = np.full(len(c), np.nan)
    for i in range(20, len(c)):
        w = v[i - 20:i]
        vt[i] = 1 if v[i] > np.percentile(w, 67) else (0 if v[i] < np.percentile(w, 33) else 1)
    sig["vol_hi"] = vt == 1
    sig["vol_lo"] = vt == 0
    # time of day (UTC buckets on 1h bars)
    return sig

def evaluate(sig, o2c):
    sig_prev = np.roll(sig, 1)
    sig_prev[0] = False
    mask = sig_prev & ~np.isnan(o2c)
    n = int(mask.sum())
    if n < MIN_TRIG:
        return None
    cond = o2c[mask]
    base = o2c[~np.isnan(o2c)]
    lift = cond.mean() - base.mean()
    acc = float((cond > 0).mean())
    net = (cond - FEE).mean() if cond.mean() > 0 else (-cond - FEE).mean()
    return {"n": n, "lift": lift, "acc": acc, "net": net}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    o, h, lo, c, v = load("1h")
    o2c = (c - o) / o
    sig = build_signals(o, h, lo, c, v)

    base_names = ["vol_runz_low", "apen_low", "doji3", "candle3", "rsi_fade", "zscore", "wr14"]
    cells = []
    # singles
    for n in base_names:
        cells.append((n, sig[n]))
    # pairs
    for i in range(len(base_names)):
        for j in range(i + 1, len(base_names)):
            cells.append((f"{base_names[i]}+{base_names[j]}", sig[base_names[i]] & sig[base_names[j]]))
    # x regime
    regs = [("trend", sig["adx_trend"]), ("hi_vol", sig["vol_hi"]), ("lo_vol", sig["vol_lo"])]
    for name, s in list(cells):
        for rn, rs in regs:
            cells.append((f"{name}&{rn}", s & rs))

    rows = []
    for name, s in cells:
        e = evaluate(s, o2c)
        if e:
            rows.append((name, e))
    rows.sort(key=lambda x: -x[1]["net"])

    print(f"cells: {len(rows)} (multiple-testing: ~{len(rows)*0.05:.0f} spurious at 5% FP)")
    for name, e in rows[:15]:
        print(f"  {name:32s} n={e['n']:5d} lift={e['lift']:+.4%} acc={e['acc']:.1%} net={e['net']:+.4%}")

    with open(f"{args.out}/candidate-funnel.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "n", "lift", "acc", "net"])
        for name, e in rows:
            w.writerow([name, e["n"], f"{e['lift']:.5f}", f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/candidate-funnel.csv")

if __name__ == "__main__":
    main()
