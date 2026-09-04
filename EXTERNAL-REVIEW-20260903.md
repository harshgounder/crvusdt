# EXTERNAL-REVIEW-20260903.md : third-party review of HEAD (5150e48)

> Source: independent review by Kiki (Ayush's agent), 2026-09-03. This is a
> fresh-eyes pass over the committed code and CSVs, not a re-run of the lab.
> All claims below cite files and line numbers in this repo at HEAD.
> Status: SUBMITTED for Harsh's response. No code was changed.

## TL;DR

1. The +168.55% headline is overstated by the backtest code's own fee and
   oscillator implementation: fee is deducted ONCE per round trip (0.05%)
   while the spec states 0.05% per side, and Williams %R is computed on OPEN
   prices only, not high/low/close as the spec defines. A fee-corrected
   estimate lands near +86.5% (still positive, still single-regime).
2. Three different engines produce three different wr14 result sets
   (spec walk-forward, zoo walk-forward, registry) and no doc reconciles them.
3. The connector's P0 sync-advance bug (CONTINUATION-20260903.md section 6)
   is visible in code at scripts/testnet-connector.py lines 1007-1020, and
   the last_confirmed_qty field the fix depends on is never written anywhere
   in the current source.
4. Everything else about this repo's discipline is genuinely good. The
   negative-results culture is the asset. This review is a contribution, not
   a takedown.

## 1. Fee undercount in the headline backtest (CONFIRMED IN CODE)

scripts/walk-forward-validate.py line 71 (long) and line 76 (short):
    net *= (1 + ret - 0.0005)
One 0.05% deduction per round trip. STRATEGY-SPEC.md section 1 states the
fee model as "0.05% per side (0.1% round trip)". At the stated model, each
trade should deduct 0.1%. With 729 test trades, the extra 0.05% retained per
trade compounds by a factor of 1.0005^729 = 1.44. The aggregate +168.55%
(compound of fold nets, verified from results/walk-forward.csv) becomes about
+86.5% under the spec's own fee assumption. Question: was the single 0.05%
deduction intentional (0.05% RT model) or a bug? The spec text and the code
disagree; one of them should change. Fee-basis note (per red-team review):
the +86.5% figure assumes 0.05% taker per side. Binance VIP0 futures is
0.02% maker / 0.05% taker, so if the live loop runs post-only maker entries
the honest number sits between +86.5% and the true-h/l/c rerun (+136.52%
honest-fee basis per the 09-04 red-team audit).

## 2. Oscillator mismatch (CONFIRMED IN CODE)

STRATEGY-SPEC.md section 2 defines Williams %R(14) using highest-high and
lowest-low of the 14-bar window (price bars with high/low/close). The
walk-forward code computes williams_r() over the OPEN series only
(walk-forward-validate.py: load_1h (:28) returns (openTime, open); line 53 passes
prices to williams_r; lines 42-43 take max/min of the open window). The
+168.55% headline is therefore for an opens-only oscillator variant, not the
spec'd %R. The zoo engine (strategy-zoo.py) implements %R over high/low/close
and produced materially different results (registry M-04 tw_net +12.1%, 530
trades; zoo true-OOS fold figure +5.26% per commit 78dff42). Three wr14
numbers, three engines, no reconciliation doc. The registry's trade-weighted
numbers are the more conservative and more defensible metric.

## 3. Fill timing assumption

Entries and exits fill at prices[i] in the same iteration where the open-only
oscillator crossing at index i is evaluated (lines 55-77). That is a
same-instant model at the bar open, not lookahead (the open print is the
input), but it assumes zero-latency reaction at every bar boundary with no
spread. Fine as an upper bound; not a live-fill expectation. The spec's own
caveat 4 says the same.

## 4. Connector P0 + a new code smell (CONFIRMED IN CODE)

The sync-advance gate (scripts/testnet-connector.py lines 1007-1020):
when delta != 0, no open orders, and actual_qty == last_confirmed_qty, the
connector advances last_net to net and zeroes delta WITHOUT placing the
required exit order. That is exactly the 09-03 02:00 UTC incident: book went
3 -> 0, account stayed at 823.9 == last_confirmed, nothing resting, gate
fired, exit never sent, and the drift baseline then compared 823.9 against
itself, so the cron returned rc 0 forever.

NEW FINDING: last_confirmed_qty is READ at lines 1008, 1009, 1025, 1026 but
WRITTEN NOWHERE in testnet-connector.py (grep-verified). load_connector_state
default (lines 313-331) does not include the key. Only the committed legacy
data/paper/connector-state.json carries it (value 823.9). Consequences:
(a) on a fresh state file the FIX7/FIX8 logic never engages
(conn.get returns None), and (b) after any future fill the baseline stays
frozen at the legacy value, producing false drift or a gate that never
fires. FIX8 must add a persistent write of last_confirmed_qty on confirmed
fills, not just the advance-rule change.

Minor: PHASE2-BRIEF rule 10 says drift <= 1 CRV should auto-correct with a
reduce-only delta; run_reconcile prints "auto-correcting" (line 895) then
returns 0 without sending an order. Also process_ttl_orders cancels ALL open
orders on a resting TTL order (line 644), heavier than canceling the one
expired order.

## 5. What checks out (independently verified from committed artifacts)

- results/walk-forward.csv: 11 folds; compound of fold nets = +168.55%;
  729 trades; trade-weighted winrate 67.35%. The arithmetic is exact.
- results/both-sides-gate-combos.csv: top row F1 = 80.50% / 196 trades /
  74.49%, matching the spec's 90d funding-gate claim.
- results/pattern-miner.csv: 54 rows. results/zoo/zoo-results.csv: 1,280
  rows. results/correlation/coins-5m.csv: 526 rows. monster-hunt catalog:
  11,312 rows. sweep CSVs: 28 files, one schema, 2,640 rows.
- The 400d root klines are corrupt (my median-close measurement: 85,205 /
  342,080 / 1,168,702 / 5,049,330 for 1m/5m/15m/1h of a ~0.3 coin). INDEX.md
  already flags this; the clean data used by the headline backtest lives in
  the sibling crypto-quant-lab repo (hardcoded path), not here.
- The engine + connector are thoughtfully built (deterministic order IDs,
  TTL, kill switches, -1102 soft-success, archived-order resolution, tests
  offline via injectable fetch). Test files: engine ~8 functions, connector
  26 functions.

## 6. Open questions for Harsh

1. Pick one engine as truth for wr14. The spec number, the zoo number, and
   the registry number cannot all be the same strategy.
2. Fee: 0.05% once or per side? The spec and code disagree; the headline
   moves by ~44% on the answer.
3. Land FIX8 with the last_confirmed_qty write path (section 4).
4. External-review-20260811 items still open at HEAD: long/short split,
   short-CRV benchmark, slippage sensitivity re-run, funding carry booking,
   Bonferroni-corrected pattern table. The paper engine now runs stop
   variants (item 1 of that review) and the cross-asset ask was answered
   honestly by the zoo (non-CRV cells die OOS), which is real progress.

Full analysis project (deeper, with docs 01-08) is held by Ayush under
~/projects/crvusdt-analysis/ on his host; ask him if you want it pushed
here as docs/.
