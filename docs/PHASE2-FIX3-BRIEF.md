# PHASE 2 FIX ROUND 3: state poison + GTX clamp + error visibility

Repo: /home/liebert511/crvusdt. File: scripts/testnet-connector.py
(test file to extend). All 63 tests keep passing + new ones. No git
commit. No orders in build runs. No em dashes.

Background (found in live runs 2026-09-03): run hit marginType -1102
twice (consec=2 persisted), then place_order was rejected because the
post-only BUY at the stale book price (0.3641) would cross the live
ask (0.354) -> 3rd error -> halt. AND the error path had saved
last_net=3 into connector-state despite zero orders ever resting.
Account verified still flat; state was manually reset to 0.

## FIX A: error paths must NEVER advance mirror state

In run_live, both failure exits (setup except-branch and any other
early return) currently save conn with last_net = net. Change: save
ONLY consec_errors (and filters if updated). last_net / last_bar_ts /
last_book_line advance ONLY on a fully successful run that ended with
no unresolved delta (delta == 0) OR after every placed order for that
delta reached a terminal state this run. Simplest correct rule: only
advance last_net/last_bar_ts when delta == 0 (nothing pending), OR
when all orders for this delta are FILLED. If orders are resting/
unknown: persist placed_orders but keep last_net unchanged so the
next tick recomputes the same deterministic clientOrderId and dedups
against open orders.
Add test: mocked setup ApiError -> connector-state last_net stays 0.

## FIX B: GTX clamp to guarantee post-only rest

Fetch live best bid/ask: public GET /fapi/v1/ticker/bookTicker?
symbol=CRVUSDT (no signature) -> {bidPrice, askPrice}.
When placing the delta order:
- BUY:  limit_price = min(intended, best_ask - tick)
- SELL: limit_price = max(intended, best_bid + tick)
then round to tick. If computed price <= 0, place nothing, print why.
intended (for slippage reference + logs) stays the ORIGINAL book/
mark price; the clamp is recorded as placed_price in placed_orders
and the fill-log row gets both (intended_price = original,
placed_price = clamped). Print "(clamped from X to Y, reason:
post-only guard)" when clamping occurred.
Add tests: intended 0.3641 BUY, best_ask 0.3542, tick 0.0001 ->
placed 0.3541 with clamp note; SELL intended 0.3400, best_bid
0.3540 -> placed 0.3541; intended already passive -> unchanged.

## FIX C: print every ApiError in the live order path

The place_order except-branch currently swallows the error silently
(only the HALT line printed). Print 'order API error: %s' before
bumping consec. Same for TTL/cancel/income/trades excepts: print a
one-line warning each. Keep behavior identical otherwise.
Add test: capture stdout during a mocked failing place, assert the
error line appears.

## CLEANUP while there

- connector-state after this round on disk was hand-reset to
  last_net=0: no code change needed, but ensure a state file missing
  'consec_errors' etc still loads (setdefault path exists, verify).

## ACCEPTANCE

- All 63 + new tests pass fresh, exit 0.
- --dry-run: unchanged clean output (dry-run does NOT fetch
  bookTicker; it only prints the computed order as before).
- No orders placed by builds.