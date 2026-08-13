# RESEARCH-NOTES-T26.md : deep research for tranche 26 (3701-3800) needs-other-data entries

> Status: COMPLETE (2026-08-14). Sources: catalog part-04 definitions,
> standard volume-weighted indicator literature, t25 precedents.

## The 23 needs-other-data entries

All are volume-weighted indicator variants (VWStoch %K/%D, VWCCI
variants, VWATR variants, VWRSI variants) or their transforms
(Rank/Normalized/Standardized/Log/Sqrt/Power/Root/Slope/Curvature/
Ride/Touch Count/Touch Duration). All are kline-computable proxies
of the same dead families:

- VWStoch %K/%D: rolling stochastic of volume-weighted close,
  same as t2's dead stoch family.
- VWCCI variants: CCI of volume-weighted close, same as t2's dead
  CCI family.
- VWATR variants: ATR of volume-weighted close, same as t12's dead
  ATR family.
- VWRSI variants: RSI of volume-weighted close, same as t2's dead
  RSI family.
- Transforms: same dead transform families as t13-t18.

## The kline-computable entries

77 entries, all volume-weighted indicator transforms:
- VWRSI family (24): divergence, obos, band, envelope, percentile,
  z-score, rank, normalized, standardized, log, sqrt, power, root,
  slope, acceleration, curvature, breakout, breakdown, support,
  resistance, reversion, ride, touch count, touch duration.
- VWStoch family (10): divergence, crossover, percentile, z-score,
  acceleration, breakout, support, resistance, reversion.
- VWCCI family (26): divergence, obos, band, envelope, percentile,
  z-score, rank, normalized, standardized, log, sqrt, power, root,
  slope, acceleration, curvature, breakout, breakdown, support,
  resistance, reversion, ride, touch count, touch duration.
- VWATR family (17): band, channel, envelope, stop, percentile,
  z-score, rank, normalized, standardized, log, sqrt, power, root,
  slope, acceleration.

## The protocol

- VWRSI = RSI of volume-weighted close (c * v / mean(v)), same as
  t25's _vwclose.
- VWStoch = stochastic of volume-weighted close.
- VWCCI = CCI of volume-weighted close.
- VWATR = ATR of volume-weighted close.
- All transforms use the standard helpers (zscore, percentile,
  slope, acceleration, breakout, support, resistance, reversion,
  ride, touch).
- All 23 needs-other-data swept as kline-computable proxies.
- No external data needed. No options market (t16). No news
  dependency.

## The expectation

Same as t25: dead families, sign-flip artifacts at strict
thresholds, 0 monsters. The volume-weighted variants are just
rescaled versions of the dead base families.
