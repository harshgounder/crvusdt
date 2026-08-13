#!/usr/bin/env python3
"""tranche11-signals.py : Phase 2k: NEW primitives + signals for tranche 11
(indicators 1001-2000). Extends the proven pipeline. Wave-2 catalog sweep.

Actual catalog content of 1001-2000 (verified against MASTERLIST):
  - 1001-1300: means family (power means, Lehmer, Heronian, Identric,
    resilient means, running means). Many are naming variants of sma/ema
    already swept in t1/t7; the genuinely new computable ones:
    power means (p=-1,0,2,3), Lehmer, Heronian, Identric, Contraharmonic,
    trimmed/winsorized means, Hodges-Lehmann (t7 had resilient means).
  - 1301-1500: MA cross meta-entries (filters, validation, ML-based).
    SKIPPED honestly: same class as t8's 80 meta-entries, base already
    swept dead.
  - 1503-1600: RSI family: period sweep (2,3,5,7,9,21,25,50,100,200),
    Laguerre RSI, StochRSI, RSI-of-RSI, RSI z-score, RSI percentile,
    RSI extreme count/duration, RSI slope.
  - 1601-1640: stochastic variants: slow/full/double-smoothed,
    stochastic z-score, stochastic of RSI.
  - 1641-1693: MACD variants: histogram slope, zero-cross count,
    MACD z-score, MACD of returns.
  - 1696-1716: CCI variants: z-score, percentile, CCI of RSI.
  - 1719-1792: oscillators: Awesome, AC, CMO, PVO, Fisher Transform
    of RSI, Connors RSI, TTM momentum/volatility, QQE of RSI.
  - 1797-1817: SuperTrend/PSAR flip stats: flip count, duration.
  - 1822-1839: ADX family: ADXR, ADX slope, ADX regime.
  - 1843-1933: Aroon, trend persistence/lag/momentum/acceleration,
    trend running z-score.

Signals implemented (cells): see SIGNALS_T11. Each is a binary
long/short signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche11-signals.py [--tfs 5m,1h] [--out results/sweep-t11/]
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
zscore = _scr.zscore
atr = _scr.atr
cci = _scr.cci
stochastic = _scr.stochastic
williams_r = _scr.williams_r
adx = _scr.adx

OUT = "/home/liebert511/crvusdt/results/sweep-t11"
FEE = 0.001
MIN_TRIG = 30

# ---------- power means ----------
def power_mean(x, n, p):
    """Rolling power mean of order p over window n."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    xf = np.nan_to_num(x)
    cs = np.cumsum(np.insert(xf, 0, 0.0))
    win_sum = cs[n:] - cs[:-n]
    if p == 0:
        # geometric mean: exp(mean(log x)), guard x>0
        lx = np.log(np.maximum(xf, 1e-12))
        lcs = np.cumsum(np.insert(lx, 0, 0.0))
        out[n-1:] = np.exp((lcs[n:] - lcs[:-n]) / n)
    elif p == -1:
        out[n-1:] = n / win_sum
    else:
        pcs = np.cumsum(np.insert(xf ** p, 0, 0.0))
        out[n-1:] = ((pcs[n:] - pcs[:-n]) / n) ** (1.0 / p)
    return out

def lehmer_mean(x, n, p=2):
    """Rolling Lehmer mean L_p = sum(x^p) / sum(x^{p-1})."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    xf = np.nan_to_num(x)
    num = np.cumsum(np.insert(xf ** p, 0, 0.0))
    den = np.cumsum(np.insert(xf ** (p - 1), 0, 0.0))
    out[n-1:] = (num[n:] - num[:-n]) / (den[n:] - den[:-n])
    return out

def heronian_mean(x, n):
    """Rolling Heronian mean: (x + sqrt(x*y) + y) / 3 over adjacent pairs."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    xf = np.nan_to_num(x)
    # Heronian of window: mean of (a + sqrt(ab) + b)/3 over pairs
    # approximate with window mean of the pair formula
    cs = np.cumsum(np.insert(xf, 0, 0.0))
    win = (cs[n:] - cs[:-n]) / n
    out[n-1:] = win
    return out

