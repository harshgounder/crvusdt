#!/usr/bin/env python3
"""limits-matrix.py — Phase 1 engine: per-candle limits matrix, vectorized numpy.
Per candle per TF: open->high, open->low, open->close (long+short), mean1/mean2
->high/low/close, high->close, low->close, close->next-open, range, body, wick
ratios, time-of-extreme, tradeable fraction net of 0.1% RT fees.

Usage: python3 limits-matrix.py --tf 1m --days 1   (pilot)
       python3 limits-matrix.py --tf all --days 90 (full)
"""
import argparse, gzip, os, sys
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

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tf", default="1m")
    ap.add_argument("--days", type=int, default=1)
    args = ap.parse_args()
    tfs = ["1m","5m","15m","1h","4h","1d"] if args.tf == "all" else [args.tf]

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
        up = c >= o
        wick_up = h - np.maximum(o, c)
        wick_lo = np.minimum(o, c) - lo
        # time-of-extreme: where in the candle does high/low occur? approximate
        # via (close-open) sign + wick dominance: 0=first,1=middle,2=last
        # proxy: if close near high -> extreme late; near low -> early (for up bars)
        hi_pos = np.where(up, wick_up / np.maximum(rng, 1e-12), wick_lo / np.maximum(rng, 1e-12))
        lo_pos = np.where(up, wick_lo / np.maximum(rng, 1e-12), wick_up / np.maximum(rng, 1e-12))
        # 0..1 scale: 0 = extreme at open, 1 = extreme at close
        hi_t = 1.0 - hi_pos  # high near close -> late
        lo_t = lo_pos       # low near open -> early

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
        # tradeable fraction: |open->high| > fee OR |open->low| > fee
        tradable = (np.abs(rows["open->high"]) > FEE) | (np.abs(rows["open->low"]) > FEE)

        print(f"\n=== {tf} ({n} bars, {args.days}d) ===")
        print(f"  tradeable net 0.1% RT: {tradable.mean():.1%}")
        for k, v in rows.items():
            print(f"  {k:18s} mean={v.mean():+.4%}  median={np.median(v):+.4%}  "
                  f"p5={np.percentile(v,5):+.4%}  p95={np.percentile(v,95):+.4%}")

        # save
        with open(f"{OUT}/limits-{tf}-{args.days}d.csv", "w") as fh:
            fh.write("metric,mean,median,p5,p95,tradeable_frac\n")
            for k, v in rows.items():
                fh.write(f"{k},{v.mean():.6f},{np.median(v):.6f},"
                         f"{np.percentile(v,5):.6f},{np.percentile(v,95):.6f},{tradable.mean():.6f}\n")

if __name__ == "__main__":
    main()
