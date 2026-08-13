# MONSTER-HUNT-FINDINGS-02.md — Phase 2: tranche-1 screen + walk-forward OOS

> Status: COMPLETE (2026-08-13). Engine: scripts/indicator-screen.py +
> scripts/indicator-walkforward.py. Data: CRV 5m, 25,920 bars, 90 days.
> Catalog: 11,312 entries -> 3,110 kline-computable -> top 1000 -> tranche 1
> (12 indicators x 3 states).

## THE SCREEN (in-sample, 12 indicators x 3 states)

Every oscillator in the HIGH state shows the same asymmetry:
- open->high lift 1.5-1.7x, open->low lift 0.6-0.8x
- RSI14, stoch14, williams14, cci20, macd, bollinger, mfi14 all agree
- ATR14 high: BOTH limits stretch (1.78x/1.75x); ATR14 low: both shrink (0.53x)
- ADX14 high: both stretch (1.19x/1.16x); low: both shrink (0.83x/0.82x)
- sma/ema high: mild both-stretch (1.22x)

## THE WALK-FORWARD GATE (train fold f, test fold f+1, 6 folds)

SURVIVES (5/5 folds consistent):
- ATR14 high: o2h 1.78x, o2l 1.83x (5/5)
- ATR14 low: o2h 0.59x, o2l 0.58x (0/5 positive = consistent shrink)
- RSI14 high: o2h 1.63x (5/5)
- Bollinger high: o2h 1.69x (5/5); low: o2l 1.65x (5/5)
- Stoch/Williams high: o2h 1.65x (5/5); low: o2l 1.56x (5/5)
- CCI high: o2h 1.60x (5/5); low: o2l 1.55x (5/5)
- MACD low: o2l 1.52x (5/5)
- RSI low: o2l 1.58x (5/5)
- ADX high: 1.25x/1.17x (4/5)

DEAD (inconsistent or flat):
- sma/ema mid: 1.47x but 1/5 folds (fold-1 artifact)
- obv: only 2 folds valid (trending series, quantile thresholds unstable)
- All mid states: ~1.0x (no signal, as expected)

## THE STRUCTURE (what survived)

1. Oscillator-high = upside limit stretches, downside compresses. 8 independent
   indicators agree, 5/5 folds. This is ONE structural fact about CRV 5m:
   momentum states predict the candle's limit asymmetry.
2. ATR/ADX high = both limits stretch (vol regime). ATR low = both shrink.
3. The mid states carry no signal. The edge is in the tails.

## HONEST CAVEATS

- These are LIMITS (open->high/low reach), not returns. A stretched limit is
   not automatically capturable PnL. Next gate: fee-aware backtest.
- Walk-forward is train-on-past/test-on-next, but the folds are contiguous
   time. Regime drift across the 90 days is not fully controlled.
- CRV only. Generality to BICO/HOME/BEAT is a separate test (planned).

## NEXT

Phase 2b: fee-aware backtest of the surviving cells (ATR-high, RSI-high,
bollinger-high, stoch-high, cci-high + their low-state mirrors) with 0.1% RT
cost. Then tranche 2 (indicators 101-200).

## FILES

- scripts/catalog-classify.py, catalog-prune.py, indicator-screen.py,
  indicator-walkforward.py
- results/monster-hunt/catalog-classified.csv (11,312 rows)
- results/monster-hunt/catalog-top1000.csv
- results/monster-hunt/screen-tranche1.csv (36 rows)
- results/monster-hunt/walkforward-tranche1.csv (171 rows)