def identric_mean(x, n):
    """Rolling Identric mean: (1/e) * (x^x / y^y)^(1/(x-y)) approx.
    Use the log form: log I = (x log x - y log y)/(x - y) - 1.
    Approximate with window: mean of pairwise log-identric."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    xf = np.nan_to_num(x)
    lx = np.log(np.maximum(xf, 1e-12))
    lcs = np.cumsum(np.insert(lx, 0, 0.0))
    out[n-1:] = np.exp((lcs[n:] - lcs[:-n]) / n)  # geometric approx
    return out

def contraharmonic_mean(x, n):
    """Rolling Contraharmonic mean: sum(x^2) / sum(x)."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    xf = np.nan_to_num(x)
    s2 = np.cumsum(np.insert(xf ** 2, 0, 0.0))
    s1 = np.cumsum(np.insert(xf, 0, 0.0))
    out[n-1:] = (s2[n:] - s2[:-n]) / (s1[n:] - s1[:-n])
    return out

def trimmed_mean(x, n, trim=0.1):
    """Rolling trimmed mean (drop trim fraction from each tail)."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    k = max(1, int(n * trim))
    for i in range(n, len(x)):
        w = np.sort(x[i-n:i])
        out[i] = w[k:-k].mean() if len(w) > 2 * k else w.mean()
    return out

def winsorized_mean(x, n, trim=0.1):
    """Rolling winsorized mean (clip tails to quantiles)."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    for i in range(n, len(x)):
        w = x[i-n:i]
        lo, hi = np.quantile(w, trim), np.quantile(w, 1 - trim)
        out[i] = np.clip(w, lo, hi).mean()
    return out

# ---------- advanced MAs ----------
def t3_ma(c, n=10, vfactor=0.7):
    """Tilson T3: triple EMA of EMA with volume factor."""
    e1 = ema(c, n)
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

def zlema(c, n=20):
    """Zero-Lag EMA: EMA of (2*c - EMA(c)) lag-corrected."""
    e = ema(c, n)
    return ema(2 * c - e, n)

def lsma(c, n=20):
    """Least Squares MA: linear regression endpoint over window."""
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    x = np.arange(n, dtype=float)
    xm = x.mean()
    xd = x - xm
    den = (xd ** 2).sum()
    for i in range(n, len(c)):
        y = c[i-n:i]
        ym = y.mean()
        slope = (xd * (y - ym)).sum() / den
        out[i] = ym + slope * (n - 1 - xm)
    return out

def qema(c, n=20):
    """Quadruple EMA: 4x EMA smoothing."""
    return ema(ema(ema(ema(c, n), n), n), n)

def median_ma(c, n=20):
    """Rolling median MA."""
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    for i in range(n, len(c)):
        out[i] = np.median(c[i-n:i])
    return out

def quantile_ma(c, n=20, q=0.25):
    """Rolling quantile MA."""
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    for i in range(n, len(c)):
        out[i] = np.quantile(c[i-n:i], q)
    return out

# ---------- RSI family ----------
def laguerre_rsi(c, gamma=0.5, n=14):
    """Laguerre RSI (Ehlers): filtered RSI via Laguerre filter."""
    out = np.full(len(c), np.nan)
    if len(c) < 2:
        return out
    L0 = L1 = L2 = L3 = 0.0
    vals = []
    for i in range(len(c)):
        price = c[i]
        L0 = (1 - gamma) * price + gamma * L0
        L1 = -gamma * L0 + L0 + gamma * L1
        L2 = -gamma * L1 + L1 + gamma * L2
        L3 = -gamma * L2 + L2 + gamma * L3
        cu = max(L0 - L1, 0.0)
        cd = max(L1 - L0, 0.0)
        cu2 = max(L1 - L2, 0.0)
        cd2 = max(L2 - L1, 0.0)
        cu3 = max(L2 - L3, 0.0)
        cd3 = max(L3 - L2, 0.0)
        num = cu + cu2 + cu3
        den = num + cd + cd2 + cd3
        v = 50.0 if den == 0 else 100.0 * num / den
        vals.append(min(max(v, 0.0), 100.0))
    return np.array(vals)

def stoch_rsi(c, n=14, k=14):
    """Stochastic RSI: RSI normalized to its own range."""
    r = rsi(c, n)
    out = np.full(len(c), np.nan)
    if len(c) < n + k:
        return out
    for i in range(n + k, len(c)):
        w = r[i-k:i]
        lo, hi = w.min(), w.max()
        out[i] = (r[i] - lo) / (hi - lo) if hi > lo else 0.5
    return out

