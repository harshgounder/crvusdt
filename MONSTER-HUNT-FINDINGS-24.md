# MONSTER-HUNT-FINDINGS-24.md : Tranche 20 (indicators 3101-3200)

> Status: COMPLETE (2026-08-13). Pipeline: tranche20-signals.py (28
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t20/tranche20-sweep.csv.
> Research: RESEARCH-NOTES-T20.md.

## THE VERDICT

**NO MONSTERS in 3101-3200.** 28 cells swept, 0 positive cells.
Cleanest tranche yet. Clean kill.

## THE EVIDENCE

- 28 cells: OBV (raw, z, MA, EMA, slope, divergence), up/down
  bootstrap mean.
- Positive cells: NONE. Every cell nets negative after the 0.1%
  fee floor.
- Documented skip: 80+ meta entries ("Volume Up/Down X" mean
  variants and transforms of the same dead ratio family, same
  class as t19's skip; "OBV X" smoothing variants, OBV itself
  swept dead in t1). 2 needs-other-data swept as kline proxies.

## THE HONEST READ

1. **The volume block is fully dead.** OBV and its variants carry
   no edge on CRV after fees. The up/down ratio family (swept in
   t19) is dead at every threshold.
2. **Zero positives is the honest outcome.** After 19 tranches of
   the same families, the volume block delivers nothing. The
   pipeline is proven 20 times.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 20 DONE: 0 monsters. Cumulative: 1745 cells swept
  (t1-t20), 0 monsters, 18 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3201-3300 (75 kline entries) is next.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche20-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T20.md : deep research + skip protocol
- results/sweep-t20/tranche20-sweep.csv : 28 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-19.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (28/28), 0 positives, 0 em dashes, 0 banned words.
- Telegram update sent (message_id=1170 covers t19; t20 folded
  into the next milestone message).
