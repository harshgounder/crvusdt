# FIX9-K REFINED SPEC (2026-09-05): the hourly-delta incident, second-pass fixes

> Written AFTER the user rejected the first fix plan as shallow. This spec
> incorporates the verified causal chain (cid rotation proven by simulation),
> the venue contract facts, USD-truth accounting, the replay-test-first
> methodology, and the 5-gate execution plan. Design decisions are graded
> with confidence + alternatives. Nothing here is implemented yet; GO is
> required per item.

## 0. VERIFIED CAUSAL CHAIN (evidence, not theory)

C1. CID ROTATION (co-primary; PROVEN by simulation on 09-05):
    net_client_order_id(net, state.last_ts) hashes the ENGINE's bar
    timestamp. The engine advances state.last_ts at every closed bar.
    Simulated cids across bar closes 13:00-20:00 UTC 09-04 with net=2:
    ee4358.., db7ddd.., 63e044.., fd16cf.., 6ad027.., 91d3b8.., 8afc97..,
    19bf4c..: a NEW cid every hour. Consequence: at each engine bar close,
    the dup-cid guard (compares the fresh cid against pending cids) sees
    NO match, so a fresh delta POST is permitted even while the previous
    order is pending and unfilled-visible. One order per bar, guaranteed,
    while delta != 0. The observed hourly cadence (orders 4-10 at
    XX:01 UTC) is cid rotation + bar cadence; TTL expiry is unnecessary
    for the failure and only added the SKIPPED bookkeeping.
C2. FILL CAMERA BLIND (co-primary; exchange truth):
    demo-fapi rewrites our clientOrderId on POST (exchange mints its own,
    e.g. V6Wp332Kw... vs our 63e04476...-style hex) and returns
    clientOrderId='None' on every userTrades row. Every fill-resolution
    path keys off clientOrderId (process_ttl -2013 fallback line 633,
    append_fills_from_trades gate line 765, place_order `existing` set
    line 1316) -> all blind -> _f8_fills always 0 -> last_net never
    advances -> delta pinned at 2. The one historically correct FILL row
    (09-02 BUY 823.9) came from a manual allOrders ORDERID linkage that
    is NOT in the code.
C3. GTX IS NOT ENFORCED ON DEMO (verified):
    all 10 orders were LIMIT/GTX at clamp-touch prices and FILLED
    instantly (post-only semantics absent). On REAL Binance the same
    order would be REJECTED as would-cross. The clamp+GTX machinery is
    meaningfully protective on the real venue and theater on demo. The
    fix must be safe under BOTH semantics.
C4. USD-TRUTH vs QTY-TRUTH:
    expected_net_qty = net * NOTIONAL / mark_price drifts with the mark.
    The correct target for an open BASE book is the SUM of the executed
    per-entry quantities: sum over open BASE book positions of
    NOTIONAL / entry_price (stable, entry-anchored). Tolerance must be
    expressed in USD (not CRV): mark moves make qty-space tolerances
    false-positive. At mark 0.351: intended 200 USD, actual 5600 CRV =
    1,966 USD: mismatch 1,766 USD.
C5. TOCTOU (order 2): cron tick + my manual tick ran concurrently
    (45s apart), both read placed_orders=[] before either saved. No file
    lock exists. Self-inflicted, recorded, fixed by design in this spec.
C6. STOPPER: 3 consecutive API errors at 00:32/00:43/00:52 UTC tripped
    write_halt + cancel-all (worked). Error class unknown: the ApiError
    text is swallowed by the wrapper (only "connector: exit 1" reaches
    the cron file). halted_until = 09-06 00:00 UTC: blind auto-resume
    will re-buy (order 11) unless the halt is extended first.
C7. Book/engine never lied: book net=2 is TRUE; the mirror lied. State
    positions=10, last_ts = 09-05 03:00 UTC (engine kept processing).

## 1. THE FIXES (refined; one commit each; TDD with replay harness first)

----------------------------------------------------------------------
fix9-k-v2a (P0): STABLE TRANSITION CID
----------------------------------------------------------------------
  Change net_client_order_id to key on the TRANSITION ONLY:
    raw = 'net|DELTA|%s' % net   (drop state.last_ts)
  Post-condition: identical (net) -> identical cid -> a pending order
  for the same transition ALWAYS matches the dup-cid guard -> exactly
  one POST per transition until resolved (TTL or fill or account-truth).
  Confidence: design is minimal and directly kills C1. Alternative
  considered: guard on (net-level pending) regardless of cid string:
  rejected because cid uniqueness across transitions is still useful
  for allOrders linkage; stability within a transition is the property
  we need. Compatibility: connection-state placed_orders entries carry
  the old cid format: on upgrade, treat any pending cid whose
  transition-level (parseable from the old format) equals current net
  as blocking (migration note in the commit).
  Tests (in the new replay harness, see 2):
    r1 cid stable across 5 simulated bar closes (same output).
    r2 two consecutive runs same net: 1 POST total.
    r3 old-format pending cid with same net blocks new POST.

