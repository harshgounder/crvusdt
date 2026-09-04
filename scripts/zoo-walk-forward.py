#!/usr/bin/env python3
"""zoo-walk-forward.py — out-of-sample validation of the 4 best zoo cells.

The zoo found 9 positive cells in-sample (90d). This runs the 4 best
through the SAME 11-fold walk-forward harness that validated the CRV
strategy — but with FROZEN params (the zoo params are the hypothesis;
per-fold refit would be in-sample cheating).

Cells tested (frozen params, exact zoo strategy bodies):
  1. RSRUSDT   1h  williams_r (21, -80, -20, -50)
  2. CRVUSDT   1h  candle3    ()
  3. TRBUSDT   5m  bollinger  (50, 2.5)
  4. 1INCHUSDT 5m  bollinger  (50, 2.5)

Data: 400d klines WITH openTime (fetch-klines-any.py), clean files only.
Fees: 0.05% taker per side (same as zoo). TP cap +10%, liq floor -100%
(same as zoo).

Verdict rule (same as walk-forward-validate.py): REAL if aggregate
out-of-sample net > 0 AND >= 30 trades.
"""
import gzip, csv, sys, os, importlib.util
import numpy as np

# load strategy-zoo.py by path (filename has dashes — can't import normally)
ZOO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategy-zoo.py")
spec = importlib.util.spec_from_file_location("strategy_zoo", ZOO_PATH)
zoo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zoo)

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
NEEDS_HL = {"williams_r", "stochastic", "donchian"}

CELLS = [
    # (label, file, bars_per_day, strategy_name, args)
    ("RSRUSDT 1h WR21",   f"{DATA}/rsr-1h-400d-ts.csv.gz",   24, "williams_r",  (21, -80, -20, -50)),
    ("CRVUSDT 1h candle3", f"{DATA}/klines-1h-400d-ts.csv.gz", 24, "candle3",     ()),
    ("TRBUSDT 5m boll",   f"{DATA}/trb-5m-400d-ts.csv.gz",  288, "bollinger",   (50, 2.5)),
    ("1INCHUSDT 5m boll", f"{DATA}/1inch-5m-400d-ts.csv.gz", 288, "bollinger",   (50, 2.5)),
    # --- round 2 (2026-08-11): the remaining in-sample survivors ---
    ("CRVUSDT 1h rsi_fade", f"{DATA}/klines-1h-400d-ts.csv.gz", 24, "rsi_fade",   (7, 25, 75)),
    ("RSRUSDT 1h candle3", f"{DATA}/rsr-1h-400d-ts.csv.gz",   24, "candle3",     ()),
    ("TRBUSDT 5m zscore",  f"{DATA}/trb-5m-400d-ts.csv.gz",  288, "zscore",      (100, 2.5)),
    # --- round 2b: the last 2 positive cells (complete the 9/9 map) ---
    ("CRVUSDT 1h zscore",  f"{DATA}/klines-1h-400d-ts.csv.gz", 24, "zscore",     (50, 2.0)),
    ("CRVUSDT 1h WR14",    f"{DATA}/klines-1h-400d-ts.csv.gz", 24, "williams_r", (14, -80, -20, -50)),
]

def load_ts(path):
    """Load full OHLC with openTime."""
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        o, h, l, c, ts = [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1]))
            h.append(float(r[2])); l.append(float(r[3])); c.append(float(r[4]))
    return ts, o, h, l, c

def masks_for(sname, args, te_o, te_h, te_l, te_c):
    """Zoo mask builders for the next_open lens (same params as same_close)."""
    if sname == "williams_r":
        return zoo.williams_masks(te_c, te_h, te_l, *args)
    if sname == "candle3":
        return zoo.candle3_masks(te_c)
    if sname == "bollinger":
        return zoo.bollinger_masks(te_c, *args)
    if sname == "rsi_fade":
        return zoo.rsi_masks(te_c, *args)
    if sname == "zscore":
        return zoo.zscore_masks(te_c, *args)
    if sname == "stochastic":
        return zoo.stoch_masks(te_c, te_h, te_l, *args)
    if sname == "donchian":
        return zoo.donchian_masks(te_c, te_h, te_l, *args)
    raise ValueError(f"no masks for {sname} {args}")

