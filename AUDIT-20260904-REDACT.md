# AUDIT-20260904-REDACT.md: hostile red-team pass over the lab AND the prior audits

> Written 2026-09-04 ~18:45 IST by Hermes (glm-5.3-flash via opencode-go),
> user-directed hostile audit: "audit and red team everything, question why
> this and that and what use, extremely aggressively, do not believe the
> workers, do not believe memory." Read-only except this doc + INDEX row +
> worker-evidence copies. No source code touched. Every load-bearing claim
> below was re-derived by execution in THIS session unless marked UNVERIFIED.
>
> Read order now: this file -> AUDIT-20260903-DEEP.md (with errata in sec 1)
> -> AUDIT-20260903-PART2.md (with errata in sec 1) -> CONTINUATION-20260903.md.
>
> Method: 7 parallel read-only subagents (PRs, live loop, stats, docs,
> tranches, data, research corpus) + main-thread probes (repo state, live
> account, fill-model experiment, fee-math recompute, data alignment vote).
> Completed worker transcripts preserved verbatim in
> research/audit-20260904-workers/. 4 workers (PRs, loop, stats, docs) were
> still running at doc time; their verdicts land as an addendum commit.

## 0. HEADLINE

Three prior-audit claims are now retracted by this pass, including one math
error in my own 09-03 doc that inflated a corrected headline (+117% is
wrong, +86.5% is right). The monster-hunt cell books, accused of template
rot on 09-03, reconcile 28/28 and the 09-03 accusations were themselves
wrong. One new live-data fault found: the "fresh" klines pipeline froze
Aug 12 and the nightly OFI extractor has been anchoring against 23-day-dead
klines, which is the leading root-cause candidate for 23+ nights of "EXACT
bars all dropped". The registry's backtest engines fill at same-bar close:
quantified optimism of 18-80 points per headline, first time measured. The
A0 landmine (last_confirmed_qty 823.9 vs flat account) is STILL live after
30+ hours; the next BASE entry halts the loop invisibly.

## 1. ERRATA TO THE 09-03 AUDITS (this repo's own docs were lying)

E1. AUDIT-20260903-DEEP.md sec 3.1: "a cleaner correction of the compound
    (divide by 1.44) lands ~+117%" is a MATH ERROR. Compound factor is
    2.6855 (= 1 + 168.55%). 2.6855 / 1.43966 = 1.8654 => +86.54%. The doc
    divided the GAIN (1.6855) by the deflator instead of the compound,
    manufacturing +117.08%. Recomputed this session (exact). Independent
    per-trade approximation (subtract the missing 5 bps side per trade,
    recompound per fold) gives +86.59%, confirming. VERDICT: Kiki's
    original +86.5% was correct; the 09-03 "simplification" was wrong.
    The fee-corrected wr14 headline is +86.5%. Errata marker added to
    sec 3.1 by pointer from this doc (no line edits to the old doc).
E2. AUDIT-20260903-PART2.md sec 0/2: "400d sub-1h files are POSITIONALLY
    BROKEN (1m->5m resample best 34%, hourly 46/200, fails all 60 offsets;
    silent drop/dup at fetch; rescue impossible; RE-PULL required)" is
    RETRACTED. Red-team method (exact-value alignment vote: for each
    higher-TF close, locate the equal 1m close row, vote on
    row_index - stride*bar_index): 1h-ts vs 1m: constant offset 126,
    match 300/300 start, 300/300 mid, 297/300 end. 5m vs 1m: constant
    offset 6, 500/500 start, 500/500 mid, 499/500 end. One constant
    offset across the whole series = same clock grid, zero drift, zero
    net missing bars; a wrong offset scores ~0 (close values are nearly
    unique in 576k rows), so 499/500 is not luck. The 09-03 "34%" came
    from that session's 4th consecutive buggy slicing attempt
    (transcript messages 232263 -> 232268: "my slice bug", "0/24",
    "584/9600", "11/200") and PART2 was written from the still-broken
    run. CONSEQUENCE: A-DATA re-pull downgrades from urgent to optional;
    the 400d sub-1h unlock (4.4x-13x more microstructure data) is usable
    NOW; still no openTime column, so cross-TF work needs the constant
    offset applied or a re-pull for convenience, not for rescue.
