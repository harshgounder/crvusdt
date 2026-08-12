# Directional Change: Event Geometry Before Trading Alpha

## Executive Summary

- **Core Verdict**: Directional Change (DC) replaces a fixed clock with price-triggered events and gives a causal, threshold-defined segmentation of runs, extrema, confirmations, and overshoots. It is strongest as event geometry and weakest as a stand-alone direction forecast -> use it first as a labeling and state-representation layer, not as an automatic buy/sell rule [7].
- **Twelve-Law Benchmark**: Glattfelder, Dupuis, and Olsen used 13 FX pairs from December 1, 2002 to December 1, 2007, with 250 logarithmically spaced price thresholds from 0.01% to 5.05%. Their EUR/USD reference estimates include exponents of 1.93 for ticks per move, -1.93 for move frequency, 1.00 for overshoot size, and 1.85 to 2.02 for DC/overshoot durations and tick counts -> reproduce these laws on CRV, BICO, HOME, and BEAT before treating FX constants as transferable [1][18].
- **Overshoot Geometry**: Across the 13 pairs, the average overshoot was approximately one threshold, making the average total move approximately two thresholds; overshoot duration and overshoot tick count were approximately twice their DC-segment counterparts -> the post-confirmation region is measurable opportunity, but an average is neither a guarantee nor a directional edge [1].
- **Nowcasting, Not Forecasting**: Tsang, Ma, and Chinthalapati's NCA tries to identify an extremum after it has happened but before the full opposite-threshold confirmation. On EUR/USD it produced 3,452 calls at theta=0.0016, with 66.63% correct and 98.43% of correct calls classified as good -> test whether the lab's early burst decidedness can reduce DC confirmation delay without pretending to predict an unobserved future extreme [2].
- **Extrema Trade-Off**: A centered fixed-window low is the exact answer to an h-bars-on-each-side question but requires future data; a trailing window is causal but is not a two-sided local extremum. DC confirms a prior extreme only after a reversal of theta -> use DC for amplitude-controlled online troughs and centered windows only as retrospective evaluation labels [16][51].
- **Hawkes Combination Is A Research Gap**: Hawkes theory supports marked and multivariate event types, parent-child excitation, and a subcritical branching interpretation, but the located literature does not establish a standard DC-Hawkes trading model -> treat the proposed coupling as a new lab experiment, not a replicated result [22][21].
- **Lab-Specific Fit**: The lab's branching ratio 0.276 implies subcritical clustering, while its median 14-trade bursts and early decidedness create a natural bridge between trade-level excitation and threshold-level DC states -> estimate state-conditioned excitation around DC confirmation, do not merely append a Hawkes scalar to a DC strategy.
- **Strategy Evidence Is Mixed**: Published and preprint backtests report positive outcomes, including Voicu's 35.16% cumulative portfolio return with Sharpe 4.83, Wu and Han's 58.76% mean return with 3.53% mean maximum drawdown, and a crypto meta-learning preprint's 445.98% return with -29.91% drawdown. Yet several studies omit costs, use arbitrary thresholds, lack a clean holdout, or report losses for some assets -> no reported PnL should be imported without reconstructing execution and validation [19][8][11].
- **Highest-Value Action**: Build a multi-threshold DC event ledger over mid-price, attach trade-side, order-book, burst, and Hawkes-state features, and test whether confirmed downturn extrema preserve the lab's 53.9% next-trade buy result out of sample -> this directly tests incremental information rather than asking whether DC is vaguely profitable.

## 1. Decision-ready master view

DC has three distinct meanings that must not be conflated. It is a deterministic compression algorithm, an online but delayed extremum detector, and a possible feature generator for a predictive model. Only the third meaning can produce alpha, and only after a target, execution rule, and validation design are specified.

### Table 1. Master evidence table

| Question | Best-supported answer | Key numbers | Decision for CRVUSDT |
|---|---|---:|---|
| What does DC do? | Alternates upward and downward runs when price reverses by theta from the running extreme | One threshold parameter per scale | Use as event geometry |
| Are the 12 laws real stylized facts? | Strong historical FX evidence across 13 pairs and nearly three orders of threshold magnitude | 5 years; 250 thresholds; 0.01%-5.05% | Replicate, do not assume |
| Is overshoot approximately theta? | Yes as an unconditional average in the original FX study | OS ~1 theta; total ~2 theta | Use as null benchmark |
| Is overshoot duration approximately twice DC duration? | Yes as an empirical average | OS time ~2 x DC time | Test by threshold and regime |
| Does a DC confirmation identify the true extremum immediately? | No; the extremum precedes confirmation by an opposite move of theta | Confirmation delay >= theta in price geometry | Never timestamp the extreme at confirmation |
| Can DC nowcast the turn earlier? | Proof-of-concept evidence says sometimes | EUR/USD precision 66.63% and 59.80% | Add burst/order-book predictors |
| Is DC better than fixed windows? | Better for online amplitude-defined turns; not better for exact h-bar retrospective turns | Price delay theta vs time look-ahead h | Use both, for different jobs |
| Is DC-Hawkes established? | No direct standard literature located | Hawkes n=0.276 in lab | Novel, pre-register hypotheses |
| Does DC alone imply alpha? | No | Several positive and negative backtests | Demand net, out-of-sample uplift |

The decisive distinction is between a confirmed geometric fact and a tradable forecast. A downward DC confirmation proves that price has rebounded theta from a previous low; it does not prove that buying at confirmation has positive expectancy.

### Table 2. The causal DC state machine

| Current state | Running reference | Event condition | Historical extreme identified | New state |
|---|---|---|---|---|
| Upward run | Last High = max observed price | Price falls theta from Last High | Last High becomes peak | Downward run |
| Downward run | Last Low = min observed price | Price rises theta from Last Low | Last Low becomes trough | Upward run |
| Upward overshoot | Last High keeps increasing | No theta reversal yet | Peak remains provisional | Upward run continues |
| Downward overshoot | Last Low keeps decreasing | No theta reversal yet | Trough remains provisional | Downward run continues |

Chen and Tsang formalize Last Low and Last High as recursively updated extrema and define market state as either a Downward Run or an Upward Run [7]. This makes implementation deterministic, but initialization and equality conventions still need to be fixed in code [7].

### Table 3. Physical time versus intrinsic time

| Dimension | Fixed clock | Directional Change |
|---|---|---|
| Sampling trigger | Every 1m, 5m, or other interval | Reversal of theta from running extreme |
| Observation spacing | Equal in time | Irregular in time |
| Price move per event | Random | At least threshold-defined for confirmation |
| Event rate in turbulence | Fixed bar count | Increases |
| Event rate in quiet periods | Fixed bar count | Decreases |
| Natural target | Next-bar return, h-bar extremum | Next event, overshoot, confirmation delay |
| Main tuning parameter | Bar width h | Price threshold theta |
| Principal leakage risk | Centered windows and overlapping labels | Backdating extrema or trading at an unavailable extreme |

Aloud and coauthors describe DC as data-driven sampling in which price changes dictate when observations occur, rather than sampling at fixed intervals [44]. The cost is that standard time-series quantities need adjustment because observations are irregular [44].

## 2. Glattfelder-Dupuis-Olsen: the exact 12 laws

### 2.1 Data and estimation design

The original study filtered repeated quotes with unchanged prices, used logarithmic mid-price, and compared the empirical series with a one-million-tick Gaussian random walk [1]. Price-threshold laws used 250 points; time laws used 245 intervals from 20 seconds to 3,975,783 seconds, or 46 days, 23 minutes, and 3 seconds [1].

### Table 4. Original experiment specification