def run_cell(label, path, bpd, sname, args):
    ts, o, h, l, c = load_ts(path)
    N = len(c)
    train_b, test_b, roll_b = 60*bpd, 30*bpd, 30*bpd
    folds = []
    folds_next = []
    start = 0
    while start + train_b + test_b <= N:
        # numpy arrays — the zoo strategies need np semantics (list slices
        # break comparisons: [1,2,3] > [1,2] is lexicographic, not elementwise)
        te_c = np.array(c[start+train_b:start+train_b+test_b])
        te_h = np.array(h[start+train_b:start+train_b+test_b])
        te_l = np.array(l[start+train_b:start+train_b+test_b])
        te_o = np.array(o[start+train_b:start+train_b+test_b])
        fn = None
        for zname, zfn, zargs in zoo.ZOO:
            if zname == sname and tuple(zargs) == tuple(args):
                fn = zfn
                break
        if fn is None:
            raise ValueError(f"no zoo entry for {sname} {args}")
        if sname in NEEDS_HL:
            net, t, w = fn(te_c, te_h, te_l, *args)
        else:
            net, t, w = fn(te_c, *args)
        folds.append({"test_net": net-1, "test_trades": t, "test_wr": w/t if t else 0})
        el_n, es_n, xl_n, xs_n = masks_for(sname, args, te_o, te_h, te_l, te_c)
        net_n, t_n, w_n = zoo.simulate(te_c, el_n, es_n, xl_n, xs_n,
                                       fill_model='next_open', o=te_o)
        folds_next.append({"test_net": net_n-1, "test_trades": t_n,
                           "test_wr": w_n/t_n if t_n else 0})
        start += roll_b
    agg = 1.0; at = 0; aw = 0
    for i, f in enumerate(folds):
        agg *= (1 + f["test_net"])
        at += f["test_trades"]
        aw += f["test_wr"] * f["test_trades"]
    wr = aw/at if at else 0
    # HONEST SPLIT: the last 3 folds overlap the zoo's 90d in-sample window
    # (the zoo measured on the most recent 90d). Folds 1-8 are the truly
    # out-of-sample evidence.
    oos = folds[:-3] if len(folds) > 3 else folds
    oos_agg = 1.0; oos_t = 0
    for f in oos:
        oos_agg *= (1 + f["test_net"])
        oos_t += f["test_trades"]
    # next_open lens, same compounding math on the same fold set
    agg_n = 1.0; at_n = 0; aw_n = 0
    for f in folds_next:
        agg_n *= (1 + f["test_net"])
        at_n += f["test_trades"]
        aw_n += f["test_wr"] * f["test_trades"]
    wr_n = aw_n/at_n if at_n else 0
    oos_n = folds_next[:-3] if len(folds_next) > 3 else folds_next
    oos_agg_n = 1.0; oos_t_n = 0
    for f in oos_n:
        oos_agg_n *= (1 + f["test_net"])
        oos_t_n += f["test_trades"]
    verdict = "REAL" if agg > 1.0 and at >= 30 else "NOT-PROVEN"
    print(f"{label:<22} folds={len(folds):>2}  agg={agg-1:>+9.2%}  trades={at:>4}  wr={wr:>6.1%}  -> {verdict}")
    print(f"  per-fold: " + " ".join(f"{f['test_net']:+.1%}" for f in folds))
    print(f"  HONEST: folds 1-8 (true OOS, pre-zoo-window) agg={oos_agg-1:+.2%} trades={oos_t} "
          f"-> {'SURVIVES' if oos_agg > 1.0 and oos_t >= 20 else 'NOT-PROVEN-OOS'}")
    print(f"  NEXT_OPEN: agg={agg_n-1:+.2%} trades={at_n} wr={wr_n:.1%} "
          f"honest agg={oos_agg_n-1:+.2%} trades={oos_t_n} "
          f"-> {'SURVIVES' if oos_agg_n > 1.0 and oos_t_n >= 20 else 'NOT-PROVEN-OOS'}")
    return {"label": label, "folds": len(folds), "agg": agg-1, "trades": at, "wr": wr,
            "verdict": verdict, "oos_agg": oos_agg-1, "oos_trades": oos_t,
            "agg_next": agg_n-1, "trades_next": at_n, "wr_next": wr_n,
            "oos_agg_next": oos_agg_n-1, "oos_trades_next": oos_t_n}

print("ZOO WALK-FORWARD (frozen params, 11-fold, out-of-sample)")
print("="*70)
results = []
for label, path, bpd, sname, args in CELLS:
    try:
        results.append(run_cell(label, path, bpd, sname, args))
    except Exception as ex:
        print(f"{label:<22} FAIL: {ex}")

print("="*70)
real = [r for r in results if r["verdict"] == "REAL"]
print(f"REAL: {len(real)}/{len(results)}  ->  {[r['label'] for r in real]}")
