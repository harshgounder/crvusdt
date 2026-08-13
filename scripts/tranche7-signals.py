#!/usr/bin/env python3
"""tranche7-signals.py — Phase 2g: NEW primitives + signals for tranche 7
(indicators 601-700). Extends the proven pipeline.

New families mapped from catalog ranks 601-700:
  - Adaptive/weighted MAs (620, 635, 658, 667, 669, 672, 674, 675, 678,
    680, 681, 697, 698, 699): DEMA, HEMA, HMA, KAMA, FRAMA, JMA (approx),
    Gaussian, Hann, Kaiser, Epanechnikov, Dolph-Chebyshev -> z-score of
    (c - MA), same shape as tranche-1 zscore.
  - Entropy of X (643-653): rolling entropy of ADX, ATR, CMF, MACD,
    MFI, OBV, volume -> z-score of entropy series.
  - Return entropies (629, 630, 668, 689, 696): differential (Gaussian
    analytic), fuzzy (histogram proxy), increment (sign pattern),
    joint (2D histogram of (r_t, r_{t-1})).
  - Hurst exponent (683-687): R/S and DFA implementations.
  - Fractal dimension (663-666): Higuchi implementation.
  - Robust means (679-682, 693-695): Huber, Hodges-Lehmann. Jackknife/
    James-Stein/empirical-Bayes collapse to the sample mean (already
    swept as zscore in tranche 1) — skipped with honest note.
  - Skipped honestly: IV/vol-surface families (603-611, 613-619,
    624-628, 636-642, 656-657, 659-662, 691-692, 700) need options
    data or are non-kline signals.

Usage: python3 tranche7-signals.py [--tfs 5m,1h] [--out results/sweep-t7/]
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
zscore = _scr.zscore
atr = _scr.atr
adx = _scr.adx
mfi = _scr.mfi
obv = _scr.obv
macd = _scr.macd

OUT = "/home/liebert511/crvusdt/results/sweep-t7"
FEE = 0.001
MIN_TRIG = 30

# ---------- weighted MA helpers ----------
def wma_apply(c, n, w):
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = np.dot(c[i - n + 1:i + 1], w)
    return out

def wma(c, n):
    w = np.arange(1, n + 1)
    return wma_apply(c, n, w / w.sum())

def dema(c, n=20):
    e1 = ema(c, n)
    return 2 * e1 - ema(e1, n)

def hema(c, n=20):
    e1 = ema(c, n)
    e2 = ema(e1, n)
    e3 = ema(e2, n)
    return 3 * e1 - 3 * e2 + e3

def hma(c, n=20):
    half = max(2, n // 2)
    raw = 2 * wma(c, half) - wma(c, n)
    return wma(np.nan_to_num(raw), half)

def kama(c, n=10, fast=2, slow=30):
    out = np.full(len(c), np.nan)
    er = np.zeros(len(c))
    for i in range(n, len(c)):
        change = abs(c[i] - c[i - n])
        vol = np.sum(np.abs(np.diff(c[i - n:i + 1])))
        er[i] = change / vol if vol > 0 else 0.0
    sc = (er * (2.0 / (fast + 1) - 2.0 / (slow + 1)) + 2.0 / (slow + 1)) ** 2
    out[n] = c[n]
    for i in range(n + 1, len(c)):
        out[i] = out[i - 1] + sc[i] * (c[i] - out[i - 1])
    return out

def frama(c, n=20):
    out = np.full(len(c), np.nan)
    out[n] = c[n]
    half = n // 2
    for i in range(n + 1, len(c)):
        seg = c[i - n:i]
        h1 = seg[:half].max() - seg[:half].min()
        h2 = seg[half:].max() - seg[half:].min()
        h = seg.max() - seg.min()
        if h > 0 and h1 > 0 and h2 > 0:
            D = (np.log(h1 + h2) - np.log(h)) / np.log(2)
            alpha = np.exp(-4.6 * (D - 1))
            alpha = min(max(alpha, 0.01), 1.0)
        else:
            alpha = 0.2
        out[i] = alpha * c[i] + (1 - alpha) * out[i - 1]
    return out

def jma_approx(c, n=20):
    """Jurik approximation: adaptive EMA with momentum-scaled alpha."""
    out = np.full(len(c), np.nan)
    out[n] = c[n]
    base = 2.0 / (n + 1)
    for i in range(n + 1, len(c)):
        sd = np.std(c[i - n:i])
        mom = c[i] - c[i - n]
        alpha = base + 0.5 * np.tanh(mom / (sd + 1e-12)) * base
        alpha = min(max(alpha, 0.01), 1.0)
        out[i] = alpha * c[i] + (1 - alpha) * out[i - 1]
    return out

def window_ma(c, n, w):
    return wma_apply(c, n, w / w.sum())

def gauss_w(n):
    x = np.arange(n) - (n - 1) / 2
    return np.exp(-x ** 2 / (2 * (n / 6) ** 2))

def hann_w(n):
    return 0.5 * (1 - np.cos(2 * np.pi * np.arange(n) / (n - 1)))

def kaiser_w(n, beta=6.0):
    from numpy import i0
    x = np.arange(n) / ((n - 1) / 2) - 1
    return i0(beta * np.sqrt(1 - x ** 2)) / i0(beta)

def epanech_w(n):
    x = np.linspace(-1, 1, n)
    return 0.75 * (1 - x ** 2)

def dolph_w(n):
    """Dolph-Chebyshev window (approx via Chebyshev polynomial)."""
    x = np.cos(np.pi * np.arange(n) / (n - 1))
    return np.cos((n - 1) * np.arccos(x * np.cos(np.pi / (2 * (n - 1)))))

# ---------- entropy helpers ----------
def rolling_entropy(x, w=50, b=10):
    from numpy.lib.stride_tricks import sliding_window_view
    x = np.asarray(x, dtype=float)
    n = len(x)
    out = np.full(n, np.nan)
    if n < w:
        return out
    sw = sliding_window_view(x, w)
    lo, hi = np.nanmin(x), np.nanmax(x)
    if not np.isfinite(hi - lo) or hi - lo < 1e-12:
        return out
    edges = np.linspace(lo, hi, b + 1)
    idx = np.clip(np.digitize(sw, edges) - 1, 0, b - 1)
    for i in range(sw.shape[0]):
        hist = np.bincount(idx[i], minlength=b).astype(float)
        p = hist[hist > 0] / hist.sum()
        out[i + w - 1] = -np.sum(p * np.log(p))
    return out

def ent_diff_gauss(c, w=50):
    """Differential entropy of returns: 0.5*log(2*pi*e*var)."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        v = np.var(r[i - w:i])
        if v > 0:
            out[i] = 0.5 * np.log(2 * np.pi * np.e * v)
    return out

