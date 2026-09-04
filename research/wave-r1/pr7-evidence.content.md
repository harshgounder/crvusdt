# Validation Gates for CRVUSDT Mean-Reversion Mutations

## Executive Summary

- **Current Decision**: The supplied facts establish an **11-fold chronological walk-forward and a next-bar-open lens**, but provide no fold results, trial ledger, nested-selection record, multiple-testing correction, plateau surface, or executable-cost replay. -> **Do not admit either mutation yet; retain both as research candidates.**
- **Walk-Forward Is Necessary, Not Sufficient**: A holdout ignores how many alternatives preceded the winner, while repeatedly modifying a strategy after OOS failures turns the OOS period into training data [7][15]. -> The 11 reported folds count as confirmatory evidence only if their outcomes were not used to invent or select A or B.
- **Nested Selection Is Conditional**: If RSI(7)/50 or z = 1.5 was selected after comparing alternatives, tuning must occur entirely inside each outer training window; the locked selection is then evaluated in the outer 30-day window. -> If A or B was genuinely pre-registered before any outer-fold result was viewed, nested tuning is unnecessary, but an untouched final test is still valuable.
- **Multiple Testing Must Follow the Search**: The DSR adjusts Sharpe for sample length, skewness, kurtosis, trial count, and dispersion among tried Sharpe ratios [13]. White's Reality Check asks whether the best searched model beats a benchmark, while Hansen's SPA is less sensitive to poor or irrelevant alternatives [3][4]. -> Count every exit, RSI length/level, z-threshold, lookback, cost lens, and metric used to reach the proposal.
- **Eleven Folds Have Weak Sign Power**: Under an independent fair-sign null, **10 of 11 positive fold deltas** are needed for a two-sided exact sign test below 5% (p = 0.0117); 9 of 11 gives p = 0.0654. An ordinary paired t-test needs **|t| > 2.228** with 10 degrees of freedom. -> Treat anything weaker as suggestive, not significant, and do not assume the folds are independent.
- **Parameter Plateaus Matter More Than Point Winners**: Practitioner guidance distinguishes broad neighborhoods with similar performance from isolated spikes whose adjacent settings fail [21][19]. -> z = 1.5 must survive neighboring thresholds; RSI(7)/50 must survive nearby RSI lengths and crossing levels, not merely beat SMA20 at one coordinate.
- **Next-Open Is Only a Timing Lens**: OHLC bars do not reveal whether the high or low occurred first, and an order formed after a completed bar cannot use that bar's open or close as an executable post-signal price [5]. -> Replay the signal against executable bid/ask quotes after an explicit latency, including fees, spread, slippage, funding, and rejected or partial fills.
- **No Universal 1h-Crypto Haircut Exists**: A BTCUSD study found spreads often below **1 bp** across three large exchanges, but that is neither a CRVUSDT slippage estimate nor a same-close versus next-open penalty [1]. -> Measure CRVUSDT implementation shortfall on the intended venue and order size; do not insert a generic 1 bp or 10 bp assumption and call the execution question solved.
- **Replication Failures Are Material**: Sullivan, Timmermann, and White tested **7,846** rules. Their best-rule Reality Check p-value changed from **0.000** over 1897-1996 to **0.341** in 1987-1996; the best S&P 500 futures rule had p = **0.908** [24]. -> One favorable OOS path is not a registry-grade result.
- **Mutation-Specific Burden Differs**: A changes the conditional holding-time process and therefore needs exit-timing and opportunity-cost attribution. B expands the entry set and therefore needs threshold dose-response, turnover, capacity, and marginal-trade analysis. -> Do not approve both with the same summary Sharpe comparison.

## 1. What Counts as Minimum Evidence

The literature does not establish one universal checklist requiring every named statistic in every study. It establishes a hierarchy. First, a frozen baseline and candidate must be compared on information not used to select the candidate. Second, inference must recognize dependence and the actual number of trials. Third, the result must remain economically positive under executable assumptions. The PBO paper is unusually direct: a holdout does not account for the number of attempted configurations, and hiding trials understates overfitting [7].

