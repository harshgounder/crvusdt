# When Altcoin-Perp Mean Reversion Survives Live Trading

## Executive Summary

- **Statistical Reversal Is Real But Usually Not Taker Alpha**: A 2026 matched walk-forward study found significant 15-minute reversal in **90% of 183 Binance pairs**, versus **2.7% of 187 US stocks and ETFs**, but the gross edge peaked near only **1.3 bp per trade** [9] -> treat price predictability and executable profit as separate hypotheses.
- **The 1-Hour Effect Survives, But It Is Weaker**: At 1-hour resolution, **58% of 169 eligible crypto pairs** remained significant after false-discovery-rate control; the negative coupling was about **-0.13** and faded toward zero by four hours [9] -> CRVUSDT 1h is within the plausible statistical horizon, but not necessarily the profitable horizon.
- **Low Liquidity Does Not Strengthen the Effect**: Reversal AUC was flat across ex-ante volume quintiles, while thin tapes attenuated the signal; brand-new microcaps were overrepresented among pairs without significance [9] -> do not assume CRV earns a larger fade premium simply because it is smaller or less liquid than BTC.
- **Visible Reversal Resembles Liquidity Compensation**: A 122-coin study models short-run loser-minus-winner returns as compensation for warehousing inventory, while a Binance BTC-perpetual experiment found filled maker orders had an average **-0.8 bp** five-second markout before rebates [3][5] -> the participant paid for absorbing the initiating market order may receive the premium; a late taker often pays to chase it.
- **Order Flow Helps, But Execution Determines Ownership**: Flow-driven moves had a **2.1 percentage-point** higher next-bar flip rate and AUC **0.540**, versus **0.519** after flow-opposed moves [9]. Yet a maker experiment needed a queue-aware contrarian model to earn **+0.71 bp per round trip**, and its authors warned the result was probably not scalable [5] -> order-flow conditioning is more defensible than another oscillator, but mainly for maker-quality execution.
- **Simple Regime Filters Are Not Confirmed**: The newest broad study found nearly flat AUC across volatility terciles, funding-rate terciles, volume quintiles, basis states, and the funding clock [9] -> ADX, realized-volatility percentile, and funding extremes should be tested as interactions, not adopted as universal thresholds.
- **CRV Has No Remaining Insider Vesting Cliff, But It Still Inflates**: Curve reports that all fixed allocations, including the final team vesting, finished in **August 2024**; ongoing LP emissions decline **16% each August**, and the displayed inflation rate is **4.96%** [11] -> remove generic "token unlock" alarms from the model, but retain scheduled emission dates and gauge changes as event features.
- **Curve Is Operational, Not Fully De-Risked**: The dashboard shows **$1.361B TVL**, **$3.45B 30-day DEX volume**, and **$1.30M 30-day revenue**, but a March 2026 LlamaLend oracle/vault attack caused about **822,475 crvUSD** of borrower losses [4][23] -> classify protocol-security events as jump regimes in which technical fades are suspended.
- **There Is No Credible Crypto-Specific Live-Death Base Rate**: The strongest related evidence is indirect: in a general PBO example, a four-parameter random-walk strategy showed an in-sample Sharpe of **1.27**, yet **53%** of OOS Sharpes were negative and PBO was **55%** [24]; in Taiwanese day trading, about **13%** made money net of fees in a typical year and fewer than **1%** outperformed consistently [21] -> use a preregistered live rejection rule rather than assuming either that backtest decay is normal or that more time will repair it.

**Bottom line:** Your negative paper expectancy is consistent with the literature. The most likely explanation is not that 1-hour reversal disappeared completely. It is that several correlated price transforms discovered a small directional effect whose gross value is below realistic two-sided execution cost, while regime selection and fill timing amplified the historical estimate.

## 2024-2026 Evidence: Statistical Reversal Is Not Taker Alpha

The strongest current evidence is unusually relevant to your setup. The 2026 study uses the 183 highest-volume Binance USDT spot pairs from January 1, 2025 through February 11, 2026, performs strictly OOS walk-forward estimation, and separately confirms that the effect replicates on Binance USDT-M perpetuals [9]. Its training and test windows contain 5,760 and 960 15-minute candles, respectively, with block-bootstrap inference and joint multiple-testing control [9].

