# AUDIT-20260905-HOURLY-LOOP.md: the 10-order / 5,600 CRV incident, full depth

> Written 2026-09-05 ~05:00 IST on a redo of a poor first report (user flagged
> it as shallow: this is the complete version, positives and negatives,
> every affecting factor, synthesis). All claims verified from: allOrders +
> userTrades (read-only API, 09-05 ~04:30 UTC), connector source lines,
> cron output files (50 ticks), engine book, connector-state, income and
> fill logs. The reader should come here AFTER AUDIT-20260904-REDACT.md.

## 0. INCIDENT SUMMARY (what actually happened)

Between 09-04 17:31:02 UTC and 09-05 00:01:15 UTC the demo connector bought
5,600 CRV in 10 identical MARKETABLE BUY 560 orders (all FILLED, no slippage)
while the paper book net answered 2 BASE longs that require 569.7 CRV.
Excess: 5,030.3 CRV (~$1,766 notional at mark 0.351). Stopped at 00:52 UTC
by the 3-consecutive-API-errors halt, which also cancelled open orders.
Cost so far: ~$0.22 in demo fees (226 commission rows), -$7 unrealized.
The halt file expires 09-06 00:00:00 UTC: if nothing changes, the loop
RESUMES and buys again (order 11).

## 1. GROUND TRUTH (exchange ledger, read-only pull, never guessed)

allOrders (13 in window):
  09-02 19:12:53  BUY 823.9  @ 0.3549  FILLED  cio=vs7LRTK2E1...  (era entry)
  09-03 04:30:36  SELL 823.9 @ 0.3633  FILLED  reduceOnly=True cio=K8k0GrNWu...
  09-04 17:31:02  BUY 560 @ 0.3515 FILLED cio=V6Wp332KwduvmCar3AMLd0
  09-04 17:31:47  BUY 560 @ 0.3515 FILLED cio=ien4Zv68Rk2pYU8B7ZFUYX
  09-04 17:41:15  BUY 560 @ 0.3528 FILLED cio=6UgRPVEQgHhP4igCfq2Bke
  09-04 18:01:10  BUY 560 @ 0.3521 FILLED cio=kUMFo8KmO7hGDI8IXfRWux
  09-04 19:01:11  BUY 560 @ 0.3523 FILLED cio=3QNOAB4vRKLDu7dIQTixl2
  09-04 20:01:11  BUY 560 @ 0.3531 FILLED cio=1Ve9lCM27Z9FxfyY6rEf3y
  09-04 21:01:12  BUY 560 @ 0.3545 FILLED cio=hYhYglDCc3h6btnqHHd8Gw
  09-04 22:01:14  BUY 560 @ 0.3533 FILLED cio=yoCrXn5p1OPgYKFuvzw5iX
  09-04 23:01:13  BUY 560 @ 0.3508 FILLED cio=jyE2YLYsmZx9WR0X4furNs
  09-05 00:01:15  BUY 560 @ 0.3513 FILLED cio=lA56AOJ3zPj6upcyaBiYnr

userTrades: clientOrderId = 'None' on EVERY row (demo-fapi contract).
The 09-03 SELL 823.9 FILLED: the fill-log row for it says
SKIPPED ARCHIVED_NO_FILLS. The connector NEVER saw either the exit fill
or any of the 10 incident fills. The logs are wrong and the exchange is
right: this is a logging-blindness incident, not a sequence of phantom
orders.

## 2. THE FULL TIMELINE (cron-local times reversed to UTC; all verified)

  09-04 15:00 UTC bar: engine writes wr14|BASE + wr14|TIME-STOP ENTRY (book)
  09-04 16:00 UTC bar: engine writes rsi_fade|BASE + rsi_fade|TIME-STOP
  09-04 17:31:02 (cron tick): connector places BUY 560 (post-only clamped,
     GTX) -> demo fills instantly. state: last_net=0, net=2, delta=2.
  09-04 17:31:47: a SECOND BUY 560, 45s later (TOCTOU: my manual
     paper-tick.sh probe collided with the cron tick; both ran concurrently,
     both read placed_orders=[] before either saved).
  09-04 17:41:15: order 3 (same transition).
  09-04 18:01:10 .. 09-05 00:01:15: orders 4-10, exactly hourly at :01 UTC
     (23:31, 00:31, 01:31, 02:31, 03:31, 04:31, 05:31 IST = the :31 cron
     ticks... the fill times land at XX:01 UTC because the TTL (1h) expires
     at the same wall minute the order was placed; the next :31 cron tick
     archives + re-places).
  09-05 00:32:15 UTC: "connector: exit 1" (first API error, 06:02 IST file)
  09-05 00:43:29 UTC: "connector: exit 1" (second, 06:13 IST file)
  09-05 00:52:02 UTC: HALT written, "3 consecutive API errors. Orders
     canceled." (06:22 IST file). halted_until = 09-06 00:00:00 UTC.
  After: every tick prints HALTED (deliver=telegram works: the alert
  reached the phone via the stage-0 flip).