E3. AUDIT-20260903-PART2.md sec 0: "3 zero-volume rows total" is wrong.
    Measured: 90 total (87 in the 1m file, clustered). Immaterial to any
    verdict; recorded because the books must be exact.
E4. AUDIT-20260903-DEEP.md sec 4.5 (tranche reconciliation) is WRONG on
    all three of its named examples (see sec 3, F3). The t22 "template
    copy" accusation, t21 108-vs-56 and t23 44-vs-117 mismatches do not
    survive a full 34-doc x 28-CSV reconcile.

## 2. THE LIVE LOOP (state at audit time, all probed)

L1. A0 LANDMINE STILL LIVE: data/paper/connector-state.json holds
    last_confirmed_qty = 823.9 while the demo account is FLAT (probed
    12:10 UTC: pos 0, 0 open orders, balance 5006.85 USDT, halt none).
    paper-tick returns rc 0 (silent-green) while flat because last_net
    is 0 and delta is 0; the halt fires only at the NEXT nonzero-delta
    bar, then every tick, INVISIBLY (cron deliver=local, CLI-only host:
    nobody receives anything). The unblock has sat in the 09-03 fix
    queue 30+ hours. Still user-GO-gated; still the first action.
L2. fix8 remains uncommitted in the working tree (only-copy risk
    unchanged from AUDIT-DEEP sec 1). Suite at audit time: 124 pass /
    2 fail (FIX3-C test-hygiene, FIX8-D double-append), worker re-run
    pending in the addendum.
L3. income.jsonl census (recomputed): 24 COMMISSION rows sum
    -0.02492808 USDT, all within Sep 2 19:15:02-19:15:37 UTC (one entry
    burst); 1 FUNDING_FEE +0.04284941; 2 REALIZED_PNL sum +6.68136.
    All-in demo net +6.69928133 USDT. fill-log has 2 rows, 0 duplicate
    groups. The 09-02 exit fill is still SKIPPED/ARCHIVED_NO_FILLS.
L4. MINOR (code read): append_income dedup keys on (trancheId, time)
    but the /fapi/v1/income field is tranId, so the key degrades to
    (None, time). Harmless today (same-ms collisions would only
    dedupe two identical incomes), but it is a latent wrong-key bug
    for fix9. Also both realized-PNL fills share 1788410453000/54000
    ms timestamps 1 second apart: fine, noted for the record.

## 3. NEW FINDINGS (not in any prior doc)

F1. FROZEN FRESH-KLINES PIPELINE (worker w6 + main-thread confirm).
    data/live/klines-1m-fresh.csv.gz and klines-5m-fresh.csv.gz last
    written Aug 12 23:47/23:48 UTC while every sibling tape (trades,
    l2, oi, snaps, taker, funding) is current through Sep 4. Consumers:
    scripts/ofi-extractor.py and scripts/quantum-suite-extrema.py.
    IMPLICATION: the nightly OFI extractor anchors a live tape against
    a 23-day-dead kline snapshot; events after Aug 12 fall outside the
    anchor window, which is the leading candidate root cause for the
    nightly "EXACT bars all dropped" reports since ~08-12. The 09-02
    "tape gaps" explanation is likely secondary. The 2-week-clock
    debate was partly moot: the extractor was fed a dead clock.
    Fresh cron evidence: ofi-nightly-extract last run (Sep 4 02:00) =
    status ERROR (cron list). The Sep-2 "fixed + pinned" repair has
    already decayed again.
F2. ZOO SAME-BAR-CLOSE OPTIMISM (main-thread experiment, exact script
    summarized here; re-run repro in sec 8). The zoo simulate() enters
    AND exits at close[i] in the same bar whose close generated the
    signal (strategy-zoo.py:153-183). That is zero-latency fill
    assumption, not lookahead in the criminal sense (the input and the
    fill price are the same observed print), but no doc ever measured
    its cost. Re-ran the 4 registry strategies on 400d 1h-ts, fee
    0.05%/side, both fill models:
      candle3   +626.24% (same-bar)  vs +458.89% (next-bar open), 644 tr
      rsi_fade  +182.92% vs +165.53%, 303 tr
      wr14      +273.57% vs +193.71%, 655 tr
      zscore    +120.88% vs +113.79%, 178 tr
    (independent re-implementation, pandas-free; absolute totals differ
    from registry quotes because the registry is trade-weighted fold
    OOS, this is full-window compound: the PAIR within a row is the
    measurement, model identical except fill bar.)
    Deployment honesty requires the next-bar-open column in every
    findings doc; it exists nowhere today. This quantifies part of the
    backtest-vs-live gap (-0.43%/tr live BASE vs glowing backtests);
    regime-window difference is the other part.
