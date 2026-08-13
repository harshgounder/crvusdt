#!/usr/bin/env python3
"""br-model.py — BRUSDT pump-dump model: historical pattern stats + Monte Carlo
for a $15 account. Uses the 6 historical pumps (measured from Binance 1d klines)
+ current 5m microstructure."""
import json, math, random
import numpy as np

# Historical pumps from 1d klines (measured 2026-08-13)
# (pump_date, pump_day_chg%, peak, post_pump_1d_chg%, dump_depth% from peak, dump_days)
PUMPS = [
    ("06-16", +70.7, 0.2190, -24.0, -34.0, 2),   # peak 06-17, dumped 06-18
    ("06-23", +18.0, 0.1737, -13.0, -21.0, 1),
    ("07-02", +12.7, 0.1662, -9.5,  -14.0, 1),
    ("07-18", +12.8, 0.1709, -8.8,  -14.0, 1),
    ("08-01", +10.1, 0.1769, -12.0, -18.0, 1),
    ("08-12", +77.6, 0.2446, None,  None, None),  # current
]

print("="*70)
print("BRUSDT PUMP-DUMP MODEL — 6 historical pumps")
print("="*70)
print(f"{'date':<8} {'pump%':>7} {'peak':>8} {'next1d%':>8} {'dump%':>8} {'days':>5}")
for d, p, pk, n1, dd, days in PUMPS:
    n1s = f"{n1:+.1f}" if n1 is not None else "?"
    dds = f"{dd:.1f}" if dd is not None else "?"
    dys = str(days) if days else "?"
    print(f"{d:<8} {p:>+7.1f} {pk:>8.4f} {n1s:>8} {dds:>8} {dys:>5}")

# dump depth stats (5 completed pumps)
depths = np.array([-34.0, -21.0, -14.0, -14.0, -18.0])
print(f"\nDUMP DEPTH from peak (5 completed):")
print(f"  mean: {depths.mean():.1f}%  median: {np.median(depths):.1f}%  min: {depths.min():.1f}%  max: {depths.max():.1f}%")
print(f"  all 5 dumped within 1-2 days of peak")

# current state (measured 2026-08-13 14:45 IST)
cur = 0.2307
peak = 0.2446
pre_pump = 0.127
print(f"\nCURRENT: {cur} | peak {peak} | pre-pump base {pre_pump}")
print(f"  off peak: {(cur/peak-1)*100:.1f}%")
print(f"  vs base: {(cur/pre_pump-1)*100:.1f}%")

# ── Monte Carlo: short entry scenarios ──
print("\n" + "="*70)
print("MONTE CARLO — $15 account, 5x lev ($75 notional), 0.1% RT fees")
print("="*70)

random.seed(42)
N = 20000

def simulate(entry, stop_pct, target_pct, dump_dist, horizon_bars=288):
    """Simulate one short: entry at `entry`, stop at +stop_pct, target at -target_pct.
    dump_dist = distribution of total dump depth from peak (negative %).
    horizon_bars = 288 (24h of 5m bars) — historical dumps took 1-2 days."""
    # where does the dump end? sample from historical depths
    total_dump = np.random.choice(dump_dist)  # e.g. -21%
    # price path: random walk with drift toward dump target
    # entry is at some point between peak and dump end
    peak_to_entry = (entry / peak - 1)  # negative if below peak
    # remaining dump from entry:
    remaining = total_dump - peak_to_entry * 100  # % more downside from entry
    if remaining >= 0:
        # random walk with drift -remaining over horizon_bars
        drift = remaining / horizon_bars
        vol = 0.00977  # measured 5m vol, last 24 bars (2026-08-13)
        for i in range(horizon_bars):
            px = entry * (1 + drift * (i+1) + np.random.normal(0, vol))
            if px >= entry * (1 + stop_pct):
                return -stop_pct  # stopped out
            if px <= entry * (1 - target_pct):
                return target_pct  # target hit
        # time stop: exit at current
        px = entry * (1 + drift * horizon_bars + np.random.normal(0, vol * 2))
        return (entry - px) / entry
    else:
        # already past dump target, no edge
        return np.random.normal(0, 0.005)

# scenario A: short at current 0.2287, stop +8% (0.247), target -15% (0.194)
# scenario B: short at break 0.208, stop +6% (0.220), target -20% (0.166)
# scenario C: short at bounce 0.235, stop +5% (0.247), target -20% (0.188)
scenarios = [
    ("A: short NOW 0.2287, stop +8%, target -15%", 0.2287, 0.08, 0.15),
    ("B: short BREAK 0.208, stop +6%, target -20%", 0.208, 0.06, 0.20),
    ("C: short BOUNCE 0.235, stop +5%, target -20%", 0.235, 0.05, 0.20),
]

for name, entry, stop_pct, target_pct in scenarios:
    pnls = []
    for _ in range(N):
        pnl = simulate(entry, stop_pct, target_pct, depths)
        pnls.append(pnl)
    pnls = np.array(pnls)
    # fees: 0.1% RT on notional = 0.1% of $75 = $0.075
    fee = 0.001
    net = pnls - fee
    win_rate = (net > 0).mean()
    ev = net.mean()
    # $ PnL on $15
    pnl_usd = net * 75
    print(f"\n{name}")
    print(f"  win rate: {win_rate:.1%}  EV: {ev*100:.2f}% per trade")
    print(f"  $ PnL: mean {pnl_usd.mean():+.2f} | median {np.median(pnl_usd):+.2f} | p10 {np.percentile(pnl_usd,10):+.2f} | p90 {np.percentile(pnl_usd,90):+.2f}")
    print(f"  P(lose >$5): {(pnl_usd < -5).mean():.1%}  P(win >$5): {(pnl_usd > 5).mean():.1%}")

# ── squeeze scenario ──
print("\n" + "="*70)
print("SQUEEZE RISK — top traders long 1.35, retail short 67%")
print("="*70)
# if whales push back to peak 0.2446 from current 0.2287 = +7%
# from break 0.208 = +17.6%
for entry, name in [(0.2287, "current"), (0.208, "break")]:
    to_peak = (0.2446 / entry - 1) * 100
    to_prev_high = (0.2300 / entry - 1) * 100
    print(f"  from {name} {entry}: squeeze to peak = +{to_peak:.1f}% | to 0.23 = +{to_prev_high:.1f}%")

# ── liquidation distance ──
print("\n" + "="*70)
print("LIQUIDATION — 5x lev, isolated")
print("="*70)
# 5x = 20% margin, liq at ~-16.7% (maintenance ~0.5%)
liq = 0.167
print(f"  5x isolated: liq at -{liq*100:.1f}% from entry")
print(f"  stop at +8% uses {8/liq:.0f}% of liq distance")
print(f"  stop at +6% uses {6/liq:.0f}% of liq distance")
print(f"  stop at +5% uses {5/liq:.0f}% of liq distance")
