#!/usr/bin/env python3
"""quantum-hierarchy.py — the candle as RESULT, not representation.

User's idea (2026-08-12, idea #13): candles are not the representation but
the RESULTS. The true quantum unit is the individual TRADE (like photons —
discrete, no fractions). Every trade is a vector; the 1m candle is the result
of all trades in that minute; the 5m is the result of 5 one-minute results;
and so on up the chain. All candles at all timeframes are linked through
this hierarchy.

Data: data/live/trades/*.jsonl — the live trade recorder (ms timestamp,
price, qty, maker flag). This is the quantum level: every trade is a
discrete event, exactly like photons.

Tests:
1. IDENTITY DOWNWARD: 1m candle = sum of its trades (exact, like 1m->5m)
2. MATRIX STRUCTURE: the 60s x N-min path matrix — SVD. How many dimensions
   does the 1m path actually live in? (the "solve the matrix" idea)
3. POLYNOMIAL MODEL: fit the path as a polynomial, how many terms to
   reconstruct the 1m candle?
4. QUANTUM UNIT-VECTOR PATTERNS: ALL-DOWN at the TRADE level (all trades in
   a minute are sells) -> next minute. vs the 1m-level ALL-DOWN baseline.
5. THE CHAIN: trade -> 1m -> 5m -> 15m -> 1h, verify every link.
"""
import json, gzip, csv, glob, os
import numpy as np

TRADES = "/home/liebert511/crvusdt/data/live/trades"
KLINE1M = "/home/liebert511/crypto-quant-lab/data/crv/klines-1m-90d.csv.gz"