F3. TRANCHE BOOKS CLEAN; THE 09-03 AUDIT WAS THE ROT (worker w5, all
    34 findings docs read in full, all 28 sweep CSVs counted).
    - Every tranche doc's claimed cell count matches its own CSV
      exactly: 28/28. Total 2,640 rows + 222 screen = 2,862, matching
      the corrected total, NOT the stale 2,874 headline.
    - FINDINGS-22 is NOT a t18 template copy: its title IS "Tranche 18
      (2901-3000)" (a numbering typo in the TITLE, content correct),
      sweep-t18 is the correct CSV for that block, numbers verify.
    - t21 and t23 doc-vs-CSV "mismatches" do not exist as claimed.
    - Residual real drift: 85 raw positive-net rows across sweep CSVs
      vs the docs' prose tally of 74 (difference = same-series renames
      like mfi_band=mfi_z, ofi_z=ofi_std=ofi_reversion, a 5-name vwcci
      mask, 3 cross-tranche duplicate rows, plus one genuinely
      unmentioned positive: cdl_stalled, t6, +0.018%, n=144). All
      positives remain thin (<= +0.316% net) and artifact-flagged or
      flaggable. 0-monsters VERDICT STANDS.
    - REAL REGISTRY DRIFT: FINDINGS-14's candle3 evidence numbers
      (+8.9% tw_net / +6.3% folds 1-8 / 304 trades) disagree with its
      own CSV (0.149 / 0.127 / 438), and MONSTER-REGISTRY.md inherits
      the stale numbers for M-01. The registry's M-01 evidence table
      needs re-quoting from the CSV before the ~09-13 re-test.
F4. PR4 FALSE CLAIM (main thread): docs/EVOLUTION-ENGINE.md sec 4 says
    the committed paper book has 251 exits. Measured: 253 (259
    entries, 512 rows). The PR3 script's own claim ("251 exits") is
    also wrong; its win/loss readout otherwise matches this book.
F5. WAVE-A REFINED VERDICT (worker w6). Run1 vs refire confirmed:
    run1 = 12 unique URLs (header claims 5, register lists 5: an
    internal inconsistency nobody flagged), no citation register, 4/10
    coverage items, its own contract FAIL, correctly superseded by the
    refire (92 URLs, register present, contract PASS on format).
    Citation spot-check: 5 sampled, 4 resolve real and topically
    relevant, 1 DEAD (nautilustrader.io fill-models page: TLS
    handshake fails, HTTP fallback 404). First dead citation found in
    the refire register. Usage-map rows remain 0/10 triaged
    (accept/reject), the contract needs a ledger, unchanged from 09-03.
F6. FLATTERING-AGGREGATE FRAMING (worker w6): the docs' "BASE mean
    pnl" per strategy is the best-looking cut available; including
    stop-variant cells makes 3 of 4 strategies materially worse. The
    framing is never disclosed in README/CONTINUATION. Not a lie, an
    undisclosed choice; disclose or print both.
F7. PR THREADS ARE DEAD LETTERS (main thread): zero review comments
    and zero reviews posted on all 4 PRs. Both 09-03 docs say "merge
    PR1 after commenting the 400d correction" and the correction was
    never posted. The repo answered an external reviewer with internal
    files only. Communication rot, new category.
F8. STALE LOCAL BRANCHES: local pr-1 and pr-2 duplicate the remote PR
    branches (review-kiki-20260903, self-improvement-merge) and have
    diverged into untracked state. Delete or reset on next git pass
    (reversible; user approval per deletion rule).
