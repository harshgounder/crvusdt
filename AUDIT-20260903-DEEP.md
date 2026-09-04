# AUDIT-20260903-DEEP.md: full-lab audit, two passes + both PRs adjudicated

> Written 2026-09-03 ~23:15 IST by Hermes (read-only audit + live probes;
> no source code changed). Every finding below is VERIFIED on disk/by
> execution unless explicitly marked UNVERIFIED. This file +
> CONTINUATION-20260903.md are the complete state for any new window.
> Read order for a new window: this file -> CONTINUATION-20260903.md ->
> INDEX.md. Verify claims before trusting them (procedure in section 8).

## 0. HEADLINE

The lab has a real, working paper loop and good per-era research
discipline, but a systemic INTEGRATION failure: research findings,
external reviews, and execution plans get written down and then NOT
consumed. 23 days of the most valuable gate (the 08-11 external review)
sat with zero of its 10 action items ticked. The strongest unexploited
result in the repo (trough W=16, 59.4%) has been sitting since 08-13
while the paper engine, built 08-20, has zero trough/queue features.
Both open PRs (from Kiki, Ayush's agent) are substantive and largely
VERIFIED CORRECT, including one new code-level fact the lab missed
(it is now fixed in the uncommitted working tree, see 2.3).

## 1. GIT / COMMIT STATE (the acute risk)

- HEAD = 2432521 (the fix8 BRIEF commit). The fix8 SOURCE is NOT
  committed. Only copy = dirty working tree. One disk crash = fix8 gone.
- Committed state is RED: HEAD connector suite = 98 pass / 4 fail
  (FIX3-C x2, FIX6-C x2). CONTINUATION/README say "102 tests, full
  chain 5/5": true for the fix7 era, false at this HEAD.
- Working tree suite = 124 pass / 2 fail (root causes in section 2).
- main is ahead of origin/main by 1 commit; 5 modified data files +
  2 modified scripts + 1 untracked report (wave-a refire) pending.
- .env hygiene VERIFIED CLEAN: gitignored (4e8e486), never appears in
  any git history touch (`git log --all -p -- .env` empty).

## 2. THE PAPER LOOP (fix8 state, verified by adversarial probes)

### 2.1 fix8 diff reviewed line-by-line + probed
- Kills fix7's "mirror in sync" gate (the P0 from CONTINUATION sec 6).
- New rule per spec: last_net advances ONLY on delta==0 or a fill seen
  this run (_f8_fills via cid-tagged TTL/trades paths). Correct.
- net==last_net with big drift -> reduce-only GTX correction order
  (live leftover case handled, no more rc-2 deadlock on stale position).
- net!=last_net, position matches neither baseline nor target, nothing
  tracked -> rc 2 operator halt (kept, correct).
- Probes (fake-exchange, outside suite): exact live corrupted state ->
  reduce-only SELL placed, rc 0, correct state; fresh entry net 0->+1 ->
  order placed, no deadlock; live --status: FLAT, 0 open orders, dry-run
  Delta +0. THE P0 ITSELF IS FIXED IN THE TREE.

### 2.2 P1 LANDMINE (found this audit, NOT in CONTINUATION)
- The 09-02 exit on demo-fapi DID fill: income.jsonl REALIZED_PNL
  +6.56 + 0.12 = +6.68 USDT. But fill-log.jsonl records it as
  SKIPPED / ARCHIVED_NO_FILLS, NO FILL row. Root cause (code read):
  process_ttl_orders matches userTrades via
  `t.get('clientOrderId') == o['clientOrderId']`: demo-fapi DROPS
  clientOrderId on userTrades (documented quirk #4!). fix6 built the
  orderId-linkage recovery for the -2013 path; the TTL resolution path
  never got it. So the exit's slippage datapoint exists only in
  income.jsonl, not the fill ledger.
- CONSEQUENCE: connector-state last_confirmed_qty is stuck at 823.9
  while the account is FLAT. Next BASE entry bar -> actual (0) matches
  neither 823.9 baseline nor new target -> rc 2 halt EVERY tick, and
  crv-paper-tick cron is deliver=local in a CLI-only setup -> THE HALT
  IS INVISIBLE. Loop dies silently at the next signal.
- UNBLOCK (reversible, runtime state only, NO source): set
  last_confirmed_qty=0.0 in data/paper/connector-state.json + backfill
  the EXIT FILL row from income/allOrders linkage into fill-log.jsonl.

### 2.3 The 2 red tests in the tree (root causes found, instrumented)
- FIX3-C "clamp note printed": TEST HYGIENE, not production. Tests
  monkeypatch tc.BOOK_PATH but read_book(path=BOOK_PATH) binds the
  DEFAULT AT IMPORT, so find_trigger_price scans the REAL paper-book
  (3 BASE rows after the test's frozen now, verified) and clamps at
  0.3616 instead of the fixture's 0.3641. This test gets worse every
  time the real book grows. FIX: pass paths through explicitly (source
  change, opencode round) or have tests use a temp book path that is
  actually wired.
- FIX8-D "EXIT FILL row logged": THE TEST IS RIGHT, CODE IS WRONG.
  Traced run: one order produces 2 identical append_fill calls (trades
  path tick 1 + TTL path tick 2). Dedup set in
  append_fills_from_trades is per-call only; anything still in
  placed_orders re-appends EVERY trade row each tick until TTL
  resolves. Production impact: up to ~5 duplicate FILL rows per order
  (10-min ticks). Corrupts the slippage dataset. FIX: dedupe against
  on-disk fill log on (clientOrderId, price, qty, time) before append.
- FIX8-D also exposes a UX fact: the fill path logs FILL fine, so the
  "EXIT FILL row" failure in the suite = the dedup check counts rows
  after the double-append (len(filled)==1 sees 2). Same root cause.

### 2.4 Paper-book ground truth (independent recompute)
- 512 rows, 110 BASE exits since loop start: mean -0.433%/tr; ALL FOUR
  strategies negative: candle3 -0.498, wr14 -0.485, zscore -0.759,
  rsi_fade -0.183. 6 open ATR/HARD positions +24%..+55% unrealized
  (entered 0.24-0.29, CRV ~0.3667). BASE signal exits kept fading a
  strong uptrend. Third-party agreement: PR2's report prints the exact
  same per-cell means (independent code, same data).
- This is NOT yet evidence the backtest edge is fake (n small, young
  window, backfill-heavy book), but it IS the pre-registered job of the
  registry re-test (~09-13, no cron exists yet; CONTINUATION sec 11).

## 3. BOTH PRs ADJUDICATED (Kiki / Ayush's agent, pixie-chan)

### PR #1: EXTERNAL-REVIEW-20260903.md (doc only, +120): VERDICT: strong, mostly CORRECT
Independently verified each claim at HEAD:
1. FEE UNDERCOUNT: CONFIRMED. walk-forward-validate.py lines 71/76
   `net *= (1 + ret - 0.0005)` = 0.05% ONCE per round trip; STRATEGY-SPEC
   says 0.05% PER SIDE (0.1% RT). 1.0005^729 = 1.4397 recomputed exactly.
   His "+168.55 -> ~+86.5%" is a rough aggregate deflator; a cleaner
   correction of the compound (divide by 1.44) lands ~+117%. Either way
   the headline is overstated by a third to a half. UNRESOLVED QUESTION
   stands: which fee model is real (spec text vs code disagree).
   ERRATA 09-04: the "+117%" line above is OUR math error (divided the
   GAIN by the deflator instead of the compound factor). Exact:
   2.6855 / 1.43966 = 1.8654 = +86.54%. Kiki's +86.5% stands; re-run
   with honest per-side fees on identical folds gives +86.57%, analytic
   CSV correction +86.41%. See AUDIT-20260904-REDACT.md E1.
2. OSCILLATOR ON OPEN PRICES ONLY: CONFIRMED. load_1h returns
   (openTime, open); williams_r gets the opens series. The spec %R uses
   highest-high/lowest-low. Three wr14 numbers exist (verified on disk:
   spec walk-forward +168.55%, zoo OOS +5.26% on 381t, registry tw_net
   +12.1% on 530t). The +168.55% headline describes a DIFFERENT
   indicator than STRATEGY-SPEC.md. This is the single most damaging
   finding in the whole audit trail and it is CORRECT.
3. last_confirmed_qty READ-ONLY AT HEAD: CONFIRMED (grep at HEAD: 4
   reads, 0 writes; load_connector_state default lacks the key).
   IMPORTANT: the uncommitted fix8 tree ADDS the persistent write he
   demands (post-fill positionRisk confirm). His review targets HEAD,
   which is accurate; when fix8 commits, this item closes.
4. run_reconcile prints "auto-correcting" without sending; TTL cancels
   ALL open orders: NOT individually verified (marked UNVERIFIED here;
   both plausible from the code read; low severity vs 1-3).
5. Verified-ok list: RE-CONFIRMED by us: walk-forward.csv compound =
   exactly +168.55%, 729 trades, trade-weighted wr 67.35% (note: spec
   says 66.9%: likely fold-avg vs trade-weighted, another small
   reconciliation the spec owes); 11,312 catalog rows; 2,640 sweep rows
   across 28 files (matches our count); root 400d klines corrupt + the
   headline data lives at a HARDCODED sibling path
   (/home/liebert511/crypto-quant-lab/data/crv/...): fresh-clone boot
   of walk-forward-validate.py is IMPOSSIBLE. Reproducibility hole.
6. His "our own discipline is good" read + the 4 open questions match
   this audit's independent conclusions.
RECOMMENDATION: merge PR #1 (doc-only contribution, all load-bearing
claims verified). Then answer his open questions 1-2 in STRATEGY-SPEC
rework (that IS external-review-0811 checklist item territory).

### PR #2: self-improvement report (+73 doc, +196 script): VERDICT: clean, useful, merge after 1 nit
- Source scan: no writes, no network, no subprocess, reads only
  paper-book.jsonl. CONFIRMED read-only as promised.
- Executed against the real 512-row book: works, and its per-cell
  stats INDEPENDENTLY MATCH this audit's recompute (candle3|BASE
  -0.4983% etc.). wr14|TIME-STOP early/late FLIP flagged (early +1.79%,
  late -1.14%): interesting, n=18, noise-dominated, fine as a watch.
- NIT: the "expect%" column is mean*n (cumulative cell return), not
  expectancy; rename the column or define it in the doc header.
- HARD-STOP cells -1.1% flat by construction (stop-only exits, no
  signal exit in that variant): his doc already says this; worth
  confirming with opencode's engine intent (was stop-only for HARD
  variants deliberate? if not, the engine has a variant-logic gap).
