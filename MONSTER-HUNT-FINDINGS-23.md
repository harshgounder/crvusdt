# MONSTER-HUNT-FINDINGS-23.md : Tranche 19 (indicators 3001-3100)

> Status: COMPLETE (2026-08-13). Pipeline: tranche19-signals.py (44
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t19/tranche19-sweep.csv.
> Research: RESEARCH-NOTES-T19.md.

## THE VERDICT

**NO MONSTERS in 3001-3100.** 44 cells swept, 3 positive cells
(vol_updown_ratio_low, vol_updown_z_low, vol_updown_std_low), all
artifact-adjacent sign flips on dead families, all thin, all within
the noise band. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 44 cells: up/down volume (up, down, ratio, diff, z, percentile,
  rank, normalized, standardized, log), bootstrap mean.
- Positive cells:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h vol_updown_ratio_low | 241 | +0.163% | 54.4% | +0.062% |
  | 1h vol_updown_z_low | 211 | -0.108% | 41.7% | +0.009% |
  | 1h vol_updown_std_low | 211 | -0.108% | 41.7% | +0.009% |
- Naive-baseline (family sweeps, re-derived fresh):
  - vol_updown_ratio_low: ratio z < -1.0 nets -0.076% (n=2264),
    z < -1.5 nets -0.088% (n=875), only z < -2.0 flips to +0.062%.
    Sign-flip-on-dead-family artifact. 85% overlap with the dead
    ratio<1 family (net -0.094%, n=4976).
  - vol_updown_z_low and vol_updown_std_low: same series (z-score
    and standardized of the same ratio), same artifact, thinner
    (+0.009%, n=211).
- Documented skip: 90+ meta entries ("Volume X" mean variants and
  transforms of the same dead volume series; same class as t11's
  "Running MeanX" naming spam). 1 needs-other-data swept (bootstrap
  mean).

## THE HONEST READ

1. **The volume block is the same dead family.** Every metric here
   is a transform of the volume series, which is a transform of the
   same klines swept dead in t1-t18.
2. **All 3 positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold. vol_updown_ratio_low at
   +0.062% with acc 54.4% is the strongest-looking artifact yet,
   but the family is dead at every looser threshold and 85% of its
   triggers are inside the dead ratio<1 family.
3. **The skip protocol worked again.** 90+ meta entries documented,
   1 needs-other-data swept as a kline proxy.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 19 DONE: 0 monsters. Cumulative: 1520 cells swept
  (t1-t19), 0 monsters, 18 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3101-3200 (98 kline entries) is next.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche19-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T19.md : deep research + skip protocol
- results/sweep-t19/tranche19-sweep.csv : 44 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-18.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (44/44), all 3 positives re-derived independently to the digit,
  family sweeps confirm the artifact signature, 0 em dashes, 0
  banned words.
- Telegram update sent (message_id=1170).
