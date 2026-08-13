# MONSTER-HUNT-FINDINGS-22.md : Tranche 18 (indicators 2901-3000)

> Status: COMPLETE (2026-08-13). Pipeline: tranche18-signals.py (60
> cells, opencode-authored + 3 agent fixes, hostile-verified).
> No-lookahead shift enforced once in evaluate(), 0.1% RT fee, min 30
> triggers. Data: CRV 5m 90d + 1h 400d. Sweep:
> results/sweep-t18/tranche18-sweep.csv. Research:
> RESEARCH-NOTES-T18.md.

## THE VERDICT

**NO MONSTERS in 2901-3000.** 60 cells swept, 2 positive cells
(vol_wavelet_high, vol_wavelet_low), both artifact-adjacent sign
flips on dead families, both thin, both within the noise band.
ZERO cells survive naive-baseline + thickness. Clean kill.

## THE EVIDENCE

- 60 cells: DFA, EMD proxy, VMD proxy, HMM proxy, regime, Kalman
  state, Hilbert phase, cycle length, seasonality (hod/dow/cal/
  sess), entropy, fractal, Hurst, Lyapunov proxy, spectral
  concentration, wavelet energy, Kalman-filtered vol.
- Positive cells:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h vol_wavelet_high | 292 | -0.125% | 42.1% | +0.025% |
  | 1h vol_wavelet_low | 75 | +0.199% | 49.3% | +0.099% |
- Naive-baseline (family sweeps, re-derived fresh):
  - vol_wavelet_high: wavelet z > 1.0 nets -0.097% (n=2280), z > 1.5
    nets -0.079% (n=845), only z > 2.0 flips to +0.025%.
    Sign-flip-on-dead-family artifact.
  - vol_wavelet_low: wavelet z < -1.0 nets -0.081% (n=2056), z < -1.5
    nets -0.067% (n=307), only z < -2.0 flips to +0.099%.
    Same artifact. n=75 is the thinnest positive yet.
- Documented skip: 70+ meta entries ("Volatility Running X" running
  transforms, derivatives, event-style transforms of the same dead
  vol series; same class as t8/t11/t17 skips). 6 needs-other-data
  skips (options concepts, no CRV options market). 9 needs-other-
  data swept as kline-computable proxies.

## THE HONEST READ

1. **The vol-running block is the same dead family.** Every metric
   here is a transform of the vol20 series swept dead in t12-t17.
2. **Both positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold. vol_wavelet_low at +0.099%
   is the strongest artifact yet but n=75 is the thinnest positive
   yet, and acc 49.3% is coin-flip.
3. **The skip protocol worked again.** 70+ meta entries documented,
   9 needs-other-data swept as proxies, 6 skipped with evidence.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 18 DONE: 0 monsters. Cumulative: 1476 cells swept
  (t1-t18), 0 monsters, 15 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3001-3300 (272 kline entries) is the next
  kline-heavy block.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche18-signals.py : the sweep (opencode-authored +
  3 agent fixes: seasonal timestamps, DFA vectorization, Hurst/
  Lyapunov vectorization)
- RESEARCH-NOTES-T18.md : deep research + skip protocol
- results/sweep-t18/tranche18-sweep.csv : 60 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-17.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (60/60), both positives re-derived independently to the digit
  (vol_wavelet_high n=292/+0.025%, vol_wavelet_low n=75/+0.099%),
  family sweeps confirm the artifact signature, 0 em dashes, 0
  banned words.
- Agent fixes: (1) _seasonal was stride-subsampling (win[b::bins])
  instead of time-of-day grouping, patched to use real kline
  timestamps; (2) DFA was 40s/signal (per-segment polyfit),
  vectorized to 4s/signal; (3) Hurst/Lyapunov were O(n^2) Python
  loops, vectorized. The first full run hit the 2400s timeout
  mid-5m; after vectorization the full sweep runs in ~10 min.