- His phase plan (MFE/MAE logging, monthly review glued to registry
  re-test) ALIGNS with this audit's A3/A6. The 4 open questions
  (wr14 truth engine, fee model, MFE/MAE approval, cadence) are the
  SAME decisions the 08-11 review demands.

## 4. THE PROMISED-LEDGER AUDIT (pass 2 findings, all file:line-checkable)

### 4.1 EXTERNAL-REVIEW-20260811.md: the real-money gate, 23 days open
README still says "(analysis pending)". Its 10-item checklist at EOF:
ALL 10 boxes UNCHECKED. Kiki's 09-03 PR independently confirms items
1 (stops: variants built but stop-variant RE-WALK-FORWARD never run;
engine ledger runs them, no OOS gate applied per variant), 2 (slippage
re-run: never; fee model itself now suspect per PR1), 3 (long/short
split: never), 4 (Bonferroni pattern table: never; 54 patterns p=0.022
"REAL" stands uncorrected), 6-10 all never. Partial credit he notes:
stop variants exist in the paper engine; zoo cross-asset answered the
"other coins" question honestly (all non-CRV die OOS): but the
reviewer's ask was a FROZEN-PARAM cross-asset run of the WR14+gate
spec, which is different and unactioned.
Reviewer's price-path claim (single-downtrend 400d window) was NEVER
verified against our own CSVs. Two-line pandas check, open since 08-11.
AND HIS MATH WAS NEVER CHECKED: he used external prices. The lab's
standard is verify-everything; this one input was trusted.

