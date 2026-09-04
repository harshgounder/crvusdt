# Can Execution Engineering Rescue CRVUSDT Mean Reversion?

## Executive Summary

- **Current Deployability**: The supplied 11-fold walk-forward falls from **+5.3%** at the signal-bar close to **-14.6%** at the next open, a **19.9 percentage-point** reversal across 381 trades -> reject the current implementation for live trading, even if the underlying mean-reversion hypothesis remains plausible.
- **Break-Even Burden**: If the reported percentages are additive across trades, recovering the loss requires about **3.83 bp per trade**, while reproducing the optimistic-close result requires **5.22 bp per trade** -> reconstruct returns from the trade ledger before treating either number as an execution target.
- **Maker-Only Reality**: A live minimum-size Binance BTC perpetual experiment filled **127,051 of 232,897** maker orders, or **54.6%**, yet passive fills had an unconditional five-second markout of about **-0.8 bp**, improving only to **-0.3 bp** after the study's unusually favorable maker rebate [3] -> a touch is not a fill, and a fill is not evidence of favorable execution.
- **Fee Recovery Is Insufficient Alone**: Binance's published regular USDS-M rates are **2 bp maker** and **5 bp taker** per leg [8]. Converting only the entry from taker to maker could recover at most **11.43 percentage points** over 381 trades under additive assumptions, leaving about **-3.17%** before adverse selection and missed fills -> maker entry is worth testing, but it is not a demonstrated rescue.
- **Queue Position Matters**: In the live crypto experiment, five-second post-fill returns ranged from **-0.058 bp** in a favorable front-queue state to **-1.157 bp** in an unfavorable back-queue state [3] -> use a conservative queue model or live shadow orders, never `limit touched = filled`.
- **VWAP And TWAP Are Benchmarks, Not Free Fills**: A digital-asset TWAP data set covering more than **1,000 parent orders** and **$1B notional** mildly beat market VWAP/TWAP but still paid **13 bp** against arrival price as the market moved **42 bp** on average [21] -> next-bar VWAP can diagnose the gap, but a one-hour schedule can surrender a fast-decaying reversal.
- **Best Repair Candidate**: A post-only entry near the prior close or bar midpoint, subject to a fixed price cap and cancel-if-unfilled timeout, preserves the original signal while buying execution optionality -> test it first, scoring both filled-trade PnL and the opportunity cost of unfilled signals.
- **Evidence Standard**: Chan's framework requires costs and execution rules in the backtest and uses mean-reversion half-life to time trades [23]; Lopez de Prado's framework penalizes multiple testing through PBO and the Deflated Sharpe Ratio [17][15] -> permit one pre-registered repair cycle, then reject if the edge remains nonpositive under conservative fills.

## The 19.9-Point Gap Is the Most Important Signal

The strategy's central result is not the **+5.3%** optimistic return. It is the instability between two adjacent execution assumptions. The other three registry strategies survive both lenses, while Williams %R does not. That internal comparison weakens explanations based only on a universally harsh next-open convention: this particular signal appears unusually dependent on capturing the signal bar's terminal price.

| Supplied result or derived diagnostic | Exact value | Interpretation |
|---|---:|---|
| Same-bar-close OOS result | +5.3% | Optimistic upper lens, not presently executable after a completed-bar signal |
| Next-bar-open OOS result | -14.6% | Conservative baseline |
| Execution sensitivity | 19.9 percentage points | Larger than the entire apparent edge |
| OOS trades | 381 | Enough trades for execution assumptions to accumulate materially |
| Loss to recover from next open | 14.6% / 381 = **3.832 bp/trade** | Break-even execution improvement, if returns are additive |
| Full close-to-open difference | 19.9% / 381 = **5.223 bp/trade** | Approximate per-trade gap, if returns are additive |

These per-trade values are diagnostics, not facts about the actual ledger. If fold returns were compounded, volatility-scaled, or weighted in another way, the correct calculation must use each trade's notional, fees, side, entry price, and exit price.