| Evidence layer | Minimum defensible condition | When it is mandatory | Registry interpretation |
|---|---|---|---|
| Frozen baseline | Same data, universe, sizing, cost model, and risk controls; only the stated module changes | Always | Compare candidate-minus-baseline net return on common timestamps |
| Chronological OOS | Candidate is locked before each test window; no future observations enter features or selection | Always | The reported 60d train / 30d test / 30d roll is structurally suitable, subject to leakage audit |
| Nested selection | Inner training procedure selects the exit or threshold; outer fold evaluates the locked result | Whenever alternatives were selected using the reported folds | Mandatory for a searched RSI rule or z-threshold; not mandatory for a truly pre-registered one-off change |
| Trial-count correction | Complete trial ledger plus DSR, PBO, SPA, Reality Check, or another justified familywise/FDR procedure | Whenever more than one specification was tried | For a registry, use both DSR and SPA when practical because they answer different questions |
| Fold consistency | Improvement not carried by one regime; report every fold, dispersion, sign count, and worst fold | Always | Descriptive gate first; formal inference should use the underlying return-difference series |
| Plateau analysis | Nearby parameter values retain the sign and most of the economic effect | Mandatory for B; strongly recommended for A's RSI length and level | Reject an isolated optimum even if its aggregate Sharpe is highest |
| Executability | Signal timestamp precedes order timestamp; fills use reachable prices plus all costs | Always | Next-open is a provisional timing pass, not a complete execution pass |
| Independent confirmation | Untouched final period, shadow trading, or prospective paper/live test | Required after the outer folds influenced development | Promotion should wait for prospective evidence if the 11 folds were inspected during design |

The DSR paper states that a backtest without control for search extent is not interpretable merely because reported performance is high [13]. Harvey and Liu give the practical failure pattern: a researcher observes an OOS failure, modifies the strategy, and tries again; this is no longer true OOS even if each run is labeled OOS [15]. Therefore, the decisive audit question is not simply "Were there 11 test windows?" It is "Were A and B fixed before those windows became visible, and is every attempted mutation disclosed?"

**Decision-ready insight:** The current walk-forward design is a sound container, but whether it contains confirmatory evidence depends on the development chronology. Obtain a timestamped specification and complete trial ledger before interpreting any performance statistic.

## 2. What Eleven Folds Can and Cannot Prove

With 11 non-overlapping 30-day test windows, the design supplies 330 nominal calendar days of OOS observations. The training windows overlap, test windows are temporally adjacent, and trades can straddle boundaries. Consequently, fold-level performance differences need not be independent or normally distributed. Nadeau and Bengio show that ordinary resampled t-tests tend to be liberal because they understate variability arising from training-set choice; their corrected test was usually near nominal size or slightly conservative in simulations [16]. Their derivation assumes IID observations [16], so it is a warning against a naive fold t-test, not a plug-in cure for serially dependent crypto returns.

The following table gives exact small-sample reference values. The sign-test probabilities are direct binomial calculations under independent fold signs with p = 0.5. The t critical values use the standard 5% Student t rule; NIST specifies the two-sided rejection rule using the 0.975 quantile [23].

| Folds n | Minimum positive folds, one-sided 5% | Minimum positive folds, two-sided 5% | Two-sided exact p at minimum | Ordinary paired-t critical, two-sided 5% | Required mean delta / fold SD |
|---:|---:|---:|---:|---:|---:|
| 8 | 7 | 8 | 0.0078 | 2.365 | 0.836 |
| 9 | 8 | 8 | 0.0391 | 2.306 | 0.769 |
| 10 | 9 | 9 | 0.0215 | 2.262 | 0.715 |
| 11 | 9 | 10 | 0.0117 | 2.228 | 0.672 |

For 11 folds, **9 positive folds are sufficient only for a pre-registered one-sided test** (p = 0.0327). They are not sufficient for the safer two-sided test. Ten positive folds give p = 0.0117. A directional one-sided test chosen after seeing the signs is invalid.

