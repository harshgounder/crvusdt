#!/usr/bin/env python3
"""tranche6-signals.py : Phase 2f: NEW primitives + signals for tranche 6
(indicators 501-600). Extends the proven pipeline.

New families mapped from catalog ranks 501-600:
  - CDL tail (501-519): 15 new patterns (onneck, rickshaw, rise/fall 3
    methods, separating lines, short line, spinning top, stalled, stick
    sandwich, takuri, tasuki gap, thrusting, tristar, unique 3 river,
    upside gap 2 crows, xside gap 3 methods). Patterns already swept
    in tranche 5 (morning star, piercing, shooting star, counterattack)
    are NOT duplicated.
  - Chaikin Money Flow (526, 560-577): CMF(20) over/under thresholds
  - Chaikin Oscillator (527-548): EMA(3)-EMA(10) of ADL, z-score
  - Chandelier (549-550): close vs chandelier exit (ATR-based)
  - Channels (551-553): linear-regression slope of highs/lows
  - Close-to-close realized vol (557): rolling std of returns
  - Cosine-weighted MA (599)
  - Conditional mean (585): rolling mean of returns, regime signal
  - Skipped honestly: IV/GARCH/vol-surface families (521-525, 554-556,
    578-598 subset) need options data, not kline-computable.

Usage: python3 tranche6-signals.py [--tfs 5m,1h] [--out results/sweep-t6/]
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
zscore = _scr.zscore
atr = _scr.atr

OUT = "/home/liebert511/crvusdt/results/sweep-t6"
FEE = 0.001
MIN_TRIG = 30

# ---------- helpers (same as tranche 5) ----------
def body(o, c):
    return np.abs(c - o)

def rng(h, lo):
    return h - lo

def is_white(o, c):
    return c > o

def is_black(o, c):
    return c < o

def is_doji(o, h, lo, c, pct=0.1):
    return body(o, c) <= pct * rng(h, lo)

def upper_shadow(o, h, c):
    return h - np.maximum(o, c)

def lower_shadow(o, lo, c):
    return np.minimum(o, c) - lo

def is_marubozu(o, h, lo, c, pct=0.1):
    return (upper_shadow(o, h, c) <= pct * rng(h, lo)) & (lower_shadow(o, lo, c) <= pct * rng(h, lo))

def prev(x, n=1):
    out = np.full(len(x), np.nan, dtype=x.dtype)
    out[n:] = x[:-n]
    return out

# ---------- CDL tail (new patterns) ----------
def cdl_onneck(o, h, lo, c):
    return prev(is_white(o, c)) & is_black(o, c) & (o < prev(lo)) & \
           (np.abs(c - prev(c)) <= 0.1 * rng(h, lo)) & (c > prev(c))

def cdl_rickshaw(o, h, lo, c):
    return is_doji(o, h, lo, c) & (upper_shadow(o, h, c) > 0.3 * rng(h, lo)) & \
           (lower_shadow(o, lo, c) > 0.3 * rng(h, lo))

def cdl_risefall3(o, h, lo, c):
    # Rising 3: white, 3 small blacks inside, white closes above
    w1 = prev(is_white(o, c), 3)
    w2 = is_white(o, c)
    inside = prev(is_black(o, c), 2) & prev(is_black(o, c)) & is_black(o, c)
    in_range = (prev(o, 2) < prev(c, 3)) & (prev(c, 2) > prev(o, 3)) & \
               (prev(o) < prev(c, 3)) & (prev(c) > prev(o, 3)) & \
               (o < prev(c, 3)) & (c > prev(o, 3))
    return w1 & w2 & inside & in_range & (c > prev(c, 3))

def cdl_separating(o, h, lo, c):
    up = prev(is_white(o, c)) & is_white(o, c) & (np.abs(o - prev(o)) <= 0.1 * rng(h, lo)) & (c > prev(c))
    dn = prev(is_black(o, c)) & is_black(o, c) & (np.abs(o - prev(o)) <= 0.1 * rng(h, lo)) & (c < prev(c))
    return up | dn

def cdl_shortline(o, h, lo, c):
    return (body(o, c) < 0.3 * rng(h, lo)) & (upper_shadow(o, h, c) <= 0.3 * rng(h, lo)) & \
           (lower_shadow(o, lo, c) <= 0.3 * rng(h, lo))

def cdl_spinning_top(o, h, lo, c):
    return (body(o, c) < 0.3 * rng(h, lo)) & (upper_shadow(o, h, c) > 0.3 * rng(h, lo)) & \
           (lower_shadow(o, lo, c) > 0.3 * rng(h, lo))

def cdl_stalled(o, h, lo, c):
    w1 = prev(is_white(o, c), 2)
    w2 = prev(is_white(o, c))
    w3 = is_white(o, c)
    return w1 & w2 & w3 & (c > prev(c)) & (prev(c) > prev(c, 2)) & \
           (body(o, c) < prev(body(o, c))) & (upper_shadow(o, h, c) > 0.3 * rng(h, lo))

def cdl_sticksandwich(o, h, lo, c):
    b1 = prev(is_black(o, c), 2)
    w2 = prev(is_white(o, c))
    b3 = is_black(o, c)
    return b1 & w2 & b3 & (np.abs(c - prev(c, 2)) <= 0.1 * rng(h, lo)) & (c < prev(o))

def cdl_takuri(o, h, lo, c):
    return is_doji(o, h, lo, c) & (lower_shadow(o, lo, c) > 3 * body(o, c)) & \
           (upper_shadow(o, h, c) <= 0.1 * rng(h, lo))

def cdl_tasuki_gap(o, h, lo, c):
    up = prev(is_white(o, c)) & is_black(o, c) & (o < prev(c)) & (o > prev(o)) & (c < prev(c)) & (c > prev(o))
    dn = prev(is_black(o, c)) & is_white(o, c) & (o > prev(c)) & (o < prev(o)) & (c > prev(c)) & (c < prev(o))
    return up | dn

def cdl_thrusting(o, h, lo, c):
    mid1 = (prev(o) + prev(c)) / 2
    return prev(is_black(o, c)) & is_white(o, c) & (o < prev(lo)) & (c > mid1) & (c < prev(c))

def cdl_tristar(o, h, lo, c):
    return is_doji(o, h, lo, c) & prev(is_doji(o, h, lo, c)) & prev(is_doji(o, h, lo, c), 2)

def cdl_unique3river(o, h, lo, c):
    b1 = prev(is_black(o, c), 2)
    b2 = prev(is_black(o, c))
    w3 = is_white(o, c)
    return b1 & b2 & w3 & (prev(c) < prev(c, 2)) & (o < prev(lo)) & (c > prev(c)) & \
           (c < prev(o)) & (lower_shadow(o, lo, c) > 0.3 * rng(h, lo))

def cdl_upsidegap2crows(o, h, lo, c):
    w1 = prev(is_white(o, c), 2)
    b2 = prev(is_black(o, c))
    b3 = is_black(o, c)
    return w1 & b2 & b3 & (prev(o) > prev(c, 2)) & (o > prev(c)) & (c < prev(o)) & (c > prev(c))

def cdl_xsidegap3(o, h, lo, c):
    up = prev(is_white(o, c), 2) & prev(is_white(o, c)) & is_white(o, c) & \
         (prev(o) > prev(c, 2)) & (o > prev(c)) & (c > prev(c))
    dn = prev(is_black(o, c), 2) & prev(is_black(o, c)) & is_black(o, c) & \
         (prev(o) < prev(c, 2)) & (o < prev(c)) & (c < prev(c))
    return up | dn

# ---------- non-CDL tranche-6 signals ----------
def cmf(h, lo, c, v, n=20):
    """Chaikin Money Flow: sum(CLV*V) / sum(V) over n bars."""
    clv = ((c - lo) - (h - c)) / (h - lo + 1e-10)
    mf = clv * v
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        vs = v[i - n + 1:i + 1].sum()
        if vs > 0:
            out[i] = mf[i - n + 1:i + 1].sum() / vs
    return out

def chaikin_osc(c, h, lo, v, fast=3, slow=10):
    """Chaikin Oscillator: EMA(fast) - EMA(slow) of ADL."""
    clv = ((c - lo) - (h - c)) / (h - lo + 1e-10)
    adl = np.cumsum(clv * v)
    return ema(adl, fast) - ema(adl, slow)

def chandelier_exit(h, lo, c, n=22, k=3.0):
    """Chandelier exit: highest high - k*ATR (long), lowest low + k*ATR (short)."""
    a = atr(h, lo, c, 14)
    hh = np.full(len(c), np.nan)
    ll = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        hh[i] = np.max(h[i - n + 1:i + 1])
        ll[i] = np.min(lo[i - n + 1:i + 1])
    return hh - k * a, ll + k * a

def channel_slope(h, lo, n=20):
    """Linear-regression slope of highs (rising) and lows (falling)."""
    x = np.arange(n)
    xm = x.mean()
    den = ((x - xm) ** 2).sum()
    hs = np.full(len(h), np.nan)
    ls = np.full(len(h), np.nan)
    for i in range(n - 1, len(h)):
        hs[i] = ((x - xm) * (h[i - n + 1:i + 1] - h[i - n + 1:i + 1].mean())).sum() / den
        ls[i] = ((x - xm) * (lo[i - n + 1:i + 1] - lo[i - n + 1:i + 1].mean())).sum() / den
    return hs, ls

def realized_vol(c, n=20):
    """Close-to-close realized vol: rolling std of returns."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        out[i] = np.std(r[i - n:i])
    return out

