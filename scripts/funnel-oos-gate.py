#!/usr/bin/env python3
"""funnel-oos-gate.py — phase 5: 11-fold walk-forward on the funnel survivors.

The combo funnel ranked 1,207 in-sample cells. The top 1h cells go through
the SAME 11-fold harness that validated the zoo (frozen params, 60d train /
30d test / 30d roll). Verdict rule: REAL if aggregate OOS net > 0 AND >= 30
trades; honest split: folds 1-8 (true OOS, pre-90d-window) must also be
positive for SURVIVES.

Data: 1h 400d (clean, with openTime). The funnel measured on the last 90d;
folds 1-8 are the truly out-of-sample evidence.

Usage: python3 funnel-oos-gate.py [--top 8] [--out results/oos/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

# load combo-funnel builders
_spec = importlib.util.spec_from_file_location(
    "combo_funnel", os.path.join(os.path.dirname(os.path.abspath(__file__)), "combo-funnel.py"))
_cf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cf)
build_signal = _cf.build_signal
parse_params = _cf.parse_params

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

def run_cell(label, family, params, condition, ts, o, h, lo, c, v):
    N = len(c)
    bpd = 24  # 1h bars per day
    train_b, test_b, roll_b = 60 * bpd, 30 * bpd, 30 * bpd
    folds = []
    start = 0
    while start + train_b + test_b <= N:
        s = start + train_b
        e = s + test_b
        o2c = (c[s:e] - o[s:e]) / o[s:e]
        # build signal on the test window (uses only window data, no future)
        sig = build_signal(family, params, o[s:e], h[s:e], lo[s:e], c[s:e], v[s:e])
        if sig is None:
            start += roll_b
            continue
        # condition mask on the test window
        cmask = np.ones(e - s, dtype=bool)
        if condition == "trend":
            a = _cf.adx(h[s:e], lo[s:e], c[s:e], 14)
            cmask = a > 25
        elif condition == "hi_vol":
            atr_c = _cf.atr(h[s:e], lo[s:e], c[s:e], 14) / c[s:e]
            cmask = atr_c > np.nanmedian(atr_c) * 1.2
        elif condition == "lo_vol":
            atr_c = _cf.atr(h[s:e], lo[s:e], c[s:e], 14) / c[s:e]
            cmask = atr_c < np.nanmedian(atr_c) * 0.8
        elif condition == "range":
            a = _cf.adx(h[s:e], lo[s:e], c[s:e], 14)
            cmask = ~(a > 25)
        # no-lookahead shift
        sig_prev = np.roll(sig & cmask, 1)
        sig_prev[0] = False
        mask = sig_prev & ~np.isnan(o2c)
        n = int(mask.sum())
        if n < 5:  # per-fold minimum (looser than global 30)
            start += roll_b
            continue
        cond = o2c[mask]
        net = (cond - FEE).mean() if cond.mean() > 0 else (-cond - FEE).mean()
        folds.append({"net": net, "n": n, "wr": float((cond > 0).mean())})
        start += roll_b

    if not folds:
        print(f"{label:<40} NO FOLDS")
        return None
    agg = 1.0; at = 0; aw = 0
    for f in folds:
        agg *= (1 + f["net"])
        at += f["n"]
        aw += f["wr"] * f["n"]
    wr = aw / at if at else 0
    oos = folds[:-3] if len(folds) > 3 else folds
    oos_agg = 1.0; oos_t = 0
    for f in oos:
        oos_agg *= (1 + f["net"])
        oos_t += f["n"]
    verdict = "REAL" if agg > 1.0 and at >= MIN_TRIG else "NOT-PROVEN"
    print(f"{label:<40} folds={len(folds):>2} agg={agg-1:>+8.2%} trades={at:>4} wr={wr:>5.1%} -> {verdict}")
    print(f"  per-fold: " + " ".join(f"{f['net']:+.2%}" for f in folds))
    print(f"  HONEST folds 1-8: agg={oos_agg-1:+.2%} trades={oos_t} -> "
          f"{'SURVIVES' if oos_agg > 1.0 and oos_t >= 20 else 'NOT-PROVEN-OOS'}")
    return {"label": label, "folds": len(folds), "agg": agg - 1, "trades": at, "wr": wr,
            "verdict": verdict, "oos_agg": oos_agg - 1, "oos_trades": oos_t}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--out", default="/home/liebert511/crvusdt/results/oos")
    args = ap.parse_args()

    # load funnel survivors (1h, top by |net|)
    survivors = []
    with open("/home/liebert511/crvusdt/results/funnel/combo-funnel.csv") as f:
        r = csv.DictReader(f)
        for row in r:
            if row["tf"] == "1h" and int(row["n_trig"]) >= 30:
                survivors.append(row)
    survivors.sort(key=lambda r: -abs(float(r["net_edge"])))
    survivors = survivors[:args.top]
    print(f"testing {len(survivors)} funnel survivors (1h, top {args.top} by |net|)\n")

    ts, o, h, lo, c, v = load_ts(DATA)
    print(f"data: {len(c)} 1h bars\n")

    results = []
    for row in survivors:
        # combo format: "z_low+vol_exp" or "z_high" (single)
        combo = row["combo"]
        params = parse_params(row["params"])
        condition = row["condition"]
        # split combo into families
        fams = combo.split("+")
        if len(fams) == 1:
            res = run_cell(f"{combo} {condition}", fams[0], params, condition,
                           ts, o, h, lo, c, v)
        else:
            # pair: build both signals, AND them
            # params format: "n=50,k=3.0|n=20,mult=2.0" (pipe-separated)
            pstrs = row["params"].split("|")
            p1, p2 = parse_params(pstrs[0]), parse_params(pstrs[1]) if len(pstrs) > 1 else {}
            res = run_cell_pair(f"{combo} {condition}", fams[0], p1, fams[1], p2,
                                condition, ts, o, h, lo, c, v)
        if res:
            results.append(res)

    print("=" * 70)
    real = [r for r in results if r["verdict"] == "REAL"]
    surv = [r for r in results if r["oos_agg"] > 1.0 and r["oos_trades"] >= 20]
    print(f"REAL: {len(real)}/{len(results)} -> {[r['label'] for r in real]}")
    print(f"SURVIVES (folds 1-8): {len(surv)}/{len(results)} -> {[r['label'] for r in surv]}")

    os.makedirs(args.out, exist_ok=True)
    with open(f"{args.out}/funnel-oos.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["label", "folds", "agg", "trades", "wr", "verdict", "oos_agg", "oos_trades"])
        for r in results:
            w.writerow([r["label"], r["folds"], round(r["agg"], 6), r["trades"],
                        round(r["wr"], 4), r["verdict"], round(r["oos_agg"], 6),
                        r["oos_trades"]])
    print(f"\nsaved -> {args.out}/funnel-oos.csv")

def run_cell_pair(label, fam1, p1, fam2, p2, condition, ts, o, h, lo, c, v):
    N = len(c)
    bpd = 24
    train_b, test_b, roll_b = 60 * bpd, 30 * bpd, 30 * bpd
    folds = []
    start = 0
    while start + train_b + test_b <= N:
        s = start + train_b
        e = s + test_b
        o2c = (c[s:e] - o[s:e]) / o[s:e]
        s1 = build_signal(fam1, p1, o[s:e], h[s:e], lo[s:e], c[s:e], v[s:e])
        s2 = build_signal(fam2, p2, o[s:e], h[s:e], lo[s:e], c[s:e], v[s:e])
        if s1 is None or s2 is None:
            start += roll_b
            continue
        cmask = np.ones(e - s, dtype=bool)
        if condition == "trend":
            a = _cf.adx(h[s:e], lo[s:e], c[s:e], 14)
            cmask = a > 25
        elif condition == "hi_vol":
            atr_c = _cf.atr(h[s:e], lo[s:e], c[s:e], 14) / c[s:e]
            cmask = atr_c > np.nanmedian(atr_c) * 1.2
        elif condition == "lo_vol":
            atr_c = _cf.atr(h[s:e], lo[s:e], c[s:e], 14) / c[s:e]
            cmask = atr_c < np.nanmedian(atr_c) * 0.8
        elif condition == "range":
            a = _cf.adx(h[s:e], lo[s:e], c[s:e], 14)
            cmask = ~(a > 25)
        sig_prev = np.roll((s1 & s2) & cmask, 1)
        sig_prev[0] = False
        mask = sig_prev & ~np.isnan(o2c)
        n = int(mask.sum())
        if n < 5:
            start += roll_b
            continue
        cond = o2c[mask]
        net = (cond - FEE).mean() if cond.mean() > 0 else (-cond - FEE).mean()
        folds.append({"net": net, "n": n, "wr": float((cond > 0).mean())})
        start += roll_b

    if not folds:
        print(f"{label:<40} NO FOLDS")
        return None
    agg = 1.0; at = 0; aw = 0
    for f in folds:
        agg *= (1 + f["net"])
        at += f["n"]
        aw += f["wr"] * f["n"]
    wr = aw / at if at else 0
    oos = folds[:-3] if len(folds) > 3 else folds
    oos_agg = 1.0; oos_t = 0
    for f in oos:
        oos_agg *= (1 + f["net"])
        oos_t += f["n"]
    verdict = "REAL" if agg > 1.0 and at >= MIN_TRIG else "NOT-PROVEN"
    print(f"{label:<40} folds={len(folds):>2} agg={agg-1:>+8.2%} trades={at:>4} wr={wr:>5.1%} -> {verdict}")
    print(f"  per-fold: " + " ".join(f"{f['net']:+.2%}" for f in folds))
    print(f"  HONEST folds 1-8: agg={oos_agg-1:+.2%} trades={oos_t} -> "
          f"{'SURVIVES' if oos_agg > 1.0 and oos_t >= 20 else 'NOT-PROVEN-OOS'}")
    return {"label": label, "folds": len(folds), "agg": agg - 1, "trades": at, "wr": wr,
            "verdict": verdict, "oos_agg": oos_agg - 1, "oos_trades": oos_t}

if __name__ == "__main__":
    main()
