# FIX8 BRIEF: sync-advance must never fire without a fill or delta == 0

## Context (read the whole thing before touching code)

Repo: /home/liebert511/crvusdt. File to fix: scripts/testnet-connector.py
(careful, it is 1129 lines). Tests: scripts/test-testnet-connector.py.

The connector mirrors the signal engine's NET aggregate BASE position
(net in {-4..4}, each unit = 100 USDT notional) onto Binance demo-fapi.
State lives in data/paper/connector-state.json:
last_net (the net the connector last believed the account matched),
last_confirmed_qty (qty verified by an actual fill), placed_orders.

LIVE P0 RIGHT NOW: the engine book (data/paper/paper-book.jsonl line 510,
ts 1788400800000 = 2026-09-03 02:00 UTC) EXITED all 3 BASE LONGs. The
demo account still holds LONG 823.9 CRV. connector-state.json has
last_net = 0 (WRONG, never actually executed) while
last_confirmed_qty = 823.9. The tick cron silently does nothing
because the code believes it is in sync. Your fix must make the
connector itself repair this state and send the exit.

## Root cause (verified by source read, two instances of one bug class)

Instance 1 (the live bug), lines 1007-1020 of testnet-connector.py:

    if (delta != 0 and no_open_orders
            and conn.get('last_confirmed_qty') is not None
            and actual_qty == conn['last_confirmed_qty']):
        conn['last_net'] = net
        ...

The gate conflates "nothing happened on the account" with "the book
matches the account". On the exit bar: delta = 0 - 3 = -3 (nonzero),
position unchanged (823.9 == last_confirmed_qty), nothing resting, so
the gate advanced last_net 3 -> 0 WITHOUT sending any order. The
position mirror silently diverged from the book.

Instance 2 (same class, end of run_live, line ~1102):

    if delta == 0 or _orders_terminal(conn, ...):
        conn['last_net'] = net

_orders_terminal returns True when the tracked order is GONE from
placed_orders, which happens after process_ttl_orders logs a SKIPPED
(TTL CANCELED/EXPIRED or NEW-canceled) row. So a TTL-expired delta
order ALSO advances last_net without a fill. Same silent desync.

Instance 3 (bonus, found by source read): fix7 introduced
last_confirmed_qty as a drift-gate baseline but NO code path ever
WRITES it. It is read at lines 1008 and 1025-1026 but never assigned.
After any fill, the gate keeps comparing against the stale initial
value forever. Must be fixed together, it is the same state machine.

## Correct rule (the spec)

sync-advance of last_net toward net is allowed ONLY when:
  a) delta == 0 (book unchanged, nothing to do), OR
  b) delta != 0 AND a delta order for THIS net exists AND it FILLED
     (verified via placed_orders resolution / fill-log / userTrades),
     and the fill produced a position matching the new net.

Anything else: DO NOT advance. Specifically:
  - delta != 0 and no order exists for that delta: PLACE the delta
    order (normal path, currently skipped by the bad gate).
  - delta order placed but not filled: keep last_net unchanged,
    keep tracking, retry next tick.
  - delta order SKIPPED (TTL expired/canceled, no fill): keep
    last_net unchanged; the next tick recomputes the same delta and
    places a fresh order. Do NOT advance.

## What to change (exact edits)

1. DELETE the entire mirror-in-sync advance block (lines 1007-1020,
   the `if (delta != 0 and no_open_orders ...)` block including the
   comment). Its replacement is the new gate in point 2.

2. New gate, replaces it: advance last_net ONLY if
   `delta == 0` OR (a tracked order with the current cid
   net_client_order_id(net, state['last_ts']) resolved to FILLED this
   tick, detected by checking whether process_ttl_orders /
   append_fills_from_trades produced a FILL row for that cid in this
   run). Simplest correct implementation:
   - keep a variable fills_for_cid = 0; have process_ttl_orders and
     append_fills_from_trades return (or set on conn) the number of
     FILL events matching the current cid during this run.
   - advance last_net only when delta != 0 AND fills_for_cid >= 1
     (partial fills count; next tick re-derives delta from actual
     last_net and continues), OR delta == 0.

3. Fix the end-of-run advance (line ~1102) to the same rule:
   `if delta == 0 or fills_for_cid >= 1:` (after point 2's rewrite,
   fills_for_cid is in scope; do not fall back to _orders_terminal
   for the advance decision. _orders_terminal may remain for other
   bookkeeping if needed, but NOT for advancing last_net).

4. WRITE last_confirmed_qty: after append_fills_from_trades, if any
   fill rows for the current cid were produced this run, set
   conn['last_confirmed_qty'] = actual position qty after the fills.
   The authoritative source is a fresh get_position() call at that
   point (one extra API call is fine, demo-fapi allows it). If the
   fetched qty equals expected net qty (net * NOTIONAL / filled vwap,
   floored to step), record it; if it does not match, DO NOT record
   and DO NOT advance (leave for next tick / reconcile). Keep it
   simple: fetch position, if abs(actual_qty - last_net*NOTIONAL/mark)
   <= DRIFT_LIMIT then last_confirmed_qty = actual_qty.