def cosine_ma(c, n=20):
    w = 0.5 * (1 + np.cos(np.linspace(-np.pi, np.pi, n)))
    w /= w.sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def cond_mean(c, n=20):
    """Conditional mean: rolling mean of returns (regime signal)."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        out[i] = np.mean(r[i - n:i])
    return out

# ---------- signal registry ----------
SIGNALS_T6 = {
    # CDL tail
    "cdl_onneck": lambda o,h,lo,c,v: cdl_onneck(o, h, lo, c),
    "cdl_rickshaw": lambda o,h,lo,c,v: cdl_rickshaw(o, h, lo, c),
    "cdl_risefall3": lambda o,h,lo,c,v: cdl_risefall3(o, h, lo, c),
    "cdl_separating": lambda o,h,lo,c,v: cdl_separating(o, h, lo, c),
    "cdl_shortline": lambda o,h,lo,c,v: cdl_shortline(o, h, lo, c),
    "cdl_spinning_top": lambda o,h,lo,c,v: cdl_spinning_top(o, h, lo, c),
    "cdl_stalled": lambda o,h,lo,c,v: cdl_stalled(o, h, lo, c),
    "cdl_sticksandwich": lambda o,h,lo,c,v: cdl_sticksandwich(o, h, lo, c),
    "cdl_takuri": lambda o,h,lo,c,v: cdl_takuri(o, h, lo, c),
    "cdl_tasuki_gap": lambda o,h,lo,c,v: cdl_tasuki_gap(o, h, lo, c),
    "cdl_thrusting": lambda o,h,lo,c,v: cdl_thrusting(o, h, lo, c),
    "cdl_tristar": lambda o,h,lo,c,v: cdl_tristar(o, h, lo, c),
    "cdl_unique3river": lambda o,h,lo,c,v: cdl_unique3river(o, h, lo, c),
    "cdl_upsidegap2crows": lambda o,h,lo,c,v: cdl_upsidegap2crows(o, h, lo, c),
    "cdl_xsidegap3": lambda o,h,lo,c,v: cdl_xsidegap3(o, h, lo, c),
    # Chaikin
    "cmf_over_0.1": lambda o,h,lo,c,v: cmf(h, lo, c, v) > 0.1,
    "cmf_under_-0.1": lambda o,h,lo,c,v: cmf(h, lo, c, v) < -0.1,
    "cmf_over_0.2": lambda o,h,lo,c,v: cmf(h, lo, c, v) > 0.2,
    "cmf_under_-0.2": lambda o,h,lo,c,v: cmf(h, lo, c, v) < -0.2,
    "chaikin_z_high": lambda o,h,lo,c,v: zscore(chaikin_osc(c, h, lo, v), 20) > 2.0,
    "chaikin_z_low": lambda o,h,lo,c,v: zscore(chaikin_osc(c, h, lo, v), 20) < -2.0,
    "chaikin_pos": lambda o,h,lo,c,v: chaikin_osc(c, h, lo, v) > 0,
    "chaikin_neg": lambda o,h,lo,c,v: chaikin_osc(c, h, lo, v) < 0,
    # Chandelier
    "chandelier_break_up": lambda o,h,lo,c,v: c > chandelier_exit(h, lo, c)[0],
    "chandelier_break_dn": lambda o,h,lo,c,v: c < chandelier_exit(h, lo, c)[1],
    # Channels
    "chan_rising": lambda o,h,lo,c,v: channel_slope(h, lo)[0] > 0,
    "chan_falling": lambda o,h,lo,c,v: channel_slope(h, lo)[1] < 0,
    "chan_flat": lambda o,h,lo,c,v: (np.abs(channel_slope(h, lo)[0]) < 1e-6) & (np.abs(channel_slope(h, lo)[1]) < 1e-6),
    # Realized vol
    "rv_high": lambda o,h,lo,c,v: zscore(realized_vol(c), 20) > 2.0,
    "rv_low": lambda o,h,lo,c,v: zscore(realized_vol(c), 20) < -2.0,
    # Cosine MA
    "cosine_z_high": lambda o,h,lo,c,v: zscore(c - cosine_ma(c), 20) > 2.0,
    "cosine_z_low": lambda o,h,lo,c,v: zscore(c - cosine_ma(c), 20) < -2.0,
    # Conditional mean
    "cond_mean_pos": lambda o,h,lo,c,v: cond_mean(c) > 0,
    "cond_mean_neg": lambda o,h,lo,c,v: cond_mean(c) < 0,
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
        for name, fn in SIGNALS_T6.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche6-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche6-sweep.csv")

if __name__ == "__main__":
    main()
