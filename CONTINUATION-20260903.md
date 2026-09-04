# CONTINUATION: read this first in the new window

> **SUPERSEDED PARTIALLY by AUDIT-20260903-DEEP.md (written later the same
> day): fix8 IS IMPLEMENTED in the working tree (uncommitted), the P0 is
> fixed in-tree, and a NEW P1 landmine exists (last_confirmed_qty stuck
> 823.9 vs flat account -> silent rc-2 halt at next signal). Read the
> AUDIT file first, then this one, per its section 8 procedure. Both PRs
> (Kiki) adjudicated there too.**

> Written 2026-09-03 ~09:30 IST after the user ordered a full context
> handoff. Everything below is VERIFIED on disk/live unless marked
> otherwise. Repo: /home/liebert511/crvusdt (GitHub: harshgounder/crvusdt).
> HEAD at writing: 2d9f2a2 pushed, tree dirty with paper data + untracked
> research/wave-a/ (see section 9).

## 0. ONE-PARAGRAPH STATE

CRVUSDT paper-trading loop is LIVE on Binance demo (demo.binance.com,
not real money): a signal engine computes 4 registry strategies on CRV
1h, a connector mirrors their NET aggregate position onto the demo
futures account via post-only orders, and a 10-min cron ticks the loop.
First trade completed and booked (LONG 823.9 CRV @ 0.3549, +1.84% at
last check). Research wave A (crypto bots/strats) landed from
parallel.ai with an extraction contract; a refire with a hardened
contract is QUEUED as the next research action. ONE LIVE BUG EXISTS
RIGHT NOW (section 4, P0): the engine exited all BASE positions on the
2026-09-03 02:00 UTC bar but the demo account still holds the LONG
position; the tick loop is silently wrong until fixed. DO NOT assume
the position mirrors the book until that bug is fixed and verified.

## 1. THE MISSION (what this repo is)

Single-coin quant research + paper trading on CRVUSDT 1h:
- validated monster registry (4 strategies with OOS evidence):
  candle3, rsi_fade, zscore, wr14 (see MONSTER-REGISTRY.md)
- monster hunt: 2,874 indicator cells swept across 30 tranches,
  0 monsters beyond the registry (FINDINGS-01..34)
- live tape recorder (systemd crv-recorder.service), OFI pipeline,
  correlation battery, quantum/topology lanes: all documented in
  INDEX.md + README.md
- paper/testnet execution loop (NEW, this session): phase 1 signal
  engine + phase 2 connector, keys in .env (gitignored), cron tick

Hard user rules (do not violate):
- ALL source code via opencode CLI (Hermes = architect/reviewer:
  briefs, audits, tests, commits; direct fixes ONLY with explicit
  user OK per 08-20 override, and even then prefer opencode)
- no em dashes anywhere, no AI-tell words
- never delete without per-item approval; reversible fixes OK + logged
- fish shell on the host: no `&&`, use `;`
- commit every verified state (lesson: lost a fix round to git checkout)
- hostile verification after every opencode round (I read source,
  re-run tests, recompute independently, ad-hoc script then delete it)

## 2. TOOLING ROUTES (hard-won, do not relearn)

- opencode: works ONLY with `--model ollama-cloud/deepseek-v4-flash:0731`.
  glm-5.3-flash silently exits (reasoning tokens eat the budget,
  opencode sees empty content). Key in ~/.config/opencode/opencode.json
  (repaired this session: old key was infer-401, swapped to Hermes'
  OLLAMA_API_KEY from ~/.hermes/.env).
- parallel.ai API CHANGED (2026-09-02 discovery): auth header is
  `x-api-key` (NOT `api_key`), processor is `base` or `pro` ('lite'
  is REMOVED), search_queries must be an ARRAY, tasks created via
  POST https://api.parallel.ai/v1beta/tasks/runs with body
  {"input": ..., "processor": "pro"} -> 202 + run_id.
  POLLING IS A DIFFERENT API VERSION: GET /v1/tasks/runs/{run_id}
  (v1, not v1beta; v1beta poll 404s; /v1beta/runs is a different
  product = 401 "Product(s) unavailable").