| Edge family | Current empirical result | Costs included? | What it says about CRVUSDT 1h |
|---|---:|---|---|
| Previous-candle or streak fade | Mean crypto AUC **0.531**; 90% of 183 pairs significant at 15m. At 1h, 58% of 169 eligible pairs remained significant. Signal gone by about 4h [9] | Economic test compares gross edge with benchmark cost bands | Real statistical prior, but expected edge is small and weaker than at 15m |
| RSI / Williams %R | No reproducible 2024-2026 study located that isolates incremental after-fee alpha on altcoin perps | Generally absent from promotional backtests | Treat as nonlinear encodings of recent returns until incremental value is proven |
| Z-score / Bollinger fade | No current perp-wide, walk-forward, after-fee validation located | Generally absent | A band touch is not itself a reversal signal; Bollinger's own rules say closes outside bands are initially continuation signals [33] |
| Perpetual order-flow conditioning | Flip rate after flow-driven moves exceeded flow-opposed moves by **0.021**, with 95% CI **** [9] | Gross predictability; no profitable taker test | Promising conditioning variable, not evidence that a market order after the bar earns money |
| Daily global order flow | Across 84 spot cryptocurrencies, a 1 SD order-flow increase predicted **0.2% daily** and **0.9% weekly** returns [22] | Authors estimated 0.3%-0.5% realistic costs; a long-only forecast combination had 1.07% daily break-even cost [22] | Positive-flow continuation at daily horizons is not a 1h perp fade and may contradict it |
| Funding-rate level or extreme | Reversal AUC was flat across lagged funding terciles: **0.532, 0.537, 0.537** [9] | Funding itself is a cash flow; no directional net edge shown | Do not use extreme funding as a stand-alone price-fade trigger |
| Delta-neutral funding arbitrage | A 2025 study's highest historical outcome was **115.9%** for Drift XRP at 7x, Sharpe **15.85**, max drawdown **-1.92%** [14] | Stop-order slippage omitted; API history only | Potentially fee-clearing, but it is leveraged basis/carry, not directional mean reversion |

The decisive economic result is that no one of the 183 pairs cleared even an approximately **5 bp round-trip maker band**. The gross peak was about **1.3 bp**, while the study's benchmark taker band was **10-20 bp round trip** [9]. Those are spot benchmarks rather than a CRVUSDT account-specific futures cost study, so you should substitute your actual fee tier and fills. The magnitude gap is nevertheless too large to ignore.

RSI, z-score, Williams %R, and streak length are also not four independent discoveries. They compress overlapping information from the same recent price path. Testing many lookbacks, thresholds, exits, and regime combinations turns one weak latent reversal effect into a large multiple-testing search. Bollinger explicitly cautions that band tags are not signals [33], and that parameters must be adapted to the market and task [33].

**Decision-ready insight:** Keep one parsimonious price-fade baseline. Any oscillator must beat that baseline on the same trades, at executable prices and after multiple-testing correction. A higher historical win rate is not enough.

## Market Makers Capture the Premium; Takers Pay the Selection Bill

The inventory explanation is plausible but must be stated carefully. A 2025 liquidity-provision study uses 5-minute data from 2017-2022. It started with 1,174 coins, retained 176 with enough history, removed 54 with more than 20% missing observations, and analyzed **122 cryptocurrencies** [3]. Its loser-minus-winner strategy treats past returns as a proxy for market-maker inventory: after investors sell and price falls, a market maker is long unwanted inventory and benefits if price partially reverses [3].

The reported mean gross reversal return was **0.720% per 5-minute interval**, with standard deviation **4.526%**, but the evidence does not supply a corresponding net-of-cost result [3]. That large gross figure should not be transferred directly to CRV. The study combines many assets, fragmented venues, and five-minute returns, while its main state variables are daily and lagged five days [3]. It supports a compensation mechanism more strongly than an executable retail strategy.

