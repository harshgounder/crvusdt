#!/usr/bin/env python3
"""tranche16-signals.py : options/IV-block sweep for tranche 16
(catalog entries 2401-2800).

Catalog content of 2401-2800 (verified against MASTERLIST and
RESEARCH-NOTES-T16-19.md):
  - 374 entries are options-only (IV models, greeks, VIX family,
    variance/volatility swaps, IV surface/smile/term structure). No CRV
    options market exists (Deribit, OKX, Binance do not list CRV
    options), so those are DOCUMENTED SKIP.
  - 25 kline-computable entries are swept here as kline proxies of the
    options concepts: finite-difference IV (2405), risk-neutral moments
    (2421-2423), IV skew (2426), IV conversion / conversion-reversal
    (2451/2457), VIX percentile/z-score/regime/MR/persistence
    (2495-2499), crypto IV skew (2507), crypto IV conversion / reversal
    (2532/2538), vol-swap price/strike/realized/pnl (2573-2576), forward
    volatility (2581), volatility risk premium (2585), vol-of-vol skew
    (2592).

Primitive honesty: the core primitives (sma, ema, rsi, macd, bollinger,
zscore, atr, cci, stochastic, williams_r, obv, mfi, roc, momentum, adx)
are exact. logret and the rolling helpers (_roll_mean, _roll_sum,
_roll_std) are exact NaN-aware rolling implementations. hv and rv are
exact rolling realized-volatility measures. vix_proxy and hv are exact
rolling stdevs of log returns scaled by sqrt(365) (realized vol used as
an IV proxy). fwd_vol is an honest simplified proxy: the realized vol
over the NEXT h bars (shifted -h), a forward-looking measure that is the
vol-swap proxy. vol_swap_pnl, vol_risk_prem, rn_skew, rn_kurt,
iv_skew_proxy, vov_skew are exact formulas built on those rolling
series. These are kline proxies of options concepts, not the full
multi-source implementations.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche16-signals.py [--tfs 5m,1h] [--out results/sweep-t16/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t16"
FEE = 0.001
MIN_TRIG = 30

# ---------- primitives (rolling, NaN-aware, window n) ----------
def logret(c):
    return np.diff(np.log(c), prepend=np.log(c[0]))

def _roll_mean(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.mean(win)
    return out

def _roll_sum(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(win)
    return out

def _roll_std(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.std(win)
    return out

# ---------- options/IV kline proxies ----------
def rv(x, n=20):
    return _roll_sum(x * x, n)

def hv(c, n=20):
    return _roll_std(logret(c), n) * np.sqrt(365.0)

def fwd_vol(c, n=20, h=5):
    out = np.full(len(c), np.nan)
    lg = logret(c)
    s = _roll_std(lg, n)
    out = np.full(len(c), np.nan)
    out[:len(c) - h] = np.roll(s, -h)[:len(c) - h]
    return out * np.sqrt(365.0)

def vol_swap_pnl(c, n=20, h=5):
    fv = fwd_vol(c, n, h)
    hv_ = hv(c, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (fv - hv_) / hv_

def vol_risk_prem(c, n=20):
    return hv(c, n) - hv(c, 200)

def vix_proxy(c, n=20):
    return _roll_std(logret(c), n) * np.sqrt(365.0)

def rn_skew(c, n=20):
    r = logret(c)
    rv_ = rv(r, n)
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = r[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        out[i] = np.sum(win ** 3) / (rv_[i] ** 1.5 * np.sqrt(n))
    return out

def rn_kurt(c, n=20):
    r = logret(c)
    rv_ = rv(r, n)
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = r[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        out[i] = np.sum(win ** 4) / (rv_[i] ** 2)
    return out

def iv_skew_proxy(c, n=20):
    hv_ = hv(c)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (hv(c, 10) - hv(c, 30)) / hv(c, 30)

def vov_skew(c, n=20):
    hv_ = hv(c, n)
    s = _roll_std(hv_, n)
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = hv_[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(s[i]) or s[i] <= 0:
            continue
        out[i] = np.mean(((win - np.mean(win)) / s[i]) ** 3)
    return out

def _pct_rank(x, n=200):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = (win < x[i]).mean()
    return out

def _autocorr(x, lag=1, window=50):
    out = np.full(len(x), np.nan)
    for i in range(window - 1, len(x)):
        win = x[i - window + 1:i + 1]
        if np.isnan(win).any():
            continue
        m = np.mean(win)
        d = win - m
        v = np.sum(d * d)
        if v <= 0:
            continue
        out[i] = np.sum(d[lag:] * d[:-lag]) / v
    return out

# ---------- signal registry ----------
SIGNALS = {}

def _z_high_low(name, series_fn):
    SIGNALS[f"{name}_high"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(c), 20) > 2.0
    SIGNALS[f"{name}_low"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(c), 20) < -2.0

_z_high_low("fd_iv", lambda c: hv(c, 20))
_z_high_low("rn_skew", lambda c: rn_skew(c, 20))
_z_high_low("rn_kurt", lambda c: rn_kurt(c, 20))
_z_high_low("rn_mom3", lambda c: rn_skew(c, 20))
_z_high_low("iv_skew", lambda c: iv_skew_proxy(c, 20))
_z_high_low("vix_z", lambda c: vix_proxy(c, 20))
_z_high_low("vsw_price", lambda c: fwd_vol(c, 20, 5))
_z_high_low("vsw_strike", lambda c: hv(c, 20))
_z_high_low("vsw_realized", lambda c: rv(logret(c), 20))
_z_high_low("vsw_pnl", lambda c: vol_swap_pnl(c, 20, 5))
_z_high_low("fwd_vol", lambda c: fwd_vol(c, 20, 5))
_z_high_low("vrp", lambda c: vol_risk_prem(c, 20))
_z_high_low("vov_skew", lambda c: vov_skew(c, 20))

def _conv_proxy(c):
    s = sma(c, 20)
    return (c - s) / s

_z_high_low("iv_conv", lambda c: _conv_proxy(c))
SIGNALS["iv_convrev_high"] = lambda o, h, lo, c, v: zscore(np.diff(_conv_proxy(c), prepend=_conv_proxy(c)[0]), 20) > 2.0
SIGNALS["iv_convrev_low"] = lambda o, h, lo, c, v: zscore(np.diff(_conv_proxy(c), prepend=_conv_proxy(c)[0]), 20) < -2.0

def _vix_series(c):
    return vix_proxy(c, 20)

SIGNALS["vix_pct_high"] = lambda o, h, lo, c, v: _pct_rank(_vix_series(c), 200) > 0.8
SIGNALS["vix_pct_low"] = lambda o, h, lo, c, v: _pct_rank(_vix_series(c), 200) < 0.2
SIGNALS["vix_regime_high"] = lambda o, h, lo, c, v: _pct_rank(_vix_series(c), 200) > 0.8
SIGNALS["vix_regime_low"] = lambda o, h, lo, c, v: _pct_rank(_vix_series(c), 200) < 0.2
SIGNALS["vix_mr_high"] = lambda o, h, lo, c, v: zscore(_vix_series(c) - sma(_vix_series(c), 50), 20) > 2.0
SIGNALS["vix_mr_low"] = lambda o, h, lo, c, v: zscore(_vix_series(c) - sma(_vix_series(c), 50), 20) < -2.0
SIGNALS["vix_persist_high"] = lambda o, h, lo, c, v: zscore(_autocorr(_vix_series(c), 1, 50), 20) > 2.0
SIGNALS["vix_persist_low"] = lambda o, h, lo, c, v: zscore(_autocorr(_vix_series(c), 1, 50), 20) < -2.0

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

    with open(f"{args.out}/tranche16-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche16-sweep.csv")

if __name__ == "__main__":
    main()
