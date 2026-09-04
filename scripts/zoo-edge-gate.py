#!/usr/bin/env python3
"""zoo-edge-gate.py : Phase 5c: 11-fold walk-forward on the zoo's 4
validated edges (candle3, rsi_fade, zscore, WR14) with their SPECIFIC
zoo params, x regime filters, using the zoo's OWN simulate() engine
(close-price entries, TP cap, liquidation floor, 2x fee) and the
FIXED trade-weighted aggregation.

AUDIT FIX (FINDINGS-13): v1 of this script used open-price o2c with
0.1% RT fee, which is a DIFFERENT strategy than the zoo validated
(close-price entries, TP cap, liquidation floor, 2x fee). The 14/16
REAL verdicts from v1 were for that different strategy. This version
uses the zoo's simulate() per fold, exactly like zoo-walk-forward.py.

Zoo configs (from zoo-walk-forward.py):
  candle3: 3-red fade (open-inside-prior-body)
  rsi_fade: RSI(7) > 75 fade (zoo params 7,25,75)
  zscore: z(50, 2.0)
  wr14: Williams %R(14) < -80

Usage: python3 zoo-edge-gate.py [--out results/oos-zoo/]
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
zoo = load_mod("zoo", f"{SCRIPTS}/strategy-zoo.py")

DATA = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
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

def build_masks(name, o, h, lo, c, v):
    """Zoo entry/exit masks on a window, using the zoo's OWN mask
    builders (one source of truth, zero reimplementation drift).
    Returns (entry_long, entry_short, exit_long, exit_short)."""
    if name == "candle3":
        return zoo.candle3_masks(c)
    if name == "rsi_fade":
        return zoo.rsi_masks(c, 7, 25, 75)
    if name == "zscore":
        return zoo.zscore_masks(c, 50, 2.0)
    if name == "wr14":
        return zoo.williams_masks(c, h, lo, 14, -80, -20, -50)
    raise ValueError(name)

def cond_mask(cond, o, h, lo, c, v):
    """Regime mask, volume-percentile (matches funnel-window-local)."""
    if cond == "hi_vol":
        vt = np.full(len(c), np.nan)
        for i in range(20, len(c)):
            w = v[i - 20:i]
            vt[i] = 1 if v[i] > np.percentile(w, 67) else (0 if v[i] < np.percentile(w, 33) else 2)
        return vt == 1
    if cond == "lo_vol":
        vt = np.full(len(c), np.nan)
        for i in range(20, len(c)):
            w = v[i - 20:i]
            vt[i] = 1 if v[i] > np.percentile(w, 67) else (0 if v[i] < np.percentile(w, 33) else 2)
        return vt == 0
    if cond == "trend":
        return scr.adx(h, lo, c, 14) > 25
    return np.ones(len(c), dtype=bool)

def run_cell(label, sname, cond, ts, o, h, lo, c, v):
    N = len(c)
    bpd = 24
    train_b, test_b, roll_b = 60 * bpd, 30 * bpd, 30 * bpd
    folds = []
    folds_next = []
    start = 0
    while start + train_b + test_b <= N:
        s = start + train_b
        e = s + test_b
        te_c = np.array(c[s:e])
        te_h = np.array(h[s:e])
        te_l = np.array(lo[s:e])
        te_o = np.array(o[s:e])
        te_v = np.array(v[s:e])
        el, es, xl, xs = build_masks(sname, te_o, te_h, te_l, te_c, te_v)
        cm = cond_mask(cond, te_o, te_h, te_l, te_c, te_v)
        # regime gates the ENTRY (signal at bar i uses data up to i-1;
        # simulate() enters at close[i] when entry mask[i] is True)
        el = el & cm
        es = es & cm
        net, trades, wins = zoo.simulate(te_c, el, es, xl, xs)
        net_n, trades_n, wins_n = zoo.simulate(te_c, el, es, xl, xs,
                                               fill_model='next_open', o=te_o)
        if trades < 5:
            start += roll_b
            continue
        folds.append({"net": net - 1, "n": trades, "wr": wins / trades if trades else 0})
        folds_next.append({"net": net_n - 1, "n": trades_n,
                           "wr": wins_n / trades_n if trades_n else 0})
        start += roll_b

    if not folds:
        print(f"{label:<40} NO FOLDS")
        return None
    # TRADE-WEIGHTED aggregation (audit fix, FINDINGS-13)
    tw_net = sum(f["net"] * f["n"] for f in folds) / sum(f["n"] for f in folds)
    at = sum(f["n"] for f in folds)
    aw = sum(f["wr"] * f["n"] for f in folds)
    wr = aw / at if at else 0
    oos = folds[:-3] if len(folds) > 3 else folds
    oos_tw = sum(f["net"] * f["n"] for f in oos) / sum(f["n"] for f in oos) if oos else 0
    oos_t = sum(f["n"] for f in oos)
    # next_open lens on the SAME fold set (fold inclusion ruled by the
    # same_close lens so legacy columns stay bit-identical)
    at_n = sum(f["n"] for f in folds_next)
    tw_net_n = (sum(f["net"] * f["n"] for f in folds_next) / at_n) if at_n else 0
    oos_n = folds_next[:-3] if len(folds_next) > 3 else folds_next
    oos_t_n = sum(f["n"] for f in oos_n)
    oos_tw_n = (sum(f["net"] * f["n"] for f in oos_n) / oos_t_n) if oos_t_n else 0
    verdict = "REAL" if tw_net > 0 and at >= MIN_TRIG else "NOT-PROVEN"
    print(f"{label:<40} folds={len(folds):>2} tw_net={tw_net:>+8.2%} trades={at:>4} wr={wr:>5.1%} -> {verdict}")
    print(f"  per-fold: " + " ".join(f"{f['net']:+.2%}" for f in folds))
    print(f"  HONEST folds 1-8: tw_net={oos_tw:+.2%} trades={oos_t} -> "
          f"{'SURVIVES' if oos_tw > 0 and oos_t >= 20 else 'NOT-PROVEN-OOS'}")
    print(f"  NEXT_OPEN folds 1-8: tw_net={oos_tw_n:+.2%} trades={oos_t_n} -> "
          f"{'SURVIVES' if oos_tw_n > 0 and oos_t_n >= 20 else 'NOT-PROVEN-OOS'}")
    return {"label": label, "folds": len(folds), "agg": tw_net, "trades": at, "wr": wr,
            "verdict": verdict, "oos_agg": oos_tw, "oos_trades": oos_t,
            "agg_next": tw_net_n, "trades_next": at_n,
            "oos_agg_next": oos_tw_n, "oos_trades_next": oos_t_n}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/liebert511/crvusdt/results/oos-zoo")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    ts, o, h, lo, c, v = load_ts(DATA)
    print(f"data: {len(c)} 1h bars (zoo simulate() engine, close-price entries)\n")

    cells = [
        ("candle3", "candle3", "none"),
        ("candle3&trend", "candle3", "trend"),
        ("candle3&hi_vol", "candle3", "hi_vol"),
        ("candle3&lo_vol", "candle3", "lo_vol"),
        ("rsi_fade", "rsi_fade", "none"),
        ("rsi_fade&trend", "rsi_fade", "trend"),
        ("rsi_fade&hi_vol", "rsi_fade", "hi_vol"),
        ("rsi_fade&lo_vol", "rsi_fade", "lo_vol"),
        ("zscore", "zscore", "none"),
        ("zscore&trend", "zscore", "trend"),
        ("zscore&hi_vol", "zscore", "hi_vol"),
        ("zscore&lo_vol", "zscore", "lo_vol"),
        ("wr14", "wr14", "none"),
        ("wr14&trend", "wr14", "trend"),
        ("wr14&hi_vol", "wr14", "hi_vol"),
        ("wr14&lo_vol", "wr14", "lo_vol"),
    ]

    results = []
    for label, sname, cond in cells:
        res = run_cell(label, sname, cond, ts, o, h, lo, c, v)
        if res:
            results.append(res)

    print("=" * 70)
    real = [r for r in results if r["verdict"] == "REAL"]
    surv = [r for r in results if r["oos_agg"] > 0.0 and r["oos_trades"] >= 20]
    print(f"REAL: {len(real)}/{len(results)} -> {[r['label'] for r in real]}")
    print(f"SURVIVES (folds 1-8): {len(surv)}/{len(results)} -> {[r['label'] for r in surv]}")

    with open(f"{args.out}/zoo-edge-oos.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["label", "folds", "tw_net", "trades", "wr", "verdict", "oos_tw", "oos_trades",
                    "tw_net_next", "trades_next", "oos_tw_next", "oos_trades_next"])
        for r in results:
            w.writerow([r["label"], r["folds"], round(r["agg"], 6), r["trades"],
                        round(r["wr"], 4), r["verdict"], round(r["oos_agg"], 6),
                        r["oos_trades"], round(r["agg_next"], 6), r["trades_next"],
                        round(r["oos_agg_next"], 6), r["oos_trades_next"]])
    print(f"\nsaved -> {args.out}/zoo-edge-oos.csv")

if __name__ == "__main__":
    main()
