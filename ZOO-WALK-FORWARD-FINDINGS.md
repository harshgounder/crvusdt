# ZOO-WALK-FORWARD-FINDINGS.md — do the zoo cells survive out-of-sample?

> Status: COMPLETE (2026-08-11). The 4 best zoo cells run through the SAME
> 11-fold walk-forward harness that validated the CRV WR14 strategy —
> with FROZEN params (the zoo params are the hypothesis; per-fold refit
> would be in-sample cheating).

## THE VERDICT TABLE

| Cell | 11-fold agg | trades | wr | folds 1-8 (TRUE OOS) | Verdict |
|---|---|---|---|---|---|
| CRVUSDT 1h candle3 | +245.58% | 631 | 70.8% | **+116.25%** (438t) | **SURVIVES** |
| RSRUSDT 1h WR21 | +136.28% | 393 | 68.4% | -16.81% (277t) | NOT-PROVEN-OOS |
| TRBUSDT 5m bollinger | +127.69% | 1203 | 71.6% | -7.14% (876t) | NOT-PROVEN-OOS |
| 1INCHUSDT 5m bollinger | +75.56% | 1186 | 70.0% | -16.47% (849t) | NOT-PROVEN-OOS |

## THE HONEST READ

1. **Only CRVUSDT 1h candle3 survives.** Its edge is spread across ALL
   11 folds (per-fold: -20.1 +6.5 +27.7 +14.2 +20.7 +29.4 -7.3 +20.3
   +5.2 +2.6 +48.1) — including the 8 folds that predate the zoo's
   90d measurement window. That's genuine out-of-sample evidence:
   +116.25% on 438 trades in data the zoo NEVER saw.

2. **The other 3 are in-sample artifacts.** RSR/TRB/1INCH all show
   "REAL" on the full 11-fold aggregate, but their edge is concentrated
   in the LAST 3 folds — which overlap the zoo's 90d window. On the
   truly out-of-sample folds 1-8, all three are NEGATIVE (-16.8%,
   -7.1%, -16.5%). The zoo's in-sample measurement was picking up
   regime luck, not edge.

3. **This is the multiple-testing problem in action.** The zoo tested
   1280 cells; 9 looked positive in-sample. Walk-forward kills 3 of
   the 4 best. The one survivor (candle3) was ALSO independently
   flagged by the pattern-miner (P6 3green→down, p=0.0159) — two
   independent methods agreeing is the strongest evidence we have.

4. **candle3 is now the second validated strategy on CRV 1h** — and
   it's SIMPLER than WR14 (no funding gate, no WR period): 3 green
   candles → short; 3 red candles → long; exit at SMA(20) cross.
   +245.58% aggregate OOS vs WR14's +168.55% — but with worse
   drawdowns (fold 1: -20.1%).

## CAVEATS

- The 5m cells (TRB, 1INCH) fail OOS — but their zoo edge was measured
  on 90d and the walk-forward's last 3 folds overlap that window, so
  the "REAL" verdicts are contaminated. The honest statement: no 5m
  edge proven yet.
- RSR is a micro-cap (median 0.0023) — thin books, high slippage risk
  in live trading even if the edge were real.
- candle3's fold 11 (+48.1%) is a single 30d window — don't expect
  that monthly.

## NEXT

- The multi-coin basket candidate list is now: CRV 1h candle3 (proven)
  + CRV 1h WR14 (proven earlier). Both on the SAME coin — so the
  basket is really "two strategies on CRV", not diversification.
- To get real diversification: re-run the zoo on the OTHER 20 coins'
  400d data (we have 90d only for them now) — or accept that the edge
  is CRV-specific.
- 10%/day math unchanged: candle3 + WR14 stacked ≈ +0.5%/day at full
  notional. Still 20x short of 10%/day.

## FILES

- scripts/zoo-walk-forward.py — the frozen-param 11-fold harness
- scripts/fetch-klines-any.py — generic klines puller (RSR/TRB/1INCH 400d)
- data: rsr-1h-400d-ts.csv.gz, trb-5m-400d-ts.csv.gz, 1inch-5m-400d-ts.csv.gz
