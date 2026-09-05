# ADDENDUM-20260905-STAGE-C.md: repair as-executed (divergence from FIX9-K-REFINED-SPEC)

> This addendum records, verbatim-from-observations, what Stage C actually
> was, because the plan's repair recipe (section 3, STAGE C) was built on
> net=2 numbers that the live system had already invalidated. No silent
> edits: the spec stands as written, this addendum supersedes it for the
> repair that ran.

## Divergence (caught by pre-execution verification sweep)

Plan said: repair target = entry-anchored expected 563.24 CRV
(100/0.3531 + 100/0.3571), excess = 5,036.76 CRV.

Truth found ON DISK before any live action, 09-05 ~07:00 UTC:
- engine kept running while the connector was halted
- at the 06:00 UTC bar close it EXITED both BASE positions:
  wr14|BASE EXIT @ 0.3566, rsi_fade|BASE EXIT @ 0.3566
  (paper-book.jsonl rows, ts 1788584400000)
- state.json last_ts = 09-05 06:00 UTC, positions 8, BASE count 0
- entry-anchored expected = 0.00 CRV
- connector last_net = 0 (already matched book net 0)
- placed_orders = 1 stale incident-era entry (f5a3a447, BUY 560,
  placed 09-05 00:01:15 UTC, order_id None, age ~7h = past TTL)

Consequence: the correct repair target was FLAT, not 563.24. The
563.24 number died with the 06:00 bar. The mirror did not need a
last_net edit (it was already 0 = book truth). The machine's own
fix9-f drift branch was the repair vehicle: net==last_net==0,
drift = 5600 - 0 = 5600 > DRIFT_LIMIT, corr SELL 5600, closes
within existing long -> reduceOnly=True, no fabrication guard.

## Execution log (every step witnessed)

1. Backups: /tmp/halt.pre-C.json, /tmp/connector-state.pre-C.json,
   /tmp/state.pre-C.json
2. Resumed the halt: halted_until = now - 5s (was 09-12 extension),
   kept require_operator_clear=true, touched data/paper/operator-clear
3. One live tick (paper-tick.sh): engine noop; connector:
   'operator clear accepted', TTL-resolved the stale BUY 560 entry
   (-2013, cio None, order_id None -> SKIPPED ARCHIVED_NO_FILLS,
   one row, no regrow), then:
   'Placing reduce-only correction: SELL 5600.0 @ 0.3579
   (price source: book)', rc 0
4. 5-point witness sweep:
   W1 status: Balance 5037.68, Position qty=0.0, Open orders 0,
     Halt none
   W2 halt.json + operator-clear both GONE (consumed)
   W3 tick-log record: rc 0, 4 lines incl the SELL placement
   W4 income.jsonl: 9 new rows, +31.248 REALIZED_PNL total
   W5 state.json: positions 8, BASE 0
5. Confirmation tick collided with the LIVE cron tick (12:40:15):
   both raced; flock made the loser exit 7 'connector busy'. This
   was the fix9-m guard WORKING IN PRODUCTION, not a failure: the
   exact TOCTOU class that minted live order 2 on 09-04 is now
   mechanically impossible (the cron run did the work).
6. fix9-o camera then proved itself LIVE: the cron tick recovered
   the SELL fills via exchange orderId linkage (order_id
   300468219, clientOrderId='None' on all userTrades rows):
   9 FILL rows, total qty 5600.0, price 0.3579, commission
   0.400848. This is the first automated orderId-linked fill
   recovery in the repo's history (the 09-02 BUY 823.9 FILL row
   was manual).

## Reconciliation (all to the decimal)

- 5600 CRV x (0.3579 - 0.35232 avg entry) = +31.248 USDT
- income REALIZED_PNL sum = +31.248 (exact)
- commissions 0.400848; balance 5006.83 + 31.248 - 0.401 = 5037.68 (exact)
- fill-log SELL rows: 9, sum 5600.0, all @ 0.3579, slippage 0.0 bps

The incident overhang closed WITH PROFIT on the exit leg. The whole
incident (paper venue) final tally: opening chaos cost fees, the
repair leg (+1.6% move on the full 5600) netted +31.248 - fees.

## Post-repair live state

- Loop LIVE: halt consumed, operator-clear consumed
- cron e936f7f4294f (crv-paper-tick, every 10m, deliver=telegram)
  is the only execution path; manual ticks now collide safely
- position FLAT, book net 0, mirror last_net 0: consistent
- tick-log.jsonl + connector-state.json.lock gitignored (operational)
- commit a7aea76 holds the repair state snapshot

## Remaining (unchanged from spec section 4)

E. real-venue port design + trial-ledger rebuild (separate GO)
F. manual tick = --status/--dry-run only while cron is live
   (policy comment landed in paper-tick.sh with fix9-l)
Plus Stage D: 24h soak with zero-unrequested-POST assertion, then
the venue-contract page (deliverables of the current session).