The first repair step is therefore a timestamp audit, not a new order type. In an event-driven bar simulator, an `on_bar` event may arrive only after all OHLC points have been processed, while a zero-latency order can nevertheless be settled against that same close [20]. OHLC data also omit the within-bar sequence, so they cannot determine whether a limit was reached before or after the final signal state [20]. Rebuild the test around the exact kline close event, decision latency, exchange receipt time, and first executable quote.

**Decision-ready insight:** treat the close-fill curve as a hypothesis about alpha at the close, not a tradable backtest. If timestamp reconstruction does not reveal a correctable implementation bug, the strategy begins from the **-14.6%** baseline.

## Passive Execution Can Recover Fees, But Selects Adverse Fills

The most relevant crypto evidence is a live Binance BTC perpetual experiment using minimum-sized maker orders. It submitted **232,897** orders and filled **127,051**, a **54.6%** fill rate [3]. The study found a negative relationship between fill probability and post-fill return: orders most likely to fill were also more likely to be followed by adverse price movement [3].

| Evidence | Fill or cost result | What it means for CRVUSDT |
|---|---:|---|
| Live BTC perpetual maker experiment | 54.6% overall fill rate [3] | A backtest that fills every touched limit is structurally optimistic |
| Five-second maker markout | -0.8 bp gross; -0.3 bp after a -0.5 bp rebate [3] | Even elite rebates did not erase passive adverse selection |
| Favorable front-queue state | -0.058 bp [3] | Good position can make passive execution nearly neutral |
| Unfavorable back-queue state | -1.157 bp [3] | Poor queue state can consume a material share of the 3.83 bp break-even budget |
| NASDAQ BAC front versus average queue value | 0.26 and 0.21 ticks, comparable to the spread [11] | Queue priority can be worth roughly the same order as spread capture; market differs, mechanism transfers |
| EUR/USD best-quote fill probability | Often below 0.5% once displayed queue exceeded one unit [6] | Merely posting at best price need not create a useful fill probability; this is non-crypto evidence |
| US retail equity patient limits | 65.2% fill versus 99.8% for marketable orders [22] | Price improvement must be evaluated with missed-trade opportunity cost; market differs |

Market-by-price crypto data require an explicit queue model. A conservative model advances the order on trades and assigns cancellations to the back of the queue; a probabilistic model estimates whether cancellations occurred ahead or behind [1]. Historical replay also cannot model the market reaction to the strategy itself, although that limitation is less severe for small orders [1].

### Fee-only recovery bounds

Binance's published regular USDS-M schedule lists **2 bp maker** and **5 bp taker** per leg [8]. The following is an upper-bound scenario, not a forecast. It assumes 381 equally weighted trades, additive returns, every intended maker order fills, and no change in pre-fee price execution.

| Fee conversion | Nominal saving | Aggregate recovery over 381 trades | Result starting from -14.6% |
|---|---:|---:|---:|
| Entry only, regular 5 bp taker to 2 bp maker | 3 bp/trade | +11.43 pp | **-3.17%** |
| Entry and exit, regular rate | 6 bp/trade | +22.86 pp | **+8.26%** |
| Entry only, study's elite 1.5 bp taker to -0.5 bp maker | 2 bp/trade | +7.62 pp | **-6.98%** |
| Entry and exit, elite tier | 4 bp/trade | +15.24 pp | **+0.64%** |

The two-leg rows are economically misleading unless both legs can wait without losing alpha. Maker conversion changes the execution price, fill set, holding period, and exit distribution. The live BTC study's most favorable fee tier was **1.5 bp taker** and a **-0.5 bp maker rebate**, materially better than regular-user economics [3].

**Decision-ready insight:** maker entry is a credible partial repair; maker entry plus maker exit is a fragile upper bound. The missing variables are fill-conditioned alpha and opportunity cost, not just posted fees.

## VWAP, TWAP, And Cancel-If-Unfilled Solve Different Problems

