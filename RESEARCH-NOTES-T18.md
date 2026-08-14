# RESEARCH-NOTES-T18.md : deep research for tranche 18 (2901-3000) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-03 definitions,
> standard survival-analysis and time-series literature, t12-t17
> precedents.

## The 15 needs-other-data entries

1. **Volatility Running Entropy (2951)**: rolling entropy of vol
   changes. Kline-computable (histogram entropy). SWEEP.
2. **Volatility Running Fractal (2953)**: rolling fractal dimension
   of vol. Kline-computable (box-counting or Higuchi). SWEEP.
3. **Volatility Running Hurst (2954)**: rolling Hurst exponent of
   vol. Kline-computable (R/S analysis). SWEEP.
4. **Volatility Running Lyapunov (2956)**: rolling Lyapunov
   exponent of vol. Kline-computable (Rosenstein proxy). SWEEP.
5. **Volatility Running Spectral (2957)**: rolling spectral measure
   of vol. Kline-computable (FFT). SWEEP.
6. **Volatility Running Wavelet (2958)**: rolling wavelet energy of
   vol. Kline-computable (Haar wavelet). SWEEP.
7. **Volatility Running Kalman (2961)**: rolling Kalman-filtered
   vol. Kline-computable (1D Kalman). SWEEP.
8. **Volatility Running Greeks (2978)**: options greeks. NO CRV
   options market. SKIP with evidence.
9. **Volatility Running Term Structure (2979)**: options term
   structure. NO CRV options market. SKIP with evidence.
10. **Volatility Running Calendar Spread (2987)**: options spread.
    NO CRV options market. SKIP with evidence.
11. **Volatility Running Vertical Spread (2988)**: options spread.
    NO CRV options market. SKIP with evidence.
12. **Volatility Running Horizontal Spread (2989)**: options spread.
    NO CRV options market. SKIP with evidence.
13. **Volatility Running Diagonal Spread (2990)**: options spread.
    NO CRV options market. SKIP with evidence.
14. **Volatility Running Ratio Spread (2998)**: options spread.
    NO CRV options market. SKIP with evidence.
15. **Volatility Running Backspread (2999)**: options spread.
    NO CRV options market. SKIP with evidence.

## The 70+ meta entries (documented skip)

- "Volatility Running X" where X is a running statistic (Sum,
  Product, Max, Min, Range, Median, Quantile, Percentile, Rank,
  Z-Score, Normalized, Standardized, Outlier-Proof, Trimmed, Winsorized,
  Power, Root, Log, Exp, Sigmoid, Tanh, Softplus, ReLU, GELU,
  Mish, Swish): running transforms of the same dead vol series.
  SKIP as meta (same class as t8/t11/t17 skips).
- "Volatility Running X" where X is an options-spread name
  (Straddle, Strangle, Collar, Fence, Box, Iron Condor, Iron
  Butterfly, Ladder): options concepts, no CRV options market.
  SKIP with evidence.
- "Volatility Running X" where X is a market-structure name
  (Market, Venue, Instrument, Contract, Expiry, Strike, Moneyness,
  IV, Surface, Smile, Skew, Curvature, Wings, Butterfly, Condor):
  options/market concepts, no CRV options market or single-asset
  degenerate. SKIP with evidence.
- "Volatility X" where X is a distribution/event name (Weibull,
  Cox, Survival, Hazard, Intensity, Rate, Duration, Count,
  Frequency, Severity, Magnitude, Size, Scale, Location, Shape):
  event-style transforms of the same dead vol series. The base
  series is dead. SKIP as meta.
- "Volatility X" where X is a derivative (Speed, Velocity,
  Acceleration, Jerk, Snap, Higher-Order, Integral, Cumulative):
  derivatives of the same dead vol series. SKIP as meta.

## Genuinely new computable primitives (SWEEP)

- vol_dfa: rolling detrended fluctuation analysis of vol
- vol_emd: rolling empirical mode decomposition proxy of vol
- vol_vmd: rolling variational mode decomposition proxy of vol
- vol_hmm: rolling hidden Markov model proxy of vol (2-state)
- vol_regime: rolling regime state of vol (2-state threshold)
- vol_state: rolling state estimate of vol (Kalman)
- vol_phase: rolling phase of vol (Hilbert)
- vol_cycle: rolling cycle length of vol (autocorr peak)
- vol_season_hod: hour-of-day seasonality of vol
- vol_season_dow: day-of-week seasonality of vol
- vol_season_cal: calendar seasonality of vol (month)
- vol_season_sess: session seasonality of vol (UTC session)
- vol_entropy: rolling entropy of vol changes
- vol_fractal: rolling fractal dimension of vol
- vol_hurst: rolling Hurst exponent of vol
- vol_lyap: rolling Lyapunov exponent proxy of vol
- vol_spectral: rolling spectral concentration of vol
- vol_wavelet: rolling wavelet energy of vol
- vol_kalman: rolling Kalman-filtered vol

## Verdict

- 15 needs-other-data: 9 SWEEP (kline-computable proxies), 6 SKIP
  (options, no CRV market).
- 70+ meta entries: SKIP with evidence.
- ~19 genuinely new primitives: SWEEP.