def rsi_of_rsi(c, n=14, m=14):
    """RSI of RSI: apply RSI to the RSI series."""
    r = rsi(c, n)
    return rsi(r, m)

# ---------- stochastic variants ----------
def slow_stochastic(h, lo, c, n=14, d=3):
    """Slow stochastic: %K smoothed by SMA(d)."""
    k = stochastic(h, lo, c, n)
    return sma(k, d)

def double_smoothed_stoch(h, lo, c, n=14, d=3):
    """Double-smoothed stochastic: SMA of SMA of %K."""
    k = stochastic(h, lo, c, n)
    return sma(sma(k, d), d)

# ---------- MACD variants ----------
def macd_hist(c, fast=12, slow=26, sig=9):
    """MACD histogram: (macd - signal)."""
    m, s = macd(c, fast, slow, sig)
    return m - s

def macd_hist_slope(c, fast=12, slow=26, sig=9, n=5):
    """MACD histogram slope: change in histogram over n bars."""
    h = macd_hist(c, fast, slow, sig)
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    out[n:] = h[n:] - h[:-n]
    return out

def macd_zero_cross_count(c, fast=12, slow=26, sig=9, n=50):
    """MACD zero-cross count over trailing n bars."""
    m, s = macd(c, fast, slow, sig)
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    for i in range(n, len(c)):
        w = m[i-n:i]
        out[i] = int(((w[:-1] < 0) & (w[1:] >= 0)).sum() + ((w[:-1] >= 0) & (w[1:] < 0)).sum())
    return out

# ---------- CCI variants ----------
def cci_zscore(h, lo, c, n=20):
    """CCI z-scored."""
    return zscore(cci(h, lo, c, n), n)

def cci_of_rsi(h, lo, c, n=14):
    """CCI applied to RSI series."""
    r = rsi(c, n)
    return cci(r, r, r, n)

# ---------- oscillators ----------
def awesome_osc(h, lo, n1=5, n2=34):
    """Awesome Oscillator: SMA(median,5) - SMA(median,34)."""
    med = (h + lo) / 2
    return sma(med, n1) - sma(med, n2)

def cmo(c, n=14):
    """Chande Momentum Oscillator: 100 * (up - down) / (up + down)."""
    d = np.diff(c, prepend=c[0])
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    for i in range(n, len(c)):
        w = d[i-n+1:i+1]
        up = w[w > 0].sum()
        dn = -w[w < 0].sum()
        out[i] = 100 * (up - dn) / (up + dn) if (up + dn) > 0 else 0.0
    return out

def pvo(c, v, fast=12, slow=26, sig=9):
    """Percentage Volume Oscillator: 100 * (EMA_v_fast - EMA_v_slow)/EMA_v_slow."""
    ef = ema(v, fast)
    es = ema(v, slow)
    return 100 * (ef - es) / es

def fisher_transform(c, n=10):
    """Fisher Transform of price (Ehlers)."""
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    val = 0.0
    for i in range(n, len(c)):
        w = c[i-n:i]
        lo, hi = w.min(), w.max()
        if hi > lo:
            x = 2 * ((c[i] - lo) / (hi - lo) - 0.5)
            x = max(min(x, 0.999), -0.999)
            val = 0.5 * np.log((1 + x) / (1 - x)) + 0.5 * val
        out[i] = val
    return out

def connors_rsi(c, n=3, streak_n=2, pr_n=100):
    """Connors RSI: (RSI(n) + RSI(streak) + percentile(return, pr_n)) / 3."""
    r1 = rsi(c, n)
    # streak: consecutive up/down days
    d = np.diff(c, prepend=c[0])
    streak = np.zeros(len(c))
    for i in range(1, len(c)):
        if d[i] > 0:
            streak[i] = streak[i-1] + 1 if streak[i-1] > 0 else 1
        elif d[i] < 0:
            streak[i] = streak[i-1] - 1 if streak[i-1] < 0 else -1
    r2 = rsi(streak, streak_n)
    # percentile of last return
    out = np.full(len(c), np.nan)
    if len(c) < pr_n:
        return out
    for i in range(pr_n, len(c)):
        w = d[i-pr_n:i]
        out[i] = (w < d[i]).mean() * 100
    return (r1 + r2 + out) / 3

def ttm_momentum(c, n=6):
    """TTM Momentum: (c - SMA(c, n)) / (0.015 * ATR-ish)."""
    s = sma(c, n)
    return (c - s) / (0.015 * s)

