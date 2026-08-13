#!/usr/bin/env python3
"""tranche27-signals.py : VWATR, VWBoll, VWKelt, VWDon, VWST, VWPSAR
families and Elder's Volume transforms mean sweep for tranche 27.

Each family is built on the volume-weighted close vwc = close * volume /
mean(volume) (same as t25's _vwclose). Each metric is a window-local
rolling statistic (window 20), then z-scored and thresholded at +/-2.0.
Signal at bar i-1 predicts bar i, no lookahead, via the shared evaluate().

Helpers, evaluate(), FEE/MIN_TRIG/W are imported from tranche26-signals.py
to keep one source of truth.

Usage: python3 tranche27-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t27/]
"""
import os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "tranche26_signals", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tranche26-signals.py"))
t26 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t26)

_roll_z = t26._roll_z
_roll_pct = t26._roll_pct
_roll_slope = t26._roll_slope
_roll_acc = t26._roll_acc
_roll_cross_up = t26._roll_cross_up
_roll_cross_down = t26._roll_cross_down
_roll_touch = t26._roll_touch
_roll_ride = t26._roll_ride
_roll_max = t26._roll_max
_roll_min = t26._roll_min
_roll_mean = t26._roll_mean
_roll_curv = t26._roll_curv
_atr = t26._atr
_vwclose = t26._vwclose
_ema = t26._ema
evaluate = t26.evaluate
FEE = t26.FEE
MIN_TRIG = t26.MIN_TRIG
W = t26.W
load = t26.load
zscore = t26.zscore

import gzip, csv

OUT = "/tmp/sweep-t27"
SIGNALS = {}

