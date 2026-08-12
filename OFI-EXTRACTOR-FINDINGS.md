# OFI-EXTRACTOR-FINDINGS.md — Phase 3: order-flow imbalance pipeline

> Status: PIPELINE BUILT — VERDICT PENDING (tape accumulating).
> Script: scripts/ofi-extractor.py (+ l2-recorder.py upgrade).

## WHY OFI (the prior)

Cont-Kukanov-Stoikov (2014): quote-level OFI explains ~65% of next-interval
mid-price variation (R²=0.65); trade-imbalance-only cousins sit at ~32%.
Our tape was trade-only until today — the recorder now captures L2
(diffDepth@100ms, 50 levels) + full-book snapshots, so we can compute the
REAL quote-level OFI, not the 32% cousin.

## WHAT WAS BUILT (2026-08-12)

1. l2-recorder.py upgraded (live, systemd):
   - every depthUpdate row now stores u/U sequence ids (was dropped)
   - full-book REST snapshot every 60s (data/live/snaps/*.jsonl)
   - fresh book anchor on EVERY ws (re)connect via on_open -> REST /depth
   - verified: anchor snap @ on_open u=11272718917169 (journalctl)

2. scripts/ofi-extractor.py (new):
   - EXACT mode: per-event book reconstruction, span-acceptance
     (U <= lastUpdateId+1 <= u — Binance spec), bars with anchor gaps
     DROPPED, coverage >=0.9 gate. ofi_raw = sumB - sumA,
     ofi_norm = (sumB-sumA)/(sumB+sumA) in [-1,1].
   - APPROX mode: same math on the OLD unanchored tape (08-11/08-12).

## THE HONEST FINDING: APPROX IS STRUCTURALLY INVALID — NOT SHIPPED

First run showed ofi_norm mean +0.18 with 332/336 bars positive. That is a
STREAM ARTIFACT, not order flow:

- diffDepth deltas WITHOUT sequence anchors cannot distinguish "qty
  changed" from "level re-stated". 30% of events touch only one side
  (b_only 22%, a_only 8%) and the book has a large static mass, so
  sumB - sumA measures the stream's refresh asymmetry, not flow.
- The CKS OFI definition REQUIRES a full book (or at least anchored
  per-level deltas). Unanchored diffDepth fails that requirement.

Decision: APPROX numbers are NOT reported as findings. No OFI win-rate,
no tertile table, nothing. The pipeline's APPROX path exists only for
sanity checks against future EXACT output. (Caught in self-review —
the +0.18 would have been a lie dressed in a caveat.)

## EXACT: PENDING (by design)

- Anchored tape started 2026-08-12 23:47 UTC. Need >=1 full day for a
  pipeline-complete check; 2 weeks for an OOS verdict (plan Phase 3 gate).
- Nightly cron re-runs the extractor and telegrams the EXACT summary;
  first meaningful output expected 2026-08-14.

## FILES

- scripts/ofi-extractor.py — EXACT + APPROX passes, labels from fresh 5m
  klines (data/live/klines-5m-fresh.csv.gz)
- scripts/l2-recorder.py — upgraded (u/U + snaps + on_open anchor)
- data/live/ofi/ofi-approx-20260811-20260812.csv — artifact numbers,
  kept for reference ONLY, flagged in header
- data/live/snaps/ — book anchors accumulating
