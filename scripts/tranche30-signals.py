#!/usr/bin/env python3
"""tranche30-signals.py : multi-candle continuation/reversal pattern mean
sweep for tranche 30 (catalog needs-other-data entries 4101-4200).

Families: Engulfing/Harami, Doji Star/Matching, Tasuki Gap/Crows, Stars,
Soldiers/Crows 3-bar, and multi-candle (piercing, dark cloud, tweezer,
meeting, homing pigeon, thrusting, separating). Each is a 2-3 candle
boolean condition on candle geometry, computed vectorized and returned as
a boolean signal. Signal at bar i-1 predicts bar i, no lookahead, via the
shared evaluate().

Helpers, evaluate(), FEE/MIN_TRIG/W are imported from tranche29-signals.py
to keep one source of truth.

Usage: python3 tranche30-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t30/]
"""
import os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "tranche29_signals", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tranche29-signals.py"))
t29 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t29)

_roll_mean = t29._roll_mean
evaluate = t29.evaluate
FEE = t29.FEE
MIN_TRIG = t29.MIN_TRIG
W = t29.W
load = t29.load
zscore = t29.zscore

import gzip, csv

OUT = "/tmp/sweep-t30"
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

def _prev2(x):
    p = np.roll(x, 2)
    p[:2] = np.nan
    return p

def _le(a, b):
    return a <= b

def _doji(o, h, lo, c):
    body, rng, upper, lower = _geom(o, h, lo, c)
    return _le(body, 0.1 * rng)

def _eq(a, b):
    return np.isclose(a, b, rtol=0.001, atol=0.0)

def _mid(h, lo):
    return (h + lo) / 2.0

# ---------- registration ----------
def _reg(name, fn):
    SIGNALS[name] = fn