Note the error text of the 3 failing calls was NOT persisted: the wrapper
only surfaces "connector: exit 1"; the underlying ApiError line is in the
swallowed CONN_OUT. Likely candidates (rate limit / -2013 storm / -4046
quirk), UNKNOWN class: a logging gap made the stopper undiagnosable.

## 3. THE DYSFUNCTION, PATH BY PATH (code lines cited)

1. IDENTITY CONTRACT BREAK (primary cause, 100%):
   place_order sends clientOrderId = sha256 hex cid (line 573).
   demo-fapi mints its OWN cid on accept (allOrders cio values are
   exchange-format ids, e.g. V6Wp332Kw..., none equals our format
   63e04476a66e237c5062-style hex). And userTrades.clientOrderId
   is the string 'None' (verified on every row).
   Consequence at every resolution point:
   - get_order_status by OUR cid: -2013 (the exchange does not know our
     cid) -> TTL fallback (line 626-632) -> userTrades cid match line 633
     fails (trades carry 'None') -> SKIPPED ARCHIVED_NO_FILLS + DROP from
     placed_orders (lines 657-671).
   - append_fills_from_trades known-set gate (line 765): tc_cid ('None')
     not in known -> continue: no FILL rows, _f8_fills stays 0.
   - the line 1316 `existing` set (exchange open orders) never contains
     our cid -> the duplicate-POST guard is a no-op on this venue.
   - 9a/9b/9c/9i all key off clientOrderId: the whole fill-resolution
     camera is blind ON THIS VENUE, by contract, since the beginning
     (the 09-02 entry's FILL row was recovered manually via an
     allOrders+userTrades ORDERID linkage, one-off, never automated and
     not in the current path: the demo drops the cid there too).

2. DELTA RE-ARM LOOP (accompaniment to 1, 100%):
   last_net only advances on delta==0 or fills_for_cid>=1 (line 1369).
   Since fills can never be seen, last_net stays 0 while net=2:
   delta=2 forever. The TTL drop (point 1) removes the pending lock each
   hour, so the placement branch (line 1300) sees placed_orders empty,
   _f8_fills==0, dup_cid_skip False -> places the SAME delta again.
   Hourly drip until the error halt.

3. THE RC-2 AMBIGUITY BRANCH DID NOT FIRE AS WRITTEN (needs replay):
   Lines 1263-1271: net != last_net, no tracked cids, actual(5,000+)
   matches neither confirmed(0.0) nor target(569.7) -> must return 2
   RECONCILE. The final order (00:01 UTC) was placed anyway. Candidate
   explanations (untested): (a) process_ttl_orders did not actually drop
   the tracked entry in that window (get_order_status may not have raised
   -2013 for our cid at that moment), or (b) last_confirmed_qty was not
   what the state file shows now. Static reading contradicts the observed
   behavior: the replay test is part of fix9-k (see 5: if the branch
   behaved per code, order 10 could not exist; the branch needs a
   live-replay harness before we trust the fix).

4. CONTRIBUTING FACTORS (each with its own weight):
   - TOCTOU concurrency: cron + any manual paper-tick.sh run concurrently
     -> both saw empty placed_orders -> orders 1+2 (45s apart). No file
     lock exists around load-place-save. My manual probe in the incident
     window is the direct cause of order 2 (self-inflicted, recorded).
   - TTL window = BAR_MS = 3,600,000 (1h): the exact hourly cadence.
   - last_confirmed_qty: A0 flipped it to 0.0 (correct for the flat
     account at the time). The delta path never rewrites it because
     confirmation requires fills, so matches_confirmed uses an eternal
     pin of 0.0 while the account drifts: the pin is inert.
   - DRIFT_LIMIT=1.0 CRV is tight; with 5600 actual the drift is 5,030:
     reconciliation SHOULD have been screaming. It was blocked by point 3.
   - Fees: at 0.02% maker the 10 orders cost ~$0.22 (income census
     226 COMMISSION rows vs 24 before: +202 rows = 10 orders x ~20
     partial fills each on demo, consistent with the 823.9 entry's
     24-row pattern).
   - Balance: 5006.85 -> 5006.83 (fees net). Realized PnL total 6.92.
   - Unrealized at mark 0.35106 vs entry 0.35232: -$7.04.

## 4. POSITIVES / NEGATIVES (the honest balance)

POSITIVES:
  + the 3-error halt FIRED and cancelled open orders (the fail-safe
    worked exactly as designed: after 10 orders, not 50)
  + the telegram alert reached the phone (stage-0 visibility flip
    proved itself within 24h of landing)
  + every tick is preserved in cron output (50 files: the timeline is
    fully reconstructable, which is how this audit was possible)
  + exchange side is clean: 13 orders, 10 + 2 era orders + 1 cancelled
    probe, zero duplicates at the exchange layer, one-way mode, no
    reduceOnly abuse, immediate GTX fill at clamped prices, 0 slippage
  + all guards (9a/9b/9f/9i) held WITHIN their designed windows: the
    breach is the TTL-drop re-arm + venue identity contract, not the
    guards themselves
  + the demo absorbed everything: $0.22 fees, -$7 unrealized; this is
    precisely what paper trading is for
  + the paper book and engine state stayed correct the entire time
    (book net=2 is true; the mirror is what lied)

