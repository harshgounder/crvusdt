# RESEARCH-NOTES-T28.md : deep research for tranche 28 (3901-4000) needs-other-data entries

> Status: COMPLETE (2026-08-14). Sources: catalog part-04 definitions,
> standard order-flow literature (Easley/O'Hara VPIN, CVD, OFI),
> t21/t25 precedents.

## The 54 needs-other-data entries

Split into 3 classes:

### Class A: kline-computable proxies (swept)
- Twiggs Money Flow variants, Twiggs Volume variants, Volume
  Accumulation/Distribution variants, Tick Volume variants, Delta
  Volume variants, CVD variants/Slope/Breakdown/Trend/Regime/Rank/
  Normalized/Standardized/Log/Sqrt/Power/Root, Bid-Ask Volume
  Imbalance (proxy: OFI from klines), Order Flow Imbalance variants,
  Trade Imbalance (proxy: taker ratio), Aggressor/Passive/Maker/
  Taker Flow variants (proxy: volume x direction), VPIN variants,
  PIN variants, Adjusted PIN (proxy: VPIN), Order Flow Toxicity
  variants.
- All are computable from OHLCV + the taker-ratio series already
  fetched in data/needs-data/taker-1h.csv.

### Class B: needs L2 order-book data (documented skip)
- Large Order Detection, Iceberg Detection, TWAP Execution Metrics,
  VWAP Execution Metrics, Implementation Shortfall, Participation
  Rate, Arrival Price, Microprice, Fair Value, Order Book Imbalance,
  Order Book Depth, Order Book Slope, Market Depth Ratio.
- We do not have L2 order-book snapshots for CRV. The OFI recorder
  (crvusdt trade-tape system) is collecting trade tape, not L2. These are
  documented skips with a note: if the user wants them, the OFI
  recorder needs an L2 snapshot stream added.

### Class C: not-a-signal (1)
- Herrick Payoff Index (3900): needs futures open interest, already
  swept dead in the needs-data bucket (t11).

## The kline-computable entries

46 entries:
- Twiggs Money Flow (1): TMF = EMA of (close - low) - (high - close)
  / (high - low) x volume.
- Twiggs Volume (1): EMA of volume x direction.
- Volume Accumulation (1): cumsum of (close - low) - (high - close)
  / (high - low) x volume.
- Volume Distribution (1): cumsum of (high - close) - (close - low)
  / (high - low) x volume.
- Up/Down Volume (2): volume on up/down bars.
- Tick Volume (1): volume proxy (same as volume).
- Delta Volume (1): up volume - down volume.
- CVD (1): cumsum of delta volume.
- CVD transforms (8): acceleration, divergence, breakout, support,
  resistance, percentile, z-score.
- Order Flow Imbalance (1): OFI = (up volume - down volume) /
  (up volume + down volume).
- OFI transforms (22): MA, EMA, z-score, percentile, rank,
  normalized, standardized, log, sqrt, power, root, slope,
  acceleration, curvature, breakout, breakdown, support,
  resistance, reversion, ride, touch count, touch duration.
- VPIN (1): volume-synchronized PIN = |buy vol - sell vol| /
  (2 x total vol) over volume buckets.
- Volume-Synchronized PIN (1): same as VPIN.

## The protocol

- CVD/OFI/VPIN are the real order-flow primitives. The taker-ratio
  series (data/needs-data/taker-1h.csv) is used for the Trade
  Imbalance proxy.
- All Class A needs-other-data swept as kline-computable proxies.
- Class B documented skip (13 entries): L2 order-book data not
  available.
- No options market (t16). No news dependency.

## The expectation

Same as t21/t25: dead families, sign-flip artifacts at strict
thresholds, 0 monsters. The OFI recorder (crvusdt trade-tape
system) is the real order-flow test, and its 2-week verdict is
still pending.
