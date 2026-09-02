# PHASE 2 FIX ROUND 2: 3 surgical fixes

Repo: /home/liebert511/crvusdt. File: scripts/testnet-connector.py
(test file only to extend). Keep ALL 44 tests passing + add the new
ones below. No git commit. No em dashes. No orders placed in builds.

## FIX A: slippage must measure fill vs INTENDED price

append_fills_from_trades currently sets intended_price = the fill's
own price, so slippage_bps is always 0. Correct behavior:
- intended price = the tracked order's price (conn['placed_orders']
  entry with matching clientOrderId; fall back to the most recent
  fill-log row's intended_price for that cid if tracked list was
  cleared, else omit slippage_bps: null + note "no-intent-ref").
- FILL rows then carry real slippage_bps (sign per side via existing
  slippage_bps()).
- Add test: tracked order price 0.3600, userTrade fill 0.3610 BUY ->
  row has intended 0.3600, filled 0.3610, slippage ~ +27.7 bps.

## FIX B: reconciliation baseline = last known net, not target

Current drift gate blocks the INITIAL position: actual 0 vs target
+3 never passes. Change run_live + run_reconcile:
- expected_baseline_qty = last_net (connector-state) * NOTIONAL / mark
- drift = actual_qty - expected_baseline_qty
- drift > 1 CRV -> operator-decides exit (unchanged rule)
- else proceed to the delta order (last_net -> net).
This keeps the safety property (account state must match what WE
last knew) while making the first run placeable. Update the reconcile
printouts to say "baseline: last known net %+d". Add test: last_net=0,
actual=0, net=+3 -> drift 0, delta order computed (not blocked).

## FIX C: consecutive-error counter persists

Move consec into connector-state ('consec_errors'). Increment on ANY
ApiError inside the live order path (leverage, margin, orders, place,
cancel, income, trades). Reset to 0 on a fully successful run.
>= 3 -> cancel_all, write_halt('3 consecutive API errors'), exit 0.
Add test: mocked fetch failing 3 times across two simulated runs ->
halt written.

## ACCEPTANCE
- All 44 + new tests pass fresh, exit 0.
- --dry-run unchanged clean output (add 'baseline: last known net' line).
- No orders placed. No keys printed.