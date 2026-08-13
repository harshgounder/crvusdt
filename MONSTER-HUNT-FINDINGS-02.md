# MONSTER-HUNT-FINDINGS-02.md — Tranche 1 verdict (indicators 1-100)

> Status: COMPLETE (2026-08-13). The full pipeline ran end to end on
> tranche 1: classify -> prune -> screen -> param sweep -> combo funnel
> -> OOS gate. Honest verdict: NO MONSTERS FOUND in tranche 1.

## THE PIPELINE (all committed, all verified)

| Stage | Script | Result | Commit |
|---|---|---|---|
| Limits matrix | limits-matrix.py | 6 TF x 90d, verified vs LIMITS-FUNCTION-FINDINGS | 8b4a744 |
| Catalog classify | catalog-classify.py | 5,682 computable / 2,628 needs-data / 3,002 not-signal | e78d9a5 |
| Prune top-1000 | catalog-prune.py | 1,000 triple-checked (dedup 456, composite 295, stratified) | 6c51a96 |
| Tranche-1 screen | indicator-screen.py | 42/100 mapped, 222 cells, no edge at defaults | 4bf45e1 |
| Param sweep | param-sweep.py | 439 cells, top: z_high 1h +0.275% net (n=58) | d6b0594 |
| Combo funnel | combo-funnel.py | 1,207 cells, top: z_low+vol_exp pair&trend +0.48% (n=40) | ebec743 |
| OOS gate | funnel-oos-gate.py | 0/8 REAL, 0/8 SURVIVES | 5129e6a |

## THE VERDICT

**0/8 funnel survivors passed the 11-fold OOS gate.** The in-sample
monsters died exactly where the zoo's did: the edge was concentrated in
the last 3 folds (the 90d window the funnel measured on), and folds 1-8
(true OOS, data the funnel never saw) are flat or too thin.

Per-fold evidence (z_low+vol_exp pair&trend, the best in-sample cell):
  +2.48% +1.00% -0.04% +0.02%  -> folds 1-8 agg +2.48% but only 9 trades
The +2.48% is ONE fold with 9 trades. That is noise, not edge.

## THE HONEST READ

1. **The multiple-testing wall is real and measured.** 1,207 funnel cells
   at 5% FP = ~60 expected spurious hits. The top cells were exactly that:
   spurious. The OOS gate is not optional, it is the whole point.
2. **The pipeline works.** Every stage ran, every number was verified,
   the lookahead bug was caught and fixed, and the gate delivered an
   honest kill. This is the machine the user asked for; tranche 1 just
   found nothing in it.
3. **The zoo's validated edges remain the only real edges**: CRV 1h
   candle3/rsi_fade/zscore/WR14 (ZOO-WALK-FORWARD-FINDINGS.md). The
   funnel did not find new ones in indicators 1-100.
4. **What this means for the hunt**: tranche 1 was the calibration run.
   The engine is proven. Tranches 2-10 (indicators 101-1000) run the same
   pipeline. The 1-year arc stands: most tranches will find nothing, a
   few will find candidates, and only OOS survivors become monsters.

## BUGS CAUGHT (verification culture, all fixed)

- hi_time/lo_time proxy artifact in phase 1 (fixed 8b4a744)
- tradeable fraction OR-definition inflation (fixed 8b4a744)
- catalog-classify keyword false-positives (fixed e78d9a5)
- param-sweep LOOKAHEAD: cross/obv families unshifted, fake 89% acc
  (fixed d6b0594, shift enforced once in evaluate())

## FILES

- results/sweep/param-sweep.csv — 439 ranked cells
- results/funnel/combo-funnel.csv — 1,207 ranked cells
- results/oos/funnel-oos.csv — the gate verdicts
- scripts/: limits-matrix.py, catalog-classify.py, catalog-prune.py,
  indicator-screen.py, param-sweep.py, combo-funnel.py, funnel-oos-gate.py

## NEXT

Tranche 2 (indicators 101-200): same pipeline. The screen mapping needs
more primitives (currently 42/100 mapped) — the indicator library grows
as tranches progress.
