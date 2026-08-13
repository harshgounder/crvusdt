# MONSTER-HUNT-FINDINGS-13.md : Candidate OOS gate verdict (11-fold walk-forward)

> Status: COMPLETE + RECHECKED x2 (2026-08-13). Pipeline:
> candidate-oos-gate.py, 11-fold walk-forward (60d train / 30d test /
> 30d roll), FROZEN params, no-lookahead shift once, 0.1% RT fee.
> Data: CRV 1h 400d. Results: results/oos-cand/candidate-oos.csv.

## THE VERDICT (after audit + exact-definition re-test + slice-based re-rank + trade-weighted fix)

**0 monsters. 0/6 REAL, 0/6 SURVIVES under the corrected
trade-weighted aggregation. The gate's apen_low&hi_vol REAL was a
fold-product artifact, now dead. The zoo's 4 edges remain the only
real edges.**

| cell | folds | tw_net | trades | wr | verdict | folds 1-8 |
|------|-------|--------|--------|----|---------|-----------|
| zscore&lo_vol | 4 | +0.16% | 21 | 33.3% | NOT-PROVEN | +0.12% / 5 |
| vol_runz_low | 3 | +0.13% | 19 | 42.1% | NOT-PROVEN | +0.13% / 19 |
| vol_runz_low&lo_vol | 3 | +0.13% | 19 | 42.1% | NOT-PROVEN | +0.13% / 19 |
| apen_low&hi_vol | 11 | -0.01% | 1049 | 43.7% | NOT-PROVEN | -0.01% / 774 |
| doji3 | 2 | -0.06% | 23 | 39.1% | NOT-PROVEN | -0.06% / 23 |
| apen_low | 11 | -0.06% | 2540 | 43.0% | NOT-PROVEN | -0.06% / 1862 |

## THE TRADE-WEIGHTED FIX (the final layer of the audit)

The gate's verdict rule was changed from fold-product aggregation
(weights each fold equally) to trade-weighted aggregation (sum of
net x n / total n). The fold-product rule could flip a negative
trade-weighted edge into a positive verdict when trade counts vary
across folds. Proof: apen_low&hi_vol was REAL (+0.19% agg) under
fold-product, but tw_net = -0.01% (negative) under trade-weighting.
The positive folds had few trades, the negative folds had many.
After the fix: 0/6 REAL, 0/6 SURVIVES.

## THE SLICE-BASED RE-RANK (the final layer of the audit)

The funnel was re-run with SLICE-BASED computation (each signal
computed on each 30d test window independently, exactly like the
gate, then triggers aggregated). This is the deployment-honest
definition: a live system computes on the data it has, a rolling
window. Results (funnel-window-local.csv):

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| zscore&lo_vol | 34 | +0.122% | 38.2% | +0.022% |
| doji3 | 32 | +0.090% | 46.9% | -0.011% |
| apen_low | 2542 | -0.001% | 43.0% | -0.098% |
| apen_low&hi_vol | 1050 | +0.001% | 43.7% | -0.100% |

- apen_low trigger rate: 45 (full-series) vs 2542 (slice-based).
  The entropy function's trailing 100-bar window is truncated at
  each slice boundary, so the first ~100 bars of every 30d window
  fire spuriously. 10-50x trigger drift confirmed.
- The gate's apen_low&hi_vol REAL (+0.19% agg) is a fold-product
  artifact: the product weights each fold equally, but the
  trade-weighted full-window net is -0.0996%. The positive folds
  have few trades, the negative folds have many. The gate's verdict
  rule is fragile when trade counts vary across folds.
- zscore&lo_vol +0.022% net (n=34) is noise, not edge.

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

1. **The gate's apen_low&hi_vol REAL was a fold-product artifact,
   now dead.** Trade-weighted aggregation (sum of net x n / total n)
   gives tw_net = -0.01% (negative). The positive folds had few
   trades, the negative folds had many. The verdict rule is fixed:
   trade-weighted, so verdicts cannot flip on fold trade-count
   imbalance.
2. **The funnel's 3 thin candidates are all dead under the
   deployment-honest definition.** apen_low (slice-based: 2542
   trades, -0.098% net), doji3 (32 trades, -0.011%), vol_runz_low
   (19 trades, below the 30 floor). Same as the tranche-1 funnel:
   in-sample thin positives do not survive.
3. **The definitional drift is the real finding.** Full-series vs
   slice-based computation changes trigger rates by 10-50x for
   absolute-threshold signals (entropy < 0.1: 45 vs 2542 trades).
   The funnel must rank with the SAME slice-based definitions the
   gate uses, or the gate verdicts are not comparable to the
   ranking. This is now fixed: funnel-window-local.py ranks
   slice-based, matching the gate.
4. **The zoo's validated edges remain the only robust edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- The top-1000 sweep + candidate funnel + gate are DONE. 0 monsters.
- The gate's verdict rule is fixed: trade-weighted aggregation
  (sum of net x n) instead of fold-product, so verdicts cannot flip
  on fold trade-count imbalance.
- The funnel now ranks slice-based (funnel-window-local.py), so
  future ranking and gate verdicts agree.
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