The 2025 "Market Maker's Dilemma" experiment shows why even the maker does not receive the premium automatically. It submitted **232,897** minimum-sized maker orders to the Binance USDT-margined BTC perpetual from February 12-19, 2024; **127,051** filled [5]. Filled orders with negative five-second returns were much more likely than fills followed by positive returns. Average expected markout was approximately **-0.8 bp**, improving to **-0.3 bp** after the best-tier rebate [5].

| Participant and decision | Economic position | Documented result | CRV implication |
|---|---|---:|---|
| Naive passive maker | Absorbs market orders without selection model | **-0.44 bp** per round trip after rebates; annualized Sharpe **-109.00** [5] | "Use limit orders" does not by itself solve the problem |
| Queue-aware contrarian maker | Quotes against prevailing order-book imbalance | **+0.71 bp** per round trip; Sharpe **+11.97** at chosen threshold [5] | A narrow maker edge may exist, but infrastructure and scalability matter |
| Late taker fading a completed bar | Crosses spread after the inventory transfer already occurred | No positive net result documented | Likely pays fees after much of the reversal has been competed away |
| Informed/aggressive taker | Trades before public-bar confirmation | May cause the move rather than fade it | Bar-close simulation cannot reproduce its informational advantage |

Historical adverse-selection evidence reinforces the mechanism. In 12 Bitfinex cryptocurrencies, adverse selection averaged about **10% of the effective spread**, ranging from **7% for BTC** to **13% for XMR** [10]. Higher adverse-selection cost predicted lower future liquidity and, at 60-minute resolution, lower future returns [10]. The sample is older, single-exchange data from August 2017 to June 2018, so it establishes a mechanism rather than a current CRV coefficient [10].

**Decision-ready insight:** If a CRV fade only works at the close or midprice but disappears with a one-tick delayed taker fill, the likely edge owner is the earlier liquidity supplier. Re-test post-only and taker implementations separately; never average them into one hypothetical execution model.

## Regime Filters That Can Actually Falsify a Fade

The broad proposition that momentum and reversal alternate across regimes is credible. A 2024 regime-switching crypto model explicitly defines three states from volatility and return quantiles [13]. What is not credible is treating a conventional threshold such as ADX 25, an RSI level, or the 90th realized-volatility percentile as universally validated for 1-hour altcoin perps.

The newest cross-sectional evidence is a useful counterweight to the usual low-volatility-range narrative:

| Proposed filter | 2024-2026 evidence | Recommended use |
|---|---|---|
| ADX | ADX measures direction-independent trend strength on a 0-100 scale, with a conventional 14-bar default [34]. No current altcoin-perp study located validates a fixed cutoff for after-fee fades. | Use continuous ADX and an ADX-change term. Estimate the interaction only on training data; do not assume 25 or 30 is optimal. |
| Realized-volatility percentile | Reversal AUC across volatility terciles was almost flat: **0.536 / 0.539 / 0.534** [9]. A liquidity-premium model instead found a 1 SD rise in realized variance increased gross premium by **0.056%** [3]. | Use volatility primarily for position sizing and jump exclusion. Test a U-shaped relationship rather than "low vol good." |
| Volume or liquidity | AUC was flat across volume quintiles, and the researchers conclude predictability did not live in thin pairs [9]. | Require minimum book depth and maximum spread. Do not select illiquidity as a source of alpha. |
| Funding extreme | Broad reversal results were flat across funding and funding-clock states [9]. | Use funding as carry/crowding cost and event context, not automatic directional reversal. |
| Perp basis | The effect was flat in lagged absolute basis even though reversal replicated on the perp tape [9]. | Disable on dislocations if execution deteriorates, but do not expect basis alone to improve hit rate. |
| UTC session | AUC peaked in active windows around **10:00-14:00 and 21:00 UTC** and weakened through the Asian morning [9]. | Test session-specific costs and depth. This may be an execution regime, not a return regime. |
| Order-flow direction | Flow-driven bars reversed more often; depth consumption itself did not matter, with pooled difference **-0.002**, 95% CI **[-0.007, 0.004]** [9]. | Prefer signed aggressor flow over coarse candle volume or a static depth flag. |

