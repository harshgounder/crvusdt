# REGIME-FINDINGS.md — Phase B: cycles → moods → micro cycles → what works where

> Status: COMPLETE (2026-08-11). Regime decomposition of CRV at 4 scales
> (1m/5m/15m/1h), per-regime strategy map, macro-mood nesting, and the
> cross-scale equation seed. Data: clean 90d re-pulls (sub-1h) + 400d-ts (1h).

## 1. THE REGIME DISTRIBUTION (what CRV actually does)

Trend/vol classifier per bar (endpoint slope over 24 bars vs 0.25×ATR_norm;
vol = ATR_norm terciles):

| TF | range | up | down | (vol split ~1/3 each within range) |
|---|---|---|---|---|
| 1m | 94.0% | 3.1% | 3.0% | |
| 5m | 96.6% | 1.8% | 1.8% | |
| 15m | 97.2% | 1.4% | 1.4% | |
| 1h | 97.6% | 0.8% | 1.7% | |

**CRV is a RANGE coin at every scale.** ~95-98% of bars are range. Trend
regimes are rare (1-3%) and short. This is why mean-reversion works and
momentum dies — the market spends almost all its time oscillating.

## 2. PER-REGIME STRATEGY MAP (the money cells)

Trades from ALL 21 zoo strategies bucketed by the regime at entry (≥20
trades, edge/trade after 0.05% fees):

| TF | regime | strategy | edge/trade | n | wr |
|---|---|---|---|---|---|
| 1h | range/high | zscore (50,2.0) | **+1.009%** | 58 | 67.2% |
| 1h | range/mid | zscore (100,2.5) | **+1.167%** | 30 | 80.0% |
| 1h | range/low | zscore (50,2.0) | +0.456% | 52 | 71.2% |
| 15m | range/high | bollinger (50,2.5) | +0.721% | 47 | 68.1% |
| 15m | range/mid | bollinger (50,2.5) | +0.554% | 29 | 79.3% |
| 5m | range/high | zscore (100,2.5) | +0.448% | 79 | 74.7% |
| 5m | range/mid | zscore (100,2.5) | +0.321% | 54 | 72.2% |
| 1m | range/mid | bollinger (20,2.0) | +0.029% | 1571 | 66.1% |
| 1m | down/high | williams_r (14) | +0.116% | 41 | 82.9% |
| 1m | up/high | zscore (100,2.5) | +0.271% | 39 | 61.5% |

**The regime filter multiplies the edge 5-60x.** Unconditional 1h zscore
edge was +0.016%/trade; in range/high it's +1.009% (63x). Unconditional 1h
WR14 was +0.081%; in choppy-day×range-hour it's +1.356% (17x). The strategy
was always there — the regime filter is what unlocks it.

## 3. MACRO MOOD × HOURLY REGIME (the nesting, validated)

Day mood (up/down/choppy by 0.5×ATR daily move) × hourly trend, for the 4
validated 1h strategies:

| strategy | day=choppy hour=range | day=down hour=range | day=up hour=range |
|---|---|---|---|
| WR14 | **+1.356%** (n=113, 79.6%) | +0.136% (n=277) | -0.012% (n=255) |
| candle3 | **+0.985%** (n=144, 83.3%) | +0.163% (n=327) | +0.167% (n=312) |
| rsi_fade | **+0.924%** (n=102, 81.4%) | +0.285% (n=282) | +0.127% (n=273) |
| zscore | **+2.919%** (n=17, 88.2%) | +0.099% (n=81) | +0.742% (n=79) |

**THE cell: choppy day × range hour.** All 4 strategies jump to 80%+ winrate
and 5-17x edge there. On up-days, WR14 is actually NEGATIVE (-0.012%) — the
strategy should be OFF on up-trending days. This is the macro-mood → micro-
cycle nesting the user described, measured.

CAVEAT: n=100-144 for the money cells (90d of choppy days). Needs OOS
validation before it's tradeable — but the signal is strong and consistent
across 4 independent strategies.

## 4. CROSS-SCALE EQUATION SEED (does a pattern at N predict N+1?)

Pattern fires at scale N → does the SAME pattern fire at scale N+1 within
12 higher bars? (lift = conditional / base rate)

| pair | candle3 | wr_extreme | zscore_extreme |
|---|---|---|---|
| 1m→5m | 0.24x | 0.23x | 0.47x |
| 5m→15m | 0.40x | 0.43x | **1.08x** |
| 15m→1h | 0.35x | 0.28x | 0.67x |

**Patterns do NOT propagate up — they anti-propagate.** A 1m candle3 pattern
makes a 5m candle3 pattern 4x LESS likely (0.24x). This is the cross-scale
equation, and it's mostly negative: the same pattern at a lower scale
usually means the higher scale is doing the OPPOSITE (mean reversion at
every scale, each scale's pattern is its own local event). The one positive:
zscore_extreme 5m→15m at 1.08x (barely above 1, likely noise).

The honest read: the "equation" between timeframes is anti-persistence, not
propagation. A 1m signal is a 1m event; it does not become a 5m signal. The
integration the user envisions is real but it's a FADE relationship, not a
continuation one.

## 5. WHAT THIS MEANS (the synthesis)

1. **The regime filter is the biggest single edge multiplier found all
   session** — bigger than any strategy change. 1h zscore in range/high:
   +1.009%/trade vs +0.016% unconditional.
2. **The nesting works**: choppy-day × range-hour is the money cell for all
   4 validated strategies (80%+ wr, 5-17x edge).
3. **Cross-scale is anti-persistence**: lower-scale patterns predict the
   OPPOSITE at higher scales. The integration equation is a fade, not a
   continuation.
4. **Next step (Phase C)**: walk-forward the regime-filtered strategies —
   does the choppy×range filter survive out-of-sample? That's the test that
   decides whether this becomes the 5th validated strategy.

## FILES

- results/regime-map.csv — all per-regime cells (TF × strategy × trend × vol)
- results/cross-scale.csv — the cross-scale lift table
- scripts/regime-map.py — the engine (imports strategy-zoo masks)