VWAP is the market-volume-weighted average price and is widely used because it spreads execution and can reduce footprint [10]. TWAP instead divides an order across regular intervals; production implementations create, refresh, retry, and cancel child orders on a schedule [7]. Neither method guarantees a better arrival-price result.

| Execution policy | Primary benefit | Main failure mode for this signal | Recommended role |
|---|---|---|---|
| Immediate next-open market order | Near-certain entry and clean causality | Pays spread/fee and may enter after reversal already occurred | Conservative benchmark |
| Post-only at prior close or bar midpoint | Saves taker fee and imposes a price cap | Misses trends away; filled subset can be adversely selected | **First repair candidate** |
| Cancel-if-unfilled limit | Preserves the option not to chase | Lower participation; opportunity cost can dominate | Add to the first repair |
| Next-bar VWAP | Measures average price available during the bar | Post-hoc VWAP is not automatically attainable; delays fast alpha | Diagnostic benchmark, then executable simulation |
| Next-bar TWAP | Simple, deterministic slicing | Full-hour scheduling can surrender mean-reversion decay and multiply order events | Low-priority for retail-size orders |
| Participation-based schedule | Speeds up when volume is available | More complex, still exposed to timing risk | Consider only if order size affects the book |

Implementation shortfall measures the difference between a theoretical decision price and the implemented return [13]. VWAP can be beaten while total impact or timing cost still worsens, which is why arrival-price performance must be reported alongside VWAP [13]. For small orders, opportunity cost can dominate market impact; one implementation-shortfall example recommends speed rather than a long VWAP schedule for a small percentage of daily volume [13].

A digital-asset case study makes the distinction concrete. Talos analyzed more than **1,000 TWAP parent orders** totaling over **$1B**. The orders mildly beat market VWAP and TWAP, used a **75% maker rate**, and averaged about **100 minutes**, but still paid **13 bp** versus arrival while the market moved **42 bp** on average [21]. The report notes that shortening execution in liquid assets could reduce arrival slippage, but would probably reduce the maker rate [21].

For CRVUSDT, next-bar VWAP should first be computed as a counterfactual price benchmark. An executable version must then model how a small order participates in the bar, with child-order timestamps and maker/taker status. A full-hour TWAP is unlikely to be optimal if the alpha decays around the bar boundary.

**Decision-ready insight:** option-like waiting is more aligned with this signal than unconditional slicing. Post once at an acceptable reversion price, cancel after a pre-registered timeout, and do not cross the spread after timeout unless that fallback is separately tested.

## Modify Execution Before Rewriting The Signal

The repair ladder should preserve the Williams %R rule first. Otherwise a profitable result could come from mining a new signal rather than rescuing the documented one.

| Repair | What changes | What remains fixed | Key measurement | Risk |
|---|---|---|---|---|
| Prior-close post-only limit with timeout | Execution price and participation | %R thresholds and -50 exit | Fill rate, adverse markout, missed-signal return | Low conceptual drift |
| Bar-midpoint retracement limit | Requires a larger retracement before entry | Direction and exit rule | Conditional PnL plus opportunity cost | Lower fills, stronger selection |
| Maker entry, aggressive exit | Entry cost only | Exit event | Entry savings versus exit slippage | Exit may still consume edge |
| Conditional delayed entry | Enter only if %R remains extreme and price stays inside a cap | Mean-reversion thesis | Incremental value versus price-cap-only rule | Becomes a modified signal |
| Half-life-aligned time stop | Holding period or exit timing | Entry signal | Net return by elapsed time | More turnover and fees |
| Shorter holding period | Earlier exit | Entry rule | Alpha-decay curve after all costs | Can increase, not reduce, latency sensitivity |
| Maker on both legs | Entire execution policy | Nominal entry/exit events | Joint fill probability and residual inventory | Highest complexity and selection risk |

Chan explicitly connects mean-reversion trading to stationarity tests and estimated half-life, and requires transaction costs and execution rules in the backtest [23]. That supports measuring CRVUSDT's conditional half-life after entry, rather than assuming the cross of -50 is the economically optimal exit.