### 4.2 TOPOLOGY-NEXT-PLAN.md: decision tree, ~60% executed, tail rots
- 0a venue re-select: DONE in substance (MEXC out, Hyperliquid/USDC-M/
  Lighter verified, fee-engine-venues PASSES on ALL-DOWN+UP-VOL
  baseline: Lighter 0/0 +0.086%/tr). Promised artifact
  MEXC-FEES-VERIFIED.md: MISSING.
- 0b X1 OOS: DONE, FAILED (1/3 cross-coin, CRV split -3.5pp), Phase 1
  X1 branch correctly killed per the tree.
- PHASE 2 (the promised ONE-script feature batch: causal 0D persistence
  + merge-tree 24%, DC overshoot 18%, recovery fraction 14%,
  Betti/Euler 12%): NEVER BUILT. scripts/topology-feature-batch.py and
  TOPOLOGY-FEATURE-BATCH-FINDINGS.md do not exist. The lab scattered
  into quantum-suite one-offs instead. Some items (DC overshoot,
  extrema) WERE later run under quantum-suite: but the +0.5pp-OOS
  batch gate with the per-feature kill design never ran as specced.
- PHASE 3a OFI extractor: BUILT. PHASE 3b (pre-registered test at
  2-week mature tape): NEVER RUN. Tape is 23+ DAYS old. The 2-week
  gate is 9 days past due. Worse: the nightly reports EXACT bars
  "still all dropped" EVERY NIGHT since ~08-12: meaning the anchored
  seq-id reconstruction may be broken at the extractor level, and
  nobody investigates because the cron "honestly reports" and
  delivers. 23 nights of silent failure with a green-looking report.
  USER DECISION (restart clock vs amend spec) pending since 09-03.
