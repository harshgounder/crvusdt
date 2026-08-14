# MONSTER-HUNT-FINDINGS-31.md : Tranche 27 (indicators 3801-3900)

> Status: COMPLETE (2026-08-14). Pipeline: tranche27-signals.py (199
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate() (imported from tranche26), 0.1% RT fee,
> min 30 triggers. Data: CRV 5m 90d + 1h 400d. Sweep:
> results/sweep-t27/tranche27-sweep.csv. Research:
> RESEARCH-NOTES-T27.md.

## THE VERDICT

**NO MONSTERS in 3801-3900.** 199 cells swept, 6 positive cells, all
artifact-adjacent sign flips on dead families, all thin, all within
the noise band. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 199 cells: VWATR family (10), VWBoll family (12), VWKelt family
  (12), VWDon family (12), VWST family (6), VWPSAR family (8),
  Elder's Volume (1), x2 timeframes.
- Positive cells (all 1h, 6 total):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | vwpsar_momconf_low | 72 | -0.243% | 40.3% | +0.144% |
  | vwpsar_regime_low | 72 | -0.243% | 40.3% | +0.144% |
  | vwkelt_breakout_low | 88 | +0.158% | 58.0% | +0.058% |
  | vwatr_ride_low | 159 | +0.126% | 47.2% | +0.026% |
  | vwdon_reversion_high | 385 | +0.107% | 47.5% | +0.007% |
  | vwdon_z_low | 385 | +0.107% | 47.5% | +0.007% |
- Naive-baseline (family sweeps, re-derived fresh):
  - vwpsar_momconf_low/regime_low: z-of-sar-product (sar x
    momconf), sign flip at strict threshold.
  - vwkelt_breakout_low: z-of-binary (c > upper), sign flip.
  - vwatr_ride_low: z-of-binary (atr > rollmean), sign flip.
  - vwdon_reversion_high/vwdon_z_low: double-z of %D, dead at
    z>1.0/-0.094%, z>1.5/-0.073%, z>2.0/-0.064%, flips at -2.0.
  - All 6 positives: same artifact signature as t12-t26.
- Documented skip: 45 needs-other-data swept as kline-computable
  proxies (VWBoll %B/Bandwidth/Squeeze, VWKelt %K, VWDon %D,
  VWST Band/Flip/Duration, VWPSAR variants, Elder's Volume
  variants).

## THE HONEST READ

1. **The volume-weighted band/trend block is dead on CRV.** VWBoll,
   VWKelt, VWDon, VWST, VWPSAR, Elder's Volume carry no edge after
   fees. The volume-weighting just rescales the dead base families.
2. **All 6 positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold, or z-of-binary, or double-z.
3. **The kline-proxy protocol worked again.** 45 needs-other-data
   swept as OHLCV proxies.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 27 DONE: 0 monsters. Cumulative: 2663 cells swept
  (t1-t27), 0 monsters, 64 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3901-4000 (next block).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche27-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T27.md : deep research + skip protocol
- results/sweep-t27/tranche27-sweep.csv : 199 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), imported from tranche26 (same function).
- Hostile verification (2026-08-14): fresh re-run byte-identical
  (199/199), all 6 positives re-derived independently to the
  digit (with opencode's exact _kelt/_donch/_psar definitions and
  the double-z registry wiring), family sweeps confirm the
  artifact signature, 0 em dashes, 0 banned words.
- Double-z note: the registry wraps every primitive with
  _thr_high/_thr_low which apply zscore() on top of the
  primitive's own _roll_z. This is the same wiring as t23's
  mfi_z_high. Verified exact with the double-z chain.