There is no standard maximum allowable fold dispersion. The ordinary t statistic already combines mean effect and dispersion: `t = mean(delta) / (sd(delta) / sqrt(n))`. Thus, at n = 11, t > 2.228 means the mean fold improvement must exceed about **0.672 fold standard deviations**. Harvey, Liu, and Zhu's often-cited **t > 3.0** hurdle addresses extensive multiple testing in asset-pricing discovery, not the number of positive walk-forward folds [12][22]. It is a useful conservative cross-check after a broad strategy search, but it is not a universal fold-t standard.

For these mutations, build an hourly candidate-minus-baseline net-return series on common timestamps. Test whether its mean or utility differential exceeds zero with a stationary or moving-block bootstrap whose block length covers return autocorrelation and typical holding time. Also report fold deltas, **10/11 positive signs**, median, interquartile range, worst fold, and leave-one-fold-out results. If omitting the best fold reverses the conclusion, reject.

**Decision-ready insight:** Ten positive folds are a useful robustness gate, but the primary p-value should come from a dependence-aware bootstrap of hourly net-return differences, not from treating 11 folds as IID observations.

## 3. Nested Walk-Forward Design for A and B

### Mutation A: SMA20 exit to RSI(7)-cross-50

A is not a cosmetic exit substitution. It changes holding time, exposure during rebounds, the probability that a position remains open when the next entry appears, and the distribution of realized versus unrealized losses. To isolate the mutation, freeze the three-red-close entry, sizing, concurrency rule, stop logic, fees, and risk limits. Generate both portfolio paths from the same data and compare candidate-minus-baseline hourly net returns.

If RSI(7), level 50, and crossing direction were selected after viewing results, the inner 60-day training process must reproduce that selection without access to the outer 30 days. The selected exit is then locked for the outer fold. If the registry always uses RSI(7)/50 for an independently stated behavioral reason and it was specified before all outer results, a simple locked comparison is defensible. The burden then shifts to an untouched final period because repeated consultation of OOS history contaminates it [15].

A trade-by-trade paired test is inadequate by itself. Once exits differ, one path can be free to take a subsequent signal while the other remains invested. Calendar-time portfolio returns preserve these opportunity costs. Supplement them with holding-time distributions, exit reason, adverse excursion, favorable excursion, time to exit, percentage of entries blocked by an existing position, and incremental turnover.

### Mutation B: z = 2.0 to z = 1.5 on a 50-bar SMA

B is a direct hyperparameter change. It admits less extreme deviations, so it will normally alter signal count, average entry quality, overlap, turnover, and capacity. The correct comparison is not merely whether total return rose. It is whether the marginal trades admitted between 1.5 and 2.0 have positive net expectancy and improve the pre-registered portfolio objective without unacceptable tail-risk deterioration.

Threshold selection belongs inside each training window. The outer test must receive either a fixed 1.5 threshold or a threshold selected by a documented inner rule, such as maximizing a cost-adjusted utility subject to minimum trade count and drawdown limits. The rule, not the winning number, must remain constant across folds.

PBO defines overfitting as selecting the best in-sample configuration when its expected OOS rank falls below the median, and describes **PBO > 0.05** as a customary rejection criterion [7]. This makes PBO/CSCV useful when the registry has return paths for a sufficiently broad set of exit and threshold variants. It does not repair bad fills or undisclosed trials [7].

**Decision-ready insight:** A needs portfolio-path attribution because exit changes create opportunity costs; B needs marginal-trade attribution because threshold loosening adds lower-conviction entries. Nested evaluation is mandatory if either exact specification emerged from search.

## 4. Multiple-Testing Controls: DSR, Reality Check, and SPA

DSR and SPA are complementary, not interchangeable decorations. DSR asks whether the selected Sharpe is unusually high after accounting for non-normal returns and the search process. Its inputs include the selected Sharpe, sample length, skewness, kurtosis, number of independent trials, and variance of Sharpe ratios across trials [13]. The paper's numerical example treats **DSR = 0.9505** as above a 95% confidence level, but does not prescribe one universal acceptance cutoff [13]. A registry may pre-register **DSR >= 0.95** as a governance rule, provided it is labeled a policy rather than academic consensus.