F9. CARRIED, STILL OPEN (re-verified this session): external-review
    08-11 checklist 0/10 at 24 days; registry monthly re-test due
    ~09-13 with no cron and no wiring; liq lane UNVERIFIED (0
    forceOrder events in 22d tape, 4 silent probes, OI flat on dump
    days; a 10-min BTCUSDT forceOrder probe would close or damn it);
    phantom-trade p=0 filter (3,734 rows) still prose, no gate;
    stop-variant orphan positions (+24..55% unrealized, 6 open LONGs
    from Aug 12-13) remain the only live winners while the registry
    BASE book is -0.43%/tr over 110 exits.

## 4. PRs: INTERIM ADJUDICATION (worker w0 addendum to follow)

- PR #1 (review-kiki-20260903, doc-only): fee-once-per-RT claim
  CONFIRMED vs HEAD (walk-forward-validate.py:71/76); opens-only %R
  claim CONFIRMED (load_1h returns opens; zoo uses h/l/c at
  strategy-zoo.py:75); "last_confirmed_qty never written" was TRUE at
  HEAD and is STALE vs the dirty fix8 tree (persistent write added
  uncommitted). Its "root 400d klines corrupt" claim is WRONG (volume
  column misread, see E2 and PART2 sec 0). MERGE REC: yes, after the
  400d correction is posted ON the PR thread (F7).
- PR #2 (self-improvement-merge): paper-selfimprove-report.py verified
  read-only (no write modes, no network, no subprocess); per-cell
  stats independently reproduce (candle3|BASE -0.4983% etc); expect%
  column is mean*n cumulative, rename or define. MERGE REC: after the
  nit + the wr14 truth-engine answer folded in.
- PR #3 (evolution/sandbox): research/paper-book-exit-audit.py read in
  full: class-D read-only, stdlib, no network, no writes; LATENT BUG:
  pooled section does sum(pnls)/n with pnl_pct None possible => would
  crash on a None row (none exist today; verified 0 None pnl_pct in
  253 exits). Evidence bundle lives on the author's host
  (~/projects/crvusdt-analysis/evolution/): NOT verifiable from this
  host. Its "251 exits" figure is false (253). VERDICT: safe to merge
  as tooling after the None-guard, treat all narrative numbers as
  unverified until the evidence bundle lands in-repo.
- PR #4 (docs/evolution-engine): docs-only design brief for EVO-CRV
  (LLM mutator + frozen gate + human gates + 10-evolution wall). No
  live-code or param changes. Contradiction check vs AUDIT-DEEP: none
  material; the brief's "251 exits" is the one false number (F4).
  DECISION IS THE USER'S (it asks 4 explicit questions incl whether
  LLM-authored strategy modules may become registry candidates vs the
  opencode-only coding rule). No trust-surface risk as merged (docs).

## 5. RED-TEAM: WHY DOES ANY OF THIS EXIST (what use, aggressively)

- Paper loop: today its only proven uses are FALSIFIER (registry BASE
  book -0.43%/tr live) and fee/slippage datapoint machine (+6.70 USDT
  all-in demo). It has twice silently failed its one mirror job. A
  falsifier that cannot alert (deliver=local) is decoration: wire the
  halt to telegram or it remains one.
- Monster hunt: 2,840ish verifiable cells, 0 monsters, ~74-85 thin
  positives all artifact-class. Honest negative result; it consumed
  weeks to conclude what the 1m fee-trap math already implied. The
  books survived a hostile reconcile, which is the real asset.
- Quantum/topology/OFI lanes: produced the two strongest signals in
  the repo (trough W=16 59.4%, queue-imbalance 1.182x on 433K L2
  rows) and NOTHING trades them. ofi-interaction.py is the sole
  research-spec consumer in the whole codebase. The pipeline after
  measurement does not exist. MEASURE-THEN-ABANDON confirmed twice.
- External PRs: PR1 is the best hostile review the repo has received
  (one inherited error); PR2/PR3 are clean read-only tools; PR4 asks
  for a governance decision. Net positive, every number still needs
  the verify-first treatment (251-vs-253 and 400d cases prove it).
- The repo overall: 25 days in, zero deployable edge, one falsified
  10%/day goal, one broken mirror, and the live winners are the
  unvalidated stop variants. The durable assets: verification culture,
  fee/slippage evidence, two unconsumed signals, clean data. Highest-EV
  next move remains converting trough+queue-imb into a gated registry
  candidate or killing them with proof; second is making halts visible.

