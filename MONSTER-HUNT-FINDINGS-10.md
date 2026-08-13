# MONSTER-HUNT-FINDINGS-10.md : Tranche 9 verdict (indicators 801-900)

> Status: COMPLETE (2026-08-13). Pipeline: tranche9-signals.py
> (20 signals x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t9/tranche9-sweep.csv (37 cells).

## THE VERDICT

**NO MONSTERS in indicators 801-900.** 37 cells swept. 36 of 37
net-negative after 0.1% RT fees. One positive cell, naive-checked
and found artifact-adjacent:

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| samp_ent_high 1h (long) | 38 | +0.199% | 44.7% | +0.098% |

## THE NAIVE-BASELINE CHECK (per FINDINGS-06 rule)

samp_ent_high = high sample entropy of returns (high complexity
regime). Its naive family is "high |return|" (volatile bars):

- naive high-|ret| 95th pct: n=480, net -0.055% (DEAD)
- samp_ent_high at same 95th pct threshold: n=323, net -0.042% (DEAD)
- sweep cell (z-score > 2.0 strict filter): n=38, net +0.098%

The family is dead. The sweep cell's edge comes from the strict
2-sigma filter selecting 38 specific bars, the same selection-
artifact shape as cdl_3black in tranche 5. NOT a candidate.

## THE EVIDENCE

- 5m: all 20 cells net -0.08% to -0.10% (fee floor, as established)
- 1h: 19 cells net -0.004% to -0.10%; the samp_ent_high cell above
- Next best 1h: perm_ent_high -0.004% (n=322), lmc_high -0.048%
  (n=558), renyi2_low -0.055% (n=679)
- Families swept: permutation entropy, sample entropy, spectral
  entropy, Rényi (q=2), Tsallis (q=2), transfer entropy (returns ->
  volume), multifractal DFA, SVD entropy, slope entropy, LMC
  statistical complexity
- SKIPPED honestly: 13 more "MA cross X filter" meta-entries
  (801-813, base already swept dead in tranche 1); stochastic
  processes / econometrics (853-900: ARIMA, GARCH, copulas,
  survival models, Bayesian) need estimation infrastructure, not
  kline primitives

## THE HONEST READ

1. **Tranche 9 = same verdict as tranches 1-8: nothing real.**
   The 801-900 bucket is entropy round 2. None carry a net edge
   on CRV after fees. The one positive cell is artifact-adjacent,
   proven by the naive-baseline comparison.
2. **The entropy hypothesis is now fully closed.** Tranche 7 swept
   rolling/differential/increment/joint entropy, tranche 9 swept
   permutation/sample/spectral/Rényi/Tsallis/transfer/SVD/slope/
   LMC. All dead on CRV. Entropy of returns or of indicators does
   not predict the next bar after fees.
3. **The pipeline is proven a ninth time.** 20 new primitives
   mapped, no-lookahead enforced, fees applied, honest kill
   delivered. Two bugs fixed (sample_entropy array-ambiguity from
   parameter shadowing, O(n^2) slowdown subsampled).
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-9 (indicators 1-900): 0 monsters, 3 thin candidates
  (vol_runz_low 1h short, apen_low 1h long, 3-doji compression 1h
  long), 4 artifacts exposed (cdl_3black, cdl_xsidegap3,
  cdl_tasuki_gap, samp_ent_high), 3 hypotheses closed (novel-
  signal, exotic-mean, entropy).
- Tranche 10 (901-1000) is the final catalog tranche: the tail of
  the top-1000. After it, the combo funnel on the 3 candidates +
  the zoo edges is the next phase.
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche9-signals.py : 20 new primitives + signals
- results/sweep-t9/tranche9-sweep.csv : 37 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3/4/5/6/7/8 path.
- sample_entropy fixed: parameter r shadowed by the returns array
  (array-ambiguity error); subsampled to 40 points for speed.
- 30 em dashes stripped from tranche 3-9 scripts + findings docs
  (no-AI-smell rule, verified 0 remaining).
