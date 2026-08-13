# RESEARCH-NOTES-T21.md : deep research for tranche 21 (3201-3300) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: web research (Pineify,
> TradingView, FuturesHive volume-profile guides), catalog part-04
> definitions, t1/t19/t20 precedents.

## The 25 needs-other-data entries (all kline-computable approximations)

1. **OBV Bootstrap Mean (3218)**: bootstrap mean of OBV.
   Kline-computable (block bootstrap). SWEEP.
2. **Volume Profile (3277-3300)**: volume-by-price histogram.
   Kline-computable from OHLCV: bin price into N bins, sum volume
   per bin. POC = highest-volume bin. VAH/VAL = the range
   containing 70% of total volume (value area). VWAP anchored =
   cumulative VWAP. TPO = time-price-opportunity (count of bars
   per bin). Delta = buy volume - sell volume per bin (buy = close
   > open). Cumulative Delta = running sum. Footprint/Order Flow/
   Auction/Imbalance/Excess/Stacked/Single Print/High Volume Node
   = derived from the same histogram. All SWEEP as kline proxies.
   Research: POC = highest-volume price bin; VAH/VAL = range
   containing 70% of volume; VWAP = sum(price*volume)/sum(volume)
   anchored at session start.

## The 70+ meta entries (documented skip)

- "OBV X" where X is a mean variant (Power Mean, Lehmer, Heronian,
  Contraharmonic, Identric, Logarithmic, Stolarsky, Gini,
  Bonferroni, Quasi-Arithmetic, EW, Kernel, Local, Bayesian,
  Shrinkage, James-Stein, Jackknife, U-Statistic, V-Statistic,
  Expectile, M-Quantile, L-Moment, Probability-Weighted, Trimmed
  Power, Winsorized Power, Median of Power, Power of Median,
  Log-Mean, Exp-Mean, LogSumExp, Softmax, Softmin, MeanLog,
  MeanExp, MeanSinh, MeanCosh, MeanTanh, MeanArctan, MeanErf,
  MeanSigmoid, MeanSoftplus, MeanReLU, MeanGELU, MeanMish,
  MeanSwish, MeanAbs, MeanSquare, MeanCube, MeanFourth,
  MeanNthPower, MeanNthRoot, MeanReciprocal, MeanLogit, MeanProbit,
  MeanArcsine, MeanAngular): the same means family swept dead in
  t11/t19/t20, applied to OBV. SKIP as meta.
- "OBV X" where X is a transform (Slope, Acceleration, Divergence,
  Breakout, Breakdown, Support, Resistance, Trend, Regime,
  Percentile, Z-Score, Rank, Normalized, Standardized, Log, Sqrt,
  Power, Root, of everything): transforms of the same dead OBV
  series. SKIP as meta.

## Genuinely new computable primitives (SWEEP)

- vp_poc: price of the highest-volume bin (rolling 200 bars)
- vp_vah: value area high (70% of volume)
- vp_val: value area low (70% of volume)
- vp_va_width: VAH - VAL
- vp_poc_dist: (close - POC) / ATR
- vp_vwap: anchored VWAP (session-anchored)
- vp_vwap_dist: (close - VWAP) / ATR
- vp_delta: buy volume - sell volume (rolling)
- vp_cumdelta: cumulative delta
- vp_tpo: time-price-opportunity count per bin (rolling)
- vp_imbalance: |buy - sell| / (buy + sell) per bin
- vp_excess: volume in the POC bin / total volume
- vp_hvn: high volume node (volume in top bin / total)
- obv_bootmean: bootstrap mean of OBV

## Verdict

- 25 needs-other-data: ALL SWEEP as kline-computable approximations.
- 70+ meta entries: SKIP with evidence (same class as t19/t20 skips).
- ~14 genuinely new primitives: SWEEP.