- PHASE 4 (madogram/Higuchi/Takens classifier upgrade) + the promised
  per-phase artifact rule ("USER-IDEAS-LOG note, SESSION-LOG entry,
  commit+push, ad-hoc verify"): partially done (braid = 23b ran as
  idea, 3/3 KILL, honest constant-array artifact catch = good).
- S3 paper-trade the +EV micro pattern on a 0-fee venue: NOT DONE.
  The loop that was built instead mirrors the 1h REGISTRY strategies
  (which have the fee+oscillator problems from PR1). The one pattern
  that survived all fee gates (ALL-DOWN+UP-VOL) is NOT in the paper
  engine at all. grep confirms: engine has 0 ALL-DOWN features.

### 4.3 QUANTUM-SUITE-SYNTHESIS.md (08-13): real results, zero consumption
- TROUGH=BUY W=16: 59.4% next-1-buy, CI99 [0.587,0.599], monotone
  window ladder, 1.206x, on CRV mid-price. STRONGEST measured signal
  in the lab after the registry. Never tested at 5m/1h, never
  registry-candidate (M-05), never engine feature. One week later the
  engine was built WITHOUT it. (grep: engine/registry have zero
  trough/imb references.)
- QUEUE IMBALANCE top-1: 58.2%, 1.182x, and trough x imb interaction
  (1.087 vs 0.996). L2 recorder keeps 60s snaps + diffDepth daily.
  23 more days of data accumulated with NO consumer except the broken
  EXACT path.
- The queue-imbalance report's OWN ranked next-steps (#3 "test causal
  trough x QI1 x OFI: VERY HIGH") never run.
