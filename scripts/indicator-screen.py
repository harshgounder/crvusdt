#!/usr/bin/env python3
"""indicator-screen.py — tranche-1 screen: first 100 of top-1000 indicators
x timeframes, signal at open of candle N (data up to N-1), outcome = candle
N's limits. No lookahead. Frozen params.

Evaluation per (indicator, tf):
  - signal series computed on data up to N-1 (shifted by 1 bar)
  - outcome: open->high, open->low, open->close (long), open->close (short)
  - metrics: conditional mean vs unconditional baseline (lift), directional
    accuracy (sign(signal) == sign(open->close)), tradeable fraction,
    edge per trade net of 0.1% RT fees
  - binary signals: RSI>70 (fade), RSI<30 (bounce), zscore>2, etc.

Indicator library: core computable primitives with parameter grids. Names
from the catalog map onto primitives; unmapped names are flagged.

Usage: python3 indicator-screen.py [--tfs 5m,1h] [--limit 100] [--out results/screen/]
"""
import gzip, csv, os, sys, math
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
OUT = "/home/liebert511/crvusdt/results/screen"
TOP1000 = "/home/liebert511/crvusdt/results/catalog-top1000.csv"
FEE = 0.001

def load(tf):
    if tf == "1d":
        f = f"{DATA}/klines-1d-400d.csv.gz"
    elif tf == "4h":
        f = f"{DATA}/klines-4h-90d.csv.gz"
    elif tf == "1h":
        f = f"{DATA}/klines-1h-400d-ts.csv.gz"
    else:
        f = f"{DATA}/klines-{tf}-90d.csv.gz"
    with gzip.open(f, "rt") as fh:
        rows = [l.strip().split(",") for l in fh if l.strip() and not l.startswith("openTime")]
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    return o, h, lo, c, v

# ---------- indicator primitives (vectorized, no lookahead) ----------
def sma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) >= n:
        xf = np.nan_to_num(x)
        cs = np.cumsum(np.insert(xf, 0, 0.0))
        out[n-1:] = (cs[n:] - cs[:-n]) / n
        # NaN-aware: windows containing NaN stay NaN (prevents cumsum
        # NaN propagation poisoning the whole series)
        bad = np.convolve(np.isnan(x).astype(int), np.ones(n, dtype=int), mode="valid") > 0
        out[n-1:][bad] = np.nan
    return out

def ema(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < 2:
        return out
    a = 2.0 / (n + 1)
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i-1]
    return out

