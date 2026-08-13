# MONSTER-HUNT-FINDINGS-01.md — Phase 1: the limits matrix (CRV, 6 TFs, 90d)

> Status: COMPLETE + VERIFIED (2026-08-13). Engine: scripts/limits-matrix.py
> (vectorized numpy, no loops over bars). Data: crypto-quant-lab/data/crv
> klines (clean, zero-gap, verified 2026-08-11). Fee: 0.1% round-trip.
> CORRECTION 2026-08-13: first version of this doc carried a proxy-artifact
> claim (hi_time 70-77% "high is late"). Independent verification from raw
> klines caught it: the proxy measured "close near high", not where the
> extreme is. Direct measurement from 1m constituents replaces it below.

## THE MATRIX (90 days, corrected)

| TF | bars | tradeable* | open->high | open->low | hi_time** | lo_time** | range |
|----|------|-----------|------------|-----------|---------|---------|-------|
| 1m | 129,600 | 19.8% | +0.068% | -0.069% | n/a | n/a | 0.137% |
| 5m | 25,920 | 50.5% | +0.169% | -0.171% | 31.1% | 31.5% | 0.341% |
| 15m | 8,640 | 69.8% | +0.305% | -0.308% | 39.2% | 40.4% | 0.613% |
| 1h | 2,160 | 85.0% | +0.623% | -0.642% | 44.7% | 44.7% | 1.265% |
| 4h | 540 | 93.0% | +1.301% | -1.281% | 45.4% | 47.4% | 2.582% |
| 1d | 90 | 98.9% | +3.164% | -3.113% | n/a | n/a | 6.277% |

* tradeable = long-side max win (open->high) net of 0.1% round-trip fees,
the established definition from LIMITS-FUNCTION-FINDINGS. 1m/5m/15m match
that doc exactly (19.8/50.5/69.8). 1h differs (85.0 vs 89.3) because this
run uses 90d; the old doc used 400d.

** hi_time/lo_time = DIRECT measurement: fraction of the candle where the
high/low occurs, from the argmax/argmin of the n 1m constituents. NOT a
wick-ratio proxy.

## THE STRUCTURE (corrected)

1. **The extremes are roughly CENTERED, not "high late, low early".**
   Direct measurement: 5m high at 31% of the candle, 1h at 44.7%, 4h at
   45.4%. The earlier "high late 70-77%, low early 22-26%" was a PROXY
   ARTIFACT (the proxy measured "close near high" = drift, not extreme
   position). There is a mild drift signature (high slightly after low at
   every TF, gap widens with TF: 5m +0.4pp, 1h +0.0pp, 4h +2.0pp) but it
   is NOT the monster pattern the first version claimed.

2. **open->high and open->low are symmetric** (within noise) at every TF —
   no directional edge at the open itself. The edge is in the SHAPE, not
   the direction. (This claim survived verification.)

3. **mean1 (H+L)/2 and mean2 (O+H+L+C)/4 are nearly identical** — both are
   mid-price proxies. The user's "compute BOTH" spec is satisfied; they
   carry the same information. (Survived verification.)

4. **high->close is negative, low->close is positive** at every TF — fading
   the extreme works on average (the mean reversion signature). (Survived.)

5. **Tradeable fraction scales with TF**: 1m 19.8% (fee trap), 5m 50.5%,
   15m 69.8%, 1h+ 85-99%. Confirms LIMITS-FUNCTION-FINDINGS exactly for
   the sub-1h TFs. (Survived verification; the first version's 37.7% used
   an OR-of-both-sides definition that inflated the number.)

## WHAT THIS MEANS FOR THE HUNT

- The limits matrix is the CONDITIONING LAYER for the indicator screen:
  every indicator x candle cell will be evaluated against these baselines.
- The hi_time/lo_time asymmetry is WEAK (not the monster cell the first
  version claimed). The real conditioning candidates: tradeable fraction
  (fee gate first), range/body state, and the fade-extreme signature.
- The 1m fee trap means the screen's 1m cells need the fee gate applied
  FIRST (only 19.8% of bars are even tradeable).

## VERIFICATION

- /tmp/hermes-verify-phase1.py (ad-hoc, run fresh, deleted after use):
  independent recompute from raw klines. Caught BOTH errors (proxy
  hi_time, OR-definition tradeable). Fixed engine re-run matches the
  established LIMITS-FUNCTION-FINDINGS exactly on 1m/5m/15m.

## FILES

- scripts/limits-matrix.py — the engine (--tf 1m|all, --days N)
- results/limits-matrix/limits-{tf}-{days}d.csv — per-TF matrices
- This doc.

## NEXT

Phase 2: catalog-classify.py (the prune stage A — kline-computable subset
count) then the single-indicator screen on tranche 1.