- Cross-coin trough death was self-caught via embargo (exemplary).
  The CRV-only survivor is still untested at tradable horizons.
- Power-law 1.21 formally REJECTED (Weibull wins): but the electron-
  cloud FINDINGS doc (08-12) still advertises "quanta NOT random
  (CV=78, power-law 1.21)" with no pointer to the rejection. README
  line for lane H repeats it. Stale headline, fix on next doc pass.

### 4.4 WAVE A + research corpus: usage debt paid in FORMAT, not ACTION
- Wave A original: PARTIAL contract (12 URLs). Refire (09-03, run
  trun_5eaca51a81754e7f82302...): 92 unique URLs, EXTRACTION x2 +
  USAGE MAP + CITATION REGISTER + [CLAIMED]/[MEASURED] labels:
  FORMAT contract PASSES.
- The refire's 10-action USAGE MAP (freqtrade lookahead-analysis run,
  fee-inclusive baseline w/ buy-and-hold + no-trade controls, Jesse
  cross-check, sub-candle fill challenge, accepted-vs-filled paper
  log, Hummingbot executor port, Nautilus book replay, bounded grid,
  capped DCA, TradingView last): ZERO actions triaged accept/reject,
  zero briefs, zero crons. Two refire reports now exist (65KB + 61KB)
  and the repo's response is a file paste. THE CONTRACT NEEDS A
  LEDGER: every usage-map row gets ACCEPT (brief+owner+cron) or
  REJECT (tombstone reason), or "landed" means nothing.