def rsi(c, n=14):
    out = np.full(len(c), np.nan)
    if len(c) <= n:
        return out
    d = np.diff(c)
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    au = sma(up, n)
    ad = sma(dn, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = au / ad
        r = 100 - 100 / (1 + rs)
    out[n:] = r[n-1:]
    return out

def macd(c, fast=12, slow=26, sig=9):
    ef = ema(c, fast)
    es = ema(c, slow)
    line = ef - es
    sigline = ema(np.nan_to_num(line), sig)
    return line, sigline

def bollinger(c, n=20, k=2.0):
    m = sma(c, n)
    sd = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        sd[i] = np.std(c[i-n+1:i+1])
    up = m + k * sd
    lo = m - k * sd
    return m, up, lo

def zscore(c, n=20):
    m = sma(c, n)
    sd = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        sd[i] = np.std(c[i-n+1:i+1])
    with np.errstate(divide="ignore", invalid="ignore"):
        return (c - m) / sd

def atr(h, lo, c, n=14):
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    out[1:] = sma(tr, n)
    return out

def cci(h, lo, c, n=20):
    tp = (h + lo + c) / 3
    m = sma(tp, n)
    md = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        md[i] = np.mean(np.abs(tp[i-n+1:i+1] - m[i]))
    with np.errstate(divide="ignore", invalid="ignore"):
        return (tp - m) / (0.015 * md)

def stochastic(h, lo, c, n=14):
    ll = np.full(len(c), np.nan)
    hh = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        ll[i] = np.min(lo[i-n+1:i+1])
        hh[i] = np.max(h[i-n+1:i+1])
    with np.errstate(divide="ignore", invalid="ignore"):
        return 100 * (c - ll) / (hh - ll)

def williams_r(h, lo, c, n=14):
    ll = np.full(len(c), np.nan)
    hh = np.full(len(c), np.nan)
    for i in range(n-1, len(c)):
        ll[i] = np.min(lo[i-n+1:i+1])
        hh[i] = np.max(h[i-n+1:i+1])
    with np.errstate(divide="ignore", invalid="ignore"):
        return -100 * (hh - c) / (hh - ll)

def obv(c, v):
    out = np.zeros(len(c))
    for i in range(1, len(c)):
        if c[i] > c[i-1]:
            out[i] = out[i-1] + v[i]
        elif c[i] < c[i-1]:
            out[i] = out[i-1] - v[i]
        else:
            out[i] = out[i-1]
    return out

def mfi(h, lo, c, v, n=14):
    tp = (h + lo + c) / 3
    mf = tp * v
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        pos = neg = 0.0
        for j in range(i-n+1, i+1):
            if tp[j] > tp[j-1]:
                pos += mf[j]
            elif tp[j] < tp[j-1]:
                neg += mf[j]
        if neg > 0:
            out[i] = 100 - 100 / (1 + pos / neg)
    return out

def roc(c, n=10):
    out = np.full(len(c), np.nan)
    out[n:] = (c[n:] - c[:-n]) / c[:-n]
    return out

def momentum(c, n=10):
    out = np.full(len(c), np.nan)
    out[n:] = c[n:] - c[:-n]
    return out

def adx(h, lo, c, n=14):
    out = np.full(len(c), np.nan)
    if len(c) <= n * 2:
        return out
    up = h[1:] - h[:-1]
    dn = lo[:-1] - lo[1:]
    plus = np.where((up > dn) & (up > 0), up, 0.0)
    minus = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    atr_s = sma(tr, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        pdi = 100 * sma(plus, n) / atr_s
        mdi = 100 * sma(minus, n) / atr_s
        dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
    out[n+1:] = sma(np.nan_to_num(dx), n)[n:]
    return out

def macd_cross_up(c):
    line, sig = macd(c)
    prev_l, prev_s = np.roll(line, 1), np.roll(sig, 1)
    return (line > sig) & (prev_l <= prev_s)

def macd_cross_down(c):
    line, sig = macd(c)
    prev_l, prev_s = np.roll(line, 1), np.roll(sig, 1)
    return (line < sig) & (prev_l >= prev_s)

def sma_cross_up(c, fast=20, slow=50):
    f, s = sma(c, fast), sma(c, slow)
    return (f > s) & (np.roll(f, 1) <= np.roll(s, 1))

def sma_cross_down(c, fast=20, slow=50):
    f, s = sma(c, fast), sma(c, slow)
    return (f < s) & (np.roll(f, 1) >= np.roll(s, 1))

def ema_cross_up(c, fast=12, slow=26):
    f, s = ema(c, fast), ema(c, slow)
    return (f > s) & (np.roll(f, 1) <= np.roll(s, 1))

def ema_cross_down(c, fast=12, slow=26):
    f, s = ema(c, fast), ema(c, slow)
    return (f < s) & (np.roll(f, 1) >= np.roll(s, 1))

# ---------- signal registry: name -> (fn, params) ----------
SIGNALS = {
    "rsi_fade_70": lambda o,h,lo,c,v: rsi(c, 14) > 70,
    "rsi_bounce_30": lambda o,h,lo,c,v: rsi(c, 14) < 30,
    "rsi_fade_80": lambda o,h,lo,c,v: rsi(c, 14) > 80,
    "rsi_bounce_20": lambda o,h,lo,c,v: rsi(c, 14) < 20,
    "zscore_high_2": lambda o,h,lo,c,v: zscore(c, 20) > 2.0,
    "zscore_low_2": lambda o,h,lo,c,v: zscore(c, 20) < -2.0,
    "zscore_high_1.5": lambda o,h,lo,c,v: zscore(c, 20) > 1.5,
    "zscore_low_1.5": lambda o,h,lo,c,v: zscore(c, 20) < -1.5,
    "boll_upper": lambda o,h,lo,c,v: c > bollinger(c, 20, 2.0)[1],
    "boll_lower": lambda o,h,lo,c,v: c < bollinger(c, 20, 2.0)[2],
    "boll_squeeze": lambda o,h,lo,c,v: (bollinger(c, 20, 2.0)[1] - bollinger(c, 20, 2.0)[2]) / c < 0.01,
    "cci_over_100": lambda o,h,lo,c,v: cci(h, lo, c, 20) > 100,
    "cci_under_-100": lambda o,h,lo,c,v: cci(h, lo, c, 20) < -100,
    "stoch_over_80": lambda o,h,lo,c,v: stochastic(h, lo, c, 14) > 80,
    "stoch_under_20": lambda o,h,lo,c,v: stochastic(h, lo, c, 14) < 20,
    "wr_over_-20": lambda o,h,lo,c,v: williams_r(h, lo, c, 14) > -20,
    "wr_under_-80": lambda o,h,lo,c,v: williams_r(h, lo, c, 14) < -80,
    "macd_cross_up": lambda o,h,lo,c,v: macd_cross_up(c),
    "macd_cross_down": lambda o,h,lo,c,v: macd_cross_down(c),
    "roc_pos": lambda o,h,lo,c,v: roc(c, 10) > 0,
    "roc_neg": lambda o,h,lo,c,v: roc(c, 10) < 0,
    "mom_pos": lambda o,h,lo,c,v: momentum(c, 10) > 0,
    "mom_neg": lambda o,h,lo,c,v: momentum(c, 10) < 0,
    "sma_cross_up": lambda o,h,lo,c,v: sma_cross_up(c),
    "sma_cross_down": lambda o,h,lo,c,v: sma_cross_down(c),
    "ema_cross_up": lambda o,h,lo,c,v: ema_cross_up(c),
    "ema_cross_down": lambda o,h,lo,c,v: ema_cross_down(c),
    "atr_high": lambda o,h,lo,c,v: atr(h, lo, c, 14) / c > 0.02,
    "atr_low": lambda o,h,lo,c,v: atr(h, lo, c, 14) / c < 0.005,
    "obv_up": lambda o,h,lo,c,v: obv(c, v) > np.roll(obv(c, v), 1),
    "mfi_over_80": lambda o,h,lo,c,v: mfi(h, lo, c, v, 14) > 80,
    "mfi_under_20": lambda o,h,lo,c,v: mfi(h, lo, c, v, 14) < 20,
    "adx_strong": lambda o,h,lo,c,v: adx(h, lo, c, 14) > 25,
    "adx_weak": lambda o,h,lo,c,v: adx(h, lo, c, 14) < 15,
    "vol_expansion": lambda o,h,lo,c,v: v > 1.5 * sma(v, 20),
    "vol_contraction": lambda o,h,lo,c,v: v < 0.5 * sma(v, 20),
    "green_bar": lambda o,h,lo,c,v: c > o,
    "red_bar": lambda o,h,lo,c,v: c < o,
    "long_wick": lambda o,h,lo,c,v: (h - np.maximum(o, c)) / (h - lo + 1e-12) > 0.5,
    "lower_wick": lambda o,h,lo,c,v: (np.minimum(o, c) - lo) / (h - lo + 1e-12) > 0.5,
    "doji": lambda o,h,lo,c,v: np.abs(c - o) / (h - lo + 1e-12) < 0.1,
    "gap_up": lambda o,h,lo,c,v: o > np.roll(c, 1) * 1.001,
    "gap_down": lambda o,h,lo,c,v: o < np.roll(c, 1) * 0.999,
}

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tfs", default="5m,1h")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    tfs = args.tfs.split(",")

    # load top-1000 names
    names = []
    with open(TOP1000) as f:
        r = csv.DictReader(f)
        for row in r:
            names.append(row["name"])
    tranche = names[:args.limit]
    print(f"tranche: {len(tranche)} indicators (of {len(names)} top-1000)")

    # map catalog names to signal primitives (word-boundary match, honest)
    import re
    mapped = {}
    for name in tranche:
        nl = name.lower()
        hits = []
        for s in SIGNALS:
            token = s.split("_")[0]
            if re.search(rf"\b{token}\b", nl):
                hits.append(s)
        mapped[name] = hits
    n_mapped = sum(1 for v in mapped.values() if v)
    print(f"mapped to primitives: {n_mapped}/{len(tranche)} (rest flagged not-implemented)")

    os.makedirs(args.out, exist_ok=True)
    all_rows = []
    for tf in tfs:
        o, h, lo, c, v = load(tf)
        n = len(o)
        print(f"\n=== {tf} ({n} bars) ===")
        # outcomes (candle N)
        o2h = (h - o) / o
        o2l = (lo - o) / o
        o2c = (c - o) / o
        for name in tranche:
            for sig in mapped.get(name, []):
                fn = SIGNALS[sig]
                try:
                    s = fn(o, h, lo, c, v)
                except Exception as e:
                    print(f"  ERR {name} {sig}: {e}")
                    continue
                # signal at N-1 (no lookahead)
                s_prev = np.roll(s, 1)
                s_prev[0] = False
                mask = s_prev & ~np.isnan(o2c)
                n_trig = int(mask.sum())
                if n_trig < 30:
                    continue
                cond = o2c[mask]
                base = o2c[~np.isnan(o2c)]
                lift = cond.mean() - base.mean()
                acc = float((cond > 0).mean())
                # net edge: long if signal, short if not (directional)
                net = (cond - FEE).mean() if (cond.mean() > 0) else (-cond - FEE).mean()
                all_rows.append({
                    "tf": tf, "indicator": name, "signal": sig,
                    "n_trig": n_trig, "cond_mean": round(cond.mean(), 6),
                    "base_mean": round(base.mean(), 6), "lift": round(lift, 6),
                    "acc": round(acc, 4), "net_edge": round(net, 6),
                })
        # top cells this tf
        tf_rows = [r for r in all_rows if r["tf"] == tf]
        tf_rows.sort(key=lambda r: -abs(r["lift"]))
        print(f"  cells: {len(tf_rows)}")
        for r in tf_rows[:8]:
            print(f"    {r['indicator'][:40]:40s} {r['signal']:18s} n={r['n_trig']:5d} "
                  f"lift={r['lift']:+.4%} acc={r['acc']:.1%} net={r['net_edge']:+.4%}")

    with open(f"{args.out}/screen-tranche1.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=["tf", "indicator", "signal", "n_trig",
                                          "cond_mean", "base_mean", "lift", "acc", "net_edge"])
        w.writeheader()
        for r in all_rows:
            w.writerow(r)
    print(f"\nsaved -> {args.out}/screen-tranche1.csv ({len(all_rows)} cells)")

if __name__ == "__main__":
    main()
