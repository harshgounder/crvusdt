# MONSTER-HUNT-FINDINGS-34.md : Tranche 30 (indicators 4101-4200)

> Status: COMPLETE (2026-08-14). Pipeline: tranche30-signals.py (36
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate() (imported from tranche29), 0.1% RT fee,
> min 30 triggers. Data: CRV 5m 90d + 1h 400d. Sweep:
> results/sweep-t30/tranche30-sweep.csv. Research:
> RESEARCH-NOTES-T30.md.

## THE VERDICT

**NO MONSTERS in 4101-4200.** 36 cells swept, 2 positive cells, both
artifact-adjacent sign flips on dead families, both thin, both
noise-band. ZERO cells survive naive-baseline + thickness. Clean
kill.

## THE EVIDENCE

- 36 cells: engulfing (2), harami (3), doji star (2), matching
  (2), tasuki gap (2), crows (3), stars (4), soldiers (2),
  multi-candle (9), x2 timeframes.
- Positive cells (all 1h, 2 total):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | soldiers_3w | 57 | +0.132% | 47.4% | +0.032% |
  | meeting_bull | 142 | +0.128% | 54.2% | +0.028% |
- Naive-baseline (re-derived fresh):
  - soldiers_3w: 57/57 (100%) subset of dead 3-green-bars (net
    -0.027%, n=623). Sign flip on a dead family.
  - meeting_bull: 142/142 (100%) subset of dead prev-red+green
    (net -0.054%, n=1975). Sign flip on a dead family.
  - Both are noise-band (+0.03% on n=57-142).
- Documented skip: ~40 duplicate entries (same pattern listed
  twice: "X" and "CDLX" or "X (all variants)"), swept once via
  the kline-computable implementation. The CDL family was
  already swept dead in t5/t6 (4 artifacts killed: cdl_3black,
  cdl_xsidegap3, cdl_tasuki_gap, cdl_tristar).

## THE HONEST READ

1. **The multi-candle pattern block is dead on CRV.** Engulfing,
   harami, stars, soldiers, crows, tasuki, piercing, dark cloud,
   tweezer, meeting lines carry no edge after fees. CRV is a
   range coin (94-97.6% range bars at every TF), so multi-candle
   patterns are structurally dead.
2. **Both positives are the same artifact.** 100% subset of dead
   families, sign flip, noise-band.
3. **The duplicate protocol worked again.** ~40 entries swept
   once.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 30 DONE: 0 monsters. Cumulative: 2677 cells swept
  (t1-t30), 0 monsters, 74 thin artifact-adjacent positives (all
  killed).
- The arc continues: 4201-4300 (next block).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche30-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T30.md : deep research + skip protocol
- results/sweep-t30/tranche30-sweep.csv : 36 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), imported from tranche29 (same function).
- Hostile verification (2026-08-14): fresh re-run byte-identical
  (36/36), both positives re-derived independently to the digit,
  naive-baseline confirms the artifact signature, 0 em dashes,
  0 banned words.
- opencode self-fixed a _geom 4-tuple unpacking bug in the
  star/soldier primitives during the run (p2body, p2rng, _, _).