| Item | Exact specification |
|---|---|
| Authors | James B. Glattfelder, Alexandre Dupuis, Richard B. Olsen |
| Market | Tick-by-tick foreign exchange quotes |
| Pairs | 13 |
| Period | December 1, 2002 to December 1, 2007 |
| Price-threshold points | 250 |
| Price-threshold range | 0.01% to 5.05% |
| Log-space increment | 0.025 |
| Time-interval points | 245 |
| Time range | 20 to 3,975,783 seconds |
| Time log increment | 0.05 |
| Repeated unchanged quotes | Omitted |
| Tick definition in law 1 | Absolute move greater than 0.02% |
| Benchmark | Gaussian random walk, 1M ticks, 1-second spacing |
| Fit | OLS in log space; linear and quadratic alternatives |

The authors used linear regression in log space and a quadratic alternative to detect curvature; the quadratic model mostly improved only the Gaussian random walk fit [1]. They explicitly did not claim that the underlying observations followed power-law distributions [1].

### Table 5. The 13 currency pairs and exact tick counts

| Pair | Ticks | Pair | Ticks |
|---|---:|---|---:|
| AUD/JPY | 15,286,858 | AUD/USD | 7,037,203 |
| CHF/JPY | 17,081,987 | GBP/CHF | 27,141,146 |
| GBP/JPY | 26,423,199 | GBP/USD | 13,918,523 |
| EUR/AUD | 19,111,129 | EUR/GBP | 13,847,688 |
| EUR/CHF | 9,912,921 | EUR/JPY | 22,594,396 |
| EUR/USD | 13,093,081 | USD/CHF | 13,812,055 |
| USD/JPY | 13,507,173 | Total listed pairs | 13 |

These counts and pair names are reported together in the paper [1]. The cross-pair breadth matters because one pair, EUR/CHF, was an explicit exception to much of the common behavior [1].

### 2.2 Exact EUR/USD reference parameters

All laws use the paper's recovered form:

`Y = (X / C)^E`

The table below gives the 12 independent estimates highlighted in the EUR/USD reference table. Percent-valued constants retain the paper's units. Time outputs are seconds and count outputs are counts.

### Table 6. All 12 independent scaling laws, exact reported E and C

| No. | Quantity Y | Input X | Equation | E | C |
|---:|---|---|---|---:|---:|
| 1 | Mean ticks in a price move | Move size delta x | `(delta x / C)^E` | 1.93 | 2.1e-2% |
| 2 | Annual number of price moves | Move size delta x | `(delta x / C)^E` | -1.93 | 9.5e+0% |
| 3 | Mean maximum move, p=1 | Interval delta t | `(delta t / C)^E` | 0.52 | 1.9e+5 s |
| 4 | Mean squared maximum move, p=2 | Interval delta t | `(delta t / C)^E` | 0.49 | 1.3e+5 s |
| 5 | Mean total-move size | DC threshold theta | `(theta / C)^E` | 0.98 | 4.9e-1% |
| 6 | Mean overshoot size | DC threshold theta | `(theta / C)^E` | 1.00 | 9.9e-1% |
| 7 | Mean total-move time | DC threshold theta | `(theta / C)^E` | 1.89 | 1.1e-3% |
| 8 | Mean DC-segment time | DC threshold theta | `(theta / C)^E` | 1.85 | 1.6e-3% |
| 9 | Mean overshoot time | DC threshold theta | `(theta / C)^E` | 1.91 | 1.4e-3% |
| 10 | Mean total-move ticks | DC threshold theta | `(theta / C)^E` | 1.89 | 1.9e-2% |
| 11 | Mean DC-segment ticks | DC threshold theta | `(theta / C)^E` | 2.02 | 4.2e-2% |
| 12 | Mean overshoot ticks | DC threshold theta | `(theta / C)^E` | 1.87 | 2.3e-2% |

The first four estimates are reported at [18], the price-size estimates at [18], the three duration estimates at [18], and the three tick-count estimates at [18]. The paper uncovered 18 new relations in total but called these 12 independent; cumulative and identity-based relations are derived from them [1].

### Table 7. What each exponent says, and what it does not say

| Law group | Empirical message | Not established |
|---|---|---|
| Tick count E=1.93 | Larger moves require roughly quadratic growth in quote changes | That each tick is independent |
| Move count E=-1.93 | Larger moves become rapidly rarer | A profitable reversal rule |
| Maximum move E~0.5 | Range scales near a square-root-time relationship | Gaussian market dynamics |
| Price total E=0.98 | Total event size is nearly linear in theta | Every total move equals 2 theta |
| Overshoot E=1.00 | Mean overshoot scales linearly with theta | Median, tail, or conditional OS behavior |
| Duration E=1.85-1.91 | Physical waiting time scales near theta squared | Constant duration across regimes |
| Tick counts E=1.87-2.02 | Event activity also scales near theta squared | Constant liquidity or execution cost |

The paper notes meaningful differences between empirical data and a Gaussian random walk, including in maximum-move behavior [1]. Thus, exponents near familiar random-walk values do not make the whole process Gaussian.

### Table 8. Exact decomposition identities and empirical approximations

| Relationship | Status | Interpretation |
|---|---|---|
| Total price move = DC segment + overshoot | Definition/identity | Partitions the run |
| Total duration = DC duration + overshoot duration | Definition/identity | Partitions physical waiting time |
| Total ticks = DC ticks + overshoot ticks | Definition/identity | Partitions event activity |
| Mean overshoot size ~ theta | Empirical average | Post-confirmation continuation is as large as the confirmation threshold on average |
| Mean total size ~2 theta | Empirical consequence | Extreme-to-next-extreme span averages about twice theta |
| Mean overshoot duration ~2 x DC duration | Empirical average | The continuation phase lasts longer in clock time |
| Mean overshoot ticks ~2 x DC ticks | Empirical average | The continuation phase contains more quote activity |

The three exact additive decompositions are explicit in the paper [18]. The approximately one-threshold overshoot and two-threshold total move are cross-pair average properties, not pathwise equations [1].

### Table 9. Derived EUR/USD illustration at theta=0.10%

| Quantity | Calculation from Table 6 | Approximate value | Use |
|---|---|---:|---|
| Ticks in a 0.10% move | `(0.10/0.021)^1.93` | 20.3 ticks | Activity baseline |
| Annual 0.10% moves | `(0.10/9.5)^-1.93` | 6,560 | Frequency baseline |
| Total event size | `(0.10/0.49)^0.98` | 0.211% | Near 2 theta |
| Overshoot size | `(0.10/0.99)^1.00` | 0.101% | Near 1 theta |
| Total duration | `(0.10/0.0011)^1.89` | 5,020 s | Roughly 84 min |
| DC duration | `(0.10/0.0016)^1.85` | 2,100 s | Roughly 35 min |
| Overshoot duration | `(0.10/0.0014)^1.91` | 3,480 s | Roughly 58 min |
| Total ticks | `(0.10/0.019)^1.89` | 23.1 | Event activity |
| DC ticks | `(0.10/0.042)^2.02` | 5.8 | Confirmation phase |
| Overshoot ticks | `(0.10/0.023)^1.87` | 15.6 | Continuation phase |

This is arithmetic from the reported EUR/USD coefficients, not a new empirical estimate. The source also gives an observed/predicted EUR/USD total move near 0.213% at theta=0.10%, consistent with the calculation [1]. Coefficient fits do not preserve the approximate 2:1 duration relationship exactly at every threshold because each law was fitted separately.

## 3. Overshoots and nowcasting: signal content without clairvoyance

### 3.1 Overshoot is a null geometry, not a free profit