# ================= Engulfing / Harami (5) =================
def _engulf_bull(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    return (c > o) & (_prev(c) < _prev(o)) & (body > pbody) & (rng > prng)

def _engulf_bear(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    return (c < o) & (_prev(c) > _prev(o)) & (body > pbody) & (rng > prng)

def _harami_bull(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody = _prev(body)
    return (c > o) & (body < pbody) & (h <= _prev(h)) & (lo >= _prev(lo))

def _harami_bear(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody = _prev(body)
    return (c < o) & (body < pbody) & (h <= _prev(h)) & (lo >= _prev(lo))

def _harami_cross(o, h, lo, c, v):
    return _doji(o, h, lo, c) & (h <= _prev(h)) & (lo >= _prev(lo))

_engulf_prims = [
    ("engulf_bull", _engulf_bull), ("engulf_bear", _engulf_bear),
    ("harami_bull", _harami_bull), ("harami_bear", _harami_bear),
    ("harami_cross", _harami_cross),
]

# ================= Doji Star / Matching (4) =================
def _dojistar_bull(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    return _doji(o, h, lo, c) & (_prev(c) > _prev(o)) & (pbody >= prng * 0.5)

def _dojistar_bear(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    return _doji(o, h, lo, c) & (_prev(c) < _prev(o)) & (pbody >= prng * 0.5)

def _match_low(o, h, lo, c, v):
    return _eq(lo, _prev(lo))

def _match_high(o, h, lo, c, v):
    return _eq(h, _prev(h))

_dojistar_prims = [
    ("dojistar_bull", _dojistar_bull), ("dojistar_bear", _dojistar_bear),
    ("match_low", _match_low), ("match_high", _match_high),
]

# ================= Tasuki Gap / Crows (5) =================
def _inside_prev(c, h, lo):
    return (_prev(lo) <= c) & (c <= _prev(h))

def _tasuki_up(o, h, lo, c, v):
    return (lo > _prev(h)) & _inside_prev(c, h, lo)

def _tasuki_dn(o, h, lo, c, v):
    return (h < _prev(lo)) & _inside_prev(c, h, lo)

def _crows_2gap(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    return (p2c < p2o) & (_prev(c) < _prev(o)) & (c < o) & \
           (_prev(h) < p2lo) & (h < _prev(lo)) & (body > pbody) & (rng > prng)

def _crows_upgap2(o, h, lo, c, v):
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    return (p2c > p2o) & (_prev(lo) > p2h) & (_prev(c) < _prev(o)) & (c < o)

def _crows_dngap2(o, h, lo, c, v):
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    return (p2c < p2o) & (_prev(h) < p2lo) & (_prev(c) < _prev(o)) & (c < o)

_tasuki_prims = [
    ("tasuki_up", _tasuki_up), ("tasuki_dn", _tasuki_dn),
    ("crows_2gap", _crows_2gap), ("crows_upgap2", _crows_upgap2),
    ("crows_dngap2", _crows_dngap2),
]

# ================= Stars (4) =================
def _star_morning(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    p2body, p2rng, _, _ = _geom(p2o, p2h, p2lo, p2c)
    return (p2c < p2o) & (p2body >= p2rng * 0.5) & (pbody <= prng * 0.1) & \
           (_prev(h) < p2lo) & (c > o) & (body >= rng * 0.5) & (c > _mid(p2h, p2lo))

def _star_evening(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    p2body, p2rng, _, _ = _geom(p2o, p2h, p2lo, p2c)
    return (p2c > p2o) & (p2body >= p2rng * 0.5) & (pbody <= prng * 0.1) & \
           (_prev(lo) > p2h) & (c < o) & (body >= rng * 0.5) & (c < _mid(p2h, p2lo))

def _star_morning_doji(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    p2body, p2rng, _, _ = _geom(p2o, p2h, p2lo, p2c)
    return (p2c < p2o) & (p2body >= p2rng * 0.5) & _doji(_prev(o), _prev(h), _prev(lo), _prev(c)) & \
           (_prev(h) < p2lo) & (c > o) & (body >= rng * 0.5) & (c > _mid(p2h, p2lo))

def _star_evening_doji(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    p2body, p2rng, _, _ = _geom(p2o, p2h, p2lo, p2c)
    return (p2c > p2o) & (p2body >= p2rng * 0.5) & _doji(_prev(o), _prev(h), _prev(lo), _prev(c)) & \
           (_prev(lo) > p2h) & (c < o) & (body >= rng * 0.5) & (c < _mid(p2h, p2lo))

_star_prims = [
    ("star_morning", _star_morning), ("star_evening", _star_evening),
    ("star_morning_doji", _star_morning_doji), ("star_evening_doji", _star_evening_doji),
]

# ================= Soldiers / Crows 3-bar (2) =================
def _soldiers_3w(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    p2body, p2rng, _, _ = _geom(p2o, p2h, p2lo, p2c)
    return (p2c > p2o) & (_prev(c) > _prev(o)) & (c > o) & \
           (c > _prev(c)) & (_prev(c) > p2c) & \
           (p2body >= p2rng * 0.5) & (pbody >= prng * 0.5) & (body >= rng * 0.5)

def _crows_3b(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody, prng = _prev(body), _prev(rng)
    p2o, p2h, p2lo, p2c = _prev2(o), _prev2(h), _prev2(lo), _prev2(c)
    p2body, p2rng, _, _ = _geom(p2o, p2h, p2lo, p2c)
    return (p2c < p2o) & (_prev(c) < _prev(o)) & (c < o) & \
           (c < _prev(c)) & (_prev(c) < p2c) & \
           (p2body >= p2rng * 0.5) & (pbody >= prng * 0.5) & (body >= rng * 0.5)

_soldier_prims = [
    ("soldiers_3w", _soldiers_3w), ("crows_3b", _crows_3b),
]

# ================= Multi-candle (9) =================
def _piercing(o, h, lo, c, v):
    return (_prev(c) < _prev(o)) & (c > o) & (o < _prev(lo)) & (c > _mid(_prev(h), _prev(lo)))

def _dark_cloud(o, h, lo, c, v):
    return (_prev(c) > _prev(o)) & (c < o) & (o > _prev(h)) & (c < _mid(_prev(h), _prev(lo)))

def _tweezer_top(o, h, lo, c, v):
    return (_prev(c) > _prev(o)) & (c < o) & _eq(h, _prev(h))

def _tweezer_bot(o, h, lo, c, v):
    return (_prev(c) < _prev(o)) & (c > o) & _eq(lo, _prev(lo))

def _meeting_bull(o, h, lo, c, v):
    return (_prev(c) < _prev(o)) & (c > o) & _eq(c, _prev(c))

def _meeting_bear(o, h, lo, c, v):
    return (_prev(c) > _prev(o)) & (c < o) & _eq(c, _prev(c))

def _homing_pigeon(o, h, lo, c, v):
    body, rng, upper, lower = _geom(o, h, lo, c)
    pbody = _prev(body)
    return (_prev(c) < _prev(o)) & (c < o) & (body < pbody) & (h <= _prev(h)) & (lo >= _prev(lo))

def _thrusting(o, h, lo, c, v):
    return (_prev(c) < _prev(o)) & (c > o) & (o < _prev(lo)) & \
           (c > _mid(_prev(h), _prev(lo))) & (c < _prev(c))

def _separating_bull(o, h, lo, c, v):
    return (_prev(c) < _prev(o)) & (c > o) & _eq(o, _prev(o))

_multi_prims = [
    ("piercing", _piercing), ("dark_cloud", _dark_cloud),
    ("tweezer_top", _tweezer_top), ("tweezer_bot", _tweezer_bot),
    ("meeting_bull", _meeting_bull), ("meeting_bear", _meeting_bear),
    ("homing_pigeon", _homing_pigeon), ("thrusting", _thrusting),
    ("separating_bull", _separating_bull),
]

for _p in _engulf_prims:
    _reg(*_p)
for _p in _dojistar_prims:
    _reg(*_p)
for _p in _tasuki_prims:
    _reg(*_p)
for _p in _star_prims:
    _reg(*_p)
for _p in _soldier_prims:
    _reg(*_p)
for _p in _multi_prims:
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

    with open(f"{args.out}/tranche30-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche30-sweep.csv")

    top = sorted(rows, key=lambda r: r[3]["net"], reverse=True)[:5]
    print("top 5 by net:")
    for tf, name, _, e in top:
        print(f"  {tf:>3s} {name:24s} n={e['n']:5d} lift={e['lift']:+.5f} "
              f"acc={e['acc']:.4f} net={e['net']:+.5f}")
    if errors:
        print(f"\n{len(errors)} errors")

if __name__ == "__main__":
    main()