A shorter holding period is not automatically a rescue. If the edge exists only in the first few seconds after the signal bar, shortening the trade makes latency more important. If the reversion persists for several bars but the -50 exit is slow, a time stop can reduce exposure. Plot gross and net PnL against seconds and bars since the first executable quote, separately for long and short signals.

Cancel-if-unfilled must be evaluated like an option. In a large retail-equity sample, patient limit orders had **65.2%** fill probability and an average implementation shortfall of **-8.16 bp**, compared with **99.8%** and **+1.10 bp** for marketable orders [22]. The study's implementation shortfall includes both execution price and the opportunity cost of unfilled orders [22]. The market is different, but the accounting principle is exactly applicable.

**Decision-ready insight:** pre-register no more than three repair variants: prior-close limit, midpoint limit, and maker-entry/aggressive-exit. Add a single fixed timeout schedule selected before examining OOS results. Do not optimize a grid of thresholds, prices, and timeouts against the 381 trades.

## Three Practitioner Lenses Converge On Repair Once, Then Reject

| Lens | Published principle | Application to CRVUSDT | Decision implication |
|---|---|---|---|
| Ernest Chan | Test stationarity and half-life; include transaction costs and execution rules [23] | Confirm the reversion horizon and simulate orders that could actually be submitted | Retest an executable policy, not the unavailable close |
| Euan Sinclair | Separate the source of edge, the type of bet, risk, and the many degrees of freedom in strategy design [25] | Keep the reversion hypothesis distinct from the maker-execution hypothesis | Do not call fee engineering proof of predictive alpha |
| Lopez de Prado and Bailey | Use CSCV/PBO for selection bias and DSR for multiple trials and nonnormal returns [17][15] | Count all execution variants and the four registry strategies in the research history | Penalize the repaired Sharpe for every tried specification |

Lopez de Prado's numerical example shows why a merely attractive Sharpe is insufficient: an annualized Sharpe of **2.5** over five years fails a 95% confidence test in the example, and about **46 independent trials** would be enough to obtain a DSR near **0.9505** under its stated assumptions [17]. The exact threshold does not transfer mechanically to CRVUSDT, but the multiple-testing lesson does.

Sinclair's accessible published material does not provide a numerical accept/reject threshold for this exact problem. Its useful contribution is discipline over what is being claimed: Williams %R may identify a reversion state, while the current order policy may still be untradeable. Chan supplies the executable-backtest requirement; Lopez de Prado supplies the penalty for repeatedly trying to repair it.

**Decision-ready insight:** one tightly bounded repair cycle is defensible because the economic hypothesis predates the execution diagnosis. Repeatedly tuning limits and timeouts until the same 381 trades turn positive is not repair; it is a new model-selection exercise.

## What Execution Engineering Has Actually Rescued

I did not locate a controlled published case that begins with a completed-bar crypto signal profitable only at that same bar's close and then demonstrates a live profitable rescue of that exact signal. The closest evidence rescues passive market making from adverse selection, not a Williams %R close-fill strategy. That distinction matters.

### Case study: Live BTC perpetual maker selection

The live Binance study's naive maker strategy averaged about **-0.44 bp per realized round trip**, held positions for **11.39 seconds**, and produced an annualized Sharpe of about **-109** [3]. Its reversal-aware logistic policy filtered orders based on predicted fill and reversal conditions.

At a **0.24** threshold, it generated about **654 fills per day**, earned **+0.71 bp** per realized round trip after rebates, held for **267.66 seconds**, and reported Sharpe **11.97** with p = **0.016**. At **0.26**, it generated about **426 fills per day**, earned **+1.21 bp**, held for **409.26 seconds**, and reported Sharpe **26.12** with p = **0.0303** [3]. This is a documented execution-engineering turnaround of **1.15 to 1.65 bp per round trip** relative to the naive policy.