White's Reality Check tests the null that the best model found in a specification search has no predictive superiority over the benchmark [3]. The bootstrap must include the complete searched family and preserve dependence. Hansen's SPA improves power and reduces sensitivity to poor or irrelevant alternatives by studentizing performance and using a sample-dependent null distribution [4].

| Tool | Question answered | Required inputs | Proposed registry gate | Important limitation |
|---|---|---|---|---|
| DSR | Is the selected Sharpe exceptional after search and non-normality? | Hourly or daily return series, skew, kurtosis, length, effective independent trial count, cross-trial Sharpe variance | DSR >= 0.95 | Trial count can be understated; serial dependence still needs careful treatment |
| PBO/CSCV | How often does the IS winner rank below the median OOS? | Return matrix for all honestly disclosed configurations | PBO <= 0.05 | Assesses selection overfit, not execution correctness [7] |
| White Reality Check | Does the best searched candidate beat the frozen benchmark? | Candidate family loss differentials and dependence-preserving bootstrap | Adjusted p <= 0.05 | Can lose power when many irrelevant alternatives are included |
| Hansen SPA | Is at least one candidate superior after studentizing alternatives? | Same family and bootstrap design | Adjusted p <= 0.05 | Still only as honest as the disclosed family and loss function |
| Harvey multiple-test hurdle | Is a discovery strong relative to a heavily mined literature/search? | t statistic plus multiplicity context | Use t > 3 only as a conservative secondary screen | It was developed for factor discovery, not 11 fold means [12] |

For A, the family includes every exit type, RSI length, crossing level, stop, and metric inspected. For B, it includes every z-threshold, SMA lookback, entry direction, and cost lens inspected. Trying 1.5, 1.6, and 1.7 and reporting only 1.5 as a one-trial experiment is not acceptable. Harvey, Liu, and Zhu estimate that **71% of tried factors were missing** from the published record in their setting, illustrating why the trial ledger matters [12].

Use a common loss or utility differential for SPA/Reality Check, such as negative net return, certainty-equivalent return, or another pre-registered objective. Do not run tests across Sharpe, return, drawdown, and win rate and then report whichever rejects unless that metric family is also corrected.

**Decision-ready insight:** Require an honest trial ledger first. Then demand DSR >= 0.95 and SPA p <= 0.05 as registry policy; if the family is too incompletely recorded to calculate them, that is itself a failure.

## 5. Parameter-Plateau and Dose-Response Tests

Parameter robustness asks whether the mechanism survives small implementation or regime changes. Practitioner sources consistently prefer a broad, stable neighborhood over an isolated maximum. One describes a genuine edge as performance that remains reasonable across a band of nearby values and labels an isolated spike a signature of overfitting [21]. Another recommends choosing the center of a plateau and evaluating the average of a setting and its immediate neighbors rather than the highest point [19]. These are sound diagnostics, but the literature does not supply a universal plateau width or maximum permitted degradation.

For **B**, pre-register a threshold grid broad enough to show the response curve, for example z in `{1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5}` while holding the 50-bar SMA fixed. This particular grid is a proposed registry design, not a published standard. For each threshold, report outer-OOS net expectancy, Sharpe or chosen utility, trade count, turnover, exposure, maximum drawdown, expected shortfall, and implementation shortfall. Plot both aggregate and per-fold curves.

The key test is dose response. Moving from 2.0 toward 1.5 should increase trade count smoothly. If profitability jumps only at 1.5 while 1.25 and 1.75 are poor, reject the setting as a spike. Separately isolate trades whose entry z lies from 1.5 through 2.0; they are the marginal population created by the mutation. Their bootstrap confidence interval for net expectancy should exclude zero if the economic claim is that loosening the threshold adds value.