The naive strategy is to enter at a DC confirmation in the new direction and target another theta. Its appeal comes from the mean overshoot law. Its weakness is execution asymmetry: the entry occurs after theta has already been surrendered from the true extreme, the distribution around the mean can be broad, spread and fees consume a larger fraction at small theta, and continuation is not guaranteed.

Transaction costs explicitly break the original scaling relation at small thresholds. The authors could recover a cost-adjusted coastline fit over approximately 0.1% to 5%, while measuring down to 0.05% [1]. On a perpetual future, taker fees, spread crossing, queue position, latency, slippage, funding, and liquidation constraints all sit between geometry and PnL.

### Table 10. Overshoot-based signal designs

| Design | Entry | Exit | Geometric rationale | Main failure |
|---|---|---|---|---|
| Continuation | At upward/downward confirmation | Target theta farther in new direction | Mean OS ~theta | Reversal before target |
| Contrarian | At or near provisional extreme | At confirmation or mean reversion | Avoid surrendering theta | Extreme is not yet known |
| Nowcast reversal | Before full confirmation after evidence of pullback | At confirmation or opposite target | Reduce confirmation delay | False turn resumes old trend |
| Multi-threshold consensus | Small theta turns inside large-theta state | Large-threshold target | Scale hierarchy | Correlated thresholds inflate confidence |
| Conditional overshoot | Confirmation plus order-flow/Hawkes filter | Dynamic target | Heterogeneity around unconditional mean | Overfit conditioning variables |

The correct null is not that every overshoot equals theta. It is that unconditional mean overshoot scales approximately with theta. The report found no basis for treating the law as a fixed take-profit guarantee.

### 3.2 Aloud and Tsang: event activity and nowcasting

Aloud, Tsang, Olsen, and Dupuis define events by a threshold between local extrema and show that event counts adapt to market activity. In one EUR/USD example, 09:00-11:59 on January 5 contained 971 events at theta=0.03%, versus 683 in the same time block on January 7 [44]. Their four-year EUR/USD and EUR/CHF sample ran from January 1, 2006 to December 31, 2009 [44].

Tsang, Ma, and Chinthalapati then formalize DC nowcasting. The aim is not to forecast a future extreme. A correct nowcast occurs after the true extreme but before the conventional DC confirmation; a call before the extreme is incorrect because direction has not yet changed [2].

### Table 11. NCA design and parameters

| Element | theta=0.0016 | theta=0.0032 |
|---|---:|---:|
| Training period | Sep. 25, 2009-Dec. 31, 2013 | Same |
| Training EUR/USD transactions | 72,629,464 | Same |
| Test period | Jan. 1, 2014-Dec. 31, 2015 | Same |
| Test EUR/USD transactions | 33,041,496 | Same |
| Training DC events | 9,552 | 2,052 |
| Test DC events | 4,644 | 1,185 |
| P_TMV | 1.68 | 1.60 |
| P_BM | 0.68 | 0.61 |

The train/test counts and thresholds are reported at [2], and the parameter values at [2]. NCA fires when adjusted Total Move Value and Below Max pass historical-distribution thresholds [2].

### Table 12. EUR/USD nowcasting results

| Metric | theta=0.0016 | theta=0.0032 |
|---|---:|---:|
| Total trends | 4,645 | 1,184 |
| Nowcasts | 3,452 | 913 |
| Correct nowcasts | 2,300 | 546 |
| Correct / calls | 66.63% | 59.80% |
| Good nowcasts | 2,264 | 544 |
| Good / correct | 98.43% | 99.63% |
| Average price timeliness, theta units | 0.336 | 0.399 |
| Maximum price timeliness | 2.154 | 1.961 |
| Average time timeliness | 1,967 s | Reported in source table |

The full performance table is reported at [2]. At theta=0.0016, the mean price timeliness of 0.336 theta places calls substantially before the conventional one-theta confirmation, conditional on being correct [2].

### Table 13. Cross-market transfer and limitations

| Market | theta | Calls | Correct | Precision | Good / correct | Interpretation |
|---|---:|---:|---:|---:|---:|---|
| EUR/USD | 0.0016 | 3,452 | 2,300 | 66.63% | 98.43% | Large test sample |
| EUR/USD | 0.0032 | 913 | 546 | 59.80% | 99.63% | Fewer events |
| USD/JPY | 0.0016 | 43 | 35 | 81.39% | 100% | Very small call count |
| GBP/USD | 0.0032 | 9 | 7 | 77.78% | 100% | Too few calls for confidence |

USD/JPY and GBP/USD results are reported at [2]. The authors call NCA a proof of concept, note constant untuned parameters, and observe that short overshoots can leave no useful nowcasting opportunity [2]. Thus, 81.39% and 77.78% are not comparable in evidential weight to the EUR/USD result.

## 4. DC extrema versus fixed-window extrema

### 4.1 There is no universal winner

The question "which detects local troughs better?" is under-specified until locality is defined. A centered h-bar trough means the minimum within h observations before and h after. DC instead defines a trough as the running minimum preceding a rebound of theta. These labels can disagree without either algorithm being wrong.

SciPy's `find_peaks` defines a peak by comparison with neighboring samples and supports conditions including height, threshold, distance, prominence, and width [51]. Prominence measures vertical separation from the lowest contour line; restricting its evaluation window can intentionally produce local rather than global prominence [55]. DC is closest to an online prominence rule expressed in percentage price units, but it alternates troughs and crests and updates a running extreme until reversal.

### Table 14. Four extrema definitions

| Method | Definition | Causal online? | Delay/look-ahead | Scale control |
|---|---|---|---|---|
| Centered fixed window | Point is min/max over h samples on both sides | No | h future samples | Time/sample width h |
| Trailing fixed window | Current or prior point is min/max over last h samples | Yes | No future data, but one-sided | Time/sample width h |
| Peak prominence | Peak height above surrounding contour | Usually retrospective unless constrained | Depends on search window | Price prominence plus optional width |
| Directional Change | Running extreme confirmed after opposite move theta | Yes at confirmation | theta price reversal | Relative price threshold theta |

TradingView's ZigZag documentation makes the closely related confirmation issue explicit: a deviation threshold determines reversal and the last line remains provisional until reversal [46]. A threshold-based ZigZag is therefore visually clear but can appear to "repaint" its last leg if provisional and confirmed points are not separated.

### Table 15. Which method is better for each objective?

| Objective | Better default | Reason | Required safeguard |
|---|---|---|---|
| Exact historical h-bar trough | Centered fixed window | It matches the target definition exactly | Never trade on the label timestamp |
| Online amplitude-significant trough | DC | Confirmation is causal and scale is in price units | Execute only at/after confirmation |
| Detect microstructure records in last N trades | Trailing window | Simple and causal | It is not a two-sided trough |
| Compare assets with unequal trading intensity | DC or volatility-normalized prominence | Avoids fixed event density | Normalize theta by spread/volatility |
| Preserve all small wiggles | Fixed small window | High temporal resolution | Expect noise and dependence |
| Compress quiet periods | DC | No events until meaningful price reversal | Monitor long censoring gaps |
| Interpret visual chart turns | Prominence/ZigZag | Direct shape control | Freeze confirmed pivots |
| Predict next-trade side after a trough | Neither alone | Detection is not prediction | Conditional outcome test |

Harding and Pagan's turning-point work illustrates the general principle: an extrema algorithm embodies duration and censoring rules, so its detected cycles follow the definition rather than revealing a unique natural truth [54].

### Table 16. Fair head-to-head experiment for the lab

