# RESEARCH-NOTES-T23.md : deep research for tranche 23 (3401-3500) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-04 definitions,
> t16/t21 precedents.

## The 57 needs-other-data entries

### 18 options greeks (3401-3418): SKIP with evidence

Zomma, Color, Ultima, DvegaDvol, DdeltaDvol, DgammaDvol, Vomma,
Partials, Sensitivities, Elasticities, Pass-Through, Spillover,
Contagion, Network, Systemic, Marginal, Incremental, Shapley.
NO CRV options market (verified in t16). SKIP.

### 39 kline-computable proxies: SWEEP

- VWAP variants (3420-3452): session VWAP, anchored VWAP,
  multi-anchor VWAP, institutional VWAP, crypto VWAP, VWAP band,
  VWAP envelope, VWAP deviation, VWAP distance, VWAP rank,
  VWAP normalized, VWAP standardized, VWAP log, VWAP sqrt, VWAP
  power, VWAP root, VWAP slope, VWAP curvature, VWAP breakdown,
  VWAP ride, VWAP touch count, VWAP touch duration, VWAP of
  everything. All kline-computable from the day-anchored VWAP
  (t21's _anchor_vwap). SWEEP as proxies.
- MFI variants (3454): MFI divergence, OBOS, band, envelope,
  percentile, z, rank, normalized, standardized, log, sqrt, power,
  root, slope, acceleration, curvature, breakout, breakdown,
  support, resistance, reversion, ride, touch count, touch
  duration, of everything. MFI = money flow index (indicator-
  screen has mfi). SWEEP as proxies.
- CMF variants (3481-3500): CMF divergence, OBOS, band, envelope,
  percentile, z, rank, normalized, standardized, log, sqrt, power,
  root, slope, acceleration, curvature, breakout, breakdown,
  support. CMF = Chaikin money flow. SWEEP as proxies.

## The 1 not-a-signal entry

- MFI (3453): the base MFI is a not-a-signal entry (it is an
  oscillator, not a signal). The variants above are the signals.

## Genuinely new computable primitives (SWEEP)

- vwap_roll: rolling VWAP (window 20)
- vwap_pct: percentile of close vs VWAP
- vwap_z: z-score of close vs VWAP
- vwap_acc: acceleration of VWAP
- vwap_breakout: close crossing above VWAP
- vwap_support: close above VWAP
- vwap_resistance: close below VWAP
- vwap_reversion: close far from VWAP (z > 2)
- mfi_div: MFI divergence from price
- mfi_obos: MFI > 80 / < 20
- mfi_band: MFI band (z-score)
- mfi_pct: MFI percentile
- mfi_z: MFI z-score
- mfi_slope: MFI slope
- mfi_acc: MFI acceleration
- mfi_breakout: MFI crossing above 80
- mfi_breakdown: MFI crossing below 20
- mfi_support: MFI > 50
- mfi_resistance: MFI < 50
- mfi_reversion: MFI z > 2 / < -2
- mfi_ride: MFI staying above 50
- mfi_touch: MFI touch count of 80/20
- cmf_div: CMF divergence from price
- cmf_pct: CMF percentile
- cmf_z: CMF z-score
- cmf_acc: CMF acceleration
- cmf_breakout: CMF crossing above 0
- cmf_breakdown: CMF crossing below 0
- cmf_support: CMF > 0
- cmf_resistance: CMF < 0

## Verdict

- 18 needs-other-data: SKIP (options, no CRV market).
- 39 needs-other-data: SWEEP as kline-computable proxies.
- ~30 genuinely new primitives: SWEEP.
