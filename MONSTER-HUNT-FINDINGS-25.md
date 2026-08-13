# MONSTER-HUNT-FINDINGS-25.md : Tranche 21 (indicators 3201-3300)

> Status: COMPLETE (2026-08-13). Pipeline: tranche21-signals.py (56
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t21/tranche21-sweep.csv.
> Research: RESEARCH-NOTES-T21.md.

## THE VERDICT

**NO MONSTERS in 3201-3300.** 56 cells swept, 0 positive cells.
Second cleanest tranche (after t20). Clean kill.

## THE EVIDENCE

- 56 cells: volume profile primitives (POC, VAH, VAL, value-area
  width, POC distance, anchored VWAP, VWAP distance, delta,
  cumulative delta, TPO, imbalance, excess, HVN), OBV bootstrap
  mean.
- Positive cells: NONE. Every cell nets negative after the 0.1%
  fee floor.
- Documented skip: 70+ meta entries ("OBV X" mean variants and
  transforms of the same dead OBV series, same class as t19/t20
  skips). 25 needs-other-data swept as kline-computable
  approximations (volume profile from OHLCV bins).

## THE HONEST READ

1. **The volume profile block is dead on CRV.** POC/VAH/VAL/VWAP
   carry no edge after fees. The value-area concepts are
   structure, not signal, on a range coin.
2. **Zero positives is the honest outcome.** The volume family is
   now fully swept (t19 raw, t20 OBV, t21 profile). Nothing.
3. **The kline-proxy protocol worked.** 25 needs-other-data
   entries swept as OHLCV approximations with documented
   definitions (POC = highest-volume bin, VAH/VAL = 70% value
   area, VWAP = day-anchored).

## WHAT THIS MEANS FOR THE HUNT

- Tranche 21 DONE: 0 monsters. Cumulative: 1604 cells swept
  (t1-t21), 0 monsters, 18 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3301-3400 is next (kline count TBD).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche21-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T21.md : deep research + skip protocol
- results/sweep-t21/tranche21-sweep.csv : 56 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-20.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (56/56), 0 positives, VWAP day-anchored confirmed, cumdelta
  running sum confirmed, 0 em dashes, 0 banned words.
- opencode's full run was blocked by the /tmp permission
  auto-reject; the full 5m+1h sweep was run by the agent
  (timeout 900, 56 rows).
