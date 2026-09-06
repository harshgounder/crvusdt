# FIX21-SPEC.md: fill-ledger double-book plus backlog closure plan (2026-09-06)

> Status: SPEC ONLY, no code changed. F21 fix needs explicit GO.
> Everything below was verified from disk in the last hour; mechanisms
> quote file:line, facts carry timestamps, open points are labeled
> UNVERIFIED, never filled in.

## 0. Intent of this doc

The 09-06 recheck found one real new defect (F21), one plan lag
(r3d/r3e unfolded), two pending audits (r3f/r3g), stale records
(suite baseline, fill totals, PR count), and correctly-queued work
(G1/G2/G3). This doc gives each a fix design, an order, a gate,
and the reason for the order. Nothing here trades, deletes, or
touches live state. The only code change proposed is F21, demo
paper loop, TDD with replay proof before commit.

## 1. F21 mechanism, VERIFIED from code lines

FACT (exchange vs ledger): order 300468219 (repair SELL 5600)
filled exactly 5600.0 on venue, positionRisk 0 after. Fill-log
holds 10 SELL FILL rows for it totaling 11,200: 9 partials
(14.7/14.9/14.1/14.9/14.5/14.7/14.3/14.2/5483.7 = 5600.0,
ts 1788592124xxx, trade times) plus row 10 (qty 5600.0,
ts 1788595815098, commission 0.40084796 = exact sum of the 9
partial commissions). Income (exchange-sourced) holds 9
REALIZED_PNL rows summing 31.248, correct. So money right,
ledger 2x. VERIFIED by re-query 09-06 08:30 UTC.

PATH 2 (trade scan, lines 920-997): append_fills_from_trades.
Runs every tick. Matches userTrades rows by cid, else by
orderId camera (line 929-935). Dedups three deep: in-run seen
set (939-941), seen_trade_ids pkeys incl trade id (942-946),
fill-log sig set (948-952). Books one row per trade. This path
booked the 9 partials across the 07:08-07:20 ticks. Correct.

PATH 1 (TTL archive, lines 753-800): process_ttl_orders. Fires
when a tracked order ages past BAR_MS 3600s AND get_order_status
raises -2013 (archived, line 763). Pulls userTrades, matches by
cid OR orderId (769-772), prints the same camera line (777),
then books ONE aggregate row: total_qty sum, vwap, summed
commission, ts = now_ts (786-800). Dedup against already-booked
fills: NONE. No logged check, no seen_trade_ids check.
At the 08:11 tick (63 min after the 07:08 POST) the SELL entry
aged out, status raised -2013, the 9 partial trades still in the
trade window matched by orderId, aggregate 5600.0 booked again.
Row 10 ts trails its tick record ts by ~10s, consistent with
now_ts captured at TTL processing start. Commission-sum
equality closes the proof. MECHANISM VERIFIED, no probe needed.

WHY IT EXISTS (intent of the original code): Path 1 predates the
camera. Its job is end-of-life accounting for a tracked order the
venue forgot: book what the trades say, or SKIPPED when nothing
matches. The camera (fix9-o) later taught Path 2 to book fills
live, but nobody re-taught Path 1 that its matches may already
be booked. Two writers, incompatible keys: per-trade pkeys vs
one aggregate with tick-ts. Classic.

WHY NOT WORSE: income reads the income endpoint, not the log.
Position reads positionRisk. No order decisions read fill-log
sums in the live path (verified: no consumer in run_live sums
fill qty; dashboards do, offline). So blast radius is offline
reporting plus any future logic that trusts the log. Still must
fix before G1 cites fill counts or G3 books live fills the same
way at 96 bars a day, where this class would spray duplicates
routinely.

## 2. F21 fix design (muse implements, commander gates)

2a. Residual booking in Path 1. Before append_fill at line 786:
sum already-booked FILL qty for this order_id from
read_fill_log (same source the logged set uses, lines 888-897).
residual = total_qty - booked. If residual <= 0: skip the row,
still advance _f8_fills by len(matching) (the fills are real,
the mirror must credit them), print the skip with numbers.
If residual > 0 but < total_qty: book ONE row for residual at
vwap with pro-rata commission, print partial-residual line.
Only the full-unknown case keeps current behavior. Floor
residuals below step size to zero (dust rule, logged).

