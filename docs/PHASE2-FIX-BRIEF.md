# PHASE 2 FIX ROUND: 6 fixes to testnet-connector.py

Repo: /home/liebert511/crvusdt. File: scripts/testnet-connector.py
(test file only if a test needs extending). No git commit. No em dashes.
Read the file first. Keep all existing CLI modes + 27 tests passing.

## FIX 1: no hardcoded prices anywhere

Lines with literal 0.3674 fallbacks (dry-run, reconcile, live) are
banned. Add public GET /fapi/v1/premiumIndex?symbol=CRVUSDT (no
signature) -> markPrice. Use THAT everywhere a price is needed when
the book does not provide one. In --status/--dry-run it is display
context; in --live it is the fallback limit reference ONLY if the
book has no price newer than the last closed bar, and the chosen
source is printed.

## FIX 2: exchangeInfo, not literals

On first order-capable run (live or reconcile), GET
/fapi/v1/exchangeInfo?symbol=CRVUSDT, extract
filters PRICE_FILTER.tickSize and LOT_SIZE.stepSize (parse floats).
Cache in connector-state.json under 'filters'. Hardcoded 0.0001/0.1
may remain ONLY as pre-fetch defaults for pure display, clearly
labeled. All order math uses exchangeInfo values.

## FIX 3: deterministic clientOrderId

Current: client_order_id('net','DELTA', now_ms) -> new id every run =
duplicate-order risk on retries. Change: clientOrderId = sha256(
"net|DELTA|" + str(net) + "|" + str(state_last_ts))[0:20]. Same net
target + same bar = same id = idempotent across cron retries.
Dedup check vs open orders must run BEFORE placing (already there).

## FIX 4: TTL cancel for unfilled post-only orders

Track placed-but-unfilled delta orders in connector-state
(placed_orders: list of {clientOrderId, placed_ts, side, qty, price}).
On each live run: for each tracked order older than 1 bar (3600000 ms),
GET /fapi/v1/order (symbol + origClientOrderId) to check status:
- FILLED -> append fill-log entry (see FIX 6), drop from tracking.
- still NEW -> DELETE /fapi/v1/order (symbol + origClientOrderId),
  append a SKIPPED row to fill-log (event=SKIPPED, reason=TTL),
  drop from tracking.
- CANCELED/FILLED/EXPIRED already -> resolve accordingly (fill-log
  if filled, else SKIPPED), drop from tracking.
Also reconcile: orders currently open whose clientOrderId is NOT in
tracking (operator-placed) are reported, not touched.

## FIX 5: kill switches actually wired

(a) Portfolio stop: before any order in run_live, GET /fapi/v1/income
(symbol=CRVUSDT, incomeType=REALIZED_PNL, limit=1000), sum rows with
time >= UTC midnight today. If sum <= -50: cancel_all_orders, market
close any position (reduceOnly), write_halt('daily realized PnL <=
-50 USDT'), print, exit 0.
(b) Consecutive-error halt: wrap the live-run order section; 3
consecutive ApiErrors (any call) -> cancel_all_orders, write_halt
('3 consecutive API errors'), exit 0. Counter resets on success.
(c) Fix write_halt: next UTC midnight must not use replace(day=d+1)
(use timestamp arithmetic: mid = now_ts - now_ts % 86400 + 86400).
Add tests: month-boundary midnight math; halt-on-3-errors via mocked
fetch that raises ApiError twice-success-then-fail pattern; TTL cancel
state machine with mocked order statuses (NEW->CANCELED, NEW->FILLED).

## FIX 6: fill-log + income log actually populated (the point)

In live mode, after ANY order reaches a terminal state (FILLED or
partial), GET /fapi/v1/userTrades?symbol=CRVUSDT (paginate limit=1000,
loop until seen ids repeat or no new), filter by our clientOrderIds
(tracked + known placed ids from fill-log), append per fill:
{"ts": time, "clientOrderId", "strategy": "net", "event": "FILL",
"side", "intended_price", "filled_price": price, "qty", "slippage_bps"
(via existing slippage_bps()), "commission", "order_id"}.
Dedup by (orderId+price+qty+time). Also call the existing
append_income() with fresh /fapi/v1/income rows each live run.
--status reads last 5 fill-log rows (already does).

## TESTS to add (extend test file, keep all 27 passing)

8. clientOrderId deterministic across calls with same (net, bar) and
   distinct across different bars.
9. midnight math: 2026-10-31 23:59 UTC -> next midnight = Nov 1.
10. TTL logic: mocked order NEW at t-2h -> cancel path taken;
    FILLED -> fill-log row with slippage_bps present.
11. kill switch: mocked REALIZED_PNL rows summing to -60 -> halt file
    written + close attempted + exit 0.

## ACCEPTANCE

- All tests (27 + new) pass fresh, exit 0.
- .venv/bin/python scripts/testnet-connector.py --dry-run: same clean
  table, price source printed, no literals.
- --status unchanged behavior.
- No orders placed (dry-run/testing only).