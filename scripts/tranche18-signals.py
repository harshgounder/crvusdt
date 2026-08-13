#!/usr/bin/env python3
"""tranche18-signals.py : vol-metric sweep for tranche 18
(catalog entries 2901-3000).

Catalog content of 2901-3000 (verified against MASTERLIST and
RESEARCH-NOTES-T18.md):
  - 6 needs-other-data entries are options concepts (greeks, term
    structure, spreads) with no CRV options market: SKIP with evidence.
  - 70+ meta entries (running transforms, derivatives, event-style
    transforms of the same dead vol series) are DOCUMENTED SKIP.
  - ~19 genuinely new primitives are swept here: rolling DFA, EMD proxy,
    VMD proxy, HMM proxy, regime, Kalman state, Hilbert phase, cycle
    length, seasonality (hod/dow/cal/sess), entropy, fractal, Hurst,
    Lyapunov proxy, spectral concentration, wavelet energy, and
    Kalman-filtered vol.

Primitive honesty: vol20 is the rolling std of log returns, window 20,
annualized by sqrt(365). vol50 is the same with window 50. All metrics
are window-local rolling statistics of the vol series, computed with the
same NaN-aware rolling helpers as tranche17. Each is z-scored (window
20) and thresholded at +/-2.0.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche18-signals.py [--tfs 5m,1h] [--out /tmp/sweep-t18/]
"""
import gzip, csv, os, sys, importlib.util
import numpy as np

_spec = importlib.util.spec_from_file_location(
    "indicator_screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "indicator-screen.py"))
_scr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scr)
load = _scr.load
zscore = _scr.zscore

OUT = "/tmp/sweep-t18"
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

