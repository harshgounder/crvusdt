# PHASE2-FIX9-BRIEF.md: fix9 batch, TDD, one fix per commit

> Executor: opencode CLI (muse-spark-1.3-contributor). Commander (Hermes/glm)
> reviews every diff and runs the gates. ONE fix at a time, never batch.

## Context (read first)

- Repo: /home/liebert511/crvusdt (private, main, linear history)
- Current HEAD after fix8 commit: 11a93c6
- The audit (AUDIT-20260904-REDACT.md + ADDENDUM-A/B) proved these defects.
- Test suites: scripts/test-testnet-connector.py (has 2 intentionally-RED
  repro tests: FIX3-C binding, FIX8-D EXIT-FILL), scripts/test-paper-signal-engine.py (100% green baseline)
- Rules: NO em dashes in code or comments. NO AI-tell words. Fish shell on
  this host (use ; not &&) but the suites run under python directly.
- Every fix: (1) make the failing repro test GREEN with a minimal diff,
  (2) both suites no worse than baseline (only the remaining REDs may stay
  red), (3) commit with the fix9-X tag in the message, (4) STOP for review.
  Do not refactor beyond the fix. Do not touch data/ or state files.

## fix9-a: fill dedup across ticks (greens FIX8-D)

Defect (ADDENDUM-A W1): append_fills_from_trades (scripts/testnet-connector.py
:681-721) builds `known` from the CURRENT fill log only; while a client order
id is pending across ticks, each tick re-sweeps userTrades and re-appends a
duplicate FILL row. Repro: FIX8-D tick 2 must log exactly 1 FILL row; today
it logs 2+.

Required behavior:
- Persist seen trade identity across ticks: dedup key must include
  (clientOrderId or orderId, id, price, qty, time) and survive process
  restarts (the real loop restarts every tick via cron).
- Minimal mechanism: store last-seen trade ids per cid in connector-state
  (e.g. conn['seen_trade_ids'] = {cid: [ids...]}, pruned to the last 50 per
  cid, plus a global cap 500), OR persist a seen-set file next to the fill
  log. Pick ONE, keep it small, document the choice in the commit message.
- The per-call `seen` set at :695 stays (same-batch dedup), the persisted
  layer is additional.
- Keep append semantics: no rewrite of existing rows, append-only.

Gate: FIX8-D all 6 checks PASS; FIX6-A, FIX-A no-intent, kill-switch,
TTL tests unchanged PASS; no new reds.

## fix9-b: restart race guard (never a second delta for one transition)

Defect (ADDENDUM-A W2, probe-proven): fill lands within TTL, next tick
reconciles and can place a SECOND delta order for the same transition
because placed_orders was emptied by TTL archive before the fill was
booked, or last_net advanced without the fill being visible to the
placement branch.

Required behavior:
- Before placing ANY new delta order: reconcile evidence first. If
  placed_orders has a pending cid, query get_order_status + userTrades for
  it before deciding. If a transition's fills are visible in userTrades,
  book them (append_fills_from_trades) BEFORE placement logic runs.
- Repro (write it, add to the suite): PROBE-A scenario from
  research/audit-20260904-workers/task-1.log: fill within TTL, next tick
  must place ZERO new orders (assert exactly 1 POST total across 2 ticks).

## fix9-e: halt expiry (P1 from ADDENDUM-B F10)

Defect: write_halt (:284-292) stores halted_until (next UTC midnight);
load_halt (:272-281) returns it verbatim; run_live (:936-939) exits 0 on
any halt file with no time comparison. A halt lasts forever.

Required behavior:
- run_live: if halt present and now >= halted_until, treat as absent
  (delete the file, proceed normally). Keep the existing kill-switch
  semantics for non-expired halts (still rc 0, still prints HALTED).
- Repro: expired-halt tick proceeds (asserts no HALTED line, rc from the
  normal path), unexpired-halt tick still halts. Two new checks in the
  halt test.

## fix9-c: income dedup key (F11)

Defect: append_income (:379-400) keys on r.get('trancheId'); API returns
'tranId'. Same-ms COMMISSION+REALIZED_PNL pairs drop rows.

Required behavior:
- Key on tranId when present, else fallback (incomeType, income, time).
- Backward-compat: existing income.jsonl rows (27, no tranId field) must
  not be re-appended on next tick: treat legacy (None, time) keys as
  still-known via the fallback key on read.
- Repro: append 4 rows, 2 sharing one ms (COMMISSION + REALIZED_PNL),
  second append of the same 4 must add 0 rows; mixed legacy/new file
  read does not duplicate.

## fix9-g: cron wrapper sees corrections (F12)

Defect: /home/liebert511/.hermes/scripts/crv-paper-tick.sh:27 counts only
'Placing delta order'; the correction path prints 'Placing reduce-only
correction' (connector :1063) and exits 0 invisible.

Required behavior:
- Add the correction pattern to the CONN_DELTA count (or a second counter
  that also suppresses the noop gate). Keep silent-when-idle semantics.
- Sync the repo copy scripts/paper-tick.sh (diff must show both files
  identical after the change).

## fix9-f: flat-side correction guard (F13)

Defect: correction branch (:1024-1080) always sends reduceOnly=true; on a
flat account a BUY reduceOnly is rejected -2022, loops into consec_errors
and trips the error-halt.

Required behavior:
- Side-aware: if the drift requires a side that has no opposite position
  to reduce (account flat on that side), send a plain (non-reduceOnly)
  order with the same post-only + clamp + fabrication guards. If drift
  would CREATE exposure beyond the known net (fabrication guard), do not
  trade: write halt with reason 'fabrication-guard' and rc 2.
- Repro: flat account + long-side deficit drift -> order placed with
  reduceOnly absent; fabrication case -> halt + rc 2.

## fix9-h: trades_per_day denominator (F15)

Defect: strategy-zoo.py:375 divides by (24*60//step) assuming 1-minute
bars; for tf='1h' step=1 it divides by 1440 (60x inflation).

Required behavior:
- Compute bars-per-day from the actual timeframe mapping (1m=1440,
  5m=288, 15m=96, 1h=24). Verify the variable semantics at :375 first:
  if step is already minutes-per-bar, bars/day = 1440//step.
- Add a tiny unit check or assert in the script; state the corrected
  WR14 1h value (1.64/day) in the commit message.

## fix9-d (SEPARATE GO, do not start without commander): fill_model param

zoo.simulate gains fill_model in {'same_close','next_open'} (default
same_close for back-compat); zoo-walk-forward.py + zoo-edge-gate.py emit
BOTH columns. Needs commander GO because it changes gate outputs.

## Order of execution

9a -> 9b -> 9e -> 9c -> 9g -> 9f -> 9h -> (9d = ask)
After each: STOP. Commander runs gates, reviews diff, merges.
