# ORACLE-BOUND-FINDINGS.md — the theoretical ceiling + the multiscale program

> Status: PHASE A COMPLETE (2026-08-11). The oracle bound (perfect candle
> execution) measured per timeframe. This is the ceiling every strategy
> competes against — and the first piece of the user's multiscale research
> program (cycles → macro moods → micro cycles → per-regime strategy map →
> cross-scale equation → integration).

## THE ORACLE BOUND (what perfect execution pays)

Method: buy every low, sell every high (long-only per candle), 0.05% taker
fee per side. Clean CRV data only (1m/5m/15m = 90d re-pulls, 1h = 400d-ts).

| TF | days | candles | gross | fees | NET | net/day |
|---|---|---|---|---|---|---|
| 1m | 90 | 129,601 | 177.3x | 129.6x | 47.7x | 53.0%/day |
| 5m | 90 | 25,920 | 88.2x | 25.9x | 62.3x | 69.2%/day |
| 15m | 90 | 8,640 | 53.3x | 8.6x | 44.6x | 49.6%/day |
| 1h | 400 | 9,601 | 155.8x | 9.6x | 146.2x | 36.6%/day |

Key reads:
- The ceiling is ENORMOUS: 36-69%/day net. Perfect execution on 1h alone
  would turn $10 into $146 over 400 days — at 1x notional.
- Fees are the 1m killer: 73.1% of gross. 5m is the sweet spot for the
  oracle (69.2%/day net) because fees are proportionally lower.
- 1h oracle on the OOS window (330d): gross 124.7x, net 116.7x.

## THE CAPTURE GAP (the honest part)

| Strategy | OOS net | % of 1h oracle ceiling |
|---|---|---|
| WR14 + gate | +168.55% | 1.44% |
| candle3 | +245.58% | 2.10% |

Our two validated strategies capture ~2% of what perfect execution pays.
The other 98% is the research opportunity — and it's exactly the program
the user is describing: find the patterns that let us execute closer to
the candle extremes, at every scale.

## SCALE STRUCTURE (is there an "equation between timeframes"?)

| TF | Hurst (R/S) | lag-1 autocorr | read |
|---|---|---|---|
| 1m | 0.998 | -0.0459 | weak mean reversion, strongest |
| 5m | 0.989 | -0.0246 | weak mean reversion |
| 15m | 0.982 | -0.0321 | weak mean reversion |
| 1h | 1.004 | -0.0126 | weak mean reversion, weakest |

HONEST FLAG: Hurst ≈ 1.0 on all TFs is the DRIFT ARTIFACT (CRV went
0.17→0.29 over the window; the trend dominates R/S). Do not cite Hurst
as "trending" — it's contaminated. The lag-1 autocorr is the cleaner
signal: slightly NEGATIVE at every scale = the same weak mean-reversion
force exists at every timeframe, strongest at 1m, decaying upward.
That consistency IS the seed of the cross-scale equation: the force
doesn't change sign between scales, it just weakens.

## THE MULTISCALE PROGRAM (user's vision, structured)

Phase A (DONE): oracle bound per timeframe — the ceiling.
Phase B: cycle decomposition — divide each timeframe's history into
  regimes (trend/range/volatile/quiet) at multiple scales: daily mood →
  hourly cycles → 15m micro cycles → 5m → 1m. Nested, like the user said.
Phase C: per-regime strategy map — which family (mean-reversion,
  momentum, breakout, pattern) works in which regime at which scale.
  The zoo was scale-only; this adds the regime dimension.
Phase D: the cross-scale equation — when a 1m pattern fires, does the
  same pattern fire at 5m/15m/1h? What's the transformation (lag,
  strength, direction)? This is the "what led the 1m strat to convert
  into the 5m one" question — measurable as conditional probabilities
  and lead-lag correlations between scale signals.
Phase E: integration — stack the sum of all validated strats across
  scales and regimes, with the oracle bound as the scoreboard.

## FILES

- scripts/oracle-bound.py — the oracle + scale-structure measurement
- results/oracle-bound.csv — per-timeframe oracle table
