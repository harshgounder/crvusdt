# PHASE 2 FIX ROUND 6: the vanished-order bookkeeping hole

Repo: /home/liebert511/crvusdt. File: scripts/testnet-connector.py
(+ tests to extend). Keep all 85 tests passing + new ones. No git
commit. No em dashes. No orders in build runs.

## LIVE-FOUND HOLE (2026-09-03, the real one)

Sequence that just happened:
1. live run placed delta BUY 823.9 @ 0.3549, tracked in placed_orders
2. the order filled FULLY within the hour (57 slices, demo market ate it)
3. next tick: process_ttl_orders checks order status via
   /fapi/v1/order?origClientOrderId=... -> Binance returns
   -2013 "Order does not exist" for FULLY-FILLED-AND-ARCHIVED orders
   (demo-fapi archives filled orders from openOrders lookup quickly)
4. the except ApiError branch keeps the order in placed_orders forever
   (soft-retry), and last_net stays 0
5. every later tick: drift gate compares actual position (823.9 CRV)
   vs baseline (last_net=0 => expected 0) -> drift 823.9 > 1 ->
   RECONCILE-NEEDED exit 2, forever. The cron is now stuck alerting
   every 10 min and the mirror book never advances.

## FIX (order lifecycle resolution)

In process_ttl_orders, handle the -2013 case by resolving via
/userTrades (signed GET, symbol only, paginate limit=1000 up to 3
pages): look for trades whose clientOrderId == the tracked cid.
- found >= 1 trade: order FILLED (possibly partially then fully).
  Append a FILL row (intended_price = o.price, filled_price =
  volume-weighted avg of the matching trades, qty = sum, commission
  = sum, slippage via slippage_bps()), drop from tracking.
- found 0 trades: the order never rested (or was fully canceled with
  no fills). Append event=SKIPPED reason=ARCHIVED_NO_FILLS, drop.
Keep the existing FILLED/CANCELED/EXPIRED branches unchanged for
orders still queryable. Only fall back to userTrades on -2013.

ALSO in run_live: when delta != 0 and the tracked order for this
exact (net,bar) was already resolved FILLED this run (or placed_orders
is empty but position matches net within DRIFT_LIMIT), skip
re-placing: the mirror is in sync. Concretely: compute expected qty
from NET (not last_net) vs actual; if |actual - expected| <= 1 CRV,
set last_net = net quietly ('mirror in sync, advancing state'), no
order. This is the missing sync-advance path for fill-after-archive.

Keep the strict operator-decides exit for genuine drift (position
does NOT match either 0 or net).

## TESTS to add

1. tracked order + -2013 + userTrades returns 2 matching fills ->
   fill-log FILL row with correct VWAP avg, qty sum, slippage_bps;
   placed_orders emptied.
2. tracked order + -2013 + userTrades returns no match -> SKIPPED
   row (reason=ARCHIVED_NO_FILLS); placed_orders emptied.
3. mirror-in-sync: last_net=0, actual qty == net*NOTIONAL/mark, net=+3
   -> no order placed, last_net advances to 3, exit 0.

## ACCEPTANCE

All 85 + new tests pass fresh, exit 0. --dry-run unchanged. No orders.