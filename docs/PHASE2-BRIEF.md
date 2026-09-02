# PHASE 2: testnet connector (mirror the BASE portfolio on demo-fapi)

Repo: /home/liebert511/crvusdt. New files ONLY:
- scripts/testnet-connector.py
- scripts/test-testnet-connector.py
Do not modify paper-signal-engine.py. Do not git commit. No em dashes.
Read docs/PHASE1-BRIEF.md for context on the signal engine and
data/paper/ layout. Read data/paper/state.json + paper-book.jsonl
formats from the actual files.

## GOAL

Mirror the 4 BASE strategy positions (candle3, rsi_fade, zscore,
wr14, CRVUSDT 1h) onto the Binance DEMO futures account as ONE net
aggregate position. The connector is ORDER EXECUTION ONLY: it never
computes signals, it consumes the engine's book + state.

## AUTH + ENDPOINTS

- Keys: env vars BINANCE_DEMO_API_KEY / BINANCE_DEMO_API_SECRET from
  ~/crvusdt/.env (python-dotenv NOT installed: parse the file manually,
  simple KEY=VALUE lines). NEVER print key values anywhere.
- Base: https://demo-fapi.binance.com (NOT testnet.binancefuture.com,
  both work, pick demo-fapi as primary).
- Signed requests: HMAC SHA256 over the query string, header
  X-MBX-APIKEY, timestamp=ms, recvWindow=10000. Retries: 3, 2s backoff,
  only on network errors (never retry on -1021/-2010/-2011 business
  errors; surface them).
- If a request returns 401/-2015, print UNAMBIGUOUS error and exit 7
  (bad keys must never look like a network flake).

## ORDER RULES (deployment card, non-negotiable)

1. Position mode: ONE-WAY (query /fapi/v1/positionSide/dual, if dual
   set true, exit with error telling operator to flip it in the UI;
   do not auto-change account config).
2. Leverage: set /fapi/v1/leverage symbol=CRVUSDT leverage=2 on init
   (idempotent, verify readback, warn if account returns different).
3. Margin type: CROSS if not already (idempotent; -4046 "no need"
   counts as success).
4. Entry: POST-only limit at the bar-open reference price the engine
   logged (field price of the ENTRY event), timeInForce=GTX.
   quantity = NOTIONAL / price, rounded DOWN to stepSize from
   /fapi/v1/exchangeInfo (CRVUSDT); price rounded to tickSize
   (round half-even). NOTIONAL = 100 USDT per strategy signal.
5. Netting: the account holds the SUM of the 4 BASE books' signed
   positions (long +1, short -1, flat 0 each) x 100 USDT. When a
   strategy's BASE book flips or exits, send the DELTA order.
   If the net delta is 0, send nothing.
6. Exits: when a BASE book exit event lands, the account's aggregate
   position shrinks by that strategy's contribution (reduce-only when
   it reduces the net, else it is a flip: close + open in one delta
   order is fine in ONE-WAY mode).
7. NO chase: if a post-only entry is unfilled after the entry bar
   closes (1h TTL), cancel it. The engine's ledger treats unfilled
   entries as skipped: append a SKIPPED event to fill-log (do NOT
   rewrite the paper book; the divergence is DATA, log it).
8. clientOrderId = deterministic: sha256(f"{strategy}|BASE|{event}|
   {bar_open_ms}")[0:20] so retries never double-place. Before
   placing, GET /fapi/v1/openOrders?symbol=CRVUSDT and skip if an
   order with that clientOrderId exists.
9. Kill switches: (a) portfolio stop: if account realized PnL today
   (UTC, from /fapi/v1/income incomeType=REALIZED_PNL, summed) <
   -50 USDT, cancel all open orders, close position, set
   data/paper/halt.json {"halted_until": next UTC midnight, "reason":
   ...} and exit 0. (b) if 3 consecutive order API errors, halt the
   same way. Halt file honored on every run.
10. Reconciliation on EVERY start: fetch account position
    (/fapi/v2/positionRisk) + open orders, compare vs expected
    aggregate from state.json BASE positions. Drift > 1 CRV qty:
    print a RECONCILE block (expected vs actual), DO NOT auto-fix,
    exit 2 (operator decides). Drift <= 1 unit: auto-correct with a
    reduce-only delta and log it.

## FILL LOG + SLIPPAGE (the point of this phase)

- data/paper/fill-log.jsonl per fill:
  {"ts", "clientOrderId", "strategy", "event", "side", "intended_price",
   "filled_price", "qty", "slippage_bps", "commission", "order_id"}
- Slippage = (fill - intended)/intended, sign-adjusted by side
  (positive = worse). Post-only fills should be ~0 bps + fee; taker
  fallbacks will show real numbers.
- After each run pull /fapi/v1/income?symbol=CRVUSDT&limit=50 and
  append new rows (dedup by tranche+time) to data/paper/income.jsonl:
  COMMISSION and REALIZED_PNL = ground truth fees + PnL.

## RUN MODES (CLI)

- --dry-run (DEFAULT): full pipeline, orders are COMPUTED AND PRINTED
  as a table, nothing sent. State of a dry-run: writes nothing except
  stdout. Must be safe to run any time.
- --live: actually sends. Refuses if data/paper/halt.json active.
- --reconcile: reconciliation-only pass (no new orders beyond drift
  correction).
- --status: prints account balance, position, open orders, last 5
  fills, halt state. Read-only.

## TICK INTEGRATION

The 5-min cron will run: paper-signal-engine.py first, then this
connector --live. The connector reads the book delta since its own
state file data/paper/connector-state.json (last processed book line
count + last bar ts). Process only CLOSED-bar events (the engine
already guarantees this; assert it: if a book line has ts == current
open bar, refuse and warn).

## TESTS (scripts/test-testnet-connector.py, standalone, no pytest)

1. signature: known key/secret/params -> exact HMAC hex (fixture).
2. tick/step rounding: price 0.123456 -> tick 0.0001 rounding; qty
   123.4567 -> step 0.1 floor (use CRVUSDT-like fixtures).
3. netting: 4 books {+1, +1, -1, 0} -> net +1 => exactly one delta
   order of the net, not 4 orders.
4. clientOrderId: deterministic + distinct per (strategy, event, bar).
5. fill-log slippage math: long fill above intended = positive bps
   cost; short fill below intended = positive bps cost.
6. halt file: when active, --live refuses (exit 0, no orders).
7. dry-run default: parsing argv with no flags = dry-run.
All tests offline (no network; mock the http layer via injectable
fetch function).

## CONVENTIONS

stdlib + numpy only. UTC only. No em dashes. Never print keys or
signatures. On any unexpected exception: cancel nothing, print state
clearly, exit non-zero. Leave tree dirty only with your new files.

## ACCEPTANCE (reviewer will run)

1. tests fresh: all pass, exit 0.
2. --dry-run against real demo account: prints correct table
   (balance 5000, expected net position from state.json, no orders).
3. --status works read-only.
4. Reviewer independently recomputes one signature + one rounding
   fixture to the digit.
5. NO order is placed during your build runs (dry-run only). The
   FIRST live order is placed by the operator after acceptance.