----------------------------------------------------------------------
fix9-k-v2b (P0): ACCOUNT-TRUTH TRANSITION COMPLETION
----------------------------------------------------------------------
  In the delta branch, before any placement decision:
    if delta != 0:
        expected_qty = sum(NOTIONAL / entry_price for open BASE
                           book positions at entry)   # entry-anchored
        usd_gap = abs(actual_qty * mark - net * NOTIONAL)
        if usd_gap <= USD_TOL (default 5.0, configurable):
            transition is COMPLETE regardless of fill camera:
            last_net = net
            last_confirmed_qty = actual_qty
            save; NO POST; log 'account-truth sync: transition
            complete without fill visibility'
  Post-condition: an invisible-fill transition can no longer spin
  forever; the machine converges on account reality. This is the
  second independent kill-layer for C2 (first is v2a).
  Guard rails: USD_TOL must exceed one order's rounding error
  (step 0.1 CRV * mark ~ 0.035 USD) and the fill-price-vs-mark bias
  on a single NOTIONAL leg (~80 USD on 1 leg? no: one leg = 100 USD
  notional; qty = 100/entry; at mark, value = 100 * mark/entry:
  for mark within 1% of entry, drift <= 1.0 USD. TOL=5 covers 5%
  adverse mark move on one leg; TOL must be documented as
  price-drift-sensitive, and the drift-correction branch (below)
  handles what TOL cannot).
  Edge: net=0 (flat book) -> expected 0 -> gap = actual*mark:
  any leftover position still triggers the drift correction (9f),
  NOT a halt: keep current 9f semantics for net==last_net.
  Alternative rejected: qty-space tolerance (|actual - expected|
  <= DRIFT_LIMIT+2*step): false positives when mark moves because
  expected_qty recomputes with the live mark. Entry-anchored + USD
  gap avoids the trap. (This was the flaw in my first fix plan:
  it would re-buy on a benign mark move.)

----------------------------------------------------------------------
fix9-k-v2c (P0): CID-ROTATION MIGRATION GUARD (defense in depth)
----------------------------------------------------------------------
  Independent of v2a: in the placement branch, before POST:
    pending_transition_nets = {parse_transition(oid.cid) for oid in
                               conn.placed_orders}
    if net in pending_transition_nets: reconcile, no POST
  This catches any legacy pending order whose cid corresponds to the
  current transition regardless of the hash format change. Belt and
  suspenders on C1 (v2a) and C2 (v2b) and the historical TOCTOU (C5).

----------------------------------------------------------------------
fix9-l (P1): PERSIST ALL CONNECTOR OUTPUT PER TICK
----------------------------------------------------------------------
  paper-tick.sh: tee connector stdout+stderr into
  data/paper/tick-log.jsonl (ts, mode, rc, lines[]) instead of
  buffer-and-grep. Cron output keeps the summary; the tick log keeps
  the truth, including the three API errors that stopped us (C6).
  Tests: ticket with mocked error -> tick-log contains the error
  line; summary still silent on noop.

----------------------------------------------------------------------
fix9-m (P1): SERIALIZE THE CONNECTOR (flock)
----------------------------------------------------------------------
  run_live takes an exclusive flock on connector-state.json (or a
  sibling .lock) around load-mutate-save. Second concurrent run exits
  7 with 'connector busy'. Kills C5 by design. Tests: two run_live
  processes -> one wins, other exits busy; state saved once.
  Note: paper-tick.sh also runs the ENGINE; the engine writes
  state.json independently. Only the connector needs the lock; engine
  write ordering is handled by the engine itself (single writer).
  Manual-tick policy addition: manual paper-tick runs must use
  --dry-run while cron is enabled (note in paper-tick.sh header).

----------------------------------------------------------------------
fix9-n (P1): NO BLIND AUTO-RESUME AFTER API-ERROR HALT
----------------------------------------------------------------------
  In run_live, when halting with reason '3 consecutive API errors'
  (or any error-class reason), set a flag in the halt file:
    require_operator_clear: true
  On halt expiry the connector prints a reconciliation dry-report
  (book net, actual, expected USD, drift) and REFUSES to place new
  orders until the operator sets data/paper/operator-clear (touch
  file). Health/alerts unchanged. This defeats C6's auto-resume buy.
  Tests: expiry without clear -> dry-report + no POST; with clear ->
  normal.
  Alternative rejected: permanent manual halt for all error stops:
  too blunt; a transient API outage should not require human pager
  duty to resume the loop after a clean reconciliation.

