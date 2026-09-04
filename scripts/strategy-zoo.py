#!/usr/bin/env python3
"""strategy-zoo.py — the full strategy × timeframe × coin map.

User's ask: a strategy only works in a specific scenario. Run EVERY strategy
family on EVERY small timeframe we have, find what works where, THEN aim at
10%/day with knowledge.

Strategy families (14, ~40 configs):
  MR:  williams_r, rsi_fade, bollinger, stochastic, zscore
  MO:  sma_cross, ema_cross, macd, roc, donchian
  PA:  candle3 (3green->down / 3red->up fade), engulfing
  ST:  polyfit (deg 2/3), linreg slope

Timeframes: 1m/5m/15m/1h (CRV 400d), 5m/15m/1h (top-20 90d).
Fees: 0.05% per side. One position, both sides, vectorized sim.
"""
import csv, gzip, itertools, os, sys
import numpy as np
import pandas as pd

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
# NOTE: the 400d sub-1h files (klines-1m/5m/15m-400d.csv.gz) are GARBAGE —
# median close 36,313 for a 0.27 coin (corrupted at fetch time, verified
# 2026-08-11). Use the fresh 90d pulls (klines-*-90d.csv.gz).
CRV_FILES = {
    "1m": f"{DATA}/klines-1m-90d.csv.gz",
    "5m": f"{DATA}/klines-5m-90d.csv.gz",
    "15m": f"{DATA}/klines-15m-90d.csv.gz",
    "1h": f"{DATA}/klines-1h-400d-ts.csv.gz",
}
TOP20 = "/home/liebert511/crvusdt/data/correlation/top20-ohlc"
OUT = "/home/liebert511/crvusdt/results/zoo"
os.makedirs(OUT, exist_ok=True)
FEE = 0.0005  # taker per side
TP = 0.10      # take-profit cap: exit at +10% (realistic for these timeframes;
               # without it, 1m mean-reversion longs ride 5x pumps → +400% trades
               # → compounding explodes. Fixed 2026-08-11.)

# ---------------------------------------------------------------- data load
def load_ohlc(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        o, h, l, c = [], [], [], []
        for r in rdr:
            o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4]))
    o, h, l, c = (np.array(x) for x in (o, h, l, c))
    # drop zero-price bars (exchange glitches — 87 in CRV 1m) — they corrupt
    # the sim (entry=0 → div-by-zero → inf). Fixed 2026-08-11.
    ok = (o > 0) & (h > 0) & (l > 0) & (c > 0)
    if not ok.all():
        print(f"  dropped {len(ok) - ok.sum()} zero-price bars")
    return o[ok], h[ok], l[ok], c[ok]

def resample(o, h, l, c, step):
    n = len(c) // step * step
    o, h, l, c = o[:n], h[:n], l[:n], c[:n]
    o = o.reshape(-1, step)[:, 0]      # open = first
    h = h.reshape(-1, step).max(axis=1)  # high = max
    l = l.reshape(-1, step).min(axis=1)  # low = min
    c = c.reshape(-1, step)[:, -1]     # close = LAST (was [::step] = first — bug)
    return o, h, l, c

# ---------------------------------------------------------------- indicators (pandas-vectorized)
def roll_max(x, p):
    return pd.Series(x).rolling(p, min_periods=p).max().to_numpy()

def roll_min(x, p):
    return pd.Series(x).rolling(p, min_periods=p).min().to_numpy()

def roll_std(x, p):
    return pd.Series(x).rolling(p, min_periods=p).std().to_numpy()

def williams_r(h, l, c, period):
    hh = roll_max(h, period)
    ll = roll_min(l, period)
    with np.errstate(divide="ignore", invalid="ignore"):
        wr = -100 * (hh - c) / (hh - ll)
    wr[hh == ll] = 0
    return wr

def rsi(c, period=14):
    d = np.diff(c, prepend=c[0])
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    au = pd.Series(up).rolling(period, min_periods=period).mean().to_numpy()
    ad = pd.Series(dn).rolling(period, min_periods=period).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = au / ad
        r = 100 - 100 / (1 + rs)
    r[ad == 0] = 100
    return r

