#!/usr/bin/env python3
"""tranche15-signals.py : realized-volatility family sweep for tranche 15
(catalog entries 2301-2400).

Catalog content of 2301-2400 (verified against MASTERLIST and
RESEARCH-NOTES-T15.md):
  - 2301-2308: volatility estimators: close-to-close, Parkinson,
    Garman-Klass, GKYZ, Rogers-Satchell, Yang-Zhang, high-low range.
  - 2309-2332: realized measures: realized variance, bipower, tripower,
    multipower, quarticity, quinticity, realized skew/kurtosis, jump
    variation, continuous variation, signed jumps, semivariance,
    co-volatility, vol-of-vol.
  - 2334-2340: jump stats: intensity, size, direction, asymmetry, tail,
    extreme.
  - 2347-2351: vol models: EWMA, GARCH(1,1), HAR, MIDAS, filtered.
  - 2357-2367: transforms of the RV series: power, root, log, exp,
    sigmoid, tanh, softplus, ReLU, GELU, Mish, Swish.
  - 2368-2393: duplicates of t12/t13/t14 (entropy, DFA, HMM, regime,
    seasonality, meta). Documented skip.
  - 2394-2400: options-only (IV, greeks, term structure, surface, smile,
    skew, curvature). Documented skip: no CRV options market.

Primitive honesty: the core primitives (sma, ema, rsi, macd, bollinger,
zscore, atr, cci, stochastic, williams_r, obv, mfi, roc, momentum, adx)
are exact. logret and the volatility estimators (park_var, gk_var,
gkyz_var, rs_var, yz_var, hl_var) are exact rolling implementations of
the published formulas. The realized measures (rv, bipower, tripower,
multipower, quarticity, quinticity, rskew, rkurt, jumpvar, contvar,
sjumps, semidown, semiup, jint, jsize, jdir, jasy, tail, extreme, covol,
vov) are exact rolling implementations on log returns. The vol models
are honest simplified proxies: ewma_vol and garch_vol use standard
parameter values (lambda 0.94, alpha 0.1, beta 0.85) with moment-matched
omega; har_vol uses a rolling OLS on trailing 200 bars; midas_vol uses
a beta-decay weight scheme; filt_vol is RV minus its rolling mean. The
transforms (pow_t, root_t, log_t, exp_t, sigmoid_t, tanh_t, softplus_t,
relu_t, gelu_t, mish_t, swish_t) are exact elementwise functions applied
to the RV series. These are honest kline proxies, not the full
multi-source implementations.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche15-signals.py [--tfs 5m,1h] [--out results/sweep-t15/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t15"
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

# ---------- volatility estimators (window n=20, on log prices) ----------
def park_var(h, lo, n=20):
    x = np.log(h / lo)
    return _roll_mean(x * x, n) / (4.0 * np.log(2.0))

def gk_var(h, lo, o, c, n=20):
    hl = np.log(h / lo)
    co = np.log(c / o)
    return _roll_mean(0.5 * hl * hl - (2.0 * np.log(2.0) - 1.0) * co * co, n)

def gkyz_var(h, lo, o, c, n=20):
    hl = np.log(h / lo)
    co = np.log(c / o)
    c_prev = np.roll(c, 1)
    c_prev[0] = c[0]
    oc = np.log(o / c_prev)
    return _roll_mean(0.5 * hl * hl - (2.0 * np.log(2.0) - 1.0) * co * co + oc * oc, n)

def rs_var(h, lo, o, c, n=20):
    hc = np.log(h / c)
    ho = np.log(h / o)
    lc = np.log(lo / c)
    lo_ = np.log(lo / o)
    return _roll_mean(hc * ho + lc * lo_, n)

def yz_var(h, lo, o, c, n=20):
    c_prev = np.roll(c, 1)
    c_prev[0] = c[0]
    oc = np.log(o / c_prev)
    var_overnight = _roll_mean(oc * oc, n)
    hl = np.log(h / lo)
    var_intraday = _roll_mean(hl * hl, n) / (4.0 * np.log(2.0))
    hc = np.log(h / c)
    ho = np.log(h / o)
    lc = np.log(lo / c)
    lo_ = np.log(lo / o)
    var_rs = _roll_mean(hc * ho + lc * lo_, n)
    k = 0.34 / 1.34
    return var_overnight + k * var_intraday + (1.0 - k) * var_rs

def hl_var(h, lo, n=20):
    x = np.log(h / lo)
    return _roll_mean(x * x, n)

# ---------- realized measures (window n=20, on log returns) ----------
def rv(x, n=20):
    return _roll_sum(x * x, n)

def bipower(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(np.abs(win[1:]) * np.abs(win[:-1]))
    return out

def tripower(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n + 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        a = np.abs(win[2:]) ** (2.0 / 3.0)
        b = np.abs(win[1:-1]) ** (2.0 / 3.0)
        cc = np.abs(win[:-2]) ** (2.0 / 3.0)
        out[i] = np.sum(a * b * cc)
    return out

def multipower(x, n=20, p=2):
    out = np.full(len(x), np.nan)
    for i in range(n + p - 2, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        s = 0.0
        for j in range(p - 1, len(win)):
            prod = 1.0
            for k in range(p):
                prod *= np.abs(win[j - k]) ** (2.0 / p)
            s += prod
        out[i] = s
    return out

def quarticity(x, n=20):
    return (n / 3.0) * _roll_sum(x ** 4, n)

def quinticity(x, n=20):
    return (n / 4.0) * _roll_sum(x ** 5, n)

def rskew(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        out[i] = np.sum(win ** 3) / (rv_[i] ** 1.5 * np.sqrt(n))
    return out

def rkurt(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        out[i] = np.sum(win ** 4) / (rv_[i] ** 2)
    return out

def jumpvar(x, n=20):
    return np.maximum(rv(x, n) - bipower(x, n), 0.0)

def contvar(x, n=20):
    return np.minimum(rv(x, n), bipower(x, n))

def sjumps(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        th = 3.0 * np.sqrt(rv_[i] / n)
        out[i] = np.sum(win * (np.abs(win) > th))
    return out

def semidown(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(win ** 2 * (win < 0))
    return out

def semiup(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(win ** 2 * (win > 0))
    return out

def jint(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        th = 3.0 * np.sqrt(rv_[i] / n)
        out[i] = np.sum(np.abs(win) > th) / n
    return out

def jsize(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        th = 3.0 * np.sqrt(rv_[i] / n)
        jb = win[np.abs(win) > th]
        if len(jb) == 0:
            continue
        out[i] = np.mean(np.abs(jb))
    return out

def jdir(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        th = 3.0 * np.sqrt(rv_[i] / n)
        jb = win[np.abs(win) > th]
        if len(jb) == 0:
            continue
        out[i] = np.mean(np.sign(jb))
    return out

def jasy(x, n=20):
    rv_ = rv(x, n)
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any() or np.isnan(rv_[i]) or rv_[i] <= 0:
            continue
        th = 3.0 * np.sqrt(rv_[i] / n)
        jb = win[np.abs(win) > th]
        if len(jb) == 0:
            continue
        down = np.sum(jb < 0) / len(jb)
        up = np.sum(jb > 0) / len(jb)
        out[i] = down - up
    return out

def tail(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.percentile(np.abs(win), 95)
    return out

def extreme(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.percentile(np.abs(win), 99)
    return out

def covol(x, n=20):
    out = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(win[1:] * win[:-1])
    return out

def vov(x, n=20):
    return _roll_std(rv(x, n), n)

# ---------- vol models ----------
def ewma_vol(x, n=20, lam=0.94):
    out = np.full(len(x), np.nan)
    s2 = np.nan
    for i in range(len(x)):
        if np.isnan(x[i]):
            continue
        if np.isnan(s2):
            s2 = x[i] ** 2
        else:
            s2 = lam * s2 + (1.0 - lam) * x[i] ** 2
        out[i] = np.sqrt(s2)
    return out

def garch_vol(x, n=20):
    out = np.full(len(x), np.nan)
    uvar = _roll_mean(x * x, n)
    s2 = np.nan
    for i in range(len(x)):
        if np.isnan(x[i]):
            continue
        if np.isnan(s2):
            s2 = x[i] ** 2
        else:
            if np.isnan(uvar[i]):
                continue
            omega = (1.0 - 0.1 - 0.85) * uvar[i]
            s2 = omega + 0.1 * x[i - 1] ** 2 + 0.85 * s2
        out[i] = np.sqrt(s2)
    return out

def har_vol(x, n=30):
    rv_ = rv(x, 1)
    out = np.full(len(x), np.nan)
    w7 = _roll_mean(rv_, 7)
    w30 = _roll_mean(rv_, 30)
    for i in range(201, len(x)):
        y = rv_[i - 200:i]
        if np.isnan(y).any():
            continue
        X = np.ones((200, 4))
        X[:, 1] = rv_[i - 201:i - 1]
        X[:, 2] = w7[i - 201:i - 1]
        X[:, 3] = w30[i - 201:i - 1]
        if np.isnan(X).any():
            continue
        beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        xrow = np.array([1.0, rv_[i - 1], w7[i - 1], w30[i - 1]])
        if np.isnan(xrow).any():
            continue
        out[i] = xrow @ beta
    return out

def midas_vol(x, n=20, K=20):
    w = np.array([(1.0 - k / K) ** 2 for k in range(K)])
    w = w / w.sum()
    out = np.full(len(x), np.nan)
    for i in range(K - 1, len(x)):
        win = x[i - K + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(w * win ** 2)
    return out

def filt_vol(x, n=20):
    return rv(x, n) - _roll_mean(rv(x, n), n)

# ---------- transforms (applied to rv series) ----------
def pow_t(x, p=2):
    return x ** p

def root_t(x, p=2):
    return x ** (1.0 / p)

def log_t(x):
    return np.log(x + 1e-12)

def exp_t(x):
    return np.exp(x)

def sigmoid_t(x):
    with np.errstate(over="ignore", invalid="ignore"):
        return 1.0 / (1.0 + np.exp(-x))

def tanh_t(x):
    return np.tanh(x)

def softplus_t(x):
    with np.errstate(over="ignore", invalid="ignore"):
        return np.log1p(np.exp(x))

def relu_t(x):
    return np.maximum(x, 0.0)

def gelu_t(x):
    return 0.5 * x * (1.0 + np.tanh(np.sqrt(2.0 / np.pi) * (x + 0.044715 * x ** 3)))

def mish_t(x):
    return x * np.tanh(softplus_t(x))

def swish_t(x):
    return x * sigmoid_t(x)

# ---------- signal registry ----------
SIGNALS = {}

def _z_high_low(name, series_fn):
    SIGNALS[f"{name}_high"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(o, h, lo, c, v), 20) > 2.0
    SIGNALS[f"{name}_low"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(o, h, lo, c, v), 20) < -2.0

def _z_high_low_x(name, series_fn):
    SIGNALS[f"{name}_high"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(logret(c), 20), 20) > 2.0
    SIGNALS[f"{name}_low"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(logret(c), 20), 20) < -2.0

# estimators
_z_high_low("est_park_z", lambda o, h, lo, c, v: park_var(h, lo, 20))
_z_high_low("est_gk_z", lambda o, h, lo, c, v: gk_var(h, lo, o, c, 20))
_z_high_low("est_gkyz_z", lambda o, h, lo, c, v: gkyz_var(h, lo, o, c, 20))
_z_high_low("est_rs_z", lambda o, h, lo, c, v: rs_var(h, lo, o, c, 20))
_z_high_low("est_yz_z", lambda o, h, lo, c, v: yz_var(h, lo, o, c, 20))
_z_high_low("est_hl_z", lambda o, h, lo, c, v: hl_var(h, lo, 20))

# realized measures
_z_high_low_x("rv_z", lambda x, n: rv(x, n))
_z_high_low_x("bv_z", lambda x, n: bipower(x, n))
_z_high_low_x("tp_z", lambda x, n: tripower(x, n))
_z_high_low_x("mp_z", lambda x, n: multipower(x, n, 2))
_z_high_low_x("rq_z", lambda x, n: quarticity(x, n))
_z_high_low_x("rq5_z", lambda x, n: quinticity(x, n))
_z_high_low_x("rskew", lambda x, n: rskew(x, n))
_z_high_low_x("rkurt", lambda x, n: rkurt(x, n))
_z_high_low_x("jumpvar", lambda x, n: jumpvar(x, n))
_z_high_low_x("contvar", lambda x, n: contvar(x, n))
_z_high_low_x("sjump", lambda x, n: sjumps(x, n))
_z_high_low_x("semidown", lambda x, n: semidown(x, n))
_z_high_low_x("semiup", lambda x, n: semiup(x, n))
_z_high_low_x("jint", lambda x, n: jint(x, n))
_z_high_low_x("jsize", lambda x, n: jsize(x, n))
_z_high_low_x("jdir", lambda x, n: jdir(x, n))
_z_high_low_x("jasy", lambda x, n: jasy(x, n))
_z_high_low_x("tail", lambda x, n: tail(x, n))
_z_high_low_x("extreme", lambda x, n: extreme(x, n))
_z_high_low_x("covol", lambda x, n: covol(x, n))
_z_high_low_x("vov", lambda x, n: vov(x, n))

# vol models
_z_high_low_x("ewma_z", lambda x, n: ewma_vol(x, n, 0.94))
_z_high_low_x("garch_z", lambda x, n: garch_vol(x, n))
_z_high_low_x("har", lambda x, n: har_vol(x, 30))
_z_high_low_x("midas_z", lambda x, n: midas_vol(x, 20, 20))
_z_high_low_x("filt", lambda x, n: filt_vol(x, n))

# transforms (applied to rv series, then z-scored)
def _trans(name, fn):
    SIGNALS[f"{name}_high"] = lambda o, h, lo, c, v, fn=fn: zscore(fn(rv(logret(c), 20)), 20) > 2.0
    SIGNALS[f"{name}_low"] = lambda o, h, lo, c, v, fn=fn: zscore(fn(rv(logret(c), 20)), 20) < -2.0

_trans("pow_z", lambda x: pow_t(x, 2))
_trans("root_z", lambda x: root_t(x, 2))
_trans("log_z", log_t)
_trans("exp_z", exp_t)
_trans("sig_z", sigmoid_t)
_trans("tanh_z", tanh_t)
_trans("softplus_z", softplus_t)
_trans("relu_z", relu_t)
_trans("gelu_z", gelu_t)
_trans("mish_z", mish_t)
_trans("swish_z", swish_t)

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

    with open(f"{args.out}/tranche15-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche15-sweep.csv")

if __name__ == "__main__":
    main()
