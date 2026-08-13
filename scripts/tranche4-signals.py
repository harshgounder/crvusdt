#!/usr/bin/env python3
"""tranche4-signals.py — Phase 2d: NEW primitives + signals for tranche 4
(indicators 301-400). Extends the proven pipeline.

New families mapped from catalog ranks 301-400:
  - A/D line (Accumulation/Distribution) + z-score + slope (310-324)
  - ALMA (Arnaud Legoux MA) cross + z-score (341)
  - Approximate Entropy (350) — regime signal
  - ARCH(1) vol estimate (353) — vol regime
  - ATR variants (358-400): 43 entries, same signal different smoothing.
    Collapse to representative implementations: ATR(EMA-based),
    ATR(median-based), ATR(HMA-based), ATR(log-based), ATR(robust).
  - Harmonic patterns (AB=CD, bats, 5-0): need swing detection, mapped
    as swing-retracement signals (XABCD structure approximated by
    pivot-based retracement levels).
  - Candlestick patterns (Abandoned Baby, Advance Block, etc.): mapped
    to single-bar shape signals (body/range ratios, gap direction).

Usage: python3 tranche4-signals.py [--tfs 5m,1h] [--out results/sweep-t4/]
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
zscore = _scr.zscore
atr = _scr.atr

OUT = "/home/liebert511/crvusdt/results/sweep-t4"
FEE = 0.001
MIN_TRIG = 30

# ---------- tranche-4 primitives ----------

def ad_line(c, h, lo, v):
    """Accumulation/Distribution line: cumsum of CLV * volume."""
    clv = ((c - lo) - (h - c)) / (h - lo + 1e-10)
    return np.cumsum(clv * v)

def alma(c, n=20, offset=0.85, sigma=6.0):
    """Arnaud Legoux MA: Gaussian-weighted moving average."""
    out = np.full(len(c), np.nan)
    m = int(offset * (n - 1))
    w = np.exp(-0.5 * ((np.arange(n) - m) / (sigma * n / 2)) ** 2)
    w /= w.sum()
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def approx_entropy(c, m=2, r=0.2):
    """Approximate Entropy of the close series (m=2, r=0.2*std)."""
    n = len(c)
    r = r * np.std(c)
    out = np.full(n, np.nan)
    for i in range(2 * m, n):
        win = c[i - 2 * m:i]
        # count matches for m and m+1 templates ending at i
        def matches(k):
            cnt = 0
            tpl = win[-k:]
            for j in range(len(win) - k + 1):
                if np.max(np.abs(win[j:j + k] - tpl)) <= r:
                    cnt += 1
            return cnt
        c1 = matches(m)
        c2 = matches(m + 1)
        if c1 > 0 and c2 > 0:
            out[i] = -np.log(c2 / c1)
    return out

def arch1_vol(c, n=20):
    """ARCH(1) vol estimate: rolling std of squared returns."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        out[i] = np.sqrt(np.mean(r[i - n:i] ** 2))
    return out

def atr_ema(h, lo, c, n=14):
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    out[1:] = ema(np.nan_to_num(tr), n)
    return out

def atr_median(h, lo, c, n=14):
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        out[i] = np.median(tr[i - n + 1:i + 1])
    return out

