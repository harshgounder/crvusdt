# MONSTER-HUNT-FINDINGS-11.md : Tranche 10 verdict (indicators 901-1000) + TOP-1000 COMPLETE

> Status: COMPLETE (2026-08-13). Pipeline: tranche10-signals.py
> (10 signals x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t10/tranche10-sweep.csv (20 cells).

## THE VERDICT

**NO MONSTERS in indicators 901-1000.** 20 cells swept. ALL 20
net-negative after 0.1% RT fees. Second clean kill (zero positive
cells), same as tranche 8.

| best cell | n | lift | acc | net |
|-----------|---|------|-----|-----|
| hw_z_low 1h | 349 | -0.064% | 47.0% | -0.036% |

## THE EVIDENCE

- 5m: all 10 cells net -0.09% to -0.10% (fee floor, as established)
- 1h: all 10 cells net -0.036% to -0.10%
- Families swept: Holt-Winters smoothing, Hill tail index, cross-
  covariance (returns vs volume), tail dependence of consecutive
  returns, lag-1 autocorrelation
- SKIPPED honestly: copulas (901-939) are multi-asset dependence
  structures, need a second series; stochastic processes /
  econometrics (940-1000: GARCH, diffusion, jumps, frailty,
  survival, DSGE, Bayesian, GP) need estimation infrastructure;
  HMM regime (989, 992) redundant with vol_runz (tranche-3
  candidate) and TWO-STATE-SOFTMAX (existing repo finding)

## THE HONEST READ

1. **Tranche 10 = same verdict as tranches 1-9: nothing real.**
   The 901-1000 bucket is copulas and stochastic processes. The
   kline-computable subset (HW, Hill, cross-cov, tail dep, AC1)
   carries no net edge on CRV after fees.
2. **THE TOP-1000 CATALOG SWEEP IS COMPLETE.** 10 tranches, 1000
   indicators, 10 scripts, 673 cells swept (222 screen + 451 sweep;
   665 fired with >=30 triggers). Final tally:
   - 0 monsters
   - 3 thin candidates: vol_runz_low 1h long (+0.079% net, n=36),
     apen_low 1h long (+0.248% net, n=45), 3-doji compression 1h
     long (+0.098% net, n=33)
   - 4 artifacts exposed: cdl_3black, cdl_xsidegap3, cdl_tasuki_gap,
     samp_ent_high
   - 3 hypotheses closed: novel-signal bucket (entropy/Hurst/
     fractal/adaptive MA), exotic-mean bucket, entropy bucket
   - 2 clean kills: tranches 8 and 10 (zero positive cells)
3. **The catalog's top-1000 carries no standalone edge on CRV.**
   The zoo's validated edges remain the only real edges (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).
   This is the honest, expected outcome: the catalog is a naming
   registry, most entries are variants of the same families, and
   the zoo already swept the core families with specific params.
4. **The pipeline is proven a tenth time.** 10 new primitives
   mapped, no-lookahead enforced, fees applied, honest kill
   delivered. 10/10 tranches ran the same proven path.

## WHAT THIS MEANS FOR THE HUNT

- Phase 2 (single-indicator screen) is DONE for the top-1000.
- Next: Phase 4 combo funnel on the 3 thin candidates + the zoo
  edges (candle3, rsi_fade, zscore, WR14) x regime x time-of-day,
  then the 11-fold OOS gate. The candidates are thin (n=33-45),
  so the funnel must combine them with regime/vol filters to lift
  trigger counts, or accept that they stay thin.
- The 1-year arc continues: the catalog beyond top-1000 (11,312
  total) holds the same families; the next tranches would be
  diminishing returns. The funnel + OOS gate is the higher-value
  next step.

## FILES

- scripts/tranche10-signals.py : 10 new primitives + signals
- results/sweep-t10/tranche10-sweep.csv : 20 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3/4/5/6/7/8/9 path.
- Holt-Winters uses fixed alpha/beta/gamma (0.3/0.1/0.1), additive
  seasonality, single pass.