def sma(x, p):
    return pd.Series(x).rolling(p, min_periods=p).mean().to_numpy()

def ema(x, p):
    return pd.Series(x).ewm(span=p, adjust=False).mean().to_numpy()

def macd(c, fast=12, slow=26, sig=9):
    ef, es = ema(c, fast), ema(c, slow)
    line = ef - es
    sigline = pd.Series(line).ewm(span=sig, adjust=False).mean().to_numpy()
    return line, sigline

def bollinger(c, p=20, k=2.0):
    mid = sma(c, p)
    sd = roll_std(c, p)
    return mid + k*sd, mid - k*sd, mid

def stochastic(h, l, c, p=14):
    ll = roll_min(l, p)
    hh = roll_max(h, p)
    with np.errstate(divide="ignore", invalid="ignore"):
        k = 100 * (c - ll) / (hh - ll)
    k[hh == ll] = 50
    d = sma(k, 3)
    return k, d

def zscore(c, p=50):
    mid = sma(c, p)
    sd = roll_std(c, p)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = (c - mid) / sd
    return z

def roc(c, p=10):
    out = np.full(len(c), np.nan)
    out[p:] = c[p:] / c[:-p] - 1
    return out

def linreg_slope(c, p=20):
    x = np.arange(p)
    xm = x - x.mean()
    denom = (xm ** 2).sum()
    s = pd.Series(c).rolling(p, min_periods=p).apply(
        lambda y: np.polyfit(x, y, 1)[0], raw=True).to_numpy()
    return s

def poly_predict(c, p=30, deg=2):
    """Fit poly deg on last p closes; predict next-bar direction."""
    x = np.arange(p)
    out = np.full(len(c), np.nan)
    for i in range(p - 1, len(c) - 1):
        y = c[i-p+1:i+1]
        coef = np.polyfit(x, y, deg)
        pred = np.polyval(coef, p)  # next bar
        out[i] = pred - c[i]
    return out

# ---------------------------------------------------------------- vectorized sim
def simulate(c, entry_long, entry_short, exit_long, exit_short,
             fill_model='same_close', o=None):
    """One position at a time, both sides. Returns (net, trades, wins).

    fill_model='same_close' (default): enter/exit at close[i], legacy behavior.
    fill_model='next_open': enter at open[i+1] for entry mask i, exit at
      open[i+1] for exit mask i. Entry with i+1 out of range does not open.
      Exit with i+1 out of range exits at last close c[-1]. TP cap, liq
      floor and 2x fee are identical in both modes. Requires o (opens,
      same length as c) when fill_model='next_open'.
    """
    if fill_model not in ('same_close', 'next_open'):
        raise ValueError(f"unknown fill_model {fill_model!r}")
    n = len(c)
    if fill_model == 'next_open':
        if o is None:
            raise ValueError("fill_model='next_open' requires o (opens)")
        if len(o) != n:
            raise ValueError(f"o length {len(o)} != c length {n}")
    pos = 0; entry = 0.0; net = 1.0; trades = 0; wins = 0
    for i in range(1, n):
        if pos == 0:
            if entry_long[i] and not np.isnan(entry_long[i]):
                if fill_model == 'same_close':
                    pos = 1; entry = c[i]
                else:
                    if i + 1 >= n:
                        continue  # no next open, skip the open
                    pos = 1; entry = o[i + 1]
            elif entry_short[i] and not np.isnan(entry_short[i]):
                if fill_model == 'same_close':
                    pos = -1; entry = c[i]
                else:
                    if i + 1 >= n:
                        continue  # no next open, skip the open
                    pos = -1; entry = o[i + 1]
        elif pos == 1:
            if exit_long[i]:
                if fill_model == 'same_close':
                    fill = c[i]
                else:
                    fill = o[i + 1] if i + 1 < n else c[-1]
                r = fill/entry - 1
                r = max(r, -1.0)   # liquidation floor
                r = min(r, TP)     # take-profit cap (realistic: no one rides 5x on 1m)
                net *= (1 + r - 2*FEE); trades += 1; wins += r > 0
                pos = 0
        elif pos == -1:
            if exit_short[i]:
                if fill_model == 'same_close':
                    fill = c[i]
                else:
                    fill = o[i + 1] if i + 1 < n else c[-1]
                r = entry/fill - 1
                r = max(r, -1.0)   # liquidation floor
                r = min(r, TP)     # take-profit cap
                net *= (1 + r - 2*FEE); trades += 1; wins += r > 0
                pos = 0
    return net, trades, wins