def atr_hma(h, lo, c, n=14):
    """HMA-based ATR: WMA(2*WMA(n/2) - WMA(n)) of TR."""
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    tr = np.concatenate([[0.0], tr])
    def wma(x, k):
        w = np.arange(1, k + 1)
        out = np.full(len(x), np.nan)
        for i in range(k - 1, len(x)):
            out[i] = np.dot(x[i - k + 1:i + 1], w) / w.sum()
        return out
    half = max(2, n // 2)
    w1 = wma(tr, half)
    w2 = wma(tr, n)
    raw = 2 * w1 - w2
    return wma(np.nan_to_num(raw), half)

def atr_log(h, lo, c, n=14):
    """Log-based ATR: mean of log(TR+1) style smoothing."""
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        out[i] = np.exp(np.mean(np.log(tr[i - n + 1:i + 1] + 1e-12))) - 1e-12
    return out

def atr_robust(h, lo, c, n=14):
    """Robust ATR: trimmed mean of TR (drop 10% extremes)."""
    tr = np.maximum(h[1:] - lo[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(lo[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        w = np.sort(tr[i - n + 1:i + 1])
        k = max(1, n // 10)
        out[i] = np.mean(w[k:-k]) if len(w[k:-k]) else w.mean()
    return out

def swing_retrace(o, h, lo, c, n=5):
    """Pivot-based swing retracement: distance of close from recent
    swing high/low as fraction of the swing range. Harmonic patterns
    (AB=CD, bats) reduce to retracement levels in this approximation."""
    hh = np.full(len(c), np.nan)
    ll = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        hh[i] = np.max(h[i - n:i])
        ll[i] = np.min(lo[i - n:i])
    rng = hh - ll
    with np.errstate(divide="ignore", invalid="ignore"):
        retr = (c - ll) / rng
    return retr, hh, ll

def candle_shape(o, h, lo, c):
    """Single-bar shape features: body ratio, upper/lower wick, gap."""
    rng = h - lo
    body = np.abs(c - o)
    with np.errstate(divide="ignore", invalid="ignore"):
        body_r = body / rng
        up_w = (h - np.maximum(o, c)) / rng
        dn_w = (np.minimum(o, c) - lo) / rng
    gap = np.full(len(c), np.nan)
    gap[1:] = o[1:] - c[:-1]
    return body_r, up_w, dn_w, gap

# ---------- tranche-4 signals ----------
SIGNALS_T4 = {
    # A/D family
    "ad_z_high": lambda o,h,lo,c,v: zscore(ad_line(c, h, lo, v), 20) > 2.0,
    "ad_z_low": lambda o,h,lo,c,v: zscore(ad_line(c, h, lo, v), 20) < -2.0,
    "ad_slope_pos": lambda o,h,lo,c,v: ad_line(c, h, lo, v) > sma(ad_line(c, h, lo, v), 20),
    "ad_slope_neg": lambda o,h,lo,c,v: ad_line(c, h, lo, v) < sma(ad_line(c, h, lo, v), 20),
    # ALMA
    "alma_z_high": lambda o,h,lo,c,v: zscore(c - alma(c), 20) > 2.0,
    "alma_z_low": lambda o,h,lo,c,v: zscore(c - alma(c), 20) < -2.0,
    # Approximate Entropy
    "apen_high": lambda o,h,lo,c,v: approx_entropy(c) > 0.5,
    "apen_low": lambda o,h,lo,c,v: approx_entropy(c) < 0.1,
    # ARCH vol
    "arch_vol_high": lambda o,h,lo,c,v: zscore(arch1_vol(c), 20) > 2.0,
    "arch_vol_low": lambda o,h,lo,c,v: zscore(arch1_vol(c), 20) < -2.0,
    # ATR variants (representative implementations)
    "atr_ema_high": lambda o,h,lo,c,v: zscore(atr_ema(h, lo, c), 20) > 2.0,
    "atr_ema_low": lambda o,h,lo,c,v: zscore(atr_ema(h, lo, c), 20) < -2.0,
    "atr_med_high": lambda o,h,lo,c,v: zscore(atr_median(h, lo, c), 20) > 2.0,
    "atr_med_low": lambda o,h,lo,c,v: zscore(atr_median(h, lo, c), 20) < -2.0,
    "atr_hma_high": lambda o,h,lo,c,v: zscore(atr_hma(h, lo, c), 20) > 2.0,
    "atr_hma_low": lambda o,h,lo,c,v: zscore(atr_hma(h, lo, c), 20) < -2.0,
    "atr_log_high": lambda o,h,lo,c,v: zscore(atr_log(h, lo, c), 20) > 2.0,
    "atr_log_low": lambda o,h,lo,c,v: zscore(atr_log(h, lo, c), 20) < -2.0,
    "atr_rob_high": lambda o,h,lo,c,v: zscore(atr_robust(h, lo, c), 20) > 2.0,
    "atr_rob_low": lambda o,h,lo,c,v: zscore(atr_robust(h, lo, c), 20) < -2.0,
    # Harmonic retracement (swing-based approximation)
    "harm_retr_high": lambda o,h,lo,c,v: swing_retrace(o, h, lo, c)[0] > 0.786,
    "harm_retr_low": lambda o,h,lo,c,v: swing_retrace(o, h, lo, c)[0] < 0.214,
    "harm_retr_mid": lambda o,h,lo,c,v: (swing_retrace(o, h, lo, c)[0] > 0.45) & (swing_retrace(o, h, lo, c)[0] < 0.55),
    # Candlestick shapes
    "candle_doji": lambda o,h,lo,c,v: candle_shape(o, h, lo, c)[0] < 0.1,
    "candle_marubozu_up": lambda o,h,lo,c,v: (candle_shape(o, h, lo, c)[0] > 0.9) & (c > o),
    "candle_marubozu_dn": lambda o,h,lo,c,v: (candle_shape(o, h, lo, c)[0] > 0.9) & (c < o),
    "candle_hammer": lambda o,h,lo,c,v: (candle_shape(o, h, lo, c)[2] > 0.6) & (candle_shape(o, h, lo, c)[0] < 0.3),
    "candle_shooting": lambda o,h,lo,c,v: (candle_shape(o, h, lo, c)[1] > 0.6) & (candle_shape(o, h, lo, c)[0] < 0.3),
    "candle_gap_up": lambda o,h,lo,c,v: candle_shape(o, h, lo, c)[3] > 0.0,
    "candle_gap_dn": lambda o,h,lo,c,v: candle_shape(o, h, lo, c)[3] < 0.0,
}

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

    rows = []
    for tf in args.tfs.split(","):
        o, h, lo, c, v = load(tf)
        o2c = (c - o) / o
        for name, fn in SIGNALS_T4.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche4-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche4-sweep.csv")

if __name__ == "__main__":
    main()
