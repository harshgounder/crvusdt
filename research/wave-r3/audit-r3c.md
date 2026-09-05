# AUDIT r3c-green-grid-optimization (muse, 2026-09-05): PASS+NOTE, usable for G1/G2, no refire

> Audit of research/wave-r3/r3c-green-grid-optimization.content.md
> (1,311 lines, read full). All decision-driving arithmetic
> recomputed independently in python; 3 load-bearing citations
> source-fetched. L refs = content file.

## Verdict table
| Check | Verdict |
|---|---|
| C1 our-numbers | PASS (0.345/49.6 labeled 'Internally supplied, not externally audited' L43, reconciled not laundered; uses 96/day consistently, NO 144 inheritance; P5 verdict not referenced: NOTE, cannot cite this doc for family choices) |
| C2 citations | PASS+NOTE: 15 sampled, zero fake; fetched real: [14] Know-When-to-Abstain 2505.15008, [18] DSR Bailey paper, [17] PBO paper, [16] 2407.16527, [15] 2409.12721, [3] 2402.11930. Weak: [37] SPA via scispace -> use canonical Hansen; [19] 2512.12924 future-dated: do not rely |
| C3 arithmetic | PASS: every block recomputed exact (identity G=pi*h; 5/96=5.20833%; 12/2048=0.586%; M-cap 8.728->8; CUSUM 860.65/218.37 bars; N_eff rho.05=34,742.86; cost shares 75%/54.5%) |
| C4 regime/search | PASS: concrete protocol WITH stopping rules (below) |
| C5 overfit | PASS: matches G2 design; quarantine-stricter-than-repair stance CORRECT; autocorrelation handled properly (non-overlap != independence; N_eff per process; block bootstrap; dependence-aware CUSUM if binary autocorrelated) |
| C6 honesty | PASS: ceiling stated plainly 'lower bound 0%, nominal 64.4% classifier ceiling, five-perfect-play 5.2083%, production expectation NOT IDENTIFIED' |

## TOP 5 decisions folded into plan (G2 design changes)
1. OBJECTIVE = J = LCB_95(E[R_day]) - lambda_tail x UCB_95(ES_99(-R_day)),
   R_day = sum over 96 bars (L1126). GREEN RATE IS SECONDARY DIAGNOSTIC,
   never the primary target ('hit rate alone does not identify
   expectation' L1142). [user's all-green aspiration stays as the
   long-horizon asymptote + a reported dial; the OPTIMIZER's nose
   points at risk-adjusted daily net: correct call, adopted]
2. SEARCH BUDGET: max 8 pre-registered independent candidate CENTERS
   per promotion cycle; fixed 3x3 plateau neighbors count ONLY if
   strictly diagnostic (any neighbor that can replace the center =
   contestant = new trial). 'Hard rate limit on hypotheses, not on
   CPU jobs' (L1023). M=8 => sign-test FWER 4.59% <=5%: the budget
   is DERIVED (10/11 p=0.00586, ln.95/ln(1-p)=8.73), not vibes.
3. QUARANTINE old 14,408-look lane: freeze it, require NEW untouched
   forward sample for anything confirmatory; never label confirmatory
   retrospectively (L776-789). DSR/PBO on winners-only = not
   computable, agreed.
4. PLAY-RATE DIAL: pi >= 0.10 governance floor for the MAIN lane
   (~9.6+ plays/day); 'five sure bars/day' = 5.208% all-bar green +
   $0.10-0.25/day = the degenerate abstention solution, allowed ONLY
   as separately-labeled sparse satellite. Detection math: CUSUM at
   5 plays/day needs 43.7-172 days to see hit-drift vs 2.3-9 days at
   96 plays/day -> sparseness BLINDS the regime-shift alarm. Adopted.
5. SIZING TRUTH: $50/day at $100/bar NOT a tape-derived expectation
   (96 plays x 0.02-0.05% = $1.92-4.80/day); report $50 only as
   capacity scenario requiring size increase, not as edge claim.

## Pre-rejects (from this doc, added to plan's list)
- 64.4% as an ACHIEVABLE green rate (candidate-pool bound only);
  range>=0.6% bar as directional/executable label (range != MFE
  direction, L207); TP-touch = fill; 49.6/0.345/0.3 as jointly
  invariant; retroactive DSR on old lane; h=4.605/lambda=0.20/10%
  floor as universal constants (calibrate per CRV, L1262).

## Positives worth noting
- the doc RECONCILED our injected oracle instead of trusting it
  (found the 144-vs-96 inconsistency independently: same erratum
  r3b's audit caught: two-source confirmation)
- stability table (L985-994): center drifts in plateau -> pre-specified
  refit; jump/spike/all-deteriorate -> pause/reject/retire. Adopted
  as the regime-shift protocol.