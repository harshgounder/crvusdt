#!/usr/bin/env python3
"""tranche29-signals.py : single-candle shape patterns mean sweep for
tranche 29 (catalog needs-other-data entries 4001-4100).

Families: Doji, Marubozu, Hammer, Belt Hold, Spinning Top / Inside /
Outside, Body/Shadow geometry, Gap / Range / Window. Each is a
single-candle shape condition on body/shadow/range geometry, computed
vectorized and returned as a boolean signal. Signal at bar i-1 predicts
bar i, no lookahead, via the shared evaluate().

Helpers, evaluate(), FEE/MIN_TRIG/W are imported from tranche28-signals.py
to keep one source of truth.

Usage: python3 tranche29-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t29/]
"""
import os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "tranche28_signals", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tranche28-signals.py"))
t28 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t28)

_roll_mean = t28._roll_mean
evaluate = t28.evaluate
FEE = t28.FEE
MIN_TRIG = t28.MIN_TRIG
W = t28.W
load = t28.load
zscore = t28.zscore

import gzip, csv

OUT = "/tmp/sweep-t29"
SIGNALS = {}

# ---------- candle geometry ----------
def _geom(o, h, lo, c):
    body = np.abs(c - o)
    rng = h - lo
    upper = h - np.maximum(o, c)
    lower = np.minimum(o, c) - lo
    return body, rng, upper, lower

def _prev(x):
    p = np.roll(x, 1)
    p[0] = np.nan
    return p

def _le(a, b):
    return a <= b

# ---------- registration ----------
def _reg(name, fn):
    SIGNALS[name] = fn