## 6. SELF-AUDIT OF THIS AUDIT (what this pass got wrong or killed)

- Self-kill 1: nearly reported "income capture broken, 1 funding fee
  in 23 days vs ~69 expected". Killed on verification: funding accrues
  while HOLDING; the position lived Sep 2 19:15 -> Sep 3 04:40 and
  crossed exactly one 8h boundary. 1 is correct.
- Self-kill 2: initial alignment spot-check in this pass mis-sliced
  (0/24) exactly like the Sep-3 session did; caught it IN-session by
  switching to the exact-value vote method before writing anything.
  The difference between E2 and the 09-03 error is process, not luck.
- Uncertainty kept honest: w0/w1/w2/w3 verdicts pending at doc time;
  this doc will be amended by an addendum commit rather than edited
  silently. The F2 experiment is an independent re-implementation, not
  a byte-level re-run of strategy-zoo.py internals (fill-timing pair
  is the claim; absolute levels differ from registry fold-weighted
  OOS quotes for structural reasons, stated above).

## 7. FIX QUEUE (updated; user GO per item, nothing fired)

- A0 (unchanged, still first): connector-state last_confirmed_qty ->
  0.0 + backfill the EXIT FILL row. Prevents the invisible rc-2 halt
  at the next BASE entry.
- A1 (unchanged): commit fix8 tree + refire snapshot; opencode fix9:
  fill dedup vs disk on (cid, price, qty, time), TTL orderId-path
  matching, test path wiring; NEW into fix9: append_income trancheId
  -> tranId key (L4).
- A-ERRATA (new, docs-only, 15 min): apply E1/E2/E3/E4 corrections
  into AUDIT-DEEP + PART2 as inline errata blocks; re-quote M-01
  evidence from CSV (F3); fix the 2874 headline to 2862 where it
  still stands; add the next-bar-open column note to STRATEGY-SPEC
  (F2).
- A-FRESH (new): restart the fresh-klines pipeline (root cause of the
  OFI anchor failure), re-point ofi-extractor to the live pull, then
  and only then restart-or-retire the OFI 2-week clock (user decision
  carried since 09-03). Fix the cron's last_status=ERROR first.
- A-VISIBILITY (new): crv-paper-tick halt delivery -> telegram (one
  cron field). A halt nobody sees is a decoration.
- A-PR-COMMS (new): post the 400d correction comment on PR1, the
  expect% note on PR2, None-guard request on PR3, answer PR4's four
  questions (user's call on each; comments are docs, mine to draft).
- A2/A3/A4/A5/A6 + B1-B4: unchanged from PART2 sec 6, with A-DATA
  downgraded per E2 (re-pull optional, unlock usable now).

## 8. EVIDENCE / REPRO (each < 2 min)

- E1: 2.6855 / 1.0005**729 = 1.8654 vs 1.6855 / 1.0005**729 = 1.1708.
- E2: exact-value vote script (gzip+csv, no pandas): for each higher-TF
  bar i, find 1m rows equal to its close, vote offset = pos - stride*i;
  expect one dominant constant offset with ~100% coverage (results in
  sec 1 E2). Wrong-offset control: scores ~0 by close-value rarity.
- F1: ls -la data/live/ (frozen timestamps) + grep -rln _fresh scripts/.
- F2: both-fill-model run, 400d 1h-ts, fee 0.05%/side, same masks;
  same-bar vs next-bar-open compounds in sec 3 F2 (ask and it lands
  in results/ as a CSV on GO).
- F3: worker w5 transcript (28/28 table) in research/audit-20260904-workers/.
- F4: wc + event counts on data/paper/paper-book.jsonl (259/253/512).
- F7: gh api repos/harshgounder/crvusdt/issues/{1,2,3,4}/comments => [].
- L1: cat data/paper/connector-state.json + connector --status (flat).
- Worker transcripts: w4 tranches (task-4), w5 data (task-5), w6
  corpus (task-6) preserved under research/audit-20260904-workers/;
  w0 PRs, w1 loop, w2 stats, w3 docs pending as addendum.
