#!/usr/bin/env python3
"""regime-map.py — Phase B of the multiscale program: cycle/regime decomposition.

User's vision: divide data into cycles → macro moods → micro cycles → smaller
parts; find which strategy family works in which regime at which scale; then
the cross-scale equation (what led the 1m strat to become the 5m one).

Sections:
1. Regime classifier per bar (trend up/down/range × vol high/mid/low) at
   every scale (1m/5m/15m/1h).
2. Per-regime strategy map: run ALL zoo strategies on the FULL series, bucket
   each trade by the regime at its entry → which family works in which regime.
3. Macro mood nesting (1h only): daily mood (up/down/choppy) × hourly regime.
4. Cross-scale equation seed: does a pattern at scale N predict the same
   pattern at scale N+1 within 12 higher bars? (conditional vs base rate, lift)

Data: clean CRV files only (1m/5m/15m = 90d re-pulls, 1h = 400d-ts).
"""
import gzip, csv, os, importlib.util
import numpy as np
import pandas as pd

# ---- load zoo strategies (importable — __main__ guard added earlier)
ZOO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategy-zoo.py")
spec = importlib.util.spec_from_file_location("strategy_zoo", ZOO_PATH)
zoo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zoo)

FEE = 0.0005
TP = 0.10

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
        o, h, l, c, ts = [], [], [], [], []
        for r in rdr:
            o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4]))
            ts.append(int(r[0]))
    return np.array(o), np.array(h), np.array(l), np.array(c), np.array(ts)

# ---------------------------------------------------------------- regimes
def atr_norm(h, l, c, p=14):
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    tr = np.concatenate([[tr[0]], tr])
    a = pd.Series(tr).rolling(p, min_periods=p).mean().to_numpy()
    return a / c

def regime_labels(c, h, l, trend_lb=24, atr_p=14):
    """Per-bar (trend, vol). Trend: endpoint slope over trend_lb, |slope| >
    0.25×ATR_norm → up/down else range. Vol: ATR_norm terciles."""
    an = atr_norm(h, l, c, atr_p)
    slope = np.full(len(c), np.nan)
    slope[trend_lb:] = (c[trend_lb:] - c[:-trend_lb]) / trend_lb / c[trend_lb:]
    th = 0.25 * an
    trend = np.where(slope > th, "up", np.where(slope < -th, "down", "range"))
    q1, q2 = np.nanpercentile(an, [33.3, 66.7])
    vol = np.where(an < q1, "low", np.where(an < q2, "mid", "high"))
    return trend, vol, an

# ---------------------------------------------------------------- sim with trade log (mirrors zoo simulate exactly)
def sim_with_log(c, el, es, xl, xs):
    n = len(c)
    pos = 0; entry = 0.0; net = 1.0; trades = 0; wins = 0
    ei = 0
    log = []
    for i in range(1, n):
        if pos == 0:
            if el[i] and not np.isnan(el[i]):
                pos = 1; entry = c[i]; ei = i
            elif es[i] and not np.isnan(es[i]):
                pos = -1; entry = c[i]; ei = i
        elif pos == 1:
            if xl[i]:
                r = c[i]/entry - 1
                r = max(r, -1.0); r = min(r, TP)
                net *= (1 + r - 2*FEE); trades += 1; wins += r > 0
                log.append((ei, i, r)); pos = 0
        elif pos == -1:
            if xs[i]:
                r = entry/c[i] - 1
                r = max(r, -1.0); r = min(r, TP)
                net *= (1 + r - 2*FEE); trades += 1; wins += r > 0
                log.append((ei, i, r)); pos = 0
    return net, trades, wins, log