- keys: ~/Desktop/parallel spams, one per line, newest at bottom;
  113+ ALIVE (the old "all 357 dead" verdicts were probe-shape
  artifacts). rotation: newest-first, skip 401/402/403.
- key pool launcher script: scripts/parallel-wave-a.py (correct shape).

## 3. THE TRADING LOOP (components + exact paths)

```
scripts/paper-signal-engine.py   phase 1: fetches CRV 1h klines
  (keyless fapi), computes candle3/rsi_fade/zscore/wr14 x 4 stop
  variants (BASE/HARD-STOP/ATR-STOP/TIME-STOP), funding-HISTORY gate
  per bar, closed-bars-only, writes data/paper/paper-book.jsonl
  (ENTRY/EXIT events) + data/paper/state.json (open positions).
  8 tests: scripts/test-paper-signal-engine.py
scripts/testnet-connector.py     phase 2: reads the book + state,
  computes net = sum(BASE books signed), places post-only GTX delta
  orders on demo-fapi, TTL 1h, kill switches (-50 daily realized PnL,
  3 consecutive API errors), fill-log + income capture.
  102 tests: scripts/test-testnet-connector.py
scripts/paper-tick.sh            cron wrapper: engine then connector
  --live; SILENT (rc 0, no output) when nothing happened; rc 2 =
  drift/operator; rc 1 = engine fetch fail. Cron e936f7f4294f every
  10 min (no_agent, script mode, script copy in ~/.hermes/scripts/).
data/paper/                      paper-book.jsonl (510 lines),
  state.json, connector-state.json, fill-log.jsonl, income.jsonl
  (gitignored data? NO: paper data IS tracked; connector-state.json +
  income.jsonl + fill-log.jsonl currently untracked, DECIDE: commit
  or gitignore, recommend gitignore for runtime state, commit
  snapshots on milestones)
```

DEMO ACCOUNT: keys in ~/crvusdt/.env (BINANCE_DEMO_API_KEY/_SECRET,
0600, gitignored, committed .gitignore guard 4e8e486). VERIFIED
demo-scoped: demo-fapi 200 / real api.binance.com 403. UI:
https://demo.binance.com/en/futures/CRVUSDT (user's own login).
Sizing: 100 USDT notional per strategy, net aggregate, 2x cross.

## 4. DEMO-FAPI QUIRKS (all found live, all handled in code)

1. /fapi/v1/marginType rejects EVERY encoding with -1102 even though
   the account IS cross: code treats -1102 as soft-success after
   verifying cross via positionRisk. Never counts toward the halt.
2. min notional 5 USDT (probe order had to be >= 5).
3. filled orders vanish from /fapi/v1/order lookups fast:
   -2013 "Order does not exist" => archived. Resolution = userTrades
   fallback (FIX6).
4. userTrades rows DO NOT include clientOrderId on demo-fapi. Link
   fills to orders via allOrders orderId <-> clientOrderId, then
   userTrades orderId match.
5. marginType/leverage/margin endpoints: -4046 "no need" = success.

## 5. FIX ROUND HISTORY (7 rounds, what each was, why)

- FIX1 (phase1): funding gate poisoned by today's rate on backlog
  bars -> fetch funding HISTORY per bar; TIME-STOP used array index
  -> open-time; incomplete live bar processed -> closed-bars-only.
- FIX2: migration fabricated entry_ot from array indices -> drop
  legacy positions with warning (never fabricate).
- FIX3 (phase2): hardcoded fallback price 0.3674 -> premiumIndex;
  tick/step literals -> exchangeInfo; retry-inconsistent
  clientOrderId -> deterministic sha256(net|DELTA|net|bar_ts);
  no TTL cancel -> tracked placed_orders + 1h TTL; unwired kill
  switch -> daily-PnL halt + 3-consec-error halt (month-safe
  midnight math); vacuous slippage log -> intended-price reference.
- FIX4: first-run deadlock (drift vs TARGET net) -> baseline =
  last known net.
