# RESEARCH-NOTES-T27.md : deep research for tranche 27 (3801-3900) needs-other-data entries

> Status: COMPLETE (2026-08-14). Sources: catalog part-04 definitions,
> standard volume-weighted indicator literature, t12/t26 precedents.

## The 45 needs-other-data entries

All are volume-weighted band/trend indicator variants or their
transforms. All are kline-computable proxies of the same dead
families:

- VWBoll %B/Bandwidth/Squeeze/Ride/Touch/Distance/Position/Slope/
  Curvature: Bollinger of volume-weighted close, same as t12's dead
  Bollinger family.
- VWKelt %K/Bandwidth/Squeeze/Ride/Touch/Distance/Position/Slope/
  Curvature: Keltner of volume-weighted close, same as t12's dead
  Keltner family.
- VWDon %D/Bandwidth/Ride/Touch/Distance/Position/Slope/Curvature:
  Donchian of volume-weighted close, same as t12's dead Donchian
  family.
- VWST Band/Flip Count/Duration/Magnitude/Distance/Regime Filter:
  SuperTrend of volume-weighted close, same as t2's dead SuperTrend
  family.
- VWPSAR variants: Parabolic SAR of volume-weighted close, same as
  t2's dead PSAR family.
- Elder's Volume variants: volume-weighted price change, same as
  t25's dead Force family.

## The kline-computable entries

54 entries, all volume-weighted band/trend transforms:
- VWATR family (10): curvature, breakout, breakdown, support,
  resistance, reversion, ride, touch count, touch duration.
- VWBoll family (12): breakout, reversion, percentile, z-score,
  acceleration, volume confirmation, momentum confirmation,
  divergence.
- VWKelt family (12): breakout, reversion, percentile, z-score,
  acceleration, volume confirmation, momentum confirmation,
  divergence.
- VWDon family (12): breakout, reversion, percentile, z-score,
  acceleration, volume confirmation, momentum confirmation,
  divergence.
- VWST family (6): channel, volume confirmation, momentum
  confirmation, volatility filter.
- VWPSAR family (8): flip count, duration, magnitude, distance,
  volume confirmation, momentum confirmation, volatility filter,
  regime filter.
- Elder's Volume (1).

## The protocol

- VWBoll = Bollinger of volume-weighted close (vwc = c * v /
  mean(v)), same as t12's bollinger.
- VWKelt = Keltner of vwc, same as t12's keltner.
- VWDon = Donchian of vwc, same as t12's donchian.
- VWST = SuperTrend of vwc, same as t2's supertrend.
- VWPSAR = Parabolic SAR of vwc, same as t2's psar.
- Elder's Volume = v * (c - prev_c) / prev_c, same as t25's force.
- All transforms use the standard helpers (zscore, percentile,
  slope, acceleration, breakout, support, resistance, reversion,
  ride, touch).
- All 45 needs-other-data swept as kline-computable proxies.
- No external data needed. No options market (t16). No news
  dependency.

## The expectation

Same as t26: dead families, sign-flip artifacts at strict
thresholds, 0 monsters. The volume-weighted variants are just
rescaled versions of the dead base families.
