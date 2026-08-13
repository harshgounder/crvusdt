# MONSTER-HUNT-FINDINGS-09.md — Tranche 8 verdict (indicators 701-800)

> Status: COMPLETE (2026-08-13). Pipeline: tranche8-signals.py
> (22 signals x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t8/tranche8-sweep.csv (44 cells).

## THE VERDICT

**NO MONSTERS in indicators 701-800.** 44 cells swept. ALL 44
net-negative after 0.1% RT fees. First tranche with zero positive
cells.

| best cell | n | lift | acc | net |
|-----------|---|------|-----|-----|
| lyap_low 1h | 601 | +0.062% | 46.4% | -0.038% |

## THE EVIDENCE

- 5m: all 22 cells net -0.08% to -0.10% (fee floor, as established)
- 1h: all 22 cells net -0.038% to -0.10%
- Families swept: Lempel-Ziv complexity, KL divergence vs uniform,
  L-estimator MA, L-moment mean, Lanczos/logistic weighted MAs,
  Lehmer power means (p=0 harmonic, p=2 contraharmonic), LSMA,
  LWMA, finite-time Lyapunov estimate
- SKIPPED honestly: 80 "MA cross X filter" meta-entries (721-800).
  Base signal is the MA cross, already swept in tranche 1
  (sma_cross_up/down, dead). The "filter" suffix is a meta-layer
  (fee, drawdown, ML, Bayesian, etc.) that requires backtest
  infrastructure, not a kline primitive. Sweeping 80 copies of a
  dead base signal would be theater.

## THE HONEST READ

1. **Tranche 8 = same verdict as tranches 1-7: nothing real.**
   The 701-800 bucket is complexity measures, exotic means, and
   weighted MAs. None carry a net edge on CRV after fees. Zero
   positive cells is the cleanest kill yet.
2. **The exotic-mean hypothesis is closed.** Lehmer power means,
   L-estimators, L-moments, Lanczos/logistic weights: all produce
   the same z-score shape as the tranche-1 zscore (dead). The
   smoothing choice does not create edge on CRV.
3. **The pipeline is proven an eighth time.** 22 new primitives
   mapped, no-lookahead enforced, fees applied, honest kill
   delivered. One dtype bug fixed (lwma int weights).
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-8 (indicators 1-800): 0 monsters, 3 thin candidates
  (vol_runz_low 1h short, apen_low 1h long, 3-doji compression 1h
  long), 3 artifacts exposed, 2 hypotheses closed (novel-signal
  bucket, exotic-mean bucket).
- Tranche 9 (801-900) continues into the M/N/O families: MACD
  variants, momentum, moving-average families, and the first
  order-flow-adjacent signals.
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche8-signals.py — 22 new primitives + signals
- results/sweep-t8/tranche8-sweep.csv — 44 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3/4/5/6/7 path.
- lwma fixed: np.arange weights cast to float before division.