- FIX5: demo marginType quirk (-1102 soft-success, see above).
- FIX6: archived-order resolution (-2013 -> userTrades fallback,
  FILL/SKIPPED rows); mirror-in-sync state advance.
- FIX7: drift-gate math was unsatisfiable by construction
  (net*NOTIONAL/mark vs fixed signal-price qty = permanent phantom
  drift) -> baseline = last_confirmed_qty when book unchanged; sync
  gate hardened; test runner prints FAILED check names.
- PENDING FIX8 (section 6): sync-advance fired on book CHANGE.

## 6. P0 LIVE BUG RIGHT NOW (the reason this doc exists)

STATE (verified 09-03 ~09:15 IST):
- engine book: ALL 3 BASE positions EXITED on bar 02:00 UTC
  (candle3, wr14, rsi_fade, reason BASE_SIGNAL; zscore was flat).
  Engine net = 0. paper-book.jsonl line 510.
- demo account: STILL LONG 823.9 CRV @ 0.3549 (positionAmt 823.9).
- connector-state: last_net = 0 (WRONG: the -3 delta exit was never
  sent), last_confirmed_qty = 823.9, placed_orders empty.
- tick cron: silent rc 0 every 10 min (looks healthy, is wrong).

ROOT CAUSE (reconstructed): fix7's mirror-in-sync gate
`delta != 0 AND no_open_orders AND actual_qty == last_confirmed_qty`
fired on the EXIT bar: delta = 0 - 3 = -3 (nonzero), position was
static (nothing resting, no fills since), so the gate treated
"position unchanged" as "in sync" and advanced last_net 3 -> 0
WITHOUT sending the exit. The gate conflated "nothing happened on
the account" with "the book matches the account".

CORRECT RULE (FIX8 to implement via opencode):
- sync-advance ONLY when delta == 0 (no-op) OR immediately after a
  FILL of the delta order that produced net (position now matches
  the NEW net, verified via fill-log/userTrades).
- if delta != 0 and no order exists for that delta: PLACE THE DELTA
  ORDER (this is the normal path that was skipped).
- never advance last_net toward net without a fill or a delta==0.
IMMEDIATE UNBLOCK (reversible, documented): manually SELL 823.9 CRV
reduce-only on demo-fapi (or place via connector after FIX8), then
set connector-state last_net = 0 and last_confirmed_qty = 0.
DECISION FOR USER: whether to hand-close the 823.9 now (1 market
order) or leave it until FIX8 lands and let the connector close it
cleanly. Recommend: FIX8 first (it is a 15-min opencode round),
then let the connector close the position and BOOK the exit for
real (that also produces the exit-slippage datapoint).

VERIFICATION REQUIRED AFTER FIX8 (ad-hoc script then delete):
- suite fresh 102+ (new tests: exit-delta placed after book change;
  sync-advance does NOT fire when delta != 0 and no fill)
- account position returns to ~0 after the connector's exit order
  fills; connector-state last_net = 0; last_confirmed_qty = 0
- fill-log gains the EXIT FILL row with real slippage.

## 7. RESEARCH STATE (waves, contracts, debt)

- usage-debt CONTRACT (user-ordered): every research wave MUST land
  with (a) EXTRACTION sections, (b) USAGE MAP for crvusdt, (c)
  CLAIMED-vs-MEASURED labels, or the run is rejected. Enforced in
  WAVE-A-BRIEF.md (repo root, committed).
- WAVE A (crypto bots + strategies): COMPLETED + LANDED.
  research/wave-a/wave-a-report.md (64,553 chars, pro tier,
  run trun_5eaca51a81754e7fba7e23aeb64fa739).
  Verdict: PARTIAL FAIL on contract: only 12 unique URLs (need 50+;
  the run carried 5 citation objects) and zero coverage of octobot/
  3commas/TradingView-signal/copy-trading. Length + 3 sections +
  claim labeling all passed. Extraction + usage map ARE in the
  report (lines ~352-460) and were delivered by the watcher.