def ent_increment(c, w=50):
    """Entropy of up/down/flat sign pattern over window."""
    d = np.sign(np.diff(c))
    out = np.full(len(c), np.nan)
    for i in range(w, len(c)):
        win = d[i - w:i]
        p_up = np.mean(win > 0)
        p_dn = np.mean(win < 0)
        p_fl = np.mean(win == 0)
        ps = np.array([p for p in (p_up, p_dn, p_fl) if p > 0])
        out[i] = -np.sum(ps * np.log(ps))
    return out

def ent_joint(c, w=50, b=8):
    """Joint entropy of (r_t, r_{t-1}) via 2D histogram."""
    r = np.diff(c) / c[:-1]
    out = np.full(len(c), np.nan)
    lo, hi = np.nanmin(r), np.nanmax(r)
    if not np.isfinite(hi - lo) or hi - lo < 1e-12:
        return out
    edges = np.linspace(lo, hi, b + 1)
    for i in range(w + 1, len(c)):
        win = r[i - w:i]
        i1 = np.clip(np.digitize(win[:-1], edges) - 1, 0, b - 1)
        i2 = np.clip(np.digitize(win[1:], edges) - 1, 0, b - 1)
        hist = np.bincount(i1 * b + i2, minlength=b * b).astype(float)
        p = hist[hist > 0] / hist.sum()
        out[i] = -np.sum(p * np.log(p))
    return out