For CRV, define a regime as a vector rather than one indicator: trend strength, realized volatility, bid-ask spread, top-of-book depth, mark-index basis, funding, aggregate market direction, and an event flag. Estimate whether each variable changes the fade's conditional mean, not whether it makes the equity curve look smoother.

A practical rule is to separate ordinary high volatility from jumps. A liquid, two-sided high-volatility range can pay liquidity suppliers more; a protocol exploit, liquidation cascade, delisting, governance shock, or broad crypto trend can permanently move the conditional mean. In the latter state, RSI "oversold" is often merely a description of continuation.

**Decision-ready insight:** Your first regime model should be a small interaction model with preregistered variables, not a threshold stack. If ADX, volatility, and funding do not add OOS value over spread, market return, and order flow, remove them.

## CRV in 2026: Emissions, Protocol Recovery, and Event Risk

CRV's maximum supply is approximately **3.03B** [11]. The distribution and unlock state matter because "ongoing emissions" and "insider unlock" are economically different events.

| Allocation | Share | Tokens | 2026 status |
|---|---:|---:|---|
| Community emissions | **57.0%** | **1.879B** | Continues as gradual LP/gauge emissions |
| Core team | **26.4%** | **801M** | Fully vested |
| Early users | **5.0%** | **152M** | Fully vested |
| Community reserve | **5.0%** | **152M** | Fully unlocked |
| Investors | **3.6%** | **108M** | Fully vested |
| Employees | **3.0%** | **91M** | Fully vested |

The allocation figures come from Curve's Knowledge Hub [11]. About **1.3B CRV** entered through initial allocations with vesting, while most of the remaining **1.7B** is designed to be emitted to LPs over roughly 200 years [11]. The final team vesting ended in August 2024; no scheduled team, employee, or investor cliff remains [11]. Annual community emissions decline by **16% each August**, and the current documentation displays a **4.96% inflation rate** [11]. CRV can also be locked for one week to four years as veCRV, with weekly gauge votes directing newly minted CRV [11].

The protocol-health picture is mixed rather than simply "recovered." The dashboard snapshot shows:

| Curve metric | Displayed value | Interpretation |
|---|---:|---|
| TVL | **$1.361B**, up 7.4% over 30d [4] | Large continuing footprint, but not proof that pre-hack confidence fully returned |
| Active loans | **$45.47M** [4] | Lending adds revenue and oracle/vault risk |
| DEX volume | **$202.84M 24h**, **$3.45B 30d**, **$349.166B cumulative** [4] | Protocol remains operationally active |
| Fees | **$205,121 24h**, **$4.35M 30d** [4] | Real usage, but volatile |
| Revenue | **$26,779 24h**, **$1.30M 30d** [4] | Supports veCRV value capture, not necessarily spot-price stability |
| CRV market cap / price | **$587.54M / $0.38** [4] | Small enough for event-driven repricing |
| Token volume | **$86.17M 24h**, including **$45.25M CEX** and **$37.79M DEX** [4] | "Low liquidity" must still be measured from the Binance book, not inferred from capitalization |
| Locked or staked value | **$315.78M**, equal to 53.75% of market cap [4] | Locking reduces freely tradable supply but can concentrate governance and event sensitivity |

The July 30, 2023 Vyper compiler exploit stole about **$69M**. Hacken estimates losses after refunds at about **$20M**, with roughly **70% recovered**; Curve's own CRV/ETH pool lost **$24.2M** [25]. TVL fell nearly in half to **$1.5B** within one day [25]. This was an operational shock, not an ordinary oversold condition.

Nor did smart-contract event risk end in 2023. On March 2, 2026, a flash-loan/oracle attack on the sDOLA/crvUSD LlamaLend market hard-liquidated **27 borrowers** with about **10.907M crvUSD** debt and caused approximately **822,475 crvUSD** in borrower losses [23]. The vulnerable market was removed from the UI and deprecated; the postmortem recommends smoothing vault exchange rates and limiting per-block changes [23].

