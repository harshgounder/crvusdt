# STRATEGY-ZOO-FINDINGS.md — what works where (strategy × timeframe × coin map)

> Status: COMPLETE (2026-08-11). 1280 cells: 13 strategy families × 4
> timeframes × 21 coins (CRV + top-20). 90d window, 0.05% taker fee/side,
> +10% TP cap, -100% liquidation floor. Per-trade geometric edge is the
> comparison metric (compounding over 38K trades vs 200 isn't comparable).

## THE MAP (9 positive cells out of 1280 — 0.7%)

| Coin | TF | Strategy | Params | Edge/trade | Trades | WR |
|---|---|---|---|---|---|---|
| RSRUSDT | 1h | williams_r | (21,-80,-20,-50) | +0.243% | 114 | 72.8% |
| CRVUSDT | 1h | candle3 | () | +0.144% | 791 | 71.4% |
| CRVUSDT | 1h | rsi_fade | (7,25,75) | +0.117% | 668 | 68.3% |
| CRVUSDT | 1h | williams_r | (14,-80,-20,-50) | +0.081% | 655 | 66.7% |
| TRBUSDT | 5m | bollinger | (50,2.5) | +0.073% | 331 | 75.5% |
| RSRUSDT | 1h | candle3 | () | +0.070% | 201 | 71.1% |
| TRBUSDT | 5m | zscore | (100,2.5) | +0.057% | 212 | 82.1% |
| 1INCHUSDT | 5m | bollinger | (50,2.5) | +0.026% | 337 | 75.1% |
| CRVUSDT | 1h | zscore | (50,2.0) | +0.016% | 178 | 67.4% |

## THE PATTERNS (what works where)

1. TIMEFRAME IS THE DOMINANT FILTER:
   - 1m: 0/20 positive — fee killer at 0.05%/side (0.1% round trip eats
     every 1m edge). DEAD.
   - 15m: 0/420 positive — dead across all coins/strategies.
   - 5m: 3/420 positive — only bollinger/zscore on TRB + 1INCH survive.
   - 1h: 6/420 positive — the only timeframe with real edges.
   - The edge lives on 1h, exactly as the CRV spec found. 5m is a
     coin-specific exception (TRB, 1INCH), not a general rule.

2. STRATEGY FAMILY:
   - Mean-reversion (williams_r, bollinger, zscore, rsi_fade, candle3):
     the ONLY families with positive cells. 9/9 positive cells are
     mean-reversion.
   - Momentum (sma_cross, ema_cross, macd, roc, linreg): 0/320 positive.
     DEAD on every coin/timeframe.
   - Polynomial (poly2, poly3): 0/128 positive. The polynomial models
     DON'T predict — they overfit noise. (User's polynomial idea tested
     and measured: no edge.)
   - Stochastic: 0/64. Donchian: 0/64.

3. COIN SPECIFICITY (the user's thesis, confirmed):
   - RSRUSDT 1h WR(21) = +0.243%/trade — the single best cell, and it's
     NOT on CRV. RSR also has candle3 +0.070%.
   - CRVUSDT 1h = 4 positive cells (candle3, rsi_fade, WR14, zscore) —
     the most robust coin, but each edge is smaller than RSR's.
   - TRBUSDT 5m = 2 positive cells (bollinger, zscore) — the only 5m
     survivor.
   - 1INCHUSDT 5m bollinger = 1 positive cell.
   - 16 of 21 coins: ZERO positive cells anywhere. SOL, AVAX, DOT, FIL,
     ZEN (the "correlated" coins) are all negative on every strategy.

## THE HONEST VERDICT

- The map is 99.3% empty. Out of 1280 strategy×timeframe×coin cells,
  only 9 survive fees. The edge is REAL but RARE and SPECIFIC — exactly
  the user's "a strat only works in a specific scenario" thesis, with the
  honest measurement: the scenario is narrower than hoped.
- Stacking the 4 best cells (RSR 1h WR21 + CRV 1h candle3 + TRB 5m
  bollinger + 1INCH 5m bollinger) at ~2 trades/day each = ~8 trades/day
  at ~+0.1% avg edge = ~+0.8%/day at full notional. Still NOT 10%/day.
- CAVEAT: all 9 cells are IN-SAMPLE (90d window, no walk-forward). They
  need the 11-fold harness before any trust. History says most will die
  (the CRV WR14 edge survived; the aggressive WR7 variant did not).
- ✅ OOS UPDATE (2026-08-12): the 11-fold harness RAN — see
  ZOO-WALK-FORWARD-FINDINGS.md. 4/9 cells survive (all CRV 1h), 5 die.
  The caveat above is resolved; the survivors are the tradeable ones.
- The 10%/day goal needs ~12x the edge this map shows. The map is the
  honest foundation: 1h mean-reversion on specific coins, nothing else.

## DATA INTEGRITY NOTE (important)

The 400d sub-1h klines files (klines-1m/5m/15m-400d.csv.gz) are GARBAGE —
median close 36,313 for a 0.27 coin (corrupted at fetch time, verified
2026-08-11). Fresh 90d pulls (klines-*-90d.csv.gz) are clean. Any prior
sub-1h analysis on the 400d files is INVALID. The 1h-400d-ts file is clean
(re-pulled with timestamps). The 90d sweep files (data/90d/) are clean.

## FILES

- scripts/strategy-zoo.py — the engine (13 families × 4 TFs × 21 coins)
- scripts/correlation/fetch-top20-ohlc.py — top-20 OHLC pull
- scripts/correlation/fetch-crv-sub1h-90d.py — clean CRV sub-1h re-pull
- results/zoo/zoo-results.csv — all 1280 cells
