# RESEARCH-NOTES-T19.md : deep research for tranche 19 (3001-3100) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-04 (volume/
> liquidity) definitions, t11-t18 precedents.

## The 1 needs-other-data entry

1. **Volume Bootstrap Mean (3051)**: bootstrap mean of volume.
   Kline-computable (block bootstrap). SWEEP.

## The 90+ meta entries (documented skip)

- "Volume X" where X is a mean variant (MA, EMA, WMA, HMA, KAMA,
  VIDYA, FRAMA, MAMA, Jurik, McGinley, T3, ZLEMA, ALMA, LSMA,
  Median, Trimmed, Winsorized, Outlier-Proof, Quantile, Power Mean,
  Lehmer, Heronian, Contraharmonic, Identric, Logarithmic,
  Stolarsky, Gini, Bonferroni, Quasi-Arithmetic, EW, Kernel,
  Local, Bayesian, Shrinkage, James-Stein, Jackknife, U-Statistic,
  V-Statistic, Expectile, M-Quantile, L-Moment, Probability-
  Weighted, Trimmed Power, Winsorized Power, Median of Power,
  Power of Median, Log-Mean, Exp-Mean, LogSumExp, Softmax, Softmin,
  MeanLog, MeanExp, MeanSinh, MeanCosh, MeanTanh, MeanArctan,
  MeanErf, MeanSigmoid, MeanSoftplus, MeanReLU, MeanGELU, MeanMish,
  MeanSwish, MeanAbs, MeanSquare, MeanCube, MeanFourth,
  MeanNthPower, MeanNthRoot, MeanReciprocal, MeanLogit, MeanProbit,
  MeanArcsine, MeanAngular): the same means family swept dead in
  t11 (1001-1300), applied to volume instead of price. The base
  volume series is a transform of the same klines. SKIP as meta
  (same class as t11's "Running MeanX" naming spam).
- "Volume X" where X is a transform (Change, ROC, Ratio, Oscillator,
  Z-Score, Percentile, Rank, Normalized, Standardized, Log, Sqrt,
  Power, Root): transforms of the same dead volume series. SKIP as
  meta.

## Genuinely new computable primitives (SWEEP)

- vol_up: volume on up bars (close > open)
- vol_down: volume on down bars (close < open)
- vol_updown_ratio: vol_up / vol_down
- vol_updown_diff: vol_up - vol_down
- vol_updown_z: z-score of the ratio
- vol_updown_pct: percentile of the ratio
- vol_updown_rank: rank of the ratio
- vol_updown_norm: normalized ratio
- vol_updown_std: standardized ratio
- vol_updown_log: log ratio
- vol_bootmean: bootstrap mean of volume

## Verdict

- 1 needs-other-data: SWEEP (bootstrap mean).
- 90+ meta entries: SKIP with evidence (same class as t11 skips).
- ~11 genuinely new primitives: SWEEP.