**Decision-ready insight:** CRV does not face a 2026 insider-unlock cliff. Its distinctive risks are continuous emissions, gauge incentives, high locked supply, protocol/security news, lending liquidations, and a modest market capitalization. Suspend price-only fades around those events rather than widening the z-score threshold.

## Why Backtests Die at Deployment

There is no defensible published statistic saying that a specific percentage of profitable retail crypto backtests die live. Studies usually observe traders, strategies, or token holders after selection; they do not observe the full denominator of private backtests that were tried and discarded. Quoting a universal crypto "failure rate" would therefore manufacture precision.

There are, however, strong adjacent base rates. Bailey and co-authors define the Probability of Backtest Overfitting, or PBO, as the chance that the in-sample-best configuration ranks below the median of tested configurations OOS [24]. In their random-walk example, only four optimized parameters on 1,000 daily observations generated an in-sample annualized Sharpe of **1.27** and an apparently reassuring probabilistic Sharpe statistic. Nevertheless, **53%** of OOS Sharpes were negative and PBO was **55%** [24].

Trader outcomes provide another caution, though not a crypto-specific estimate. Among roughly **360,000 Taiwanese day traders per year** from 1992-2006, about **13%-15%** earned positive abnormal returns net of commissions and transaction taxes in a typical year [21]. Fewer than **1%**, about 1,000 traders, outperformed consistently [21]. Prior winners did show persistence: the strongest group earned **49.5 bp gross and 28.1 bp net per day**, while traders with prior losses subsequently earned **-17.5 bp gross and -34.2 bp net** [21]. Skill exists, but it is rare and must survive costs repeatedly.

| Backtest-to-live failure channel | How it affects a 1h CRV fade | Required diagnostic |
|---|---|---|
| Multiple testing | Four indicator families, many lookbacks, thresholds, stops, exits, and filters create hundreds of implicit trials | Count every configuration; calculate PBO or Deflated Sharpe Ratio using all trials |
| Bar-close look-ahead | Signal uses the final 1h close but assumes a fill at that same close | Execute at next observable bid/ask after signal computation |
| Midprice and last-price bias | Thin-book last trade or mark price is treated as executable | Replay bid/ask or level-2 book; preserve side and latency |
| Missing round-trip costs | Fee, half-spread, impact, funding, and liquidation buffer are omitted or averaged | Attribute each component per fill |
| Cross-validation leakage | Overlapping labels and rolling indicators leak adjacent information | Purge and embargo overlapping intervals; use block bootstrap |
| Survivorship | Current Binance pairs are backfilled as though they were always tradable | Use point-in-time listings, contract changes, and delistings |
| Regime selection | A visually favorable range is chosen after seeing results | Freeze regime definitions before the final holdout |
| Paper-fill optimism | Post-only orders are counted as filled whenever price touches | Model queue priority, partial fills, cancellations, and adverse markout |

Your "single-digit to mid-teens trade-weighted OOS return" is not interpretable until converted into **net basis points per trade**, trade count, turnover, and per-trade standard deviation. A 12% cumulative result over many round trips can coexist with a gross edge of only a few basis points, which is precisely the zone where execution-model error reverses the sign.

**Decision-ready insight:** Negative paper trading is evidence, not an embarrassment to be optimized away. First determine whether the shortfall is caused by fill assumptions, costs, a changed return process, or sampling error. Only the last category justifies waiting without changing the model.

## A CRVUSDT 1h Validation and Abandonment Protocol

Use one frozen baseline: fade the sign of the prior completed 1h bar, with no oscillator. Add streak length, RSI, z-score, Williams %R, order flow, and regimes one block at a time. The question for each block is incremental net value, not stand-alone profitability.

