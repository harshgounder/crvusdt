#!/usr/bin/env python3
"""fee-engine-venues.py — Phase 1a: does the SURVIVOR pattern survive the
no-KYC venue set? (TOPOLOGY-NEXT-PLAN Phase 1a, 2026-08-12)

Venue set (verified 2026-08-12: t23-zero-fee report + live Hyperliquid check):
  BIN-USDT-M   2.0/5.0 bps  -> taker RT 0.10%  (the known-dead reference line)
  BIN-USDC-M   0.0/4.0 bps  -> taker RT 0.08%  / maker-taker RT 0.04%
  HL-TAKER     1.5/4.5 bps  -> taker RT 0.09%  (no-KYC, CRV live-verified)
  HL-MAKER-TAKER            -> maker-taker RT 0.06% (optimistic: limit fill at open)
  LIGHTER      0/0          -> RT 0.00% (no-KYC, CRV availability UNVERIFIED)

Execution modes:
  TAKER-TAKER  market in at open T+1, market out at close T+1 (realistic)
  MAKER-TAKER  limit in at open T+1 (assume filled), market out (optimistic)

Patterns: ALL-DOWN, ALL-DOWN+UP-VOL (the survivor), ALL-BARS baseline.
Universe: CRV+BICO+HOME+BEAT pooled + per-coin. Hold-the-bar, same design
as fee-aware-backtest.py (engine imported via importlib — no drift).

Gate (plan): +EV on >=1 venue + avg-move check (mean gross move vs RT cost).
"""
import importlib.util, gzip, csv, sys
import numpy as np

spec = importlib.util.spec_from_file_location(
    "fab", "/home/liebert511/crvusdt/scripts/fee-aware-backtest.py")
fab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fab)

# venue fee schedules: (maker, taker) per side, fraction of notional
VENUES = {
    "BIN-USDT-M":     (0.0002, 0.0005),
    "BIN-USDC-M":     (0.0000, 0.0004),
    "HL":             (0.00015, 0.00045),
    "LIGHTER":        (0.0000, 0.0000),
}
MODES = {
    "TAKER-TAKER": lambda m, t: 2 * t,
    "MAKER-TAKER": lambda m, t: m + t,
}

def rt_cost(venue, mode):
    m, t = VENUES[venue]
    return MODES[mode](m, t)

def backtest_rt(o5, c5, mask, cost):
    """Long at open[T+1], exit close[T+1]. net = gross - round-trip cost."""
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return np.array([])
    ent = o5[idx + 1]
    ex = c5[idx + 1]
    gross = (ex - ent) / ent
    return gross - cost

def line(nets, tag, cost):
    n = len(nets)
    if n < 30:
        print(f"    {tag:>14}: n={n:<5} (skip, n<30)")
        return
    wr = float((nets > 0).mean())
    mean = float(nets.mean())
    med = float(np.median(nets))
    tot = float(nets.sum())
    gross = nets + cost
    beat = float((gross > cost).mean())
    print(f"    {tag:>14}: n={n:<5} win {wr:.1%}  mean {mean*100:+.3f}%/tr  "
          f"med {med*100:+.3f}%  cum {tot*100:+.1f}%  gross>cost {beat:.1%}")

def main():
    # venue x mode cost scenarios (dedupe: LIGHTER both modes = 0)
    scenarios = []
    seen = set()
    for venue in VENUES:
        for mode in MODES:
            c = rt_cost(venue, mode)
            if c in seen:
                continue
            seen.add(c)
            scenarios.append((venue, mode, c))
    scenarios.sort(key=lambda s: s[2])

    print("=" * 78)
    print("PHASE 1a — FEE ENGINE ON THE SURVIVOR PATTERN (no-KYC venue set)")
    print("=" * 78)
    print("Scenarios (round-trip cost):")
    for venue, mode, c in scenarios:
        print(f"  {venue:>14} {mode:>12}: {c*100:.2f}% RT")

    pooled = {}
    for coin in fab.COINS:
        suffix = "" if coin == "CRVUSDT" else f"-{coin}"
        ts1, o1, h1, l1, c1, v1 = fab.load(f"{fab.DATA}/klines-1m-90d{suffix}.csv.gz")
        ts5, o5, h5, l5, c5, v5 = fab.load(f"{fab.DATA}/klines-5m-90d{suffix}.csv.gz")
        ok, d, up_ret_c, up_vol_c = fab.decompose(ts1, o1, h1, l1, c1, v1,
                                                  ts5, o5, h5, l5, c5, v5)
        masks = fab.trade_mask(ok, d, up_vol_c)
        print(f"\n--- {coin} ---")
        for name, m in masks.items():
            for venue, mode, c in scenarios:
                nets = backtest_rt(o5, c5, m, c)
                tag = f"{venue}-{mode}"
                if name == "ALL-BARS (baseline)":
                    continue  # per-coin baseline noise; pooled only
                line(nets, tag, c)
                pooled.setdefault((name, venue, mode, c), []).extend(nets.tolist())

    print("\n" + "=" * 78)
    print("POOLED (CRV+BICO+HOME+BEAT — per-coin nets combined)")
    print("=" * 78)
    for (name, venue, mode, c), nets in sorted(pooled.items(),
                                               key=lambda kv: (kv[0][0], kv[0][3])):
        nets = np.array(nets)
        line(nets, f"{venue}-{mode}", c)

    # avg-move check: mean gross move per pattern vs each RT cost
    print("\n" + "=" * 78)
    print("AVG-MOVE CHECK (mean gross move per trade vs round-trip cost)")
    print("=" * 78)
    gross_by = {}
    for coin in fab.COINS:
        suffix = "" if coin == "CRVUSDT" else f"-{coin}"
        ts1, o1, h1, l1, c1, v1 = fab.load(f"{fab.DATA}/klines-1m-90d{suffix}.csv.gz")
        ts5, o5, h5, l5, c5, v5 = fab.load(f"{fab.DATA}/klines-5m-90d{suffix}.csv.gz")
        ok, d, up_ret_c, up_vol_c = fab.decompose(ts1, o1, h1, l1, c1, v1,
                                                  ts5, o5, h5, l5, c5, v5)
        masks = fab.trade_mask(ok, d, up_vol_c)
        for name, m in masks.items():
            idx = np.where(m)[0]
            if len(idx) < 30:
                continue
            ent = o5[idx + 1]; ex = c5[idx + 1]
            gross_by.setdefault(name, []).extend(((ex - ent) / ent).tolist())
    for name, g in gross_by.items():
        g = np.array(g)
        print(f"  {name:>16}: n={len(g):<5} mean gross {g.mean()*100:+.3f}%/tr  "
              f"med {np.median(g)*100:+.3f}%  p25 {np.percentile(g,25)*100:+.3f}%  "
              f"p75 {np.percentile(g,75)*100:+.3f}%")
        for venue, mode, c in scenarios:
            alive = g.mean() > c
            print(f"      vs {venue}-{mode} {c*100:.2f}%: "
                  f"{'ALIVE' if alive else 'DEAD'} (net {g.mean()*100 - c*100:+.3f}%/tr)")

if __name__ == "__main__":
    main()
