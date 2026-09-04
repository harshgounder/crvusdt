# ADDENDUM-20260904-A.md: corrections to AUDIT-20260904-REDACT.md after worker cross-examination

> Followed by ADDENDUM-20260904-B.md (final worker-wave findings F10-F20, read
> after A).

> Written 2026-09-04 ~19:15 IST. This repo's own rule: audit findings are never
> silently edited, corrections land as addenda. Three of my own claims did not
> survive verification. Corrections numbered C1-C3, plus worker-borne additions
> W1-W4. Everything below was re-verified on disk before writing.

## C1: my F3 (2874-vs-2862 discrepancy) is WRONG. The original total was right.

REDACT F3 said "2874 claim vs 2862 summed, 12 rows unexplained, hunt may have
double-counted". Worker 3 (docs) found the explanation and I verified it:

- results/sweep-nd/needs-data-sweep.csv = 12 rows (counted myself)
- 222 (screen) + 2640 (28 sweep CSVs) + 12 (sweep-nd) = 2874 EXACT

The 09-03 audit's error was only ever an incomplete SUM (it never added
sweep-nd), not a double count. Nothing double-counted. My F3 was itself an
incomplete-sum error of the same shape. The 2874 figure stands as stated in
the Sep-2 audit.

## C2: my "2874 includes 200 phantom screen rows" decomposition is WRONG.

REDACT F3 wrote screen = 422 (222 CSV + "200 phantom 'screen' TF rows").
Worker 3 showed the 222 in the Sep-2 breakdown is not a screen-subset line I
can re-derive: the actual screen tranche is results/screen/screen-tranche1.csv
= 222 rows (counted), and BOTH flag values are 5m/1h only. There is no
"screen" timeframe literal anywhere in scripts/indicator-screen.py
(grep count: 0). Correct decomposition of the 2874:

  screen-tranche1.csv 222 + sweep t1-t30 2640 + sweep-nd 12 = 2874

The phantom-TF theory is withdrawn. PART2's 222-line (which I called
"unexplained") remains imperfectly derived in prose but lands on the right
number; the defect is presentation, not inventory.

## C3: my "t11 has 200 rows, 15 more than its CSV" discrepancy is WRONG.

The claimed CSV row count in my table used the wrong baseline. Worker 3
showed t11 = 185 rows AND its doc claims 185 (not 200). My 200 came from
PART2's own stale prose, which I then "verified" against a different number.
t11 reconciles: 185 = 185. The Sep-3 audit's t21/t23 examples were wrong
(dissolve under the same tranche-offset misread), and my own t11 addition
was wrong too. Every tranche doc now reconciles with its CSV under the
correct pairing.

## W1: fill double-append (w1, loop worker) traced and confirmed live-path

scripts/testnet-connector.py:721 (uncommitted fix8-D tree): while a client
order id is pending across ticks, append_fills_from_trades re-appends a
duplicate FILL row on EVERY tick until resolution. Probed with a mocked
order lifecycle: count grows one per tick, unbounded, for the pending
window. Real book today: 2 fill rows for 2 real fills, so the live loop is
currently clean; the defect fires on the NEXT real multi-tick fill window.
Severity P2 (book hygiene + any downstream per-fill analytics), file:line
pinned, repro in research/audit-20260904-workers/task-1.log.

## W2: within-TTL fill race (w1): duplicate delta order after restart

Probe A (task-1.log): fill lands within TTL, connector ticks again before
placed_orders reconciliation, a SECOND delta order is placed for the
already-filled transition (rc=0, POST /order count=1, placed_orders grows).
Mitigated by reduce-only + post-only + demo balance, but it is a real
state-machine hole in the uncommitted fix8-D code. Severity P1-in-dirty-tree.

## W3: stats worker independent recomputes (w2) land with mine

- fold-level fee-corrected headline: 1.8654 = +86.54% (matches my E1)
- true h/l/c %R walk-forward rerun: +222.92% script-fee basis, +136.52%
  honest-fee basis; still embeds same-bar-close optimism (its fills remain
  same-bar), so the deployment-honest number is lower still. R1 (audit
  queue) should adopt +136.52% as the interim corrected headline.
- same-bar-close inheritance confirmed at zoo-walk-forward.py:80-82 and
  zoo-edge-gate.py:96-102 via zoo.simulate(): the optimism I quantified in
  REDACT F4 propagates to every registry/OOS gate number.

## W4: paper-book aggregation nuance (w5/w6)

Doc "BASE mean" framing (-0.43%/tr) is the best-looking cut; include-variant
means are materially worse for 3 of 4 strategies. Not a lie (BASE is named),
but the flattering aggregate is quoted everywhere without the sibling number.

## Status of REDACT after this addendum

F1-F2 stand. F3 is withdrawn and replaced by C1-C3. F4 stands, reinforced
by W3. F5-F9 stand. The errata owed to AUDIT-20260903-DEEP (sec 3.1 +117
math) and AUDIT-20260903-PART2 (positional-rot retraction, zero-vol 90-not-3)
remain owed, already queued as GO-gated edits in REDACT's queue section.