# ---------------------------------------------------------------- section 1+2: per-regime strategy map
print("=" * 78)
print("SECTION 1+2: PER-REGIME STRATEGY MAP (trades bucketed by regime at entry)")
print("=" * 78)
regime_rows = []
for tf, (path, days) in FILES.items():
    o, h, l, c, ts = load(path)
    trend, vol, an = regime_labels(c, h, l)
    # regime distribution
    dist = {}
    for i in range(len(c)):
        if np.isnan(an[i]):
            continue
        k = (trend[i], vol[i])
        dist[k] = dist.get(k, 0) + 1
    tot = sum(dist.values())
    print(f"\n--- {tf} ({days}d, {len(c)} bars) regime distribution ---")
    for k in sorted(dist):
        print(f"  {k[0]:>5}/{k[1]:<4} {dist[k]/tot:>7.1%}  ({dist[k]})")
    # per-regime strategy map
    for sname, fn, args in zoo.ZOO:
        try:
            masks_fn = getattr(zoo, f"{sname.replace('_', '')}_masks", None)
            if masks_fn is None:
                # fallback: derive masks from the strat fn name
                name_map = {"williams_r": "williams", "rsi_fade": "rsi", "sma_cross": "sma_cross",
                            "ema_cross": "ema_cross", "candle3": "candle3", "linreg": "linreg",
                            "poly2": "poly", "poly3": "poly", "zscore": "zscore", "bollinger": "bollinger",
                            "stochastic": "stoch", "macd": "macd", "roc": "roc", "donchian": "donchian"}
                masks_fn = getattr(zoo, f"{name_map.get(sname, sname)}_masks", None)
            if masks_fn is None:
                continue
            if sname in zoo.NEEDS_HL:
                el, es, xl, xs = masks_fn(c, h, l, *args)
            else:
                el, es, xl, xs = masks_fn(c, *args)
            net, t, w, log = sim_with_log(c, el, es, xl, xs)
        except Exception as ex:
            print(f"  {tf} {sname} FAIL: {ex}")
            continue
        if t < 20:
            continue
        # bucket by regime at entry
        buckets = {}
        for ei, xi, r in log:
            if np.isnan(an[ei]):
                continue
            k = (trend[ei], vol[ei])
            b = buckets.setdefault(k, [0, 0, 0.0])  # n, wins, sum_r
            b[0] += 1; b[1] += r > 0; b[2] += r
        for k, (n, w_, sr) in buckets.items():
            if n >= 20:
                regime_rows.append([tf, sname, str(args), k[0], k[1], n, w_/n, sr/n])

# top cells per regime across all TFs
print("\n--- BEST CELLS PER REGIME (edge/trade, ≥20 trades) ---")
best = {}
for r in regime_rows:
    tf, sname, args, tr, vl, n, wr, edge = r
    key = (tf, tr, vl)
    if key not in best or edge > best[key][0]:
        best[key] = (edge, sname, args, n, wr)
for key in sorted(best):
    e, sname, args, n, wr = best[key]
    print(f"  {key[0]:>3} {key[1]:>5}/{key[2]:<4}  {sname:<12} {str(args):<22} edge={e:+.4%}  n={n:>4}  wr={wr:.1%}")

# ---------------------------------------------------------------- section 3: macro mood nesting (1h)
print("\n" + "=" * 78)
print("SECTION 3: MACRO MOOD × HOURLY REGIME (1h, 400d)")
print("=" * 78)
o, h, l, c, ts = load(FILES["1h"][0])
trend, vol, an = regime_labels(c, h, l)
# daily mood: group by day
days = ts // 86400000
mood = {}
for d in np.unique(days):
    idx = np.where(days == d)[0]
    if len(idx) < 12:
        continue
    day_ret = c[idx[-1]] / o[idx[0]] - 1
    day_atr = np.nanmean(an[idx])
    if abs(day_ret) > 0.5 * day_atr:
        mood[d] = "up" if day_ret > 0 else "down"
    else:
        mood[d] = "choppy"
