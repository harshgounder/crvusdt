#!/usr/bin/env python3
"""combo-funnel.py — phase 4: pairs of top sweep survivors x regime x
time-of-day. Where the user's monsters live: a signal that only works in a
specific condition.

Input: results/sweep/param-sweep.csv (post-lookahead-fix, honest).
Top cells by |net_edge| with n>=30 become the candidate pool.
For each TF: pairs (AND) of candidates, conditioned on:
  - regime: range vs trend (ADX>25 = trend), vol tercile (ATR/c vs rolling)
  - time-of-day: 4 UTC buckets
Evaluation: signal at open of N (shift enforced once), outcome = candle N
open->close, net after 0.1% RT fees, min 30 triggers.

MULTIPLE-TESTING: this is a RANKING. Survivors go to the 11-fold OOS gate.
Nothing is called a monster before OOS.

Usage: python3 combo-funnel.py [--tfs 1h,5m] [--top 20] [--out results/funnel/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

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

OUT = "/home/liebert511/crvusdt/results/funnel"
FEE = 0.001
MIN_TRIG = 30

# ---- signal builders (family, params) -> boolean series at bar i ----
def build_signal(family, params, o, h, lo, c, v):
    if family == "rsi_fade":
        n, thr = params["n"], params["thr_hi"]
        return rsi(c, n) > thr
    if family == "rsi_bounce":
        n, thr = params["n"], params["thr_lo"]
        return rsi(c, n) < thr
    if family == "z_high":
        return zscore(c, params["n"]) > params["k"]
    if family == "z_low":
        return zscore(c, params["n"]) < -params["k"]
    if family == "boll_upper":
        return c > bollinger(c, params["n"], params["k"])[1]
    if family == "boll_lower":
        return c < bollinger(c, params["n"], params["k"])[2]
    if family == "cci_over":
        return cci(h, lo, c, params["n"]) > params["lvl"]
    if family == "cci_under":
        return cci(h, lo, c, params["n"]) < -params["lvl"]
    if family == "stoch_over":
        return stochastic(h, lo, c, params["n"]) > params["thr_hi"]
    if family == "stoch_under":
        return stochastic(h, lo, c, params["n"]) < params["thr_lo"]
    if family == "wr_over":
        return williams_r(h, lo, c, params["n"]) > params["thr_hi"]
    if family == "wr_under":
        return williams_r(h, lo, c, params["n"]) < params["thr_lo"]
    if family == "macd_up":
        line, sig = macd(c, params["f"], params["s"], params["sig"])
        return (line > sig) & (np.roll(line, 1) <= np.roll(sig, 1))
    if family == "macd_dn":
        line, sig = macd(c, params["f"], params["s"], params["sig"])
        return (line < sig) & (np.roll(line, 1) >= np.roll(sig, 1))
    if family == "sma_up":
        f, s = sma(c, params["f"]), sma(c, params["s"])
        return (f > s) & (np.roll(f, 1) <= np.roll(s, 1))
    if family == "sma_dn":
        f, s = sma(c, params["f"]), sma(c, params["s"])
        return (f < s) & (np.roll(f, 1) >= np.roll(s, 1))
    if family == "ema_up":
        f, s = ema(c, params["f"]), ema(c, params["s"])
        return (f > s) & (np.roll(f, 1) <= np.roll(s, 1))
    if family == "ema_dn":
        f, s = ema(c, params["f"]), ema(c, params["s"])
        return (f < s) & (np.roll(f, 1) >= np.roll(s, 1))
    if family == "atr_high":
        return atr(h, lo, c, params["n"]) / c > params["thr"]
    if family == "atr_low":
        return atr(h, lo, c, params["n"]) / c < params["thr"] / 2
    if family == "mfi_over":
        return mfi(h, lo, c, v, params["n"]) > params["thr_hi"]
    if family == "mfi_under":
        return mfi(h, lo, c, v, params["n"]) < params["thr_lo"]
    if family == "adx_strong":
        return adx(h, lo, c, params["n"]) > params["thr"]
    if family == "vol_exp":
        return v > params["mult"] * sma(v, params["n"])
    if family == "vol_cont":
        return v < sma(v, params["n"]) / params["mult"]
    if family == "roc_pos":
        return roc(c, params["n"]) > 0
    if family == "roc_neg":
        return roc(c, params["n"]) < 0
    if family == "obv_up":
        ob = obv(c, v)
        return ob > np.roll(ob, 1)
    if family == "obv_dn":
        ob = obv(c, v)
        return ob < np.roll(ob, 1)
    return None

def parse_params(pstr):
    d = {}
    for part in pstr.split(","):
        k, _, val = part.partition("=")
        if not k:
            continue
        k = k.strip()
        if "/" in val:
            hi, _, lo = val.partition("/")
            try:
                d[k + "_hi"] = float(hi)
                d[k + "_lo"] = float(lo)
            except ValueError:
                pass
            continue
        try:
            fv = float(val)
            d[k] = int(fv) if fv == int(fv) else fv
        except ValueError:
            d[k] = val.strip()
    return d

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
    ap.add_argument("--tfs", default="1h,5m")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    tfs = args.tfs.split(",")

    # load sweep, pick top cells per TF
    sweep = {}
    with open("/home/liebert511/crvusdt/results/sweep/param-sweep.csv") as f:
        r = csv.DictReader(f)
        for row in r:
            sweep.setdefault(row["tf"], []).append(row)
    pool = {}
    for tf in tfs:
        rows = [r for r in sweep.get(tf, []) if int(r["n_trig"]) >= 30]
        rows.sort(key=lambda r: -abs(float(r["net_edge"])))
        pool[tf] = rows[:args.top]
        print(f"{tf}: pool of {len(pool[tf])} (top {args.top} by |net|)")

    os.makedirs(args.out, exist_ok=True)
    all_rows = []
    for tf in tfs:
        o, h, lo, c, v = load(tf)
        o2c = (c - o) / o
        n = len(o)
        # regime: ADX trend flag + vol tercile
        a = adx(h, lo, c, 14)
        trend = a > 25
        atr_c = atr(h, lo, c, 14) / c
        vol_med = np.nanmedian(atr_c)
        hi_vol = atr_c > vol_med * 1.2
        lo_vol = atr_c < vol_med * 0.8
        # time-of-day buckets (UTC hour of bar open)
        # klines openTime is ms; hour = (openTime/3600000) % 24
        import gzip as _g
        fpath = {"1m": "klines-1m-90d.csv.gz", "5m": "klines-5m-90d.csv.gz",
                 "15m": "klines-15m-90d.csv.gz", "1h": "klines-1h-400d-ts.csv.gz",
                 "4h": "klines-4h-90d.csv.gz", "1d": "klines-1d-400d.csv.gz"}[tf]
        with _g.open(f"/home/liebert511/crypto-quant-lab/data/crv/{fpath}", "rt") as fh:
            times = [int(l.split(",")[0]) for l in fh if l.strip() and not l.startswith("openTime")]
        times = np.array(times)
        hour = (times // 3600000) % 24
        buckets = {
            "night(0-6)": (hour >= 0) & (hour < 6),
            "morning(6-12)": (hour >= 6) & (hour < 12),
            "afternoon(12-18)": (hour >= 12) & (hour < 18),
            "evening(18-24)": (hour >= 18),
        }

        # build candidate signals
        cands = []
        for row in pool[tf]:
            sig = build_signal(row["family"], parse_params(row["params"]), o, h, lo, c, v)
            if sig is not None:
                cands.append((row["family"], row["params"], sig))

        # singles conditioned on regime/time
        for fam, params, sig in cands:
            for cname, cmask in [("range", ~trend), ("trend", trend),
                                 ("hi_vol", hi_vol), ("lo_vol", lo_vol)]:
                e = evaluate(sig & cmask, o2c)
                if e:
                    all_rows.append((tf, fam, params, f"single&{cname}", e))
            for bname, bmask in buckets.items():
                e = evaluate(sig & bmask, o2c)
                if e:
                    all_rows.append((tf, fam, params, f"single&{bname}", e))

        # pairs (AND) of candidates
        for i in range(len(cands)):
            for j in range(i + 1, len(cands)):
                f1, p1, s1 = cands[i]
                f2, p2, s2 = cands[j]
                e = evaluate(s1 & s2, o2c)
                if e:
                    all_rows.append((tf, f"{f1}+{f2}", f"{p1}|{p2}", "pair", e))
                # pair x regime
                for cname, cmask in [("range", ~trend), ("trend", trend),
                                     ("hi_vol", hi_vol), ("lo_vol", lo_vol)]:
                    e = evaluate(s1 & s2 & cmask, o2c)
                    if e:
                        all_rows.append((tf, f"{f1}+{f2}", f"{p1}|{p2}", f"pair&{cname}", e))

        tf_rows = [r for r in all_rows if r[0] == tf]
        tf_rows.sort(key=lambda r: -abs(r[4]["net"]))
        print(f"\n=== {tf}: {len(tf_rows)} funnel cells, top 10 by |net| ===")
        for tf_, fam, params, cond, e in tf_rows[:10]:
            print(f"  {fam:24s} {cond:16s} n={e['n']:5d} lift={e['lift']:+.4%} "
                  f"acc={e['acc']:.1%} net={e['net']:+.4%}")

    with open(f"{args.out}/combo-funnel.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["tf", "combo", "params", "condition", "n_trig", "lift", "acc", "net_edge"])
        for tf_, fam, params, cond, e in all_rows:
            w.writerow([tf_, fam, params, cond, e["n"], round(e["lift"], 6),
                        round(e["acc"], 4), round(e["net"], 6)])
    print(f"\nsaved -> {args.out}/combo-funnel.csv ({len(all_rows)} cells)")
    print(f"\nMULTIPLE-TESTING NOTE: {len(all_rows)} cells, ~{len(all_rows)*0.05:.0f} expected "
          f"spurious at 5% FP. RANKING only. Survivors -> 11-fold OOS gate.")

if __name__ == "__main__":
    main()
