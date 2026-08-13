# RESEARCH-NOTES-T25.md : deep research for tranche 25 (3601-3700) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-04 definitions,
> standard volume-flow literature, t24 precedents.

## The 35 needs-other-data entries (all kline-computable proxies)

1. **EOM Rank/Normalized/Standardized/Log/Sqrt/Power/Root/of
   everything (3601-3608)**: transforms of the EOM series swept in
   t24. Kline-computable. SWEEP.
2. **VPT variants (3629)**: VPT = cumulative sum of volume * ROC.
   Kline-computable. SWEEP.
3. **VPT Slope/Breakdown/Trend/Regime/Rank/Normalized/Standardized/
   Log/Sqrt/Power/Root/of everything (3631-3648)**: transforms of
   VPT. Kline-computable. SWEEP.
4. **PVT variants (3650)**: PVT = cumulative sum of volume *
   (close - prev close)/prev close. Kline-computable. SWEEP.
5. **PVT Slope/Breakdown/Trend/Regime/Rank/Normalized/Standardized/
   Log/Sqrt/Power/Root/of everything (3652-3669)**: transforms of
   PVT. Kline-computable. SWEEP.
6. **VWMACD variants (3671)**: VWMACD = MACD of volume-weighted
   close. Kline-computable. SWEEP.

## The 19 not-a-signal entries (all kline-computable, misclassified)

- Force Index (3609-3627): Force = volume * (close - prev close).
  The classifier flagged the whole family not-a-signal, but every
  entry is kline-computable. SWEEP as proxies (the base is an
  oscillator, the variants are the signals).

## Genuinely new computable primitives (SWEEP)

- force: Force Index (volume * (close - prev close))
- force_ema: Force Index EMA
- force_div: Force divergence from price
- force_breakout: Force crossing above 0
- force_breakdown: Force crossing below 0
- force_support: Force > 0
- force_resistance: Force < 0
- force_pct: Force percentile
- force_z: Force z-score
- vpt: Volume Price Trend
- vpt_div: VPT divergence from price
- vpt_acc: VPT acceleration
- vpt_breakout: VPT crossing above its MA
- vpt_support: VPT above its MA
- vpt_resistance: VPT below its MA
- vpt_pct: VPT percentile
- vpt_z: VPT z-score
- pvt: Price Volume Trend
- pvt_div: PVT divergence from price
- pvt_acc: PVT acceleration
- pvt_breakout: PVT crossing above its MA
- pvt_support: PVT above its MA
- pvt_resistance: PVT below its MA
- pvt_pct: PVT percentile
- pvt_z: PVT z-score
- vwmacd: VWMACD (MACD of volume-weighted close)
- vwmacd_hist: VWMACD histogram
- vwmacd_sig: VWMACD signal line
- vwmacd_div: VWMACD divergence from price
- vwmacd_cross: VWMACD crossover
- vwmacd_zc: VWMACD zero-cross count
- vwmacd_band: VWMACD z-score band
- vwmacd_pct: VWMACD percentile
- vwmacd_z: VWMACD z-score
- vwmacd_slope: VWMACD slope
- vwmacd_acc: VWMACD acceleration
- vwmacd_breakout: VWMACD crossing above 0
- vwmacd_breakdown: VWMACD crossing below 0
- vwmacd_support: VWMACD > 0
- vwmacd_resistance: VWMACD < 0
- vwmacd_reversion: VWMACD z > 2 / < -2
- vwmacd_ride: VWMACD staying above 0
- vwmacd_touch: VWMACD touch count of 0
- vwrsi: Volume Weighted RSI (RSI of volume-weighted close)

## Verdict

- 35 needs-other-data: ALL SWEEP as kline-computable proxies.
- 19 not-a-signal: ALL SWEEP (misclassified, kline-computable).
- ~45 genuinely new primitives: SWEEP.