# run WR14 + candle3 + rsi_fade + zscore (the validated family), bucket by (day mood, hour trend)
for sname, args in [("williams_r", (14, -80, -20, -50)), ("candle3", ()), ("rsi_fade", (7, 25, 75)), ("zscore", (50, 2.0))]:
    name_map = {"williams_r": "williams", "rsi_fade": "rsi", "candle3": "candle3", "zscore": "zscore"}
    masks_fn = getattr(zoo, f"{name_map.get(sname, sname)}_masks", None)
    if masks_fn is None:
        continue
    if sname in zoo.NEEDS_HL:
        el, es, xl, xs = masks_fn(c, h, l, *args)
    else:
        el, es, xl, xs = masks_fn(c, *args)
    net, t, w, log = sim_with_log(c, el, es, xl, xs)
    if t < 20:
        continue
    buckets = {}
    for ei, xi, r in log:
        if np.isnan(an[ei]):
            continue
        d = days[ei]
        if d not in mood:
            continue
        k = (mood[d], trend[ei])
        b = buckets.setdefault(k, [0, 0, 0.0])
        b[0] += 1; b[1] += r > 0; b[2] += r
    print(f"\n  {sname} {args} — {t} trades total")
    for k in sorted(buckets):
        n, w_, sr = buckets[k]
        if n >= 10:
            print(f"    day={k[0]:>6} hour={k[1]:>5}  edge={sr/n:+.4%}  n={n:>3}  wr={w_/n:.1%}")

# ---------------------------------------------------------------- section 4: cross-scale equation seed
print("\n" + "=" * 78)
print("SECTION 4: CROSS-SCALE EQUATION SEED (pattern at N → same pattern at N+1)")
print("=" * 78)
data = {tf: load(path) for tf, (path, days) in FILES.items()}

def pattern_signal(tf, pname):
    o, h, l, c, ts = data[tf]
    if pname == "candle3":
        up3 = (c[2:] > c[1:-1]) & (c[1:-1] > c[:-2])
        dn3 = (c[2:] < c[1:-1]) & (c[1:-1] < c[:-2])
        sig = np.concatenate([[False, False], up3 | dn3])
    elif pname == "wr_extreme":
        wr = zoo.williams_r(h, l, c, 14)
        sig = (wr < -80) | (wr > -20)
        sig = np.nan_to_num(sig, nan=False).astype(bool)
    elif pname == "zscore_extreme":
        z = zoo.zscore(c, 50)
        sig = np.abs(z) > 2.0
        sig = np.nan_to_num(sig, nan=False).astype(bool)
    return sig

pairs = [("1m", "5m"), ("5m", "15m"), ("15m", "1h")]
intervals = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600}
cross_rows = []
for lo, hi in pairs:
    ts_lo = data[lo][4]; ts_hi = data[hi][4]
    h_span = 12 * intervals[hi]  # 12 higher-scale bars
    for pname in ["candle3", "wr_extreme", "zscore_extreme"]:
        L = pattern_signal(lo, pname)
        H = pattern_signal(hi, pname)
        base = float(H.mean())
        fires = np.where(L)[0]
        if len(fires) < 30 or base == 0:
            continue
        hits = 0
        for fi in fires:
            t0 = ts_lo[fi]
            t1 = t0 + h_span
            j0 = np.searchsorted(ts_hi, t0, side="left")
            j1 = np.searchsorted(ts_hi, t1, side="left")
            if j1 > j0 and H[j0:j1].any():
                hits += 1
        cond = hits / len(fires)
        lift = cond / base
        cross_rows.append([lo, hi, pname, len(fires), base, cond, lift])
        print(f"  {lo}→{hi} {pname:<14} fires={len(fires):>5}  base={base:.4f}  cond={cond:.4f}  lift={lift:.2f}x")

# ---------------------------------------------------------------- save
with open("/home/liebert511/crvusdt/results/regime-map.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["timeframe", "strategy", "params", "trend", "vol", "trades", "wr", "edge_per_trade"])
    w.writerows(regime_rows)
with open("/home/liebert511/crvusdt/results/cross-scale.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["from_tf", "to_tf", "pattern", "fires", "base_rate", "cond_rate", "lift"])
    w.writerows(cross_rows)
print("\nsaved -> results/regime-map.csv, results/cross-scale.csv")
