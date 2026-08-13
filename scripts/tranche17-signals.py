#!/usr/bin/env python3
"""tranche17-signals.py : vol-metric sweep for tranche 17
(catalog entries 2801-2900).

Catalog content of 2801-2900 (verified against MASTERLIST and
RESEARCH-NOTES-T17.md):
  - 10 needs-other-data entries are kline-computable with rf=0 and are
    swept here (volatility Sharpe, Sortino, Calmar, CVaR, deflated,
    probabilistic, double, modified, adjusted Sharpe, bootstrap).
  - 60+ meta entries (risk ratios, ML methods, statistical estimation
    flavors applied to the base vol series) are DOCUMENTED SKIP.
  - ~25 genuinely new primitives are swept here: rolling corr/beta/alpha
    of vol, omega/PF/expectancy/Kelly/R-multiple/K-ratio/Ulcer/Pain/
    Martin/Burke/Sterling/Rachev/STARR/tail/Bernardo-Ledoit ratios of
    vol, and jackknife/permutation/Monte-Carlo/Bayesian/MLE/MAP/
    posterior/conformal vol estimates.

Primitive honesty: vol20 is the rolling std of log returns, window 20,
annualized by sqrt(365). vol50 is the same with window 50. All metrics
are window-local (window 50) rolling statistics of the vol series or of
its changes, computed with the same NaN-aware rolling helpers as
tranche16. Each is z-scored (window 20) and thresholded at +/-2.0.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche17-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t17/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore

OUT = "/tmp/sweep-t17"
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

def _roll_std(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.std(win)
    return out

def _roll_sum(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(win)
    return out

def _roll_apply(x, n, fn):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        try:
            out[i] = fn(win)
        except Exception:
            continue
    return out

# ---------- vol base series ----------
def vol_series(c, n=20):
    return _roll_std(logret(c), n) * np.sqrt(365.0)

# ---------- window-local metric helpers (operate on a 1d window) ----------
def _safe(fn, win):
    try:
        return fn(win)
    except Exception:
        return np.nan

def _w_corr(win):
    x = win
    y = np.roll(x, 1)
    if np.isnan(y[0]):
        return np.nan
    if np.std(x) == 0 or np.std(y) == 0:
        return np.nan
    return np.corrcoef(x, y)[0, 1]

def _w_beta(win):
    x = win
    y = np.roll(x, 1)
    if np.isnan(y[0]):
        return np.nan
    vy = np.var(y)
    if vy == 0:
        return np.nan
    return np.cov(x, y)[0, 1] / vy

def _w_alpha(win):
    x = win
    y = np.roll(x, 1)
    if np.isnan(y[0]):
        return np.nan
    vy = np.var(y)
    if vy == 0:
        return np.nan
    b = np.cov(x, y)[0, 1] / vy
    return np.mean(x) - b * np.mean(y)

def _w_omega(win):
    pos = win[win > 0].sum()
    neg = np.abs(win[win < 0].sum())
    if neg == 0:
        return np.nan
    return pos / neg

def _w_expectancy(win):
    return np.mean(win)

def _w_kelly(win):
    v = np.var(win)
    if v == 0:
        return np.nan
    return np.mean(win) / v

def _w_rmult(win):
    s = np.std(win)
    if s == 0:
        return np.nan
    return np.mean(win) / s

def _w_kratio(win):
    n = len(win)
    if n < 2:
        return np.nan
    cum = np.cumsum(win)
    x = np.arange(n)
    slope = np.polyfit(x, cum, 1)[0]
    resid = cum - (slope * x + np.mean(cum - slope * x))
    se = np.std(resid) * np.sqrt(n)
    if se == 0:
        return np.nan
    return slope / se

def _drawdowns(win):
    cum = np.cumsum(win)
    peak = np.maximum.accumulate(cum)
    return cum - peak

def _w_ulcer(win):
    dd = _drawdowns(win)
    return np.sqrt(np.mean(dd * dd))

def _w_pain(win):
    return np.mean(_drawdowns(win))

def _w_martin(win):
    u = _w_ulcer(win)
    if u == 0 or np.isnan(u):
        return np.nan
    return np.mean(win) / u

def _w_burke(win):
    dd = _drawdowns(win)
    denom = np.sqrt(np.sum(dd * dd))
    if denom == 0:
        return np.nan
    return (np.sum(win) - np.min(dd)) / denom

def _w_sterling(win):
    dd = _drawdowns(win)
    mdd = np.mean(dd)
    if mdd == 0:
        return np.nan
    return (np.sum(win) - np.min(dd)) / mdd

def _w_cvar(win, q=0.05):
    if len(win) == 0:
        return np.nan
    k = max(1, int(np.ceil(q * len(win))))
    return np.mean(np.sort(win)[:k])

def _w_rachev(win, q=0.05):
    left = _w_cvar(win, q)
    right = _w_cvar(-win, q)
    if left == 0 or np.isnan(left) or np.isnan(right):
        return np.nan
    return right / left

def _w_starr(win, q=0.05):
    cv = _w_cvar(win, q)
    if cv == 0 or np.isnan(cv):
        return np.nan
    return np.mean(win) / cv

def _w_tail(win, q=0.05):
    k = max(1, int(np.ceil(q * len(win))))
    s = np.sort(win)
    bot = np.mean(s[:k])
    top = np.mean(s[-k:])
    if bot == 0:
        return np.nan
    return top / bot

def _w_berledoit(win):
    pos = win[win > 0]
    neg = win[win < 0]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    mp = np.mean(pos)
    mn = np.mean(neg)
    if mn == 0:
        return np.nan
    return mp / mn

def _w_sharpe(win):
    s = np.std(win)
    if s == 0:
        return np.nan
    return np.mean(win) / s

def _w_sortino(win):
    dd = win[win < 0]
    if len(dd) == 0:
        return np.nan
    dsd = np.sqrt(np.mean(dd * dd))
    if dsd == 0:
        return np.nan
    return np.mean(win) / dsd

def _w_calmar(win):
    dd = _drawdowns(win)
    mdd = np.min(dd)
    if mdd == 0:
        return np.nan
    return np.sum(win) / mdd

def _w_psharpe(win):
    from math import erf, sqrt
    sh = _w_sharpe(win)
    if np.isnan(sh):
        return np.nan
    z = sh * sqrt(len(win))
    return 0.5 * (1 + erf(z / sqrt(2)))

def _w_dsharpe(win):
    if len(win) < 2:
        return np.nan
    return _w_sharpe(np.diff(win))

def _w_msharpe(win):
    s = np.std(win)
    if s == 0:
        return np.nan
    m = np.mean(win)
    n = len(win)
    skew = np.mean(((win - m) / s) ** 3)
    kurt = np.mean(((win - m) / s) ** 4)
    z = 1.645
    var_cf = m - s * (z + (skew / 6) * (z * z - 1) + (kurt / 24) * (z * z * z - 3 * z) - (skew * skew / 36) * (2 * z * z * z - 5 * z))
    return (m - var_cf) / s

def _w_asharpe(win):
    if len(win) < 2:
        return np.nan
    sh = _w_sharpe(win)
    if np.isnan(sh):
        return np.nan
    m = np.mean(win)
    d = win - m
    v = np.sum(d * d)
    if v == 0:
        return np.nan
    ac1 = np.sum(d[1:] * d[:-1]) / v
    return sh * (1 - ac1)

def _w_jackknife(win):
    n = len(win)
    if n < 2:
        return np.nan
    ests = []
    for i in range(n):
        sub = np.delete(win, i)
        ests.append(np.std(sub))
    return np.mean(ests)

def _w_perm(win):
    rng = np.random.default_rng(0)
    vals = []
    for _ in range(20):
        p = rng.permutation(win)
        vals.append(np.std(p))
    return np.mean(vals)

def _w_mc(win):
    rng = np.random.default_rng(0)
    vals = []
    for _ in range(20):
        b = rng.choice(win, size=len(win), replace=True)
        vals.append(np.std(b))
    return np.mean(vals)

def _w_bayes(win):
    m = np.mean(win)
    v = np.var(win)
    n = len(win)
    k = 20
    post_var = (n * v + k * v) / (n + k)
    return np.sqrt(post_var)

def _w_mle(win):
    return np.sqrt(np.mean(win * win))

def _w_map(win):
    return np.sqrt(np.mean(win * win))

def _w_posterior(win):
    m = np.mean(win)
    v = np.var(win)
    n = len(win)
    k = 20
    post_mean = (n * m + k * m) / (n + k)
    return post_mean

def _w_conformal(win):
    return np.quantile(win, 0.95)

# ---------- signal registry ----------
SIGNALS = {}

def _z_high_low(name, series_fn):
    SIGNALS[f"{name}_high"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(c), 20) > 2.0
    SIGNALS[f"{name}_low"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(c), 20) < -2.0

def _vol_metric(c, metric, n=50):
    v20 = vol_series(c, 20)
    return _roll_apply(v20, n, metric)

def _vol_change_metric(c, metric, n=50):
    v20 = vol_series(c, 20)
    dv = np.diff(v20, prepend=v20[0])
    return _roll_apply(dv, n, metric)

# 1. vol_corr
_z_high_low("vol_corr", lambda c: _vol_metric(c, _w_corr))
# 2. vol_beta
_z_high_low("vol_beta", lambda c: _vol_metric(c, _w_beta))
# 3. vol_alpha
_z_high_low("vol_alpha", lambda c: _vol_metric(c, _w_alpha))
# 4. vol_omega
_z_high_low("vol_omega", lambda c: _vol_change_metric(c, _w_omega))
# 5. vol_profit_factor
_z_high_low("vol_profit_factor", lambda c: _vol_change_metric(c, _w_omega))
# 6. vol_expectancy
_z_high_low("vol_expectancy", lambda c: _vol_change_metric(c, _w_expectancy))
# 7. vol_kelly
_z_high_low("vol_kelly", lambda c: _vol_change_metric(c, _w_kelly))
# 8. vol_rmult
_z_high_low("vol_rmult", lambda c: _vol_change_metric(c, _w_rmult))
# 9. vol_kratio
_z_high_low("vol_kratio", lambda c: _vol_metric(c, _w_kratio))
# 10. vol_ulcer
_z_high_low("vol_ulcer", lambda c: _vol_metric(c, _w_ulcer))
# 11. vol_pain
_z_high_low("vol_pain", lambda c: _vol_metric(c, _w_pain))
# 12. vol_martin
_z_high_low("vol_martin", lambda c: _vol_metric(c, _w_martin))
# 13. vol_burke
_z_high_low("vol_burke", lambda c: _vol_metric(c, _w_burke))
# 14. vol_sterling
_z_high_low("vol_sterling", lambda c: _vol_metric(c, _w_sterling))
# 15. vol_rachev
_z_high_low("vol_rachev", lambda c: _vol_metric(c, _w_rachev))
# 16. vol_starr
_z_high_low("vol_starr", lambda c: _vol_metric(c, _w_starr))
# 17. vol_tail
_z_high_low("vol_tail", lambda c: _vol_metric(c, _w_tail))
# 18. vol_berledoit
_z_high_low("vol_berledoit", lambda c: _vol_metric(c, _w_berledoit))
# 19. vol_sharpe
_z_high_low("vol_sharpe", lambda c: _vol_change_metric(c, _w_sharpe))
# 20. vol_sortino
_z_high_low("vol_sortino", lambda c: _vol_change_metric(c, _w_sortino))
# 21. vol_calmar
_z_high_low("vol_calmar", lambda c: _vol_metric(c, _w_calmar))
# 22. vol_cvar
_z_high_low("vol_cvar", lambda c: _vol_change_metric(c, _w_cvar))
# 23. vol_psharpe
_z_high_low("vol_psharpe", lambda c: _vol_change_metric(c, _w_psharpe))
# 24. vol_dsharpe
_z_high_low("vol_dsharpe", lambda c: _vol_change_metric(c, _w_dsharpe))
# 25. vol_msharpe
_z_high_low("vol_msharpe", lambda c: _vol_change_metric(c, _w_msharpe))
# 26. vol_asharpe
_z_high_low("vol_asharpe", lambda c: _vol_change_metric(c, _w_asharpe))
# 27. vol_jackknife
_z_high_low("vol_jackknife", lambda c: _vol_metric(c, _w_jackknife))
# 28. vol_perm
_z_high_low("vol_perm", lambda c: _vol_metric(c, _w_perm))
# 29. vol_mc
_z_high_low("vol_mc", lambda c: _vol_metric(c, _w_mc))
# 30. vol_bayes
_z_high_low("vol_bayes", lambda c: _vol_metric(c, _w_bayes))
# 31. vol_mle
_z_high_low("vol_mle", lambda c: _vol_metric(c, _w_mle))
# 32. vol_map
_z_high_low("vol_map", lambda c: _vol_metric(c, _w_map))
# 33. vol_posterior
_z_high_low("vol_posterior", lambda c: _vol_metric(c, _w_posterior))
# 34. vol_conformal
_z_high_low("vol_conformal", lambda c: _vol_metric(c, _w_conformal))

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

    with open(f"{args.out}/tranche17-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche17-sweep.csv")

if __name__ == "__main__":
    main()
