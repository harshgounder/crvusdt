#!/usr/bin/env python3
"""param-sweep.py — phase 3: parameter sweep on the mapped primitives.

Tranche-1 screen found no edge at DEFAULT params (honest). The zoo showed
edges live at SPECIFIC params. This sweeps grids per family, all 6 TFs.

Evaluation: signal at open of N (data up to N-1), outcome = candle N
open->close. Metrics: lift vs unconditional, directional acc, net edge
after 0.1% RT fees, n_trig (min 30).

MULTIPLE-TESTING HONESTY: ~2,500 cells at 5% false-positive rate = ~125
expected spurious hits. This sweep is a RANKING, not a verdict. Survivors
go to the combo funnel, then the 11-fold OOS gate. Nothing is called a
monster before OOS.

Usage: python3 param-sweep.py [--tfs 5m,1h] [--out results/sweep/]
"""
import gzip, csv, os, sys, re, itertools, importlib.util
import numpy as np

# load indicator-screen.py (hyphenated filename, not importable directly)
_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
sma = _scr.sma
ema = _scr.ema
rsi = _scr.rsi
macd = _scr.macd
bollinger = _scr.bollinger
zscore = _scr.zscore
atr = _scr.atr
cci = _scr.cci
stochastic = _scr.stochastic
williams_r = _scr.williams_r
obv = _scr.obv
mfi = _scr.mfi
roc = _scr.roc
momentum = _scr.momentum
adx = _scr.adx

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
OUT = "/home/liebert511/crvusdt/results/sweep"
FEE = 0.001
MIN_TRIG = 30

def evaluate(sig, o2c):
    """sig: boolean array at bar i. NO-LOOKAHEAD: signal at i-1 predicts bar i.
    The shift is enforced HERE, once, for every family."""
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