The rescue relied on a **0.5 bp rebate per leg**, adding **1 bp per round trip**, and the authors caution that the result is only slightly profitable at minimum size and favorable fees and is not scalable [3]. Mechanically replacing the 1 bp rebate with regular 2 bp maker fees worsens the result by **5 bp per round trip**, turning +0.71 into **-4.29 bp** and +1.21 into **-3.79 bp**, before any CRV-specific differences. That is a fee counterfactual, not an estimate of CRVUSDT returns.

### Case study: Patient retail limits outside crypto

Across **27.13M** orders from 19 US retail brokers, patient limit orders had lower implementation shortfall than marketable orders by roughly **9 bp**, and the regression estimate was **9.4 bp** [22]. But fill probability ranged from **83.0%** for orders inside the spread to **50.2%** for orders more than five spreads away [22]. The case demonstrates that waiting can create economically meaningful savings, while also showing why conditional-filled returns alone are insufficient.

**Decision-ready insight:** published cases support execution engineering as a real source of improvement, but not as proof that this CRV signal can recover **3.83 bp per trade** under regular retail futures economics.

## Conservative Retest Protocol For CRVUSDT

1. **Reconstruct the event boundary.** Record kline close time, local receipt time, strategy decision time, order-send time, acknowledgement, first book state, and actual fill. Binance kline records expose open, high, low, close, volume, and open/close times [19].

2. **Freeze the signal.** Keep Williams %R(14), the -80/-20 entry thresholds, and the cross-of--50 exit unchanged for the first repair stage. Split long and short results so one side cannot conceal failure in the other.

3. **Simulate four executable policies.** Use next-open taker as control; post-only at prior close; post-only at bar midpoint; and maker entry with aggressive exit. A post-only order should cancel rather than execute immediately if it would cross, which is the defining behavior documented by Binance [18].

4. **Model queue conservatively.** Do not fill on touch. Use trade volume ahead, estimated cancellations ahead, partial fills, and a latency buffer. If reliable market-by-order data are unavailable, calibrate a market-by-price queue model with small live shadow orders and retain a pessimistic model for acceptance.

5. **Account for all costs.** Report exchange fees, spread, impact, timing cost, and opportunity cost. A standard TCA decomposition separates spread, impact, timing, and opportunity components [14]. Use the trader's actual VIP tier, not the study's rebate tier.

6. **Benchmark schedules correctly.** Calculate next-bar market VWAP as a diagnostic. Then simulate executable VWAP/TWAP child orders and compare both schedule slippage and arrival-price implementation shortfall. Use the median one-second midpoint at order start as an arrival benchmark where data permit, consistent with the cited digital-asset TCA method [21].

7. **Preserve the 11-fold walk-forward.** Apply the same folds and no OOS retuning. Include all attempted price and timeout variants in PBO/DSR accounting.

8. **Shadow before funding.** Submit minimum-sized or non-risk shadow orders, measure fill rate and five-second/one-minute adverse markouts, then compare those distributions with the simulator. Promote only after live fill behavior falls inside the conservative model.

**Acceptance gate:** the repaired policy must be positive after actual-tier fees under the conservative queue model, remain positive when opportunity cost is charged to unfilled signals, and survive a live shadow sample without relying on an unavailable same-close price. Otherwise reject it.

## Synthesis

| Approach | Mechanism | Scope | Principal trade-off | Evidence base | Likely fit for CRVUSDT |
|---|---|---|---|---|---|
| Immediate taker | Buys certainty | Entry or exit | Spread and 5 bp regular taker fee | Official fee schedule [8] | Strong control, weak rescue |
| Post-only retracement | Exchanges participation for price and lower fee | Entry | Missed signals and adverse selection | Live crypto maker study [3] | Best first repair |
| Cancel-if-unfilled | Retains the option not to chase | Entry | Opportunity cost | 27.13M-order retail study [22] | Strong conceptual fit |
| Next-bar VWAP | Targets average bar liquidity | Entry | Timing risk can dominate | VWAP theory and TCA [10][13] | Useful benchmark, uncertain execution policy |
| TWAP | Slices deterministically | Larger orders | Can outlast fast alpha | Digital-asset case [21] | Probably excessive for retail scale |
| Half-life/time-stop repair | Aligns exit with decay | Holding period | More turnover and model risk | Chan [23] | Second-stage signal repair |
| PBO/DSR governance | Penalizes repeated searches | Research process | May reject appealing backtests | Lopez de Prado/Bailey [17][15] | Essential acceptance filter |

