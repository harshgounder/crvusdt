# SESSION-LOG-20260905-PART2.md: incident closure + venue contract + greens pivot

> Continuation of SESSION-LOG-20260904-05.md (PART 1-9 there).
> This PART 10 covers: the full incident closure (fix9-k series,
> stage C repair, stage D soak), the venue-contract page, and the
> new GREENS-15M directive from the user (plan + build queue).
> Everything here was execution-verified; commits are the ground
> truth, this doc is the map.

## 1. What happened, chronological (all 09-05, IST unless noted)

1. User rejected the first incident-fix plan as shallow/badly
   thought. Deep re-derivation from code + exchange truth produced
   FIX9-K-REFINED-SPEC.md (commit ad24de1):
   - PROVEN co-primary cause C1: cid rotation. connector cid
     hashed engine's state.last_ts; every hourly bar close minted
     a NEW cid; dup-guard could never match; one legal POST per
     bar while delta stuck at 2 (simulated 8 distinct cids
     13:00-20:00 UTC). TTL expiry (the first audit's blame) is
     secondary.
   - C2 (co-primary): demo-fapi userTrades clientOrderId='None'
     string on every row; all fill cameras clientOrderId-keyed ->
     last_net never advanced -> delta pinned.
   - C3: GTX/post-only NOT enforced on demo (theater fills).
   - Fix design: 3 independent kill layers + telemetry +
     serialization + resume gate + orderId camera.

2. STAGE A (halt extension): halt.json halted_until -> 09-12 UTC,
   require_operator_clear pre-armed. Verified tick stayed halted.
   (This blocked order 11; the loop was halted 09:00-12:40 UTC.)

3. STAGE B via opencode/muse (model meta-muse-spark-1.3), replay-
   first methodology, 5-gate verification per commit:
   - b1 0a9bbb5: scripts/test-replay-hourly-delta.py. Harness
     reproduces re-arm loop from committed data (2 POSTs with
     current guarded code vs 10-order pre-guard reconstruction);
     replay cids fd16cfa448/6ad027b553 match real fill-log
     verbatim; divergence D1-D5 line-level. D5 NEW BUG found by
     harness: rc=2 ambiguity return skipped save_connector_state
     -> stale placed_orders + unbounded SKIPPED regrow.
   - b2 86f901b: fix9-k-v2a (cid = hash(net) only: stable per
     transition) + v2c (legacy-cid migration guard: re-hash
     candidates net 0..20 x {state_ts, placed_ts, placed_ts
     floored to hour}; block same-transition re-POST). Harness
     Phase D r1/r2/r3 GREEN.
   - b3 528b1eb: fix9-k-v2b ACCOUNT-TRUTH: in delta branch, if
     |actual*mark - net*NOTIONAL| <= USD_TOL(5.0): transition is
     complete regardless of fill visibility (advance last_net +
     last_confirmed_qty, no POST). Entry-anchored parity legs
     logged (audit-only). D5 fixed (save before every rc!=0
     return). r4/r5/r6 GREEN.
   - b4 2136300: fix9-l tick-log: paper-tick.sh persists every
     connector line per tick to data/paper/tick-log.jsonl
     {ts,mode,lines,rc}, 5MB rotation; cron copy mirrored
     byte-identical (cmp verified). t1/t2/t3 GREEN.
   - b5 c7c2842: fix9-m flock: run_live takes LOCK_EX|LOCK_NB on
     CONNECTOR_STATE_PATH+'.lock', exit 7 busy on contention,
     release on all paths, --status/--reconcile lock-free.
     l1/l2/l3 GREEN (real subprocess race).
   - b6 af8aea4: fix9-n resume gate: API-error halts carry
     require_operator_clear; on expiry WITHOUT
     data/paper/operator-clear: reconciliation dry-report (book
     net, actual, mark, expected USD, drift USD) and stay halted
     rc 0; clear consumed on resume. h1-h4 GREEN.
   - b7 8464177: fix9-o orderId camera: POST response orderId
     stored per placed_order; userTrades matched by orderId when
     cio missing (seen_trade_ids dedup, _f8_fills, FILL rows).
     r7/r8/r9 GREEN. Historical truth logged: live incident
     entries have no order_id (capture did not exist); 09-02 FILL
     row order_id=298190268 was the manual linkage.
   Suite discipline: connector A/B stash-verified 143 pass/21
   fail identical pre/post EVERY change (the 21 = live-halt
   artifacts, environment-caused, NOT regressions), engine 100%,
   em-dash 0 in all touched files.

4. STAGE C REPAIR (user GO; pre-exec sweep caught the divergence):
   - sweep found: engine exited BOTH BASE positions at the 06:00
     UTC bar while halted -> book net 0, entry-anchored target
     563.24 CRV STALE, correct repair = FLAT.
   - resume: halt expired-by-operator + touch operator-clear.
   - one tick: fix9-f drift branch -> 'Placing reduce-only
     correction: SELL 5600.0 @ 0.3579 (price source: book)', rc 0.
   - PROOF UNDER FIRE: flock killed my manual confirm tick vs
     live cron 12:40:15 race (exit 7, zero damage); the cron tick
     booked the SELL via fix9-o CAMERA: 9 FILL rows, 5600.0 total,
     commission 0.400848, cio='None' on every trade row. First
     automated orderId-linked fill recovery in repo history.
   - reconciliation exact: income +31.248 REALIZED_PNL =
     5600 x (0.3579 - 0.35232); balance 5006.83 -> 5037.68;
     position 0.0; halt + clear consumed.
   - commits a7aea76 (state) + 39d655c
     ADDENDUM-20260905-STAGE-C.md (divergence record, spec
     unedited per addendum policy).

5. STAGE D SOAK + DOCS:
   - b8 bb48d2d: scripts/soak-watch.py: zero-unrequested-POST
     assertion. 'Placing delta order' lines authorized iff a BASE
     book ENTRY/EXIT in [-15m,+2m] (one per event); 'correction'
     lines iff qty<=6000 + no nearby event; anything else =
     VIOLATION exit 1. Notes: HALTs, API errors, busy-exits,
     gaps, pre-06:00-UTC historical records excluded. s1-s5
     self-tests GREEN. Live 24h: SOAK OK.
   - cron 3d226d85dd4e 'crv-soak-watch': hourly, no_agent,
     wrapper ~/.hermes/scripts/crv-soak-watch.sh, silent-unless-
     violation -> telegram. First fire 13:51 IST.
   - 8fccd55 VENUE-CONTRACT-FAPI-DEMO.md: V1-V7 verified contract
     facts (cid rewrite, cio='None', orderId stable join, GTX
     theater, reduce-only works, tight rate limits, allOrders
     cap), D1-D4 demo-conditioned design notes for the real-venue
     port, and an honest fee finding: demo commissions
     INCONSISTENT (0.0200% repair fills vs 0.0106% incident-era
     BUY fills) -> do not calibrate fee models on demo.

6. Loop posture at log time (09:45-10:35 UTC probes): LIVE, FLAT,
   book==mirror==account all zero, 23 clean ticks (1 benign rc=7
   busy from my own manual race, 1 transient DNS rc=1, both
   explained), zero new POSTs, soak OK.

## 2. Rulebook recap (why flat is NORMAL, verified from code)

Engine (scripts/paper-signal-engine.py): 1h closed bars, next-open
entry pricing (no lookahead), 4 strategies (candle3 3-down/up
closes, rsi_fade RSI<25/>75, zscore |z|>2, wr14 WR<-80/>-20 +
funding gate 0.02%), x4 variants (BASE exits on SMA20 cross only,
HARD 1%, ATR 2xATR14, TIME 24 bars). ONLY BASE variant touches
the account; target = net x $100 notional. Guards block UNWANTED
orders only (3 layers + halt/lock/clear gates). 112 BASE entries
in 5 weeks: flat stretches are the rule, not the exception.

## 3. NEW DIRECTIVE (user 09-05): GREENS-15M

User decision: the paper system trades EVERY 15-min candle from
now on: enter at candle open, exit before or at candle close
(force), per-bar result logged (what went right/wrong and why),
optimize over thousands..hundreds of thousands of iterations
toward the all-green bar grid. This is the PART 9 idea made the
PRIMARY mode. Full plan + gates: GREENS-15M-PLAN.md (same commit).
Key inherited constraints: 0.5%/bar is oracle-impossible
(ORACLE-BOUND-FINDINGS: perfect-hindsight 5m bound = 0.14%/bar);
honest target family 0.02-0.05% net/bar on winnable bars
(15m winnable share ~64% at 0.6% range); demo fills are theater
(V4 venue contract), funding + fees hit every bar.

## 4. Open queue after greens kickoff

- PR7 still HELD (EVO-0002 hold / EVO-0003 reject per r2 fold
  analysis; candle3 uncertified). User's call, unchanged.
- E-track: real-venue port + trial-ledger rebuild (separate GO).
- 14-day incident diagnostics window runs to ~09-19 (soak cron is
  its instrument).
- Maker-fee probe still open (demo fees useless per V4 finding).