For **A**, exit type is categorical, but RSI length and crossing level are numerical. Evaluate at least a local matrix such as lengths `{5, 7, 9}` and levels `{45, 50, 55}`, alongside the frozen SMA20 baseline and nearby SMA windows. This is a proposed stress design. The objective is not to select the best of the nine RSI cells on outer data; it is to determine whether RSI(7)/50 lies within a coherent robust region.

A useful pre-registered governance rule is: the candidate and its immediate neighbors must retain positive net candidate-minus-baseline performance; the neighborhood median must be positive; no single fold or cell may contribute most of the aggregate gain; and a reasonable perturbation may not reverse the strategy's economic conclusion. A practitioner example classifies a change of no more than 10% in PnL under a +/-20% parameter perturbation as robust and a 50% loss under +/-5% as fragile, but explicitly does not establish a universal cutoff [20]. Treat those numbers as stress-test examples, not scientific constants.

**Decision-ready insight:** B cannot pass without a smooth threshold response and profitable marginal trades. A cannot pass merely because RSI(7)/50 wins; nearby RSI settings must tell the same economic story.

## 6. Exit Timing, Same-Bar Bias, and Crypto Execution

For either mutation, compute indicators only from a fully completed 1h candle. An RSI cross or z-score detected at hour t's close can generate an order only after that close becomes known. Filling at hour t's open is direct lookahead. Filling at hour t's close is also optimistic unless a pre-close decision process and executable order model are explicitly simulated.

Bar engines can create subtler errors. OHLC data contain no intrabar event sequence [5]. In one documented engine, bar N's OHLC processing occurs before `on_bar(N)`; an order submitted from that callback without latency can transact against a state left at bar N's close, while an order delayed to the next bar can arrive only after that bar's OHLC sweep and see its close rather than its open [5]. Therefore, a label such as "next-bar open" is insufficient. Verify the event loop with synthetic candles and unit tests.

| Execution question | What the evidence says | Consequence for CRVUSDT |
|---|---|---|
| How large is generic 1h same-bar optimism? | No universal peer-reviewed number was identified; OHLC bars omit the order book and intrabar path [5] | Do not apply a universal haircut |
| Can BTC spread evidence proxy CRV? | BTCUSD spreads were often below 1 bp in a three-exchange order-book study [1] | No. This is not CRVUSDT, market impact, fee, or latency slippage |
| Does next-open eliminate lookahead? | It enforces a temporal delay only if the engine truly fills after signal formation [5] | Audit timestamps and engine semantics |
| Does next-open make the price executable? | Not without bid/ask, size, queue, fee, and latency assumptions | Replay marketable orders against quotes or trades on the intended venue |
| Can statistically significant crypto returns fail realistic path tests? | A crypto momentum study reports that many portfolios were liquidated when daily fluctuations were modeled and that portfolios with significant mean returns often had negative profits [18] | Test intrabar liquidation, funding, and path-dependent risk, not just terminal bar returns |

The required measurement is venue- and size-specific. At each signal, impose a documented decision delay and network/exchange latency; buy at the reachable ask and sell at the reachable bid, walking the book for the intended notional. Add maker/taker fees, funding, partial fills, rejected orders, and liquidation rules. Report implementation shortfall in bps at the median, 90th, and 99th percentiles, then rerun the candidate-minus-baseline inference.

For A, both the baseline and candidate exits must use identical execution logic. For B, the extra trades between z = 1.5 and 2.0 may occur during precisely the volatile, thin conditions where bar-level slippage assumptions are least reliable. Stress at several latency and cost levels fixed before observing which one preserves significance.

**Decision-ready insight:** The stated next-bar-open lens earns a provisional timing credit, but neither mutation passes execution validation until quote/trade replay shows that the net incremental edge survives reachable prices and realistic costs.

## 7. Replication and Failure Precedents