- WAVE A REFIRE (QUEUED, user said fire whatever I want): harden
  WAVE-A-BRIEF.md first: "50+ distinct inline citation URLs, each
  claim cluster carries one" + "minimum coverage list is HARD:
  freqtrade, hummingbot, jesse, nautilus, octobot, 3commas-class
  SaaS bots, TradingView-signal bots, DCA/grid fee autopsy,
  copy-trading platforms, 2025-2026 new entrants" + keep
  CLAIMED/MEASURED + 3 sections. Then fire a NEW task (same
  scripts/parallel-wave-a.py; change nothing else). Do NOT delete
  the old report; suffix the new one.
- WAVES B + C (STAGED, not fired): B = clone-and-study queue from
  the arsenal census (P1 Codeberg preservation, P2 tradeblocks,
  P3 quantbox-engine, P4 npm audits, P5 WonderTrader dedupe,
  P6 GitVerse quarterly, P7 blueprint into crvusdt) under the same
  contract; C = ecosystem fires L5 copy-traders, L4 prop rules,
  L6 retail bot autopsy. Territory is wave-built (crypto-tooling-
  arsenal census + ECOSYSTEM-MAP.md in ai-algo-trading-census);
  DO NOT invent field universes from the head (hard rule 08-26).
- census repo (ai-algo-trading-census): angle16 split, angle3
  refire, angle17 refire + SYNTHESIS.md still queued (separate repo,
  not tonight's scope unless user says).
- key pool: 113+ alive (correct API shape). ~/Desktop/parallel spams,
  newest-first rotation.

## 8. WATCHERS / CRONS (state as of 09-03 ~09:15 IST)

- crv-paper-tick (e936f7f4294f): every 10 min, script mode, ENABLED,
  healthy, silent-unless-events. NOTE: currently silently wrong
  because of the section 6 bug (it thinks it is in sync).
- crv-wave-a-watch (4236595a1010): PAUSED BY THE WATCHER ITSELF
  (mission completed, 4x duplicate delivery = spam; documented in
  its output). Resume only for a REFIRE landing, or replace with a
  new watcher job for the refire run id.
- ofi-nightly-extract (c8506eebe4f6): 02:00 IST nightly, pinned
  glm-5.3-flash/ollama-cloud, healthy. Honest reports: EXACT bars
  still all dropped (tape gaps). Pre-registered 2-week verdict
  CANNOT be met on this tape. USER DECISION PENDING: restart the
  2-week clock (recommended) vs amend the spec.
- recorder (systemd crv-recorder.service + crv-watchdog.timer):
  healthy. Tape hole history: laptop power-off Sep 1 22:29 ->
  Sep 2 04:06 UTC; DNS failures Aug 31. If the OFI verdict matters,
  laptop must stop sleeping during recording hours (user decision).
- liq lane: UNVERIFIED (4 silent live probes incl 15-min all-market;
  22d tape zero events; OI flat on dump days). Documented in README.

## 9. REPO / COMMIT MAP (what is where)

- HEAD 2d9f2a2 pushed at doc-writing time. Tree dirty:
  data/paper/* runtime state (paper-book, state, connector-state,
  fill-log, income) and research/wave-a/ (task-id + report).
  CLEANUP TASK (new window): commit research/wave-a/ + a snapshot
  of the paper data; gitignore the pure-runtime files if desired.
- docs/: PHASE1 + PHASE2 briefs (all fix rounds documented).
  NO brief files for fix4/fix7 (fix4 was inline in the fix3 rerun
  prompt; fix7 was hand-edited under the 08-20 override with ad-hoc
  verification). If the user wants strict brief coverage, add
  retro-briefs; do not fabricate history.
- scripts/: paper-signal-engine.py, testnet-connector.py,
  paper-tick.sh, parallel-wave-a.py (launcher, correct API shape),
  l2-recorder.py, ofi-extractor.py, zoo-edge-gate.py, ~40 more.
- research/wave-a/: task-id.txt + wave-a-report.md (UNCOMMITTED).
- README.md/INDEX.md: updated through the audit (liq UNVERIFIED,
  phantom-trade quirk, tranche 31 content). NEXT tranche = 31
  (CDL candle block, 31 kline-computable + 69 needs-other-data).
- registry: MONSTER-REGISTRY.md M-01..M-04; monthly re-test due
  ~09-13 (rolling 400d, 11-fold walk-forward via zoo-edge-gate.py).

## 10. HOW TO ANALYZE WHAT-IS-WHAT (procedure for the new window)

1. Read this file top to bottom. Then INDEX.md, then README.md.
2. Verify claims, do not trust them (the whole session's lesson):
   - trading loop: bash scripts/paper-tick.sh (expect silence rc 0),
     then .venv/bin/python scripts/testnet-connector.py --status
     and compare against data/paper/state.json BASE positions.
     ANY mismatch = section 6 bug still open.
   - tests: run BOTH suites fresh (paper engine 8, connector 102).
   - wave A: read research/wave-a/wave-a-report.md sections at
     lines ~352+ (extraction + usage map). Judge the citation
     density yourself (count unique http URLs).
   - keys: probe 1 key with the CORRECT shape (section 2) before
     any wave: 401/402 = dead, 200 = alive.
3. Then execute, in this order (user GO already given for refire):
   a. FIX8 brief -> opencode (deepseek model, see section 2) ->
      hostile pass (ad-hoc script, delete after) -> commit.
      Let the connector close the 823.9 exit and book it.
   b. Wave A refire (hardened brief) -> new watcher cron for the
      new run id (poll /v1/tasks/runs/{id}).
   c. On landing: extraction + usage map delivery; then waves B+C
      briefs (territory already wave-built; usage-map contract).
   d. Offer the registry re-test cron (~09-13 due).
4. NEVER: start waves without GO, define universes from the head,
   hand-write source (opencode only), print keys, git commit
   runtime state without a snapshot decision, em dashes.

## 11. OPEN USER DECISIONS (carried over, do not lose)

1. OFI 2-week clock: restart (recommended) / amend / hold.
2. external-review checklist session (10 items, the real-money
   gate): not started. Free, keyless.
3. tranche 31 (CDL block) whenever grind is wanted.
4. laptop keep-awake during recording hours (OFI + tape quality).
5. keys: user adding more continuously; rotation handles it.
6. whether to keep 16-variant paper books or trim (current: 4
   strategies x 4 variants in the engine ledger; connector mirrors
   BASE only).

## ADDENDUM 09-04 (post-freeze events; read AUDIT-20260904-REDACT.md + ADDENDUM-A/B first)

1. A0 EXECUTED 09-04 ~19:35 IST: last_confirmed_qty 823.9 -> 0.0
   (account verified flat before flip; snapshot /tmp/connector-state
   .pre-A0.json; two manual ticks rc=0, state held 0.0). Paper-tick
   cron deliver changed local -> telegram (error alerts now reach
   the phone; idle ticks stay silent).
2. PRs 1-4 (pixie-chan) all MERGED 09-04 ~14:04 UTC rebase, after
   per-PR adjudication comments posted on every thread. INDEX rows
   added for all 4 artifacts.
3. Post-freeze defects found (fix9 scope): fix8-D double-append
   (connector:721, per-tick while pending), restart duplicate-order
   race (probe-proven), halt.json never expires (P1), income dedup
   key (trancheId vs tranId) drops same-ms rows, cron wrapper blind
   to reduce-only corrections, flat-side correction -2022 hole,
   trades_per_day 60x inflation on 1h rows.
4. Fresh-klines pipeline found FROZEN since Aug 12 (data/live/
   klines-*-fresh): OFI nightly extractor anchored against dead
   klines = root-cause candidate for the EXACT-bars-all-dropped
   nights. A-FRESH refresh queued.
5. Statistical posture after honest re-runs: headline chain +168.55
   raw -> +86.57 honest-fee -> +136.52 true-%R honest-fee; fold-level
   t=1.90 (not significant); M-04 locked-rule margin +2.74% tw; same
   -bar-close optimism quantified on all zoo engines. VALIDATED label
   is provisional until R-series reruns with next-open fills.
