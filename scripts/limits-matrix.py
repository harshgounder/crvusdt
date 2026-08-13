#!/usr/bin/env python3
"""limits-matrix.py — Phase 1 engine: per-candle limits matrix, vectorized numpy.

Per candle per TF: open->high, open->low, open->close (long+short), mean1/mean2
->high/low/close, high->close, low->close, close->next-open, range, body, wick
ratios, time-of-extreme (DIRECT from 1m constituents for aggregated TFs),
tradeable fraction net of 0.1% RT fees (long-side max-win definition, matching
LIMITS-FUNCTION-FINDINGS).

Usage: python3 limits-matrix.py --tf 1m --days 1   (pilot)
       python3 limits-matrix.py --tf all --days 90 (full)

FIX 2026-08-13 (verification catch): hi_time/lo_time was a wick-ratio PROXY
(measured "close near high" not "where the extreme is"). Now measured directly
from 1m constituents: argmax/argmin of the n 1m highs/lows inside each
aggregated candle. Tradeable = long-side max win (open->high) > 0.1% RT,
matching the established LIMITS-FUNCTION-FINDINGS definition.
"""
import argparse, gzip, os
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
OUT = "/home/liebert511/crvusdt/results/limits-matrix"
os.makedirs(OUT, exist_ok=True)

FEE = 0.001  # 0.1% round-trip

def load(tf, days):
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
    if days:
        n = min(len(o), days * (1440 // {"1m":1,"5m":5,"15m":15,"1h":60,"4h":240,"1d":1440}[tf]))
        o, h, lo, c = o[-n:], h[-n:], lo[-n:], c[-n:]
    return o, h, lo, c

def extreme_time(m1_o, m1_h, m1_l, n):
    """Direct: for each aggregated candle of n 1m bars, which fraction of the
    candle holds the high and the low. Returns (hi_frac, lo_frac) arrays 0..1."""
    m = len(m1_h) // n
    H = m1_h[: m * n].reshape(m, n)
    L = m1_l[: m * n].reshape(m, n)
    hi = H.argmax(axis=1) / n
    lo = L.argmin(axis=1) / n
    return hi, lo

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tf", default="1m")
    ap.add_argument("--days", type=int, default=1)
    args = ap.parse_args()
    tfs = ["1m","5m","15m","1h","4h","1d"] if args.tf == "all" else [args.tf]

    # 1m bars needed for direct extreme measurement of aggregated TFs
    m1_o, m1_h, m1_l, m1_c = load("1m", args.days)

    for tf in tfs:
        o, h, lo, c = load(tf, args.days)
        n = len(o)
        if n < 10:
            print(f"{tf}: only {n} bars, skip"); continue
        m1 = (h + lo) / 2.0
        m2 = (o + h + lo + c) / 4.0
        nxt = np.roll(c, -1); nxt[-1] = c[-1]
        rng = h - lo
        body = np.abs(c - o)
        wick_up = h - np.maximum(o, c)
        wick_lo = np.minimum(o, c) - lo

        # direct extreme position (aggregated TFs only; 1m/1d have no constituents)
        if tf in ("5m", "15m", "1h", "4h"):
            nn = {"5m": 5, "15m": 15, "1h": 60, "4h": 240}[tf]
            hi_t, lo_t = extreme_time(m1_o, m1_h, m1_l, nn)
            # align length: aggregated bars may be fewer than m1//nn if 1m file
            # was truncated by --days; pad with nan
            if len(hi_t) < n:
                pad = n - len(hi_t)
                hi_t = np.concatenate([hi_t, np.full(pad, np.nan)])
                lo_t = np.concatenate([lo_t, np.full(pad, np.nan)])
            hi_t, lo_t = hi_t[:n], lo_t[:n]
        else:
            hi_t = lo_t = np.full(n, np.nan)

        rows = {
            "open->high": (h - o) / o,
            "open->low": (lo - o) / o,
            "open->close": (c - o) / o,
            "open->close_short": (o - c) / o,
            "mean1->high": (h - m1) / m1,
            "mean1->low": (lo - m1) / m1,
            "mean1->close": (c - m1) / m1,
            "mean2->high": (h - m2) / m2,
            "mean2->low": (lo - m2) / m2,
            "mean2->close": (c - m2) / m2,
            "high->close": (c - h) / h,
            "low->close": (c - lo) / lo,
            "close->next_open": (nxt - c) / c,
            "range": rng / o,
            "body": body / o,
            "upper_wick_ratio": wick_up / np.maximum(rng, 1e-12),
            "lower_wick_ratio": wick_lo / np.maximum(rng, 1e-12),
            "hi_time": hi_t,
            "lo_time": lo_t,
        }
        # tradeable: long-side max win (open->high) net of 0.1% RT fees
        # (established definition, LIMITS-FUNCTION-FINDINGS)
        tradable = (h - o) / o > FEE

        print(f"\n=== {tf} ({n} bars, {args.days}d) ===")
        print(f"  tradeable net 0.1% RT (long-side): {tradable.mean():.1%}")
        for k, v in rows.items():
            if k in ("hi_time", "lo_time"):
                vv = v[~np.isnan(v)]
                print(f"  {k:18s} mean={vv.mean():.4f}  median={np.median(vv):.4f}")
            else:
                print(f"  {k:18s} mean={v.mean():+.4%}  median={np.median(v):+.4%}  "
                      f"p5={np.percentile(v,5):+.4%}  p95={np.percentile(v,95):+.4%}")

        # save per-bar csv (for the screen's conditioning layer)
        with open(f"{OUT}/limits-{tf}-{args.days}d.csv", "w") as fh:
            fh.write("open->high,open->low,open->close,open->close_short,mean1->high,"
                     "mean1->low,mean1->close,mean2->high,mean2->low,mean2->close,"
                     "high->close,low->close,close->next_open,range,body,"
                     "upper_wick_ratio,lower_wick_ratio,hi_time,lo_time,tradeable\n")
            for i in range(n):
                fh.write(",".join(
                    f"{rows[k][i]:.8f}" if not np.isnan(rows[k][i]) else "nan"
                    for k in ["open->high","open->low","open->close","open->close_short",
                              "mean1->high","mean1->low","mean1->close","mean2->high",
                              "mean2->low","mean2->close","high->close","low->close",
                              "close->next_open","range","body","upper_wick_ratio",
                              "lower_wick_ratio","hi_time","lo_time"]
                ) + f",{int(tradable[i])}\n")

if __name__ == "__main__":
    main()