# ================= Doji family (6) =================
def _doji(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return _le(body, 0.1 * rng)

def _doji_ll(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return _le(body, 0.1 * rng) & (upper >= 0.3 * rng) & (lower >= 0.3 * rng)

def _doji_dfly(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return _le(body, 0.1 * rng) & (lower >= 0.3 * rng) & (upper < 0.1 * rng)

def _doji_gstone(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return _le(body, 0.1 * rng) & (upper >= 0.3 * rng) & (lower < 0.1 * rng)

def _doji_4price(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return rng == 0

def _doji_star(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    return _le(body, 0.1 * rng) & (pbody >= prng)

_doji_prims = [
    ("doji", _doji), ("doji_ll", _doji_ll), ("doji_dfly", _doji_dfly),
    ("doji_gstone", _doji_gstone), ("doji_4price", _doji_4price),
    ("doji_star", _doji_star),
]

# ================= Marubozu family (4) =================
def _marubozu(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return body >= 0.9 * rng

def _marubozu_open(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (body >= 0.9 * rng) & ((o == lo) | (o == h))

def _marubozu_close(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (body >= 0.9 * rng) & ((c == h) | (c == lo))

def _marubozu_white(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (body >= 0.9 * rng) & (c > o)

_marubozu_prims = [
    ("marubozu", _marubozu), ("marubozu_open", _marubozu_open),
    ("marubozu_close", _marubozu_close), ("marubozu_white", _marubozu_white),
]

# ================= Hammer family (4) =================
def _hammer(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (lower >= 2 * body) & (upper <= 0.1 * rng)

def _hammer_inv(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (upper >= 2 * body) & (lower <= 0.1 * rng)

def _shooting_star(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (upper >= 2 * body) & (lower <= 0.1 * rng) & (body <= 0.1 * rng)

def _high_wave(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (upper >= 0.3 * rng) & (lower >= 0.3 * rng) & (body <= 0.1 * rng)

_hammer_prims = [
    ("hammer", _hammer), ("hammer_inv", _hammer_inv),
    ("shooting_star", _shooting_star), ("high_wave", _high_wave),
]

# ================= Belt Hold family (2) =================
def _belt_hold_bull(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (o == lo) & (c > o) & (body >= 0.5 * rng)

def _belt_hold_bear(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (o == h) & (c < o) & (body >= 0.5 * rng)

_belt_prims = [
    ("belt_hold_bull", _belt_hold_bull), ("belt_hold_bear", _belt_hold_bear),
]

# ================= Spinning Top / Inside / Outside (3) =================
def _spinning_top(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return (body <= 0.1 * rng) & (upper >= 0.1 * rng) & (lower >= 0.1 * rng)

def _inside_candle(o, h, lo, c, v):
    return (h <= _prev(h)) & (lo >= _prev(lo))

def _outside_candle(o, h, lo, c, v):
    return (h >= _prev(h)) & (lo <= _prev(lo))

_spin_prims = [
    ("spinning_top", _spinning_top), ("inside_candle", _inside_candle),
    ("outside_candle", _outside_candle),
]

# ================= Body/Shadow geometry (14) =================
def _bodyless(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return body <= 0.01 * rng

def _shadowless(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return rng == body

def _upper_shadow(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return upper >= 0.1 * rng

def _lower_shadow(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return lower >= 0.1 * rng

def _long_upper(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return upper >= 0.3 * rng

def _long_lower(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return lower >= 0.3 * rng

def _short_upper(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return upper <= 0.1 * rng

def _short_lower(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return lower <= 0.1 * rng

def _no_upper(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return upper == 0

def _no_lower(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return lower == 0

def _full_body(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return body >= 0.9 * rng

def _small_body(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return body <= 0.1 * rng

def _large_body(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return body >= 0.5 * rng

def _tiny_body(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return body <= 0.05 * rng

_geo_prims = [
    ("bodyless", _bodyless), ("shadowless", _shadowless),
    ("upper_shadow", _upper_shadow), ("lower_shadow", _lower_shadow),
    ("long_upper", _long_upper), ("long_lower", _long_lower),
    ("short_upper", _short_upper), ("short_lower", _short_lower),
    ("no_upper", _no_upper), ("no_lower", _no_lower),
    ("full_body", _full_body), ("small_body", _small_body),
    ("large_body", _large_body), ("tiny_body", _tiny_body),
]

# ================= Gap / Range / Window (4) =================
def _gap_up(o, h, lo, c, v):
    return lo > _prev(h)

def _gap_down(o, h, lo, c, v):
    return h < _prev(lo)

def _range_candle(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return rng >= 0.5 * _roll_mean(rng, W)

def _window_candle(o, h, lo, c, v):
    return (lo > _prev(h)) | (h < _prev(lo))

_gap_prims = [
    ("gap_up", _gap_up), ("gap_down", _gap_down),
    ("range_candle", _range_candle), ("window_candle", _window_candle),
]

for _p in _doji_prims:
    _reg(*_p)
for _p in _marubozu_prims:
    _reg(*_p)
for _p in _hammer_prims:
    _reg(*_p)
for _p in _belt_prims:
    _reg(*_p)
for _p in _spin_prims:
    _reg(*_p)
for _p in _geo_prims:
    _reg(*_p)
for _p in _gap_prims:
    _reg(*_p)

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tfs", default="5m,1h")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rows = []
    errors = []
    for tf in args.tfs.split(","):
        o, h, lo, c, v = load(tf)
        o2c = (c - o) / o
        for name, fn in SIGNALS.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                msg = f"ERR {name} {tf}: {ex}"
                print(msg)
                errors.append(msg)
        print(f"  {tf}: done ({len(SIGNALS)} cells)")

    with open(f"{args.out}/tranche29-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche29-sweep.csv")

    top = sorted(rows, key=lambda r: r[3]["net"], reverse=True)[:5]
    print("top 5 by net:")
    for tf, name, _, e in top:
        print(f"  {tf:>3s} {name:24s} n={e['n']:5d} lift={e['lift']:+.5f} "
              f"acc={e['acc']:.4f} net={e['net']:+.5f}")
    if errors:
        print(f"\n{len(errors)} errors")

if __name__ == "__main__":
    main()
