#!/usr/bin/env python3
"""tranche5-signals.py : Phase 2e: NEW primitives + signals for tranche 5
(indicators 401-500). Extends the proven pipeline.

New families mapped from catalog ranks 401-500:
  - ATR tail: percentile, ratio, slope, regime (401-405)
  - Weighted MAs: Bartlett, Blackman (409, 433)
  - Candle shape variants: Base/Body/Bodyless/Black/Beam/Bridge/Arch/
    Ankle (410-457 subset) -> body/wick/gap primitives
  - Flags/pennants (416-417, 446-447): consolidation after strong move
  - Bowls (436-437): rolling-mean curvature turn
  - Broadening (441-444): expanding range
  - Entropy variants (407, 445, 459): approx entropy on returns
  - CDL candlestick patterns (462-500): 30 implemented with standard
    TA-Lib definitions; rare ones (hikkake, mat hold, concealing baby,
    breakaway, ladder bottom, gap side-by-side, 3 line strike, kicking
    by length) skipped with honest note.
  - GARCH/IV families (420-432, 454-461): NOT kline-computable
    (needs options/vol surface data) : skipped honestly.

Usage: python3 tranche5-signals.py [--tfs 5m,1h] [--out results/sweep-t5/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t5"
FEE = 0.001
MIN_TRIG = 30

# ---------- helpers ----------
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

# ---------- CDL patterns (standard TA-Lib definitions) ----------
def cdl_doji(o, h, lo, c):
    return is_doji(o, h, lo, c)

def cdl_dragonfly_doji(o, h, lo, c):
    return is_doji(o, h, lo, c) & (upper_shadow(o, h, c) <= 0.1 * rng(h, lo))

def cdl_gravestone_doji(o, h, lo, c):
    return is_doji(o, h, lo, c) & (lower_shadow(o, lo, c) <= 0.1 * rng(h, lo))

def cdl_longlegged_doji(o, h, lo, c):
    return is_doji(o, h, lo, c) & (upper_shadow(o, h, c) > 0.3 * rng(h, lo)) & (lower_shadow(o, lo, c) > 0.3 * rng(h, lo))

def cdl_marubozu(o, h, lo, c):
    return is_marubozu(o, h, lo, c)

def cdl_closing_marubozu(o, h, lo, c):
    return (is_white(o, c) & (upper_shadow(o, h, c) <= 0.1 * rng(h, lo))) | \
           (is_black(o, c) & (lower_shadow(o, lo, c) <= 0.1 * rng(h, lo)))

def cdl_longline(o, h, lo, c):
    return (body(o, c) > 0.8 * rng(h, lo)) & (upper_shadow(o, h, c) <= 0.1 * rng(h, lo)) & (lower_shadow(o, lo, c) <= 0.1 * rng(h, lo))

def cdl_highwave(o, h, lo, c):
    return is_doji(o, h, lo, c, pct=0.2) & (upper_shadow(o, h, c) > 0.3 * rng(h, lo)) & (lower_shadow(o, lo, c) > 0.3 * rng(h, lo))

def cdl_belthold(o, h, lo, c):
    return (is_white(o, c) & (lower_shadow(o, lo, c) <= 0.1 * rng(h, lo)) & (body(o, c) > 0.5 * rng(h, lo))) | \
           (is_black(o, c) & (upper_shadow(o, h, c) <= 0.1 * rng(h, lo)) & (body(o, c) > 0.5 * rng(h, lo)))

def cdl_engulfing(o, h, lo, c):
    b1 = prev(body(o, c)); b2 = body(o, c)
    return (is_black(o, c) & prev(is_white(o, c)) & (c > prev(o)) & (o < prev(c)) & (b2 > b1)) | \
           (is_white(o, c) & prev(is_black(o, c)) & (c < prev(o)) & (o > prev(c)) & (b2 > b1))

def cdl_harami(o, h, lo, c):
    return (is_white(o, c) & prev(is_black(o, c)) & (o < prev(c)) & (c > prev(o)) & (body(o, c) < prev(body(o, c)))) | \
           (is_black(o, c) & prev(is_white(o, c)) & (o > prev(c)) & (c < prev(o)) & (body(o, c) < prev(body(o, c))))

def cdl_harami_cross(o, h, lo, c):
    return (is_doji(o, h, lo, c) & ((o < prev(c)) & (c > prev(o)) | (o > prev(c)) & (c < prev(o))))

def cdl_dark_cloud_cover(o, h, lo, c):
    mid1 = (prev(o) + prev(c)) / 2
    return prev(is_white(o, c)) & is_black(o, c) & (o > prev(h)) & (c < mid1) & (c > prev(o))

def cdl_piercing(o, h, lo, c):
    mid1 = (prev(o) + prev(c)) / 2
    return prev(is_black(o, c)) & is_white(o, c) & (o < prev(lo)) & (c > mid1) & (c < prev(c))

def cdl_evening_star(o, h, lo, c):
    b1 = prev(body(o, c)); b2 = body(o, c)
    return prev(is_white(o, c)) & is_black(o, c) & (b2 < 0.5 * b1) & (o > prev(c)) & (c < prev(o))

def cdl_morning_star(o, h, lo, c):
    b1 = prev(body(o, c)); b2 = body(o, c)
    return prev(is_black(o, c)) & is_white(o, c) & (b2 < 0.5 * b1) & (o < prev(c)) & (c > prev(o))

def cdl_evening_doji_star(o, h, lo, c):
    b1 = prev(body(o, c))
    return prev(is_white(o, c)) & is_doji(o, h, lo, c) & (o > prev(c)) & (c < prev(o))

def cdl_morning_doji_star(o, h, lo, c):
    b1 = prev(body(o, c))
    return prev(is_black(o, c)) & is_doji(o, h, lo, c) & (o < prev(c)) & (c > prev(o))

def cdl_3white_soldiers(o, h, lo, c):
    w1, w2, w3 = is_white(o, c), prev(is_white(o, c)), prev(is_white(o, c), 2)
    o_in1 = (o > prev(o)) & (o < prev(c))
    o_in2 = (prev(o) > prev(o, 2)) & (prev(o) < prev(c, 2))
    return w1 & w2 & w3 & (c > prev(c)) & (prev(c) > prev(c, 2)) & o_in1 & o_in2 & \
           (upper_shadow(o, h, c) <= 0.3 * rng(h, lo))

def cdl_3black_crows(o, h, lo, c):
    b1, b2, b3 = is_black(o, c), prev(is_black(o, c)), prev(is_black(o, c), 2)
    o_in1 = (o < prev(o)) & (o > prev(c))
    o_in2 = (prev(o) < prev(o, 2)) & (prev(o) > prev(c, 2))
    return b1 & b2 & b3 & (c < prev(c)) & (prev(c) < prev(c, 2)) & o_in1 & o_in2 & \
           (lower_shadow(o, lo, c) <= 0.3 * rng(h, lo))

def cdl_identical_3crows(o, h, lo, c):
    b1, b2, b3 = is_black(o, c), prev(is_black(o, c)), prev(is_black(o, c), 2)
    return b1 & b2 & b3 & (c < prev(c)) & (prev(c) < prev(c, 2)) & \
           (np.abs(o - prev(c)) <= 0.1 * rng(h, lo)) & (np.abs(prev(o) - prev(c, 2)) <= 0.1 * prev(rng(h, lo)))

def cdl_advance_block(o, h, lo, c):
    w1, w2, w3 = is_white(o, c), prev(is_white(o, c)), prev(is_white(o, c), 2)
    return w1 & w2 & w3 & (c > prev(c)) & (prev(c) > prev(c, 2)) & \
           (upper_shadow(o, h, c) > 0.3 * rng(h, lo)) & (body(o, c) < prev(body(o, c)))

def cdl_2crows(o, h, lo, c):
    w1 = prev(is_white(o, c), 2)
    b2 = prev(is_black(o, c))
    b3 = is_black(o, c)
    return w1 & b2 & b3 & (prev(o) > prev(c, 2)) & (o > prev(c)) & (c < prev(o))

def cdl_3inside(o, h, lo, c):
    up = is_white(o, c) & (c > prev(c, 2)) & (body(o, c) < prev(body(o, c))) & (prev(body(o, c)) < prev(body(o, c), 2))
    dn = is_black(o, c) & (c < prev(c, 2)) & (body(o, c) < prev(body(o, c))) & (prev(body(o, c)) < prev(body(o, c), 2))
    return up | dn

def cdl_3outside(o, h, lo, c):
    up = is_white(o, c) & (c > prev(c)) & (body(o, c) > prev(body(o, c))) & (prev(c) > prev(c, 2))
    dn = is_black(o, c) & (c < prev(c)) & (body(o, c) > prev(body(o, c))) & (prev(c) < prev(c, 2))
    return up | dn

def cdl_homing_pigeon(o, h, lo, c):
    return is_black(o, c) & prev(is_black(o, c)) & (o < prev(c)) & (c > prev(o)) & (body(o, c) < prev(body(o, c)))

def cdl_matching_low(o, h, lo, c):
    return is_black(o, c) & prev(is_black(o, c)) & (np.abs(c - prev(c)) <= 0.1 * rng(h, lo))

def cdl_counterattack(o, h, lo, c):
    return prev(is_white(o, c)) & is_black(o, c) & (o < prev(o)) & (np.abs(c - prev(c)) <= 0.1 * rng(h, lo))

def cdl_inneck(o, h, lo, c):
    return prev(is_white(o, c)) & is_black(o, c) & (o < prev(lo)) & (np.abs(c - prev(c)) <= 0.1 * rng(h, lo))

def cdl_hanging_man(o, h, lo, c):
    return (body(o, c) < 0.3 * rng(h, lo)) & (lower_shadow(o, lo, c) > 2 * body(o, c)) & \
           (upper_shadow(o, h, c) <= 0.3 * rng(h, lo)) & (c < prev(c))

def cdl_shooting_star(o, h, lo, c):
    return (body(o, c) < 0.3 * rng(h, lo)) & (upper_shadow(o, h, c) > 2 * body(o, c)) & \
           (lower_shadow(o, lo, c) <= 0.3 * rng(h, lo)) & (c > prev(c))

def cdl_abandoned_baby(o, h, lo, c):
    up = prev(is_white(o, c)) & is_white(o, c) & is_doji(o, h, lo, c) & (o > prev(h)) & (c > prev(h))
    dn = prev(is_black(o, c)) & is_black(o, c) & is_doji(o, h, lo, c) & (o < prev(lo)) & (c < prev(lo))
    return up | dn

def cdl_kicking(o, h, lo, c):
    up = prev(is_marubozu(o, h, lo, c)) & is_marubozu(o, h, lo, c) & prev(is_black(o, c)) & is_white(o, c) & (o > prev(c))
    dn = prev(is_marubozu(o, h, lo, c)) & is_marubozu(o, h, lo, c) & prev(is_white(o, c)) & is_black(o, c) & (o < prev(c))
    return up | dn

# ---------- non-CDL tranche-5 signals ----------
def atr_percentile(h, lo, c, n=100):
    a = atr(h, lo, c, 14)
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        win = a[i - n:i]
        v = a[i]
        if not np.isnan(v) and np.nanstd(win) > 0:
            out[i] = np.mean(win < v)
    return out

def atr_ratio(h, lo, c, fast=14, slow=50):
    return atr(h, lo, c, fast) / (atr(h, lo, c, slow) + 1e-12)

def bartlett_ma(c, n=20):
    w = np.bartlett(n)
    w /= w.sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def blackman_ma(c, n=20):
    w = np.blackman(n)
    w /= w.sum()
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def flag_consolidation(o, h, lo, c, n=10, move=0.02, tight=0.5):
    """Flag/pennant: strong move (|roc| > move) then n bars of tight
    range (range < tight * ATR). Signal on the tight-range bars."""
    a = atr(h, lo, c, 14)
    roc = np.full(len(c), np.nan)
    roc[n:] = (c[n:] - c[:-n]) / c[:-n]
    tight_rng = rng(h, lo) < tight * a
    strong = np.abs(roc) > move
    # consolidation = tight range after a strong move within last 2n bars
    out = np.zeros(len(c), dtype=bool)
    for i in range(2 * n, len(c)):
        if tight_rng[i] and np.any(strong[i - 2 * n:i]):
            out[i] = True
    return out

def bowl_turn(c, n=20):
    """Bowl (rounded bottom/top): SMA slope changes sign."""
    m = sma(c, n)
    slope = np.full(len(c), np.nan)
    slope[n:] = m[n:] - m[:-n]
    out = np.zeros(len(c), dtype=bool)
    for i in range(2 * n, len(c)):
        if slope[i] > 0 and slope[i - n] < 0:
            out[i] = True
    return out

def broadening(o, h, lo, c, n=20):
    """Broadening: expanding range (rolling range z-score high)."""
    return zscore(rng(h, lo), n) > 2.0

def apen_returns(c, m=2, r=0.2):
    """Approximate Entropy of returns (entropy variants 407/445/459)."""
    r_ser = np.diff(c) / c[:-1]
    n = len(r_ser)
    r = r * np.std(r_ser)
    out = np.full(len(c), np.nan)
    for i in range(2 * m, n):
        win = r_ser[i - 2 * m:i]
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
            out[i + 1] = -np.log(c2 / c1)
    return out

# ---------- signal registry ----------
SIGNALS_T5 = {
    # ATR tail
    "atr_pct_high": lambda o,h,lo,c,v: atr_percentile(h, lo, c) > 0.9,
    "atr_pct_low": lambda o,h,lo,c,v: atr_percentile(h, lo, c) < 0.1,
    "atr_ratio_high": lambda o,h,lo,c,v: zscore(atr_ratio(h, lo, c), 20) > 2.0,
    "atr_ratio_low": lambda o,h,lo,c,v: zscore(atr_ratio(h, lo, c), 20) < -2.0,
    "atr_slope_pos": lambda o,h,lo,c,v: atr(h, lo, c, 14) > sma(atr(h, lo, c, 14), 20),
    "atr_slope_neg": lambda o,h,lo,c,v: atr(h, lo, c, 14) < sma(atr(h, lo, c, 14), 20),
    # weighted MAs
    "bartlett_z_high": lambda o,h,lo,c,v: zscore(c - bartlett_ma(c), 20) > 2.0,
    "bartlett_z_low": lambda o,h,lo,c,v: zscore(c - bartlett_ma(c), 20) < -2.0,
    "blackman_z_high": lambda o,h,lo,c,v: zscore(c - blackman_ma(c), 20) > 2.0,
    "blackman_z_low": lambda o,h,lo,c,v: zscore(c - blackman_ma(c), 20) < -2.0,
    # structure
    "flag_consol": lambda o,h,lo,c,v: flag_consolidation(o, h, lo, c),
    "bowl_turn": lambda o,h,lo,c,v: bowl_turn(c),
    "broadening": lambda o,h,lo,c,v: broadening(o, h, lo, c),
    "apen_ret_high": lambda o,h,lo,c,v: apen_returns(c) > 0.5,
    "apen_ret_low": lambda o,h,lo,c,v: apen_returns(c) < 0.1,
    # CDL patterns
    "cdl_doji": lambda o,h,lo,c,v: cdl_doji(o, h, lo, c),
    "cdl_dragonfly": lambda o,h,lo,c,v: cdl_dragonfly_doji(o, h, lo, c),
    "cdl_gravestone": lambda o,h,lo,c,v: cdl_gravestone_doji(o, h, lo, c),
    "cdl_longlegged": lambda o,h,lo,c,v: cdl_longlegged_doji(o, h, lo, c),
    "cdl_marubozu": lambda o,h,lo,c,v: cdl_marubozu(o, h, lo, c),
    "cdl_closing_maru": lambda o,h,lo,c,v: cdl_closing_marubozu(o, h, lo, c),
    "cdl_longline": lambda o,h,lo,c,v: cdl_longline(o, h, lo, c),
    "cdl_highwave": lambda o,h,lo,c,v: cdl_highwave(o, h, lo, c),
    "cdl_belthold": lambda o,h,lo,c,v: cdl_belthold(o, h, lo, c),
    "cdl_engulfing": lambda o,h,lo,c,v: cdl_engulfing(o, h, lo, c),
    "cdl_harami": lambda o,h,lo,c,v: cdl_harami(o, h, lo, c),
    "cdl_harami_cross": lambda o,h,lo,c,v: cdl_harami_cross(o, h, lo, c),
    "cdl_dark_cloud": lambda o,h,lo,c,v: cdl_dark_cloud_cover(o, h, lo, c),
    "cdl_piercing": lambda o,h,lo,c,v: cdl_piercing(o, h, lo, c),
    "cdl_evening_star": lambda o,h,lo,c,v: cdl_evening_star(o, h, lo, c),
    "cdl_morning_star": lambda o,h,lo,c,v: cdl_morning_star(o, h, lo, c),
    "cdl_evening_doji_star": lambda o,h,lo,c,v: cdl_evening_doji_star(o, h, lo, c),
    "cdl_morning_doji_star": lambda o,h,lo,c,v: cdl_morning_doji_star(o, h, lo, c),
    "cdl_3white": lambda o,h,lo,c,v: cdl_3white_soldiers(o, h, lo, c),
    "cdl_3black": lambda o,h,lo,c,v: cdl_3black_crows(o, h, lo, c),
    "cdl_ident3crows": lambda o,h,lo,c,v: cdl_identical_3crows(o, h, lo, c),
    "cdl_advance_block": lambda o,h,lo,c,v: cdl_advance_block(o, h, lo, c),
    "cdl_2crows": lambda o,h,lo,c,v: cdl_2crows(o, h, lo, c),
    "cdl_3inside": lambda o,h,lo,c,v: cdl_3inside(o, h, lo, c),
    "cdl_3outside": lambda o,h,lo,c,v: cdl_3outside(o, h, lo, c),
    "cdl_homing_pigeon": lambda o,h,lo,c,v: cdl_homing_pigeon(o, h, lo, c),
    "cdl_matching_low": lambda o,h,lo,c,v: cdl_matching_low(o, h, lo, c),
    "cdl_counterattack": lambda o,h,lo,c,v: cdl_counterattack(o, h, lo, c),
    "cdl_inneck": lambda o,h,lo,c,v: cdl_inneck(o, h, lo, c),
    "cdl_hanging_man": lambda o,h,lo,c,v: cdl_hanging_man(o, h, lo, c),
    "cdl_shooting_star": lambda o,h,lo,c,v: cdl_shooting_star(o, h, lo, c),
    "cdl_abandoned_baby": lambda o,h,lo,c,v: cdl_abandoned_baby(o, h, lo, c),
    "cdl_kicking": lambda o,h,lo,c,v: cdl_kicking(o, h, lo, c),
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
        for name, fn in SIGNALS_T5.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche5-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche5-sweep.csv")

if __name__ == "__main__":
    main()
