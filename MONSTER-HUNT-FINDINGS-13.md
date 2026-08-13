# MONSTER-HUNT-FINDINGS-13.md : Candidate OOS gate verdict (11-fold walk-forward)

> Status: COMPLETE + RECHECKED (2026-08-13). Pipeline:
> candidate-oos-gate.py, 11-fold walk-forward (60d train / 30d test /
> 30d roll), FROZEN params, no-lookahead shift once, 0.1% RT fee.
> Data: CRV 1h 400d. Results: results/oos-cand/candidate-oos.csv.

## THE VERDICT

**1 of 5 cells REAL under the gate's window-local definition:
zscore&lo_vol. BUT the verdict is definition-dependent: under the
funnel's full-series definition the same cell is net-negative. NOT a
monster. The other 4 candidates are dead.**

| cell | folds | agg | trades | wr | verdict | folds 1-8 |
|------|-------|-----|--------|----|---------|-----------|
| zscore&lo_vol | 7 | +0.62% | 61 | 42.6% | REAL | +0.68% / 35 SURVIVES |
| vol_runz_low | 3 | +0.53% | 19 | 42.1% | NOT-PROVEN | +0.53% / 19 |
| apen_low&hi_vol | 11 | -0.02% | 813 | 46.2% | NOT-PROVEN | +0.19% / 499 |
| apen_low | 11 | -0.67% | 2540 | 43.0% | NOT-PROVEN | -0.44% / 1862 |
| doji3 | 2 | -0.11% | 23 | 39.1% | NOT-PROVEN | -0.11% / 23 |
| vol_runz_low&lo_vol | 0 | NO FOLDS | 0 | - | - | - |

## THE DEFINITION-DEPENDENCE CATCH (independent re-derivation)

The gate computes every signal WINDOW-LOCALLY (zscore, lo_vol median,
entropy, doji detection on each 30d test window). The funnel ranked
cells with FULL-SERIES computation. The two definitions produce
different signals:

- zscore&lo_vol under the gate's window-local definition: REAL
  (+0.62% agg, 61 trades, folds 1-8 +0.68% / 35 trades SURVIVES)
- zscore&lo_vol under the funnel's full-series definition (full 400d
  median for lo_vol): n=148, mean +0.0355%, acc 48.0%, net -0.0645%
  NEGATIVE

The gate's per-fold nets re-derived independently (window-local):
+0.174% -0.007% +0.273% +0.171% -0.075% +0.093% -0.085% (5 positive,
2 negative). The gate's printed per-fold (+0.24% -0.01% +0.27% +0.17%
-0.08% +0.09% -0.07%) differs slightly because the gate builds zscore
on the window slice while the re-derivation used full-series zscore
sliced. Both are no-lookahead; they are different definitions.

The trigger-rate drift is dramatic for absolute-threshold signals:
- apen_low: funnel n=45, gate n=2540 (window-local entropy < 0.1
  fires ~56x more often on 30d windows)
- doji3: funnel n=33, gate n=23 (2 folds only)
- vol_runz_low: funnel n=36, gate n=19 (3 folds only)

## THE HONEST READ

1. **zscore&lo_vol is the first cell to show positive OOS, but it is
   definition-fragile.** Under the deployment-honest definition
   (window-local, what a live system would compute) it is REAL with
   the edge in the EARLY folds (the opposite of the tranche-1 funnel
   pattern, where edge was concentrated in the measured window). Under
   the ranking definition (full-series) it is dead. The verdict
   depends on which definition you trust, so it is NOT a monster.
2. **The other 4 candidates are dead under both definitions.**
   apen_low's gate result (2540 trades, -0.67% agg) is a different
   signal than the funnel ranked (45 trades, +0.248%): the window-
   local entropy threshold fires constantly. The funnel's apen_low
   edge does not survive the gate.
3. **The definitional drift is a real methodological finding.** The
   funnel ranks with full-series stats; the gate tests with window-
   local stats. For z-score signals the drift is small; for absolute
   thresholds it is huge. Future funnels must rank with the SAME
   window-local definitions the gate uses, or the gate verdicts are
   not comparable to the ranking.
4. **The zoo's validated edges remain the only robust edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Next: exact-definition re-test of zscore&lo_vol (window-local
  zscore + window-local lo_vol, full 11 folds, plus a 5m check and
  a longer data check if available). If it holds, it becomes the
  first monster candidate of the hunt, with the caveat that n=61
  is thin and the definition must be frozen.
- The funnel must be re-run with window-local definitions so the
  ranking and the gate agree.
- The 1-year arc continues: the top-1000 sweep is done, the funnel
  is done, the gate is done. The remaining work is the exact-
  definition re-test, then the zoo-edge x regime combos.

## FILES

- scripts/candidate-oos-gate.py : 11-fold gate on candidate cells
- results/oos-cand/candidate-oos.csv : 5 verdicts
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven path.
- The gate's window-local computation is the deployment-honest one;
  the funnel's full-series computation is the ranking shortcut.
  The mismatch is flagged, not hidden.