| Step | DC label | Fixed-window label | Comparison metric |
|---:|---|---|---|
| 1 | Confirmed trough at time t_c; true low at t_e | Centered h-trade or h-second low at t_e | Event matching within tolerance |
| 2 | Signal becomes available at t_c | Label becomes available at t_e+h | Availability-adjusted delay |
| 3 | Match extrema one-to-one | Match extrema one-to-one | Precision, recall, F1 |
| 4 | Measure prominence and subsequent move | Same measurement | Common economic target |
| 5 | Evaluate next-trade buy and k-trade return from availability time | Same | No-look-ahead alpha |
| 6 | Sweep theta and h only inside training folds | Same | Nested out-of-sample score |
| 7 | Charge maker/taker, spread, slippage | Same | Net PnL and implementation shortfall |

For the lab's existing trough result, the critical comparison is not overlap with a visually pleasing low. It is whether a DC-confirmed trough, observed causally, raises the 53.9% next-trade buy probability or improves net expectancy relative to the same fixed-window signal evaluated at its true availability time.

## 5. DC plus Hawkes: established components, novel coupling

### 5.1 What is established

A Hawkes process represents current event intensity as a function of past events. Its immigration-birth construction separates exogenous immigrants from recursively generated offspring [22]. If branching ratio eta is below one, expected descendants are finite and the process is stationary under the standard linear assumptions [22].

Bacry, Mastromatteo, and Muzy describe Hawkes models as multivariate point processes widely used in high-frequency finance and show how marks can represent trade volume [21]. Achab, Bacry, Muzy, and Rambaldi model market, limit, cancel, and price-moving order-book events with an 8- or 16-dimensional kernel matrix; its entries quantify direct triggering between event types [24].

### Table 17. Evidence boundary for DC-Hawkes

| Claim | Evidence status | Consequence |
|---|---|---|
| Trades and book events self-excite | Established Hawkes literature | Model event intensity |
| Branching ratio below 1 is subcritical | Established under standard linear Hawkes assumptions | Lab n=0.276 is stable, not unclustered |
| Marks can include volume or side | Established | Add trade side, size, book imbalance |
| Multivariate kernels can encode cross-excitation | Established | Separate buy/sell/DC event types |
| DC provides threshold event timestamps | Established DC literature | Build event channels at multiple theta |
| DC confirmation changes Hawkes intensity | Not established by located direct study | Test, do not assert |
| Hawkes state predicts overshoot completion | Not established | Pre-register survival hypothesis |
| DC-Hawkes strategy produces PnL | No direct standard result located | Require lab backtest |

Hardiman and Bouchaud interpret n as the mean offspring count; n>1 may explode, while n<1 is stationary [23]. The lab's n=0.276 therefore implies an expected total cluster multiplier `1/(1-n)=1.381` and expected descendants per immigrant `n/(1-n)=0.381`, under that fitted univariate model. It does not imply that 27.6% of every observed burst is mechanically caused by one prior trade without model qualification.

### Table 18. Proposed multivariate event channels

| Channel | Event timestamp | Mark vector | Research question |
|---|---|---|---|
| Aggressive buy trade | Trade time | size, price impact, burst position | Does a DC trough raise buy intensity? |
| Aggressive sell trade | Trade time | size, price impact, burst position | Does a crest raise sell intensity? |
| Upward DC confirmation | Confirmation time | theta, delay, overshoot-so-far | Does confirmation excite buy trades? |
| Downward DC confirmation | Confirmation time | theta, delay, overshoot-so-far | Does confirmation excite sell trades? |
| Confirmed trough | Confirmation time, with true-low metadata | rebound theta, L2 imbalance | Does the lab's 53.9% result survive causally? |
| Confirmed crest | Confirmation time, with true-high metadata | decline theta, L2 imbalance | Is the null sell result unchanged? |
| L2 depletion/replenishment | Book sample time | top-k depth, slope, spread | Is price movement liquidity-driven? |
| Burst start/end | First/last trade in 1s cluster | count, side decidedness | Does excitation resolve before DC? |

This is a proposed architecture. It uses marks and event types in ways supported by Hawkes methodology, but the DC-specific channels are the lab's construction.

### Table 19. Falsifiable DC-Hawkes hypotheses

| ID | Hypothesis | Primary statistic | Null |
|---|---|---|---|
| H1 | Buy intensity rises after a confirmed trough | Kernel mass trough -> buy | 0 |
| H2 | Crest -> sell excitation is weaker than trough -> buy | Difference in kernel norms | 0 |
| H3 | Branching falls after large-theta confirmation | State-conditioned n | No difference |
| H4 | Early burst decidedness predicts eventual DC direction | AUC/log loss uplift | No uplift |
| H5 | High excitation shortens time to next DC | Survival coefficient | 0 |
| H6 | High excitation lengthens overshoot in same direction | OS/theta conditional mean | No difference |
| H7 | L2 imbalance mediates trough -> buy effect | Coefficient attenuation | No mediation |
| H8 | Cross-scale DC cascades produce excitation beyond trades | Likelihood gain versus trade-only Hawkes | No gain |

Achab et al. note that kernel matrices can be read as Granger-causal relationships within the fitted event system, but that is model-based predictive causality, not structural economic causation [24]. Report kernel norms, likelihood improvement, residual diagnostics, and stability rather than calling every positive kernel a market mechanism.

## 6. Measured DC trading strategies

The strategy literature proves that DC can be embedded in profitable backtests. It does not prove that DC is the source of those profits. Many systems combine DC with genetic programming, HMM regime detection, portfolio optimization, dynamic thresholds, or meta-learning. Those additions can dominate the event representation.

### Table 20. Master strategy evidence table

| Study | Market/sample | Design | Reported result | Costs/OOS | Evidential caution |
|---|---|---|---|---|---|
| Aloud DCT1, 2015 | EUR/USD, one-year test | DC trading rules | 6.2% return | Spread included per thesis summary | Secondary-source performance |
| Gypteau, Otero, Kampouridis, 2015 | 4 daily equity/index datasets; 1,000 train, 500 test days | Multi-threshold GP | GP test profit higher in all 4; uplift 0.55%-7.31% | Holdout yes; costs not found | Only 4 datasets |
| Voicu, 2012 | 6 FX pairs, 2007-Mar. 2012 | Countertrend DC portfolio | 35.16%; Sharpe 4.83 | Some cost treatment; no clean untouched OOS | MSc dissertation, many parameters |
| Kampouridis and Otero, 2016/17 | 255 datasets, 6 FX pairs | Single/multi-threshold DC plus GA | GBP/JPY tick DC+GA mean daily 0.073 | Rolling tests; execution detail limited | Evolutionary search risk |
| Bakhach TSFDC, 2018 | 8 FX pairs, 24m train + 1m test rolling | Forecast DC direction | -4.93% to 41.87% | Bid/ask spread; no direct fee/slippage | Mixed pair results |
| Ao and Tsang, 2019 | 5 daily indices, 2009-2013 | Long-only confirmation/OS rules | Mean 5.08%-17.45% | No clean OOS/costs | Buy-and-hold far higher |
| Wu and Han, 2023 | 8 FX tick pairs, 2019-2020 | Improved DC + HMM | Mean 58.76%; MDD 3.53% | Rolling split; costs ignored | Long-only and liquidity assumptions |
| Razmi and Barak, 2024 preprint | 50 Binance futures, minute data | Adaptive DC + meta-learning | 445.98%; DD -29.91%; Sharpe 1.34 | Walk-forward; costs unclear | Preprint, model complexity |
| Alpha Engine, 2017 | 23 FX rates, 8 years, per thesis summary | Multi-scale DC risk framework | 21.34%; daily MDD 0.71%; Sharpe 3.06 | Direct abstract lacks details | Verify full paper/execution |