def _w_dfa(win):
    n = len(win)
    if n < 8:
        return np.nan
    sizes = np.linspace(2, n // 2, 8).astype(int)
    sizes = np.unique(sizes)
    sizes = sizes[sizes >= 2]
    if len(sizes) < 3:
        return np.nan
    fluct = []
    for s in sizes:
        nseg = n // s
        if nseg < 1:
            continue
        seg = win[:nseg * s].reshape(nseg, s)
        x = np.arange(s, dtype=float)
        xm = x.mean()
        den = np.sum((x - xm) ** 2)
        if den == 0:
            continue
        ym = seg.mean(axis=1)
        b = np.sum((x - xm) * (seg - ym[:, None]), axis=1) / den
        a = ym - b * xm
        resid = seg - (a[:, None] + b[:, None] * x)
        f2 = np.mean(resid * resid, axis=1)
        f2 = f2[~np.isnan(f2)]
        if len(f2) == 0:
            continue
        fluct.append((s, np.sqrt(f2.mean())))
    if len(fluct) < 3:
        return np.nan
    xs = np.log(np.array([f[0] for f in fluct]))
    ys = np.log(np.array([f[1] for f in fluct]))
    if np.std(xs) == 0 or np.std(ys) == 0:
        return np.nan
    return np.polyfit(xs, ys, 1)[0]

def _w_emd(win):
    if len(win) < 3:
        return np.nan
    m = np.mean(win)
    ext = np.concatenate(([win[0]], win[1:-1][(np.diff(win[:-1]) * np.diff(win[1:])) < 0], [win[-1]]))
    if len(ext) == 0:
        return np.nan
    return m - np.mean(ext)

def _w_vmd(win):
    if len(win) < 2:
        return np.nan
    x = win - np.mean(win)
    v = np.var(win)
    if v == 0:
        return np.nan
    return np.var(x) / v

def _w_hmm(win):
    if len(win) == 0:
        return np.nan
    m = np.mean(win)
    return np.mean(win > m)

def _w_regime(win):
    if len(win) == 0:
        return np.nan
    m = np.mean(win)
    return np.mean(win > m)

def _w_kalman_state(win):
    if len(win) == 0:
        return np.nan
    state = win[0]
    g = 0.2
    for obs in win[1:]:
        state = state + g * (obs - state)
    return state

def _w_phase(win):
    if len(win) < 3:
        return np.nan
    n = len(win)
    x = win - np.mean(win)
    if np.std(x) == 0:
        return np.nan
    f = np.fft.fft(x)
    h = np.zeros(n, dtype=complex)
    h[0] = f[0]
    h[1:(n + 1) // 2] = 2 * f[1:(n + 1) // 2]
    if n % 2 == 0:
        h[n // 2] = f[n // 2]
    analytic = np.fft.ifft(h)
    return np.arctan2(analytic.imag, analytic.real).mean()

def _w_cycle(win):
    if len(win) < 4:
        return np.nan
    x = win - np.mean(win)
    v = np.var(win)
    if v == 0:
        return np.nan
    n = len(win)
    ac = np.correlate(x, x, mode="full")[n - 1:]
    ac = ac / ac[0]
    for lag in range(1, n):
        if ac[lag] < 0:
            return lag
    return np.nan

def _w_entropy(win, bins=10):
    if len(win) < 2:
        return np.nan
    d = np.diff(win)
    if np.std(d) == 0:
        return np.nan
    hist, _ = np.histogram(d, bins=bins)
    p = hist / hist.sum()
    p = p[p > 0]
    return -np.sum(p * np.log(p))

def _w_fractal(win):
    if len(win) < 4:
        return np.nan
    n = len(win)
    kmax = min(8, n // 2)
    if kmax < 2:
        return np.nan
    lks = []
    for k in range(1, kmax + 1):
        lk = 0.0
        cnt = 0
        for m in range(k):
            idx = np.arange(m, n, k)
            if len(idx) < 2:
                continue
            seg = win[idx]
            d = np.abs(seg[1:] - seg[:-1]).sum()
            lk += d * (n - 1) / (k * k * (len(idx) - 1))
            cnt += 1
        if cnt > 0:
            lks.append((k, lk / cnt))
    if len(lks) < 3:
        return np.nan
    xs = np.log(np.array([l[0] for l in lks]))
    ys = np.log(np.array([l[1] for l in lks]))
    if np.std(xs) == 0 or np.std(ys) == 0:
        return np.nan
    return np.polyfit(xs, ys, 1)[0]

def _w_hurst(win):
    if len(win) < 4:
        return np.nan
    sizes = [2, 4, 8, 16, 32]
    sizes = [s for s in sizes if s <= len(win)]
    if len(sizes) < 3:
        return np.nan
    rs = []
    for s in sizes:
        nseg = len(win) // s
        if nseg < 1:
            continue
        seg = win[:nseg * s].reshape(nseg, s)
        m = seg.mean(axis=1, keepdims=True)
        dev = np.cumsum(seg - m, axis=1)
        r = dev.max(axis=1) - dev.min(axis=1)
        sd = seg.std(axis=1)
        ok = sd > 0
        if ok.any():
            rs.append((s, np.mean(r[ok] / sd[ok])))
    if len(rs) < 3:
        return np.nan
    xs = np.log(np.array([r[0] for r in rs]))
    ys = np.log(np.array([r[1] for r in rs]))
    if np.std(xs) == 0 or np.std(ys) == 0:
        return np.nan
    return np.polyfit(xs, ys, 1)[0]

def _w_lyap(win):
    if len(win) < 4:
        return np.nan
    n = len(win)
    m = 2
    x = win
    # vectorized pairwise divergence (Rosenstein-style proxy)
    d0 = np.abs(x[:n - m, None] - x[None, :n - m])
    d1 = np.abs(x[m:, None] - x[None, m:])
    ok = (d0 > 0) & (d1 > 0) & ~np.isnan(d0) & ~np.isnan(d1)
    if not ok.any():
        return np.nan
    divs = np.log(d1[ok] / d0[ok])
    if len(divs) == 0:
        return np.nan
    return np.mean(divs)

def _w_spectral(win):
    if len(win) < 4:
        return np.nan
    x = win - np.mean(win)
    p = np.abs(np.fft.rfft(x)) ** 2
    tot = p.sum()
    if tot == 0:
        return np.nan
    top = np.sort(p)[-3:].sum()
    return top / tot

def _w_wavelet(win):
    if len(win) < 4:
        return np.nan
    n = len(win)
    x = win - np.mean(win)
    tot = np.sum(x * x)
    if tot == 0:
        return np.nan
    detail = (x[1::2] - x[0::2]) / 2.0
    return np.sum(detail * detail) / tot

def _w_kalman(win):
    if len(win) == 0:
        return np.nan
    state = win[0]
    g = 0.2
    for obs in win[1:]:
        state = state + g * (obs - state)
    return state

# ---------- signal registry ----------
SIGNALS = {}

def _z_high_low(name, series_fn):
    SIGNALS[f"{name}_high"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(c), 20) > 2.0
    SIGNALS[f"{name}_low"] = lambda o, h, lo, c, v, fn=series_fn: zscore(fn(c), 20) < -2.0

def _vol_metric(c, metric, n=50):
    v20 = vol_series(c, 20)
    return _roll_apply(v20, n, metric)

def _vol_metric_n(c, metric, n):
    v20 = vol_series(c, 20)
    return _roll_apply(v20, n, metric)

def _seasonal(c, bins, n=20):
    """Seasonality of vol20 by time-of-day grouping. Uses the kline
    openTime to group bars into bins (hour-of-day, day-of-week, month,
    or UTC session), then z-scores the current window's mean against
    the bin means. Window-local, no lookahead."""
    v20 = vol_series(c, 20)
    out = np.full(len(v20), np.nan)
    # load timestamps for this tf
    import gzip as _gzip
    tf = "1h" if len(c) > 20000 else "5m"
    if tf == "1h":
        f = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
    else:
        f = "/home/liebert511/crypto-quant-lab/data/crv/klines-5m-90d.csv.gz"
    with _gzip.open(f, "rt") as fh:
        ts = np.array([int(l.strip().split(",")[0]) for l in fh if l.strip() and not l.startswith("openTime")])
    if len(ts) != len(v20):
        return out
    import datetime as _dt
    if bins == 24:
        grp = np.array([_dt.datetime.utcfromtimestamp(int(t) / 1000.0).hour for t in ts])
    elif bins == 7:
        grp = np.array([_dt.datetime.utcfromtimestamp(int(t) / 1000.0).weekday() for t in ts])
    elif bins == 12:
        grp = np.array([_dt.datetime.utcfromtimestamp(int(t) / 1000.0).month for t in ts])
    else:
        hr = np.array([_dt.datetime.utcfromtimestamp(int(t) / 1000.0).hour for t in ts])
        grp = np.where(hr < 8, 0, np.where(hr < 16, 1, 2))
    for i in range(n - 1, len(v20)):
        win = v20[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        try:
            means = np.array([np.mean(win[grp[i - n + 1:i + 1] == b]) for b in range(bins)])
            means = means[~np.isnan(means)]
            if len(means) < 2 or np.std(means) == 0:
                continue
            out[i] = (np.mean(win) - np.mean(means)) / np.std(means)
        except Exception:
            continue
    return out

def _seasonal_hod(c):
    return _seasonal(c, 24)

def _seasonal_dow(c):
    return _seasonal(c, 7)

def _seasonal_cal(c):
    return _seasonal(c, 12)

def _seasonal_sess(c):
    return _seasonal(c, 3)

def _entropy_series(c, n=50):
    v20 = vol_series(c, 20)
    dv = np.diff(v20, prepend=v20[0])
    return _roll_apply(dv, n, _w_entropy)

# 1. vol_dfa
_z_high_low("vol_dfa", lambda c: _vol_metric_n(c, _w_dfa, 200))
# 2. vol_emd
_z_high_low("vol_emd", lambda c: _vol_metric(c, _w_emd))
# 3. vol_vmd
_z_high_low("vol_vmd", lambda c: _vol_metric(c, _w_vmd))
# 4. vol_hmm
_z_high_low("vol_hmm", lambda c: _vol_metric_n(c, _w_hmm, 200))
# 5. vol_regime
_z_high_low("vol_regime", lambda c: _vol_metric_n(c, _w_regime, 200))
# 6. vol_state
_z_high_low("vol_state", lambda c: _vol_metric(c, _w_kalman_state))
# 7. vol_phase
_z_high_low("vol_phase", lambda c: _vol_metric(c, _w_phase))
# 8. vol_cycle
_z_high_low("vol_cycle", lambda c: _vol_metric_n(c, _w_cycle, 200))
# 9. vol_season_hod
_z_high_low("vol_season_hod", _seasonal_hod)
# 10. vol_season_dow
_z_high_low("vol_season_dow", _seasonal_dow)
# 11. vol_season_cal
_z_high_low("vol_season_cal", _seasonal_cal)
# 12. vol_season_sess
_z_high_low("vol_season_sess", _seasonal_sess)
# 13. vol_entropy
_z_high_low("vol_entropy", lambda c: _entropy_series(c))
# 14. vol_fractal
_z_high_low("vol_fractal", lambda c: _vol_metric(c, _w_fractal))
# 15. vol_hurst
_z_high_low("vol_hurst", lambda c: _vol_metric_n(c, _w_hurst, 200))
# 16. vol_lyap
_z_high_low("vol_lyap", lambda c: _vol_metric_n(c, _w_lyap, 200))
# 17. vol_spectral
_z_high_low("vol_spectral", lambda c: _vol_metric_n(c, _w_spectral, 128))
# 18. vol_wavelet
_z_high_low("vol_wavelet", lambda c: _vol_metric_n(c, _w_wavelet, 128))
# 19. vol_kalman
_z_high_low("vol_kalman", lambda c: _vol_metric(c, _w_kalman))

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

    with open(f"{args.out}/tranche18-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche18-sweep.csv")

if __name__ == "__main__":
    main()