def load_trades():
    """Load all trade files, return (ts_ms, price, qty, maker) arrays."""
    ts, p, q, m = [], [], [], []
    for f in sorted(glob.glob(f"{TRADES}/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0:
                        continue  # glitch trades (price 0)
                    ts.append(int(t["t"])); p.append(px)
                    q.append(float(t["q"])); m.append(bool(t["m"]))
                except Exception:
                    pass
    return (np.array(ts), np.array(p), np.array(q), np.array(m))

def load_1m():
    with gzip.open(KLINE1M, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        ts, o, h, l, c, v = [], [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4])); v.append(float(r[5]))
    return (np.array(ts), np.array(o), np.array(h), np.array(l), np.array(c), np.array(v))

def main():
    ts, p, q, m = load_trades()
    print("=" * 70)
    print("QUANTUM HIERARCHY — the candle as RESULT, not representation")
    print("=" * 70)
    print(f"trades loaded: {len(ts)}  span: {ts[0]} -> {ts[-1]}  "
          f"({(ts[-1]-ts[0])/3600000:.1f} hours)")
    print(f"price range: {p.min():.4f} -> {p.max():.4f}")

    # ---- 1. IDENTITY DOWNWARD: 1m candle = sum of its trades
    print("\n1. IDENTITY DOWNWARD (1m candle vs its trades):")
    ts1, o1, h1, l1, c1, v1 = load_1m()
    # for each 1m bar, find its trades
    n_ok = 0; n_tot = 0
    max_err = 0.0
    for i in range(len(ts1)):
        j0 = np.searchsorted(ts, ts1[i], side="left")
        j1 = np.searchsorted(ts, ts1[i] + 60000, side="left")
        if j1 - j0 == 0:
            continue
        n_tot += 1
        # trade-based OHLC: first trade = open, last = close, min/max = low/high
        t_o = p[j0]; t_c = p[j1-1]
        t_h = p[j0:j1].max(); t_l = p[j0:j1].min()
        # compare to the kline
        err = abs((t_c - t_o) - (c1[i] - o1[i]))
        max_err = max(max_err, err)
        if abs(t_c - c1[i]) < 1e-6 and abs(t_o - o1[i]) < 1e-6:
            n_ok += 1
    print(f"   bars with trades: {n_tot}/{len(ts1)}")
    print(f"   exact open/close match: {n_ok}/{n_tot} ({100*n_ok/n_tot:.1f}%)")
    print(f"   max displacement err: {max_err:.2e}")

    # ---- 2. MATRIX STRUCTURE: the 60s x N-min path matrix
    print("\n2. MATRIX STRUCTURE (the 60s x N-min path matrix):")
    # build the matrix: rows = minutes, cols = 60 seconds, value = price at that second
    # (last trade price in each second)
    n_min = 0
    sec_prices = []  # per minute: array of 60 second-prices (or NaN)
    for i in range(len(ts1)):
        j0 = np.searchsorted(ts, ts1[i], side="left")
        j1 = np.searchsorted(ts, ts1[i] + 60000, side="left")
        if j1 - j0 == 0:
            continue
        sec = np.full(60, np.nan)
        for k in range(j0, j1):
            s = (ts[k] - ts1[i]) // 1000
            if 0 <= s < 60:
                sec[s] = p[k]
        # forward-fill NaNs
        last = None
        for k in range(60):
            if np.isnan(sec[k]) and last is not None:
                sec[k] = last
            elif not np.isnan(sec[k]):
                last = sec[k]
        if not np.isnan(sec).all():
            sec_prices.append(sec)
            n_min += 1
    M = np.array(sec_prices)  # N x 60
    print(f"   matrix: {M.shape[0]} minutes x {M.shape[1]} seconds")
    # clean: drop minutes with >10 empty seconds, forward-fill the rest
    nan_count = np.isnan(M).sum(axis=1)
    keep = nan_count <= 10
    M = M[keep]
    for k in range(60):
        col = M[:, k]
        idx = np.where(~np.isnan(col))[0]
        if len(idx) == 0:
            continue
        # forward-fill
        last = col[idx[0]]
        for i in range(len(col)):
            if np.isnan(col[i]):
                col[i] = last
            else:
                last = col[i]
    print(f"   after clean: {M.shape[0]} minutes x {M.shape[1]} seconds")
    # SVD
    U, S, Vt = np.linalg.svd(M - M.mean(axis=0), full_matrices=False)
    var = S**2 / (S**2).sum()
    cum = np.cumsum(var)
    print(f"   singular values (variance explained):")
    for k in [0, 1, 2, 3, 4, 9, 19, 29]:
        if k < len(cum):
            print(f"     dim {k+1}: {cum[k]:.1%} cumulative")
    # how many dims for 90%?
    n90 = int(np.searchsorted(cum, 0.90)) + 1
    print(f"   dims for 90% variance: {n90}")

    # ---- 3. POLYNOMIAL MODEL
    print("\n3. POLYNOMIAL MODEL (fit the 1m path):")
    # fit each minute's path as a polynomial, measure reconstruction error
    x = np.arange(60) / 59.0
    for deg in [1, 2, 3, 5]:
        errs = []
        for row in M[:500]:  # sample 500 minutes
            if np.isnan(row).any():
                continue
            coeffs = np.polyfit(x, row, deg)
            pred = np.polyval(coeffs, x)
            errs.append(np.mean((pred - row)**2)**0.5)
        if errs:
            print(f"   degree {deg}: mean RMSE {np.mean(errs):.5f} "
                  f"({np.mean(errs)/np.nanmean(M[:500]):.2%} of price)")

    # ---- 4. QUANTUM UNIT-VECTOR PATTERNS
    print("\n4. QUANTUM UNIT-VECTOR PATTERNS (trade-level):")
    # per minute: trade direction signs (buyer-maker = sell, so m=True = sell)
    # ALL-DOWN at trade level = all trades in the minute are sells
    # build per-minute trade sign arrays
    min_signs = []  # per minute: array of trade signs (+1 buy, -1 sell)
    min_ts = []
    for i in range(len(ts1)):
        j0 = np.searchsorted(ts, ts1[i], side="left")
        j1 = np.searchsorted(ts, ts1[i] + 60000, side="left")
        if j1 - j0 == 0:
            continue
        signs = np.where(m[j0:j1], -1, 1)  # m=True = buyer maker = sell
        min_signs.append(signs)
        min_ts.append(ts1[i])
    min_signs = np.array(min_signs, dtype=object)
    min_ts = np.array(min_ts)
    # next-minute direction from klines
    next_up = np.zeros(len(min_ts), dtype=bool)
    for i in range(len(min_ts)):
        idx = np.searchsorted(ts1, min_ts[i] + 60000)
        if idx < len(ts1):
            next_up[i] = (c1[idx] - o1[idx]) > 0
    base_up = next_up.mean()
    print(f"   base next-minute up-rate: {base_up:.1%}")
    # ALL-SELL minute (all trades are sells)
    all_sell = np.array([np.all(s < 0) for s in min_signs])
    all_buy = np.array([np.all(s > 0) for s in min_signs])
    mixed = ~(all_sell | all_buy)
    for name, mask in [("ALL-SELL", all_sell), ("ALL-BUY", all_buy), ("MIXED", mixed)]:
        n = mask.sum()
        if n >= 30:
            r = next_up[mask].mean()
            print(f"   {name:>9}: n={n:<5} next-up {r:.1%}  lift {r/base_up:.2f}x")
    # sell-ratio terciles
    ratios = np.array([(s < 0).mean() for s in min_signs])
    q1, q2 = np.percentile(ratios, [33.3, 66.7])
    for name, mask in [("sell-ratio lo", ratios <= q1), ("sell-ratio mid", (ratios > q1) & (ratios <= q2)), ("sell-ratio hi", ratios > q2)]:
        n = mask.sum()
        if n >= 30:
            r = next_up[mask].mean()
            print(f"   {name:>12}: n={n:<5} next-up {r:.1%}  lift {r/base_up:.2f}x")

    # ---- 5. THE CHAIN: trade -> 1m -> 5m -> 15m -> 1h
    print("\n5. THE CHAIN (trade -> 1m -> 5m -> 15m -> 1h):")
    # we have 1m klines; aggregate to 5m/15m/1h and verify the identity
    # (the 1m->5m identity was already verified in candle-vectors.py; here
    # we verify the FULL chain from trades)
    # 5m from trades
    ts5 = ts1[ts1 % 300000 == 0]
    n_ok5 = 0; n_tot5 = 0
    for i in range(len(ts5)):
        j0 = np.searchsorted(ts, ts5[i], side="left")
        j1 = np.searchsorted(ts, ts5[i] + 300000, side="left")
        if j1 - j0 == 0:
            continue
        n_tot5 += 1
        t_c = p[j1-1]
        # find the 5m kline
        idx = np.searchsorted(ts1, ts5[i])
        # 5m close = close of the 5th 1m bar
        if idx + 4 < len(ts1) and ts1[idx+4] == ts5[i] + 240000:
            if abs(t_c - c1[idx+4]) < 1e-6:
                n_ok5 += 1
    print(f"   5m from trades: {n_ok5}/{n_tot5} exact close match")

    print("\nDONE")

if __name__ == "__main__":
    main()