# ---------- Hurst / fractal ----------
def hurst_rs(x, w=256, stride=1):
    out = np.full(len(x), np.nan)
    for i in range(w, len(x), stride):
        seg = x[i - w:i]
        scales = [w // 4, w // 2, w]
        rs, ns = [], []
        for s in scales:
            if s < 8:
                continue
            k = w // s
            vals = []
            for j in range(k):
                chunk = seg[j * s:(j + 1) * s]
                m = chunk.mean()
                dev = np.cumsum(chunk - m)
                R = dev.max() - dev.min()
                S = chunk.std()
                if S > 0:
                    vals.append(R / S)
            if vals:
                rs.append(np.mean(vals))
                ns.append(s)
        if len(rs) >= 2:
            out[i] = np.polyfit(np.log(ns), np.log(rs), 1)[0]
    return out

def hurst_dfa(x, w=256, stride=1):
    out = np.full(len(x), np.nan)
    for i in range(w, len(x), stride):
        seg = x[i - w:i]
        y = np.cumsum(seg - seg.mean())
        scales = [w // 4, w // 2, w]
        fs, ns = [], []
        for s in scales:
            if s < 8:
                continue
            k = w // s
            vals = []
            for j in range(k):
                chunk = y[j * s:(j + 1) * s]
                t = np.arange(len(chunk))
                coef = np.polyfit(t, chunk, 1)
                trend = np.polyval(coef, t)
                vals.append(np.sqrt(np.mean((chunk - trend) ** 2)))
            if vals:
                fs.append(np.mean(vals))
                ns.append(s)
        if len(fs) >= 2:
            out[i] = np.polyfit(np.log(ns), np.log(fs), 1)[0]
    return out

def higuchi_fd(x, w=256, kmax=8, stride=1):
    out = np.full(len(x), np.nan)
    for i in range(w, len(x), stride):
        seg = x[i - w:i]
        L = []
        for k in range(1, kmax + 1):
            lk = 0.0
            for m in range(k):
                idxs = np.arange(m, w, k)
                if len(idxs) < 2:
                    continue
                s = seg[idxs]
                lk += np.sum(np.abs(np.diff(s))) * (w - 1) / (k * len(idxs))
            if lk > 0:
                L.append((np.log(1.0 / k), np.log(lk)))
        if len(L) >= 2:
            out[i] = -np.polyfit([a for a, _ in L], [b for _, b in L], 1)[0]
    return out

# ---------- robust means ----------
def huber_mean(x, k=1.5, iters=3):
    m = np.median(x)
    for _ in range(iters):
        d = x - m
        s = 1.4826 * np.median(np.abs(d))
        if s < 1e-12:
            break
        w = np.where(np.abs(d) <= k * s, 1.0, k * s / np.abs(d))
        m = np.sum(w * x) / np.sum(w)
    return m

def hodges_lehmann(x):
    n = len(x)
    if n > 40:
        x = x[np.linspace(0, n - 1, 40).astype(int)]
    pairs = (x[:, None] + x[None, :]) / 2
    return np.median(pairs[np.triu_indices(len(x), 1)])

def robust_z(c, est, n=30):
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        win = c[i - n:i]
        m = est(win)
        sd = np.std(win)
        if sd > 0:
            out[i] = (c[i] - m) / sd
    return out

# ---------- CMF (from tranche 6) ----------
def cmf(h, lo, c, v, n=20):
    clv = ((c - lo) - (h - c)) / (h - lo + 1e-10)
    mf = clv * v
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        vs = v[i - n + 1:i + 1].sum()
        if vs > 0:
            out[i] = mf[i - n + 1:i + 1].sum() / vs
    return out

# ---------- signal registry ----------
SIGNALS_T7 = {
    # adaptive/weighted MAs
    "dema_z_high": lambda o,h,lo,c,v: zscore(c - dema(c), 20) > 2.0,
    "dema_z_low": lambda o,h,lo,c,v: zscore(c - dema(c), 20) < -2.0,
    "hema_z_high": lambda o,h,lo,c,v: zscore(c - hema(c), 20) > 2.0,
    "hema_z_low": lambda o,h,lo,c,v: zscore(c - hema(c), 20) < -2.0,
    "hma_z_high": lambda o,h,lo,c,v: zscore(c - hma(c), 20) > 2.0,
    "hma_z_low": lambda o,h,lo,c,v: zscore(c - hma(c), 20) < -2.0,
    "kama_z_high": lambda o,h,lo,c,v: zscore(c - kama(c), 20) > 2.0,
    "kama_z_low": lambda o,h,lo,c,v: zscore(c - kama(c), 20) < -2.0,
    "frama_z_high": lambda o,h,lo,c,v: zscore(c - frama(c), 20) > 2.0,
    "frama_z_low": lambda o,h,lo,c,v: zscore(c - frama(c), 20) < -2.0,
    "jma_z_high": lambda o,h,lo,c,v: zscore(c - jma_approx(c), 20) > 2.0,
    "jma_z_low": lambda o,h,lo,c,v: zscore(c - jma_approx(c), 20) < -2.0,
    "gauss_z_high": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, gauss_w(20)), 20) > 2.0,
    "gauss_z_low": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, gauss_w(20)), 20) < -2.0,
    "hann_z_high": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, hann_w(20)), 20) > 2.0,
    "hann_z_low": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, hann_w(20)), 20) < -2.0,
    "kaiser_z_high": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, kaiser_w(20)), 20) > 2.0,
    "kaiser_z_low": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, kaiser_w(20)), 20) < -2.0,
    "epanech_z_high": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, epanech_w(20)), 20) > 2.0,
    "epanech_z_low": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, epanech_w(20)), 20) < -2.0,
    "dolph_z_high": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, dolph_w(20)), 20) > 2.0,
    "dolph_z_low": lambda o,h,lo,c,v: zscore(c - window_ma(c, 20, dolph_w(20)), 20) < -2.0,
    # entropy of X
    "ent_adx_high": lambda o,h,lo,c,v: zscore(rolling_entropy(adx(h, lo, c, 14)), 20) > 2.0,
    "ent_adx_low": lambda o,h,lo,c,v: zscore(rolling_entropy(adx(h, lo, c, 14)), 20) < -2.0,
    "ent_atr_high": lambda o,h,lo,c,v: zscore(rolling_entropy(atr(h, lo, c, 14)), 20) > 2.0,
    "ent_atr_low": lambda o,h,lo,c,v: zscore(rolling_entropy(atr(h, lo, c, 14)), 20) < -2.0,
    "ent_cmf_high": lambda o,h,lo,c,v: zscore(rolling_entropy(cmf(h, lo, c, v)), 20) > 2.0,
    "ent_cmf_low": lambda o,h,lo,c,v: zscore(rolling_entropy(cmf(h, lo, c, v)), 20) < -2.0,
    "ent_macd_high": lambda o,h,lo,c,v: zscore(rolling_entropy(macd(c)[0]), 20) > 2.0,
    "ent_macd_low": lambda o,h,lo,c,v: zscore(rolling_entropy(macd(c)[0]), 20) < -2.0,
    "ent_mfi_high": lambda o,h,lo,c,v: zscore(rolling_entropy(mfi(h, lo, c, v, 14)), 20) > 2.0,
    "ent_mfi_low": lambda o,h,lo,c,v: zscore(rolling_entropy(mfi(h, lo, c, v, 14)), 20) < -2.0,
    "ent_obv_high": lambda o,h,lo,c,v: zscore(rolling_entropy(obv(c, v)), 20) > 2.0,
    "ent_obv_low": lambda o,h,lo,c,v: zscore(rolling_entropy(obv(c, v)), 20) < -2.0,
    "ent_vol_high": lambda o,h,lo,c,v: zscore(rolling_entropy(v), 20) > 2.0,
    "ent_vol_low": lambda o,h,lo,c,v: zscore(rolling_entropy(v), 20) < -2.0,
    # return entropies
    "ent_diff_high": lambda o,h,lo,c,v: zscore(ent_diff_gauss(c), 20) > 2.0,
    "ent_diff_low": lambda o,h,lo,c,v: zscore(ent_diff_gauss(c), 20) < -2.0,
    "ent_incr_high": lambda o,h,lo,c,v: zscore(ent_increment(c), 20) > 2.0,
    "ent_incr_low": lambda o,h,lo,c,v: zscore(ent_increment(c), 20) < -2.0,
    "ent_joint_high": lambda o,h,lo,c,v: zscore(ent_joint(c), 20) > 2.0,
    "ent_joint_low": lambda o,h,lo,c,v: zscore(ent_joint(c), 20) < -2.0,
    # Hurst / fractal
    "hurst_rs_high": lambda o,h,lo,c,v: hurst_rs(c) > 0.6,
    "hurst_rs_low": lambda o,h,lo,c,v: hurst_rs(c) < 0.4,
    "hurst_dfa_high": lambda o,h,lo,c,v: hurst_dfa(c) > 0.6,
    "hurst_dfa_low": lambda o,h,lo,c,v: hurst_dfa(c) < 0.4,
    "frac_hig_high": lambda o,h,lo,c,v: higuchi_fd(c) > 1.8,
    "frac_hig_low": lambda o,h,lo,c,v: higuchi_fd(c) < 1.2,
    # robust means
    "huber_z_high": lambda o,h,lo,c,v: robust_z(c, huber_mean) > 2.0,
    "huber_z_low": lambda o,h,lo,c,v: robust_z(c, huber_mean) < -2.0,
    "hl_z_high": lambda o,h,lo,c,v: robust_z(c, hodges_lehmann) > 2.0,
    "hl_z_low": lambda o,h,lo,c,v: robust_z(c, hodges_lehmann) < -2.0,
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
        for name, fn in SIGNALS_T7.items():
            try:
                sig = fn(o, h, lo, c, v)
                e = evaluate(sig, o2c)
                if e:
                    rows.append((tf, name, "", e))
            except Exception as ex:
                print(f"  {name} {tf}: ERR {ex}")
        print(f"  {tf}: done")

    with open(f"{args.out}/tranche7-sweep.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tf", "signal", "params", "n", "lift", "acc", "net"])
        for tf, name, params, e in rows:
            w.writerow([tf, name, params, e["n"], f"{e['lift']:.5f}",
                        f"{e['acc']:.4f}", f"{e['net']:.5f}"])
    print(f"\nsaved {len(rows)} rows -> {args.out}/tranche7-sweep.csv")

if __name__ == "__main__":
    main()
