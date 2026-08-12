# OFI-RESEARCH-SYNTHESIS.md — what the DEEP research run says + the pre-registered test

> Source: Parallel ultra8x run `ofi-research` (DEEP 98.2, 244 cites, 38
> tables, 68,770 chars). Landed 2026-08-13. Full text:
> /home/liebert511/parallel-ai-stack/test-results/ofi-research.content.md

## THE CANONICAL RESULT (what 65% R² actually means)

Cont-Kukanov-Stoikov R²=65% is a **contemporaneous 10-second price-impact
result** on 50 S&P 500 stocks, Level I data, one month — NOT a next-5m
forecast. Trade imbalance alone: R²=32%. The lab's tape is trade-only
for the old days and quote+book for the new anchored days — so the
honest prior for our EXACT OFI is the 65% cousin only when we have
quote events, which the anchored tape now provides.

## FOUR OFI FAMILIES (ranked for us)

1. **Canonical CKS quote-event OFI** — the first baseline. Needs quote
   events (we have them in the anchored tape).
2. **Multi-level / level-weighted OFI (MLOFI)** — OOS RMSE improvement
   over Level 1 documented; needs full book (we have 50 levels).
3. **Signed-volume / tick-rule imbalance** — the 32% cousin; computable
   from the trade tape alone (old days).
4. **PIN/VPIN toxicity** — alternatives, not primary.

## HORIZON EVIDENCE (what can be claimed at each horizon)

| Horizon | Evidence | Our status |
|---|---|---|
| 1s | OFI → mid-price change: strong (CKS) | anchored tape accumulating |
| 1m | OFI → next-1m: moderate | need 1d anchored |
| 5m | OFI → next-5m: WEAK in literature | the lab's target — needs 2wk |
| 15m | OFI → next-15m: weak | not a target |

## THE DECISION-READY INSIGHT (from the research)

**The first interaction should be ONE coefficient: `ALL_DOWN * zOFI60`,
with no threshold search.** Complexity is earned by stable incremental
net bps, not by screening. The lab's topology batch was killed by
walk-forward; the same standard kills `ALL_DOWN + OFI` if it fails OOS.

Mechanism (Table 15): ALL-DOWN describes a monotone sell sequence;
positive OFI = quote replenishment/ask removal → REVERSAL UP. Negative
OFI = continued sell pressure → CONTINUATION DOWN. Two-sided hypothesis,
no vague "big imbalance confirms candle" rule.

## PRE-REGISTERED TEST SPEC (frozen BEFORE the tape matures)

| Component | Primary value | Robustness values |
|---|---|---|
| OFI accumulation | 60s | 5s, 30s, 300s |
| Depth normalization | Mean L1 depth | L1 sum, top-5 sum |
| Z-score history | 1 day | 30m, 7d expanding |
| Extreme OFI | top/bottom 10% | 5%, 20% |
| Spread gate | <= rolling 75th pct | 50th, 90th |
| Cost label | 6 bp | 4 bp, 10 bp |
| Embargo | 5 min | 15 min |

## THE GATE (same standard as the batch)

1. Interaction coefficient `ALL_DOWN*zOFI60` stable in 4 folds
2. OOS log-loss + net-bps gain over the ALL-DOWN baseline
3. Gain survives 6 bp cost
4. Report ALL interaction cells even when negative

## STATUS

- EXACT OFI: anchored tape started 2026-08-12 23:47 UTC. Need >=1 day
  for the pipeline check, 2wk for the OOS verdict. Nightly cron
  (02:00) re-runs the extractor + telegrams.
- The `ALL_DOWN * zOFI60` interaction harness: to build when the tape
  hits 1 day (the z-score history needs a day of quotes).
- The Schrödinger trough signal (1.10x next-1, CI99) is a candidate
  sub-second feature for the same interaction family — but it decays
  by next-5, so it does NOT feed the 5m interaction directly.