# ---------------------------------------------------------------- strategies
# Each strategy has a _masks variant (returns el/es/xl/xs) and the strat_*
# wrapper runs simulate(). One source of truth for both the zoo and
# regime-map.py (which needs masks to bucket trades by regime).

def williams_masks(c, h, l, period, elo, ehi, emid):
    wr = williams_r(h, l, c, period)
    el = (wr < elo) & ~np.isnan(wr)
    es = (wr > ehi) & ~np.isnan(wr)
    xl = (wr > emid) & ~np.isnan(wr)
    xs = (wr < emid) & ~np.isnan(wr)
    return el, es, xl, xs

def strat_williams(c, h, l, period, elo, ehi, emid):
    return simulate(c, *williams_masks(c, h, l, period, elo, ehi, emid))

def rsi_masks(c, period, lo, hi):
    r = rsi(c, period)
    el = (r < lo) & ~np.isnan(r)
    es = (r > hi) & ~np.isnan(r)
    xl = (r > 50) & ~np.isnan(r)
    xs = (r < 50) & ~np.isnan(r)
    return el, es, xl, xs

def strat_rsi(c, period, lo, hi):
    return simulate(c, *rsi_masks(c, period, lo, hi))

def bollinger_masks(c, p, k):
    up, dn, mid = bollinger(c, p, k)
    el = (c < dn) & ~np.isnan(dn)
    es = (c > up) & ~np.isnan(up)
    xl = (c > mid) & ~np.isnan(mid)
    xs = (c < mid) & ~np.isnan(mid)
    return el, es, xl, xs

def strat_bollinger(c, p, k):
    return simulate(c, *bollinger_masks(c, p, k))

def stoch_masks(c, h, l, p, lo, hi):
    k, d = stochastic(h, l, c, p)
    el = (k < lo) & (k > d) & ~np.isnan(k)
    es = (k > hi) & (k < d) & ~np.isnan(k)
    xl = (k > 50) & ~np.isnan(k)
    xs = (k < 50) & ~np.isnan(k)
    return el, es, xl, xs

def strat_stoch(c, h, l, p, lo, hi):
    return simulate(c, *stoch_masks(c, h, l, p, lo, hi))

def zscore_masks(c, p, thresh):
    z = zscore(c, p)
    el = (z < -thresh) & ~np.isnan(z)
    es = (z > thresh) & ~np.isnan(z)
    xl = (z > 0) & ~np.isnan(z)
    xs = (z < 0) & ~np.isnan(z)
    return el, es, xl, xs

def strat_zscore(c, p, thresh):
    return simulate(c, *zscore_masks(c, p, thresh))

def sma_cross_masks(c, fast, slow):
    sf, ss = sma(c, fast), sma(c, slow)
    el = (sf > ss) & (np.roll(sf, 1) <= np.roll(ss, 1))
    es = (sf < ss) & (np.roll(sf, 1) >= np.roll(ss, 1))
    xl = (sf < ss) & ~np.isnan(ss)
    xs = (sf > ss) & ~np.isnan(ss)
    return el, es, xl, xs

def strat_sma_cross(c, fast, slow):
    return simulate(c, *sma_cross_masks(c, fast, slow))

def ema_cross_masks(c, fast, slow):
    ef, es_ = ema(c, fast), ema(c, slow)
    el = (ef > es_) & (np.roll(ef, 1) <= np.roll(es_, 1))
    es = (ef < es_) & (np.roll(ef, 1) >= np.roll(es_, 1))
    xl = (ef < es_) & ~np.isnan(es_)
    xs = (ef > es_) & ~np.isnan(es_)
    return el, es, xl, xs

def strat_ema_cross(c, fast, slow):
    return simulate(c, *ema_cross_masks(c, fast, slow))