The cleanest precedent is Sullivan, Timmermann, and White. They expanded a 26-rule study to **7,846 parameterizations** and applied them to the DJIA from 1897 through 1996 [24]. Over the full sample, the best rule had a **17.17% annualized mean return**, Sharpe **0.82** versus **0.034** for buy-and-hold, and Reality Check p = **0.000** [24]. Yet over the genuinely later 1987-1996 period, the best rule's annualized return was **14.4%** but its adjusted p-value was **0.341**. On S&P 500 futures from 1984-1996, the best rule had **9.4%** annualized return, Reality Check p = **0.908**, and Sharpe-based p = **0.987** [24]. The apparent return was not evidence of superior predictive ability after multiplicity and replication.

A second failure mechanism appears in realistic crypto momentum modeling. Han, Kang, and Ryu report that when daily price fluctuations are incorporated, many momentum portfolios are liquidated; portfolios with statistically significant mean returns can earn negative profits [18]. This is not a CRVUSDT next-open experiment, but it demonstrates that a favorable endpoint statistic can fail once the executable path is modeled.

A third caution comes from a rolling study of more than **21,000** technical rules across 12 markets. It used two years in sample and one month OOS, rolled monthly [10]. With assumed one-way costs of **25 bps** in advanced markets and **50 bps** elsewhere, its reported full-sample average OOS annualized return was **3.66%**, while the Sharpe ratio was **-0.28** [10]. This tension shows why a positive average return alone is not a promotion criterion.

The research did not identify a peer-reviewed case that exactly matches all of: CRVUSDT, 1h bars, one favorable OOS split, and a subsequent next-open or latency-adjusted replication. Claiming an exact precedent or universal percentage penalty would therefore be fabrication. The adjacent evidence is nevertheless decisive methodologically: searched technical rules can fail later OOS testing, and statistically attractive crypto portfolios can fail path-realistic implementation.

**Decision-ready insight:** Treat the first favorable walk-forward report as a hypothesis generator. The registry decision should rest on multiplicity-adjusted, executable, and preferably prospective evidence.

## 8. Mutation-Specific Acceptance Matrix

| Dimension | A: RSI(7)-cross-50 exit | B: z-entry 2.0 to 1.5 |
|---|---|---|
| Frozen component | Three-red-close entry, sizing, stops, concurrency, costs | 50-bar SMA, exit, sizing, stops, concurrency, costs |
| Primary effect | Holding time and exit timing | Signal frequency and entry quality |
| Primary paired series | Hourly net portfolio return difference | Hourly net portfolio return difference |
| Essential attribution | Holding time, blocked entries, MFE/MAE, exit-price shortfall | Marginal 1.5 <= |z| < 2.0 trades, turnover, exposure, tail loss |
| Required neighborhood | RSI lengths and cross levels, plus structural SMA baseline | Broad ordered z-threshold grid around both 1.5 and 2.0 |
| Main leakage risk | Calculating the cross with the exit bar's close and filling at that same close | Calculating z with the signal bar close and filling inside that bar |
| Main overfit risk | Selecting one exit family/coordinate after inspecting outer folds | Selecting the threshold that maximizes trades or Sharpe on outer folds |
| Economic gate | Net utility improves without unacceptable drawdown or holding-time deterioration | Marginal trades are net positive and portfolio utility improves after higher costs |

Neither raw annual return nor win rate is a sufficient decision metric. Pre-register one primary economic objective and hard risk constraints. Report secondary metrics for diagnosis, not metric shopping. The DSR paper emphasizes that selection bias and non-normal returns inflate conventional Sharpe evidence [13].

The same statistical bar should apply to both mutations, but their diagnostics differ. A can appear beneficial by realizing profits faster while leaving larger losses open, so inspect the entire loss and holding-time distribution. B can appear beneficial by increasing trade count while adding low-quality, highly correlated trades, so isolate the marginal signal band and measure cost per added trade.

**Decision-ready insight:** Require a common core of frozen OOS, multiple-testing, and execution gates, then add exit-specific diagnostics for A and marginal-entry diagnostics for B.

## Synthesis

