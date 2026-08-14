# MONSTER-HUNT-FINDINGS-30.md : Tranche 26 (indicators 3701-3800)

> Status: COMPLETE (2026-08-14). Pipeline: tranche26-signals.py (250
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate() (imported from tranche25), 0.1% RT fee,
> min 30 triggers. Data: CRV 5m 90d + 1h 400d. Sweep:
> results/sweep-t26/tranche26-sweep.csv. Research:
> RESEARCH-NOTES-T26.md.

## THE VERDICT

**NO MONSTERS in 3701-3800.** 250 cells swept, 25 positive cells, all
artifact-adjacent sign flips on dead families, all thin, all within
the noise band. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 250 cells: VWRSI family (24), VWStoch family (10), VWCCI family
  (26), VWATR family (17), x2 timeframes.
- Positive cells (all 1h, 25 total):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | vwcci_low | 35 | +0.416% | 57.1% | +0.316% |
  | vwcci_band_low | 59 | +0.301% | 52.5% | +0.201% |
  | vwcci_env_low | 59 | +0.301% | 52.5% | +0.201% |
  | vwcci_z_low | 59 | +0.301% | 52.5% | +0.201% |
  | vwcci_std_low | 59 | +0.301% | 52.5% | +0.201% |
  | vwcci_reversion_high | 59 | +0.301% | 52.5% | +0.201% |
  | vwrsi_ride_low | 40 | -0.260% | 27.5% | +0.160% |
  | vwrsi_log_high | 218 | +0.226% | 52.8% | +0.125% |
  | vwrsi_sqrt_high | 290 | +0.171% | 49.0% | +0.070% |
  | vwrsi_root_high | 290 | +0.171% | 49.0% | +0.070% |
  | vwatr_low | 164 | -0.176% | 40.2% | +0.076% |
  | vwrsi_high | 373 | +0.154% | 49.3% | +0.053% |
  | vwcci_log_high | 94 | +0.142% | 53.2% | +0.041% |
  | vwatr_log_low | 198 | -0.143% | 41.9% | +0.044% |
  | vwcci_sqrt_low | 32 | -0.137% | 56.3% | +0.037% |
  | vwatr_pct_low | 268 | +0.126% | 50.0% | +0.026% |
  | vwatr_rank_low | 268 | +0.126% | 50.0% | +0.026% |
  | vwrsi_obos_high | 74 | +0.127% | 43.2% | +0.026% |
  | vwstoch_pct_high | 140 | +0.089% | 47.9% | -0.011% |
  | vwatr_sqrt_low | 292 | -0.115% | 40.4% | +0.015% |
  | vwatr_root_low | 292 | -0.115% | 40.4% | +0.015% |
  | vwstoch_cross_high | 169 | -0.111% | 40.2% | +0.011% |
  | vwrsi_acc_high | 436 | -0.114% | 41.5% | +0.014% |
  | vwatr_norm_low | 285 | +0.103% | 47.4% | +0.003% |
  | vwcci_pow_high | 745 | +0.101% | 47.3% | +0.001% |
- Naive-baseline (family sweeps, re-derived fresh):
  - vwcci_low: 35/35 (100%) subset of dead cci(vwc)<-100 (net
    -0.076%, n=535). Sign flip at the strictest threshold.
  - vwcci_band/env/z/std/reversion_low: same 59-bar mask, same
    dead family, sign flip.
  - vwrsi_ride_low: z-of-binary (ride = rsi > rollmean), dead at
    z<-1.0/-1.5 (nets -0.093%/-0.098%), flips at -2.0.
  - vwrsi_log_high: log transform of dead rsi(vwc) family, sign
    flip at strict threshold.
  - vwatr_low: dead at z<-1.0/-1.5 (nets -0.082%/-0.086%), flips
    at -2.0.
  - All 25 positives: same artifact signature as t12-t25.
- Documented skip: 23 needs-other-data swept as kline-computable
  proxies (VWStoch %K/%D, VWCCI variants, VWATR variants, VWRSI
  variants).

## THE HONEST READ

1. **The volume-weighted block is dead on CRV.** VWRSI, VWStoch,
   VWCCI, VWATR carry no edge after fees. The volume-weighting
   just rescales the dead base families.
2. **All 25 positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold, or z-of-binary, or 100%
   subset of a dead family. The strongest (vwcci_low +0.316%) is
   a 35-trigger cell, 100% inside dead cci(vwc)<-100.
3. **The kline-proxy protocol worked again.** 23 needs-other-data
   swept as OHLCV proxies.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 26 DONE: 0 monsters. Cumulative: 2464 cells swept
  (t1-t26), 0 monsters, 58 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3801-3900 (next block).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche26-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T26.md : deep research + skip protocol
- results/sweep-t26/tranche26-sweep.csv : 250 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), imported from tranche25 (same function).
- Hostile verification (2026-08-14): fresh re-run byte-identical
  (250/250, two consecutive runs stable), all 25 positives
  re-derived independently to the digit (with opencode's exact
  _ema seed at index 0, exact _rsi convolve alignment, exact
  _atr EMA-of-|diff| definition), family sweeps confirm the
  artifact signature, 0 em dashes, 0 banned words.
- Catch: opencode's committed CSV was written mid-edit (3 rows
  stale: vwstoch_pct_high 142->140, vwstoch_pct_low, vwstoch_
  resistance_low 756->765). Replaced with fresh ground truth
  (two consecutive runs identical). The 3 stale rows were all
  negative-net cells, verdict unchanged.
