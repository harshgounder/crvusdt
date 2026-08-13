# RESEARCH-NOTES-T15.md : deep research for tranche 15 (2301-2400) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-03 definitions,
> standard realized-volatility literature (Andersen/Bollerslev/Diebold,
> Parkinson 1980, Garman-Klass 1980, Rogers-Satchell 1991, Yang-Zhang
> 2000), domain knowledge. 86 needs-other-data + 14 kline-computable
> entries in 2301-2400.

## KEY FINDING: the catalog misclassified most of this tranche

86 of 100 entries are labeled needs-other-data, but the realized-vol
family is computed FROM KLINES. The classifier was conservative.
Honest reclassification: ~70 entries are kline-computable with the
right formulas. Only the options-only tail (2394-2400) is genuinely
external. This tranche sweeps the reclassified cells.

## The estimators (exact formulas, all kline-computable)

- 2301 Close-to-Close: var = mean(r^2), r = log returns
- 2302 Parkinson: var = mean((ln(h/l))^2) / (4 ln 2)
- 2303 Garman-Klass: var = 0.5*(ln(h/l))^2 - (2 ln 2 - 1)*(ln(c/o))^2
- 2304 GKYZ: GK + overnight correction:
  var = 0.5*(ln(h/l))^2 - (2 ln 2 - 1)*(ln(c/o))^2 + (ln(o/c_prev))^2
- 2305 Rogers-Satchell: var = ln(h/c)*ln(h/o) + ln(l/c)*ln(l/o)
- 2306 Yang-Zhang: var = var_overnight + k*var_intraday + (1-k)*var_RS,
  k = 0.34/(1.34 + (n+1)/(n-1)) (simplified: k = 0.34/1.34)
- 2307 High-Low Range: var = mean((ln(h/l))^2) (unscaled)
- 2308 OHLC all variants: the 5 above

## Realized measures (from intraday returns within the window)

- 2309 Realized Variance: sum of squared returns
- 2313 Bipower Variation: sum |r_i| * |r_{i-1}|
- 2314 Tripower: sum |r_i|^(2/3) * |r_{i-1}|^(2/3) * |r_{i-2}|^(2/3)
- 2315 Multipower: sum of |r|^(2/p) products over p consecutive
  (p = 2, 3, 4)
- 2316 Realized Quarticity: (n/3) * sum r_i^4
- 2317 Realized Quinticity: (n/4) * sum r_i^5 (sign-preserving)
- 2318 Higher moments: realized skew = sum r^3 / (RV^1.5 * sqrt(n)),
  realized kurtosis = sum r^4 / RV^2
- 2319 Jump Variation: max(RV - BV, 0)
- 2320 Continuous Variation: min(RV, BV)
- 2321 Signed Jumps: sum r_i * I(|r_i| > 3 * sqrt(RV/n)) (jump indicator)
- 2322 Realized Semivariance: downside = sum r_i^2 * I(r_i < 0),
  upside = sum r_i^2 * I(r_i > 0)
- 2323/2324 Downside/Upside Vol: sqrt of the semivariances
- 2325/2326 Realized Skew/Kurtosis: as above
- 2327 Co-Volatility: rolling covariance of returns with itself
  (lag 1): sum r_i * r_{i-1}
- 2332 Vol-of-Vol: rolling stdev of RV
- 2334-2340 Jump stats: intensity (count of |r| > 3 sigma / n),
  size (mean |r| of jump bars), frequency (same as intensity),
  direction (mean sign of jump bars), asymmetry (downside jump
  share - upside jump share), tail (95th pct of |r|), extreme
  (99th pct of |r|)

## Vol models (kline-computable, simplified honestly)

- 2347 EWMA Vol: recursive sigma^2 = lambda*sigma^2_prev +
  (1-lambda)*r^2, lambda = 0.94
