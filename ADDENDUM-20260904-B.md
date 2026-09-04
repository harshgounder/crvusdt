# ADDENDUM-20260904-B.md: final worker-wave findings (7/7 finals landed)

> Written 2026-09-04 ~19:25 IST after all 7 subagent finals arrived (5950s total
> runtime, 105+35+39+33+34+17+59 API calls). Full verdicts preserved verbatim in
> research/audit-20260904-workers/summaries/. Findings numbered F10+ continuing
> ADDENDUM-A. Each item was re-verified on disk or carries the worker's file:line.

## F10 (P1): halt expiry is never checked: a written halt lasts forever

scripts/testnet-connector.py: write_halt (:284-292) stores halted_until = next
UTC midnight; load_halt (:272-281) returns the file with NO time comparison;
run_live (:936-939) does `if halt: print; return 0`. Once the daily kill switch
(:989) or 3-consecutive-errors (:915) writes halt.json, the loop exits 0 on
every tick forever, silently, until a human deletes the file. halted_until is
dead data. This upgrades Stage 0: unblocking 823.9 is not enough; the halt
path itself needs the expiry check (fix9-e).

## F11 (P2): income dedup key loses same-millisecond rows (corrects my earlier self-kill)

append_income (:379-400) keys on (trancheId, time); the API returns tranId, so
every row keys (None, time). Worker probe C: a COMMISSION and a REALIZED_PNL
sharing one ms timestamp keep only 1 row. Same-ms commission+pnl pairs are
normal on fills; today's 27 rows all have distinct ms, which is the only
reason nothing was lost yet. My earlier "functionally harmless here" was
half-wrong: harmless today by luck, a real loss mode on the next fill burst.
fix9-c upgraded from cosmetic to required.

## F12 (P2): cron wrapper is blind to reduce-only corrections

crv-paper-tick.sh:27 (repo copy byte-identical, diff verified) counts only
'Placing delta order'. The fix8 correction path prints 'Placing reduce-only
correction' (:1063), which is not counted: a correction tick with an idle
engine exits 0 with empty output = invisible state-changing order. Exactly the
823.9 repair order the fix8 spec built would have run invisible. fix9-g: add
the correction pattern to the grep.

## F13 (P2): reduce-only correction cannot fire when flat on the needed side

:1024-1080: correction always sends reduceOnly=true with side from drift sign.
reduceOnly only closes an existing opposite position: if drift < 0 (long-side
deficit, e.g. baseline under-filled) while the account is flat, the BUY
reduceOnly order is rejected -2022, loops into consec_errors, and trips the
error-halt path. fix8's own repair mechanism has a flat-side hole. fix9-f:
side-aware correction (plain order when no opposite position exists, with a
fabrication guard).

## F14 (MEDIUM): no TP/SL path realism anywhere; registry assumes holding through -72%

strategy-zoo.py:166-167,173-174 clips TP/SL only at the exit-signal bar; the
walk-forward (:47-78) has no stop and no cap at all. MAE probe on the 530 zoo
WR14 trades: 14.0% have intrabar adverse excursion worse than -5%, 3.0% worse
than -10%, worst -72.7% intrabar while booked exits bottom at -30.6%. Any
registry number silently assumes you hold through a -72% adverse move.

## F15 (MEDIUM): trades_per_day column is 60x inflated on every 1h row

strategy-zoo.py:375 assumes 1-minute bars (divides by 1440 instead of 24 for
1h). WR14 CRV 1h row shows 98.24 trades/day; truth is 655/400d = 1.64/day.
All 20 CRV 1h rows and every 1h top-20 row inherit it. Downstream consumers
(candidate funnel, the 10%/day sizing notes) overstate tradeable frequency
60x. One-line fix, belongs in fix9 scope (fix9-h).

## F16 (LOW but load-bearing): registry M-04 locked-rule margin is +2.74%, not +12.1%

MONSTER-REGISTRY.md:56 quotes tw_net +12.1% over 530 trades, but the
registry's own locked entry rule (folds 1-8, true OOS) gives +2.74% tw
(+5.16% compound) on 381 trades; folds 9-11 multiply the compound 2.48x. One
mediocre month flips the verdict. Confirms the ~09-13 re-test needs the
Stage-4 cron (none exists, verified: no repo script, no crontab, none of the
31 Hermes crons invokes zoo-edge-gate).

## F17 (LOW): STRATEGY-SPEC annualization wrong + walk-forward not significant at fold level