# ---------- local rolling helpers ----------
def _roll_sd(series, n=W):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        win = series[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = win.std()
    return out

def _touch_cnt(series, n=W):
    m = _roll_mean(series, n)
    d = (series >= m).astype(float)
    prev = np.roll(d, 1)
    prev[0] = np.nan
    cross = (d != prev)
    out = np.zeros(len(series))
    for i in range(n - 1, len(series)):
        seg = cross[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.sum()
    return out

def _touch_dur(series, n=W):
    m = _roll_mean(series, n)
    sd = _roll_sd(series, n)
    near = (np.abs(series - m) < sd).astype(float)
    out = np.zeros(len(series))
    for i in range(n - 1, len(series)):
        seg = near[i - n + 1:i + 1]
        if not np.isnan(seg).any():
            out[i] = seg.mean()
    return out

def _flip_cnt(flips, n=W):
    out = np.zeros(len(flips), dtype=float)
    for i in range(n - 1, len(flips)):
        out[i] = flips[i - n + 1:i + 1].sum()
    return out

def _since_flip(flips):
    out = np.full(len(flips), np.nan)
    last = -1
    for i in range(len(flips)):
        if flips[i]:
            last = i
        if last >= 0:
            out[i] = i - last
    return out

# ---------- band/trend bases on a single series ----------
def _boll(x, n=20, k=2.0):
    m = _roll_mean(x, n)
    sd = _roll_sd(x, n)
    return m, m + k * sd, m - k * sd

def _kelt(x, n=20, k=2.0):
    m = _ema(x, n)
    a = _atr(x, n)
    return m, m + k * a, m - k * a

def _donch(x, n=20):
    hh = _roll_max(x, n)
    ll = _roll_min(x, n)
    return hh, ll, (hh + ll) / 2.0

def _supertrend(x, n=10, mult=3.0):
    a = _atr(x, n)
    ub = x + mult * a
    lb = x - mult * a
    st = np.full(len(x), np.nan)
    dirn = np.ones(len(x))
    if len(x) < 2:
        return st, dirn
    st[0] = x[0]
    dirn[0] = 1.0
    for i in range(1, len(x)):
        if x[i] > ub[i]:
            dirn[i] = 1.0
        elif x[i] < lb[i]:
            dirn[i] = -1.0
        else:
            dirn[i] = dirn[i - 1]
        st[i] = ub[i] if dirn[i] == 1.0 else lb[i]
    return st, dirn

def _psar(x, af=0.02, af_max=0.2):
    sar = np.zeros(len(x))
    trend = np.ones(len(x))
    ep = x[0]
    afv = af
    for i in range(1, len(x)):
        if trend[i - 1] == 1:
            sar[i] = sar[i - 1] + afv * (ep - sar[i - 1])
            if x[i] < sar[i]:
                trend[i] = -1
                sar[i] = ep
                ep = x[i]
                afv = af
            else:
                trend[i] = 1
                if x[i] > ep:
                    ep = x[i]
                    afv = min(afv + af, af_max)
        else:
            sar[i] = sar[i - 1] + afv * (ep - sar[i - 1])
            if x[i] > sar[i]:
                trend[i] = 1
                sar[i] = ep
                ep = x[i]
                afv = af
            else:
                trend[i] = -1
                if x[i] < ep:
                    ep = x[i]
                    afv = min(afv + af, af_max)
    return sar, trend

def _flips(dirn):
    flips = np.zeros(len(dirn), dtype=bool)
    for i in range(1, len(dirn)):
        flips[i] = dirn[i] != dirn[i - 1]
    return flips

# ---------- threshold wrappers ----------
def _thr_high(base):
    return zscore(base, W) > 2.0

def _thr_low(base):
    return zscore(base, W) < -2.0

def _reg(name, fn):
    SIGNALS[f"{name}_high"] = (lambda f: lambda o, h, lo, c, v: _thr_high(f(o, h, lo, c, v)))(fn)
    SIGNALS[f"{name}_low"] = (lambda f: lambda o, h, lo, c, v: _thr_low(f(o, h, lo, c, v)))(fn)

def _volconf_scale(s, o, h, lo, c, v):
    return s * (v > _roll_mean(v, W)).astype(float)

def _momconf_scale(s, o, h, lo, c, v):
    return s * (c > _roll_mean(c, W)).astype(float)

def _volfilter_scale(s, o, h, lo, c, v):
    a = _atr(_vwclose(c, v), 14)
    return s * (a > _roll_mean(a, W)).astype(float)

# ================= VWATR family (10) =================
def _vwatrb(o, h, lo, c, v):
    return _atr(_vwclose(c, v), 14)

def _vwatr_curv(o, h, lo, c, v):
    return _roll_curv(_vwatrb(o, h, lo, c, v), W)

def _vwatr_breakout(o, h, lo, c, v):
    r = _vwatrb(o, h, lo, c, v)
    return _roll_cross_up(r, _roll_max(r, W), W).astype(float)

def _vwatr_breakdown(o, h, lo, c, v):
    r = _vwatrb(o, h, lo, c, v)
    return _roll_cross_down(r, _roll_min(r, W), W).astype(float)

def _vwatr_support(o, h, lo, c, v):
    r = _vwatrb(o, h, lo, c, v)
    return (r > _roll_min(r, W)).astype(float)

def _vwatr_resistance(o, h, lo, c, v):
    r = _vwatrb(o, h, lo, c, v)
    return (r < _roll_max(r, W)).astype(float)

def _vwatr_reversion(o, h, lo, c, v):
    return -_roll_z(_vwatrb(o, h, lo, c, v), W)

def _vwatr_ride(o, h, lo, c, v):
    r = _vwatrb(o, h, lo, c, v)
    return (r > _roll_mean(r, W)).astype(float)

def _vwatr_touch_cnt(o, h, lo, c, v):
    return _touch_cnt(_vwatrb(o, h, lo, c, v), W)

def _vwatr_touch_dur(o, h, lo, c, v):
    return _touch_dur(_vwatrb(o, h, lo, c, v), W)

def _vwatr_ofeverything(o, h, lo, c, v):
    return _roll_z(_vwatrb(o, h, lo, c, v), W)

_vwatr_prims = [
    ("vwatr_curv", _vwatr_curv), ("vwatr_breakout", _vwatr_breakout),
    ("vwatr_breakdown", _vwatr_breakdown), ("vwatr_support", _vwatr_support),
    ("vwatr_resistance", _vwatr_resistance), ("vwatr_reversion", _vwatr_reversion),
    ("vwatr_ride", _vwatr_ride), ("vwatr_touch_cnt", _vwatr_touch_cnt),
    ("vwatr_touch_dur", _vwatr_touch_dur), ("vwatr_ofeverything", _vwatr_ofeverything),
]

# ================= VWBoll family (12) =================
def _vwboll_b(o, h, lo, c, v):
    return _boll(_vwclose(c, v), 20, 2.0)

def _vwboll_pb(o, h, lo, c, v):
    m, up, lo2 = _vwboll_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        pb = (c - lo2) / (up - lo2)
    return np.where(np.isfinite(pb), pb, np.nan)

def _vwboll_bw(o, h, lo, c, v):
    m, up, lo2 = _vwboll_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (up - lo2) / m

def _vwboll_breakout(o, h, lo, c, v):
    return (c > _vwboll_b(o, h, lo, c, v)[1]).astype(float)

def _vwboll_reversion(o, h, lo, c, v):
    return -_roll_z(_vwboll_pb(o, h, lo, c, v), W)

def _vwboll_pct(o, h, lo, c, v):
    return _roll_pct(_vwboll_pb(o, h, lo, c, v), W)

def _vwboll_z(o, h, lo, c, v):
    return _roll_z(_vwboll_pb(o, h, lo, c, v), W)

def _vwboll_acc(o, h, lo, c, v):
    return _roll_acc(_vwboll_pb(o, h, lo, c, v), W)

def _vwboll_volconf(o, h, lo, c, v):
    return _volconf_scale(_vwboll_pb(o, h, lo, c, v), o, h, lo, c, v)

def _vwboll_momconf(o, h, lo, c, v):
    return _momconf_scale(_vwboll_pb(o, h, lo, c, v), o, h, lo, c, v)

def _vwboll_div(o, h, lo, c, v):
    return _roll_z(_vwboll_pb(o, h, lo, c, v), W) - _roll_z(c, W)

def _vwboll_bandwidth(o, h, lo, c, v):
    return _vwboll_bw(o, h, lo, c, v)

def _vwboll_squeeze(o, h, lo, c, v):
    bw = _vwboll_bw(o, h, lo, c, v)
    return (bw < _roll_min(bw, W)).astype(float)

def _vwboll_dist(o, h, lo, c, v):
    m, up, lo2 = _vwboll_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        d = (c - m) / (up - lo2)
    return np.where(np.isfinite(d), d, np.nan)

def _vwboll_pos(o, h, lo, c, v):
    m, up, lo2 = _vwboll_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = (c - lo2) / (up - lo2)
    return np.where(np.isfinite(p), p, np.nan)

_vwboll_prims = [
    ("vwboll_breakout", _vwboll_breakout), ("vwboll_reversion", _vwboll_reversion),
    ("vwboll_pct", _vwboll_pct), ("vwboll_z", _vwboll_z), ("vwboll_acc", _vwboll_acc),
    ("vwboll_volconf", _vwboll_volconf), ("vwboll_momconf", _vwboll_momconf),
    ("vwboll_div", _vwboll_div), ("vwboll_bandwidth", _vwboll_bandwidth),
    ("vwboll_squeeze", _vwboll_squeeze), ("vwboll_dist", _vwboll_dist),
    ("vwboll_pos", _vwboll_pos),
]

# ================= VWKelt family (12) =================
def _vwkelt_b(o, h, lo, c, v):
    return _kelt(_vwclose(c, v), 20, 2.0)

def _vwkelt_pk(o, h, lo, c, v):
    m, up, lo2 = _vwkelt_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        pk = (c - lo2) / (up - lo2)
    return np.where(np.isfinite(pk), pk, np.nan)

def _vwkelt_bw(o, h, lo, c, v):
    m, up, lo2 = _vwkelt_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (up - lo2) / m

def _vwkelt_breakout(o, h, lo, c, v):
    return (c > _vwkelt_b(o, h, lo, c, v)[1]).astype(float)

def _vwkelt_reversion(o, h, lo, c, v):
    return -_roll_z(_vwkelt_pk(o, h, lo, c, v), W)

def _vwkelt_pct(o, h, lo, c, v):
    return _roll_pct(_vwkelt_pk(o, h, lo, c, v), W)

def _vwkelt_z(o, h, lo, c, v):
    return _roll_z(_vwkelt_pk(o, h, lo, c, v), W)

def _vwkelt_acc(o, h, lo, c, v):
    return _roll_acc(_vwkelt_pk(o, h, lo, c, v), W)

def _vwkelt_volconf(o, h, lo, c, v):
    return _volconf_scale(_vwkelt_pk(o, h, lo, c, v), o, h, lo, c, v)

def _vwkelt_momconf(o, h, lo, c, v):
    return _momconf_scale(_vwkelt_pk(o, h, lo, c, v), o, h, lo, c, v)

def _vwkelt_div(o, h, lo, c, v):
    return _roll_z(_vwkelt_pk(o, h, lo, c, v), W) - _roll_z(c, W)

def _vwkelt_bandwidth(o, h, lo, c, v):
    return _vwkelt_bw(o, h, lo, c, v)

def _vwkelt_squeeze(o, h, lo, c, v):
    bw = _vwkelt_bw(o, h, lo, c, v)
    return (bw < _roll_min(bw, W)).astype(float)

def _vwkelt_dist(o, h, lo, c, v):
    m, up, lo2 = _vwkelt_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        d = (c - m) / (up - lo2)
    return np.where(np.isfinite(d), d, np.nan)

def _vwkelt_pos(o, h, lo, c, v):
    m, up, lo2 = _vwkelt_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = (c - lo2) / (up - lo2)
    return np.where(np.isfinite(p), p, np.nan)

_vwkelt_prims = [
    ("vwkelt_breakout", _vwkelt_breakout), ("vwkelt_reversion", _vwkelt_reversion),
    ("vwkelt_pct", _vwkelt_pct), ("vwkelt_z", _vwkelt_z), ("vwkelt_acc", _vwkelt_acc),
    ("vwkelt_volconf", _vwkelt_volconf), ("vwkelt_momconf", _vwkelt_momconf),
    ("vwkelt_div", _vwkelt_div), ("vwkelt_bandwidth", _vwkelt_bandwidth),
    ("vwkelt_squeeze", _vwkelt_squeeze), ("vwkelt_dist", _vwkelt_dist),
    ("vwkelt_pos", _vwkelt_pos),
]

# ================= VWDon family (12) =================
def _vwdon_b(o, h, lo, c, v):
    return _donch(_vwclose(c, v), 20)

def _vwdon_pd(o, h, lo, c, v):
    hh, ll, mid = _vwdon_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        pd = (c - ll) / (hh - ll)
    return np.where(np.isfinite(pd), pd, np.nan)

def _vwdon_bw(o, h, lo, c, v):
    hh, ll, mid = _vwdon_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (hh - ll) / mid

def _vwdon_breakout(o, h, lo, c, v):
    return (c > _vwdon_b(o, h, lo, c, v)[0]).astype(float)

def _vwdon_reversion(o, h, lo, c, v):
    return -_roll_z(_vwdon_pd(o, h, lo, c, v), W)

def _vwdon_pct(o, h, lo, c, v):
    return _roll_pct(_vwdon_pd(o, h, lo, c, v), W)

def _vwdon_z(o, h, lo, c, v):
    return _roll_z(_vwdon_pd(o, h, lo, c, v), W)

def _vwdon_acc(o, h, lo, c, v):
    return _roll_acc(_vwdon_pd(o, h, lo, c, v), W)

def _vwdon_volconf(o, h, lo, c, v):
    return _volconf_scale(_vwdon_pd(o, h, lo, c, v), o, h, lo, c, v)

def _vwdon_momconf(o, h, lo, c, v):
    return _momconf_scale(_vwdon_pd(o, h, lo, c, v), o, h, lo, c, v)

def _vwdon_div(o, h, lo, c, v):
    return _roll_z(_vwdon_pd(o, h, lo, c, v), W) - _roll_z(c, W)

def _vwdon_bandwidth(o, h, lo, c, v):
    return _vwdon_bw(o, h, lo, c, v)

def _vwdon_squeeze(o, h, lo, c, v):
    bw = _vwdon_bw(o, h, lo, c, v)
    return (bw < _roll_min(bw, W)).astype(float)

def _vwdon_dist(o, h, lo, c, v):
    hh, ll, mid = _vwdon_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        d = (c - mid) / (hh - ll)
    return np.where(np.isfinite(d), d, np.nan)

def _vwdon_pos(o, h, lo, c, v):
    hh, ll, mid = _vwdon_b(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = (c - ll) / (hh - ll)
    return np.where(np.isfinite(p), p, np.nan)

_vwdon_prims = [
    ("vwdon_breakout", _vwdon_breakout), ("vwdon_reversion", _vwdon_reversion),
    ("vwdon_pct", _vwdon_pct), ("vwdon_z", _vwdon_z), ("vwdon_acc", _vwdon_acc),
    ("vwdon_volconf", _vwdon_volconf), ("vwdon_momconf", _vwdon_momconf),
    ("vwdon_div", _vwdon_div), ("vwdon_bandwidth", _vwdon_bandwidth),
    ("vwdon_squeeze", _vwdon_squeeze), ("vwdon_dist", _vwdon_dist),
    ("vwdon_pos", _vwdon_pos),
]

# ================= VWST family (6) =================
def _vwst_base(o, h, lo, c, v):
    st, dirn = _supertrend(_vwclose(c, v), 10, 3.0)
    return st, dirn

def _vwst_channel(o, h, lo, c, v):
    st, _ = _vwst_base(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (c - st) / c

def _vwst_volconf(o, h, lo, c, v):
    st, _ = _vwst_base(o, h, lo, c, v)
    return _volconf_scale(st, o, h, lo, c, v)

def _vwst_momconf(o, h, lo, c, v):
    st, _ = _vwst_base(o, h, lo, c, v)
    return _momconf_scale(st, o, h, lo, c, v)

def _vwst_volfilter(o, h, lo, c, v):
    st, _ = _vwst_base(o, h, lo, c, v)
    return _volfilter_scale(st, o, h, lo, c, v)

def _vwst_flipcnt(o, h, lo, c, v):
    _, dirn = _vwst_base(o, h, lo, c, v)
    return _flip_cnt(_flips(dirn), W)

def _vwst_duration(o, h, lo, c, v):
    _, dirn = _vwst_base(o, h, lo, c, v)
    return _since_flip(_flips(dirn))

_vwst_prims = [
    ("vwst_channel", _vwst_channel), ("vwst_volconf", _vwst_volconf),
    ("vwst_momconf", _vwst_momconf), ("vwst_volfilter", _vwst_volfilter),
    ("vwst_flipcnt", _vwst_flipcnt), ("vwst_duration", _vwst_duration),
]

# ================= VWPSAR family (8) =================
def _vwpsar_base(o, h, lo, c, v):
    sar, trend = _psar(_vwclose(c, v), 0.02, 0.2)
    return sar, trend

def _vwpsar_flipcnt(o, h, lo, c, v):
    _, trend = _vwpsar_base(o, h, lo, c, v)
    return _flip_cnt(_flips(trend), W)

def _vwpsar_duration(o, h, lo, c, v):
    _, trend = _vwpsar_base(o, h, lo, c, v)
    return _since_flip(_flips(trend))

def _vwpsar_magnitude(o, h, lo, c, v):
    sar, _ = _vwpsar_base(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.abs(c - sar) / c

def _vwpsar_dist(o, h, lo, c, v):
    sar, _ = _vwpsar_base(o, h, lo, c, v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (c - sar) / c

def _vwpsar_volconf(o, h, lo, c, v):
    sar, _ = _vwpsar_base(o, h, lo, c, v)
    return _volconf_scale(sar, o, h, lo, c, v)

def _vwpsar_momconf(o, h, lo, c, v):
    sar, _ = _vwpsar_base(o, h, lo, c, v)
    return _momconf_scale(sar, o, h, lo, c, v)

def _vwpsar_volfilter(o, h, lo, c, v):
    sar, _ = _vwpsar_base(o, h, lo, c, v)
    return _volfilter_scale(sar, o, h, lo, c, v)

def _vwpsar_regime(o, h, lo, c, v):
    sar, _ = _vwpsar_base(o, h, lo, c, v)
    return _momconf_scale(sar, o, h, lo, c, v)

_vwpsar_prims = [
    ("vwpsar_flipcnt", _vwpsar_flipcnt), ("vwpsar_duration", _vwpsar_duration),
    ("vwpsar_magnitude", _vwpsar_magnitude), ("vwpsar_dist", _vwpsar_dist),
    ("vwpsar_volconf", _vwpsar_volconf), ("vwpsar_momconf", _vwpsar_momconf),
    ("vwpsar_volfilter", _vwpsar_volfilter), ("vwpsar_regime", _vwpsar_regime),
]

# ================= Elder's Volume (1) =================
def _elders_vol(o, h, lo, c, v):
    prev = np.roll(c, 1)
    prev[0] = np.nan
    with np.errstate(divide="ignore", invalid="ignore"):
        f = v * (c - prev) / prev
    return _roll_z(np.where(np.isfinite(f), f, np.nan), W)

_elders_prims = [("elders_vol", _elders_vol)]

for _p in _vwatr_prims:
    _reg(*_p)
for _p in _vwboll_prims:
    _reg(*_p)
for _p in _vwkelt_prims:
    _reg(*_p)
for _p in _vwdon_prims:
    _reg(*_p)
for _p in _vwst_prims:
    _reg(*_p)
for _p in _vwpsar_prims:
    _reg(*_p)
for _p in _elders_prims:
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

    with open(f"{args.out}/tranche27-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche27-sweep.csv")

    top = sorted(rows, key=lambda r: r[3]["net"], reverse=True)[:5]
    print("top 5 by net:")
    for tf, name, _, e in top:
        print(f"  {tf:>3s} {name:24s} n={e['n']:5d} lift={e['lift']:+.5f} "
              f"acc={e['acc']:.4f} net={e['net']:+.5f}")
    if errors:
        print(f"\n{len(errors)} errors")

if __name__ == "__main__":
    main()
