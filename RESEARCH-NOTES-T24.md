# RESEARCH-NOTES-T24.md : deep research for tranche 24 (3501-3600) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-04 definitions,
> standard volume-flow literature, t23 precedents.

## The 49 needs-other-data entries (all kline-computable proxies)

1. **CMF Ride/Touch Count/Touch Duration/of everything (3503-3506)**:
   CMF staying above 0, touch counts, transforms. Kline-computable
   from t23's CMF. SWEEP.
2. **Chaikin Oscillator variants (3508)**: Chaikin Osc = EMA(ADL,3)
   - EMA(ADL,10). Kline-computable. SWEEP.
3. **A/D variants (3536)**: A/D line = cumulative sum of
   (close-low)-(high-close)/(high-low) * volume. Kline-computable.
   SWEEP.
4. **A/D Slope/Breakdown/Trend/Regime/Rank/Normalized/Standardized/
   Log/Sqrt/Power/Root/of everything (3538-3555)**: transforms of
   the A/D line. Kline-computable. SWEEP.
5. **NVI variants/MA/Trend/Regime/Rank/Normalized/Standardized/Log/
   Sqrt/Power/Root/of everything (3557-3571)**: NVI = cumulative
   product of (1 + return) on down-volume days. Kline-computable.
   SWEEP.
6. **PVI variants/MA/Trend/Regime/Rank/Normalized/Standardized/Log/
   Sqrt/Power/Root/of everything (3573-3587)**: PVI = cumulative
   product of (1 + return) on up-volume days. Kline-computable.
   SWEEP.
7. **EOM variants/MA/Breakdown/Trend/Regime (3588-3598)**: EOM =
   ((high+low)/2 - prev(high+low)/2) / (volume / (high-low)).
   Kline-computable. SWEEP.

## The 2 not-a-signal entries

- NVI (3556), PVI (3572): the base indices are not-a-signal
  entries (they are indices, not signals). The variants above are
  the signals.

## Genuinely new computable primitives (SWEEP)

- chaikin: Chaikin Oscillator (EMA(ADL,3) - EMA(ADL,10))
- chaikin_div: Chaikin divergence from price
- chaikin_cross: Chaikin crossover of zero
- chaikin_zc: Chaikin zero-cross count
- chaikin_band: Chaikin z-score band
- chaikin_pct: Chaikin percentile
- chaikin_z: Chaikin z-score
- chaikin_slope: Chaikin slope
- chaikin_acc: Chaikin acceleration
- chaikin_breakout: Chaikin crossing above 0
- chaikin_breakdown: Chaikin crossing below 0
- chaikin_support: Chaikin > 0
- chaikin_resistance: Chaikin < 0
- chaikin_reversion: Chaikin z > 2 / < -2
- chaikin_ride: Chaikin staying above 0
- chaikin_touch: Chaikin touch count of 0
- adl: A/D line
- adl_div: A/D divergence from price
- adl_acc: A/D acceleration
- adl_breakout: A/D crossing above its MA
- adl_support: A/D above its MA
- adl_resistance: A/D below its MA
- adl_pct: A/D percentile
- adl_z: A/D z-score
- nvi_ema: NVI EMA
- nvi_pct: NVI percentile
- nvi_z: NVI z-score
- pvi_ema: PVI EMA
- pvi_pct: PVI percentile
- pvi_z: PVI z-score
- eom_ema: EOM EMA
- eom_div: EOM divergence from price
- eom_breakout: EOM crossing above 0
- eom_support: EOM > 0
- eom_resistance: EOM < 0
- eom_pct: EOM percentile
- eom_z: EOM z-score

## Verdict

- 49 needs-other-data: ALL SWEEP as kline-computable proxies.
- 2 not-a-signal: documented (base indices, variants are the signals).
- ~36 genuinely new primitives: SWEEP.
