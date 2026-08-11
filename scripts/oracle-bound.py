#!/usr/bin/env python3
"""oracle-bound.py — the theoretical ceiling + scale structure.

Q: "if we execute a candle perfectly, how much money can that make us?"
A: the per-candle perfect-execution oracle: buy every low, sell every high
   (or short every high, cover every low). Computed per timeframe, gross
   and net of fees. Plus: what fraction our validated strategies capture,
   and the scale structure (Hurst, lag-1 autocorr) that governs whether
   the "equation between timeframes" exists.

Data: clean CRV files only (1m/5m/15m = 90d re-pulls, 1h = 400d-ts).
"""
import gzip, csv, math
import numpy as np

FEE = 0.0005  # taker per side

FILES = {
    "1m":  ("/home/liebert511/crypto-quant-lab/data/crv/klines-1m-90d.csv.gz", 90),
    "5m":  ("/home/liebert511/crypto-quant-lab/data/crv/klines-5m-90d.csv.gz", 90),
    "15m": ("/home/liebert511/crypto-quant-lab/data/crv/klines-15m-90d.csv.gz", 90),
    "1h":  ("/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz", 400),
}

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        o, h, l, c = [], [], [], []
        for r in rdr:
            o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4]))
    return np.array(o), np.array(h), np.array(l), np.array(c)

def hurst_rs(x, max_lag=200):
    """R/S Hurst exponent on log prices. H>0.5 trending, H<0.5 mean-reverting."""
    lags = list(range(10, max_lag + 1, 10))
    rs = []
    for lag in lags:
        chunks = len(x) // lag
        if chunks < 2:
            break
        y = x[:chunks * lag].reshape(chunks, lag)
        m = y.mean(axis=1, keepdims=True)
        dev = np.cumsum(y - m, axis=1)
        r = dev.max(axis=1) - dev.min(axis=1)
        s = y.std(axis=1)
        s[s == 0] = np.nan
        with np.errstate(invalid="ignore"):
            rs.append(np.nanmean(r / s))
    if len(rs) < 3:
        return float("nan")
    return float(np.polyfit(np.log(np.array(lags[:len(rs)], float)),
                            np.log(np.array(rs)), 1)[0])

print("=" * 78)
print("ORACLE BOUND — perfect candle execution, per timeframe")
print("=" * 78)
print(f"{'TF':<5} {'days':>5} {'candles':>8} {'gross':>10} {'fees':>10} {'net':>10} {'net/day':>9} {'fee%gross':>9}")
for tf, (path, days) in FILES.items():
    o, h, l, c = load(path)
    n = len(c)
    rng = (h - l) / l  # perfect long: buy low, sell high
    gross = float(rng.sum())
    fees = 2 * FEE * n
    net = gross - fees
    print(f"{tf:<5} {days:>5} {n:>8} {gross:>9.1f}x {fees:>9.1f}x {net:>9.1f}x {net/days:>8.1%}/d {fees/gross:>8.1%}")

# strategy capture fraction on the 1h OOS window (bars 1440..9360 = 330d)
o, h, l, c = load(FILES["1h"][0])
train_b = 60 * 24
oos_bars = 330 * 24
seg = slice(train_b, train_b + oos_bars)
rng = (h[seg] - l[seg]) / l[seg]
gross_oos = float(rng.sum())
fees_oos = 2 * FEE * len(rng)
net_oos = gross_oos - fees_oos
print()
print(f"1h ORACLE on the OOS window (330d): gross {gross_oos:.1f}x, net {net_oos:.1f}x")
print(f"  WR14    captures +168.55%  = {1.6855/net_oos:.2%} of the oracle ceiling")
print(f"  candle3 captures +245.58% = {2.4558/net_oos:.2%} of the oracle ceiling")

print()
print("=" * 78)
print("SCALE STRUCTURE — is there an 'equation between timeframes'?")
print("=" * 78)
print(f"{'TF':<5} {'Hurst':>7} {'lag1 autocorr':>14} {'verdict':>20}")
for tf, (path, days) in FILES.items():
    o, h, l, c = load(path)
    lp = np.log(c)
    rets = np.diff(lp)
    h_ = hurst_rs(lp)
    a1 = float(np.corrcoef(rets[:-1], rets[1:])[0, 1])
    verdict = "trending" if h_ > 0.55 else ("mean-reverting" if h_ < 0.45 else "random-walk")
    print(f"{tf:<5} {h_:>7.3f} {a1:>+14.4f} {verdict:>20}")

# save
with open("/home/liebert511/crvusdt/results/oracle-bound.csv", "w", newline="") as f:
    import csv as _csv
    w = _csv.writer(f)
    w.writerow(["timeframe", "days", "candles", "gross_x", "fees_x", "net_x", "net_per_day", "fee_pct_gross"])
    for tf, (path, days) in FILES.items():
        o, h, l, c = load(path)
        n = len(c)
        rng = (h - l) / l
        gross = float(rng.sum()); fees = 2 * FEE * n; net = gross - fees
        w.writerow([tf, days, n, f"{gross:.4f}", f"{fees:.4f}", f"{net:.4f}", f"{net/days:.6f}", f"{fees/gross:.4f}"])
    w.writerow(["1h_oos_window", 330, oos_bars, f"{gross_oos:.4f}", f"{fees_oos:.4f}", f"{net_oos:.4f}", f"{net_oos/330:.6f}", f"{fees_oos/gross_oos:.4f}"])
print("\nsaved -> results/oracle-bound.csv")