The DCT1 and Alpha Engine values above come from Bakhach's detailed literature review [10]. The Alpha Engine SSRN abstract establishes the named authors and intrinsic-time design but does not itself expose the performance table [49].

### Table 21. TSFDC pair-level outcomes

| Pair | Down return | Down MDD | Down win rate | Up return | Up MDD | Up win rate |
|---|---:|---:|---:|---:|---:|---:|
| EUR/CHF | 9.13% | -19.4% | 0.66 | 4.83% | -21.1% | 0.64 |
| GBP/CHF | 10.82% | -14.0% | 0.66 | 12.07% | -13.8% | 0.67 |
| EUR/USD | -1.46% | -10.5% | 0.56 | 0.67% | -9.1% | 0.60 |
| GBP/AUD | 9.02% | -6.4% | 0.64 | 4.59% | -6.5% | 0.63 |
| GBP/JPY | -2.72% | -7.8% | 0.60 | -4.93% | -7.7% | 0.59 |
| NZD/JPY | 26.98% | -5.9% | 0.65 | 26.37% | -6.5% | 0.66 |
| AUD/JPY | 12.09% | -6.9% | 0.67 | 15.40% | -7.2% | 0.67 |
| EUR/NZD | 41.87% | -7.0% | 0.69 | 41.22% | -7.2% | 0.69 |

The study used eight one-minute FX series, an STheta of 0.10%, an arbitrarily fixed BTheta of 0.13%, and seven monthly tests after 24-month rolling training windows [10]. It modeled bid/ask spread but omitted direct fees and slippage [10]. The negative EUR/USD and GBP/JPY outcomes are as important as the 41% winners [10].

### Table 22. Wu and Han's ITA pair results

| Pair | Fixed threshold return | Optimized threshold return | IDC return | ITA return | ITA MDD |
|---|---:|---:|---:|---:|---:|
| EUR/GBP | -23.96% | -10.54% | 35.97% | 58.01% | 6.03% |
| EUR/JPY | -24.18% | -16.65% | -0.02% | 18.25% | 6.37% |
| EUR/USD | -7.58% | -6.99% | 31.75% | 137.47% | 1.03% |
| CHF/JPY | -20.44% | -13.20% | negative | 0.26% | 0.53% |
| EUR/CHF | negative | negative | negative | 1.47% | 5.41% |
| USD/CHF | negative | negative | positive | 57.06% | 4.16% |
| USD/JPY | negative | near flat | positive | 121.69% | 1.96% |
| USD/CAD | negative | negative | positive | 75.86% | 2.77% |
| Mean | -24.36% | -10.47% | 16.89% | 58.76% | 3.53% |

The exact ITA returns and averages are reported at [8]. The model uses an improved DC threshold selected in `[0.0003, 0.003]`, a decay parameter in `[0.1, 1]`, a two-state HMM, and two-month rolling windows with one-month strides [8]. Costs were explicitly ignored because the experiment targeted method validation [8].

### Table 23. Genetic-programming and simple-rule results

| Study/market | Comparator | DC result | Relative result |
|---|---:|---:|---:|
| Gypteau Barclays | Fixed DC profit 3,007.55 | GP profit 3,663.47 | +4.67% reported uplift |
| Gypteau Marks & Spencer | 149,501.30 | 150,832.33 | +0.55% |
| Gypteau NASDAQ | 254,450.72 | 262,344.39 | +4.93% |
| Gypteau NYSE | 1,048,095.45 | 1,073,190.19 | +7.31% |
| Ao/Tsang TA1 | Four parameter sets | Mean 5.91%-17.45% | Below mean buy-and-hold 83.15% |
| Ao/Tsang TA2 | Four parameter sets | Mean 5.08%-14.48% | Usually below TA1 |

Gypteau et al. used 1,000 training days, 500 test days, and 30 GP runs per dataset [53]. The test profits are reported at [53]. Ao and Tsang used daily closes from January 2, 2009 to November 1, 2013, selected theta values 0.05 and 0.10 relatively arbitrarily, and found no universal best parameter set [12]. Their underlying indices returned 47.63% to 167.45% over the period [12].

### Table 24. Adaptive crypto preprint: performance versus threshold choice

| Model | Return | Maximum drawdown | Profit factor | Sharpe | Sortino | Longest drawdown |
|---|---:|---:|---:|---:|---:|---:|
| Static theta=0.01 | 63.19% | -47.87% | 1.11 | 0.59 | 0.81 | 261 days |
| Static theta=0.02 | -30.43% | -56.14% | 1.02 | 0.11 | 0.15 | 458 days |
| Static theta=0.04 | 45.23% | -50.50% | 1.11 | 0.53 | not shown here | not shown here |
| Multi-asset baseline | 31.25% | -56.31% | 1.09 | 0.46 | 0.63 | not shown here |
| BTC baseline | 75.96% | -37.90% | 1.18 | 0.63 | 0.94 | not shown here |
| Combined meta-learning | 445.98% | -29.91% | 1.27 | 1.34 | 1.94 | 156 days |

Razmi and Barak use Binance futures minute data for 50 high-market-cap cryptocurrencies, with a main January 2022-January 2024 test and rolling train/test windows [11]. The static-threshold divergence and meta-learning result are reported at [11]. This is the closest market analogue to CRVUSDT, but it is a preprint and the available evidence does not establish realistic execution costs.

### Table 25. Voicu portfolio evidence

| Element | Reported value |
|---|---:|
| FX pairs | 6 |
| Period | Jan. 1, 2007-Mar. 30, 2012 |
| Thresholds | 0.05%, 0.10%, 0.22%, 0.56%, 0.96%, 2.00% |
| Pair-threshold strategies | 36 |
| Initial allocation per strategy | 100,000 units |
| Rebalancing | Monthly after 2007 |
| Rolling optimization window | 12 months |
| Cumulative return | 35.16% |
| Annualized Sharpe | 4.83 |
| Annualized Sortino | 153.72 |
| Monthly reallocation loss | 0%-1.52% |

The sample, thresholds, and portfolio construction are reported at [19]. Voicu considered transaction costs and reported the cumulative and risk-adjusted metrics at [19]. The strongest caveats are averaged cross-pair scaling parameters, many interacting parameters, and no untouched final holdout [19].

### Table 26. Evidence quality grades

| Study | Holdout or rolling OOS | Costs | Multiple assets | Negative cases visible | Grade |
|---|---|---|---|---|---|
| Gypteau GP | Yes, 500-day test | Not established | 4 | Comparators, but all GP positive | B- |
| TSFDC | Rolling 24m/1m | Spread only | 8 FX | Yes | B- |
| Wu/Han ITA | Rolling windows | No | 8 FX | Yes in baselines | C+ |
| Ao/Tsang | No clean split | No | 5 indices | Yes | C |
| Voicu | Rolling optimization, no untouched holdout | Partial | 6 FX | Limited | C+ |
| Alpha Engine | Unclear in accessible primary evidence | Unclear | 23 FX | Unclear | C |
| Adaptive crypto | Walk-forward | Unclear | 50 futures | Yes | C+ |
| DCT1 | One-year test per secondary source | Spread | EUR/USD | Unclear | C |

These grades are this report's assessment, not source ratings. The probability-of-backtest-overfitting framework exists precisely because selecting the best configuration from many trials can make the winner's out-of-sample-looking Sharpe unreliable [28].

## 7. DC as event geometry versus alpha source

### 7.1 The honest hierarchy of claims