| Stage | Frozen test | Pass condition | Failure interpretation |
|---|---|---|---|
| 1. Data integrity | Rebuild bars from trades; compare last, mid, mark, and index series | Signals and returns align only with information available at decision time | Bar construction or look-ahead problem |
| 2. Execution ladder | Same signals at mid, next bid/ask, actual taker fills, and realistic post-only fills | Edge survives at least one implementable route | If only mid survives, abandon the strategy, not merely the order type |
| 3. Cost ledger | Fee on both legs, realized spread, impact, funding, partial fills, and missed fills | Median and mean remain positive net of every component | Gross predictability is not economic alpha |
| 4. Incremental signals | Baseline, then one added family at a time | Added feature improves blocked OOS log loss and net return after trial correction | Oscillator is a redundant transform |
| 5. Regime interactions | ADX level/change, vol percentile, market trend, spread/depth, funding/basis, event flag | Same directional interaction in more than one non-overlapping holdout | Filter is sample selection |
| 6. Shadow live | Timestamp signal, order submission, acknowledgement, fill, and exit | Live minus replay difference stays inside preset tolerance | Infrastructure or queue model is wrong |
| 7. Stop decision | Apply a preregistered confidence and economic threshold | Continue only when plausible edge exceeds required net return | Prevents indefinite "measure then wait" behavior |

For abandonment, define the minimum economically useful mean net return per trade, `m`, before observing the next sample. Let live net returns be `x_i`, with mean `xbar` and block-bootstrap standard error `SE`. Abandon when the one-sided 95% upper confidence bound, `xbar + 1.645*SE`, falls below `m`. This is stricter and more useful than waiting until the mean is significantly below zero: it asks whether even an optimistic estimate can meet your required edge.

Plan sample size in basis points, not calendar months. Ignoring serial dependence, the number of trades needed for a one-sided 95% standard-error band of width `d` is approximately `(1.645*s/d)^2`, where `s` is per-trade standard deviation. If `s = 100 bp`, the band needs about **271 trades** to narrow to 10 bp and **1,083 trades** to narrow to 5 bp. Overlapping positions and clustered event losses require more; use a moving-block bootstrap rather than the independent-trade formula for the final decision.

Also add an immediate structural stop that does not wait for statistical significance: pause on protocol exploits, collateral-liquidation cascades, contract-rule changes, delisting warnings, or abnormal mark-index divergence. These are different data-generating states, not ordinary drawdowns.

**Decision-ready insight:** Do not abandon because the first few paper trades are negative. Abandon when the live upper confidence bound cannot clear your economic threshold, or when executable-price replay shows that the backtest edge never existed.

## Synthesis

| Strategy | Mechanism | Horizon and scope | Who can capture it? | Main trade-off | Evidence strength |
|---|---|---|---|---|---|
| Candle-sign or streak fade | Short-run price-sign reversal | Strongest at 15m; weaker but present at 1h; near zero by 4h | Statistically available to all; economically difficult for takers | Broad consistency versus tiny gross magnitude | High for direction, high against naive after-fee taker profit |
| RSI, z-score, Bollinger, Williams %R | Thresholded transforms of recent price path | Parameter-dependent; no current altcoin-perp-wide validation | Anyone, therefore easily crowded | Simplicity versus severe multiple-testing risk | Low for incremental net alpha |
| Order-flow-conditioned fade | Distinguishes flow-driven from flow-opposed moves | Next-bar microstructure horizon | Fast traders and informed makers | Better conditional signal versus data/latency burden | Medium-high for mechanism, low-medium for CRV profitability |
| Passive liquidity provision | Spread/rebate plus inventory compensation | Seconds to minutes | Queue-competitive makers | Earn spread but accept adverse selection | High for mechanism, low for retail scalability |
| Directional funding-extreme fade | Assumes crowded positioning predicts reversal | Funding interval to hours/days | Perp traders | Intuitive crowding signal but flat broad evidence | Low |
| Delta-neutral funding arbitrage | Harvests perp-spot or venue funding differential | Funding intervals to months | Traders with both legs and collateral mobility | Carry versus basis, liquidation, transfer, and venue risk | Medium; it is not price mean reversion |
| Regime-gated price fade | Suppresses trades when conditional process changes | Strategy-specific | Systematic trader with frozen filters | Lower turnover and jump risk versus filter overfit | Medium as a framework, low for any fixed threshold |