5. Sizing correction for the CURRENT live situation (must work for
   it, tests must cover it): net = 0, last_net = 0 (corrupted state),
   actual account position = +823.9 CRV. The connector must:
   a) detect that actual_qty (823.9) does not match
      last_confirmed_qty-based expectation of net 0 (= 0.0),
   b) resolve the mismatch as a REDUCE-ONLY SELL of the full actual
      position (823.9 CRV, floored to step), using reduceOnly=true
      so it can never flip to short even if qty overshoots,
   c) NOT advance last_net anywhere in this path (last_net is already
      0 = net, so delta == 0 and the no-op advance is fine), and
      last_confirmed_qty must end at 0.0 after the fill confirms,
   d) book the fill in fill-log with real slippage vs intended price.
   Implementation hint: extend the drift/reconciliation branch. When
   net == last_net and actual_qty != last_confirmed_qty (drift), and
   the drift qty rounds to >= 1 step: place a REDUCE-ONLY delta order
   side = SELL if actual_qty > 0 else BUY, qty = floor_step(abs(
   actual_qty), step_size), intended price from the same trigger
   logic (book price, else premiumIndex). reduceOnly=true guarantees
   demo-fapi rejects any overshoot instead of opening the other side.
   Use the existing close_position-style reduce-only params. The
   drift gate at lines 1031-1033 currently returns 2 (operator
   decides) on drift > 1 CRV: CHANGE this so that drift caused by a
   BOOK-CONFIRMED position vs corrupted/absent state (the exact live
   case: last_confirmed_qty=823.9, net=0, last_net=0) auto-corrects
   with the reduce-only order instead of halting. Keep the operator
   halt ONLY for the genuinely ambiguous case (see point 6).

6. Keep the operator halt (rc 2) for: drift where net != last_net AND
   no tracked order AND the position qty does not match EITHER
   baseline (i.e. we cannot tell whether the account reflects the old
   net or something else). That is a real operator situation. The
   live case in point 5 is unambiguous (net == last_net == 0, actual
   823.9, last_confirmed_qty 823.9 says the position IS the leftover
   of the old net-3 era) so it auto-corrects.

7. State cleanup for the corrupted live state (data/paper/
   connector-state.json currently: last_net=0, last_confirmed_qty=
   823.9): after FIX8 the connector resolves this itself via the
   point-5 path on the next tick. Do NOT hand-edit connector-state
   in this fix; let the code do it. (A separate one-time manual
   reconciliation step may be run by the operator AFTER the fix is
   committed, but it is NOT part of this fix.)

## Tests required (add to scripts/test-testnet-connector.py, keep ALL existing 102 checks unless they encode the bug)

Existing checks that encode the bug must be updated to the correct
rule, not deleted:
  - FIX6-C asserts last_net advances with NO order placed (the buggy
    behavior). Rewrite it: same scenario must now PLACE the delta
    order and NOT advance last_net.
  - FIX3-C (order error line + clamp note) fails today because the
    bad gate eats the delta before placement. After the fix it should
    pass unmodified; verify and if it still fails, make it pass.

New checks (name them FIX8-*):
  1. FIX8-A: book changes net 3 -> 0 while position static, no
     tracked order: connector PLACES a SELL delta order (or
     reduce-only correction order), does NOT advance last_net before
     a fill, exit 0.
  2. FIX8-B: delta order SKIPPED (TTL expired, no fill): last_net
     stays at the old value, fill-log gains a SKIPPED row, exit 0,
     and the NEXT tick places a fresh order for the same delta.
  3. FIX8-C: order FILLS: last_net advances to net, fill-log gains
     FILL row, last_confirmed_qty written to actual post-fill qty.
  4. FIX8-D: net == last_net, actual_qty 823.9 vs last_confirmed_qty
     823.9 but book net 0 (the EXACT live corrupted state): places a
     reduce-only SELL 823.9 (floored to step), does NOT halt rc 2,
     exit 0, and after fill-resolution last_confirmed_qty becomes
     0.0 and fill-log gains the EXIT FILL row with real slippage.
  5. FIX8-E: genuinely ambiguous drift (net != last_net, position
     matches NEITHER baseline): still rc 2 operator halt.
  6. FIX8-F: delta == 0 and position in sync: no orders, no state
     change, exit 0 (regression guard for the no-op path).

## Verification gates (all must pass before commit)

1. Full suite: ALL checks pass (was 98/102, target 102+/102+).
2. Dry-run on live data: .venv/bin/python scripts/testnet-connector.py
   (no --live) must show the SELL 823.9 reduce-only intent clearly.
3. No em dashes anywhere in code/comments/prints. No AI-tell words.
4. No hand-edits to data/paper runtime state inside the fix itself.

## Constraints (hard)

- Do not restructure the file. Minimal targeted edits.
- Do not touch paper-signal-engine.py.
- Do not edit data/paper/* state files.
- Python 3.14, stdlib only, match existing code style (4-space,
  single quotes, % formatting).
- fish shell on host: never use && in any .sh you touch.

## Deliverables

1. Fixed scripts/testnet-connector.py
2. Updated scripts/test-testnet-connector.py (bug-encoding checks
   rewritten, FIX8-A..F added)
3. All tests passing
4. One-paragraph summary of exactly what changed (line ranges).