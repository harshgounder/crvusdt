# MONSTER-HUNT-FINDINGS-21.md : Tranche 17 (indicators 2801-2900)

> Status: COMPLETE (2026-08-13). Pipeline: tranche17-signals.py (108
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t17/tranche17-sweep.csv.
> Research: RESEARCH-NOTES-T17.md.

## THE VERDICT

**NO MONSTERS in 2801-2900.** 108 cells swept, 1 positive cell
(vol_dsharpe_high), artifact-adjacent sign flip on a dead family,
thin, within the noise band. ZERO cells survive naive-baseline +
thickness. Clean kill.

## THE EVIDENCE

- 108 cells: vol correlation/beta/alpha, risk ratios of vol changes
  (omega, PF, expectancy, Kelly, R-multiple, K-ratio, Ulcer, Pain,
  Martin, Burke, Sterling, Rachev, STARR, tail, Bernardo-Ledoit),
  Sharpe family (plain, Sortino, Calmar, CVaR, probabilistic,
  double, modified, adjusted), estimation flavors (jackknife,
  permutation, Monte-Carlo, Bayesian, MLE, MAP, posterior,
  conformal).
- Positive cell:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h vol_dsharpe_high | 350 | -0.134% | 42.9% | +0.035% |
- Naive-baseline (family sweep, re-derived fresh with the exact
  double-diff definition):
  - vol_dsharpe_high: dsharpe z > 1.0 nets -0.087% (n=1074), z > 1.5
    nets -0.061% (n=591), only z > 2.0 flips to +0.035%.
    Sign-flip-on-dead-family artifact, same signature as every
    previous positive.
- Documented skip: 60+ meta entries ("Volatility X" where X is a
  risk ratio, ML method, or estimation flavor of the same dead vol
  series; same class as t8's 80 meta-entries and t11's MA-cross
  filters). 1 needs-other-data skip: min-variance (single-asset
  degenerate). 10 needs-other-data swept with rf=0 (no risk-free
  rate for CRV perps).

## THE HONEST READ

1. **The vol-metric block is the same dead family.** Every metric
   here is a transform of the vol20 series swept dead in t12-t15.
   The metrics are evaluation statistics, not signals.
2. **The one positive is the same artifact.** Sign flip on a dead
   family at the strictest threshold. acc 42.9% is worse than coin
   flip on the long side; the net comes from the short side.
3. **The skip protocol worked again.** 60+ meta entries documented,
   10 needs-other-data swept with rf=0, 1 skipped with evidence.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 17 DONE: 0 monsters. Cumulative: 1416 cells swept (t1-t17),
  0 monsters, 13 thin artifact-adjacent positives (all killed).
- The arc continues: 2901-3000 (85 kline entries) is next, then
  3001-3300 (272 kline entries).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche17-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T17.md : deep research + skip protocol
- results/sweep-t17/tranche17-sweep.csv : 108 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-16.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (108/108), the positive re-derived independently to the digit
  (vol_dsharpe_high n=350/+0.035% with the exact double-diff
  definition), family sweep confirms the artifact signature,
  0 em dashes, 0 banned words.
- vol_dsharpe definition: Sharpe of the second difference of vol20
  (the brief said "Sharpe of the rolling Sharpe series"; opencode
  implemented Sharpe of the diff of the diff, which is the
  standard double-Sharpe reading. A single-diff variant gives
  n=590 and the same verdict: dead family, sign flip).
