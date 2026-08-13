# MONSTER-HUNT-FINDINGS-19.md : Tranche 15 (indicators 2301-2400)

> Status: COMPLETE (2026-08-13). Pipeline: tranche15-signals.py (161
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t15/tranche15-sweep.csv.
> Research: RESEARCH-NOTES-T15.md (86 needs-other-data entries,
> ~70 reclassified as kline-computable).

## THE VERDICT

**NO MONSTERS in 2301-2400.** 161 cells swept (5m + 1h), 1 positive
cell (1h midas_z_low, net +0.018%), a sign flip on a dead family at
the strictest threshold, within the noise band. ZERO cells survive
naive-baseline + thickness. Clean kill.

## THE EVIDENCE

- 161 cells: 6 volatility estimators (Parkinson, Garman-Klass, GKYZ,
  Rogers-Satchell, Yang-Zhang, High-Low), 22 realized measures (RV,
  bipower, tripower, multipower, quarticity, quinticity, skew,
  kurtosis, jump variation, continuous variation, signed jumps,
  semivariance, jump intensity/size/direction/asymmetry, tail,
  extreme, co-volatility, vol-of-vol), 5 vol models (EWMA, GARCH,
  HAR, MIDAS, filtered), 11 transforms (power, root, log, exp,
  sigmoid, tanh, softplus, ReLU, GELU, Mish, Swish).
- Positive cell:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h midas_z_low | 161 | -0.118% | 42.2% | +0.018% |
- Naive-baseline (family sweep, re-derived fresh):
  - midas_z_low: z < -1.0 nets -0.092% (n=2067), z < -1.5 nets
    -0.090% (n=675), only z < -2.0 flips to +0.018%. Sign-flip-on-
    dead-family artifact, same signature as every previous positive.
    +0.018% is 1.8 basis points: noise.
- Documented reclassification: the catalog labeled ~70 of these
  needs-other-data, but the realized-vol family is computed from
  klines. All swept as kline proxies with the standard literature
  formulas (Parkinson 1980, Garman-Klass 1980, Rogers-Satchell
  1991, Yang-Zhang 2000, Andersen/Bollerslev/Diebold realized
  measures).
- Documented skips: options-only tail (2394-2400: IV, greeks, term
  structure, surface, smile, skew, curvature vol): no CRV options
  market. Duplicates of t13/t14 cells (entropy, complexity, fractal,
  Hurst, DFA, Lyapunov, spectral, wavelet, EMD, VMD, Kalman, HMM,
  regime, state, phase, cycle, seasonality, calendar, session vol).

## THE HONEST READ

1. **The realized-vol family is dead on CRV, like every vol family
   before it.** Better estimators (Yang-Zhang, GKYZ), jump
   statistics, vol models (GARCH, HAR, MIDAS): zero net edge after
   fees. The jump cells are the genuinely new primitives and they
   are dead: CRV is a range coin, jumps are rare and carry no
   standalone edge.
2. **The catalog's needs-other-data label was wrong for ~70
   entries.** Documented reclassification: the realized-vol family
   is kline-computable. This matters for the rest of the arc: many
   "needs-other-data" labels in 2401+ are likely the same
   conservative misclassification.
3. **opencode workflow proven a fourth time.** 161 cells, 0 errors,
   self-fixed a HAR rolling-OLS slicing bug, hostile verification
   passed (9/9, fresh re-run byte-identical, midas_z_low re-derived
   to the digit).

## WHAT THIS MEANS FOR THE HUNT

- Tranche 15 DONE: 0 monsters. Cumulative: 1232 cells swept (t1-t15),
  0 monsters, 10 thin artifact-adjacent positives (all killed).
- The arc continues: 2001-11312 in tranches of 100. Next: 2401-2500.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche15-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T15.md : deep research + reclassification
- results/sweep-t15/tranche15-sweep.csv : 161 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-14.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (161/161), midas_z_low re-derived independently to the digit
  (n=161, +0.018%), family sweep confirms the artifact signature,
  0 em dashes, 0 banned words.
- opencode's HAR rolling-OLS slicing bug: caught, fixed, re-verified.