Three non-obvious tensions matter. First, the reversal effect is widespread but not stronger in thin coins. Statistical prevalence therefore does not imply a small-cap premium. Second, higher uncertainty can raise compensation to liquidity suppliers while simultaneously worsening a late taker's spread, impact, and jump risk. "High volatility helps reversal" and "avoid high volatility" can both be true for different participants.

Third, funding is economically important without being a reliable price-fade signal. It can create a market-neutral carry trade, alter holding cost, and identify crowded states, yet the broad reversal study found no useful conditioning from its lagged level. Mixing funding carry with directional price P&L can make an apparent mean-reversion backtest impossible to interpret.

For CRV, the correct mental model is therefore not "illiquid coin oscillators." It is a small-cap, event-sensitive perpetual whose ordinary returns contain a weak short-run reversal component, while token emissions, protocol incidents, gauge incentives, leverage, and market-wide trends occasionally move the mean itself. Order-flow and executable liquidity should dominate price-oscillator complexity.

## VERDICT

| Rank | Edge family | Does it still clear fees on altcoin perps? | Confidence | Verdict for CRVUSDT 1h |
|---:|---|---|---|---|
| 1 | Delta-neutral funding/basis arbitrage | **Sometimes**, under favorable funding and controlled collateral risk | **Medium** | Research separately. It is the best-supported fee-clearing perp family here, but not your directional fade. Historical returns omit some slippage and may not persist [14]. |
| 2 | Queue-aware, order-flow-conditioned maker contrarian | **Demonstrated narrowly** at +0.71 bp round trip in one BTC-perp experiment | **High on mechanism; Low-Medium on CRV transfer** | Worth testing only with level-2 data, post-only queue simulation, and account-specific rebates. Do not extrapolate BTC scalability. |
| 3 | Order-flow-conditioned taker fade | **Unproven** | **Medium on prediction; Low on net profit** | Best candidate for improving selection, but require that conditional gross edge exceed two-sided taker cost in repeated holdouts. |
| 4 | Plain 1h candle/streak fade | **Generally no at taker costs** | **High** | Keep as a diagnostic baseline, not a live strategy. The direction persists at 1h, but observed gross economics fall below benchmark costs. |
| 5 | RSI, z-score-band, or Williams %R fade | **No reproducible 2024-2026 evidence that simple versions do** | **Medium-High against naive use; Low on optimized variants** | Presume redundancy with the candle baseline until incremental blocked-OOS evidence proves otherwise. |
| 6 | Directional extreme-funding fade | **Not established** | **Medium** | Use funding for cost, crowding, and event control. Do not treat an extreme rate as sufficient evidence of reversal. |

**Final verdict:** For a retail or small systematic trader crossing the spread on CRVUSDT 1h, none of the four stated price-only families currently has convincing 2024-2026 evidence of clearing realistic round-trip costs. The edge most worth preserving is the **phenomenon** of short-horizon sign reversal; the implementations worth researching are **order-flow-conditioned maker execution** and, as a separate strategy, **delta-neutral funding carry**. Until your shadow-live upper confidence bound clears a preregistered economic threshold after actual fees, spread, impact, and funding, the negative paper result should overrule the attractive OOS cumulative return.

## References

