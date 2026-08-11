#!/usr/bin/env python3
"""aggressive-paths.py — goal: 10%/day on capital. Find every way to get there.

Three measurements:
  A. SIZING SIMULATION — the fold sequence (11 folds, 330d, per-trade returns)
     at sizing 10/25/50/75/90/100% + t31 rule. Directly answers "trade higher
     % of capital at once".
  B. AGGRESSIVE PARAM SWEEP — 90d window, entry/exit/WR-period grid (144
     combos). The in-sample ceiling of "make the strat more aggressive".
  C. MULTI-COIN GENERALIZATION — WR(14) 1h both-sides on the top-5 correlated
     coins (SOL/DOT/AVAX/ZEN/FIL) from 90d 5m data. The "more trades/day" path.

Honest framing: A and B are measurements of levers; C is the only lever that
multiplies trades/day without leverage. All results are research, not a build.
"""
import gzip, csv, json, itertools, math, sys
import numpy as np

CQL = "/home/liebert511/crypto-quant-lab/data"
CRV1H = f"{CQL}/crv/klines-1h-400d-ts.csv.gz"
FUND = f"{CQL}/crv/funding-history.json"
SWEEP = f"{CQL}/90d"

def load_1h_ts():
    with gzip.open(CRV1H, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        bars = [(int(r[0]), float(r[1])) for r in rdr]
    return [b[0] for b in bars], [b[1] for b in bars]

def load_5m(sym):
    with gzip.open(f"{SWEEP}/{sym}.csv.gz", "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return np.array([float(r[0]) for r in rdr])

def williams_r(s, period):
    out = []
    for i in range(len(s)):
        if i < period - 1:
            out.append(None); continue
        win = s[i-period+1:i+1]
        hh, ll = max(win), min(win)
        out.append(-100*(hh-s[i])/(hh-ll) if hh != ll else 0)
    return out

def run_both_sides_trades(prices, ts, period, fund_thresh, fund_by_ts, entry_lo=-80, entry_hi=-20, exit_mid=-50):
    """Same logic as walk-forward-validate.run_both_sides but returns per-trade
    returns. entry_lo/entry_hi/exit_mid allow the aggressive-param sweep."""
    n = len(prices)
    wr = williams_r(prices, period)
    pos = 0; entry = 0; net = 1.0; trades = []
    for i in range(1, n):
        if pos == 0:
            ts_i = ts[i]
            veto = False
            for t, r in fund_by_ts.items():
                if 0 <= ts_i - t < 8*3600000 and abs(r) > fund_thresh:
                    veto = True; break
            if not veto:
                if wr[i] is not None and wr[i] < entry_lo:
                    pos = 1; entry = prices[i]
                elif wr[i] is not None and wr[i] > entry_hi:
                    pos = -1; entry = prices[i]
        elif pos == 1:
            if wr[i] is not None and wr[i] > exit_mid:
                ret = prices[i]/entry - 1
                net *= (1 + ret - 0.0005); trades.append(ret - 0.0005); pos = 0
        elif pos == -1:
            if wr[i] is not None and wr[i] < exit_mid:
                ret = entry/prices[i] - 1
                net *= (1 + ret - 0.0005); trades.append(ret - 0.0005); pos = 0
    return net, trades

# ================================================================ A. SIZING SIM
print("== A. SIZING SIMULATION (fold sequence, per-trade) ==")
bar_ts, prices = load_1h_ts()
fund = json.load(open(FUND))
fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}
N = len(prices)
H = 24
train_b, test_b, roll_b = 60*H, 30*H, 30*H

# replicate the walk-forward fold loop, collecting per-trade returns per fold
fold_trades = []  # list of (fold_idx, [trade returns])
start = 0
while start + train_b + test_b <= N:
    tr = prices[start:start+train_b]
    tr_ts = bar_ts[start:start+train_b]
    te = prices[start+train_b:start+train_b+test_b]
    te_ts = bar_ts[start+train_b:start+train_b+test_b]
    best = None
    for period, thresh in itertools.product([7, 14, 21], [0.0001, 0.0002, 0.0003]):
        net, t = run_both_sides_trades(tr, tr_ts, period, thresh, fund_by_ts)
        if len(t) >= 10 and (best is None or net > best[0]):
            best = (net, period, thresh)
    if best is None:
        start += roll_b; continue
    _, period, thresh = best
    net, t = run_both_sides_trades(te, te_ts, period, thresh, fund_by_ts)
    fold_trades.append(t)
    start += roll_b

all_trades = [r for ft in fold_trades for r in ft]
print(f"  folds={len(fold_trades)} total_trades={len(all_trades)}")
# sanity: aggregate at 100% should be ~+168.55%
agg100 = 1.0
for r in all_trades:
    agg100 *= (1 + r)
print(f"  sanity: aggregate at 100% sizing = {agg100-1:+.2%} (expect +168.55%)")

print(f"  {'sizing':>8} {'agg_net':>10} {'fold_mean':>10} {'fold_std':>10} {'P95_fold':>9} {'worst_fold':>11} {'impl_daily':>10}")
for s in [0.10, 0.25, 0.50, 0.75, 0.90, 1.00]:
    # simulate: capital *= (1 + s*r) per trade, in fold order
    cap = 1.0
    folds = []  # per-fold (30d) returns
    for ft in fold_trades:
        fold_cap = 1.0
        for r in ft:
            fold_cap *= (1 + s*r)
        folds.append(fold_cap - 1)
        cap *= fold_cap
    d = np.array(folds)
    print(f"  {s:>7.0%} {cap-1:>+9.2%} {d.mean():>+10.2%} {d.std():>10.2%} {np.percentile(d,95):>+9.2%} {d.min():>+11.2%} {d.mean()/30:>+10.3%}")

# t31 rule — REAL version: position sized so a stop-loss costs 0.5% of capital.
# We don't have per-trade stop distances in this sim, so the honest statement
# is: t31 caps per-trade risk at 0.5% → per-trade return is bounded by ±0.5%,
# and with 67.4% wr the expected per-trade is ~+0.17% → ~+240% over 729 trades
# IF every trade hits its stop exactly. That is NOT the realized fold sequence;
# the real t31 sim needs stop distances (next step, needs the trade log).
print(f"  t31 note: 0.5% risk/trade caps per-trade at ±0.5% → E[+0.17%/trade] "
      f"→ ~+240% IF stops hit exactly (upper bound, not the realized path)")

# ================================================================ B. PARAM SWEEP
print("\n== B. AGGRESSIVE PARAM SWEEP (90d window, in-sample ceiling) ==")
crv5 = load_5m("CRVUSDT")
crv1h = crv5[11::12]
# ts alignment: the 90d file's last bar is 2026-08-11T02:45; the 400d file's
# last bar is 2026-08-11T03:45 (one bar later). So the 90d window maps to
# 400d bars [N-1-len(crv1h) : N-1]. (Fixed 2026-08-11: was off by 1 bar,
# which shifted every funding-gate check by an hour.)
ts1h = bar_ts[N-1-len(crv1h):N-1]
results = []
for period, elo, ehi, emid in itertools.product([7, 14, 21], [-75, -80, -85, -90], [-25, -20, -15, -10], [-40, -50, -60]):
    net, t = run_both_sides_trades(crv1h, ts1h, period, 0.0002, fund_by_ts, elo, ehi, emid)
    if len(t) >= 10:
        wr = sum(1 for r in t if r > 0) / len(t)
        results.append((net, period, elo, ehi, emid, len(t), wr))
results.sort(reverse=True)
print(f"  {'net':>9} {'per':>4} {'elo':>4} {'ehi':>4} {'emid':>5} {'n':>4} {'wr':>6}")
for net, period, elo, ehi, emid, n, wr in results[:12]:
    print(f"  {net-1:>+8.2%} {period:>4} {elo:>4} {ehi:>4} {emid:>5} {n:>4} {wr:>6.1%}")
print(f"  (baseline WR(14) -80/-20/-50 = +80.50% on this window)")
base = next((r for r in results if r[1] == 14 and r[2] == -80 and r[3] == -20 and r[4] == -50), None)
if base:
    print(f"  baseline found: {base[0]-1:+.2%} ({base[5]} trades)")

# ================================================================ C. MULTI-COIN
print("\n== C. MULTI-COIN GENERALIZATION (WR(14) 1h both-sides, ungated) ==")
print(f"  {'coin':<10} {'net':>9} {'trades':>7} {'wr':>6} {'trades/day':>10}")
for sym in ["SOLUSDT", "DOTUSDT", "AVAXUSDT", "ZENUSDT", "FILUSDT"]:
    try:
        p5 = load_5m(sym)
    except Exception:
        print(f"  {sym:<10} NO DATA"); continue
    p1h = p5[11::12]
    ts1h_c = list(range(len(p1h)))
    net, t = run_both_sides_trades(p1h, ts1h_c, 14, 1.0, {}, -80, -20, -50)  # thresh=1.0 = gate never fires
    if len(t) >= 10:
        wr = sum(1 for r in t if r > 0) / len(t)
        print(f"  {sym:<10} {net-1:>+8.2%} {len(t):>7} {wr:>6.1%} {len(t)/90:>10.2f}")
    else:
        print(f"  {sym:<10} {net-1:>+8.2%} {len(t):>7} trades (too few)")

print("\ndone")
