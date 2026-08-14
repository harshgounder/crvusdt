# RESEARCH-NOTES-T12.md : deep research for tranche 12 (2001-2100) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: web research (search snippets,
> Firecrawl extract down on billing 402, formulas cross-checked against
> domain knowledge + catalog part-03 definitions). 8 needs-other-data
> entries in 2001-2100, all ATR/volatility family.

## The 8 entries and their honest kline-computable proxies

### 2038. ATR (bootstrap-based)
- Research: bootstrap resampling of the TR series within a window.
  Standard use: confidence intervals on the mean (BCa, B=100-20000).
  Trading use: resilient volatility estimate = mean of resampled window
  means, or the 5th percentile (conservative stop distance).
- Honest kline proxy: mean of B=100 bootstrap resamples of the trailing
  TR window (n=14). Computable from klines, just CPU-heavy. The
  percentile variant (5th pct of resample means) is the conservative
  stop-distance reading.
- Verdict: computable as a proxy. The signal value is the same as ATR
  z-score/percentile cells already swept: volatility regime, no
  standalone edge expected on a range coin.

### 2055. ATR stop (all variants: Chandelier, ATR trailing, adaptive)
- Research: Chandelier Exit (Le Beau, popularized by Elder):
  long stop = highest high of last N bars - ATR(N) x mult;
  short stop = lowest low of last N bars + ATR(N) x mult.
  Standard: N=22, mult=3.0. ATR trailing: same but stop ratchets
  with price (never loosens). Adaptive: mult scales with volatility
  regime (e.g. mult = 2 + ATR percentile).
- Signal use (entry proxy): price crossing BELOW the long stop =
  trend-break short signal; crossing ABOVE the short stop = long
  signal. This is the honest entry interpretation of an exit tool.
- Verdict: computable as kline proxy. Chandelier is a trend-following
  exit; on CRV (94-97.6% range bars) trend-break signals are expected
  dead after fees, same as the CDL/trend families.

### 2056. Chandelier Exit (all variants)
- Same as 2055 core. Variants: highest-high vs highest-close anchor,
  N in {10, 22, 50}, mult in {2.0, 2.5, 3.0, 4.0}.
- Verdict: same as 2055.

### 2057. Chandelier variants
- Variants: anchored on close instead of high/low, smoothed ATR
  (Wilder vs SMA vs EMA), dual-chandelier (long + short stops as a
  channel). The dual-chandelier channel is the interesting one:
  price inside the channel = range regime, outside = trend regime.
- Verdict: channel-width reading = volatility regime cell, same family
  as ATR percentile/z-score already swept dead.

### 2089. Kalman Bollinger
- Research: Kalman filter of price as the middle band, bands =
  filtered price +/- k x std of the innovation (or of the filtered
  series). Ehlers' adaptive version uses the Kalman gain to set the
  smoothing. The filter is a 1D state-space model:
  predict: x_t = x_{t-1}, P_t = P_{t-1} + Q
  update: K = P_t / (P_t + R), x_t = x_t + K(z_t - x_t), P_t = (1-K) P_t
  with Q (process noise) and R (measurement noise) as the two params.
- Honest kline proxy: 1D Kalman filter on close with Q/R ratio as the
  smoothing param, bands = +/- k x rolling std of the innovation
  (z_t - x_t). This is the standard implementation.
- Verdict: computable as kline proxy. Same family as adaptive
  Bollinger (Ehlers) which is already in the kline-computable set.

### 2045. ATR (all period variants) / 2047. NATR variants / 2050. TR variants
- These are meta-entries: the period sweep (1,2,3,5,7,10,14,20,21,
  50,100,200) is already covered by 2044 (kline-computable). The
  variants (TR%, TR/price, NATR variants) are normalizations of the
  same series. Honest treatment: skip as meta, base already swept.

## Signal design for the sweep (all fade-style, range-coin honest)

- chandelier_break_low: close < long_stop (trend-break short)
- chandelier_break_high: close > short_stop (trend-break long)
- chandelier_channel: |close - mid| / channel_width (range position)
- kalman_z_high/low: z-score of (close - kalman) vs innovation std
- atr_boot_z_high/low: z-score of bootstrap ATR vs its own history
- atr_boot_pct_high/low: bootstrap ATR percentile

## Honest expectations

- All 8 are volatility/trend-break family. CRV is a range coin at
  every timeframe (1m 94.0% / 5m 96.6% / 15m 97.2% / 1h 97.6% range
  bars). Trend-break and volatility-regime cells have been dead in
  every tranche so far (t1-t11, 870 cells, 0 monsters). These 8 are
  expected dead after fees. The sweep still runs them: the hunt is
  exhaustive, not vibes-based.
- The 92 kline-computable entries (ATR smoothing variants, Bollinger
  family, Keltner, Donchian) are the same families swept dead in
  t1/t3/t7/t11 with different params. Expected: 0 monsters, thin
  noise-band positives at most.

## Files
- scripts/tranche12-signals.py : the sweep (opencode-authored)
- results/sweep-t12/tranche12-sweep.csv : ranked cells
- MONSTER-HUNT-FINDINGS-16.md : verdict