def macd_masks(c, fast, slow, sig):
    line, sigline = macd(c, fast, slow, sig)
    el = (line > sigline) & (np.roll(line, 1) <= np.roll(sigline, 1))
    es = (line < sigline) & (np.roll(line, 1) >= np.roll(sigline, 1))
    xl = (line < sigline) & ~np.isnan(sigline)
    xs = (line > sigline) & ~np.isnan(sigline)
    return el, es, xl, xs

def strat_macd(c, fast, slow, sig):
    return simulate(c, *macd_masks(c, fast, slow, sig))

def roc_masks(c, p, thresh):
    r = roc(c, p)
    el = (r > thresh) & ~np.isnan(r)
    es = (r < -thresh) & ~np.isnan(r)
    xl = (r < 0) & ~np.isnan(r)
    xs = (r > 0) & ~np.isnan(r)
    return el, es, xl, xs

def strat_roc(c, p, thresh):
    return simulate(c, *roc_masks(c, p, thresh))

def donchian_masks(c, h, l, p):
    hh = np.array([h[max(0,i-p+1):i+1].max() for i in range(len(h))])
    ll = np.array([l[max(0,i-p+1):i+1].min() for i in range(len(l))])
    el = (c > hh) & ~np.isnan(hh)
    es = (c < ll) & ~np.isnan(ll)
    xl = (c < sma(c, p)) & ~np.isnan(sma(c, p))
    xs = (c > sma(c, p)) & ~np.isnan(sma(c, p))
    return el, es, xl, xs

def strat_donchian(c, h, l, p):
    return simulate(c, *donchian_masks(c, h, l, p))

def candle3_masks(c):
    """3green->down fade / 3red->up fade (from pattern-miner)."""
    up3 = (c[2:] > c[1:-1]) & (c[1:-1] > c[:-2])
    dn3 = (c[2:] < c[1:-1]) & (c[1:-1] < c[:-2])
    el = np.concatenate([[False, False], dn3])  # 3red -> long
    es = np.concatenate([[False, False], up3])  # 3green -> short
    xl = (c > sma(c, 20)) & ~np.isnan(sma(c, 20))
    xs = (c < sma(c, 20)) & ~np.isnan(sma(c, 20))
    return el, es, xl, xs

def strat_candle3(c):
    return simulate(c, *candle3_masks(c))

def linreg_masks(c, p):
    sl = linreg_slope(c, p)
    el = (sl > 0) & ~np.isnan(sl)
    es = (sl < 0) & ~np.isnan(sl)
    xl = (sl < 0) & ~np.isnan(sl)
    xs = (sl > 0) & ~np.isnan(sl)
    return el, es, xl, xs

def strat_linreg(c, p):
    return simulate(c, *linreg_masks(c, p))

def poly_masks(c, p, deg):
    pred = poly_predict(c, p, deg)
    el = (pred > 0) & ~np.isnan(pred)
    es = (pred < 0) & ~np.isnan(pred)
    xl = (pred < 0) & ~np.isnan(pred)
    xs = (pred > 0) & ~np.isnan(pred)
    return el, es, xl, xs

def strat_poly(c, p, deg):
    return simulate(c, *poly_masks(c, p, deg))

# ---------------------------------------------------------------- zoo registry
ZOO = []
def add(name, fn, *args):
    ZOO.append((name, fn, args))

add("williams_r", strat_williams, 7, -75, -25, -50)
add("williams_r", strat_williams, 14, -80, -20, -50)
add("williams_r", strat_williams, 21, -80, -20, -50)
add("rsi_fade", strat_rsi, 14, 30, 70)
add("rsi_fade", strat_rsi, 7, 25, 75)
add("bollinger", strat_bollinger, 20, 2.0)
add("bollinger", strat_bollinger, 50, 2.5)
add("stochastic", strat_stoch, 14, 20, 80)
add("zscore", strat_zscore, 50, 2.0)
add("zscore", strat_zscore, 100, 2.5)
add("sma_cross", strat_sma_cross, 20, 50)
add("sma_cross", strat_sma_cross, 10, 30)
add("ema_cross", strat_ema_cross, 12, 26)
add("macd", strat_macd, 12, 26, 9)
add("roc", strat_roc, 10, 0.001)
add("roc", strat_roc, 20, 0.002)
add("donchian", strat_donchian, 20)
add("candle3", strat_candle3)
add("linreg", strat_linreg, 20)
add("poly2", strat_poly, 30, 2)
add("poly3", strat_poly, 30, 3)