NEGATIVES:
  - demo-fapi's clientOrderId contract (rewrite on POST, 'None' on
    userTrades) was never verified end-to-end before this incident;
    the note existed only inside a fill-log row comment and the
    CONTINUATION quirk list
  - the TTL-drop frees the pending lock, so the same transition is
    legally re-placeable every hour with zero reconciliation
  - the rc-2 ambiguity branch either didn't fire or fired too late
    (code reading says it should have stopped order 10; needs replay)
  - API error TEXT of the 3 stopping errors is not persisted anywhere
    (wrapper swallows CONN_OUT details)
  - halt.json auto-expires at midnight UTC (09-06 00:00) and the loop
    will resume + re-buy with state untouched: order 11 in ~19h unless
    we act
  - my own manual tick collided with the cron tick (TOCTOU order 2):
    procedure violation, self-recording, no lock to prevent it
  - no rate alarm on repeated identical deltas (10 same-size buys in
    6.5h produced no warning before the API errors)
  - last_confirmed_qty semantics: semantic drift over time: any future
    fix must redefine it as account-truth (actual_qty), not
    fill-derived confirmation

## 5. THE FIX (fix9-k spec, +m/+n, all TDD one-per-commit)

fix9-k (P0, THE core): account-truth transition completion.
  In the delta branch, BEFORE the placement decision, compute:
    expected_net_qty = net * NOTIONAL / mark
    if abs(actual_qty - expected_net_qty) <= DRIFT_LIMIT + 2*step:
        transitiion is DONE regardless of fill camera:
        last_net = net; last_confirmed_qty = actual_qty; save; NO POST.
  This kills the hourly re-arm loop by construction and does not depend
  on any cid/fill visibility. Add repro test: net=2,last_net=0,actual
  =569.7 (no fills visible) -> expect last_net advance, zero POSTs.
  Also unify the rc-2 branch with the same predicate and add the
  live-replay harness (point 3 above) BEFORE trusting the branch.

fix9-l (P1): persist every connector stdout line per tick into
  data/paper/tick-log.jsonl (append) so error text is never lost again.

fix9-m (P1): file lock (fcntl.flock on connector-state path) around
  load-mutate-save in run_live; reject a second concurrent run. Fixes
  TOCTOU by design; also a safety gate for anyone hand-running ticks
  while cron is live (manual = dry-run only, documented).

fix9-n (P1): halt resume policy: on halt expiry, first run a
  reconciliation dry-report (account vs book vs target) and refuse to
  place new orders until the operator clears via a state flag when the
  halt reason is API errors. (No blind auto-resume after a stopper.)

fix9-o (P2): capture the exchange-generated orderId from the POST
  response (place_order already returns it) into the placed_order entry;
  use allOrders+orderId linkage as the SECONDARY camera (it is the only
  path that ever proved a fill correctly: the 09-02 entry row).

## 6. WHAT WE DO NOW (before the halt expires 09-06 00:00 UTC)

Decision queue (user GO):
A. NOW (before anything else): extend the halt: write a halted_until
   far future (+7d) so the loop cannot self-resume into order 11 while
   code is being fixed. One line, reversible.
B. fix9-k/l/m/n via opencode (muse), same 5-gate cycle as before.
C. Repair the paper mirror state to match reality:
   after fix9-k lands: set last_net=2 (true book net), keep
   last_confirmed_qty=0.0, then a single tick will see
   net==last_net, drift = 5600-569.7 -> reduce-only SELL 5,030.3
   via the correction path (9f) -> position back to 569.7 CRV.
   This is the machinery's OWN designed repair path, now safe.
D. Manual alternative (if C feels slow): market reduce-only SELL
   5,030.3 by hand on the demo, then state: last_net=2, qty back.
E. Registry/paper loop stays halted until B passes; then resume.
F. Procedure addendum: no manual paper-tick.sh while cron is live.

## 7. RECONCILIATION OF THE FIRST (FLAWED) REPORT

The earlier "status" message got several facts wrong; corrected here:
  - fills: 10, not "5+" (status only showed the last 5 by design)
  - cadence: hourly at :01 UTC (TTL-rearm), not arbitrary
  - origin: engine BASE entries on the 15:00/16:00 UTC bars, not 23:00
  - "10x intended" is right (5,600 vs 569.7)
  - the first two orders were 45s apart: cron + MY manual tick (TOCTOU),
    not a guard failure
  - the exit on 09-03 (SELL 823.9) actually FILLED: the SKIPPED row is
    the same blindness one day earlier (pre-existing, never fixed)
  - the halt was caused by 3 API errors at 00:32/00:43/00:52 UTC; the
    error class is unknown because the text was not persisted (fix9-l)
  - halted_until = 09-06 00:00 UTC: the loop WILL resume and RE-BUY
    if nothing changes; that is a live hazard, not a parked state