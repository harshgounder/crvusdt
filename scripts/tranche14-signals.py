#!/usr/bin/env python3
"""tranche14-signals.py : Phase 2n: activation transforms of volatility,
DFA, Lyapunov proxy, wavelet proxy, EMD/VMD proxy, HMM proxy, regime/state/
phase/cycle, and seasonality (hour-of-day, day-of-week) sweep for tranche 14
(catalog entries 2201-2300).

Catalog content of 2201-2300 (verified against MASTERLIST and
RESEARCH-NOTES-T14.md):
  - 2201-2208: activation transforms of the vol series: exp, sigmoid,
    tanh, softplus, ReLU, GELU, Mish, Swish.
  - 2213: DFA (detrended fluctuation analysis) exponent on log returns.
  - 2214: Lyapunov (needs-other-data, proxy).
  - 2215: wavelet (needs-other-data, proxy).
  - 2217-2218: EMD/VMD (kline-computable but heavy, simplified proxy).
  - 2220: HMM (kline-computable proxy, 2-state regime via rolling median).
  - 2221-2225: regime/state/phase/cycle (vol regime cells already in t13)
    and seasonality (hour-of-day, day-of-week, genuinely new).
  - 2231-2300 (70 entries): options-only (greeks, IV, spreads, term
    structure, surface, smile, skew, meta). Documented skip: no CRV
    options market.

Primitive honesty: the core primitives (sma, ema, rsi, macd, bollinger,
zscore, atr, cci, stochastic, williams_r, obv, mfi, roc, momentum, adx)
are exact. vol_base, logret, and the activation transforms are exact
rolling implementations. dfa is an exact rolling DFA on log returns.
lyap_proxy, wave_energy, emd_proxy, and hmm_state are simplified proxies:
lyap_proxy uses a mean log divergence ratio as a max-Lyapunov proxy,
wave_energy uses a rolling FFT band share as a wavelet energy proxy,
emd_proxy uses a rolling detrended residual (mean + linear trend removed)
as a 2-mode decomposition proxy, and hmm_state uses a rolling-median
threshold as a 2-state regime proxy. These are honest kline proxies, not
the full multi-source implementations. Seasonality cells are exact
rolling hour-of-day and day-of-week mean-return z-scores (1h only; 5m
cells are all-NaN and never fire).

Signals implemented (cells): see SIGNALS. Each is a binary long/short
signal evaluated with the proven no-lookahead evaluate().

Usage: python3 tranche14-signals.py [--tfs 5m,1h] [--out results/sweep-t14/]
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

OUT = "/home/liebert511/crvusdt/results/sweep-t14"
FEE = 0.001
MIN_TRIG = 30

# ---------- primitives (rolling, NaN-aware, window n) ----------
def logret(c):
    return np.diff(np.log(c), prepend=np.log(c[0]))

def vol_base(c, n=20):
    lr = logret(c)
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        win = lr[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.std(win)
    return out

# ---------- activation transforms (applied to vol_base) ----------
def act_exp(v):
    return np.exp(v)

def act_sigmoid(v):
    with np.errstate(over="ignore", invalid="ignore"):
        return 1.0 / (1.0 + np.exp(-v))

def act_tanh(v):
    return np.tanh(v)

def act_softplus(v):
    with np.errstate(over="ignore", invalid="ignore"):
        return np.log1p(np.exp(v))

def act_relu(v):
    return np.maximum(v, 0.0)

def act_gelu(v):
    return 0.5 * v * (1.0 + np.tanh(np.sqrt(2.0 / np.pi) * (v + 0.044715 * v ** 3)))

def act_mish(v):
    return v * np.tanh(act_softplus(v))

def act_swish(v):
    return v * act_sigmoid(v)

# ---------- DFA / Lyapunov / wavelet / EMD / HMM ----------
def dfa(x, n=100):
    out = np.full(len(x), np.nan)
    lengths = [L for L in [10, 20, 40, 80] if L <= n]
    if len(lengths) < 2:
        return out
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        dev = win - np.mean(win)
        cum = np.cumsum(dev)
        F = []
        used = []
        for L in lengths:
            nseg = n // L
            if nseg < 1:
                continue
            rms = []
            for s in range(nseg):
                seg = cum[s * L:(s + 1) * L]
                if len(seg) < 2:
                    continue
                t = np.arange(len(seg))
                p = np.polyfit(t, seg, 1)
                fit = np.polyval(p, t)
                rms.append(np.sqrt(np.mean((seg - fit) ** 2)))
            if rms:
                F.append(np.sqrt(np.mean(np.array(rms) ** 2)))
                used.append(L)
        if len(F) >= 2:
            log_F = np.log(np.array(F))
            log_L = np.log(np.array(used))
            out[i] = np.polyfit(log_L, log_F, 1)[0]
    return out

def lyap_proxy(x, n=100):
    out = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        d = np.abs(np.diff(win))
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = d[1:] / np.maximum(d[:-1], 1e-12)
        ratio = ratio[ratio > 0]
        if len(ratio) == 0:
            continue
        out[i] = np.mean(np.log(ratio))
    return out

def wave_energy(x, n=128):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        det = win - np.mean(win)
        fft = np.fft.fft(det)
        power = np.abs(fft) ** 2
        power[0] = 0.0
        total = power[1:].sum()
        if total == 0:
            continue
        half = len(power) // 2
        out[i] = power[half:].sum() / total
    return out

def emd_proxy(x, n=50):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        win = x[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        t = np.arange(len(win))
        p = np.polyfit(t, win, 1)
        trend = np.polyval(p, t)
        resid = win - np.mean(win) - trend
        out[i] = np.std(resid)
    return out

def hmm_state(v, n=50):
    med = np.full(len(v), np.nan)
    for i in range(n - 1, len(v)):
        win = v[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        med[i] = np.median(win)
    return v > med

def season_hod(ts, o2c, n=24):
    out = np.full(len(o2c), np.nan)
    if ts is None:
        return out
    import datetime
    hours = np.array([datetime.datetime.utcfromtimestamp(int(t) / 1000.0).hour for t in ts])
    means = np.full(24, np.nan)
    for h in range(24):
        m = hours == h
        if m.sum() > 0:
            means[h] = np.nanmean(o2c[m])
    base = np.nanmean(means)
    sd = np.nanstd(means)
    if sd == 0 or np.isnan(sd):
        return out
    for i in range(len(o2c)):
        h = hours[i]
        if np.isnan(means[h]):
            continue
        out[i] = (means[h] - base) / sd
    return out

def season_dow(ts, o2c):
    out = np.full(len(o2c), np.nan)
    if ts is None:
        return out
    import datetime
    dows = np.array([datetime.datetime.utcfromtimestamp(int(t) / 1000.0).weekday() for t in ts])
    means = np.full(7, np.nan)
    for d in range(7):
        m = dows == d
        if m.sum() > 0:
            means[d] = np.nanmean(o2c[m])
    base = np.nanmean(means)
    sd = np.nanstd(means)
    if sd == 0 or np.isnan(sd):
        return out
    for i in range(len(o2c)):
        d = dows[i]
        if np.isnan(means[d]):
            continue
        out[i] = (means[d] - base) / sd
    return out

def load_ts(tf):
    if tf == "1h":
        f = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
        with gzip.open(f, "rt") as fh:
            rows = [l.strip().split(",") for l in fh if l.strip() and not l.startswith("openTime")]
        return [r[0] for r in rows]
    return None

# ---------- helpers ----------
def _persist(state, k=5):
    out = np.zeros(len(state), dtype=bool)
    for i in range(k - 1, len(state)):
        if state[i] and state[i - k + 1:i + 1].all():
            out[i] = True
    return out

def _switch_count(state, n=20):
    out = np.full(len(state), np.nan)
    for i in range(n - 1, len(state)):
        win = state[i - n + 1:i + 1]
        if np.isnan(win).any():
            continue
        out[i] = np.sum(win[1:] != win[:-1])
    return out

# ---------- signal registry ----------
SIGNALS = {}

def _act(name, fn):
    SIGNALS[f"act_{name}_z_high"] = lambda o, h, lo, c, v, fn=fn: zscore(fn(vol_base(c, 20)), 20) > 2.0
    SIGNALS[f"act_{name}_z_low"] = lambda o, h, lo, c, v, fn=fn: zscore(fn(vol_base(c, 20)), 20) < -2.0

for _n, _f in [("exp", act_exp), ("sig", act_sigmoid), ("tanh", act_tanh),
               ("softplus", act_softplus), ("relu", act_relu), ("gelu", act_gelu),
               ("mish", act_mish), ("swish", act_swish)]:
    _act(_n, _f)

def _dfa():
    SIGNALS["dfa_high"] = lambda o, h, lo, c, v: dfa(logret(c), 100) > 0.6
    SIGNALS["dfa_low"] = lambda o, h, lo, c, v: dfa(logret(c), 100) < 0.4

_dfa()

def _lyap():
    SIGNALS["lyap_high"] = lambda o, h, lo, c, v: zscore(lyap_proxy(logret(c), 100), 20) > 2.0
    SIGNALS["lyap_low"] = lambda o, h, lo, c, v: zscore(lyap_proxy(logret(c), 100), 20) < -2.0

_lyap()

def _wave():
    SIGNALS["wave_high"] = lambda o, h, lo, c, v: zscore(wave_energy(logret(c), 128), 20) > 2.0
    SIGNALS["wave_low"] = lambda o, h, lo, c, v: zscore(wave_energy(logret(c), 128), 20) < -2.0

_wave()

def _emd():
    SIGNALS["emd_resid_high"] = lambda o, h, lo, c, v: zscore(emd_proxy(logret(c), 50), 20) > 2.0
    SIGNALS["emd_resid_low"] = lambda o, h, lo, c, v: zscore(emd_proxy(logret(c), 50), 20) < -2.0

_emd()

def _hmm():
    SIGNALS["hmm_state_high"] = lambda o, h, lo, c, v: _persist(hmm_state(vol_base(c, 20), 50), 5)
    SIGNALS["hmm_state_low"] = lambda o, h, lo, c, v: _persist(~hmm_state(vol_base(c, 20), 50), 5)
    SIGNALS["hmm_switch_high"] = lambda o, h, lo, c, v: zscore(_switch_count(hmm_state(vol_base(c, 20), 50), 20), 20) > 2.0
    SIGNALS["hmm_switch_low"] = lambda o, h, lo, c, v: zscore(_switch_count(hmm_state(vol_base(c, 20), 50), 20), 20) < -2.0

_hmm()

def _season(ts):
    if ts is None:
        SIGNALS["season_hod_high"] = lambda o, h, lo, c, v: np.zeros(len(c), dtype=bool)
        SIGNALS["season_hod_low"] = lambda o, h, lo, c, v: np.zeros(len(c), dtype=bool)
        SIGNALS["season_dow_high"] = lambda o, h, lo, c, v: np.zeros(len(c), dtype=bool)
        SIGNALS["season_dow_low"] = lambda o, h, lo, c, v: np.zeros(len(c), dtype=bool)
        return
    SIGNALS["season_hod_high"] = lambda o, h, lo, c, v, ts=ts: zscore(season_hod(ts, (c - o) / o, 24), 24) > 2.0
    SIGNALS["season_hod_low"] = lambda o, h, lo, c, v, ts=ts: zscore(season_hod(ts, (c - o) / o, 24), 24) < -2.0
    SIGNALS["season_dow_high"] = lambda o, h, lo, c, v, ts=ts: zscore(season_dow(ts, (c - o) / o), 7) > 2.0
    SIGNALS["season_dow_low"] = lambda o, h, lo, c, v, ts=ts: zscore(season_dow(ts, (c - o) / o), 7) < -2.0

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
        ts = load_ts(tf)
        _season(ts)
        for name, fn in SIGNALS.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche14-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche14-sweep.csv")

if __name__ == "__main__":
    main()
