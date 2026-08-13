# RESEARCH-NOTES-T14.md : deep research for tranche 14 (2201-2300) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-03 definitions,
> domain knowledge, t12/t13 precedent. 17 needs-other-data + 83
> kline-computable entries in 2201-2300.

## The honest classification

### Options-only entries (NO CRV options market = documented skip)
- 2235-2300 (66 entries): Volatility Running IV, Greeks (gamma,
  theta, vega, delta, rho, vanna, volga, charm, veta, vera, speed,
  zomma, color, ultima, dvegaDvol, ddeltaDvol, dgammaDvol, vomma,
  partials, sensitivities, elasticities), spreads (straddle, strangle,
  collar, fence, box, iron condor, iron butterfly, ratio, backspread,
  ladder, strip, strap, spread, combination, synthetic, conversion,
  reversal, arbitrage, parity, put-call parity, box-spread,
  conversion-reversal, pin), term structure, surface, smile, skew,
  curvature, wings, butterfly, condor, calendar/vertical/horizontal/
  diagonal spreads, pass-through, spillover, contagion, network,
  systemic, marginal, incremental, Shapley.
- RESEARCH: CRV has no liquid options market (Deribit/OKX/Binance
  options do not list CRV, confirmed in t13 research). All greeks,
  IV, and spread entries are not computable for CRV. Same documented
  skip as IV (2114) in t13.
- 2231-2234 (contract, expiry, strike, moneyness): options-only
  meta. Same skip.

### Meta / naming spam (documented skip, base already swept)
- 2226-2230 (market, venue, instrument, session, calendar): meta
  entries. Session/calendar ARE computable (hour-of-day, day-of-week
  effects) and get swept as seasonality cells below. Market/venue/
  instrument are meta.
- 2209-2212 (running entropy, complexity, fractal, hurst): already
  swept in t13 (vol_ent, vol_complex, hurst, fractal cells). Skip as
  duplicates.
- 2219 (running Kalman): already swept in t12 (kalman_z cells). Skip
  as duplicate.

### Genuinely new computable primitives (swept)
- 2201-2208: activation transforms of the vol series: exp, sigmoid,
  tanh, softplus, ReLU, GELU, Mish, Swish. Nonlinear mappings of the
  same vol series. Cheap, swept as z-score cells.
- 2213: DFA (detrended fluctuation analysis): rolling DFA exponent
  on log returns. Computable: for window, cumulative sum, split into
  sub-windows, detrend each (linear fit), RMS of residuals, F(n) vs n
  slope = alpha. Alpha > 0.5 = persistent, < 0.5 = anti-persistent.
- 2214: Lyapunov (needs-other-data, proxy): max Lyapunov exponent
  proxy via divergence of adjacent trajectories: mean log |d(i+1)/d(i)|
  where d = |x[i+1] - x[i]| over window. Simplified proxy, honest
  docstring.
- 2215: wavelet (needs-other-data, proxy): wavelet energy proxy via
  rolling FFT band decomposition (no pywt dependency): energy share
  of high-frequency band (top half of FFT bins) vs low band.
- 2217-2218: EMD/VMD (kline-computable but heavy): honest simplified
  proxy: rolling detrended residual after removing the rolling mean
  and the rolling linear trend (2-mode decomposition proxy). Full
  EMD/VMD is O(window^2) per bar, too heavy for 25k bars x 2 tfs.
- 2220: HMM (kline-computable proxy): 2-state regime classification
  via rolling threshold on vol (state = vol above/below its rolling
  median), then state persistence/transition cells. Simplified
  proxy, honest docstring.
- 2221-2225 (regime, state, phase, cycle, seasonality): regime/state
  = vol regime cells already in t13 (vol_regime). Phase/cycle =
  spectral dominant phase (t13 spectral). Seasonality = hour-of-day
  and day-of-week mean-return cells (genuinely new, computable).

## Signal design (fade-style + regime, range-coin honest)

- act_exp_z_high/low, act_sig_z_high/low, act_tanh_z_high/low,
  act_softplus_z_high/low, act_relu_z_high/low, act_gelu_z_high/low,
  act_mish_z_high/low, act_swish_z_high/low: z-score of the
  transformed vol series > 2 / < -2
- dfa_high: DFA alpha > 0.6 (persistent regime); dfa_low: < 0.4
- lyap_high/low: Lyapunov proxy z-score
- wave_high/low: high-frequency energy share z-score
- emd_resid_high/low: detrended residual vol z-score
- hmm_state_high: vol state = high (above rolling median) and
  persisted 5+ bars; hmm_state_low: low state persisted
- hmm_switch_high/low: state switch count over 20 bars z-score
- season_hod_high/low: hour-of-day mean return z-score (1h only)
- season_dow_high/low: day-of-week mean return z-score (1h only)

## Honest expectations

- The activation transforms are nonlinear remaps of the dead vol
  family: expected dead. DFA/Hurst/Lyapunov measure persistence:
  CRV is a range coin, expected dead. Seasonality is the only
  genuinely new data dimension (time-of-day effects): thin at best.
- 66 options entries documented-skipped: no CRV options market.
- Expected: 0 monsters, thin noise-band positives at most.

## Files
- scripts/tranche14-signals.py : the sweep (opencode-authored)
- results/sweep-t14/tranche14-sweep.csv : ranked cells
- MONSTER-HUNT-FINDINGS-18.md : verdict
