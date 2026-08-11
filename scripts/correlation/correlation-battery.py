#!/usr/bin/env python3
"""correlation-battery.py — CRVUSDT vs everything, with a FULL correlation battery.

The user's point: we only ever tested LINEAR correlation. This runs a battery
of relationship shapes on CRV vs (a) all 719 sweep coins (5m, 90d) and
(b) 12 macro/metal/equity entities (daily, ~277d).

Battery per pair (on log-returns unless noted):
  L1  Pearson r          — linear
  L2  Spearman rho       — any monotonic
  L3  Kendall tau        — robust monotonic
  P1  Quadratic ΔR²      — y = a + bx + cx², F-test on c (shape test)
  P2  Cubic ΔR²          — y = a + bx + cx² + dx³, F-test on d
  P3  Power law          — log y = a + b·log x (on LEVELS)
  P4  Exponential        — log y = a + b·x (on LEVELS)
  T1  Trig fit           — y = a + b·sin(x) + c·cos(x) → amplitude, phase, R²
  M1  Phase-bin ANOVA    — y-returns binned by x-level cycle phase (mod p),
                           F-test for p in {5,10,20,40} bars
  G1  Lagged max |corr|  — cross-correlation over lags -L..+L, report lag & r
  R1  Rolling corr       — mean/std of rolling-window corr (drift detection)
  V1  Vol-vol corr       — corr(CRV vol, X vol) — does X's vol move CRV?

Multiple-comparison: Bonferroni on the coin sweep (719 × 7 primary metrics).
Outputs: results/correlation/coins-5m.csv, coins-top20-1h.csv, macro-daily.csv
"""
import csv, gzip, json, math, os, sys
import numpy as np
from scipy import stats