----------------------------------------------------------------------
fix9-o (P2): EXCHANGE-ORDERID SECONDARY CAMERA
----------------------------------------------------------------------
  place_order captures response['orderId'] into the placed_order
  entry. process_ttl and append_fills get a secondary match path:
  userTrades rows with orderId == tracked orderId are FILLS even when
  clientOrderId is 'None' (exactly the 09-02 recovery path, automated
  and versioned). Tests: mock userTrades with cio='None' + matching
  orderId -> FILL row created with VWAP and slippage vs intended.

## 2. METHODOLOGY (replay-first; nothing ships without the harness)

2.1 REPLAY HARNESS (muse, first task, before ANY fix):
    scripts/test-replay-hourly-delta.py: deterministic simulation of
    the incident window using the committed book rows, engine bar
    schedule (15:00/16:00 UTC closes -> net 1->2), connector decision
    logic with a scripted fake_fetch that FILLS every POST instantly,
    userTrades with cio='None', and the 10 observed order times. The
    harness must REPRODUCE the 10-order incident exactly from the
    CURRENT code (that is its acceptance test). Then, with fix9-k-v2a
    alone, the run reproduces <=1 order for the window; with v2a+v2b,
    last_net advances on the first account-truth check and zero POSTs
    beyond the first. These assertions are the regression suite for
    every future connector change.
2.2 PROPERTY TESTS (same harness file): randomized walk of
    (actual_qty, net, mark path, fill visibility on/off) with 10k
    iterations asserting invariants:
      i1: never >1 pending DELTA order per transition
      i2: actual_qty converges to entry-anchored expected within
          USD_TOL when fills ARE visible
      i3: same convergence when fills are INVISIBLE (account-truth
          path does it)
      i4: no POST when the account is already at the target
      i5: exceed max_sane drift -> fabrication-guard halt (9f intact)
      i6: one POST maximum per simulated bar close (cid stability)
2.3 LIVE GATES (after code passes 2.1+2.2 and my five gates):
      - extend halt +7d FIRST (decision A) so the live loop cannot
        self-resume into order 11 during development
      - on resume: dry-run report first, then one live tick with
        --live, then 24h soak with a zero-unrequested-POST assertion
        and telegram delivery of every event
2.4 VENUE CONTRACT NOTE (no code): produce a page in CONTINUATION
    (demo-fapi contract: cid rewrite, 'None' cids, GTX unenforced,
    500-row allOrders cap) so the real-venue port (later GO) carries
    the deltas: real Binance GTX would REJECT the would-cross order
    = different failure mode (missing transition instead of extra
    buys): the account-truth machinery handles both.

## 3. EXECUTION PLAN (sequenced, gated, 5-gate per commit)

  STAGE A (now, 2 min, REVERSIBLE): extend halted_until +7 days in
      data/paper/halt.json (with the operator-clear flag field
      pre-added for fix9-n). GO required. [decision A]
  STAGE B (code, muse via opencode, one commit each):
      b1 replay harness reproduces the incident (RED: 10 orders)
      b2 fix9-k-v2a + v2c (cid stability + migration guard)
          -> harness GREEN (<=1 order)
      b3 fix9-k-v2b (account-truth completion) -> harness advanced
          assertion GREEN (last_net advances, 0 extra POSTs)
      b4 fix9-l (tick log), b5 fix9-m (flock), b6 fix9-n (resume
          gate), b7 fix9-o (orderId camera): each with its TDD test
      every commit: suites (connector 163+/engine 100%), hostile
      diff review, live dry-run tick, state invariants, em-dash 0
  STAGE C (repair, after B green):
      c1 set last_net=2 in connector-state (book truth)
      c2 single live tick: net==last_net branch -> drift
          = 5600 - (283.4 + 279.9) = ~5036.7 CRV (entry-anchored
          expected: 100/0.3531 + 100/0.3571) -> reduce-only SELL
          via 9f correction path -> position converges to ~563.3
      c3 verify book == account within USD_TOL; income delta; tick
          log captured; halt file removed only after operator clear
  STAGE D (soak + docs): 24h un-attended with zero-unrequested-POST
      assertion + telegram; CONTINUATION venue-contract page; audit
      addendum for this second pass (this spec referenced).
  Each stage stops for GO on completion. No stage except A touches
  live state.

## 4. DECISION QUEUE (letters only)

  A. extend the halt now (+7d + clear flag)
  B. stage B code (replay first, then k-v2a+c, k-v2b, l, m, n, o)
  C. stage C state repair after B green
  D. stage D soak + venue-contract docs
  E. (later, separate) real-venue port design + trial-ledger rebuild
  F. (procedure) manual tick = --dry-run only while cron is live