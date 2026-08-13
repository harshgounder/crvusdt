#!/usr/bin/env python3
"""indicator-screen.py — Phase 2: single-indicator screen on CRV 5m.
For each indicator in the tranche, compute the indicator value per bar,
then measure the conditional limits: P(high reached | indicator state),
P(low reached), mean open->high, mean open->low, vs the unconditional
baseline from the limits matrix.

Output: results/monster-hunt/screen-tranche1.csv
"""
import csv, gzip, os, sys
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv/klines-5m-90d.csv.gz"
OUT = "/home/liebert511/crvusdt/results/monster-hunt"
os.makedirs(OUT, exist_ok=True)

def load_klines(path):
    with gzip.open(path, "rt") as fh:
        rows = []
        for line in fh:
            parts = line.strip().split(",")
            if len(parts) < 6 or parts[0] == "openTime":
                continue
            rows.append([float(parts[1]), float(parts[2]), float(parts[3]),
                         float(parts[4]), float(parts[5])])
    return np.array(rows)

def sma(vals, n):
    out = np.full(len(vals), np.nan)
    if len(vals) >= n:
        c = np.cumsum(np.insert(vals, 0, 0.0))
        out[n-1:] = (c[n:] - c[:-n]) / n
    return out

def ema(vals, n):
    out = np.full(len(vals), np.nan)
    if len(vals) < n:
        return out
    k = 2.0 / (n + 1)
    out[n-1] = np.mean(vals[:n])
    for i in range(n, len(vals)):
        out[i] = vals[i] * k + out[i-1] * (1 - k)
    return out

def rsi(vals, n=14):
    out = np.full(len(vals), np.nan)
    if len(vals) <= n:
        return out
    d = np.diff(vals)
    gains = np.where(d > 0, d, 0.0)
    losses = np.where(d < 0, -d, 0.0)
    ag = np.mean(gains[:n]); al = np.mean(losses[:n])
    for i in range(n, len(vals) - 1):
        ag = (ag * (n-1) + gains[i]) / n
        al = (al * (n-1) + losses[i]) / n
        if al == 0:
            out[i+1] = 100.0
        else:
            rs = ag / al
            out[i+1] = 100 - 100 / (1 + rs)
    return out

def macd(vals, fast=12, slow=26, sig=9):
    ef = ema(vals, fast); es = ema(vals, slow)
    line = ef - es
    sigline = ema(np.nan_to_num(line), sig)
    return line, sigline

def bollinger(vals, n=20, k=2.0):
    mid = sma(vals, n)
    sd = np.full(len(vals), np.nan)
    for i in range(n-1, len(vals)):
        sd[i] = np.std(vals[i-n+1:i+1])
    up = mid + k * sd
    lo = mid - k * sd
    return mid, up, lo

def atr(high, low, close, n=14):
    tr = np.maximum(high[1:] - low[1:],
                    np.maximum(np.abs(high[1:] - close[:-1]),
                               np.abs(low[1:] - close[:-1])))
    out = np.full(len(close), np.nan)
    out[n] = np.mean(tr[:n])
    for i in range(n+1, len(close)):
        out[i] = (out[i-1] * (n-1) + tr[i-1]) / n
    return out

def stochastic(high, low, close, n=14):
    out = np.full(len(close), np.nan)
    for i in range(n-1, len(close)):
        hh = np.max(high[i-n+1:i+1]); ll = np.min(low[i-n+1:i+1])
        if hh == ll:
            out[i] = 50.0
        else:
            out[i] = 100 * (close[i] - ll) / (hh - ll)
    return out

def cci(high, low, close, n=20):
    tp = (high + low + close) / 3
    ma = sma(tp, n)
    out = np.full(len(close), np.nan)
    for i in range(n-1, len(close)):
        md = np.mean(np.abs(tp[i-n+1:i+1] - ma[i]))
        if md == 0:
            out[i] = 0.0
        else:
            out[i] = (tp[i] - ma[i]) / (0.015 * md)
    return out

def obv(close, volume):
    out = np.zeros(len(close))
    for i in range(1, len(close)):
        if close[i] > close[i-1]:
            out[i] = out[i-1] + volume[i]
        elif close[i] < close[i-1]:
            out[i] = out[i-1] - volume[i]
        else:
            out[i] = out[i-1]
    return out

def mfi(high, low, close, volume, n=14):
    tp = (high + low + close) / 3
    mf = tp * volume
    out = np.full(len(close), np.nan)
    for i in range(n, len(close)):
        pos = neg = 0.0
        for j in range(i-n+1, i+1):
            if tp[j] > tp[j-1]:
                pos += mf[j]
            elif tp[j] < tp[j-1]:
                neg += mf[j]
        if neg == 0:
            out[i] = 100.0
        else:
            out[i] = 100 * pos / (pos + neg)
    return out

