#!/usr/bin/env python3
"""fee-aware-backtest.py — does the validated ALL-DOWN+UP-VOL edge survive fees?

Question (user's step-1 priority): the OOS battery validated ALL-DOWN (54.6%,
n=1349) and ALL-DOWN+UP-VOL (55.3%, n=608) predicting the NEXT 5m candle is up.
Win RATE alone doesn't make money — the 0.1% round-trip taker fee can eat a
55% edge if the average move is smaller than the fee.

Design (honest, reuses the OOS universe):
  - Pattern completes at close of 5m bar T (5 x 1m components).
  - Trade: LONG at open of bar T+1, exit at close of bar T+1 (no SL/TP —
    the pattern's claim is directional, so the cleanest test is hold-the-bar).
  - Fees: Binance taker 0.05%/side = 0.10% round trip. MEXC 0/0 as the
    alternative-venue comparison. Plus a slippage variant (0.01%/side extra).
  - Universe: CRV + BICO + HOME + BEAT (the OOS-validated set, pooled and per-coin).
  - Metrics: n, win rate (after fee), mean net ret/trade, expectancy in
    R-multiples, and the % of trades where the bar move beat the fee.
  - Baseline: ALL-DOWN (price-only) vs ALL-DOWN+UP-VOL vs random/ALL bars.

Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d-{SYM}.csv.gz
"""
import gzip, csv, sys
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
COINS = ["CRVUSDT", "BICOUSDT", "HOMEUSDT", "BEATUSDT"]
FEE_BINANCE = 0.0005   # 0.05% taker per side
FEE_MEXC = 0.0
SLIP = 0.0001          # 0.01% per side slippage variant

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        ts, o, h, l, c, v = [], [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4])); v.append(float(r[5]))
    return (np.array(ts), np.array(o), np.array(h), np.array(l), np.array(c), np.array(v))

def decompose(ts1, o1, h1, l1, c1, v1, ts5, o5, h5, l5, c5, v5):
    """Per-5m-bar: its 5 1m components (displacements, up-counts)."""
    n5 = len(ts5)
    ret1 = np.diff(c1, prepend=c1[0])
    vol_med = np.median(v1)
    s_ret = np.sign(ret1)
    s_vol = np.sign(v1 - vol_med)
    up_ret_c = np.zeros(n5, dtype=int)
    up_vol_c = np.zeros(n5, dtype=int)
    d = np.zeros((n5, 5))
    ok = np.zeros(n5, dtype=bool)
    for i in range(n5):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            continue
        d[i] = c1[j0:j1] - o1[j0:j1]
        up_ret_c[i] = (s_ret[j0:j1] > 0).sum()
        up_vol_c[i] = (s_vol[j0:j1] > 0).sum()
        ok[i] = True
    return ok, d, up_ret_c, up_vol_c

def trade_mask(ok, d, up_vol_c):
    """Long signal at bar T (pattern) -> trade on bar T+1."""
    n = len(ok)
    m = ok[:-1] & ok[1:]
    signs = np.sign(d)
    all_dn = np.all(signs < 0, axis=1)
    all_dn_upvol = all_dn & (up_vol_c == 5)
    return {
        "ALL-DOWN": all_dn[:-1] & m,
        "ALL-DOWN+UP-VOL": all_dn_upvol[:-1] & m,
        "ALL-BARS (baseline)": m,
    }

def backtest(o5, c5, mask, fee, slip=0.0):
    """Long at open[T+1], exit close[T+1]. Returns per-trade net returns."""
    idx = np.where(mask)[0]          # bar T indices
    if len(idx) == 0:
        return np.array([])
    ent = o5[idx + 1]
    ex = c5[idx + 1]
    gross = (ex - ent) / ent
    net = gross - 2 * (fee + slip)   # round trip
    return net

def report(coin, o5, c5, masks, label=""):
    print(f"\n--- {coin} {label} ---")
    for name, m in masks.items():
        nets_b = backtest(o5, c5, m, FEE_BINANCE)
        nets_m = backtest(o5, c5, m, FEE_MEXC)
        nets_s = backtest(o5, c5, m, FEE_BINANCE, SLIP)
        n = len(nets_b)
        if n < 30:
            print(f"  {name:>16}: n={n:<5} (skip, n<30)")
            continue
        def line(nets, tag):
            wr = float((nets > 0).mean())
            mean = float(nets.mean())
            med = float(np.median(nets))
            tot = float(nets.sum())
            print(f"    {tag:>10}: n={n:<5} win {wr:.1%}  mean {mean*100:+.3f}%/tr  "
                  f"med {med*100:+.3f}%  cum {tot*100:+.1f}%")
        line(nets_b, "BINANCE")
        line(nets_m, "MEXC")
        line(nets_s, "BIN+SLIP")

def main():
    pooled = {}
    for coin in COINS:
        suffix = "" if coin == "CRVUSDT" else f"-{coin}"
        ts1, o1, h1, l1, c1, v1 = load(f"{DATA}/klines-1m-90d{suffix}.csv.gz")
        ts5, o5, h5, l5, c5, v5 = load(f"{DATA}/klines-5m-90d{suffix}.csv.gz")
        ok, d, up_ret_c, up_vol_c = decompose(ts1, o1, h1, l1, c1, v1,
                                              ts5, o5, h5, l5, c5, v5)
        masks = trade_mask(ok, d, up_vol_c)
        report(coin, o5, c5, masks)
        # pool per-coin NET RETURNS (never concat masks + concat prices —
        # masks are per-coin index arrays and would index wrong data)
        for name, m in masks.items():
            for fee, slip in [(FEE_BINANCE, 0.0), (FEE_MEXC, 0.0), (FEE_BINANCE, SLIP)]:
                key = (name, fee, slip)
                pooled.setdefault(key, []).extend(backtest(o5, c5, m, fee, slip).tolist())

    print("\n" + "=" * 70)
    print("POOLED (CRV+BICO+HOME+BEAT — the OOS universe, per-coin nets combined)")
    print("=" * 70)
    for (name, fee, slip), nets in pooled.items():
        n = len(nets)
        if n < 30:
            continue
        nets = np.array(nets)
        tag = {0.0: "MEXC", 0.0005: "BINANCE"}.get(fee, "?")
        if slip:
            tag += "+SLIP"
        wr = float((nets > 0).mean())
        mean = float(nets.mean())
        med = float(np.median(nets))
        tot = float(nets.sum())
        # % of trades where gross move alone beat the 0.1% round trip
        beat = float((nets + 2 * fee > 2 * fee).mean()) if fee else float("nan")
        print(f"  {name:>16} {tag:>10}: n={n:<5} win {wr:.1%}  mean {mean*100:+.3f}%/tr  "
              f"med {med*100:+.3f}%  cum {tot*100:+.1f}%" +
              (f"  gross>0.1% {beat:.1%}" if fee else ""))

if __name__ == "__main__":
    main()
