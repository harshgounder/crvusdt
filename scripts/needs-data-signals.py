#!/usr/bin/env python3
"""needs-data-signals.py : Phase 2l: signals from the needs-data bucket
(funding, OI, taker ratio, long/short ratios). Wave-2 catalog sweep.

The catalog's needs-other-data entries (funding, open interest, taker
long/short, global/top long-short ratios) are now computable: the
fetch-needs-data.py pull landed 11 series in data/needs-data/.

Series (aligned to kline openTime):
  - funding-8h.csv : 400d of 8h funding rate
  - oi-1h/5m.csv : 30d open interest
  - taker-1h/5m.csv : 30d taker buy/sell ratio
  - gls-1h/5m.csv : 30d global long/short account ratio
  - tls-1h/5m.csv : 30d top trader long/short account ratio
  - tlp-1h/5m.csv : 30d top trader long/short position ratio

Signals (all fade-style, mean-reversion on a range coin):
  - funding_z_high/low: funding z-score > 2 / < -2 (crowded fade)
  - oi_z_high/low: OI z-score > 2 / < -2
  - oi_chg_high/low: OI 1h change z-score > 2 / < -2
  - taker_high/low: taker ratio > 1.5 / < 0.67 (aggressor fade)
  - gls_high/low: global long/short > 1.5 / < 0.67
  - tls_high/low: top trader account ratio > 1.5 / < 0.67
  - tlp_high/low: top trader position ratio > 1.5 / < 0.67

Evaluation: same no-lookahead evaluate() as the kline tranches.
Signal at bar i-1 (from data up to i-1), outcome = bar i's o2c.

Usage: python3 needs-data-signals.py [--tfs 5m,1h] [--out results/sweep-nd/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore

OUT = "/home/liebert511/crvusdt/results/sweep-nd"
ND = "/home/liebert511/crvusdt/data/needs-data"
FEE = 0.001
MIN_TRIG = 30

def load_nd(name):
    """Load a needs-data series into {openTime: value}."""
    d = {}
    with open(f"{ND}/{name}.csv") as fh:
        for l in fh:
            l = l.strip()
            if not l or l.startswith("openTime"):
                continue
            ts, val = l.split(",")
            d[int(ts)] = float(val)
    return d

def align(series, o, h, lo, c, v, kline_ts):
    """Align a needs-data series to kline bars by exact openTime match.
    Returns a value array (NaN where no data)."""
    out = np.full(len(c), np.nan)
    for i, ts in enumerate(kline_ts):
        if ts in series:
            out[i] = series[ts]
    return out

def ffill(x):
    """Forward-fill NaN: carry the last known value forward (step series).
    Funding/OI/ratios are step functions: the value applies until the
    next observation. Leading NaN stays NaN."""
    out = x.copy()
    last = np.nan
    for i in range(len(out)):
        if np.isnan(out[i]):
            out[i] = last
        else:
            last = out[i]
    return out

def load_with_ts(tf):
    """Load klines WITH openTime for the given tf."""
    if tf == "1h":
        f = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
    else:
        f = f"/home/liebert511/crypto-quant-lab/data/crv/klines-{tf}-90d.csv.gz"
    with gzip.open(f, "rt") as fh:
        rows = [l.strip().split(",") for l in fh if l.strip() and not l.startswith("openTime")]
    ts = np.array([int(r[0]) for r in rows])
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    return ts, o, h, lo, c, v

def evaluate(sig, o2c):
    """NO-LOOKAHEAD: signal at i-1 predicts bar i. Shift enforced once."""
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
    ap.add_argument("--tfs", default="5m,1h")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    # preload series
    series = {}
    for name in ["funding-8h", "oi-1h", "oi-5m", "taker-1h", "taker-5m",
                 "gls-1h", "gls-5m", "tls-1h", "tls-5m", "tlp-1h", "tlp-5m"]:
        series[name] = load_nd(name)
        print(f"  loaded {name}: {len(series[name])} points")

    rows = []
    for tf in args.tfs.split(","):
        ts, o, h, lo, c, v = load_with_ts(tf)
        o2c = (c - o) / o
        # pick the right series for this tf
        suf = tf
        fund = ffill(align(series["funding-8h"], o, h, lo, c, v, ts))
        oi = ffill(align(series[f"oi-{suf}"], o, h, lo, c, v, ts))
        taker = ffill(align(series[f"taker-{suf}"], o, h, lo, c, v, ts))
        gls = ffill(align(series[f"gls-{suf}"], o, h, lo, c, v, ts))
        tls = ffill(align(series[f"tls-{suf}"], o, h, lo, c, v, ts))
        tlp = ffill(align(series[f"tlp-{suf}"], o, h, lo, c, v, ts))

        # OI change (1h diff)
        oi_chg = np.full(len(c), np.nan)
        oi_chg[1:] = oi[1:] - oi[:-1]

        sigs = {
            "funding_z_high": zscore(fund, 20) > 2.0,
            "funding_z_low": zscore(fund, 20) < -2.0,
            "oi_z_high": zscore(oi, 20) > 2.0,
            "oi_z_low": zscore(oi, 20) < -2.0,
            "oi_chg_high": zscore(oi_chg, 20) > 2.0,
            "oi_chg_low": zscore(oi_chg, 20) < -2.0,
            "taker_high": taker > 1.5,
            "taker_low": taker < 0.67,
            "gls_high": gls > 1.5,
            "gls_low": gls < 0.67,
            "tls_high": tls > 1.5,
            "tls_low": tls < 0.67,
            "tlp_high": tlp > 1.5,
            "tlp_low": tlp < 0.67,
        }
        for name, sig in sigs.items():
            e = evaluate(sig, o2c)
            if e:
                rows.append((tf, name, "", e))
        print(f"  {tf}: done")

    with open(f"{args.out}/needs-data-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/needs-data-sweep.csv")

if __name__ == "__main__":
    main()