- 2348 GARCH(1,1): sigma^2 = omega + alpha*r^2_prev + beta*sigma^2_prev,
  params via moment matching: omega = (1-alpha-beta)*unconditional_var,
  alpha = 0.1, beta = 0.85 (standard values, honest docstring)
- 2349 HAR: RV_t = c + b_d*RV_{t-1} + b_w*mean(RV_{t-2..t-8}) +
  b_m*mean(RV_{t-9..t-30}), rolling OLS (np.linalg.lstsq), forecast
  as the signal
- 2350 MIDAS: weighted sum of past squared returns, weights =
  beta-distributed decay: w_k = (1 - k/K)^2 / sum (simplified)
- 2351 Filtered: RV minus its rolling mean (innovation)
- 2352-2356 Trimmed/Winsorized/Median/Quantile Vol: same smoothers
  as t12 applied to the RV series
- 2357-2367 Power/Root/Log/Exp/Sigmoid/Tanh/Softplus/ReLU/GELU/Mish/
  Swish Vol: transforms of RV, same as t14 activation cells

## Duplicates (documented skip, swept in t13/t14)

- 2368-2377: entropy, complexity, fractal, Hurst, DFA, Lyapunov,
  spectral, wavelet, EMD, VMD vol = t13/t14 primitives on the vol
  series. Skip as duplicates.
- 2378-2393: Kalman, HMM, regime, state, phase, cycle, seasonality,
  calendar, session, market, venue, instrument, contract, expiry,
  strike, moneyness vol = t12/t13/t14 cells + meta. Skip.

## Options-only (documented skip, no CRV options market)

- 2394-2400: IV, greeks, term structure, surface, smile, skew,
  curvature vol. Same skip as t13/t14.

## Signal design (fade-style + regime, range-coin honest)

- est_park_z_high/low, est_gk_z_high/low, est_gkyz_z_high/low,
  est_rs_z_high/low, est_yz_z_high/low, est_hl_z_high/low: z-score
  of each estimator > 2 / < -2
- rv_z_high/low: realized variance z-score
- bv_z_high/low: bipower z-score
- tp_z_high/low: tripower z-score
- mp_z_high/low: multipower z-score
- rq_z_high/low: quarticity z-score
- jumpvar_high/low: jump variation z-score
- contvar_high/low: continuous variation z-score
- sjump_high/low: signed jumps z-score
- semidown_high/low: downside semivariance z-score
- semiup_high/low: upside semivariance z-score
- rskew_high/low: realized skew z-score
- rkurt_high/low: realized kurtosis z-score
- covol_high/low: co-volatility z-score
- vov_high/low: vol-of-vol z-score
- jint_high/low: jump intensity z-score
- jsize_high/low: jump size z-score
- jdir_high/low: jump direction z-score
- jasy_high/low: jump asymmetry z-score
- tail_high/low: tail measure z-score
- ewma_z_high/low: EWMA vol z-score
- garch_z_high/low: GARCH vol z-score
- har_high/low: HAR forecast z-score
- midas_z_high/low: MIDAS vol z-score
- filt_high/low: filtered vol z-score
- trim_z_high/low, winsor_z_high/low, med_z_high/low, quant_z_high/low:
  smoothed RV z-scores
- pow_z_high/low, root_z_high/low, log_z_high/low, exp_z_high/low:
  transformed RV z-scores

## Honest expectations

- The realized-vol family is the same volatility family swept dead
  in t12/t13/t14 with better estimators. Expected: 0 monsters, thin
  noise-band positives at most. The jump cells (jumpvar, jint, jsize,
  jdir, jasy) are the genuinely new primitives: they measure
  discontinuity, and CRV is a range coin, so jumps are rare and
  thin.
- The catalog's needs-other-data label was wrong for ~70 entries:
  documented reclassification, all swept as kline proxies.

## Files
- scripts/tranche15-signals.py : the sweep (opencode-authored)
- results/sweep-t15/tranche15-sweep.csv : ranked cells
- MONSTER-HUNT-FINDINGS-19.md : verdict