1. *Predictability of Funding Rates by Emre Inan :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5576424
2. *Order Flow and Cryptocurrency Returns: A Machine ...*. https://papers.ssrn.com/sol3/Delivery.cfm/7055779.pdf?abstractid=7055779&mirid=1&type=2
3. *http://eprints.soton.ac.uk/501151/1/Main_20250128_NoAuthor.pdf*. http://eprints.soton.ac.uk/501151/1/Main_20250128_NoAuthor.pdf
4. *Curve Finance TVL, Fees, Revenue & Volume - DefiLlama*. https://defillama.com/protocol/curve-finance
5. *Navigating the Fill Probability vs. Post-Fill Returns Trade-Off*. https://arxiv.org/html/2502.18625v2
6. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Mark-Price-Stream
7. *Cryptocurrency Perpetual Futures and Swaps*. https://papers.ssrn.com/sol3/Delivery.cfm/6639558.pdf?abstractid=6639558&mirid=1
8. *Binance Futures Fee Structure & Fee Calculations*. https://www.binance.com/en/support/faq/detail/360033544231
9. *http://arxiv.org/html/2608.21888v1*. http://arxiv.org/html/2608.21888v1
10. *Adverse selection in cryptocurrency markets - Tiniç - 2023 ...*. https://onlinelibrary.wiley.com/doi/10.1111/jfir.12317
11. *CRV | Curve Knowledge Hub*. https://docs.curve.finance/user/curve-tokens/crv
12. *Curve Pool Reentrancy Exploit Postmortem July 30th, 2023*. https://hackmd.io/%40LlamaRisk/BJzSKHNjn
13. *Regime switching forecasting for cryptocurrencies | Digital ...*. https://link.springer.com/article/10.1007/s42521-024-00123-2
14. *Exploring risk and return profiles of funding rate arbitrage ...*. https://www.sciencedirect.com/science/article/pii/S2096720925000818
15. *Curve DAO (CRV) Token Unlock Schedule & Vesting | Tokenomics.com*. https://app.tokenomics.com/tokenomics/curve-dao/unlocks
16. *Curve.finance*. https://dao.curve.finance/launches/
17. *USDⓈ-M Futures Trading Fee Rate | Binance*. https://www.binance.com/en/fee/futureFee
18. *Mark Price | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Mark-Price
19. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/exchangeInfo
20. *bis.org*. https://www.bis.org/publ/bisbull69.pdf
21. *Day Trading Skill 110523*. https://faculty.haas.berkeley.edu/odean/papers/Day%20Traders/Day%20Trading%20Skill%20110523.pdf
22. *Order flow and cryptocurrency returns - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1386418126000029
23. *LlamaLend sDOLA-long2 Post-mortem - Proposals - Curve.finance Governance*. https://gov.curve.finance/t/llamalend-sdola-long2-post-mortem/11020
24. *THE PROBABILITY OF BACKTEST OVERFITTING*. http://davidhbailey.com/dhbpapers/backtest-prob.pdf
25. *Curve Finance Liquidity Pools Hack Explained - Hacken*. https://hacken.io/discover/curve-finance-liquidity-pools-hack-explained
26. *Curve DAO: Epoch 6 cuts annual CRV emissions - 13 Aug 2026 — Noticias de TradingView*. https://es.tradingview.com/news/coinmarketcal%3Ac308e5030094b%3A0-curve-dao-epoch-6-cuts-annual-crv-emissions-13-aug-2026
27. *CRV Emission Rate Gets a Cut - As Programmed*. https://news.curve.finance/crv-emission-rate-gets-a-cut-as-programmed
28. *Binance Spot Maker vs Taker Fees 2026: Full Rate Breakdown*. https://www.msxgo.com/en/insights/binance-spot-maker-taker-fee-structure-explained-2026
29. *Binance Updates Limited-Time Trading Fee Discount for USDC-Margined Perpetual Contracts (2025-02-25) | Binance announcement,Binance news,Binance Futures*. https://www.binance.com/en/support/announcement/detail/3a0923904f674648b3282d00f55ba65d
30. *Curve Finance founder gets liquidated amid sharp drop in CRV token price*. https://www.theblock.co/news/defi/2024-06-13-curve-founder-loan-positions-liquidation-risk-299864
31. *Michael Egorov has sold a total of 106 million CRV for $42 million*. https://www.theblock.co/post/243183/michael-egorov-has-sold-a-total-of-106-million-crv-for-42-million
32. *Reimbursing costs incurred to JPEG’d DAO during the July exploit - Proposals - Curve.finance Governance*. https://gov.curve.finance/t/reimbursing-costs-incurred-to-jpeg-d-dao-during-the-july-exploit/9877
33. *http://bollingerbands.com/bollinger-band-rules*. http://bollingerbands.com/bollinger-band-rules
34. *http://ta-lib.org/functions/adx.html*. http://ta-lib.org/functions/adx.html