- Same disease in research/*.content.md (6 factor-tree reports +
  paywalled-data + quantum-suite 4 reports): each ends with decision-
  ready actions (Egorov collateral health monitor, exchange-inflow
  alarm, unlock-cluster watch, Kalman/quantile baselines, 317-trade
  sample-size design...). ZERO hooks in scripts/engine/registry/crons.
  Read-once corpus. The influence-tree report literally says the
  model must encode founder-leverage interactions; the engine is 4
  candle oscillators.

### 4.5 MONSTER-HUNT LEDGER drift (worse than "2874 vs 2862")
- Per-tranche reconciliation NEVER happened (the 08-14 audit fixed the
  cumulative only). Measured now:
  - tranche 22 doc: "60 cells" + range 2901-3000, but sweep ref =
    sweep-t18's CSV (t18's own doc: 2201-2300). No tranche22 script,
    no results/sweep-t22. FINDINGS-22 IS A COPY OF THE T18 TEMPLATE
    WITH THE T18 ARTIFACT PATH STILL IN IT.
  - t21 doc "108 cells" vs sweep-t21 CSV 56 rows; t23 doc "44" vs CSV
    117 rows. Findings-vs-CSV disagreements exist in BOTH directions,
    multiple tranches. 28 CSVs sum 2640 + t1 screen 222 = 2862 vs the
    2874 claim (t1 sweep CSV missing; t22 missing; rounding of a
    killed-dup? unknown until reconciled).
  - "74 thin positives, all killed" = per-tranche prose, no machine
    artifact. The sih-era lesson (gate-check.py: structure claims get
    MACHINE GATES) was never applied here.
- Verdict (0 monsters, 4 survivors) is probably still right, but the
  books are untrustworthy at the cell level, and the whole point of
  the hunt was books you can trust.

### 4.6 TAPE + INFRA reality
- 5 gaps > 2 min in the last 3 trade-tape days; 23,820s (6.6h) lost,
  incl the documented Sep1 22:29 -> Sep2 04:06 power-off. Recorder
  itself: alive 37h straight, tape current to the second (verified:
  last event ts within 0.4s of wall clock). 10-min OI/taker/snaps
  cadence intact.
- Keep-awake decision (open since 08-12) directly throttles OFI verdict
  quality + registry evidence growth. Still unowned.
- liq lane: 23d zero events; "functional test on a high-liq symbol"
  written 08-14, never scheduled. A 10-min BTCUSDT forceOrder probe
  would close or damn the lane permanently. Still UNVERIFIED per README.
- Phantom-trade p=0 rows: documented, filter mandated for consumers,
  but NO enforcement gate anywhere (class-wide "all consumers filter
  p>0" is prose, not a check).
- OFI APPROX mode self-declared structurally invalid (+0.18 refresh
  artifact, numbers not shipped): honest and correct.

### 4.7 DOCS-vs-DISK staleness (fix on next doc pass)
- README/CONTINUATION P0 language: fixed in tree, NOT committed ->
  docs describe HEAD accurately, tree inaccurately. Rewrite when fix8
  commits.
- "Tests: engine 8 + connector 102": engine has 9 test functions (all
  pass); connector tree has 32 test functions / 126 checks. Numbers in
  docs are check-counts at the fix7 era. Restate as "engine 9 +
  connector 32" post-commit, or count checks, but ONE convention.
- "102 tests, full-chain ad-hoc 5/5" at HEAD is FALSE (4 red at HEAD).
- electron-cloud power-law 1.21 stale headline (see 4.3).
- README "Recorder: systemd-hardened": service runs as USER systemd
  (crv-recorder.service + crv-watchdog.timer in ~/.config/systemd/
  user/), enabled, alive. Claim true, location noted for the new window.

## 5. WHAT IS GENUINELY STRONG (so the verdict stays honest)

- fix8 sync-advance design + the reduce-only correction path: correct,
  probed adversarially, matches the spec written in CONTINUATION sec 6.
- Embargo/self-review culture: quantum-suite killed its OWN 1.95x
  cross-coin result via embargo test; braid caught its own constant-
  array artifact; OFI APPROX refused to ship numbers. This is rare and
  good. The uneven part is that the SAME standard never got applied to
  the headline WR14 number (open-price oscillator!) or per-tranche
  monster-hunt books.
- Demo-account safety: kill switches fired correctly in the wild twice
  (halt chain), keys never committed (verified), sizing tiny, post-only
  clamp real (saved 2.5% on entry 1).
- Wave-A refire content is actually useful (capability-vs-evidence
  ladder, fee-drag first-order, walk-forward-before-tuning): it agrees
  with, and would have prevented, the PR1 fee/oscillator embarrassments.

## 6. THE META PATTERN (one sentence, for every future window)

Every era of this repo ends with a doc full of "next:" promises, and
every new window reads the doc, trusts its FORMAT, builds something
new, and lets the promised tail rot. Fix = a MACHINE gate (see 7), not
more prose.

## 7. FIX LIST (ranked, user-GO required per item; nothing fired yet)

- A0 (state unblock, no source): connector-state
  last_confirmed_qty -> 0.0 + backfill EXIT FILL row into fill-log from
  income/allOrders linkage. Prevents the silent rc-2 halt at the next
  signal (sec 2.2). Reversible; document in commit msg.
- A1 (git safety, first): commit fix8 tree + refire report + paper
  snapshot (with a decision: gitignore vs commit the 3 pure-runtime
  files; CONTINUATION sec 9 recommends gitignore runtime, commit
  milestones), push, then FIX3-C/FIX8-D source fixes via opencode
  brief (fix9: dedupe fills on (cid,price,qty,time) vs disk; TTL
  orderId-path matching for demo quirk #4; wire explicit paths into
  read_book for tests). Green-gate: 0 red before commit.
- A2 (machine gate, sih-lesson port): scripts/gate-check.py for THIS
  repo: suite counts match docs; promised-artifact ledger
  (TOPOLOGY-NEXT-PLAN + external-review-20260811 + wave-A usage maps
  each row has status ACCEPTED/REJECTED/DONE with artifact path);
  monster-hunt per-tranche findings-vs-CSV row reconciliation;
  tape-gap detector; consumer-filters-p>0 check. MANDATORY first
  action in new windows, exit 0 = safe.
- A3 (the keystone, 23 days late): action EXTERNAL-REVIEW-20260811 -
  10 boxes each DONE or REJECTED-with-reason, starting with: verify
  his price-path against our CSVs; long/short split of walk-forward;
  slippage sensitivity; funding CARRY booking; RE-WALK-FORWARD the
  stop variants; Bonferroni table. AND fold PR1 into it: pick the
  truth engine for wr14 + the real fee model, then RESTATE the
  headline honestly everywhere (README, STRATEGY-SPEC, INDEX,
  MONSTER-REGISTRY). This gates any future real-money conversation.
- A4 (shelf retrieval): trough W=16 + queue-imb + trough x imb at
  5m/1h horizons with the embargo harness on 23d of tape + 400d
  1h klines (clean data caveat: crypto-quant-lab path). Survives ->
  registry candidate M-05 with pre-registered OOS; dies -> write the
  kill. This is the highest unexploited EV item in the repo.
- A5 (OFI, past due): fix the EXACT-bar drop (anchored reconstruction)
  as its own opencode bug round, THEN run the frozen pre-registered
  test on mature tape, THEN restart/retire the 2-week clock per user.
- A6 (integration, closes the disease): wave-A usage-map ledger
  triage (10 rows accept/reject) + factor-tree action-lists ledger +
  ALL-DOWN+UP-VOL into the paper engine (it is the ONLY pattern that
  passed fee gates; S3 of the topology plan, unactioned) + registry
  re-test cron (~09-13 due) + liq-lane probe + keep-awake decision.

## 8. NEW-WINDOW PROCEDURE (for this audit's findings)

1. Read this file + CONTINUATION-20260903.md.
2. Re-verify (cheap, <5 min):
   - `git status --short` -> if scripts/testnet-connector.py still
     dirty: fix8 NOT committed, A1 is the first action, suite =
     `cd ~/crvusdt && .venv/bin/python scripts/test-testnet-connector.py`
     (expect 124/2 while tree state holds).
   - `cat data/paper/connector-state.json | grep last_confirmed_qty`
     -> if 823.9 while `--status` shows flat: A0 landmine STILL LIVE.
   - `.venv/bin/python scripts/testnet-connector.py --status` -> account
     truth; compare vs BASE positions in data/paper/state.json.
   - PRs: `gh pr list` -> if #1/#2 still OPEN, this file's section 3
     IS the adjudication; user decision on merge remains.
3. DO NOT re-plan from scratch: A0-A6 above are the queue; user GO per
   item (hard rule: plan first, explicit GO, then fire).
4. If you are Kiki or another external agent: leave findings as PR/issue
   with file:line refs; this repo answers with verification, not vibes.

## 9. EVIDENCE APPENDIX (how each load-bearing claim was produced)

- Suites: run fresh in tree (124/2) and in stashed HEAD state (98/4);
  stash+pop round-trips verified clean after.
- fix8 probes + double-append trace + FIX3-C trace: ad-hoc fake-exchange
  scripts under /tmp (append_fill traced with stack prints; frozen-time
  monkeypatches). Reproduce: section 2 procedures; delete after use per
  repo convention (they were throwaway).
- Compound recompute of walk-forward.csv: product(1+test_net) = +168.55%,
  sum test_trades = 729, trade-weighted wr = 67.35% (all exact).
- Fee deflator 1.0005^729 = 1.4397 (exact recompute of Kiki's number).
- Sweep CSV count: 28 files, 2,640 data rows (per-file tallies taken);
  t1 screen 222; catalog 11,312 rows.
- Tape gaps: ts-continuity scan of data/live/trades/2026090{1,2,3}.
  jsonl, threshold 120s. Recorder liveness: last event within 0.4s of
  wall clock + `systemctl --user status crv-recorder.service` (active
  37h).
- PR2 scan: source grep (no write/network/subprocess) + executed against
  real book; per-cell stats match independent recompute.
- .env: `git log --all -p -- .env` empty; `git ls-files` lacks .env.