DC's strongest evidence concerns representation: deterministic event segmentation, cross-threshold scaling, and adaptive event rates. Evidence weakens as claims move toward conditional forecasting and weakens again when converted to executable PnL.

### Table 27. Claim hierarchy

| Level | Claim | Evidence | Confidence |
|---:|---|---|---|
| 1 | DC deterministically partitions a price path at theta | Formal definition | Very high |
| 2 | Event counts and durations scale with theta in FX | 13 pairs, 5 years | High for that sample |
| 3 | Mean overshoot is approximately theta | Cross-pair empirical average | Moderate-high as a null |
| 4 | NCA can identify some turns before full confirmation | Large EUR/USD proof of concept | Moderate |
| 5 | A DC state predicts next-trade side | Asset- and target-specific | Unknown for lab until tested |
| 6 | A DC entry rule earns gross PnL | Mixed backtests | Low-moderate |
| 7 | A DC strategy earns robust net live alpha | Not established generally | Low |

The original authors themselves frame the scaling laws as a foundation with possible forecasting and trading applications, not as demonstrated alpha [1]. Their warning about small-threshold transaction costs is directly relevant to high-turnover perpetual futures [1].

### Table 28. Alpha failure modes and controls

| Failure mode | How it creates false alpha | Required control |
|---|---|---|
| Extremum backdating | Enters at a price known only later | Execute at confirmation or nowcast time |
| Threshold mining | Chooses theta with best realized PnL | Nested training selection |
| Cross-scale duplication | Treats correlated theta events as independent | Clustered inference by time/event family |
| Centered-label leakage | Uses future bars in features or entry | Purge and embargo overlapping labels |
| Spread omission | Converts gross continuation into fake net edge | Bid/ask execution simulator |
| Taker-fee omission | Penalizes small theta most | Exact Binance fee schedule by account tier |
| Slippage omission | Ignores depth during bursts | L2 replay with market impact |
| Funding omission | Biases longer holding periods | Timestamped funding cash flows |
| Regime cherry-pick | Selects a trending 48h interval | Walk-forward across 90 days and coins |
| Multiple testing | Winner's curse over many targets/features | Deflated Sharpe/PBO and family-wise reporting |
| Overlapping trades | Inflates t-statistics | Event-clustered bootstrap or nonoverlap |
| Survivorship | Uses currently active coins only | Declare universe construction |

Harvey, Liu, and Zhu argue that conventional `t > 2` is inadequate after extensive factor search and suggest a newly discovered factor should exceed 3.0 [56]. Cederburg et al. show that seemingly attractive volatility-managed strategies can degrade substantially out of sample and suffer from structural breaks [50]. Those warnings apply even more strongly to a multi-threshold, multi-feature DC search.

### Table 29. Threshold construction for CRV, BICO, HOME, and BEAT

| Threshold family | Formula | Benefit | Risk |
|---|---|---|---|
| Fixed percentage | `theta in {1,2,4,8,16,32} bp` | Direct scaling-law comparison | Different event rates by coin/regime |
| Spread multiple | `theta=k*median spread` | Ensures move exceeds friction | Spread changes abruptly |
| Volatility normalized | `theta=k*sigma_1m` | Similar event frequency across regimes | Uses estimated physical-time volatility |
| Tick multiple | `theta=k*tick_size/mid` | Respects price discreteness | Too small for net trading |
| Event-rate targeted | Choose theta for N events/day | Comparable sample sizes | Theta itself becomes regime dependent |
| Hybrid floor | `max(k*spread, q*sigma, m*tick)` | Avoids microstructure noise | More parameters |

Petrov, Golub, and Olsen find that DC volatility estimates depend materially on the chosen threshold and that price discreteness makes small thresholds unstable; larger thresholds reduce this sensitivity [17]. The lab should therefore publish both fixed-theta laws and an execution-aware hybrid threshold, not substitute one for the other.

## Synthesis

DC, fixed-window extrema, nowcasting, Hawkes processes, and strategy optimizers address different layers. DC supplies geometry, fixed windows supply a retrospective time-local label, nowcasting estimates whether a provisional extreme has completed, Hawkes models event intensity, and trading systems map those features into positions. Combining them is valuable only if each layer is evaluated against its own null.

### Table 30. Cross-cutting comparison

| Approach | Mechanism | Scope | Time horizon | Main strength | Main trade-off | Evidence base |
|---|---|---|---|---|---|---|
| GDO scaling laws | Cross-threshold power relations | Market geometry | Multi-scale | Quantitative null benchmarks | Historical FX constants may not transfer | Broad FX sample |
| DC confirmation | Reversal theta from running extreme | Online extrema | Event time | Causal and amplitude-defined | Surrenders theta before confirmation | Deterministic |
| Centered window | Compare both sides over h | Retrospective extrema | Fixed horizon | Exact h-local label | Future look-ahead | Deterministic |
| NCA nowcasting | aTMV plus Below Max | Earlier turn recognition | Within DC run | Reduces confirmation delay when correct | False early calls | EUR/USD proof of concept |
| Hawkes | Conditional event intensity | Clustering and cross-excitation | Subsecond to kernel horizon | Models endogenous bursts | Model misspecification and stability | Mature HFT literature |
| GP/HMM/meta-learning | Optimize mapping from state to action | Trading alpha | Strategy-specific | Captures nonlinear regimes | Overfitting and opaque attribution | Mixed backtests |
| Execution simulator | Bid/ask, fee, depth, funding | Net monetization | Trade holding period | Converts signal to realizable PnL | Requires accurate replay | Essential engineering |

The non-obvious tension is that DC's main benefit, discarding physical time, removes information that the lab already knows is valuable: burst duration, early decidedness, trade-arrival clustering, and time-varying liquidity. The right model should not choose intrinsic time instead of physical time. It should maintain both clocks. A DC event ledger can index geometric state while Hawkes intensity, elapsed seconds, burst phase, and L2 imbalance remain features.

A second tension concerns trough asymmetry. The lab sees a cleaner buy signal after troughs than a sell signal after crests. A symmetric DC algorithm will generate symmetric labels by construction, but the conditional market response need not be symmetric. Pooling upward and downward events would erase the finding. Estimate separate trough->buy and crest->sell channels at every theta.

A third tension is between the one-threshold overshoot average and strategy timing. Continuation traders enter only after the confirmation move; contrarians would prefer the true extreme but cannot know it in real time. NCA occupies the middle and should be scored on both false-nowcast cost and price saved relative to confirmation. Its objective should be economic utility, not precision alone.

## APPLICATION TO OUR LAB

The ranked plan below prioritizes experiments that use existing data, answer a sharp question, and minimize model risk. "Expected value" combines probable information gain, engineering effort, and chance of producing implementable improvement. It is not a forecast of trading profit.

### Table 31. Ranked experiments by expected value

| Rank | Experiment | Expected value | Why now | Deliverable |
|---:|---|---|---|---|
| 1 | Multi-threshold DC event ledger on 425K mid-prices | Very high | Foundational and cheap | Immutable confirmed/provisional event table |
| 2 | Trough/crest causality re-test | Very high | Directly challenges 53.9% versus 51.8% result | Availability-correct conditional probabilities |
| 3 | Overshoot geometry replication | Very high | Tests the core external law | OS/theta, total/theta, time and tick ratios by coin |
| 4 | DC versus fixed-window matched extrema | High | Resolves detector question empirically | Precision/recall, delay, next-trade uplift |
| 5 | Execution-aware continuation baseline | High | Determines whether geometry survives friction | Net expectancy by theta and order type |
| 6 | Burst-assisted NCA | High | Early decidedness 0.445 exceeds late 0.399 | Timeliness/precision frontier |
| 7 | State-conditioned Hawkes | Medium-high | Existing n=0.276 and 587,865 trades | Kernel matrix by DC phase and direction |
| 8 | Cross-coin scaling-law panel | Medium-high | 90 days across four coins | Exponents, confidence intervals, stability |
| 9 | Cross-scale cascade features | Medium | Uses nested theta structure | Larger-theta transition prediction |
| 10 | Strategy optimizer | Low until ranks 1-9 pass | Highest overfit risk | Purged walk-forward net PnL |

