# RESEARCH-NOTES-T20.md : deep research for tranche 20 (3101-3200) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-04 (volume/
> liquidity) definitions, t1/t19 precedents.

## The 2 needs-other-data entries

1. **Volume Up/Down Bootstrap Mean (3140)**: bootstrap mean of the
   up/down volume ratio. Kline-computable (block bootstrap). SWEEP.
2. **OBV smoothing variants (3181)**: OBV smoothed by the means
   family. Kline-computable (same smoothing functions as t19).
   SWEEP as OBV MA variants.

## The 80+ meta entries (documented skip)

- "Volume Up/Down X" where X is a mean variant (MA, EMA, WMA, HMA,
  KAMA, VIDYA, FRAMA, MAMA, Jurik, McGinley, T3, ZLEMA, ALMA,
  LSMA, Median, Trimmed, Winsorized, Outlier-Proof, Quantile, Power Mean,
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
  t11 and t19, applied to the up/down volume ratio. SKIP as meta
  (same class as t19's skip).
- "Volume Up/Down X" where X is a transform (Sqrt, Power, Root):
  transforms of the same dead ratio. SKIP as meta.
- "OBV X" where X is a smoothing variant (MA, EMA, WMA, HMA, KAMA,
  VIDYA, FRAMA, MAMA, Jurik, McGinley, T3, ZLEMA, ALMA, LSMA,
  Median, Trimmed, Winsorized, Outlier-Proof, Quantile): OBV itself was
  swept dead in t1 (the lookahead bug was caught on OBV, then the
  fixed OBV was swept dead). The smoothing variants are the same
  family. SKIP as meta.

## Genuinely new computable primitives (SWEEP)

- obv: on-balance volume (raw, swept in t1 but re-swept here for
  completeness on the refreshed klines)
- obv_z: z-score of OBV
- obv_ma: OBV smoothed by SMA
- obv_ema: OBV smoothed by EMA
- obv_slope: slope of OBV
- obv_div: OBV divergence from price (OBV z - price z)
- vol_updown_bootmean: bootstrap mean of the up/down ratio

## Verdict

- 2 needs-other-data: SWEEP (kline-computable proxies).
- 80+ meta entries: SKIP with evidence (same class as t19 skips).
- ~7 genuinely new primitives: SWEEP.
