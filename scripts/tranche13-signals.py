#!/usr/bin/env python3
"""tranche13-signals.py : Phase 2m: Donchian/Chaikin/HV/RV/vol-stats/Hurst/
fractal/spectral sweep for tranche 13 (catalog entries 2101-2200).

Catalog content of 2101-2200 (verified against MASTERLIST and
RESEARCH-NOTES-T13.md):
  - Donchian derived: %D position, bandwidth, breakouts.
  - Chaikin Volatility, Historical/Realized Volatility (HV, Parkinson).
  - Volatility stats: persistence, half-life, autocorrelation, long
    memory, entropy, complexity, SNR, noise, innovation, surprise,
    jump, break, reversal, continuation, exhaustion, derivatives,
    integral, running stats.
  - Hurst/fractal, spectral concentration, Ljung-Box clustering.
  - 9 needs-other-data entries with kline proxies (see
    RESEARCH-NOTES-T13.md): IV (2114) is a documented skip (no CRV
    options market); the rest are honest kline proxies.

Primitive honesty: the core primitives (sma, ema, rsi, macd, bollinger,
zscore, atr, cci, stochastic, williams_r, obv, mfi, roc, momentum, adx)
are exact. hv, parkinson, chaikin_vol, donchian are exact rolling
implementations. The statistical primitives (rolling_autocorr,
rolling_entropy, hurst_rs, spectral_conc, ljung_box) are exact rolling
implementations of the stated formulas. The needs-other-data proxies are
simplified: hurst_rs uses R/S analysis on log returns with fixed
sub-window lengths, spectral_conc uses a rolling FFT concentration, and
the vol regime cells use hv(20) as the base series. These are honest
kline proxies, not the full multi-source implementations.

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche13-signals.py [--tfs 5m,1h] [--out results/sweep-t13/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t13"
FEE = 0.001
MIN_TRIG = 30

# ---------- primitives (rolling, NaN-aware, window n) ----------
def logret(c):
    return np.diff(np.log(c), prepend=np.log(c[0]))

def hv(c, n=20, ann=365):
    lr = logret(c)
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = lr[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.std(win) * np.sqrt(ann)
    return out

def parkinson(h, lo, n=20, ann=365):
    out = np.full(len(h), np.nan)
    hl = np.log(h / lo)
    for i in range(n - 1, len(h)):
        win = hl[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sqrt(np.mean(win ** 2) / (4 * np.log(2))) * np.sqrt(ann)
    return out

def chaikin_vol(h, lo, n=10, m=10):
    hl = h - lo
    e = ema(hl, n)
    es = np.roll(e, m)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (e - es) / es

def donchian(h, lo, n=20):
    hh = np.full(len(h), np.nan)
    ll = np.full(len(h), np.nan)
    for i in range(n - 1, len(h)):
        hh[i] = np.max(h[i - n + 1:i + 1])
        ll[i] = np.min(lo[i - n + 1:i + 1])
    return hh, ll

def rolling_autocorr(x, lag=1, n=50):
    out = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        a = x[i - n + 1:i + 1]
        b = x[i - n + 1 - lag:i + 1 - lag]
        if np.isnan(a).any() or np.isnan(b).any():
            continue
        if np.std(a) == 0 or np.std(b) == 0:
            continue
        out[i] = np.corrcoef(a, b)[0, 1]
    return out

def rolling_entropy(x, n=50, bins=10):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        counts, _ = np.histogram(win, bins=bins)
        p = counts / n
        p = p[p > 0]
        out[i] = -np.sum(p * np.log(p))
    return out

def hurst_rs(x, n=100):
    out = np.full(len(x), np.nan)
    lengths = [L for L in [10, 20, 40, 80] if L <= n]
    if len(lengths) < 2:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        rs = []
        for L in lengths:
            nseg = n // L
            if nseg < 1:
                continue
            seg_rs = []
            for s in range(nseg):
                seg = win[s * L:(s + 1) * L]
                sd = np.std(seg)
                if sd == 0:
                    continue
                dev = seg - np.mean(seg)
                cum = np.cumsum(dev)
                seg_rs.append((np.max(cum) - np.min(cum)) / sd)
            if seg_rs:
                rs.append(np.mean(seg_rs))
        if len(rs) >= 2:
            log_rs = np.log(np.array(rs))
            log_L = np.log(np.array(lengths[:len(rs)]))
            H = np.polyfit(log_L, log_rs, 1)[0]
            out[i] = H
    return out

def spectral_conc(x, n=128):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        det = win - np.mean(win)
        fft = np.fft.fft(det)
        power = np.abs(fft) ** 2
        power[0] = 0.0
        total = power.sum()
        if total == 0:
            continue
        top = np.sort(power)[-3:]
        out[i] = top.sum() / total
    return out

def ljung_box(x, n=100, lag=5):
    out = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        m = np.mean(win)
        v = np.var(win)
        if v == 0:
            continue
        Q = 0.0
        for k in range(1, lag + 1):
            a = win[:-k]
            b = win[k:]
            acf = np.mean((a - m) * (b - m)) / v
            Q += acf ** 2 / (n - k)
        out[i] = n * (n + 2) * Q
    return out

# ---------- helpers ----------
def _pct(series, n):
    out = np.full(len(series), np.nan)
    for i in range(n, len(series)):
        w = series[i - n:i]
        if np.isnan(w).any():
            continue
        out[i] = (w < series[i]).mean()
    return out

def _runrank(series, n):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        w = series[i - n + 1:i + 1]
        if np.isnan(w).any():
            continue
        out[i] = (w < series[i]).mean()
    return out

def _runz(series, n):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        w = series[i - n + 1:i + 1]
        if np.isnan(w).any():
            continue
        sd = np.std(w)
        if sd == 0:
            continue
        out[i] = (series[i] - np.mean(w)) / sd
    return out

def _runmax(series, n):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        w = series[i - n + 1:i + 1]
        if np.isnan(w).any():
            continue
        out[i] = np.max(w)
    return out

def _runmed(series, n):
    out = np.full(len(series), np.nan)
    for i in range(n - 1, len(series)):
        w = series[i - n + 1:i + 1]
        if np.isnan(w).any():
            continue
        out[i] = np.median(w)
    return out

def _ac1(x, n=50):
    return rolling_autocorr(x, 1, n)

def _halflife(ac1):
    with np.errstate(divide="ignore", invalid="ignore"):
        return -1.0 / np.log(np.maximum(ac1, 1e-6))

def _cumsum_z(x):
    m = np.nanmean(x)
    cs = np.cumsum(np.nan_to_num(x - m))
    return zscore(cs, 50)

# ---------- signal registry ----------
SIGNALS = {}

# Donchian (n=20)
def _donch():
    SIGNALS["donch_pctd_high"] = lambda o, h, lo, c, v: zscore(_dpos(h, lo, c, 20), 20) > 2.0
    SIGNALS["donch_pctd_low"] = lambda o, h, lo, c, v: zscore(_dpos(h, lo, c, 20), 20) < -2.0
    SIGNALS["donch_bw_high"] = lambda o, h, lo, c, v: zscore(_dbw(h, lo, c, 20), 20) > 2.0
    SIGNALS["donch_bw_low"] = lambda o, h, lo, c, v: zscore(_dbw(h, lo, c, 20), 20) < -2.0
    SIGNALS["donch_break_high"] = lambda o, h, lo, c, v: c > donchian(h, lo, 20)[0]
    SIGNALS["donch_break_low"] = lambda o, h, lo, c, v: c < donchian(h, lo, 20)[1]

def _dpos(h, lo, c, n):
    hh, ll = donchian(h, lo, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (c - ll) / (hh - ll)

def _dbw(h, lo, c, n):
    hh, ll = donchian(h, lo, n)
    return (hh - ll) / sma(c, n)

_donch()

# Chaikin / HV / RV
def _vol():
    SIGNALS["chaikin_z_high"] = lambda o, h, lo, c, v: zscore(chaikin_vol(h, lo, 10, 10), 20) > 2.0
    SIGNALS["chaikin_z_low"] = lambda o, h, lo, c, v: zscore(chaikin_vol(h, lo, 10, 10), 20) < -2.0
    SIGNALS["hv_z_high"] = lambda o, h, lo, c, v: zscore(hv(c, 20), 20) > 2.0
    SIGNALS["hv_z_low"] = lambda o, h, lo, c, v: zscore(hv(c, 20), 20) < -2.0
    SIGNALS["hv_ratio_high"] = lambda o, h, lo, c, v: hv(c, 10) / hv(c, 30) > 1.5
    SIGNALS["hv_ratio_low"] = lambda o, h, lo, c, v: hv(c, 10) / hv(c, 30) < 0.67
    SIGNALS["rv_z_high"] = lambda o, h, lo, c, v: zscore(parkinson(h, lo, 20), 20) > 2.0
    SIGNALS["rv_z_low"] = lambda o, h, lo, c, v: zscore(parkinson(h, lo, 20), 20) < -2.0

_vol()

# Volatility regime/stats (base = hv(20) or |logret| series)
def _vstats():
    SIGNALS["vol_regime_high"] = lambda o, h, lo, c, v: _pct(hv(c, 20), 200) > 0.8
    SIGNALS["vol_regime_low"] = lambda o, h, lo, c, v: _pct(hv(c, 20), 200) < 0.2
    SIGNALS["vol_persist_high"] = lambda o, h, lo, c, v: zscore(rolling_autocorr(_sqret(c), 1, 50), 20) > 2.0
    SIGNALS["vol_persist_low"] = lambda o, h, lo, c, v: zscore(rolling_autocorr(_sqret(c), 1, 50), 20) < -2.0
    SIGNALS["vol_halflife_high"] = lambda o, h, lo, c, v: zscore(_halflife(_ac1(_sqret(c))), 20) > 2.0
    SIGNALS["vol_halflife_low"] = lambda o, h, lo, c, v: zscore(_halflife(_ac1(_sqret(c))), 20) < -2.0
    SIGNALS["vol_mr_speed_high"] = lambda o, h, lo, c, v: zscore(1 - _ac1(_sqret(c)), 20) > 2.0
    SIGNALS["vol_mr_speed_low"] = lambda o, h, lo, c, v: zscore(1 - _ac1(_sqret(c)), 20) < -2.0
    SIGNALS["vol_ac_high"] = lambda o, h, lo, c, v: rolling_autocorr(_sqret(c), 1, 50) > 0.5
    SIGNALS["vol_ac_low"] = lambda o, h, lo, c, v: rolling_autocorr(_sqret(c), 1, 50) < 0.1
    SIGNALS["vol_lm_high"] = lambda o, h, lo, c, v: zscore(_longmem(_sqret(c)), 20) > 2.0
    SIGNALS["vol_lm_low"] = lambda o, h, lo, c, v: zscore(_longmem(_sqret(c)), 20) < -2.0
    SIGNALS["vol_ent_high"] = lambda o, h, lo, c, v: zscore(rolling_entropy(logret(c), 50, 10), 20) > 2.0
    SIGNALS["vol_ent_low"] = lambda o, h, lo, c, v: zscore(rolling_entropy(logret(c), 50, 10), 20) < -2.0
    SIGNALS["vol_complex_high"] = lambda o, h, lo, c, v: zscore(spectral_conc(logret(c), 128), 20) > 2.0
    SIGNALS["vol_complex_low"] = lambda o, h, lo, c, v: zscore(spectral_conc(logret(c), 128), 20) < -2.0
    SIGNALS["vol_snr_high"] = lambda o, h, lo, c, v: zscore(_snr(logret(c), 50), 20) > 2.0
    SIGNALS["vol_snr_low"] = lambda o, h, lo, c, v: zscore(_snr(logret(c), 50), 20) < -2.0
    SIGNALS["vol_noise_high"] = lambda o, h, lo, c, v: zscore(_noise(logret(c), 50), 20) > 2.0
    SIGNALS["vol_noise_low"] = lambda o, h, lo, c, v: zscore(_noise(logret(c), 50), 20) < -2.0
    SIGNALS["vol_innov_high"] = lambda o, h, lo, c, v: zscore(_innov(logret(c), 50), 20) > 2.0
    SIGNALS["vol_innov_low"] = lambda o, h, lo, c, v: zscore(_innov(logret(c), 50), 20) < -2.0
    SIGNALS["vol_surprise_high"] = lambda o, h, lo, c, v: zscore(np.abs(logret(c)), 50) > 2.0
    SIGNALS["vol_surprise_low"] = lambda o, h, lo, c, v: zscore(np.abs(logret(c)), 50) < -2.0
    SIGNALS["vol_jump_high"] = lambda o, h, lo, c, v: np.abs(logret(c)) > 4 * _rstd(logret(c), 50)
    SIGNALS["vol_break_high"] = lambda o, h, lo, c, v: _zflip(logret(c), 50, 1.0, 1.0)
    SIGNALS["vol_break_low"] = lambda o, h, lo, c, v: _zflip(logret(c), 50, -1.0, -1.0)
    SIGNALS["vol_rev_high"] = lambda o, h, lo, c, v: _zrev(logret(c), 50, 1.0)
    SIGNALS["vol_cont_high"] = lambda o, h, lo, c, v: _zcont(logret(c), 50, 1.0)
    SIGNALS["vol_exh_high"] = lambda o, h, lo, c, v: _zexh(logret(c), 50)
    SIGNALS["vol_deriv_high"] = lambda o, h, lo, c, v: zscore(_deriv2(hv(c, 20)), 20) > 2.0
    SIGNALS["vol_deriv_low"] = lambda o, h, lo, c, v: zscore(_deriv2(hv(c, 20)), 20) < -2.0
    SIGNALS["vol_integral_high"] = lambda o, h, lo, c, v: _cumsum_z(hv(c, 20)) > 2.0
    SIGNALS["vol_integral_low"] = lambda o, h, lo, c, v: _cumsum_z(hv(c, 20)) < -2.0
    SIGNALS["vol_runmax_high"] = lambda o, h, lo, c, v: zscore(_runmax(hv(c, 20), 50), 20) > 2.0
    SIGNALS["vol_runmax_low"] = lambda o, h, lo, c, v: zscore(_runmax(hv(c, 20), 50), 20) < -2.0
    SIGNALS["vol_runmed_high"] = lambda o, h, lo, c, v: zscore(_runmed(hv(c, 20), 50), 20) > 2.0
    SIGNALS["vol_runmed_low"] = lambda o, h, lo, c, v: zscore(_runmed(hv(c, 20), 50), 20) < -2.0
    SIGNALS["vol_runrank_high"] = lambda o, h, lo, c, v: _runrank(hv(c, 20), 50) > 0.8
    SIGNALS["vol_runrank_low"] = lambda o, h, lo, c, v: _runrank(hv(c, 20), 50) < 0.2
    SIGNALS["vol_runz_high"] = lambda o, h, lo, c, v: _runz(hv(c, 20), 50) > 2.0
    SIGNALS["vol_runz_low"] = lambda o, h, lo, c, v: _runz(hv(c, 20), 50) < -2.0

def _sqret(c):
    return logret(c) ** 2

def _longmem(x):
    out = np.full(len(x), np.nan)
    for i in range(60, len(x)):
        s = 0.0
        ok = True
        for lag in range(1, 11):
            a = x[i - 50 + 1:i + 1]
            b = x[i - 50 + 1 - lag:i + 1 - lag]
            if np.isnan(a).any() or np.isnan(b).any():
                ok = False
                break
            if np.std(a) == 0 or np.std(b) == 0:
                ok = False
                break
            s += np.corrcoef(a, b)[0, 1]
        if ok:
            out[i] = s
    return out

def _snr(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        sd = np.std(win)
        if sd == 0:
            continue
        out[i] = np.mean(win) / sd
    return out

def _noise(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.std(win - np.mean(win))
    return out

def _innov(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = np.abs(x[i - n + 1:i + 1])
        if np.isnan(win).any():
            continue
        out[i] = np.abs(x[i]) - np.mean(win)
    return out

def _rstd(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.std(win)
    return out

def _zflip(x, n, cur, prev):
    z = zscore(x, n)
    zp = np.roll(z, 1)
    return (z > cur) & (zp < prev)

def _zrev(x, n, thresh):
    z = zscore(x, n)
    zp = np.roll(z, 1)
    return (z < -thresh) & (zp > thresh)

def _zcont(x, n, thresh):
    z = zscore(x, n)
    zp = np.roll(z, 1)
    return (z > thresh) & (zp > thresh)

def _zexh(x, n):
    z = zscore(x, n)
    z5 = np.roll(z, 5)
    return (z < -0.5) & (z5 > 2.0)

def _deriv2(x):
    return x - 2 * np.roll(x, 1) + np.roll(x, 2)

_vstats()

# Hurst / fractal / spectral (needs-other-data proxies)
def _hurst():
    SIGNALS["hurst_high"] = lambda o, h, lo, c, v: hurst_rs(logret(c), 100) > 0.6
    SIGNALS["hurst_low"] = lambda o, h, lo, c, v: hurst_rs(logret(c), 100) < 0.4
    SIGNALS["fractal_high"] = lambda o, h, lo, c, v: (2 - hurst_rs(logret(c), 100)) > 1.6
    SIGNALS["fractal_low"] = lambda o, h, lo, c, v: (2 - hurst_rs(logret(c), 100)) < 1.4
    SIGNALS["vol_cluster_high"] = lambda o, h, lo, c, v: zscore(ljung_box(_sqret(c), 100, 5), 20) > 2.0
    SIGNALS["vol_cluster_low"] = lambda o, h, lo, c, v: zscore(ljung_box(_sqret(c), 100, 5), 20) < -2.0

_hurst()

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

    with open(f"{args.out}/tranche13-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche13-sweep.csv")

if __name__ == "__main__":
    main()