# ---------------------------------------------------------------- run
# explicit dispatch: which strategies need (h, l) vs just (c)
NEEDS_HL = {"williams_r", "stochastic", "donchian"}

# bars per day by timeframe (fix9-h: old code used 24*60//step which assumes
# the resample step is minutes-per-bar on a 1m base; step here is a resample
# factor on the loaded series, and CRV rows always pass step=1, so 1h rows
# divided by 1440 instead of 24 for a 60x inflation)
BARS_PER_DAY = {"1m": 1440, "5m": 288, "15m": 96, "1h": 24}

def calc_trades_per_day(trades, n_bars, tf):
    return trades / (n_bars / BARS_PER_DAY[tf])

def _selfcheck():
    # no data loaded; pure arithmetic on the helper
    assert BARS_PER_DAY == {"1m": 1440, "5m": 288, "15m": 96, "1h": 24}
    for tf, bpd in (("1m", 1440), ("5m", 288), ("15m", 96), ("1h", 24)):
        assert abs(calc_trades_per_day(1, bpd, tf) - 1.0) < 1e-6, tf
    # WR14 CRV 1h row: 655 trades over 9601 1h bars = 400.04 days
    tpd = calc_trades_per_day(655, 9601, "1h")
    days = 9601 / 24
    assert abs(tpd - 655 / days) < 1e-6, (tpd, 655 / days)
    assert abs(tpd - 1.6375) < 0.01, tpd
    buggy = 655 / (9601 / (24 * 60 // 1))
    assert abs(buggy - 98.24) < 0.05, buggy
    assert abs(buggy / tpd - 60.0) < 0.05, (buggy, tpd)
    print(f"selfcheck OK: WR14 1h fixed={tpd:.4f}/day buggy={buggy:.2f}/day days={days:.2f}")

def run_coin(name, o, h, l, c, tfs, rows):
    for tf, step in tfs:
        if step > 1:
            o2, h2, l2, c2 = resample(o, h, l, c, step)
        else:
            o2, h2, l2, c2 = o, h, l, c
        for sname, fn, args in ZOO:
            try:
                if sname in NEEDS_HL:
                    net, trades, wins = fn(c2, h2, l2, *args)
                else:
                    net, trades, wins = fn(c2, *args)
                if trades >= 10:
                    rows.append([name, tf, sname, str(args), net-1, trades,
                                 wins/trades if trades else 0, calc_trades_per_day(trades, len(c2), tf)])
            except Exception as ex:
                print(f"  {name} {tf} {sname} FAIL: {ex}")

rows = []
# CRV: each timeframe from its own clean file (400d sub-1h files are garbage)
if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        _selfcheck()
        sys.exit(0)
    for tf, path in CRV_FILES.items():
        o, h, l, c = load_ohlc(path)
        print(f"CRV {tf}: {len(c)} bars")
        run_coin("CRVUSDT", o, h, l, c, [(tf, 1)], rows)
    print(f"  CRV done: {len(rows)} rows so far")

    # top-20: 90d 5m, resample to 15m/1h
    for sym in sorted(os.listdir(TOP20)):
        if not sym.endswith(".csv.gz"):
            continue
        name = sym[:-7]
        o, h, l, c = load_ohlc(f"{TOP20}/{sym}")
        run_coin(name, o, h, l, c, [("5m", 1), ("15m", 3), ("1h", 12)], rows)
        print(f"  {name} done: {len(rows)} rows total")

    with open(f"{OUT}/zoo-results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["coin", "timeframe", "strategy", "params", "net", "trades", "wr", "trades_per_day"])
        w.writerows(rows)
    print(f"\nsaved {len(rows)} rows -> {OUT}/zoo-results.csv")