STRATEGY-SPEC.md:77 claims annualized ~+198%; correct is 1.6855^(365/330)-1 =
+78.1% (honest-fee +86.57% annualizes to +99.3%). Bigger: per-fold test nets
(n=11, mean +11.02%, sd 19.19%) give t=1.90: the walk-forward alone does not
clear 5% significance before any correction. The VALIDATED label rests on the
point estimate, not on fold dispersion. R-series recompute (Stage 5) should
report fold-level t-stats as standard output.

## F18: another 09-03 audit error: "Phase 2 feature batch NEVER BUILT" is false

scripts/feature-batch.py + FEATURE-BATCH-FINDINGS.md exist, committed 08-12
(07fb5bc, 0c3ce1d). The 09-03 audit's never-built claim joins the errata list
(Stage 2). USER-IDEAS #30's log entry (:149-153) still says "No code yet": the
log predates the execution it describes, so PART2 graded against a stale log.

## F19: fresh-clone data gap + 24-day-stale derivatives

The repo holds NO CRV 400d klines (docs point at a data/crv/ path that only
exists in the sibling lab): fresh-clone reproducibility is broken at the data
layer, not just doc layer. All 9 root derivatives/context JSONs (funding
history, OI, long/short ratios) end 08-10/11, ~24 days stale, 500-row API
caps: anything still reading root JSONs for gating is a full market cycle
behind (live-loop equivalents under data/live/ are current). Stage 4 A-FRESH
scope extended: refresh or deprecate the root JSONs.

## F20: book/FILL-log vs income mismatch on the 09-03 exit

The 09-03 exit SELL has NO FILL row (SKIPPED, ARCHIVED_NO_FILLS) while
realized PnL for it IS present in income.jsonl. Downstream per-fill analytics
and income reconciliation will disagree by one round trip until fix9-a/b land
and the exit gets a booked FILL row.

## Plan impact (folded into .hermes/plans/2026-09-04_191446-crvusdt-pr-resolution.md)

- Stage 0 gains a note: the A0 flip is necessary but not sufficient while
  write_halt can freeze the loop forever (F10) and the cron wrapper cannot see
  corrections (F12): both stay invisible even after deliver=telegram unless
  fix9-e/9-g land. Stage 0 therefore = unblock + visibility NOW; Stage 3
  carries the structural fixes.
- Stage 2 errata list gains: feature-batch retraction (F18), SPEC :77
  annualization line (F17), INDEX PNL-DASHBOARD stale re-ship.
- Stage 3 fix9 brief gains: 9-e halt expiry check, 9-f flat-side correction
  guard, 9-g cron wrapper grep, 9-h trades_per_day denominator.
- Stage 4 A-FRESH gains: root derivatives JSON refresh-or-deprecate; liq probe
  unchanged; registry cron unchanged (F16 confirms).
- Stage 5 R-series gains: fold-level t-stat reporting as standard output.

## Worker final verdict lines (verbatim, one per task)

- w0 PRs: all 4 docs-only or inert read-only; trust surface clean; verdicts
  merge/merge/merge/merge; PR1's +86.5% confirmed exact (1.8654x).
- w1 loop: fix8 core advance rule correctly implemented (spec points 1-4, 6
  VERIFIED, FIX8-A/B/C/E/F pass); loop alive and in sync; landmine 823.9
  stale NOT unblocked; NEW findings F10-F13, F20.
- w2 stats: fee bug verified with exact +86.57% re-run (fold-identical) and
  +86.41% analytic; opens-%R overlap with true-%R only 2,791/5,479 bars
  (corr 0.79); three wr14 numbers all reproduced; NEW F14-F17.
- w3 docs: 2 of 5 known stale claims fixed by the 3 newest commits; 3 still
  stand verbatim (400d-garbage text, power-law 1.21, analysis-pending);
  audits' own false findings: feature-batch (F18) + tranche offset; NEW
  INDEX/SPEC/PNL-DASHBOARD inconsistencies.
- w5 tranches: books TRUSTWORTHY at cell level, 28/28 CSVs match docs,
  doc-numbering offset +4 after doc 15 explains every "drift"; 0 monsters /
  4 survivors confirmed from gate CSVs.
- w6 data: every prior number reproduced exactly; zero-vol 90 not 3 (5m-only
  count is 3); repo has no 400d klines; FRESH klines dead 23d; root JSONs
  24d stale; git hygiene clean (.env ignored, never committed, perms 600).
- w7 consumption: zero-consumption VERIFIED for the 6 factor reports + wave-A
  usage map (0 of 10 actions triaged); one real research-layer consumer
  exists (ofi-interaction.py implements the pre-registered spec); engine has
  zero hooks (line 22 still 4 candle oscillators).
