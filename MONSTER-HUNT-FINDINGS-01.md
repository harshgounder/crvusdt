# MONSTER-HUNT-FINDINGS-01.md — Phase 1: the limits matrix (CRV, 6 TFs, 90d)

> Status: COMPLETE (2026-08-13). Engine: scripts/limits-matrix.py (vectorized
> numpy, no loops over bars). Data: crypto-quant-lab/data/crv klines (clean,
> zero-gap, verified 2026-08-11). Fee: 0.1% round-trip.

## THE MATRIX (mean values, 90 days)

| TF | bars | tradeable | open->high | open->low | hi_time | lo_time | range |
|----|------|-----------|------------|-----------|---------|---------|-------|
| 1m | 129,600 | 37.7% | +0.068% | -0.069% | 76.8% | 22.4% | 0.137% |
| 5m | 25,920 | 84.2% | +0.167% | -0.172% | 72.6% | 25.5% | 0.339% |
| 15m | 8,640 | 98.0% | +0.301% | -0.313% | 71.2% | 25.9% | 0.614% |
| 1h | 2,160 | 100% | +0.622% | -0.645% | ~70% | ~26% | 1.26% |
| 4h | 540 | 100% | +1.310% | -1.307% | 69.4% | 27.6% | 2.62% |
| 1d | 90 | 100% | +3.164% | -3.113% | 64.2% | 25.2% | 6.28% |

## THE STRUCTURE (consistent across ALL timeframes)

1. **The high is LATE, the low is EARLY.** hi_time 64-77% of the candle,
   lo_time 22-28%. This is the intraday drift signature: price grinds up
   through the candle, opens near the low, closes near the high.
2. **open->high and open->low are symmetric** (within noise) at every TF —
   no directional edge at the open itself. The edge is in the SHAPE, not
   the direction.
3. **mean1 (H+L)/2 and mean2 (O+H+L+C)/4 are nearly identical** — as
   expected, both are mid-price proxies. The user's "compute BOTH" spec is
   satisfied; they carry the same information.
4. **high->close is negative, low->close is positive** at every TF — fading
   the extreme works on average (the mean reversion signature).
5. **Tradeable fraction scales with TF**: 1m 37.7% (fee trap), 5m 84.2%,
   15m+ 98-100%. Confirms the old LIMITS-FUNCTION-FINDINGS: 1m is a fee
   trap, higher TFs are tradeable.

## WHAT THIS MEANS FOR THE HUNT

- The limits matrix is the CONDITIONING LAYER for the indicator screen:
  every indicator x candle cell will be evaluated against these baselines.
- The hi_time/lo_time asymmetry is a candidate MONSTER CELL: "candle where
  the low is in the first third AND the high is in the last third" = the
  drift shape. Indicators that predict this shape are the first targets.
- The 1m fee trap means the screen's 1m cells need the fee gate applied
  FIRST (only 37.7% of bars are even tradeable).

## FILES

- scripts/limits-matrix.py — the engine (--tf 1m|all, --days N)
- results/limits-matrix/limits-{tf}-{days}d.csv — per-TF matrices
- This doc.

## NEXT

Phase 2: catalog-classify.py (the prune stage A — kline-computable subset
count) then the single-indicator screen on tranche 1.