DATA90 = "/home/liebert511/crypto-quant-lab/data/90d"
CRV1H = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
MACRO = "/home/liebert511/crvusdt/data/correlation"
OUT = "/home/liebert511/crvusdt/results/correlation"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- data loading
def load_5m(symbol):
    with gzip.open(f"{DATA90}/{symbol}.csv.gz", "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return np.array([float(r[0]) for r in rdr])

def load_1h_ts():
    with gzip.open(CRV1H, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        rows = [(int(r[0]), float(r[1])) for r in rdr]
    return np.array([r[0] for r in rows]), np.array([r[1] for r in rows])

def load_macro(name):
    with open(f"{MACRO}/{name}.csv") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        rows = [(int(r[0]), float(r[1])) for r in rdr]
    ts = np.array([r[0] for r in rows])
    # Yahoo timestamps are SECONDS; Binance/CRV are MILLISECONDS — normalize
    if len(ts) and ts.max() < 1e11:
        ts = ts * 1000
    return ts, np.array([r[1] for r in rows])

def logret(p):
    p = np.asarray(p, dtype=float)
    return np.diff(np.log(p))

def ffill(a):
    a = a.copy()
    mask = np.isnan(a)
    idx = np.where(~mask, np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    return a[idx]

# ---------------------------------------------------------------- battery core
def pearson(x, y):
    if len(x) < 10 or np.std(x) == 0 or np.std(y) == 0:
        return (np.nan, 1.0)
    return stats.pearsonr(x, y)

def poly_delta_r2(x, y, order):
    """R² of order-N poly fit minus R² of order-(N-1); F-test on top coeff."""
    n = len(x)
    if n < 20:
        return (np.nan, np.nan, np.nan)
    xm = x - x.mean()
    try:
        c_lo = np.polyfit(xm, y, order - 1)
        c_hi = np.polyfit(xm, y, order)
    except np.linalg.LinAlgError:
        return (np.nan, np.nan, np.nan)
    def r2(c):
        pred = np.polyval(c, xm)
        ss_res = np.sum((y - pred) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        return 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    r2_lo, r2_hi = r2(c_lo), r2(c_hi)
    d = r2_hi - r2_lo
    # F-test: (ΔR²/1) / ((1-R²_hi)/(n-order-1))
    df2 = n - order - 1
    if df2 > 0 and r2_hi < 1:
        F = (d / 1) / ((1 - r2_hi) / df2)
        p = 1 - stats.f.cdf(F, 1, df2)
    else:
        p = np.nan
    return d, p, r2_hi

def trig_fit(x, y):
    """y = a + b·sin(x) + c·cos(x) → amplitude, phase, R², p."""
    n = len(x)
    if n < 20:
        return (np.nan, np.nan, np.nan, np.nan)
    X = np.column_stack([np.ones(n), np.sin(x), np.cos(x)])
    try:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    except np.linalg.LinAlgError:
        return (np.nan, np.nan, np.nan, np.nan)
    pred = X @ beta
    ss_res = np.sum((y - pred) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    amp = math.hypot(beta[1], beta[2])
    phase = math.atan2(beta[2], beta[1])
    df2 = n - 3
    if df2 > 0 and r2 < 1:
        F = (r2 / 2) / ((1 - r2) / df2)
        p = 1 - stats.f.cdf(F, 2, df2)
    else:
        p = np.nan
    return r2, amp, phase, p

def phase_bin_anova(x_level, y_ret, period):
    """Bin y-returns by x-level cycle phase (x mod period); ANOVA F-test."""
    if len(x_level) < 40:
        return (np.nan, np.nan)
    x_level = x_level[:len(y_ret)]  # align: y_ret[i] is the move AFTER x_level[i]
    xm = x_level - x_level.min()
    phase = (xm % period).astype(int)
    groups = [y_ret[phase == k] for k in range(period) if (phase == k).sum() >= 3]
    if len(groups) < 3:
        return (np.nan, np.nan)
    F, p = stats.f_oneway(*groups)
    return F, p

def lagged_max(x, y, max_lag):
    """Max |corr| over lags -max_lag..+max_lag (x leads y at positive lag)."""
    n = len(x)
    best = (0.0, 0)
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            a, b = x[:n - lag], y[lag:]
        else:
            a, b = x[-lag:], y[:n + lag]
        if len(a) < 20:
            continue
        r, _ = pearson(a, b)
        if r is not None and not np.isnan(r) and abs(r) > abs(best[0]):
            best = (r, lag)
    return best[0], best[1]

def rolling_corr(x, y, window):
    """Mean/std of rolling-window Pearson corr."""
    n = len(x)
    if n < window * 2:
        return (np.nan, np.nan)
    vals = []
    for i in range(0, n - window, window // 2):
        r, _ = pearson(x[i:i + window], y[i:i + window])
        if r is not None and not np.isnan(r):
            vals.append(r)
    if len(vals) < 3:
        return (np.nan, np.nan)
    return float(np.mean(vals)), float(np.std(vals))

def vol_series(r, window=24):
    return np.array([np.std(r[max(0, i - window):i + 1]) for i in range(len(r))])

def full_battery(x_ret, y_ret, x_level, y_level, max_lag, roll_win, label):
    """x = CRV, y = other. Returns dict of metrics."""
    out = {"pair": label}
    # align: x_ret[i] is the move AFTER x_level[i] — trim levels to returns length
    n = min(len(x_ret), len(y_ret), len(x_level), len(y_level))
    x_ret, y_ret = x_ret[:n], y_ret[:n]
    x_level, y_level = x_level[:n], y_level[:n]
    # clean NaN/Inf
    mask = np.isfinite(x_ret) & np.isfinite(y_ret) & np.isfinite(x_level) & np.isfinite(y_level)
    x_ret, y_ret = x_ret[mask], y_ret[mask]
    x_level, y_level = x_level[mask], y_level[mask]
    if len(x_ret) < 20:
        return out
    r, p = pearson(x_ret, y_ret)
    out["L1_pearson_r"], out["L1_pearson_p"] = r, p
    rho, prho = stats.spearmanr(x_ret, y_ret)
    out["L2_spearman_rho"], out["L2_spearman_p"] = rho, prho
    tau, ptau = stats.kendalltau(x_ret, y_ret)
    out["L3_kendall_tau"], out["L3_kendall_p"] = tau, ptau
    d2, p2, r2q = poly_delta_r2(x_ret, y_ret, 2)
    out["P1_quad_dR2"], out["P1_quad_p"], out["P1_quad_R2"] = d2, p2, r2q
    d3, p3, r2c = poly_delta_r2(x_ret, y_ret, 3)
    out["P2_cubic_dR2"], out["P2_cubic_p"], out["P2_cubic_R2"] = d3, p3, r2c
    # power law on levels (both positive)
    if np.all(x_level > 0) and np.all(y_level > 0):
        lx, ly = np.log(x_level), np.log(y_level)
        rp, pp = pearson(lx, ly)
        slope = rp * np.std(ly) / np.std(lx) if np.std(lx) > 0 else np.nan
        out["P3_power_r"], out["P3_power_p"], out["P3_power_slope"] = rp, pp, slope
    else:
        out["P3_power_r"], out["P3_power_p"], out["P3_power_slope"] = np.nan, np.nan, np.nan
    # exponential: log y vs x (levels)
    if np.all(y_level > 0):
        re_, pe_ = pearson(x_level, np.log(y_level))
        out["P4_exp_r"], out["P4_exp_p"] = re_, pe_
    else:
        out["P4_exp_r"], out["P4_exp_p"] = np.nan, np.nan
    r2t, amp, ph, pt = trig_fit(x_ret, y_ret)
    out["T1_trig_R2"], out["T1_trig_amp"], out["T1_trig_phase"], out["T1_trig_p"] = r2t, amp, ph, pt
    for per in (5, 10, 20, 40):
        F, pm = phase_bin_anova(x_level, y_ret, per)
        out[f"M1_phase{per}_F"], out[f"M1_phase{per}_p"] = F, pm
    rl, lag = lagged_max(x_ret, y_ret, max_lag)
    out["G1_lag_r"], out["G1_lag"] = rl, lag
    rc_m, rc_s = rolling_corr(x_ret, y_ret, roll_win)
    out["R1_roll_mean"], out["R1_roll_std"] = rc_m, rc_s
    vx, vy = vol_series(x_ret), vol_series(y_ret)
    rv, pv = pearson(vx, vy)
    out["V1_volvol_r"], out["V1_volvol_p"] = rv, pv
    return out

# ---------------------------------------------------------------- 1. coins sweep
print("== Phase 1: CRV vs 719 coins (5m, 90d) ==")
crv5 = load_5m("CRVUSDT")
crv_ret5 = logret(crv5)
symbols = sorted(f[:-7] for f in os.listdir(DATA90) if f.endswith(".csv.gz"))
print(f"  {len(symbols)} symbols, {len(crv_ret5)} 5m returns")

rows = []
for sym in symbols:
    if sym == "CRVUSDT":
        continue
    try:
        p = load_5m(sym)
    except Exception:
        continue
    if len(p) != len(crv5):
        continue
    y = logret(p)
    r, pr = pearson(crv_ret5, y)
    rho, prho = stats.spearmanr(crv_ret5, y)
    tau, ptau = stats.kendalltau(crv_ret5, y)
    d2, p2, _ = poly_delta_r2(crv_ret5, y, 2)
    rl, lag = lagged_max(crv_ret5, y, 12)
    rc_m, rc_s = rolling_corr(crv_ret5, y, 288)
    rows.append({"symbol": sym, "L1_pearson_r": r, "L1_pearson_p": pr,
                 "L2_spearman_rho": rho, "L2_spearman_p": prho,
                 "L3_kendall_tau": tau, "L3_kendall_p": ptau,
                 "P1_quad_dR2": d2, "P1_quad_p": p2,
                 "G1_lag_r": rl, "G1_lag": lag,
                 "R1_roll_mean": rc_m, "R1_roll_std": rc_s})

# Bonferroni: 719 pairs × 7 primary metrics
n_tests = max(1, len(rows)) * 7
for row in rows:
    row["L1_pearson_p_bonf"] = min(1.0, row["L1_pearson_p"] * n_tests)
    row["L2_spearman_p_bonf"] = min(1.0, row["L2_spearman_p"] * n_tests)
    row["L3_kendall_p_bonf"] = min(1.0, row["L3_kendall_p"] * n_tests)
    row["P1_quad_p_bonf"] = min(1.0, row["P1_quad_p"] * n_tests)

rows.sort(key=lambda r: -abs(r["L1_pearson_r"]) if r["L1_pearson_r"] == r["L1_pearson_r"] else 0)
with open(f"{OUT}/coins-5m.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"  saved {len(rows)} rows -> results/correlation/coins-5m.csv")
print("  TOP 15 by |pearson|:")
for r in rows[:15]:
    print(f"    {r['symbol']:<16} r={r['L1_pearson_r']:+.3f} (p_bonf={r['L1_pearson_p_bonf']:.3f}) "
          f"rho={r['L2_spearman_rho']:+.3f} tau={r['L3_kendall_tau']:+.3f} "
          f"quad_dR2={r['P1_quad_dR2']:+.5f} lag={r['G1_lag']:+d} roll={r['R1_roll_mean']:+.3f}±{r['R1_roll_std']:.3f}")

# ---------------------------------------------------------------- 2. top-20 coins, 1h full battery
print("\n== Phase 2: top-20 coins, 1h resample, FULL battery ==")
top20 = [r["symbol"] for r in rows[:20]]
# CRITICAL: use the 90d sweep CRV data (same window as the coins) resampled to
# 1h — NOT the 400d file (which spans a different period and zeroes out the
# correlation). Fixed 2026-08-11.
crv5_90d = load_5m("CRVUSDT")
crv_1h_90d = crv5_90d[11::12]  # 1h closes from 5m, same 90d window
crv_ret1h_90d = logret(crv_1h_90d)
full_rows = []
for sym in top20:
    p5 = load_5m(sym)
    p1h = p5[11::12]  # same resample, same window
    n = min(len(crv_1h_90d), len(p1h))
    xl, yl = crv_1h_90d[:n], p1h[:n]
    xr, yr = logret(xl), logret(yl)
    full_rows.append(full_battery(xr, yr, xl, yl, 24, 24, sym))
with open(f"{OUT}/coins-top20-1h.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(full_rows[0].keys()))
    w.writeheader()
    w.writerows(full_rows)
print(f"  saved {len(full_rows)} rows -> results/correlation/coins-top20-1h.csv")

# ---------------------------------------------------------------- 3. macro daily
print("\n== Phase 3: CRV vs 12 macro/metal/equity (daily) ==")
# CRV daily from the 90d sweep (same window as macro pull: 2026-05-12 → 2026-08-11)
crv_daily_ts = None  # 90d sweep has no timestamps — align by position
crv_daily = crv_1h_90d[::24]  # 1h closes -> daily closes, same 90d window
crv_dret = logret(crv_daily)
macro_files = sorted(f for f in os.listdir(MACRO) if f.endswith(".csv"))
macro_rows = []
for mf in macro_files:
    name = mf[:-4]
    ts, px = load_macro(name)
    px = ffill(px)
    # align by TAIL: macro series is ~277 daily rows (276d), CRV 90d window is
    # ~90 days ending 2026-08-11. The macro's LAST n rows share the calendar
    # window with CRV (both end 2026-08-10/11). Fixed 2026-08-11.
    n = min(len(crv_daily), len(px))
    xl = crv_daily[-n:]
    px_tail = px[-n:]
    xr = np.diff(np.log(xl))
    yr = logret(px_tail)
    n = min(len(xr), len(yr))
    macro_rows.append(full_battery(xr[:n], yr[:n], xl[:n], px_tail[:n], 5, 30, name))
with open(f"{OUT}/macro-daily.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(macro_rows[0].keys()))
    w.writeheader()
    w.writerows(macro_rows)
print("  saved -> results/correlation/macro-daily.csv")
print("  summary (L1 linear / L2 spearman / P1 quad / T1 trig / G1 lag / R1 roll):")
for r in macro_rows:
    print(f"    {r['pair']:<18} r={r['L1_pearson_r']:+.3f} rho={r['L2_spearman_rho']:+.3f} "
          f"quad_dR2={r['P1_quad_dR2']:+.5f}(p={r['P1_quad_p']:.3f}) "
          f"trig_R2={r['T1_trig_R2']:.4f}(p={r['T1_trig_p']:.3f}) "
          f"lag={r['G1_lag']:+d}(r={r['G1_lag_r']:+.3f}) roll={r['R1_roll_mean']:+.3f}±{r['R1_roll_std']:.3f}")

print("\ndone")
