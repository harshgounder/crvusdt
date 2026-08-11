# LIMITS-FUNCTION-FINDINGS.md — the limits of the candle function, both sides

> Status: COMPLETE (2026-08-11). User's ask: define the limits — the most one
> can LOSE in a 1m candle and the most one can WIN, same for 5m (as the sum
> of 5 1m vectors), 15m, 1h.

## THE DEFINITION

Long side, entered at open:
  max loss = (open − low) / open   (price goes straight to the low)
  max win  = (high − open) / open  (price goes straight to the high)
Short side is the mirror. For an aggregated candle (5m = 5 1m vectors):
  max loss = (open_first − min(all lows)) / open_first
  max win  = (max(all highs) − open_first) / open_first
The aggregated limit is the ENVELOPE (min of lows / max of highs), NOT the
sum of the component limits.

## THE LIMITS PER TIMEFRAME (CRV, 90d; 1h = 400d)

| TF | med loss | p99 loss | max loss | med win | p99 win | max win | tradeable* |
|---|---|---|---|---|---|---|---|
| 1m | +0.05% | +0.42% | +4.16% | +0.05% | +0.42% | +2.49% | **19.8%** |
| 5m | +0.11% | +0.97% | +4.89% | +0.10% | +0.96% | +3.74% | 50.5% |
| 15m | +0.22% | +1.68% | +6.16% | +0.20% | +1.61% | +3.91% | 69.8% |
| 1h | +0.58% | +3.69% | +69.68% | +0.54% | +3.73% | +10.93% | 89.3% |

* tradeable fraction = % of candles where max win net of 0.1% round-trip
fees is still positive.

## THE FINDINGS

1. **The 1m candle is a fee trap — mathematically.** Only 19.8% of 1m
   candles have a theoretical max win that beats 0.1% round-trip fees.
   4 of 5 1m candles CANNOT be profitable even with perfect execution.
   This is the root reason every 1m strategy dies. The 5m is 50.5%,
   15m 69.8%, 1h 89.3% — the tradeable fraction rises with timeframe.

2. **The limits scale ~linearly with timeframe.** Median max loss:
   0.05% → 0.11% → 0.22% → 0.58% (1m→5m→15m→1h). Roughly 2x per
   timeframe step. The risk per candle grows with the aggregation.

3. **The aggregation limit is an ENVELOPE, not a sum.** Median
   amplification = 1.00x at every step: the 5m limit is usually just
   the worst single 1m component, not the sum of all 5. The user's
   "sum of vectors" intuition is EXACT for displacement (proven in
   CANDLE-VECTORS-FINDINGS) but the LIMITS are max/min, not sums.
   p99 amplification: 6-9x (the extreme is inside the candle, not at
   the open). The max amplification values (2.8e9x) are div-by-zero
   artifacts — when a component is a doji (loss ≈ 0), the ratio
   explodes; the med/p99 are the real numbers.

4. **The extreme is inside the candle 66-72% of the time.** The hi
   max loss exceeds the FIRST component's loss in 69.8% (5m), 66.1%
   (15m), 71.9% (1h) of candles — the low is usually NOT at the open.
   This is why "enter at open, stop at low" is a fantasy: the stop
   would be hit before the entry in most candles.

5. **The 1h tail is the killer.** Max loss +69.68% (bar 2296 = the
   2025-10-10 crash candle, cross-verified in the zoo data). One
   candle can wipe 70% of capital. The 1m/5m/15m tails are bounded
   (4-6%) but the 1h tail is unbounded in crashes.

## IMPLICATIONS

- The 1m limit function says: even PERFECT 1m execution nets positive
  on only 1 in 5 candles. The oracle bound (47.7x/90d) is the sum of
  those rare winners — it is NOT a realistic target.
- The 5m is the smallest timeframe where >50% of candles are
  theoretically tradeable — consistent with the zoo finding that 5m
  was the only sub-1h timeframe with ANY positive cells.
- The envelope-vs-sum distinction is the mathematical core of the
  user's multiscale program: displacement sums, limits envelope,
  and the path between them is the 80% information loss.

## FILES

- scripts/limits-function.py — the measurement
- results/limits-function.csv — per-TF limits (saved by the script)