The six validation devices address different failure mechanisms. Chronological walk-forward protects time ordering, but not repeated use of the same OOS history. Nested walk-forward protects the outer estimate when a threshold or exit is tuned, but not an undisclosed search outside the nest. DSR evaluates a selected Sharpe after trial count and non-normality, while SPA or Reality Check evaluates relative superiority over a baseline across the searched family. Fold signs expose regime concentration, and plateau analysis exposes coordinate fragility. Execution replay asks the final, separate question: could the reported prices actually have been obtained?

A and B diverge in mechanism. A modifies when risk is released, so its apparent alpha can arise from timing, blocked opportunities, or optimistic exit fills. B modifies which deviations qualify, so its apparent alpha can arise from added sample size while the marginal trades have weak expectancy. A therefore needs stronger event-order and holding-time evidence; B needs stronger ordered dose-response and turnover evidence. Both require calendar-time portfolio comparisons because either mutation can alter future position availability.

There is also a tension between fold consistency and formal significance. Requiring 10 of 11 positive folds is transparent and robust to outliers, but ignores magnitude. A paired t-test uses magnitude but is fragile under dependence and small n. The best resolution is not to choose one: use the fold sign and leave-one-fold-out results as governance gates, while basing formal inference on a dependence-preserving bootstrap of the hourly candidate-minus-baseline series.

Finally, a next-bar-open backtest resolves only one temporal impossibility. It does not estimate quote-side spread, latency, queueing, impact, funding, or liquidation. The absence of a universal CRVUSDT 1h penalty is not permission to assume zero; it is a requirement to measure the intended venue, order type, size, and delay directly.

## VERDICT

### Apply this checklist before registry admission

| Criterion | Required pass rule | A status from supplied information | B status from supplied information | Confidence in rule |
|---|---|---|---|---|
| Frozen baseline | Only the named module differs; code and specification are versioned | **Not demonstrated** | **Not demonstrated** | High |
| Chronological WFO | 11 locked 60d/30d/30d folds with no future leakage | **Provisional pass on design** | **Provisional pass on design** | High |
| Outer-fold sanctity | A/B fixed before outer results, or new untouched final test | **Not demonstrated** | **Not demonstrated** | High |
| Nested selection | Inner-only selection if RSI/threshold alternatives were searched | **Not demonstrated** | **Not demonstrated; presumptively required** | High |
| Complete trial ledger | Every tested rule, parameter, cost lens, and metric disclosed | **Fail pending evidence** | **Fail pending evidence** | High |
| Fold robustness | Prefer 10/11 positive deltas; report worst fold and leave-one-out stability | **Fail pending results** | **Fail pending results** | High for arithmetic, moderate as policy |
| Formal inference | Dependence-aware bootstrap/HAC CI for net differential excludes zero | **Fail pending results** | **Fail pending results** | High |
| Multiple-testing control | DSR >= 0.95 and SPA p <= 0.05 as pre-registered registry policy; PBO <= 0.05 where CSCV is feasible | **Fail pending results** | **Fail pending results** | High on need, moderate on exact policy cutoffs |
| Plateau | Nearby RSI lengths/levels remain positive; no isolated cell | **Fail pending surface** | N/A for this exact form | Moderate |
| Threshold dose response | Smooth neighborhood; marginal 1.5-to-2.0 trades net positive | N/A | **Fail pending surface** | High on need, moderate on neighborhood width |
| Timing integrity | Completed-bar signal; no same-bar fill; engine unit-tested | **Provisional pass from stated lens** | **Provisional pass from stated lens** | High |
| Executable costs | Quote/trade replay with venue fees, spread, latency, impact, funding, and size | **Fail pending replay** | **Fail pending replay** | High |
| Prospective confirmation | Untouched holdout or shadow/paper-live period after final freeze | **Fail pending evidence** | **Fail pending evidence** | High |

### Final decision

**Mutation A: REJECT FOR NOW as a registry candidate; retain in the research queue.** It can be reconsidered after a leakage-free paired portfolio comparison, local RSI exit plateau, DSR/SPA correction over all exits tried, 10/11 fold-sign robustness or stronger underlying-series inference, and executable exit replay.