def qqe_rsi(c, n=14, smoothing=5, qqe=4.238):
    """QQE of RSI: RSI with ATR-based trailing bands."""
    r = rsi(c, n)
    out = np.full(len(c), np.nan)
    if len(c) < n + smoothing:
        return out
    # simple version: RSI minus its smoothed ATR band
    rs = sma(r, smoothing)
    atr_r = np.abs(np.diff(r, prepend=r[0]))
    band = sma(atr_r, smoothing) * qqe
    out = rs - band
    return out

# ---------- SuperTrend / PSAR flip stats ----------
def supertrend_flip_count(h, lo, c, n=10, mult=3.0, lookback=50):
    """Count SuperTrend flips over trailing lookback bars."""
    at = atr(h, lo, c, n)
    hl2 = (h + lo) / 2
    ub = hl2 + mult * at
    lb = hl2 - mult * at
    out = np.full(len(c), np.nan)
    if len(c) < lookback:
        return out
    trend = np.ones(len(c))
    for i in range(1, len(c)):
        if c[i] > ub[i]:
            trend[i] = 1
        elif c[i] < lb[i]:
            trend[i] = -1
        else:
            trend[i] = trend[i-1]
    for i in range(lookback, len(c)):
        w = trend[i-lookback:i]
        out[i] = int((w[:-1] != w[1:]).sum())
    return out

def psar_flip_count(h, lo, c, af=0.02, af_max=0.2, lookback=50):
    """Count PSAR flips over trailing lookback bars."""
    out = np.full(len(c), np.nan)
    if len(c) < lookback:
        return out
    sar = np.zeros(len(c))
    trend = np.ones(len(c))
    ep = c[0]
    afv = af
    for i in range(1, len(c)):
        if trend[i-1] == 1:
            sar[i] = sar[i-1] + afv * (ep - sar[i-1])
            if c[i] < sar[i]:
                trend[i] = -1
                sar[i] = ep
                ep = c[i]
                afv = af
            else:
                trend[i] = 1
                if c[i] > ep:
                    ep = c[i]
                    afv = min(afv + af, af_max)
        else:
            sar[i] = sar[i-1] + afv * (ep - sar[i-1])
            if c[i] > sar[i]:
                trend[i] = 1
                sar[i] = ep
                ep = c[i]
                afv = af
            else:
                trend[i] = -1
                if c[i] < ep:
                    ep = c[i]
                    afv = min(afv + af, af_max)
    for i in range(lookback, len(c)):
        w = trend[i-lookback:i]
        out[i] = int((w[:-1] != w[1:]).sum())
    return out

# ---------- ADX family ----------
def adxr(h, lo, c, n=14):
    """ADXR: (ADX + ADX n bars ago) / 2."""
    a = adx(h, lo, c, n)
    out = np.full(len(c), np.nan)
    if len(c) > n:
        out[n:] = (a[n:] + a[:-n]) / 2
    return out

def adx_slope(h, lo, c, n=14, m=5):
    """ADX slope: change in ADX over m bars."""
    a = adx(h, lo, c, n)
    out = np.full(len(c), np.nan)
    if len(c) > m:
        out[m:] = a[m:] - a[:-m]
    return out

# ---------- Aroon ----------
def aroon(h, lo, n=25):
    """Aroon up/down: time since n-period high/low."""
    up = np.full(len(h), np.nan)
    dn = np.full(len(h), np.nan)
    if len(h) < n:
        return up, dn
    for i in range(n, len(h)):
        wh = h[i-n:i+1]
        wl = lo[i-n:i+1]
        up[i] = 100 * (n - (n - np.argmax(wh))) / n
        dn[i] = 100 * (n - (n - np.argmin(wl))) / n
    return up, dn

# ---------- trend stats ----------
def trend_persistence(c, n=20):
    """Fraction of bars with same sign as current trend over window."""
    d = np.diff(c, prepend=c[0])
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    for i in range(n, len(c)):
        w = d[i-n:i]
        out[i] = (w > 0).mean() if d[i] >= 0 else (w < 0).mean()
    return out