def williams(high, low, close, n=14):
    out = np.full(len(close), np.nan)
    for i in range(n-1, len(close)):
        hh = np.max(high[i-n+1:i+1]); ll = np.min(low[i-n+1:i+1])
        if hh == ll:
            out[i] = -50.0
        else:
            out[i] = -100 * (hh - close[i]) / (hh - ll)
    return out

def adx(high, low, close, n=14):
    out = np.full(len(close), np.nan)
    if len(close) <= 2*n:
        return out
    up = high[1:] - high[:-1]
    dn = low[:-1] - low[1:]
    plus_dm = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = np.maximum(high[1:] - low[1:],
                    np.maximum(np.abs(high[1:] - close[:-1]),
                               np.abs(low[1:] - close[:-1])))
    # Wilder smoothing of RAW values (not percentages)
    tr_s = np.full(len(tr), np.nan)
    pdm_s = np.full(len(tr), np.nan)
    mdm_s = np.full(len(tr), np.nan)
    tr_s[n-1] = np.sum(tr[:n])
    pdm_s[n-1] = np.sum(plus_dm[:n])
    mdm_s[n-1] = np.sum(minus_dm[:n])
    for i in range(n, len(tr)):
        tr_s[i] = tr_s[i-1] - tr_s[i-1]/n + tr[i]
        pdm_s[i] = pdm_s[i-1] - pdm_s[i-1]/n + plus_dm[i]
        mdm_s[i] = mdm_s[i-1] - mdm_s[i-1]/n + minus_dm[i]
    pdi = 100 * pdm_s / np.maximum(tr_s, 1e-10)
    mdi = 100 * mdm_s / np.maximum(tr_s, 1e-10)
    dx = 100 * np.abs(pdi - mdi) / (pdi + mdi + 1e-10)
    # ADX = Wilder-smoothed DX
    dx_s = np.full(len(dx), np.nan)
    dx_s[2*n-2] = np.mean(dx[n-1:2*n-1])
    for i in range(2*n-1, len(dx)):
        dx_s[i] = (dx_s[i-1] * (n-1) + dx[i]) / n
    out[2*n:] = dx_s[2*n-1:]
    return out

def compute_indicator(name, o, h, l, c, v):
    n = len(c)
    if name == "sma20":
        return sma(c, 20)
    if name == "ema20":
        return ema(c, 20)
    if name == "rsi14":
        return rsi(c, 14)
    if name == "macd":
        line, sig = macd(c)
        return line - sig
    if name == "bollinger":
        mid, up, lo = bollinger(c)
        return (c - mid) / (up - lo + 1e-10)
    if name == "atr14":
        return atr(h, l, c, 14)
    if name == "stoch14":
        return stochastic(h, l, c, 14)
    if name == "cci20":
        return cci(h, l, c, 20)
    if name == "obv":
        return obv(c, v)
    if name == "mfi14":
        return mfi(h, l, c, v, 14)
    if name == "williams14":
        return williams(h, l, c, 14)
    if name == "adx14":
        return adx(h, l, c, 14)
    return None

INDICATORS = ["sma20", "ema20", "rsi14", "macd", "bollinger", "atr14",
              "stoch14", "cci20", "obv", "mfi14", "williams14", "adx14"]

def main():
    k = load_klines(DATA)
    o, h, l, c, v = k[:,0], k[:,1], k[:,2], k[:,3], k[:,4]
    n = len(c)
    print(f"loaded {n} 5m bars")

    # unconditional baselines
    o2h = (h - o) / o
    o2l = (l - o) / o
    base_o2h = np.mean(o2h)
    base_o2l = np.mean(o2l)
    base_hi_time = np.mean(h == np.maximum(h, l))  # placeholder, real below
    print(f"baseline: o2h={base_o2h:.4%} o2l={base_o2l:.4%}")

    rows = []
    for name in INDICATORS:
        ind = compute_indicator(name, o, h, l, c, v)
        if ind is None:
            continue
        valid = ~np.isnan(ind)
        if valid.sum() < 100:
            print(f"  {name}: too few valid ({valid.sum()})")
            continue
        # quantile states: low (q<0.2), mid, high (q>0.8)
        q20, q80 = np.nanpercentile(ind, [20, 80])
        for state, mask in [("low", ind < q20), ("mid", (ind >= q20) & (ind <= q80)),
                            ("high", ind > q80)]:
            m = mask & valid
            if m.sum() < 50:
                continue
            rows.append({
                "indicator": name, "state": state, "n": int(m.sum()),
                "o2h": float(np.mean(o2h[m])), "o2l": float(np.mean(o2l[m])),
                "o2h_lift": float(np.mean(o2h[m]) / base_o2h),
                "o2l_lift": float(np.mean(o2l[m]) / base_o2l),
            })
        print(f"  {name}: done ({valid.sum()} valid)")

    with open(f"{OUT}/screen-tranche1.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["indicator", "state", "n", "o2h",
                                           "o2l", "o2h_lift", "o2l_lift"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nsaved {len(rows)} rows -> {OUT}/screen-tranche1.csv")

if __name__ == "__main__":
    main()
