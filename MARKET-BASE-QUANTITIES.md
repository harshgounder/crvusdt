# MARKET-BASE-QUANTITIES.md — the SI units of a market

> Status: FRAMEWORK (2026-08-11). User's idea: physics has basic physical
> quantities (meter, kilogram, second, ampere...); everything else is
> derived. Markets need the same: a small set of IRREDUCIBLE base quantities
> from which every indicator, every sentiment, every pattern is DERIVED.
> The 2D candle is a projection of this space — it throws away most of the
> state.

## THE PROBLEM WITH THE CANDLE

A candle is 4 numbers (O, H, L, C) on 2 axes (price, time). But a market
state has many more irreducible elements. The candle is a PROJECTION of a
higher-dimensional state onto (price, time) — like a shadow. The
candle-vectors work measured the loss: 80% of the intra-bar PATH is lost.
But the path is only part of it — the candle also throws away amount,
capital, agents, and belief entirely.

## THE BASE QUANTITIES (the market's SI units)

| # | Base quantity | Symbol | What it is | Observable? |
|---|---|---|---|---|
| 1 | TIME | t | the parameter everything happens in | ✅ |
| 2 | PRICE | P | the exchange rate (asset ↔ quote) — the coordinate | ✅ |
| 3 | AMOUNT | Q | units of the asset — the matter being exchanged | ✅ (volume = dQ/dt) |
| 4 | CAPITAL | C | units of quote currency — the medium of exchange | 🔒 partial (taker buy/sell) |
| 5 | AGENTS | A | the population of traders — the particles | 🔒 partial (trade count, addresses) |
| 6 | BELIEF | B | the expectation field — what agents think P should be | ❌ not directly observable |

Everything else is DERIVED from these — exactly like velocity (m/s) is
derived from meter and second.

## THE DERIVED QUANTITIES (like velocity = m/s)

| Derived | Formula | Base of |
|---|---|---|
| Return | dP/P | price velocity |
| Volatility | σ(dP/P) | price acceleration (2nd moment) |
| Volume | dQ/dt | amount flow |
| Liquidity | dQ/dP | the ORDER BOOK — amount per price (L2 IS this) |
| Fear | −∂B/∂P | belief gradient AGAINST price |
| Greed | +∂B/∂P | belief gradient WITH price |
| Funding | price of time | the carry rate — the market's STATED belief (best observable proxy for B) |
| Open interest | total open Q | amount state |
| Momentum | d³P/dt³ | higher derivative of price |
| SMA/RSI/WR/MACD... | filters on P-history | ALL indicators are higher derivatives of P — NONE are base |

## THE STRUCTURE (physics analogy, complete)

Physics has 4 layers. Markets have the same:

1. BASE QUANTITIES — t, P, Q, C, A, B (above)
2. DERIVED QUANTITIES — return, vol, volume, liquidity, fear, greed,
   funding, OI, every indicator
3. LAWS — supply/demand equilibrium, arbitrage, liquidation rules,
   funding mechanics, fee structure
4. ENVIRONMENT — the HOUSE (exchange: fees, leverage, matching engine),
   the CHAIN (settlement: consensus, finality), regulation

The house and the chain are NOT quantities — they're the container and
the laws of physics of the system. Institutions are not a dimension —
they're agents with large C (part of the A distribution).

## THE MULTIDIMENSIONAL SHAPE

The full state at time t is the vector:

    S(t) = (P, Q, C, A, B)   in 6D space (t is the parameter)

The "shape" of a bar is the trajectory of S(t) plus its flow vector
(dP, dQ, dC, dA, dB). The 2D candle is the projection of S onto (P, t) —
it keeps 2 of 6 dimensions. The candle-vectors work showed the path loss
(80%); the full-space loss is bigger: amount, capital, agents, and belief
are entirely invisible in a candle.

## WHAT WE CAN MEASURE NOW vs LATER

| Dimension | 90d backtest | Live recorder (accumulating since 2026-08-11) |
|---|---|---|
| P (price) | ✅ | ✅ |
| Q (amount) | ✅ volume | ✅ trades |
| C (capital) | ❌ | 🔒 taker buy/sell (34 snapshots so far) |
| A (agents) | ❌ | 🔒 trade count, unique aggressors |
| B (belief) | 🔒 funding (1h cadence) | 🔒 funding + OI |
| dQ/dP (liquidity) | ❌ | 🔒 L2 book (59K lines so far) |

The recorder needs ~90d of accumulation before C, A, and the L2
liquidity field become backtestable. That is the data pipeline for the
full 6D space.

## WHAT THIS MEANS FOR THE PROJECT

1. Every indicator we've tested (WR, RSI, bollinger, zscore, MACD...) is
   a DERIVED quantity — a filter on P-history. The zoo proved they carry
   edge only in specific regimes. That's consistent: derived quantities
   carry less information than base ones.

2. The feature-space finding (ALL-DOWN ret + ALL-UP vol → 53.7%) is the
   first BASE-quantity signal: it uses Q (volume) alongside P. It beat
   every price-only pattern. More base dimensions → more signal.

3. Funding is the only observable proxy for B (belief) we have at 1h
   cadence. The funding gate's weak evidence (n=2) makes sense: funding
   is a SLOW belief signal; at 5m it's sparse (3,240/25,919 bars).

4. The next frontier is the recorder data: OI (Q state), taker (C flow),
   L2 (dQ/dP field). Those are the missing base dimensions.

## NEXT

- Walk-forward the joint base-quantity signal (ALL-DOWN ret + ALL-UP vol)
- Let the recorder accumulate OI/taker/L2 (~90d) for the full 6D space
- Build the state-vector renderer: S(t) per bar as the "multidimensional
  shape" replacing the 2D candle