The central tension is that the methods most likely to improve price are also least likely to fill when the signal is correct. Maker rebates help only the realized fills; waiting changes the selected trade population; VWAP/TWAP raise participation but expose the order to decay. Execution cannot be evaluated as a constant deduction from the same trade list.

The strongest synthesis is therefore asymmetric: use patience at entry, where a missed trade is bounded, and use certainty at exit, where an unfilled order creates inventory risk. If that mixed policy cannot clear the **3.83 bp per-trade** break-even burden under conservative assumptions, more complex two-leg maker logic is unlikely to be an economical research priority.

## VERDICT: Repair Once Under Conservative Fills, Then Reject

### Decision tree

1. **Does the timestamp audit show that the same-close fill was genuinely available after the signal became known?**
   - **Yes:** retest with measured latency and actual quotes; do not use the raw bar close.
   - **No:** anchor all decisions to the **-14.6%** next-open result and continue below.

2. **Does a prior-close or midpoint post-only entry with a fixed timeout remain positive after fees, conservative queue position, adverse selection, partial fills, and opportunity cost?**
   - **Yes:** keep the original signal, use maker entry and aggressive exit, and proceed to live shadow validation.
   - **No:** continue once to a conditional price-cap entry.

3. **Does the conditional entry remain positive in untouched walk-forward folds after PBO/DSR adjustment?**
   - **Yes:** classify it as a new execution-conditioned signal, not a rescue of the original backtest, and validate separately.
   - **No:** reject the signal.

4. **Do only full-bar VWAP/TWAP or two-leg maker assumptions make it positive?**
   - **Yes:** reject for this retail-scale application unless actual order size demonstrably causes impact. Those approaches add timing, queue, and inventory risks while the other three registry strategies already survive simpler execution lenses.

### Ranked repair paths

| Rank | Repair path | Expected-value outlook | Complexity | Confidence in ranking |
|---:|---|---|---|---:|
| 1 | Timestamp and close-event audit | **High diagnostic EV**; can expose a backtest artifact without changing strategy | Low | **95%** |
| 2 | Prior-close post-only limit plus cancel-if-unfilled | **Moderate-high**; best match to a short-lived fade, but fill selection is material | Moderate | **80%** |
| 3 | Maker entry plus aggressive exit | **Moderate**; fee-only upper bound still leaves about -3.17% from the supplied baseline | Moderate | **80%** |
| 4 | Midpoint or conditional price-cap entry | **Moderate but uncertain**; can improve entry quality but changes trade selection | Moderate-high | **70%** |
| 5 | Half-life-aligned exit or time stop | **Low-moderate** until the alpha-decay curve supports it | Moderate | **65%** |
| 6 | Next-bar VWAP/TWAP execution | **Low for retail scale**; mainly useful as a diagnostic | High | **75%** |
| 7 | Maker entry and maker exit | **Low realized EV despite attractive fee arithmetic**; joint fills and inventory dominate | Very high | **85%** |

**Final decision:** **REJECT the Williams %R strategy in its current deployable form. Quarantine it for one pre-registered repair sprint, led by a prior-close or midpoint post-only entry with cancel-if-unfilled logic and an aggressive exit.** The evidence supports testing that repair, but does not support deploying it or assuming that maker fees recover the observed gap.

**Confidence levels:**

