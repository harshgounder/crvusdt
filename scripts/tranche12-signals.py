#!/usr/bin/env python3
"""tranche12-signals.py : Phase 2l: ATR/Bollinger/Keltner/Donchian sweep
for tranche 12 (catalog entries 2001-2100). Extends the proven pipeline.

Catalog content of 2001-2100 (verified against MASTERLIST):
  - ATR family: smoothing variants (SMA/EMA/WMA/HMA/KAMA/VIDYA/McGinley/
    T3/ZLEMA/median/trimmed/winsorized/quantile/power/Lehmer/Hodges-Lehmann/
    Theil-Sen/Huber/shrinkage/jackknife/kernel/EW/double/triple), NATR/RATR/
    ATRP, bands, regime stats (percentile, ratio, slope, acceleration).
  - Bollinger family: %B, bandwidth, squeeze, breakouts, position, z-score,
    slope/curvature/acceleration, RSI-of-Bollinger, adaptive (Ehlers),
    resilient median/MAD bands, quantile bands, percentile bands.
  - Keltner: %K, bandwidth, squeeze, breakouts, reversion.
  - Donchian: breakouts, position.
  - 8 needs-other-data entries with kline proxies (see RESEARCH-NOTES-T12.md):
    bootstrap ATR, Chandelier Exit, Kalman Bollinger.

Primitive honesty: the core primitives (sma, ema, rsi, macd, bollinger,
zscore, atr, cci, stochastic, williams_r, adx) are exact. The ATR smoothing
variants (wma, hma, kama, vidya, mcg, t3, zlema, median, trimmed, winsor,
quant, power, lehmer, hl, ts, huber, shrink, jack, kernel, ew, dbl, triple)
are exact rolling implementations. The needs-other-data proxies are
simplified: atr_bootstrap uses B=100 resamples of the trailing TR window,
chandelier uses the standard highest-high/lowest-low anchor with Wilder ATR,
kalman uses a 1D filter with Q/R ratio as the smoothing param. These are
honest kline proxies, not the full multi-source implementations.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche12-signals.py [--tfs 5m,1h] [--out results/sweep-t12/]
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
macd = _scr.macd
bollinger = _scr.bollinger
zscore = _scr.zscore
atr = _scr.atr
cci = _scr.cci
stochastic = _scr.stochastic
williams_r = _scr.williams_r
obv = _scr.obv
mfi = _scr.mfi
roc = _scr.roc
momentum = _scr.momentum
adx = _scr.adx

OUT = "/home/liebert511/crvusdt/results/sweep-t12"
FEE = 0.001
MIN_TRIG = 30

# ---------- smoothers (rolling, NaN-aware, window n) ----------
def wma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    w = np.arange(1, n + 1, dtype=float)
    wsum = w.sum()
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win * w).sum() / wsum
    return out

def hma(x, n):
    half = max(1, n // 2)
    sq = max(1, int(np.sqrt(n)))
    return wma(2 * wma(x, half) - wma(x, n), sq)

def kama(x, n, fast=2, slow=30):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    sc_fast = 2.0 / (fast + 1)
    sc_slow = 2.0 / (slow + 1)
    out[n - 1] = np.nanmean(x[:n])
    for i in range(n, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        d = np.abs(np.diff(win))
        vol = d.sum()
        er = np.abs(win[-1] - win[0]) / vol if vol > 0 else 0.0
        sc = (er * (sc_fast - sc_slow) + sc_slow) ** 2
        out[i] = out[i - 1] + sc * (x[i] - out[i - 1])
    return out

def vidya(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.nanmean(x[:n])
    for i in range(n, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        d = np.diff(win)
        up = d[d > 0].sum()
        dn = -d[d < 0].sum()
        cmo = 100 * (up - dn) / (up + dn) if (up + dn) > 0 else 0.0
        alpha = (2.0 / (n + 1)) * abs(cmo) / 100.0
        out[i] = out[i - 1] + alpha * (x[i] - out[i - 1])
    return out

def mcg(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < 2:
        return out
    out[0] = x[0]
    for i in range(1, len(x)):
        prev = out[i - 1]
        if prev > 0:
            out[i] = prev + (x[i] - prev) / (0.6 * n * (x[i] / prev) ** 4)
        else:
            out[i] = prev
    return out

def t3(x, n, vfactor=0.7):
    e1 = ema(x, n)
    e2 = ema(e1, n)
    e3 = ema(e2, n)
    e4 = ema(e3, n)
    e5 = ema(e4, n)
    e6 = ema(e5, n)
    c1 = -vfactor ** 3
    c2 = 3 * vfactor ** 2 + 3 * vfactor ** 3
    c3 = -6 * vfactor ** 2 - 3 * vfactor - 3 * vfactor ** 3
    c4 = 1 + 3 * vfactor + vfactor ** 3 + 3 * vfactor ** 2
    return c1 * e6 + c2 * e5 + c3 * e4 + c4 * e3

def zlema(x, n):
    return ema(2 * x - ema(x, n), n)

def median_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.median(win)
    return out

def trimmed_s(x, n, trim=0.1):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    k = max(1, int(n * trim))
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        w = np.sort(win)
        out[i] = w[k:-k].mean() if len(w) > 2 * k else w.mean()
    return out

def winsor_s(x, n, trim=0.1):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        lo, hi = np.quantile(win, trim), np.quantile(win, 1 - trim)
        out[i] = np.clip(win, lo, hi).mean()
    return out

def quant_s(x, n, q=0.25):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.quantile(win, q)
    return out

def power_s(x, n, p=2):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (np.mean(win ** p)) ** (1.0 / p)
    return out

def lehmer_s(x, n, p=2):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win ** p).sum() / (win ** (p - 1)).sum()
    return out

def hl_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        pairs = []
        for a in range(n):
            for b in range(a, n):
                pairs.append((win[a] + win[b]) / 2.0)
        out[i] = np.median(pairs)
    return out

def ts_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        slopes = []
        for a in range(n):
            for b in range(a + 1, n):
                slopes.append((win[b] - win[a]) / (b - a))
        slope = np.median(slopes)
        out[i] = np.median(win) + slope * (n - 1) / 2.0
    return out

def huber_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        med = np.median(win)
        mad = np.median(np.abs(win - med))
        c = 1.5 * mad if mad > 0 else 1.0
        mu = med
        for _ in range(5):
            clipped = np.clip(win - mu, -c, c)
            mu = mu + clipped.mean()
        out[i] = mu
    return out

def shrink_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    prior = np.nanmean(x[:n])
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = 0.5 * win.mean() + 0.5 * prior
        prior = win.mean()
    return out

def jack_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        total = win.sum()
        out[i] = np.mean([(total - win[j]) / (n - 1) for j in range(n)])
    return out

def kernel_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    sigma = n / 4.0
    idx = np.arange(n, dtype=float)
    center = (n - 1) / 2.0
    w = np.exp(-0.5 * ((idx - center) / sigma) ** 2)
    w = w / w.sum()
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win * w).sum()
    return out

def ew_s(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    alpha = 2.0 / (n + 1)
    out[n - 1] = np.nanmean(x[:n])
    for i in range(n, len(x)):
        out[i] = alpha * x[i] + (1 - alpha) * out[i - 1]
    return out

def dbl_s(x, n):
    return sma(sma(x, n), n)

def triple_s(x, n):
    return sma(sma(sma(x, n), n), n)

# ---------- ATR builders ----------
def atr_smooth(h, lo, c, smoother, n=14):
    tr = np.full(len(c), np.nan)
    tr[0] = h[0] - lo[0]
    for i in range(1, len(c)):
        tr[i] = max(h[i] - lo[i], abs(h[i] - c[i - 1]), abs(lo[i] - c[i - 1]))
    return smoother(tr, n)

# ---------- derived ----------
def natr(h, lo, c, n=14):
    a = atr(h, lo, c, n)
    return a / c

def ratr(h, lo, c, n=14):
    a = atr(h, lo, c, n)
    return a / sma(c, n)

def atrp(h, lo, c, n=14):
    a = atr(h, lo, c, n)
    return a / c * 100.0

def keltner(h, lo, c, n=20, mult=2.0):
    mid = sma(c, n)
    a = atr(h, lo, c, n)
    return mid, mid + mult * a, mid - mult * a

def donchian(h, lo, n=20):
    hh = np.full(len(h), np.nan)
    ll = np.full(len(h), np.nan)
    for i in range(n - 1, len(h)):
        hh[i] = np.max(h[i - n + 1:i + 1])
        ll[i] = np.min(lo[i - n + 1:i + 1])
    return hh, ll

def kalman(c, q_ratio=0.01):
    x = 0.0
    P = 1.0
    filt = np.full(len(c), np.nan)
    innov = np.full(len(c), np.nan)
    for i in range(len(c)):
        P += q_ratio
        K = P / (P + 1.0)
        x += K * (c[i] - x)
        P *= (1 - K)
        filt[i] = x
        innov[i] = c[i] - x
    return filt, innov

def atr_bootstrap(tr, n=14, B=100):
    out = np.full(len(tr), np.nan)
    if len(tr) < n:
        return out
    rng = np.random.default_rng(0)
    for i in range(n - 1, len(tr)):
        win = tr[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        res = rng.choice(win, size=(B, n), replace=True)
        out[i] = res.mean()
    return out

def chandelier(h, lo, c, n=22, mult=3.0):
    a = atr(h, lo, c, n)
    long_stop = np.full(len(h), np.nan)
    short_stop = np.full(len(h), np.nan)
    for i in range(n - 1, len(h)):
        long_stop[i] = np.max(h[i - n + 1:i + 1]) - mult * a[i]
        short_stop[i] = np.min(lo[i - n + 1:i + 1]) + mult * a[i]
    return long_stop, short_stop

# ---------- signal registry ----------
SIGNALS = {}

# ATR smoothing variants: z-score of the ATR variant vs its own 20-window history
_smoothers = {
    "atr_sma": lambda tr, n: sma(tr, n),
    "atr_ema": lambda tr, n: ema(tr, n),
    "atr_wma": lambda tr, n: wma(tr, n),
    "atr_hma": lambda tr, n: hma(tr, n),
    "atr_kama": lambda tr, n: kama(tr, n),
    "atr_vidya": lambda tr, n: vidya(tr, n),
    "atr_mcg": lambda tr, n: mcg(tr, n),
    "atr_t3": lambda tr, n: t3(tr, n),
    "atr_zlema": lambda tr, n: zlema(tr, n),
    "atr_med": lambda tr, n: median_s(tr, n),
    "atr_trim": lambda tr, n: trimmed_s(tr, n),
    "atr_winsor": lambda tr, n: winsor_s(tr, n),
    "atr_quant": lambda tr, n: quant_s(tr, n),
    "atr_pow": lambda tr, n: power_s(tr, n),
    "atr_lehmer": lambda tr, n: lehmer_s(tr, n),
    "atr_hl": lambda tr, n: hl_s(tr, n),
    "atr_ts": lambda tr, n: ts_s(tr, n),
    "atr_huber": lambda tr, n: huber_s(tr, n),
    "atr_shrink": lambda tr, n: shrink_s(tr, n),
    "atr_jack": lambda tr, n: jack_s(tr, n),
    "atr_kernel": lambda tr, n: kernel_s(tr, n),
    "atr_ew": lambda tr, n: ew_s(tr, n),
    "atr_dbl": lambda tr, n: dbl_s(tr, n),
    "atr_triple": lambda tr, n: triple_s(tr, n),
}

for _name, _sm in _smoothers.items():
    def _mk(sm):
        def _fn(o, h, lo, c, v):
            a = atr_smooth(h, lo, c, sm, 14)
            return zscore(a, 20) > 2.0
        return _fn
    SIGNALS[_name + "_z_high"] = _mk(_sm)
    def _mk2(sm):
        def _fn(o, h, lo, c, v):
            a = atr_smooth(h, lo, c, sm, 14)
            return zscore(a, 20) < -2.0
        return _fn
    SIGNALS[_name + "_z_low"] = _mk2(_sm)

# ATR derived
def _atr_derived():
    SIGNALS["natr_z_high"] = lambda o, h, lo, c, v: zscore(natr(h, lo, c, 14), 20) > 2.0
    SIGNALS["natr_z_low"] = lambda o, h, lo, c, v: zscore(natr(h, lo, c, 14), 20) < -2.0
    SIGNALS["ratr_z_high"] = lambda o, h, lo, c, v: zscore(ratr(h, lo, c, 14), 20) > 2.0
    SIGNALS["ratr_z_low"] = lambda o, h, lo, c, v: zscore(ratr(h, lo, c, 14), 20) < -2.0
    SIGNALS["atrp_z_high"] = lambda o, h, lo, c, v: zscore(atrp(h, lo, c, 14), 20) > 2.0
    SIGNALS["atrp_z_low"] = lambda o, h, lo, c, v: zscore(atrp(h, lo, c, 14), 20) < -2.0
    SIGNALS["atr_pct_high"] = lambda o, h, lo, c, v: _pct(atr(h, lo, c, 14), 20) > 0.8
    SIGNALS["atr_pct_low"] = lambda o, h, lo, c, v: _pct(atr(h, lo, c, 14), 20) < 0.2
    SIGNALS["atr_z_high"] = lambda o, h, lo, c, v: zscore(atr(h, lo, c, 14), 20) > 2.0
    SIGNALS["atr_z_low"] = lambda o, h, lo, c, v: zscore(atr(h, lo, c, 14), 20) < -2.0
    SIGNALS["atr_ratio_high"] = lambda o, h, lo, c, v: atr(h, lo, c, 14) / atr(h, lo, c, 50) > 1.5
    SIGNALS["atr_ratio_low"] = lambda o, h, lo, c, v: atr(h, lo, c, 14) / atr(h, lo, c, 50) < 0.67
    SIGNALS["atr_slope_high"] = lambda o, h, lo, c, v: (atr(h, lo, c, 14) - np.roll(atr(h, lo, c, 14), 5)) > 0
    SIGNALS["atr_slope_low"] = lambda o, h, lo, c, v: (atr(h, lo, c, 14) - np.roll(atr(h, lo, c, 14), 5)) < 0
    SIGNALS["atr_accel_high"] = lambda o, h, lo, c, v: _accel(atr(h, lo, c, 14)) > 0
    SIGNALS["atr_accel_low"] = lambda o, h, lo, c, v: _accel(atr(h, lo, c, 14)) < 0

def _pct(series, n):
    out = np.full(len(series), np.nan)
    for i in range(n, len(series)):
        w = series[i - n:i]
        if np.isnan(w).any():
            continue
        out[i] = (w < series[i]).mean()
    return out

def _accel(series):
    slope = series - np.roll(series, 5)
    return slope - np.roll(slope, 5)

_atr_derived()

# Bollinger (n=20, k=2.0)
def _boll():
    SIGNALS["bb_pctb_high"] = lambda o, h, lo, c, v: _pctb(c, 20, 2.0) > 0.8
    SIGNALS["bb_pctb_low"] = lambda o, h, lo, c, v: _pctb(c, 20, 2.0) < 0.2
    SIGNALS["bb_bw_high"] = lambda o, h, lo, c, v: zscore(_bw(c, 20, 2.0), 20) > 2.0
    SIGNALS["bb_bw_low"] = lambda o, h, lo, c, v: zscore(_bw(c, 20, 2.0), 20) < -2.0
    SIGNALS["bb_squeeze"] = lambda o, h, lo, c, v: _bw(c, 20, 2.0) < _pctile(_bw(c, 20, 2.0), 200, 0.1)
    SIGNALS["bb_break_high"] = lambda o, h, lo, c, v: c > bollinger(c, 20, 2.0)[1]
    SIGNALS["bb_break_low"] = lambda o, h, lo, c, v: c < bollinger(c, 20, 2.0)[2]
    SIGNALS["bb_pos_high"] = lambda o, h, lo, c, v: zscore(_pos(c, 20, 2.0), 20) > 2.0
    SIGNALS["bb_pos_low"] = lambda o, h, lo, c, v: zscore(_pos(c, 20, 2.0), 20) < -2.0
    SIGNALS["bb_z_high"] = lambda o, h, lo, c, v: zscore(c - bollinger(c, 20, 2.0)[0], 20) > 2.0
    SIGNALS["bb_z_low"] = lambda o, h, lo, c, v: zscore(c - bollinger(c, 20, 2.0)[0], 20) < -2.0
    SIGNALS["bb_slope_high"] = lambda o, h, lo, c, v: (bollinger(c, 20, 2.0)[0] - np.roll(bollinger(c, 20, 2.0)[0], 5)) > 0
    SIGNALS["bb_slope_low"] = lambda o, h, lo, c, v: (bollinger(c, 20, 2.0)[0] - np.roll(bollinger(c, 20, 2.0)[0], 5)) < 0
    SIGNALS["bb_curv_high"] = lambda o, h, lo, c, v: _curv(bollinger(c, 20, 2.0)[0]) > 0
    SIGNALS["bb_curv_low"] = lambda o, h, lo, c, v: _curv(bollinger(c, 20, 2.0)[0]) < 0
    SIGNALS["bb_accel_high"] = lambda o, h, lo, c, v: _accel(bollinger(c, 20, 2.0)[0]) > 0
    SIGNALS["bb_accel_low"] = lambda o, h, lo, c, v: _accel(bollinger(c, 20, 2.0)[0]) < 0
    SIGNALS["bb_rsi_high"] = lambda o, h, lo, c, v: _pctb(rsi(c, 14), 20, 2.0) > 0.8
    SIGNALS["bb_rsi_low"] = lambda o, h, lo, c, v: _pctb(rsi(c, 14), 20, 2.0) < 0.2
    SIGNALS["rsi_bb_high"] = lambda o, h, lo, c, v: rsi(_pctb(c, 20, 2.0), 14) > 70
    SIGNALS["rsi_bb_low"] = lambda o, h, lo, c, v: rsi(_pctb(c, 20, 2.0), 14) < 30
    SIGNALS["bb_adapt_z_high"] = lambda o, h, lo, c, v: zscore(c - _adapt_mid(c, 20), 20) > 2.0
    SIGNALS["bb_adapt_z_low"] = lambda o, h, lo, c, v: zscore(c - _adapt_mid(c, 20), 20) < -2.0
    SIGNALS["bb_resil_z_high"] = lambda o, h, lo, c, v: zscore(c - _resil_mid(c, 20), 20) > 2.0
    SIGNALS["bb_resil_z_low"] = lambda o, h, lo, c, v: zscore(c - _resil_mid(c, 20), 20) < -2.0
    SIGNALS["qband_z_high"] = lambda o, h, lo, c, v: zscore(c - quant_s(c, 20, 0.5), 20) > 2.0
    SIGNALS["qband_z_low"] = lambda o, h, lo, c, v: zscore(c - quant_s(c, 20, 0.5), 20) < -2.0
    SIGNALS["pband_z_high"] = lambda o, h, lo, c, v: zscore(c - _pband_mid(c, 20), 20) > 2.0
    SIGNALS["pband_z_low"] = lambda o, h, lo, c, v: zscore(c - _pband_mid(c, 20), 20) < -2.0

def _pctb(c, n, k):
    m, up, lo = bollinger(c, n, k)
    return (c - lo) / (up - lo)

def _bw(c, n, k):
    m, up, lo = bollinger(c, n, k)
    return (up - lo) / m

def _pos(c, n, k):
    m, up, lo = bollinger(c, n, k)
    return (c - m) / (up - lo)

def _pctile(series, n, q):
    out = np.full(len(series), np.nan)
    for i in range(n, len(series)):
        w = series[i - n:i]
        if np.isnan(w).any():
            continue
        out[i] = np.quantile(w, q)
    return out

def _curv(series):
    slope = series - np.roll(series, 5)
    return slope - np.roll(slope, 5)

def _adapt_mid(c, n):
    z = zscore(c, n)
    alpha = (2.0 / (n + 1)) * np.clip(np.abs(z), 0.1, 1.0)
    out = np.full(len(c), np.nan)
    out[0] = c[0]
    for i in range(1, len(c)):
        a = alpha[i] if not np.isnan(alpha[i]) else 2.0 / (n + 1)
        out[i] = a * c[i] + (1 - a) * out[i - 1]
    return out

def _resil_mid(c, n):
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = c[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.median(win)
    return out

def _pband_mid(c, n):
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = c[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.quantile(win, 0.5)
    return out

_boll()

# Keltner (n=20, mult=2.0)
def _kelt():
    SIGNALS["kc_pctk_high"] = lambda o, h, lo, c, v: _pctk(h, lo, c, 20, 2.0) > 0.8
    SIGNALS["kc_pctk_low"] = lambda o, h, lo, c, v: _pctk(h, lo, c, 20, 2.0) < 0.2
    SIGNALS["kc_bw_high"] = lambda o, h, lo, c, v: zscore(_kbw(h, lo, c, 20, 2.0), 20) > 2.0
    SIGNALS["kc_bw_low"] = lambda o, h, lo, c, v: zscore(_kbw(h, lo, c, 20, 2.0), 20) < -2.0
    SIGNALS["kc_squeeze"] = lambda o, h, lo, c, v: _kbw(h, lo, c, 20, 2.0) < _pctile(_kbw(h, lo, c, 20, 2.0), 200, 0.1)
    SIGNALS["kc_break_high"] = lambda o, h, lo, c, v: c > keltner(h, lo, c, 20, 2.0)[1]
    SIGNALS["kc_break_low"] = lambda o, h, lo, c, v: c < keltner(h, lo, c, 20, 2.0)[2]
    SIGNALS["kc_rev_high"] = lambda o, h, lo, c, v: (c > keltner(h, lo, c, 20, 2.0)[1]) & (c < keltner(h, lo, c, 20, 2.0)[0])
    SIGNALS["kc_rev_low"] = lambda o, h, lo, c, v: (c < keltner(h, lo, c, 20, 2.0)[2]) & (c > keltner(h, lo, c, 20, 2.0)[0])

def _pctk(h, lo, c, n, mult):
    mid, up, lo2 = keltner(h, lo, c, n, mult)
    return (c - lo2) / (up - lo2)

def _kbw(h, lo, c, n, mult):
    mid, up, lo2 = keltner(h, lo, c, n, mult)
    return (up - lo2) / mid

_kelt()

# Donchian (n=20)
def _donch():
    SIGNALS["donch_break_high"] = lambda o, h, lo, c, v: c > donchian(h, lo, 20)[0]
    SIGNALS["donch_break_low"] = lambda o, h, lo, c, v: c < donchian(h, lo, 20)[1]
    SIGNALS["donch_pos_high"] = lambda o, h, lo, c, v: zscore(_dpos(h, lo, c, 20), 20) > 2.0
    SIGNALS["donch_pos_low"] = lambda o, h, lo, c, v: zscore(_dpos(h, lo, c, 20), 20) < -2.0

def _dpos(h, lo, c, n):
    hh, ll = donchian(h, lo, n)
    return (c - ll) / (hh - ll)

_donch()

# Needs-other-data proxies
def _proxies():
    SIGNALS["chand_break_low"] = lambda o, h, lo, c, v: c < chandelier(h, lo, c, 22, 3.0)[0]
    SIGNALS["chand_break_high"] = lambda o, h, lo, c, v: c > chandelier(h, lo, c, 22, 3.0)[1]
    SIGNALS["chand_ch_high"] = lambda o, h, lo, c, v: zscore(_chpos(h, lo, c, 22, 3.0), 20) > 2.0
    SIGNALS["chand_ch_low"] = lambda o, h, lo, c, v: zscore(_chpos(h, lo, c, 22, 3.0), 20) < -2.0
    SIGNALS["kalman_z_high"] = lambda o, h, lo, c, v: zscore(c - kalman(c, 0.01)[0], 20) > 2.0
    SIGNALS["kalman_z_low"] = lambda o, h, lo, c, v: zscore(c - kalman(c, 0.01)[0], 20) < -2.0
    SIGNALS["atr_boot_z_high"] = lambda o, h, lo, c, v: zscore(_boot(h, lo, c), 20) > 2.0
    SIGNALS["atr_boot_z_low"] = lambda o, h, lo, c, v: zscore(_boot(h, lo, c), 20) < -2.0
    SIGNALS["atr_boot_pct_high"] = lambda o, h, lo, c, v: _pct(_boot(h, lo, c), 20) > 0.8
    SIGNALS["atr_boot_pct_low"] = lambda o, h, lo, c, v: _pct(_boot(h, lo, c), 20) < 0.2

def _chpos(h, lo, c, n, mult):
    ls, ss = chandelier(h, lo, c, n, mult)
    mid = (ls + ss) / 2.0
    width = ss - ls
    return (c - mid) / width

def _boot(h, lo, c):
    tr = np.full(len(c), np.nan)
    tr[0] = h[0] - lo[0]
    for i in range(1, len(c)):
        tr[i] = max(h[i] - lo[i], abs(h[i] - c[i - 1]), abs(lo[i] - c[i - 1]))
    return atr_bootstrap(tr, 14, 100)

_proxies()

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
        for name, fn in SIGNALS.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche12-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche12-sweep.csv")

if __name__ == "__main__":
    main()
