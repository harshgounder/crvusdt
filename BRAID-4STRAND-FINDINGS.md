# BRAID-4STRAND-FINDINGS.md — Phase 5: 4-strand braid, measured and killed

> Status: COMPLETE (2026-08-13). TOPOLOGY-NEXT-PLAN Phase 5 (the
> measure-it-anyway, 10%-confidence item). Script: scripts/braid-4strand.py.

## THE IDEA (from TOPOLOGY-NEXT-PLAN)

4 synchronized coins (CRV/BICO/HOME/BEAT) 5m closes = 4 strands of a
braid in B4. Strands cross when the rank order of the 4 closes changes
between consecutive bars; each adjacent transposition = a braid generator.
Features over the trailing 25x5m window:
  cross_rate — crossings / (bars-1): rank-order churn rate
  gen_imb    — signed generator imbalance (direction bias of crossings)
  red_len    — reduced word length / raw length (LIGHT reduction: adjacent
               s_i s_i^-1 cancellation only)

## THE HONEST RESULT — 3/3 KILL

| Feature | CRV | BICO | HOME | BEAT | Mono | Verdict |
|---|---|---|---|---|---|---|
| cross_rate | 50.6/46.4/43.9 | 48.7/52.2/44.2 | 57.3/49.5/49.6 | 57.2/52.1/56.5 | 1/4 | KILL |
| gen_imb | same as cross_rate | — | — | — | 1/4 | KILL (dup) |
| red_len | 49.1/47.4/44.5 | 50.4/49.3/45.4 | 55.7/50.5/50.1 | 56.8/55.0/54.1 | 4/4* | KILL (const) |

*red_len shows monotone 4/4 but the feature is CONSTANT (std=0, unique=1):
light_reduce never reduces any word (0/2000 sampled). The "monotone" is a
rank-split artifact on a constant array — NOT a signal. Honest verdict:
dead feature, KILL.

## DEGENERACIES FOUND (recheck 2026-08-13, self-review)

1. **gen_imb duplicates cross_rate**: corr 0.9995, and 1321200 + signs vs
   262944 − signs across all words → the word is dominated by a single
   sign pattern (the same generator sequence 1,1,2,1,1,... repeats), so
   gen_imb is a monotone transform of cross_rate, not an independent
   measurement. Identical lift tables on every coin confirm it.
2. **red_len constant**: the B4 word rarely contains adjacent inverse pairs
   (s_i s_i^-1), so light reduction never fires; red_len ≡ 1.0. The
   feature as implemented is uninformative by construction.
3. **cross_rate is real but flat**: the only independent measurement;
   1/4 monotone, and the direction is inconsistent (CRV down-monotone,
   BICO/HOME/BEAT non-monotone). The 10% prior is confirmed — braid
   complexity carries no next-bar signal on ALL-DOWN bars.

## WHAT THIS MEANS

- Phase 5 gate: **FAIL as expected** (10% confidence item). Braid = dead.
- The knot-family prior (braid, writhe) is now measured TWICE (Phase 1
  knot DEAD, Phase 5 braid KILL) — both dead. No further knot-theoretic
  features are worth a build.
- ALL-DOWN+UP-VOL (55.3% OOS) remains the ONLY surviving pattern. Phase 3
  (OFI, EXACT mode) and the quantum ideas (#24-26) are the remaining
  live bets.

## FILES

- scripts/braid-4strand.py — the harness (timestamp-intersected
  alignment; rank-based tertiles; degeneracy guards)