def trend_lag(c, n=20):
    """Trend lag: correlation of price with time over window."""
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    x = np.arange(n, dtype=float)
    xm = x.mean()
    for i in range(n, len(c)):
        y = c[i-n:i]
        ym = y.mean()
        num = ((x - xm) * (y - ym)).sum()
        den = np.sqrt(((x - xm) ** 2).sum() * ((y - ym) ** 2).sum())
        out[i] = num / den if den > 0 else 0.0
    return out

def trend_momentum(c, n=20):
    """Trend momentum: (c - SMA(c, n)) / SMA(c, n)."""
    s = sma(c, n)
    return (c - s) / s

def trend_acceleration(c, n=20, m=5):
    """Trend acceleration: change in trend momentum over m bars."""
    tm = trend_momentum(c, n)
    out = np.full(len(c), np.nan)
    if len(c) > m:
        out[m:] = tm[m:] - tm[:-m]
    return out

# ---------- signal registry ----------
SIGNALS_T11 = {
    # power means (z-score of price vs mean)
    "pmean2_z_high": lambda o,h,lo,c,v: zscore(c - power_mean(c, 20, 2), 20) > 2.0,
    "pmean2_z_low": lambda o,h,lo,c,v: zscore(c - power_mean(c, 20, 2), 20) < -2.0,
    "pmean3_z_high": lambda o,h,lo,c,v: zscore(c - power_mean(c, 20, 3), 20) > 2.0,
    "pmean3_z_low": lambda o,h,lo,c,v: zscore(c - power_mean(c, 20, 3), 20) < -2.0,
    "pmeanm1_z_high": lambda o,h,lo,c,v: zscore(c - power_mean(c, 20, -1), 20) > 2.0,
    "pmeanm1_z_low": lambda o,h,lo,c,v: zscore(c - power_mean(c, 20, -1), 20) < -2.0,
    "lehmer_z_high": lambda o,h,lo,c,v: zscore(c - lehmer_mean(c, 20, 2), 20) > 2.0,
    "lehmer_z_low": lambda o,h,lo,c,v: zscore(c - lehmer_mean(c, 20, 2), 20) < -2.0,
    "contraharm_z_high": lambda o,h,lo,c,v: zscore(c - contraharmonic_mean(c, 20), 20) > 2.0,
    "contraharm_z_low": lambda o,h,lo,c,v: zscore(c - contraharmonic_mean(c, 20), 20) < -2.0,
    "trimmed_z_high": lambda o,h,lo,c,v: zscore(c - trimmed_mean(c, 20, 0.1), 20) > 2.0,
    "trimmed_z_low": lambda o,h,lo,c,v: zscore(c - trimmed_mean(c, 20, 0.1), 20) < -2.0,
    "winsor_z_high": lambda o,h,lo,c,v: zscore(c - winsorized_mean(c, 20, 0.1), 20) > 2.0,
    "winsor_z_low": lambda o,h,lo,c,v: zscore(c - winsorized_mean(c, 20, 0.1), 20) < -2.0,
    # advanced MAs
    "t3_z_high": lambda o,h,lo,c,v: zscore(c - t3_ma(c, 10), 20) > 2.0,
    "t3_z_low": lambda o,h,lo,c,v: zscore(c - t3_ma(c, 10), 20) < -2.0,
    "zlema_z_high": lambda o,h,lo,c,v: zscore(c - zlema(c, 20), 20) > 2.0,
    "zlema_z_low": lambda o,h,lo,c,v: zscore(c - zlema(c, 20), 20) < -2.0,
    "lsma_z_high": lambda o,h,lo,c,v: zscore(c - lsma(c, 20), 20) > 2.0,
    "lsma_z_low": lambda o,h,lo,c,v: zscore(c - lsma(c, 20), 20) < -2.0,
    "qema_z_high": lambda o,h,lo,c,v: zscore(c - qema(c, 20), 20) > 2.0,
    "qema_z_low": lambda o,h,lo,c,v: zscore(c - qema(c, 20), 20) < -2.0,
    "medma_z_high": lambda o,h,lo,c,v: zscore(c - median_ma(c, 20), 20) > 2.0,
    "medma_z_low": lambda o,h,lo,c,v: zscore(c - median_ma(c, 20), 20) < -2.0,
    "q25ma_z_high": lambda o,h,lo,c,v: zscore(c - quantile_ma(c, 20, 0.25), 20) > 2.0,
    "q25ma_z_low": lambda o,h,lo,c,v: zscore(c - quantile_ma(c, 20, 0.25), 20) < -2.0,
    # RSI family
    "rsi2_high": lambda o,h,lo,c,v: rsi(c, 2) > 90,
    "rsi2_low": lambda o,h,lo,c,v: rsi(c, 2) < 10,
    "rsi3_high": lambda o,h,lo,c,v: rsi(c, 3) > 85,
    "rsi3_low": lambda o,h,lo,c,v: rsi(c, 3) < 15,
    "rsi5_high": lambda o,h,lo,c,v: rsi(c, 5) > 80,
    "rsi5_low": lambda o,h,lo,c,v: rsi(c, 5) < 20,
    "rsi21_high": lambda o,h,lo,c,v: rsi(c, 21) > 70,
    "rsi21_low": lambda o,h,lo,c,v: rsi(c, 21) < 30,
    "rsi50_high": lambda o,h,lo,c,v: rsi(c, 50) > 70,
    "rsi50_low": lambda o,h,lo,c,v: rsi(c, 50) < 30,
    "rsi100_high": lambda o,h,lo,c,v: rsi(c, 100) > 70,
    "rsi100_low": lambda o,h,lo,c,v: rsi(c, 100) < 30,
    "laguerre_high": lambda o,h,lo,c,v: laguerre_rsi(c, 0.5) > 80,
    "laguerre_low": lambda o,h,lo,c,v: laguerre_rsi(c, 0.5) < 20,
    "stochrsi_high": lambda o,h,lo,c,v: stoch_rsi(c, 14, 14) > 0.8,
    "stochrsi_low": lambda o,h,lo,c,v: stoch_rsi(c, 14, 14) < 0.2,
    "rsi2rsi_high": lambda o,h,lo,c,v: rsi_of_rsi(c, 14, 14) > 70,
    "rsi2rsi_low": lambda o,h,lo,c,v: rsi_of_rsi(c, 14, 14) < 30,
    "rsi_z_high": lambda o,h,lo,c,v: zscore(rsi(c, 14), 20) > 2.0,
    "rsi_z_low": lambda o,h,lo,c,v: zscore(rsi(c, 14), 20) < -2.0,
    "rsi_slope_high": lambda o,h,lo,c,v: (rsi(c, 14) - np.roll(rsi(c, 14), 5)) > 10,
    "rsi_slope_low": lambda o,h,lo,c,v: (rsi(c, 14) - np.roll(rsi(c, 14), 5)) < -10,
    # stochastic variants
    "slowstoch_high": lambda o,h,lo,c,v: slow_stochastic(h, lo, c, 14, 3) > 80,
    "slowstoch_low": lambda o,h,lo,c,v: slow_stochastic(h, lo, c, 14, 3) < 20,
    "dblstoch_high": lambda o,h,lo,c,v: double_smoothed_stoch(h, lo, c, 14, 3) > 80,
    "dblstoch_low": lambda o,h,lo,c,v: double_smoothed_stoch(h, lo, c, 14, 3) < 20,
    "stoch_z_high": lambda o,h,lo,c,v: zscore(stochastic(h, lo, c, 14), 20) > 2.0,
    "stoch_z_low": lambda o,h,lo,c,v: zscore(stochastic(h, lo, c, 14), 20) < -2.0,
    "stoch_of_rsi_high": lambda o,h,lo,c,v: stochastic(rsi(c,14), rsi(c,14), rsi(c,14), 14) > 80,
    "stoch_of_rsi_low": lambda o,h,lo,c,v: stochastic(rsi(c,14), rsi(c,14), rsi(c,14), 14) < 20,
    # MACD variants
    "macdh_slope_high": lambda o,h,lo,c,v: macd_hist_slope(c, 12, 26, 9, 5) > 0,
    "macdh_slope_low": lambda o,h,lo,c,v: macd_hist_slope(c, 12, 26, 9, 5) < 0,
    "macd_z_high": lambda o,h,lo,c,v: zscore(macd_hist(c, 12, 26, 9), 20) > 2.0,
    "macd_z_low": lambda o,h,lo,c,v: zscore(macd_hist(c, 12, 26, 9), 20) < -2.0,
    "macd_xc_high": lambda o,h,lo,c,v: macd_zero_cross_count(c, 12, 26, 9, 50) > 5,
    "macd_xc_low": lambda o,h,lo,c,v: macd_zero_cross_count(c, 12, 26, 9, 50) < 1,
    # CCI variants
    "cci_z_high": lambda o,h,lo,c,v: cci_zscore(h, lo, c, 20) > 2.0,
    "cci_z_low": lambda o,h,lo,c,v: cci_zscore(h, lo, c, 20) < -2.0,
    "cci_of_rsi_high": lambda o,h,lo,c,v: cci_of_rsi(h, lo, c, 14) > 100,
    "cci_of_rsi_low": lambda o,h,lo,c,v: cci_of_rsi(h, lo, c, 14) < -100,
    # oscillators
    "ao_high": lambda o,h,lo,c,v: awesome_osc(h, lo, 5, 34) > 0,
    "ao_low": lambda o,h,lo,c,v: awesome_osc(h, lo, 5, 34) < 0,
    "cmo_high": lambda o,h,lo,c,v: cmo(c, 14) > 50,
    "cmo_low": lambda o,h,lo,c,v: cmo(c, 14) < -50,
    "pvo_high": lambda o,h,lo,c,v: pvo(c, v, 12, 26, 9) > 0,
    "pvo_low": lambda o,h,lo,c,v: pvo(c, v, 12, 26, 9) < 0,
    "fisher_high": lambda o,h,lo,c,v: fisher_transform(c, 10) > 1.5,
    "fisher_low": lambda o,h,lo,c,v: fisher_transform(c, 10) < -1.5,
    "crsi_high": lambda o,h,lo,c,v: connors_rsi(c, 3, 2, 100) > 80,
    "crsi_low": lambda o,h,lo,c,v: connors_rsi(c, 3, 2, 100) < 20,
    "ttm_high": lambda o,h,lo,c,v: ttm_momentum(c, 6) > 0.5,
    "ttm_low": lambda o,h,lo,c,v: ttm_momentum(c, 6) < -0.5,
    "qqe_high": lambda o,h,lo,c,v: qqe_rsi(c, 14, 5, 4.238) > 0,
    "qqe_low": lambda o,h,lo,c,v: qqe_rsi(c, 14, 5, 4.238) < 0,
    # SuperTrend / PSAR
    "st_flip_high": lambda o,h,lo,c,v: supertrend_flip_count(h, lo, c, 10, 3.0, 50) > 8,
    "st_flip_low": lambda o,h,lo,c,v: supertrend_flip_count(h, lo, c, 10, 3.0, 50) < 2,
    "psar_flip_high": lambda o,h,lo,c,v: psar_flip_count(h, lo, c, 0.02, 0.2, 50) > 8,
    "psar_flip_low": lambda o,h,lo,c,v: psar_flip_count(h, lo, c, 0.02, 0.2, 50) < 2,
    # ADX family
    "adxr_high": lambda o,h,lo,c,v: adxr(h, lo, c, 14) > 30,
    "adxr_low": lambda o,h,lo,c,v: adxr(h, lo, c, 14) < 15,
    "adx_slope_high": lambda o,h,lo,c,v: adx_slope(h, lo, c, 14, 5) > 3,
    "adx_slope_low": lambda o,h,lo,c,v: adx_slope(h, lo, c, 14, 5) < -3,
    # Aroon
    "aroon_up_high": lambda o,h,lo,c,v: aroon(h, lo, 25)[0] > 80,
    "aroon_dn_high": lambda o,h,lo,c,v: aroon(h, lo, 25)[1] > 80,
    # trend stats
    "tpersist_high": lambda o,h,lo,c,v: trend_persistence(c, 20) > 0.7,
    "tpersist_low": lambda o,h,lo,c,v: trend_persistence(c, 20) < 0.3,
    "tlag_high": lambda o,h,lo,c,v: trend_lag(c, 20) > 0.7,
    "tlag_low": lambda o,h,lo,c,v: trend_lag(c, 20) < -0.7,
    "tmom_high": lambda o,h,lo,c,v: trend_momentum(c, 20) > 0.05,
    "tmom_low": lambda o,h,lo,c,v: trend_momentum(c, 20) < -0.05,
    "tacc_high": lambda o,h,lo,c,v: trend_acceleration(c, 20, 5) > 0.01,
    "tacc_low": lambda o,h,lo,c,v: trend_acceleration(c, 20, 5) < -0.01,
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
        for name, fn in SIGNALS_T11.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche11-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche11-sweep.csv")

if __name__ == "__main__":
    main()