2b. Forensic tags. Both camera print sites (777, 995) gain a
path label (ttl-archive vs trade-scan) plus matched trade ids.
Future double-books then identify their path in one tick-log
grep. Cheap, permanent.

2c. Tests (TDD, replay-first). Extend
scripts/test-replay-hourly-delta.py with Phase E: seed 9
partial camera rows for one order_id, run the TTL-archive tick,
assert exactly 0 new FILL rows and _f8_fills credited; second
case with 60 percent pre-booked asserts exactly the 40 percent
residual row. Unit test for the residual math incl dust floor.
Suites must hold 163/1 connector, engine 100 percent.

2d. Ledger note, addendum only. Row 10 stays in fill-log
(evidence, never rewrite history). ADDENDUM records it as
F21-duplicate with the proof arithmetic. Any dashboard or
finding quoting SELL totals across the repair window must
subtract it until a deduped view exists. My 9-rows-5600 claim
(07:40 UTC) was true then; current log reads 10 rows 11,200
with 1 duplicate. Both statements timestamped here.

2e. Gates (5, same discipline as stage B): harness Phase E
green, suites twice identical, hostile diff, dry halted tick,
live 24h with zero duplicate-order_id rows (soak-watch gains
that assertion, small addition to soak-watch.py).

## 3. Backlog closure table (order = build order)

B1 F21 fix above. Owner muse, gate commander 5-gate. FIRST
because every fill count downstream (G1 metrics, G3 bookings,
dashboards) reads the poisoned column. No key, no money, no
user input needed except GO.

B2 r3f audit (fee floor + venue pick). Owner muse, same
checklist shape as r3a-e. SECOND because its venue verdict
feeds plan v3 cost and port sections. No key needed (local).

B3 r3g audit (ML bar classifier). Owner muse. THIRD, same
reason, feeds G1 family list. No key needed.

B4 plan v3 fold. Owner commander (docs). Folds r3d MUST-DO 1-9
as G-live fetcher acceptance criteria, r3e TOP5 + B1
pre-positioning + B2 flatten exemption + B3 watchdog + skew
assert as G3 safety requirements, r3f + r3g verdicts to cost
and family sections. Closes the behind-by-2 gap. Gate: grep
shows r3d/r3e/r3f/r3g present, em dash 0, commit + push.

B5 durable record refresh. Owner commander. Task progress:
suite 163/1, fill-log 10 rows with F21 flag, PR count 7 with
PR7 open, plan v3 HEAD. Session log PART3 for 09-06 (F21,
recheck findings, this spec). Gate: push, mnemosyne set.

B6 G1 sim brief to muse. Blocked until B2-B4. Uses certified
families (P5 primary per r3b), TP grid per r3a, objective J
per r3c, cost lock 6/8/10 bps, trial ledger at birth,
quarantine honored. Gate per plan v3 G1 acceptance.

B7 G2 walk-forward + GREENS-FINDINGS + family letter GATE
(user picks). Then G3 cutover brief (includes G-live fetcher
acceptance from B4 + sleep-safety B1-B3 + F21-hardened
booking). Then G4 nightly + weekly. All per plan, unchanged.

B8 separate lanes, no order implied: OFI cron triage (still
erroring 09-06 02:01, owner later, research debt),
PR7 call (user: merge-as-research / demand per-fold data /
close), E-track real-venue port (separate GO + KYC),
14-day diagnostics to ~09-19 with soak as instrument.

## 4. Intent analysis, why this order and not another

Ledger before learning: F21 poisons measurement, and G1/G2
are measurement. Fixing the ruler precedes every reading.
Audits before plan fold: r3f/r3g can still move cost and
family verdicts; folding v3 twice wastes a cycle and risks a
half-folded plan, the exact failure B4 exists to prevent.
Plan before code: G1 is the first code that spends the
verdicts; the b-series proved replay-first plus brief-first
keeps muse output verifiable. Sim before live: the family
letter is a money decision and only walk-forward plus ledger
earn it. Sleep-safety with G3 not before: rules without the
live lane to attach to rot into stale text; they ride the G3
brief as acceptance criteria, already written in audit-r3e.
OFI and PR7 off the critical path: neither blocks greens,
both keep their own lanes and owners.

## 5. What needs the user

F21 GO (this spec, one word). Family letter at B7. PR7 call
whenever. Fresh parallel keys only if r4 waves are wanted;
B1-B6 need none. Laptop awake stays yours until G3 safety
lands. Nothing else is blocked on you.
