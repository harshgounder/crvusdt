#!/usr/bin/env python3
"""funnel-window-local.py : Phase 4c: re-rank the candidate cells with
WINDOW-LOCAL definitions (the deployment-honest ones the gate uses).

The audit (FINDINGS-13) found the funnel ranked with full-series
stats while the gate tested with window-local stats, changing
trigger rates 10-50x for absolute-threshold signals. This script
ranks the SAME cells the gate tests, with the SAME window-local
computation, so the ranking and the gate agree.

Cells: apen_low, apen_low&hi_vol, doji3, vol_runz_low,
vol_runz_low&lo_vol, zscore&lo_vol (the 6 gate cells).

Usage: python3 funnel-window-local.py [--out results/funnel-cand/]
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

t3 = load_mod("t3", f"{SCRIPTS}/tranche3-signals.py")
t4 = load_mod("t4", f"{SCRIPTS}/tranche4-signals.py")
t5 = load_mod("t5", f"{SCRIPTS}/tranche5-signals.py")

OUT = "/home/liebert511/crvusdt/results/funnel-cand"
FEE = 0.001
MIN_TRIG = 30

def vol_tercile(v, n=20):
    """Volume tercile mask: 1 = top third, 0 = bottom third, 2 = middle.
    Window-local (trailing n bars), same as the gate."""
    vt = np.full(len(v), np.nan)
    for i in range(n, len(v)):
        w = v[i - n:i]
        vt[i] = 1 if v[i] > np.percentile(w, 67) else (0 if v[i] < np.percentile(w, 33) else 2)
    return vt

def build_sig(name, o, h, lo, c, v):
    """Window-local signal, same as the gate's build_sig."""
    if name == "apen_low":
        return t4.SIGNALS_T4["apen_low"](o, h, lo, c, v)
    if name == "doji3":
        d = t5.is_doji(o, h, lo, c)
        return d & np.roll(d, 1) & np.roll(d, 2)
    if name == "vol_runz_low":
        return t3.SIGNALS_T3["vol_runz_low"](o, h, lo, c, v)
    if name == "zscore":
        return zscore(c, 20) > 2.0
    raise ValueError(name)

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
    N = len(c)
    bpd = 24
    train_b, test_b, roll_b = 60 * bpd, 30 * bpd, 30 * bpd

    # SLICE-BASED ranking: compute each signal on each 30d test window
    # independently (exactly like the gate), then aggregate triggers.
    # This is the deployment-honest definition: a live system computes
    # on the data it has, which is a rolling window.
    names = ["apen_low", "apen_low&hi_vol", "doji3", "vol_runz_low",
             "vol_runz_low&lo_vol", "zscore&lo_vol"]
    agg_sig = {n: np.zeros(N, dtype=bool) for n in names}
    start = 0
    while start + train_b + test_b <= N:
        s = start + train_b
        e = s + test_b
        o_s, h_s, lo_s, c_s, v_s = o[s:e], h[s:e], lo[s:e], c[s:e], v[s:e]
        vt = vol_tercile(v_s)
        sigs = {
            "apen_low": build_sig("apen_low", o_s, h_s, lo_s, c_s, v_s),
            "doji3": build_sig("doji3", o_s, h_s, lo_s, c_s, v_s),
            "vol_runz_low": build_sig("vol_runz_low", o_s, h_s, lo_s, c_s, v_s),
            "zscore": build_sig("zscore", o_s, h_s, lo_s, c_s, v_s),
        }
        agg_sig["apen_low"][s:e] |= sigs["apen_low"]
        agg_sig["apen_low&hi_vol"][s:e] |= sigs["apen_low"] & (vt == 1)
        agg_sig["doji3"][s:e] |= sigs["doji3"]
        agg_sig["vol_runz_low"][s:e] |= sigs["vol_runz_low"]
        agg_sig["vol_runz_low&lo_vol"][s:e] |= sigs["vol_runz_low"] & (vt == 0)
        agg_sig["zscore&lo_vol"][s:e] |= sigs["zscore"] & (vt == 0)
        start += roll_b

    rows = []
    for name in names:
        e = evaluate(agg_sig[name], o2c)
        if e:
            rows.append((name, e))
    rows.sort(key=lambda x: -x[1]["net"])

    print(f"cells: {len(rows)} (slice-based, same as gate)")
    for name, e in rows:
        print(f"  {name:24s} n={e['n']:5d} lift={e['lift']:+.4%} acc={e['acc']:.1%} net={e['net']:+.4%}")

    with open(f"{args.out}/funnel-window-local.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "n", "lift", "acc", "net"])
        for name, e in rows:
            w.writerow([name, e["n"], f"{e['lift']:.5f}", f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved -> {args.out}/funnel-window-local.csv")

if __name__ == "__main__":
    main()