### 8.1 Rank 1: build the ledger correctly

Store every price observation with `state`, `theta`, running extreme, provisional extreme time, confirmation time, confirmation price, extreme price, overshoot start/end, elapsed seconds, trade count, and whether the event remains provisional at sample end. Keep event records append-only after confirmation. Never mutate a confirmed peak or trough.

### Table 32. Exact event-ledger schema

| Field | Definition | Availability |
|---|---|---|
| coin | CRV, BICO, HOME, BEAT | Immediate |
| theta_id | Fixed threshold identifier | Predefined |
| state_before | Upward or downward run | Immediate |
| extreme_px | Running high/low | Provisional until confirmation |
| extreme_ts | Timestamp of running extreme | Known as candidate; final only later |
| confirm_px | First price crossing opposite theta | At confirmation |
| confirm_ts | First crossing timestamp | At confirmation |
| dc_size | Extreme-to-confirmation move | At confirmation |
| dc_seconds | Extreme-to-confirmation elapsed time | At confirmation |
| dc_trades | Trades in confirmation segment | At confirmation |
| os_size | Continuation beyond previous confirmation | At next confirmation |
| os_seconds | Overshoot duration | At next confirmation |
| os_trades | Overshoot trade count | At next confirmation |
| spread_at_confirm | Best ask minus best bid | At confirmation |
| depth_imbalance | Top-k bid/ask depth measure | At L2 sample |
| burst_phase | Start, early, late, end | As trades arrive |
| hawkes_intensity | Fitted conditional intensity | Online model estimate |

The formal recursion in Chen and Tsang should be the unit-test reference [7]. Validate the implementation with synthetic paths containing equal highs/lows, one-tick gaps, threshold equality, missing samples, and terminal provisional legs.

### 8.2 Ranks 2-4: evaluate labels at their true availability

For each theta and coin, calculate:

1. `P(next trade is buy | confirmed trough at t_c)`.
2. `P(next trade is sell | confirmed crest at t_c)`.
3. The same outcomes at the historical extreme time only as a non-tradable diagnostic.
4. Incremental log loss and Brier score over unconditional side probability.
5. Net return from confirmation after spread and fees.
6. Matched-extremum overlap with centered windows over trades, seconds, 1m bars, and 5m bars.

### Table 33. Minimum feature set for each DC event

| Family | Features | Rationale |
|---|---|---|
| Geometry | theta, DC/theta, OS/theta, total/theta | Replicate scaling structure |
| Timing | seconds since extreme, since prior event, clock-of-day | Preserve physical clock |
| Activity | trades in segment, arrival CV, burst count | Connect to electron-cloud clustering |
| Direction | buy share, signed volume, early/late decidedness | Test trough/crest asymmetry |
| L2 | spread, imbalance, slope, depletion, replenishment | Distinguish demand from thin liquidity |
| Hawkes | total intensity, buy/sell intensity, branching state | Measure endogenous excitation |
| Cross-scale | smaller/larger theta states, event cascade depth | Intrinsic-time hierarchy |
| Risk | realized volatility, funding proximity, liquidation proxy | Perpetual-specific conditions |

The lab's 96.6% candle-trade identity is useful for reconciliation, but event generation should use the highest-fidelity causal mid-price stream. Klines can support longer-horizon regime features and cross-coin replication; they should not replace the 425K mid-price samples for event timestamps.

### 8.3 Rank 3: replication outputs

For each coin and theta, fit the 12 laws in log space, publish slope, intercept-derived C, standard error, adjusted R-squared, curvature test, and the usable threshold range. Do not call the candidate arrival exponent 1.21 a power law until distributional tests support it. GDO expressly distinguish scaling relations between averages from power-law distributions [1].

The key ratios are not only means. Publish median, interquartile range, 90th/99th percentiles, and survival curves for `OS/theta`; condition them on side, volatility, spread, Hawkes intensity, burst decidedness, and L2 imbalance. The mean-one law can coexist with a large mass near zero and a heavy right tail, which would have very different trading implications.

### 8.4 Ranks 5-6: continuation and burst-assisted nowcasting

The baseline continuation strategy should enter at the first executable quote after confirmation, not at the extreme or theoretical crossing. Compare market entry, passive entry with a timeout, and no-trade when spread exceeds a threshold. Exits should include fixed `1 theta`, conditional median overshoot, trailing reversal, and time stop.

For burst-assisted NCA, preserve Tsang's semantics: a call before the true extreme is incorrect. Add early burst decidedness, signed volume, L2 imbalance, and Hawkes intensity to a simple regularized model. Measure the price saved versus full confirmation and the loss caused by false calls. A model that calls every provisional pullback can have attractive timeliness and unusable PnL.

### Table 34. Go/no-go gates before strategy optimization

| Gate | Minimum requirement | Failure action |
|---|---|---|
| Implementation | Synthetic and replay unit tests all pass | Fix ledger; stop |
| Geometry | Stable law fits over a declared theta range | Restrict range or reject transfer |
| Trough uplift | Positive OOS log-loss/Brier uplift versus base | Keep DC as geometry only |
| Crest asymmetry | Report separately; no forced symmetry | Do not short on crest alone |
| Overshoot | Net expectancy positive after full friction | Reject continuation trading |
| Nowcasting | Economic utility beats full confirmation | Retain confirmation baseline |
| Hawkes | Residual and stability diagnostics pass | Simplify event model |
| Cross-coin | Effect direction survives at least 3 of 4 coins | Treat as coin-specific |
| Multiple testing | Family-adjusted evidence and PBO acceptable | Reduce search space |
| Capacity | L2 replay supports target size | Cap or abandon |
| Final holdout | One untouched chronological block remains positive | No production deployment |

### Final recommendation

Implement DC immediately as a multi-scale event ledger and evaluation framework. Do not deploy an unconditional "confirmation then trade one-threshold overshoot" rule. The first production candidate should be narrower: a confirmed DC trough on CRVUSDT, filtered by early buy-side burst decidedness, favorable L2 imbalance, acceptable spread, and non-extreme Hawkes intensity. Its benchmark is the lab's existing 53.9% next-trade buy probability, evaluated from the causal confirmation timestamp.

If that combination fails to add out-of-sample information or net PnL, DC still has value: it provides amplitude-normalized event geometry, regime-adaptive sampling, and a common language linking trades, bursts, order books, and Hawkes excitation. That is a useful research infrastructure result, even when it is not alpha.

## References

