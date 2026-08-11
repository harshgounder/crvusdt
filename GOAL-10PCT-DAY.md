# GOAL-10PCT-DAY.md — goal: 10% on capital per day. Every way to get there.

> Status: ANALYSIS COMPLETE (2026-08-11). Measurements from
> scripts/aggressive-paths.py. Honest verdict: 10%/day is NOT reachable with
> the current edge at any sane risk level. The realistic aggressive target is
> +1-2%/day. This doc is the lever map + the math.

## THE GOAL

10% return on capital per day. User's framing: "trade higher % of capital at
once and make the strat more aggressive."

## THE MATH THAT MATTERS (why this is hard)

10%/day compounds: 1.10^365 = 1.28e15. A $10 wallet becomes $12.8 quadrillion
in a year. The market cannot pay that — liquidity, slippage, and exchange
limits saturate long before. The best funds in history: 30-60%/YEAR.

The measured edge (CRV both-sides WR(14) 1h, walk-forward): +168.55% over 330
days at 100% sizing = **+0.367%/day average**. 10%/day is **27x** that edge.

## LEVER MAP (every lever + measured effect)

| Lever | Effect (measured) | Ceiling |
|---|---|---|
| Sizing 10→100% | +0.037%→+0.367%/day (linear) | 1x notional (immortal rule caps here) |
| Leverage >1x | +0.37%/day × lev | worst fold -27% × lev → death at ~3.7x |
| Aggressive params (WR(7), -75/-25) | +135% vs +79.56% in-sample (1.7x) | IN-SAMPLE — needs walk-forward |
| Multi-coin (ZEN/FIL/DOT/CRV) | ~5x trades/day → ~+1.8%/day at 20%/coin | 5 positions × 20% = 100% exposure |
| Stronger edge (research) | UNKNOWN — the only real path | open |

## SIZING SIMULATION (fold sequence, 330d, per-trade returns)

| Sizing | Aggregate | Implied daily | Worst fold |
|---|---|---|---|
| 10% | +12.87% | +0.037% | -2.36% |
| 25% | +34.15% | +0.093% | -6.07% |
| 50% | +74.63% | +0.185% | -12.69% |
| 75% | +120.23% | +0.277% | -19.78% |
| 90% | +149.11% | +0.331% | -24.22% |
| 100% | +168.55% | +0.367% | -27.26% |

t31 note: 0.5% risk/trade caps per-trade at ±0.5% → E[+0.17%/trade] → ~+240%
IF stops hit exactly (upper bound, not the realized path — needs the trade log
with stop distances for a real sim).

## LEVERAGE MATH (why it can't get there)

- 3x: +1.1%/day, worst fold -82% (near-death)
- 5x: +1.8%/day, worst fold -136% (dead)
- 10x: +3.7%/day, worst fold -273% (dead many times over)
- 27x: +10%/day, worst fold -730% (dead 27x over)

The worst fold kills you before the average gets close. The immortal rule
(cross margin, notional < wallet → liq >100% away) caps at ~1x — that IS the
100% row.

## MULTI-COIN GENERALIZATION (WR(14) 1h both-sides, ungated, 90d)

| Coin | Net | Trades | WR | Trades/day |
|---|---|---|---|---|
| ZENUSDT | +49.24% | 192 | 71.9% | 2.13 |
| FILUSDT | +30.26% | 188 | 68.1% | 2.09 |
| DOTUSDT | +29.01% | 184 | 71.2% | 2.04 |
| AVAXUSDT | +2.71% | 189 | 70.9% | 2.10 |
| SOLUSDT | -2.91% | 170 | 61.8% | 1.89 |

The edge generalizes to SOME coins (ZEN/FIL/DOT positive, SOL/AVAX flat/neg).
5 coins × ~2 trades/day = ~10 trades/day = 5x the trades. At 20% sizing per
coin (100% total exposure): ~5x daily return ≈ +1.8%/day.

## THE REALISTIC AGGRESSIVE PATH (1-2%/day)

1. Multi-coin basket: CRV + ZEN + FIL + DOT at ~20-25% sizing each
   (immortal rule per position) → ~10 trades/day
2. Aggressive params (WR(7), -75/-25) IF they survive walk-forward validation
   (next step: run the aggressive grid through the 11-fold harness)
3. Combined realistic: +1-2%/day average, 10-20% daily swings, real chance of
   a -30-50% drawdown month

That is 5-10x the current plan — genuinely aggressive — but it is 1-2%/day,
not 10%.

## THE ONLY REAL PATH TO 10%/DAY

A stronger edge. Per-trade return must go from +0.134% to ~+3.6% (27x) at the
same trade frequency — or trade frequency must go 27x (impossible — that's
~60 trades/day on correlated alts). Neither is a sizing problem; both are
research problems. Candidates (unproven): regime-split entries, the hour-18
UTC edge, cross-coin momentum (CRV follows LINK/DOGE by 1 bar), the
anti-market funding pattern (57.1%, p=0.022).

## VERDICT

10%/day = lottery ticket with the current edge. 1-2%/day = reachable with the
multi-coin + aggressive-params path, IF the params survive walk-forward.
Recommend: validate the aggressive params walk-forward, then build the
multi-coin basket on testnet. Revisit 10%/day only if a materially stronger
edge is found.

## POST-ZOO UPDATE (2026-08-11, after the 1280-cell zoo + full OOS rounds)

The zoo work CHANGED the realistic path — mostly for the worse. Honest
revision:

1. **Multi-coin lever: DEAD, not unproven.** The basket candidates
   (ZEN/FIL/DOT/TRB/1INCH/RSR) were all tested OOS via the zoo
   walk-forward: EVERY non-CRV cell was negative on true OOS folds
   (RSR -16.8%/-38.9%, TRB -7.1%/-34.4%, 1INCH -16.5%). The "+1.8%/day
   multi-coin" path from §MULTI-COIN is now measured dead. The 90d
   ZEN/FIL/DOT numbers were in-sample regime luck.

2. **Aggressive-params lever: SUSPECT.** The zoo's version of the exact
   aggressive cell (WR(7), -75/-25) measured NEGATIVE on CRV 1h
   (-0.0553%/trade, 1140 trades, 90d) — contradicting aggressive-paths.py's
   +135.12% on the same window. The discrepancy was never reconciled
   (different entry/exit plumbing). Treat the +135.12% as unconfirmed;
   the aggressive lever is no longer a recommended path.

3. **What gained: 4 validated CRV 1h strategies.** candle3 (+116.25% OOS),
   rsi_fade (+78.43%), zscore (+84.33%), WR14 (+5.26%) — all survive true
   OOS folds. Stacking all 4 signals on CRV 1h is the ONLY remaining
   aggressive path: ~+0.5-0.6%/day at full notional (single coin, single
   position each, independent entries/exits). With leverage that risks
   death (worst fold -27% × lev).

4. **10%/day status: UNCHANGED — not reached, not reachable with this
   edge.** The gap is the edge itself (+0.134%/trade → needs +3.6%/trade,
   a 27x research problem). Candidates still unproven: regime-split
   entries, hour-18 UTC edge, cross-coin momentum (CRV follows LINK/DOGE
   by 1 bar), anti-market funding pattern (57.1%, p=0.022).

5. **The honest aggressive target is now +0.5-1%/day** (4-strategy CRV 1h
   stack at full notional), not the earlier +1-2%/day — the multi-coin
   half of that path died in OOS testing.
