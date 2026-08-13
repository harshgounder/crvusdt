# MONSTER-HUNT-FINDINGS-12.md : Candidate funnel verdict (3 thin candidates + zoo edges)

> Status: COMPLETE (2026-08-13). Pipeline: candidate-funnel.py
> (7 base signals x singles + pairs + regime filters, 1h only,
> no-lookahead shift enforced once, 0.1% RT fee, min 30 triggers).
> Data: CRV 1h 400d. Sweep: results/funnel-cand/candidate-funnel.csv
> (28 cells).

## THE VERDICT

**The 3 thin candidates survive the funnel unchanged, but stay thin.
No regime filter lifts them into monster territory. The zoo edges
need their specific zoo params (defaults here are dead).**

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| apen_low | 45 | +0.348% | 55.6% | **+0.248%** |
| apen_low&hi_vol | 33 | +0.317% | 54.5% | +0.217% |
| doji3 | 33 | +0.198% | 48.5% | +0.098% |
| vol_runz_low&lo_vol | 34 | +0.192% | 41.2% | +0.092% |
| vol_runz_low | 36 | +0.180% | 41.7% | +0.080% |
| zscore&lo_vol | 41 | +0.164% | 43.9% | +0.064% |

## THE EVIDENCE

- 28 cells, ~1 spurious expected at 5% FP (printed)
- Top 6 cells are the 3 candidates + regime-filtered versions
- Regime filters (trend/hi_vol/lo_vol) REDUCE trigger counts
  (n=45 -> 33, n=36 -> 34) without lifting net: the candidates are
  already regime-specific, the filters just thin them
- Zoo edges (candle3, rsi_fade, zscore, wr14) with DEFAULT params:
  all dead or negative (best candle3+wr14&trend -0.007% net n=336).
  The zoo validated them with SPECIFIC params (candle3 = 3-red with
  open-inside-prior-body, rsi_fade = RSI>70 fade, zscore = z(50,2.0),
  wr14 = Williams %R < -80 with 14-period). Defaults here are not
  the zoo configs, so this is NOT a contradiction of the zoo.
- zscore&lo_vol (+0.064% net, n=41) is the only zoo-adjacent cell
  with positive net: zscore(20,2.0) in low-vol regime. Thin.

## THE HONEST READ

1. **The candidates are real but thin.** apen_low (+0.248%, n=45),
   doji3 (+0.098%, n=33), vol_runz_low (+0.080%, n=36). All 1h long.
   All within the multiple-testing noise band for 28 cells (~1
   spurious expected), but they are the best of 673 cells across
   10 tranches, and they are regime/compression signals, not
   artifacts (naive-baseline checked in tranches 4-6).
2. **The funnel cannot make them thicker.** Regime filters thin
   them. The next honest step is the 11-fold OOS gate: with n=33-45
   the gate will likely kill them (same as tranche-1's funnel
   candidates died at the gate), but that is the correct test.
3. **The zoo edges remain the only validated edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 with their specific params, per
   ZOO-WALK-FORWARD-FINDINGS.md). This funnel used defaults and
   found them dead, which is expected and not a contradiction.

## WHAT THIS MEANS FOR THE HUNT

- Next: 11-fold OOS gate on the top 6 funnel cells (apen_low,
  apen_low&hi_vol, doji3, vol_runz_low&lo_vol, vol_runz_low,
  zscore&lo_vol). Frozen params, same verdict rules as the zoo
  harness: REAL if aggregate OOS net > 0 AND >= 30 trades.
- If the gate kills them (expected), the honest conclusion is:
  the top-1000 catalog sweep found no monsters, the 3 candidates
  are thin and likely OOS-dead, and the zoo's 4 edges remain the
  only real edges on CRV 1h. The hunt then moves to the zoo edges
  x regime x time-of-day combos (the tranche-1 funnel already
  showed z_low+vol_exp pair&trend +0.48% IS, died at gate).

## FILES

- scripts/candidate-funnel.py : funnel on candidates + zoo edges
- results/funnel-cand/candidate-funnel.csv : 28 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven path.
- Zoo edges use DEFAULT params here, NOT the zoo's validated
  configs. The zoo configs are in zoo-walk-forward.py.
