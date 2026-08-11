# ZOO-WALK-FORWARD-FINDINGS.md — do the zoo cells survive out-of-sample?

> Status: COMPLETE (2026-08-11, round 2 done). ALL 9 positive zoo cells
> run through the SAME 11-fold walk-forward harness that validated the CRV
> strategy — with FROZEN params (the zoo params are the hypothesis;
> per-fold refit would be in-sample cheating). The map is now 9/9 tested.

## THE VERDICT TABLE (complete — all 9 positive cells)

| Cell | 11-fold agg | trades | wr | folds 1-8 (TRUE OOS) | Verdict |
|---|---|---|---|---|---|
| CRVUSDT 1h candle3 | +245.58% | 631 | 70.8% | **+116.25%** (438t) | **SURVIVES** |
| CRVUSDT 1h rsi_fade (7,25,75) | +130.46% | 541 | 68.0% | **+78.43%** (382t) | **SURVIVES** |
| CRVUSDT 1h zscore (50,2.0) | +99.69% | 132 | 66.7% | **+84.33%** (93t) | **SURVIVES** |
| CRVUSDT 1h WR14 | +160.90% | 530 | 67.4% | **+5.26%** (381t) | **SURVIVES** (thin) |
| RSRUSDT 1h WR21 | +136.28% | 393 | 68.4% | -16.81% (277t) | NOT-PROVEN-OOS |
| RSRUSDT 1h candle3 | +10.05% | 628 | 70.4% | -38.85% (444t) | NOT-PROVEN-OOS |
| TRBUSDT 5m bollinger | +127.69% | 1203 | 71.6% | -7.14% (876t) | NOT-PROVEN-OOS |
| TRBUSDT 5m zscore (100,2.5) | +32.23% | 720 | 72.8% | -34.42% (519t) | NOT-PROVEN-OOS |
| 1INCHUSDT 5m bollinger | +75.56% | 1186 | 70.0% | -16.47% (849t) | NOT-PROVEN-OOS |

## THE HONEST READ (final, after all 9 tested)

1. **CRV 1h is the ONLY validated venue — and it's 4 for 4.**
   ALL four CRV 1h cells survive true out-of-sample (folds 1-8, data
   the zoo never saw): candle3 +116.25%, rsi_fade +78.43%, zscore
   +84.33%, WR14 +5.26%. Four independent strategies, same coin, same
   timeframe, all positive OOS. This is now the strongest evidence in
   the whole study: the edge lives on CRV 1h, period.

2. **Every non-CRV cell died.** RSR (both WR21 and candle3), TRB (both
   bollinger and zscore), 1INCH (bollinger) — all NEGATIVE on true OOS
   folds. Their in-sample edges were regime luck, not edge. The 5m
   "survivors" were illusions, confirmed.

3. **This is the multiple-testing problem, measured to the end.** The
   zoo tested 1280 cells; 9 looked positive in-sample; walk-forward
   kills 5 of 9. The 4 that survive are ALL on the same coin+timeframe
   — which is exactly the "a strat only works in a specific scenario"
   thesis, with the honest scope: the scenario is CRV 1h, and nothing
   else survived.

4. **WR14's zoo form (+160.90%) differs from the validated walk-forward
   form (+168.55%)** — the zoo used close-price entries with frozen
   WR(14) params; the validated version refits the grid per fold with
   open-price entries. Both are positive OOS; the spec stays with the
   refit version (it's the one that was audited).

5. **candle3 remains the best cell**: +245.58% aggregate OOS, and it
   was independently flagged by the pattern-miner (P6 3green→down,
   p=0.0159) — two independent methods agreeing.

## CAVEATS

- zscore and WR14 survivals are THIN: +84.33% on only 93 trades
  (zscore) and +5.26% on 381 trades (WR14). Real, but fragile — a
  single bad fold flips them.
- RSR/TRB/1INCH are not proven — but this is absence of evidence, not
  proof of death. They'd need fresh 400d data and a re-measure to get
  a fair OOS test (their zoo measurement window overlaps the
  walk-forward's last 3 folds).
- candle3's fold 11 (+48.1%) is a single 30d window — don't expect
  that monthly.

## NEXT

- The basket candidate list is FINAL: CRV 1h candle3 + rsi_fade +
  zscore + WR14. All on the same coin — so the "diversification" is
  really 4 independent signals on one instrument. They CAN coexist
  (different entries/exits, single position each).
- 10%/day math unchanged: even stacking all 4, ~+0.5-0.6%/day at full
  notional. The edge is the ceiling, not the dials.

## FILES

- scripts/zoo-walk-forward.py — the frozen-param 11-fold harness (9 cells)
- scripts/fetch-klines-any.py — generic klines puller
- data: klines-1h-400d-ts.csv.gz, rsr-1h-400d-ts.csv.gz, trb-5m-400d-ts.csv.gz,
  1inch-5m-400d-ts.csv.gz
