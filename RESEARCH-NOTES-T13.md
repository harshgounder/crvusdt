# RESEARCH-NOTES-T13.md : deep research for tranche 13 (2101-2200) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: web research (search
> snippets; Firecrawl extract down on billing 402), catalog part-03
> definitions, domain knowledge. 9 needs-other-data + 4 not-a-signal
> entries in 2101-2200.

## The entries and their honest treatment

### 2107. Chaikin Volatility variants
- Base (2106, kline-computable): Chaikin Volatility = (EMA(HL range,
  n) - EMA(HL range, n) shifted m) / EMA shifted m. Variants: period
  sweep, smoothing choice (SMA/EMA/WMA), m shift sweep.
- Honest treatment: meta-entry. The base is swept in the kline set
  with representative params; variants are the same series. Skip as
  meta, base covered.

### 2112. Historical Volatility variants
- Base (2111, kline-computable): HV = stdev of log returns over n,
  annualized. Variants: period sweep, annualization choice (252/365),
  mean vs zero-mean stdev.
- Honest treatment: meta-entry. Base swept with representative
  params. Skip as meta.

### 2114. Implied Volatility (indicator, all methods)
- RESEARCH: CRV has NO liquid options market. Deribit, OKX, Binance
  options do not list CRV. Laevitas (options analytics API) covers
  BTC/ETH/majors only. There is no IV source for CRV.
- Honest treatment: DOCUMENTED SKIP with proxy note. The kline proxy
  (realized vol as IV proxy) is already covered by 2111/2113 cells.
  This entry is genuinely not computable for CRV without an options
  market. Skipped honestly, not silently.

### 2115. Volatility Ratio (all variants)
- Variants: (a) HV short / HV long (e.g. 10d/30d), (b) current vol /
  average vol, (c) Parkinson/GK estimator ratios. All kline-computable
  from the HV cells.
- Honest treatment: computable as kline proxy. The ratio cells are
  covered in the kline set (vol_ratio = hv10/hv30).

### 2122. Volatility Clustering Measure
- Research: GARCH-type: autocorrelation of squared returns, or
  Ljung-Box statistic on squared returns over a window. Computable
  from klines.
- Honest treatment: kline proxy: rolling autocorrelation of squared
  returns (lag 1) + rolling Ljung-Box Q(5) on squared returns.

### 2128. Volatility Fractal / 2129. Volatility Hurst
- Research: Hurst exponent via R/S analysis (Wikipedia/FractalCycles):
  for window, compute R/S over sub-windows of increasing length,
  H = slope of log(R/S) vs log(n). H > 0.5 = persistent (trending),
  H < 0.5 = anti-persistent (mean-reverting), H = 0.5 = random walk.
  Fractal dimension D = 2 - H.
- Honest treatment: kline proxy: rolling R/S Hurst on log returns
  (window 100, sub-windows 10/20/40/80). Cells: hurst_high (H > 0.6,
  trend regime), hurst_low (H < 0.4, mean-revert regime), fractal
  cells same via D = 2 - H.

### 2130. Volatility Entropy
- Research: Shannon entropy of the return distribution over a
  window: -sum(p log p) over binned returns. High entropy = high
  uncertainty. Computable from klines.
- Honest treatment: kline proxy: rolling entropy of binned log
  returns (10 bins, window 50). Cells: ent_high/low via z-score.

### 2154. Volatility Spectral
- Research: spectral density via FFT of the return series over a
  window; dominant frequency / spectral concentration. Computable
  from klines (FFT is kline data).
- Honest treatment: kline proxy: rolling FFT of returns (window 128),
  dominant frequency + spectral concentration (share of power in top
  3 bins). Cells: spec_conc_high/low.

### 2108/2109/2110/2116. not-a-signal (Ulcer Index, Volatility Index
indicator, Volatility Quality Index)
- Ulcer Index: drawdown-based risk measure, not a signal. Volatility
  Index indicator: VIX-style, needs options (no CRV options market).
  Volatility Quality Index: meta. All 4 documented as not-a-signal,
  skipped honestly per the catalog's own classification.

## Signal design for the sweep (fade-style + regime, range-coin honest)

- donch_pctd_high/low: %D position z-score
- donch_bw_high/low: bandwidth z-score
- donch_break_high/low: close > highest high / < lowest low
- chaikin_vol_z_high/low: Chaikin Volatility z-score
- hv_z_high/low: HV(20) z-score; hv_ratio_high/low: hv10/hv30
- rv_z_high/low: realized vol (Parkinson) z-score
- vol_stop_break: close < vol_stop (ATR-based trailing, short)
- vol_switch_high/low: vol regime switch (hv z-score sign flip)
- vol_regime_high/low: hv percentile > 0.8 / < 0.2
- vol_persist_high/low: rolling autocorr of squared returns
- vol_halflife_high/low: half-life of vol autocorr (approx via
  -1/ln(ac1))
- vol_mr_speed_high/low: mean reversion speed (1 - ac1)
- vol_ac_high/low: lag-1 autocorr of squared returns
- vol_lm_high/low: long memory (sum of acorr lags 1-10)
- vol_ent_high/low: rolling entropy z-score
- vol_complex_high/low: spectral concentration
- vol_snr_high/low: signal-to-noise (mean/vol of returns)
- vol_noise_high/low: residual vol after removing mean
- vol_innov_high/low: |return| - expected |return| (z-score)
- vol_surprise_high/low: |return| z-score
- vol_jump_high: |return| > 4 sigma
- vol_break_high/low: vol z-score sign flip
- vol_rev_high/low: vol z-score reversal (high then drop)
- vol_cont_high/low: vol z-score continuation
- vol_exh_high/low: vol exhaustion (high vol then low vol)
- vol_deriv_high/low: 2nd derivative of vol
- vol_integral_high/low: cumulative vol z-score
- vol_runmax_high/low: running max of vol z-score
- vol_runmed_high/low: running median of vol z-score
- vol_runrank_high/low: running rank of vol
- vol_runz_high/low: running z-score of vol
- hurst_high/low: H > 0.6 / < 0.4
- fractal_high/low: D = 2 - H, D < 1.4 / > 1.6
- vol_cluster_high/low: Ljung-Box Q(5) on squared returns z-score

## Honest expectations

- Volatility family was dead in t12 (224 cells, 0 positives). This
  tranche is the same family with different parametrization (HV,
  realized vol, vol stats, vol derivatives, running stats, Hurst,
  entropy, spectral). Expected: 0 monsters, thin noise-band positives
  at most. The Hurst/entropy/spectral cells are the genuinely new
  primitives: they measure regime (trend vs mean-revert), and CRV is
  a range coin, so hurst_low (mean-revert regime) cells are the only
  ones with any theoretical chance.
- IV (2114) is a documented skip: no CRV options market exists.

## Files
- scripts/tranche13-signals.py : the sweep (opencode-authored)
- results/sweep-t13/tranche13-sweep.csv : ranked cells
- MONSTER-HUNT-FINDINGS-17.md : verdict