**Mutation B: REJECT FOR NOW as a registry candidate; retain in the research queue.** Its burden is higher because 1.5 is an optimized numerical threshold. It needs nested selection or proof of pre-registration, a broad threshold response surface, positive net expectancy from the marginal 1.5-to-2.0 trades, multiplicity correction, and cost/capacity stress at the increased trade rate.

**Overall confidence: High** that the provided validation description is insufficient for acceptance. **High** confidence in the requirements for untouched OOS, trial disclosure, multiplicity correction, and timing integrity. **Moderate** confidence in any particular plateau-width or DSR cutoff because those should be pre-registered governance choices rather than represented as universal standards. **High** confidence that no instrument-independent 1h crypto same-bar penalty should be applied to CRVUSDT without venue-specific execution data.

## References

1. *Bitcoin unchained: Determinants of cryptocurrency exchange liquidity - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0927539822000822
2. *Data‐Snooping, Technical Trading Rule Performance, and the Bootstrap*. https://ideas.repec.org/a/bla/jfinan/v54y1999i5p1647-1691.html
3. *A Reality Check for Data Snooping - White - 2000 - Econometrica - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/10.1111/1468-0262.00152
4. *A Test for Superior Predictive Ability: Journal of Business & Economic Statistics: Vol 23, No 4*. https://www.tandfonline.com/doi/abs/10.1198/073500105000000063
5. *Bar-Based Execution | NautilusTrader*. https://nautilustrader.io/docs/latest/concepts/backtesting/bar-execution
6. *backtesting.backtesting API documentation*. https://kernc.github.io/backtesting.py/doc/backtesting/backtesting.html
7. *THE PROBABILITY OF BACKTEST OVERFITTING*. http://davidhbailey.com/dhbpapers/backtest-prob.pdf
8. *Technical trading and cryptocurrencies | Annals of Operations Research | Springer Nature Link*. https://link.springer.com/article/10.1007/s10479-019-03357-1
9. *On the transaction cost of Bitcoin - ScienceDirect*. https://www.sciencedirect.com/science/article/abs/pii/S1544612317301897
10. *Technical Analysis Profitability and Persistence: A Discrete False Discovery Approach on MSCI Indices Georgios Sermpinis *, Arman Hassanniakalager , Charalampos*. https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/25447/Manuscript_Revised.pdf?sequence=1
11. *Are simple technical trading rules profitable in bitcoin markets? - ScienceDirect*. http://sciencedirect.com/science/article/abs/pii/S1059056024003010
12. *P118 And The Cross*. https://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF
13. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
14. *Backtesting by Campbell R. Harvey, Yan Liu :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2345489
15. *P120 Backtesting*. https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF
16. *nips.dvi*. https://www.iro.umontreal.ca/~lisa/pointeurs/nips.pdf
17. *The Cost of Latency in High-Frequency Trading by Ciamac C. Moallemi, Mehmet Saglam :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1571935
18. *Momentum in the Cryptocurrency Market: A Comprehensive Analysis under Realistic Assumptions by Chulwoo Han, Byeongguk Kang, Jehyeon Ryu :: SSRN*. https://papers.ssrn.com/sol3/Delivery.cfm/4675565.pdf?abstractid=4675565&mirid=1
19. *Parameter Sensitivity Analysis for Robust Strategies*. https://tradingtune.com/guides/parameter-sensitivity-analysis
20. *Plateau Analysis: How to Distinguish a Robust Optimum from Overfitting*. https://marketmaker.cc/en/blog/post/plateau-analysis-overfitting
21. *Parameter Sensitivity Analysis for Trading Strategies | backtester.run*. https://www.backtester.run/strategy-validation/parameter-sensitivity
22. *… and the Cross-Section of Expected Returns | The Review of Financial Studies | Oxford Academic*. https://academic.oup.com/rfs/article/29/1/5/1843824
23. [1.3.6.7.2. Critical Values of the Student's-t
             Distribution](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3672.htm)
24. *Data-Snooping, Technical Trading Rule Performance, and the Bootstrap*. https://www.kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf
