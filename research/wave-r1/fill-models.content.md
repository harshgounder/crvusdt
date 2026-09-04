# When Same-Bar Crypto Fills Turn Alpha Into Lookahead

## Executive Summary

- **Causal Baseline**: If Williams %R uses bar N's final close, an order created from that value cannot also execute at the already-completed bar N close. VectorBT explicitly says to shift close-derived signals one tick and use a later price; Backtrader calls same-bar close matching "cheating" [21][16] -> Treat next-bar open, or the first executable quote after signal computation and latency, as the baseline.
- **CRV Failure**: The move from **+5.3% to -14.6%** is a **19.9 percentage-point** deterioration and a sign reversal -> Reject the Williams %R CRVUSDT result as deployable alpha unless event-level execution modeling rescues it. Do not annualize the 19.9 points because the supplied result is trade-weighted and its elapsed period is unspecified.
- **No Universal Annualized Premium**: The published evidence located does not establish a typical annualized return added by same-close fills on 1h crypto bars. One hourly crypto study enters at the start of a later hour and exits at its end; it does not run the requested same-close versus next-open paired test [38] -> Report the strategy-specific implementation shortfall, not an invented industry average.
- **Engine Split**: Backtrader and vn.py naturally defer new bar-callback orders; Freqtrade uses open-price assumptions; VectorBT can transact on the current row but warns users to shift; LEAN's crypto default is an immediate last-price fill; Nautilus can settle at the just-finished close under zero latency [24][22][26][18] -> An engine default is not proof of causality. Validate the event sequence explicitly.
- **MOC Exception**: A true closing-auction fill is defensible only when the order is accepted before the auction. NYSE's ordinary MOC/LOC cutoff is **3:50 p.m.** for a **4:00 p.m.** close [35] -> A signal requiring the final auction price cannot retroactively submit into that same auction.
- **Maker Reality**: Post-only guarantees maker status, not execution. Coinbase uses price-display-time priority, so queue position and incoming taker flow determine whether a resting order fills [40] -> Do not convert a candle touch into a fill without queue and trade-through evidence.
- **Adverse Selection**: In a 12-coin Bitfinex study, adverse-selection costs averaged about **10% of effective spread**, with estimated shares of **7% to 13%** across assets [28] -> Apply both fill-probability and post-fill markout penalties to maker simulations.
- **Research Disposition**: Strategies that retain positive out-of-sample expectancy after causal timing, fees, spread, slippage, and conservative intrabar fills remain candidates. Strategies profitable only at an impossible same close are failed hypotheses -> Keep candle3, rsi_fade, and zscore in validation; quarantine or reject Williams %R.

## Six engines reveal three very different timing conventions

The industry does not have one universal bar-fill convention. It does, however, have a common causal principle: an order may use only information available before its simulated arrival. The table separates software behavior from the model you should use in production research.

| Engine | Default or documented bar behavior | Same-close position | Slippage, volume, or intrabar caveat | Practical classification |
|---|---|---|---|---|
| **Freqtrade** | Entries use the candle open unless custom pricing is supplied. Exit signals execute at the consecutive candle's open. A requested price inside the candle high-low range is assumed filled with no slippage [22]. | It does not make a close-derived signal causally executable at that same close. | The documentation says intrabar assumptions are necessarily biased and supports a lower detail timeframe, such as evaluating a 1h strategy with 5m candles [22]. | **Next-open style baseline**, with optimistic touch fills unless detail data and costs are added. |
| **NautilusTrader** | The default synthetic path is `Open -> High -> Low -> Close`. The complete OHLC sweep occurs before `on_bar(N)` [18]. | With no latency, an order submitted in `on_bar(N)` can settle against the book left at bar N's close. With bar-only data, a delayed command reaching the next timestamp settles after the next bar sweep and can see its close, not its open [18]. | The path is synthetic. For precise gap and path behavior, its documentation recommends quote, trade, or order-book data [15]. | **Same-close capable under an explicit zero-latency convention**, not automatically realistic. |
| **Backtrader** | A Market order executes at the first tick of the next bar, normally its open. A Close order uses the session close [16]. | `coc=False` by default. Enabling cheat-on-close matches a Market order at the close of its issue bar, which the documentation explicitly calls cheating because the bar has already closed [16]. | Default slippage is zero, and with no custom filler an order completes in one shot [16]. | **Clear next-open causal baseline**. |
| **VectorBT** | `Portfolio.from_signals` takes close data, and its order price defaults to the current order price. Same-row vectorized execution is therefore possible [21]. | The documentation explicitly instructs users to shift close-derived signals one tick and use a price after the signal [21]. | A bar is a black box; intrabar ordering is not observable [21]. | **Same-row capable, but next-row required for close-derived signals**. |
| **QuantConnect LEAN** | The default brokerage model assigns `ImmediateFillModel` to crypto and crypto futures [26]. Market orders fill at the current or last traded price; an order resting before a bar can use the bar open, while an order placed during the bar uses the current price [41]. | A close-derived order can receive the current price under immediate simulation. That is a model choice, not evidence that a live order could capture the past closing print. | Built-in backtest models generally assume complete fills; custom models are required for partial fills. LEAN also warns about stale-price fills [13]. The default brokerage slippage model is null [26]. | **Immediate current-price default**, requiring a custom latency, spread, and liquidity model for realism. |
| **vn.py** | In bar mode, limit and stop crossing occur before `strategy.on_bar`. Orders submitted in that callback cannot participate until the next bar [24]. Long limits fill at `min(limit, next open)` after the next bar trades through; short limits use `max(limit, next open)`. Stop prices use the adverse max/min of stop and open [24]. | The event order prevents a newly created callback order from using the completed bar's range. | OHLC crossing still cannot establish the actual intrabar path or queue position. | **Next-bar causal baseline** for CTA limit and stop orders. |

The important split is not "professional versus retail." Production-capable engines expose different simulation primitives. Backtrader and vn.py enforce a conservative event order; VectorBT warns the user to shift; Nautilus and LEAN permit immediate settlement because they support broader event-driven use cases. Your research layer must impose causality even when the engine permits a more optimistic fill.

## The measured 1h cost has no valid industry constant

### What can be measured exactly in your test

Your paired result gives one exact quantity:

`observed implementation gap = 5.3% - (-14.6%) = 19.9 percentage points`

That is the cost of changing all affected simulation semantics in this particular walk-forward result. It is not yet a pure latency estimate. A switch from same-close to next-open can simultaneously change entry price, exit price, trade eligibility, capital occupancy, stop/target eligibility, and which side of a discontinuity receives the trade. If the engine previously allowed the signal bar's high or low to trigger an exit after a close entry, the original test also used a price path that is temporally impossible.

Nor is **19.9 points** annualizable from the information supplied. For a cumulative, time-weighted return over `Y` years, the annualized difference would be:

`Delta_ann = (1 + R_same)^(1/Y) - (1 + R_next)^(1/Y)`

But a trade-weighted statistic is not necessarily a compounded portfolio return, and `Y` is unknown. Calling the result "19.9% per year" would therefore be incorrect.

### What published work does and does not establish

| Evidence | Exact result | Relevance | Missing piece |
|---|---|---|---|
| Hourly crypto predictability study | It constructs 24 hourly returns per day from 5m prices [38]. Its selected timing strategies report average returns from **-0.02% to 0.09%** and Sharpe ratios from **-0.01 to 0.06** across seven hour pairs [38]. | Confirms that hourly crypto effects can be small and highly timing-specific. | It enters at the start of a later hour and exits at its end; it does not compare same-close with next-open, and the cited strategy section does not state a transaction-cost deduction [38]. |
| Backtester documentation | VectorBT requires later prices for close-derived signals; Backtrader rejects the same-close causal premise [21][19]. | Establishes the realism standard. | Documentation does not report annualized alpha inflation. |
| Your controlled walk-forward | **19.9 percentage-point** sign-changing gap for Williams %R; **10% to 25%** edge erosion for three survivors. | Directly relevant to your strategy, symbol, data, and code. | Duration, turnover, trade count, entry/exit decomposition, spread, fees, and whether next-open means the boundary open or a full extra bar are unspecified. |

Accordingly, there is **no defensible "typical X% annualized" answer** in the evidence. The number is strategy-dependent because it is the covariance between position changes and the return over the unavailable execution interval, plus changed trading costs and fill eligibility. The correct benchmark is a paired test on identical signals with only the execution clock changed.

A crucial diagnostic is that close N to open N+1 on a continuously traded market is a boundary transition, not inherently a one-hour wait. Binance-style klines are separately identified by open time and contain both open and close timestamps and prices [36]. If your recorded `open[N+1]` is usually close to `close[N]` but P&L still changes by 19.9 points, inspect order sequencing, stop/target use, bar indexing, and trade pairing before interpreting the difference as market latency.

## Same-close is defensible only when the order existed before the print

A fill at bar N close is defensible in four narrowly defined cases:

1. **A prior-information MOC order.** The signal is known before the venue cutoff, the order is accepted into a real closing auction, and the simulator uses the actual auction print. LEAN, for example, supports official US equity opening and closing auction prices [13]. The signal cannot depend on that final print unless its decision was made without knowing the print.
2. **A resting order.** A limit order was already live before the final transaction and event-level data show that it received an execution at the closing price. Queue priority and available contra volume must support the fill.
3. **A pre-close timed rule.** The strategy intentionally samples information before the close, submits before the boundary, and models the uncertainty between sampled and final prices. This is not the same strategy as one computed on the final close.
4. **A synthetic-price instrument with a binding venue mechanism.** The contract or venue must explicitly define a fixing or auction accessible to pre-submitted orders. A data vendor's 1h candle label is not such a mechanism.

NYSE illustrates the causal ordering. Ordinary MOC and LOC orders can be entered, modified, or canceled only until **3:50 p.m.**; after that, only qualifying offsetting orders are accepted before the **4:00 p.m.** close [35]. A trader may target the closing price because the order precedes price formation. A rule that first learns the final close and then claims that same price reverses the event order.

For CRVUSDT 1h, the normal interpretation is different. The candle close is an aggregation boundary in a continuously operating electronic market, not a dedicated hourly auction. The final trade establishes the close; only after receiving and computing on that trade can your retail loop submit. Its earliest causal fill is the first executable market state after computation, network transit, exchange acknowledgement, and matching latency.

| Scenario | Same-close valid? | Correct simulated price |
|---|---:|---|
| Indicator uses final close; market order sent afterward | **No** | First ask for a buy or bid for a sell after arrival, plus slippage and fees |
| Indicator uses final close; post-only order sent afterward | **No immediate fill** | Fill only after acceptance and subsequent queue depletion |
| Signal known before an equity MOC cutoff | **Potentially** | Actual auction print, subject to auction eligibility and fees |
| Limit order rested before close and event replay confirms execution | **Yes** | Recorded execution price and quantity |
| Signal uses bar N-1, order scheduled for bar N close | **Potentially** | Venue-supported close mechanism or executable quote at the schedule time |
| OHLC low touches a newly posted buy limit | **Not established** | Require trade-through or queue model; a touch alone is insufficient |

This is an information-time test, not an argument that closing prices are inherently unusable.

## Post-only after the close creates a fill-selection trade-off

Post-only solves one problem: it prevents an immediately marketable order from paying taker economics. It does not solve timing or selection. Coinbase's rules state that a post-only limit is posted only when eligible to be a maker and that maker orders remain until canceled, expired, or filled by one or more taker orders [40]. Matching follows price-display-time priority, with earlier orders at the best price matched first [40].

For a retail order posted after a 1h close, three outcomes dominate:

- Price moves away and the order never fills. The backtest must record a missed trade and opportunity cost.
- Price trades into the order after consuming queue ahead. The order may fill, but often precisely when aggressive flow is moving against the quote.
- The proposed price would cross the book. Post-only prevents taker execution, so the order is rejected, canceled, or handled according to venue rules. It cannot be counted as an immediate close fill.

### What the canonical models contribute

| Framework | Core mechanism | Useful output | What it cannot recover from 1h OHLC |
|---|---|---|---|
| **Avellaneda-Stoikov** | Market-order arrivals decline with quote distance; the common specification is `lambda(delta) = A exp(-k delta)`. Inventory shifts the reservation price and optimal spread [31]. | Quote-distance fill intensity and inventory-aware pricing. For constant intensity, a simple horizon probability is `1 - exp(-lambda T)`. | Actual queue priority, clustered flow, latency, hidden liquidity, and asset-specific `A` and `k` without calibration. |
| **Glosten-Milgrom** | A dealer can lose to better-informed traders and must recover those losses from liquidity traders through the spread [44]. | The economic explanation for post-fill adverse markout. | A specific order's fill probability or queue depletion time. |
| **Cartea-Donnelly-Jaimungal** | Combines order-book signals with dynamic trading and market-making decisions; the referenced study is "Enhancing trading strategies with order book signals" [45]. | A framework for conditioning quotes and inventory decisions on order-flow information. | A plug-in universal fill rate for CRVUSDT. |
| **State-dependent queue models** | Fill occurs when queue-depletion time beats adverse-price and competing-order clocks. Required states include queue size, queue position, spread, distance, arrivals, and cancellations [30]. | Conditional probability of fill before a horizon or adverse move. | Those states are absent from OHLCV. |

One recent state-dependent model produces illustrative best-bid probabilities of **3.0% to 5.5%** for one configuration, **1.5% to 2.2%** for a two-tick spread configuration, and **0.75% to 1.21%** one tick deeper [30]. These are model examples, not estimates for CRVUSDT, Binance, or a one-hour retail order. Quoting them as your expected fill rate would be false precision.

A realistic CRV fill probability is therefore **not identifiable from 1h candles**. Estimate it from event data as:

`P_fill(T) = P[cumulative eligible contra flow and cancellations ahead >= queue_ahead + order_size before T and before cancellation]`

Then evaluate maker expectancy with both non-fill and selection:

`EV = P_fill x (forecast edge + rebate - adverse markout - fees) - (1 - P_fill) x opportunity cost`

The markout should be measured at multiple horizons after each simulated fill, such as 1s, 10s, 1m, and the strategy's holding horizon. The cited Bitfinex evidence is a warning against assuming the spread is free alpha: adverse selection was statistically significant for all 12 sampled cryptocurrencies and averaged about **10% of effective spread** [28].

## CRVUSDT is a failure case until the event sequence is isolated

Williams %R(14) is computed from the current high-low-close window. If the trigger depends on bar N's final close, a fill at that exact historical close after evaluating the trigger reverses causality. The **+5.3% to -14.6%** change is therefore not ordinary 10% to 25% degradation. It is a regime change from apparent profit to material loss.

Before permanently attributing all **19.9 points** to lookahead, run the following decomposition on the frozen OOS trades:

| Test | Hold fixed | Change | Diagnostic interpretation |
|---|---|---|---|
| Boundary-price test | Signal timestamps, exits, trade set | Entry `close[N]` vs `open[N+1]` only | Measures the actual close-open price gap |
| Entry-delay test | Exit rules and costs | Earliest quote/trade after close plus measured latency | Measures causal entry implementation shortfall |
| Exit-delay test | Entries | Shift only close-derived exits | Identifies whether the result is exit-driven |
| Intrabar-path test | Signals and next-open entry | Replace 1h stop/target logic with 5m, 1m, trade, or tick replay | Detects impossible use of pre-entry highs and lows |
| Maker test | Signals and holding rules | Post-only acknowledgement, queue-ahead, partial fill, expiry, markout | Tests a genuinely different maker strategy |
| Cost stress | Causal fills | Actual fees and spread, then adverse slippage stress | Measures remaining economic margin |

For lower-timeframe reconstruction, Freqtrade's documented pattern is directly applicable: retain the 1h strategy signal but evaluate active candles using a smaller detail timeframe [22]. With order-book data, reconstruct the local book by buffering diff events, taking a REST snapshot, aligning update IDs, and restarting on a sequence break; Binance documents that workflow and states that updates contain absolute price-level quantities [46].

The survivors deserve a different disposition. A **10% to 25%** erosion is meaningful, but a strategy that remains positive after causal timing may have genuine persistence. Re-run candle3, rsi_fade, and zscore with identical OOS folds, costs, and trade eligibility. Report both the percentage erosion in expectancy and the absolute net expectancy per trade; percentage erosion alone can make a tiny, unusable residual look robust.

## Synthesis: engine convenience, market causality, and strategy identity

Three distinctions resolve the apparent contradictions across engines.

First, **simulation capability is not a realism endorsement**. Nautilus and LEAN can settle immediately because their event engines must support many data and strategy configurations. Backtrader and vn.py choose an event sequence that more naturally defers callback-created orders. VectorBT exposes array-level speed but places the signal shift responsibility on the researcher. These are different mechanisms with the same ultimate requirement: information time must precede order arrival, which must precede execution.

Second, **next-open is not the only realistic alternative**. A taker strategy should use the first bid or ask after order arrival. A maker strategy should use order acknowledgement, price-time priority, queue depletion, partial fills, cancellation, and adverse markouts. A true MOC strategy should use auction rules and prints. These are separate strategy identities with different economics, not interchangeable sensitivity settings.

Third, **the observed P&L gap is not automatically latency alpha**. On a continuously traded 1h market, next-bar open is adjacent to the prior close in event time. A large performance reversal may reflect a genuinely fleeting edge, but it may also reveal a bar-index shift, changed exits, impossible same-bar stops, or different trade selection. Only the frozen-signal decomposition can identify the mechanism.

| Dimension | Taker after close | Post-only maker after close | Pre-submitted MOC |
|---|---|---|---|
| Information set | Final bar known | Final bar known | Only pre-cutoff information known |
| Earliest execution | First market state after latency | Later queue depletion | Auction match |
| Main cost | Spread, slippage, fees | Non-fill, adverse selection, queue loss | Auction impact and imbalance |
| Required data | Quotes/trades | L2 events, trades, acknowledgements | Auction messages and official print |
| Appropriate baseline | Next event or next open | Conservative event-level fill model | Actual auction simulation |
| Applicability to CRVUSDT 1h close signal | **Yes** | **Testable as a new strategy** | **Normally no hourly auction mechanism** |

The holistic conclusion is that Williams %R did not merely suffer ordinary execution erosion. Under the supplied test it failed the causal baseline, while the three survivors retained at least part of their edge. Maker modeling is worth pursuing only if passive execution is an intended live behavior and event data are available; it must not be used to rationalize an impossible historical close fill.

## VERDICT

### Decision rule

Apply this rule to every order in the engine:

1. Set `t_info` to the timestamp when the last input needed by the signal becomes available.
2. Set `t_arrival = t_info + compute latency + network latency + venue latency`.
3. Reject any simulated fill with `t_fill < t_arrival`.
4. For a marketable order, fill from the first executable opposite quote at or after `t_arrival`, including spread, depth, fees, and slippage.
5. For post-only, require exchange acceptance and subsequent queue depletion before the order's expiry. Count non-fills, partial fills, and adverse markouts.
6. If only OHLC data exist, use next-bar open as the conservative baseline and lower-timeframe replay for bars containing entries or exits. Do not let an order use a high or low that occurred before its entry.
7. Promote a strategy only if net OOS expectancy remains positive under the causal baseline and under a documented adverse stress. A maker version must pass as a separately specified strategy.

### Disposition and confidence

| Finding | Disposition | Confidence |
|---|---|---:|
| Same-close fill after computing on that exact close | Classify as lookahead and invalidate that run. | **Very high** |
| Williams %R(14), CRVUSDT 1h | **Reject/quarantine**. Reconsider only if lower-timeframe taker replay or a separately modeled maker strategy is positive after costs. | **High** |
| candle3, rsi_fade, zscore | **Continue validation** because they survive causal timing, but require absolute expectancy, cost, and fill stress tests. | **Medium** |
| Typical annualized same-close uplift | **Do not quote one**. No defensible general number is established by the located published evidence. | **Medium-high** on the conclusion; **medium** on literature completeness |
| Post-only CRV fill probability from 1h OHLC | **Not identifiable**. Estimate from venue-specific L2 and trade events. | **Very high** |
| Maker execution as a rescue | Accept only as a new, pre-specified execution hypothesis with queue and adverse-selection modeling. | **High** |

**Bottom line:** use next-bar open only as the minimum causal correction, not as the final microstructure model. The Williams %R sign flip is strong evidence that its reported alpha was execution-dependent and is not presently deployable. The surviving strategies are the rational focus of further research.

## References

1. *GitHub - vnpy/vnpy_ctabacktester: VeighNa框架的CTA回测模块 · GitHub*. https://github.com/vnpy/vnpy_ctabacktester
2. *How to use a percentage-based sizer for simple signal-based portfolios? · Issue #89 · polakowo/vectorbt · GitHub*. https://github.com/polakowo/vectorbt/issues/89
3. *Lookahead analysis¶*. https://docs.freqtrade.io/en/2024.1/lookahead-analysis
4. *vnpy_ctastrategy/vnpy_ctastrategy/engine.py at main · vnpy/vnpy_ctastrategy · GitHub*. https://github.com/vnpy/vnpy_ctastrategy/blob/main/vnpy_ctastrategy/engine.py
5. *Lean: QuantConnect.Orders.OrderEvent Class Reference*. https://www.lean.io/docs/v2/lean-engine/class-reference/classQuantConnect_1_1Orders_1_1OrderEvent.html
6. *signals - VectorBT*. https://vectorbt.dev/api/signals
7. *Backtesting | NautilusTrader*. https://nautilustrader.io/docs/latest/concepts/backtesting
8. *Timers - Backtrader*. https://www.backtrader.com/blog/posts/2017-05-03-timers/timers
9. *vnpy/README_ENG.md at master · vnpy/vnpy · GitHub*. https://github.com/vnpy/vnpy/blob/master/README_ENG.md
10. *Lookahead analysis - Freqtrade*. https://www.freqtrade.io/en/2023.6/lookahead-analysis
11. *vnpy/docs/cta_backtester.md at master · hcucu/vnpy · GitHub*. https://github.com/hcucu/vnpy/blob/master/docs/cta_backtester.md
12. *Lean: QuantConnect.Orders.Fills.ImmediateFillModel Class Reference*. https://www.lean.io/docs/v2/lean-engine/class-reference/classQuantConnect_1_1Orders_1_1Fills_1_1ImmediateFillModel.html
13. *Key Concepts - QuantConnect.com*. https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/trade-fills/key-concepts
14. *Broker - Cheat-On-Open - Backtrader*. https://www.backtrader.com/docu/cerebro/cheat-on-open/cheat-on-open
15. *Fill Prices and Matching | NautilusTrader*. https://nautilustrader.io/docs/latest/concepts/backtesting/fill-prices-and-matching
16. *Broker - Backtrader*. https://www.backtrader.com/docu/broker
17. *Classquantconnect 1 1Orders 1 1Fills 1 1Equityfillmodel*. https://www.lean.io/docs/v2/lean-engine/class-reference/classQuantConnect_1_1Orders_1_1Fills_1_1EquityFillModel.html
18. *Bar-Based Execution | NautilusTrader*. https://nautilustrader.io/docs/latest/concepts/backtesting/bar-execution
19. *Orders - Creation/Execution - Backtrader*. https://www.backtrader.com/docu/order-creation-execution/order-creation-execution
20. *Lookahead analysis - Freqtrade*. https://www.freqtrade.io/en/stable/lookahead-analysis
21. *base - VectorBT*. https://vectorbt.dev/api/portfolio/base/
22. *Backtesting - Freqtrade*. https://www.freqtrade.io/en/stable/backtesting
23. *Backtesting¶*. https://docs.freqtrade.io/en/2026.3/backtesting
24. *vnpy_ctastrategy/vnpy_ctastrategy/backtesting.py at main · vnpy/vnpy_ctastrategy · GitHub*. https://github.com/vnpy/vnpy_ctastrategy/blob/main/vnpy_ctastrategy/backtesting.py
25. *Lean/Common/Orders/Fills/ImmediateFillModel.cs at master · QuantConnect/Lean · GitHub*. https://github.com/QuantConnect/Lean/blob/master/Common/Orders/Fills/ImmediateFillModel.cs
26. *Lean/Common/Brokerages/DefaultBrokerageModel.cs at master · QuantConnect/Lean · GitHub*. https://github.com/QuantConnect/Lean/blob/master/Common/Brokerages/DefaultBrokerageModel.cs
27. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book*. https://arxiv.org/abs/1512.03492
28. *Adverse selection in cryptocurrency markets - Tiniç - 2023 - Journal of Financial Research - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/10.1111/jfir.12317
29. *Market Simulation under Adverse Selection*. https://arxiv.org/pdf/2409.12721
30. *Fill Probabilities in a Limit Order Book with State-Dependent Stochastic Order Flows*. https://arxiv.org/pdf/2403.02572
31. *LimitOrderBook.dvi*. https://qiniu-images.datayes.com/uqer/7High%20Frequency%20Trading%20in%20a%20Limit%20Order%20Book.pdf
32. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book*. https://arxiv.org/pdf/1512.03492
33. *The price impact of order book events*. http://ar5iv.labs.arxiv.org/html/1011.6402
34. *Trading hours and market closures (US Derivatives) | Coinbase Help*. https://help.coinbase.com/coinbase/derivatives/us-derivatives-hours
35. *NYSE opening and closing auctions*. https://www.nyse.com/publicdocs/nyse/markets/nyse/NYSE_Opening_and_Closing_Auctions_Fact_Sheet.pdf
36. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
37. *Seasonality, Trend-following, and Mean reversion in Bitcoin by Matus Padysak, Radovan Vojtko :: SSRN*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=4081000
38. *Intraday return predictability in the cryptocurrency markets: momentum, reversal, or both*. https://www.cuats.co.uk/wp-content/uploads/2026/02/ssrn-4080253.pdf
39. *Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1057521921002349
40. *Coinbase Markets Trading Rules*. http://coinbase.com/legal/trading_rules
41. *Lean/Common/Orders/Fills/FillModel.cs at master · QuantConnect/Lean · GitHub*. https://github.com/QuantConnect/Lean/blob/master/Common/Orders/Fills/FillModel.cs
42. *Bid, ask and transaction prices in a specialist market with heterogeneously informed traders - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/0304405X85900443
43. *Freqtrade Basics - Freqtrade*. https://www.freqtrade.io/en/stable/bot-basics
44. *kellogg.northwestern.edu*. https://www.kellogg.northwestern.edu/research/math/papers/570.pdf
45. *Enhancing trading strategies with order book signals*. https://ideas.repec.org/a/taf/apmtfi/v25y2018i1p1-35.html
46. *http://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/How-to-manage-a-local-order-book-correctly*. http://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/How-to-manage-a-local-order-book-correctly
