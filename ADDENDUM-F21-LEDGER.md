# ADDENDUM-F21-LEDGER.md: the duplicate fill row, kept as evidence (2026-09-06)

## What this records

data/paper/fill-log.jsonl contains, for exchange order 300468219
(the 09-05 repair SELL 5600), TEN SELL FILL rows summing to
11,200.0 CRV. The venue truth is 5,600.0. Row 10 is a duplicate:

  rows 1-9: ts 1788592124143..1788592128153, qty 14.7, 14.9,
    14.1, 14.9, 14.5, 14.7, 14.3, 14.2, 5483.7 = 5600.0 exactly,
    booked live by the trade-scan camera across the first ticks.
  row 10:  ts 1788595815098, qty 5600.0, commission 0.40084796,
    which equals the SUM of rows 1-9 commissions
    (0.00105222+0.00106654+0.00100927+0.00106654+0.00103791+
     0.00105222+0.00102359+0.00101643+0.39252324 = 0.40084796).
    Booked by the TTL-archive aggregate path 63 min later with
    zero dedup. Proof arithmetic, not interpretation.

## Why it stays in the file

Audit-doc policy: evidence is never silently edited. The row is
the F21 bug's fossil. The fix (commit 826ba28, F21 residual
booking in process_ttl_orders) prevents recurrence; harness
Phase E tests it (E-full: 0 new rows when fully pre-booked;
E-partial60: exact 2240.0 residual row).

## Consumer rule until a deduped view exists

ANY dashboard, finding, or count that reads SELL/BUY totals
from fill-log.jsonl across the 09-05 07:08-08:11 UTC window must
EXCLUDE the row with ts=1788595815098. True per-order sum for
300468219 = 5600.0. Income.jsonl (exchange-sourced, 9 rows,
+31.248) was never affected. Position and balance were never
affected.

## Timeline honesty note

The 09-05 session report said "9 FILL rows = 5600.0, decimal
exact". That was TRUE at 07:40 UTC. Row 10 landed 08:11 UTC,
after the report. The recheck on 09-06 caught it; the claim was
point-in-time-correct but should have carried a timestamp guard.
Recorded as commander error class in SESSION-LOG-20260905-PART2
follow-up (PART 3).