- **Current implementation is not deployable: High, 95%.** The entire positive result disappears under the first clearly executable benchmark.
- **Maker entry can improve economics but probably cannot rescue the strategy by itself: Medium-high, 80%.** The fee-only upper bound remains negative, and live crypto maker fills show adverse selection.
- **A disciplined execution-conditioned rescue remains possible: Low-medium, 35%.** Published maker selection has turned a negative live policy positive, but under unusually favorable fees and with no exact Williams %R analogue.
- **Reject after one failed conservative retest: High, 90%.** Continued tuning would increase selection bias while three existing alternatives already show greater execution robustness.

## References

1. *Order Fill — hftbacktest*. https://hftbacktest.readthedocs.io/en/latest/order_fill.html
2. *Backtesting by Marcos Lopez de Prado :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2606462
3. *The Market Maker’s Dilemma:Navigating the Fill Probability vs ...*. https://arxiv.org/html/2502.18625v2
4. *Short-horizon mean reversion in cryptocurrency ...*. https://arxiv.org/abs/2608.21888
5. *Intraday return predictability in the cryptocurrency markets ...*. https://www.sciencedirect.com/science/article/pii/S1062940822000833
6. *Fill Probabilities in a Limit Order Book with State-Dependent Stochastic Order Flows*. https://arxiv.org/pdf/2403.02572
7. *TWAP Executor - Hummingbot*. https://hummingbot.org/strategies/v2-strategies/executors/twapexecutor
8. *Binance Futures Fee Structure & Fee Calculations | Binance Futures,Binance Fee Structure,Binance Fee Calculations*. https://www.binance.com/en/support/faq/detail/360033544231
9. *Research Paper: An Empirical Model of Market Impact in Cryptocurrency Trading: Decomposing Execution Costs into Spread, Temporary and Risk Components*. https://www.talos.com/insights/an-empirical-model-of-market-impact-in-cryptocurrency-trading
10. *Volume Weighted Average Price Optimal Execution*. https://web.stanford.edu/~boyd/papers/pdf/vwap_opt_exec.pdf
11. *Queue Value 2016*. https://moallemi.com/ciamac/papers/queue-value-2016.pdf
12. * Maker vs. Taker Costs – And How To Minimize Them | Binance Blog*. https://www.binance.com/en/blog/futures/421499824684902239
13. *cis.upenn.edu*. https://www.cis.upenn.edu/~mkearns/finread/impshort.pdf
14. *Transaction Costs | ML for Trading*. https://www.ml4trading.io/third-edition/chapters/18_transaction_costs
15. *The Probability of Backtest Overfitting by David H. Bailey, Jonathan Borwein, Marcos Lopez de Prado, Qiji Jim Zhu :: SSRN*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
16. *Binance Futures Trading Quantitative Rules | Binance Futures,Binance Quantitative Rules,Crypto Futures Trading,Binance quant rules*. https://www.binance.com/en/support/faq/detail/4f462ebe6ff445d4a170be7d9e897272
17. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
18. *What Are Maker (Post Only) Order, Time in Force Order, and Iceberg Order? | ,Binance iceberg order,Binance maker post only order,binance time in force order*. https://www.binance.com/en/support/faq/detail/5d3fa5e5709f47e0b5f186b350da1655
19. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
20. *Bar-Based Execution | NautilusTrader*. https://nautilustrader.io/docs/latest/concepts/backtesting/bar-execution
21. *Execution Insights Through Transaction Cost Analysis (TCA): Benchmarks and Slippage*. https://www.talos.com/insights/execution-insights-through-transaction-cost-analysis-tca-benchmarks-and-slippage
22. *Retail limit orders | Review of Finance | Oxford Academic*. https://academic.oup.com/rof/article/30/2/459/8277182
23. *Mean Reversion Trading Strategy in Python | Course by Dr Ernest Chan*. https://quantra.quantinsti.com/course/python-mean-reversion-strategies-ernest-chan
24. *Option Trading | Wiley Online Books*. https://onlinelibrary.wiley.com/doi/book/10.1002/9781119198673
25. *Euan Sinclair - Positional Opt…–Flirting with Models – Apple Podcasts*. https://podcasts.apple.com/cy/podcast/euan-sinclair-positional-option-trading-s3e12/id1402620531?i=1000486251690
