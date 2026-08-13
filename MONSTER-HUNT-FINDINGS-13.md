# MONSTER-HUNT-FINDINGS-13.md : Candidate OOS gate verdict (11-fold walk-forward)

> Status: COMPLETE + RECHECKED x2 (2026-08-13). Pipeline:
> candidate-oos-gate.py, 11-fold walk-forward (60d train / 30d test /
> 30d roll), FROZEN params, no-lookahead shift once, 0.1% RT fee.
> Data: CRV 1h 400d. Results: results/oos-cand/candidate-oos.csv.

## THE VERDICT (after audit + exact-definition re-test)

**1 of 6 cells REAL + SURVIVES under the corrected definitions:
apen_low&hi_vol. BUT it is a different signal than the funnel's thin
apen_low: window-local entropy fires ~1049 trades, not 33. The
funnel's thin candidates are all dead at the gate. NOT a monster.**

| cell | folds | agg | trades | wr | verdict | folds 1-8 |
|------|-------|-----|--------|----|---------|-----------|
| apen_low&hi_vol | 11 | +0.19% | 1049 | 43.7% | REAL | +0.21% / 774 SURVIVES |
| zscore&lo_vol | 4 | +0.67% | 21 | 33.3% | NOT-PROVEN | +0.12% / 5 |
| vol_runz_low | 3 | +0.53% | 19 | 42.1% | NOT-PROVEN | +0.53% / 19 |
| vol_runz_low&lo_vol | 3 | +0.53% | 19 | 42.1% | NOT-PROVEN | +0.53% / 19 |
| apen_low | 11 | -0.67% | 2540 | 43.0% | NOT-PROVEN | -0.44% / 1862 |
| doji3 | 2 | -0.11% | 23 | 39.1% | NOT-PROVEN | -0.11% / 23 |

## THE AUDIT (3 real bugs found and fixed)

1. **vol_hi middle-band bug (candidate-funnel.py)**: the volume
   tercile loop labeled the MIDDLE band (p33..p67) as 1 = "high".
   vol_hi covered ~80% of bars instead of the top third. Fixed:
   middle band now labeled 2, vol_hi = top third only. Funnel
   re-run: 27 cells (was 28), apen_low&hi_vol dropped below the
   30-trigger floor (was +0.217% n=33 under the buggy mask).
2. **Gate lo_vol definition drift (candidate-oos-gate.py)**: the
   gate used ATR-based lo_vol (atr_c < median*0.8) while the funnel
   used volume-percentile lo_vol. The old zscore&lo_vol REAL verdict
   was under the ATR definition, NOT the funnel's. Fixed: gate now
   uses the funnel's exact volume-percentile definition. Re-test:
   zscore&lo_vol flipped to NOT-PROVEN (21 trades, folds 1-8 +0.12%
   / 5 trades).
3. **Summary SURVIVES check bug (candidate-oos-gate.py)**: the
   summary line checked `oos_agg > 1.0` but oos_agg is stored as a
   RETURN (agg-1), so the check was always false. apen_low&hi_vol
   printed SURVIVES per-cell but the summary said 0/6. Fixed:
   `oos_agg > 0.0`. Re-run: SURVIVES 1/6, matches per-cell.

## THE HONEST READ

1. **apen_low&hi_vol is REAL under window-local definitions, but it
   is NOT the funnel's apen_low.** The funnel ranked apen_low
   (full-series entropy < 0.1, n=45, +0.248%). The gate tests
   window-local entropy < 0.1 AND volume-hi, which fires 1049 times.
   The gate validated a broad regime signal, not the thin candidate.
   The thin apen_low itself is dead at the gate (2540 trades under
   window-local entropy, -0.67% agg).
2. **The funnel's 3 thin candidates are all dead at the gate.**
   apen_low (window-local: -0.67% agg), doji3 (2 folds, -0.11%),
   vol_runz_low (19 trades, below the 30 floor). Same as the
   tranche-1 funnel: in-sample thin positives do not survive.
3. **The definitional drift is the real finding.** Full-series vs
   window-local computation changes trigger rates by 10-50x for
   absolute-threshold signals (entropy < 0.1: 45 vs 2540 trades).
   The funnel must rank with the SAME window-local definitions the
   gate uses, or the gate verdicts are not comparable to the
   ranking. This is now fixed in the gate; the funnel still ranks
   full-series.
4. **The zoo's validated edges remain the only robust edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- The top-1000 sweep + candidate funnel + gate are DONE. 0 monsters.
- apen_low&hi_vol (window-local) is a candidate for the monster
  registry ONLY if it survives a fresh-data re-test (it was found
  and tested on the same 400d window). The honest next step: run
  it on the next 30-60d of fresh data as it accrues, or on a
  different coin's 400d.
- The funnel must be re-run with window-local definitions so the
  ranking and the gate agree. That is the pending fix.
- The 1-year arc continues: zoo-edge x regime combos (the tranche-1
  funnel showed z_low+vol_exp pair&trend +0.48% IS, died at gate).

## FILES

- scripts/candidate-oos-gate.py : 11-fold gate on candidate cells
- scripts/candidate-funnel.py : funnel (vol_hi bug fixed)
- results/oos-cand/candidate-oos.csv : 6 verdicts
- results/funnel-cand/candidate-funnel.csv : 27 cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven path.
- The gate's window-local computation is the deployment-honest one;
  the funnel's full-series computation is the ranking shortcut.
  The mismatch is flagged, not hidden.
- Audit re-derived every number from ground truth (code + CSVs),
  not from prior summaries.