1. *Patterns in high-frequency FX data: discovery of 12 empirical ...*. https://www.sg.ethz.ch/publications/2011/glattfelder2011patterns-in-high-frequency/Patterns_in_high_frequency_FX_data_discovery_of_12_empirical_scaling_laws.pdf
2. *Nowcasting directional change in high frequency FX markets*. https://onlinelibrary.wiley.com/doi/full/10.1002/isaf.1552
3. *Developing sustainable trading strategies using directional ...*. https://www.computer.org/csdl/proceedings-article/big-data/2017/08258453/17D45WLdYRL
4. *Directional Changes: A New Way to Look at Price Dynamics | Springer Nature Link*. https://link.springer.com/content/pdf/10.1007/978-981-10-6427-2_4.pdf
5. *From the bird’s eye to the microscope: A survey of new stylized facts of the intra-daily foreign exchange markets*. https://www.finance.martinsewell.com/stylized-facts/Guillaume-etal1997.pdf
6. *The Hidden Constant of Market Rhythms: How $1-1/e$ Defines Scaling in Intrinsic Time*. https://arxiv.org/pdf/2511.14408
7. *Tsang Dc Definitions2021*. https://www.bracil.net/finance/papers/Tsang-DC_definitions2021.pdf
8. *Intelligent trading strategy based on improved directional change and regime change detection*. https://arxiv.org/pdf/2309.15383
9. *http://finance.martinsewell.com/stylized-facts/volatility/AndersenBollerslev1997b.pdf*. http://finance.martinsewell.com/stylized-facts/volatility/AndersenBollerslev1997b.pdf
10. *Phdthesis Amerbakhach Final*. https://repository.essex.ac.uk/23552/1/PhDThesis_AmerBakhach_Final.pdf
11. *(PDF) Adaptive Crypto Trading Using Directional Change and Meta-Learning*. https://www.researchgate.net/publication/387044437_Adaptive_Crypto_Trading_Using_Directional_Change_and_Meta-Learning
12. *Trading Algorithms Built with Directional Changes*. https://www.bracil.net/finance/papers/AoHan-DC_Trading-CiFEr-2019.pdf
13. *Making sure you're not a bot!*. https://www.econstor.eu/bitstream/10419/48828/1/665293259.pdf
14. *The Theory of Intrinsic Time*. https://arxiv.org/html/2406.07354v1
15. *Event prediction within directional change framework using a CNN-LSTM model | Neural Computing and Applications | Springer Nature Link*. https://link.springer.com/article/10.1007/s00521-022-07687-3
16. *Evolving Trading Strategies Using Directional Changes*. http://www.kampouridis.net/papers/DC-GA.pdf
17. *Instantaneous Volatility Seasonality of High-Frequency Markets in Directional-Change Intrinsic Time*. https://www.mdpi.com/1911-8074/12/2/54
18. *arxiv.org*. https://arxiv.org/pdf/0809.1040
19. *Voicu Dctrading Msc2012*. https://www.bracil.net/finance/papers/Voicu-DCTrading-MSc2012.pdf
20. *h Jl, ~^ ( ) = h { JL "> ) h { JL ) •*. https://www.dcscience.net/Hawkes-Biometrika-1971.pdf
21. *Hawkes processes in finance M*. https://arxiv.org/pdf/1502.04592
22. *Hawkes Models And Their Applications*. https://arxiv.org/pdf/2405.10527
23. *O X*. https://arxiv.org/pdf/1403.5227
24. *Analysis of order book flows using a nonparametric estimation of the branching ratio matrix*. https://arxiv.org/pdf/1706.03411
25. *Probabilistic CUSUM for change point detection – Sarem Seitz*. https://sarem-seitz.com/posts/probabilistic-cusum-for-change-point-detection.html
26. *Tick Imbalance Bars – Cleaner Signals for Swing Traders*. https://trendsandbreakouts.com/tick-imbalance-bars
27. *Volume Imbalance, Uncertainty Zones, and a Full MT5 EA - Medium*. https://medium.com/%40jsgastoniriartecabrera/the-worst-kept-secret-of-hft-volume-imbalance-uncertainty-zones-and-a-full-mt5-ea-1b06228cd82e
28. *THE PROBABILITY OF BACKTEST OVERFITTING - David H. Bailey*. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
29. *THE PROBABILITY OF BACKTEST OVERFITTING*. https://carmamaths.org/jon/backtest2.pdf
30. *Microstructure Essentials: The Volatility Signature Plot*. https://themicrostructurelab.substack.com/p/microstructure-essentials-the-volatility
31. *Information-driven bars for financial machine learning: imbalance bars*. https://medium.com/data-science/information-driven-bars-for-financial-machine-learning-imbalance-bars-dda9233058f0
32. *21 Factor Zoo and Multiple Testing – Applying Tidy Finance ...*. https://mikenguyen13.github.io/tidy_finance_vn/25_factor_zoo_and_multiple_testing.html
33. *Harding-Pagan Bry-Boschan Cycle Dating Calculator*. https://metricgate.com/docs/harding-pagan-bry-boschan
34. *The probability of backtest overfitting - scispace.com*. https://scispace.com/pdf/the-probability-of-backtest-overfitting-2ql2xutke7.pdf
35. *Perpetual Futures Microstructure: Funding, Liquidations, and ...*. https://decentralised.news/perpetual-futures-microstructure-funding-liquidations-and-price-dislocations-professionals-exploit-2026
36. *Order Flow and Cryptocurrency Returns - efmaefm.org*. https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2025-Greece/papers/OrderFlowpaper.pdf
37. *Unsupervised Change Point Detection and Trend Prediction for ...*. https://ieeexplore.ieee.org/ielx7/6287639/9668973/09741807.pdf
38. *HMM-Based Market Regime Detection with RL for Portfolio ...*. https://www.cloud-conf.net/datasec/2025/proceedings/pdfs/IDS2025-3SVVEmiJ6JbFRviTl4Otnv/966100a067/966100a067.pdf
39. *Full article: Assessing the accuracy of directional forecasts*. https://www.tandfonline.com/doi/full/10.1080/00036846.2024.2393902
40. [Cryptocurrency Perpetual Futures and Swaps [v1] | Preprints.org](https://www.preprints.org/manuscript/202607.1592)
41. *Microstructure alpha: hierarchical learning and ... - Frontiers*. https://www.frontiersin.org/journals/blockchain/articles/10.3389/fbloc.2026.1811716/full
42. *The Probability of Backtest Overfitting*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
43. *Cryptocurrency market microstructure: a systematic literature ...*. https://link.springer.com/article/10.1007/s10479-023-05627-5
44. *(PDF) A Directional-Change Event Approach for Studying Financial Time Series*. http://researchgate.net/publication/228316274_A_Directional-Change_Event_Approach_for_Studying_Financial_Time_Series
45. *Nonparametric CUSUM change-point detection procedures based ...*. http://link.springer.com/article/10.1007/s00180-024-01598-8
46. *ZigZag — Library by TradingView — TradingView*. https://www.tradingview.com/script/bzIRuGXC-ZigZag/
47. *Zig Zag — TradingView*. https://www.tradingview.com/support/solutions/43000591664-zig-zag/
48. *Russell Reconstitution Effect Revisited by Zhan M. Onayev, Volodymyr M. Zdorovtsov :: SSRN*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID960727_code330853.pdf?abstractid=960727&mirid=1
49. *The Alpha Engine: Designing an Automated Trading Algorithm by Anton Golub, James Glattfelder, Richard B. Olsen :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2951348
50. *Cowy Manuscript*. https://repository.arizona.edu/bitstream/handle/10150/648508/COWY%20Manuscript.pdf?sequence=1
51. *find_peaks — SciPy v1.18.0 Manual*. https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html
52. *Volatility&#x02010;Managed Portfolios*. https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf
53. *kar.kent.ac.uk*. https://kar.kent.ac.uk/47345/1/Gypteau.pdf
54. *Dissecting the Cycle**. http://fmwww.bc.edu/RePEc/es2000/1164.pdf
55. *peak_prominences — SciPy v1.18.0 Manual*. https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.peak_prominences.html
56. *. . . and the Cross-Section of Expected Returns*. https://www.nber.org/system/files/working_papers/w20592/w20592.pdf
