# CRVUSDT — trading research repo

Full dataset + analysis for the chosen pair (Curve DAO perp).

## Data
- klines 1m/5m/15m/1h x 400d (gzip CSV, open,high,low,close,volume,quotevol)
- funding history (500 entries)
- OI history 5m/1h/1d
- taker long/short ratio 5m/1d
- global + top-trader long/short ratios
- depth snapshot + aggTrades

## Strategy (measured)
Williams %R(14) 1h fade, exit at -50. net +71.2%/90d, wr 70.1%, 197 trades, +0.287%/trade after fees.

## Status
Factor-tree research (6 ultra8x runs) in flight — origin story, holders, influence tree, cross-holdings, math models, paywalled data.