def sweep_tf(tf):
    o, h, lo, c, v = load(tf)
    o2c = (c - o) / o
    rows = []

    # RSI: n x threshold
    for n in [3, 5, 7, 9, 14, 21]:
        r = rsi(c, n)
        for hi, lo_th in [(70, 30), (80, 20), (90, 10)]:
            for name, sig in [("rsi_fade", r > hi), ("rsi_bounce", r < lo_th)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},thr={hi}/{lo_th}", e))

    # zscore: n x k
    for n in [10, 20, 50, 100]:
        z = zscore(c, n)
        for k in [1.5, 2.0, 2.5, 3.0]:
            for name, sig in [("z_high", z > k), ("z_low", z < -k)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},k={k}", e))

    # Bollinger: n x k
    for n in [10, 20, 50]:
        m, up, lo_b = bollinger(c, n, 2.0)
        for k in [1.5, 2.0, 2.5]:
            m, up, lo_b = bollinger(c, n, k)
            for name, sig in [("boll_upper", c > up), ("boll_lower", c < lo_b)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},k={k}", e))

    # CCI: n x levels
    for n in [10, 20, 50]:
        cc = cci(h, lo, c, n)
        for lvl in [100, 150, 200]:
            for name, sig in [("cci_over", cc > lvl), ("cci_under", cc < -lvl)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},lvl={lvl}", e))

    # Stochastic: n x levels
    for n in [5, 9, 14, 21]:
        st = stochastic(h, lo, c, n)
        for hi, lo_th in [(80, 20), (90, 10)]:
            for name, sig in [("stoch_over", st > hi), ("stoch_under", st < lo_th)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},thr={hi}/{lo_th}", e))

    # Williams R: n x levels
    for n in [7, 14, 21]:
        wr = williams_r(h, lo, c, n)
        for hi, lo_th in [(-20, -80), (-10, -90)]:
            for name, sig in [("wr_over", wr > hi), ("wr_under", wr < lo_th)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},thr={hi}/{lo_th}", e))

    # MACD: fast/slow/sig combos
    for fast, slow, sig_n in [(12, 26, 9), (5, 13, 4), (8, 21, 5), (3, 10, 3)]:
        line, sigline = macd(c, fast, slow, sig_n)
        up = (line > sigline) & (np.roll(line, 1) <= np.roll(sigline, 1))
        dn = (line < sigline) & (np.roll(line, 1) >= np.roll(sigline, 1))
        for name, s in [("macd_up", up), ("macd_dn", dn)]:
            e = evaluate(s, o2c)
            if e:
                rows.append((tf, name, f"f={fast},s={slow},sig={sig_n}", e))

    # SMA/EMA cross: fast/slow
    for fast, slow in [(5, 20), (10, 30), (20, 50), (50, 200)]:
        f, s = sma(c, fast), sma(c, slow)
        up = (f > s) & (np.roll(f, 1) <= np.roll(s, 1))
        dn = (f < s) & (np.roll(f, 1) >= np.roll(s, 1))
        for name, sg in [("sma_up", up), ("sma_dn", dn)]:
            e = evaluate(sg, o2c)
            if e:
                rows.append((tf, name, f"f={fast},s={slow}", e))
        f, s = ema(c, fast), ema(c, slow)
        up = (f > s) & (np.roll(f, 1) <= np.roll(s, 1))
        dn = (f < s) & (np.roll(f, 1) >= np.roll(s, 1))
        for name, sg in [("ema_up", up), ("ema_dn", dn)]:
            e = evaluate(sg, o2c)
            if e:
                rows.append((tf, name, f"f={fast},s={slow}", e))

    # ATR: n x threshold
    for n in [7, 14, 21]:
        a = atr(h, lo, c, n) / c
        for thr in [0.01, 0.02, 0.03]:
            for name, sig in [("atr_high", a > thr), ("atr_low", a < thr / 2)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},thr={thr}", e))

    # MFI: n x levels
    for n in [7, 14, 21]:
        mf = mfi(h, lo, c, v, n)
        for hi, lo_th in [(80, 20), (90, 10)]:
            for name, sig in [("mfi_over", mf > hi), ("mfi_under", mf < lo_th)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},thr={hi}/{lo_th}", e))

    # ADX: n x threshold
    for n in [14, 21]:
        a = adx(h, lo, c, n)
        for thr in [20, 25, 30]:
            for name, sig in [("adx_strong", a > thr), ("adx_weak", a < 15)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},thr={thr}", e))

    # Volume ratio: n x threshold
    for n in [10, 20, 50]:
        vs = sma(v, n)
        for mult in [1.5, 2.0, 3.0]:
            for name, sig in [("vol_exp", v > mult * vs), ("vol_cont", v < vs / mult)]:
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, f"n={n},mult={mult}", e))

    # ROC / momentum: n
    for n in [5, 10, 20]:
        for name, sig in [("roc_pos", roc(c, n) > 0), ("roc_neg", roc(c, n) < 0),
                          ("mom_pos", momentum(c, n) > 0), ("mom_neg", momentum(c, n) < 0)]:
            e = evaluate(sig, o2c)
            if e:
                rows.append((tf, name, f"n={n}", e))

    # OBV direction
    ob = obv(c, v)
    for name, sig in [("obv_up", ob > np.roll(ob, 1)), ("obv_dn", ob < np.roll(ob, 1))]:
        e = evaluate(sig, o2c)
        if e:
            rows.append((tf, name, "n=1", e))

    return rows

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tfs", default="1m,5m,15m,1h,4h,1d")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    tfs = args.tfs.split(",")

    os.makedirs(args.out, exist_ok=True)
    all_rows = []
    for tf in tfs:
        rows = sweep_tf(tf)
        all_rows.extend(rows)
        print(f"{tf}: {len(rows)} cells")
        # top 5 by |lift|
        rows.sort(key=lambda r: -abs(r[3]["lift"]))
        for tf_, name, params, e in rows[:5]:
            print(f"    {name:12s} {params:18s} n={e['n']:5d} lift={e['lift']:+.4%} "
                  f"acc={e['acc']:.1%} net={e['net']:+.4%}")

    with open(f"{args.out}/param-sweep.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["tf", "family", "params", "n_trig", "lift", "acc", "net_edge"])
        for tf_, name, params, e in all_rows:
            w.writerow([tf_, name, params, e["n"], round(e["lift"], 6),
                        round(e["acc"], 4), round(e["net"], 6)])
    print(f"\nsaved -> {args.out}/param-sweep.csv ({len(all_rows)} cells)")

    # honest multiple-testing note
    n_cells = len(all_rows)
    print(f"\nMULTIPLE-TESTING NOTE: {n_cells} cells at 5% FP rate = ~{n_cells * 0.05:.0f} "
          f"expected spurious hits. This is a RANKING, not a verdict. "
          f"Survivors go to combo funnel, then 11-fold OOS gate.")

if __name__ == "__main__":
    main()
