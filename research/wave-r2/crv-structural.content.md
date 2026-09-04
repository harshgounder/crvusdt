# CRVUSDT Research Vehicle: Edge, Liquidity, and Regime Verdict

## Executive Summary

- **Vehicle Decision**: Choose option **(c): make BTCUSDT the primary discovery and falsification market, while retaining CRVUSDT as the alt-perp stress-test market**. CRV is liquid relative to the named DeFi peers captured here, but it is not remotely comparable with BTC in spread, depth, volume, open interest, regulatory access, or resistance to idiosyncratic protocol shocks. In the matched September 2 snapshot, CRV showed **$143.19M** of 24-hour volume and **$28.49M** of open interest, versus BTC's **$16.52B** and **$8.45B** [26]. A second CRV snapshot was much weaker, at **$44.94M** of 24-hour quote volume [2]. That instability is itself useful: BTC asks whether an edge generalizes under low friction; CRV asks whether it survives a thinner, event-driven alt regime.

- **Strategy Decision**: On BTC, test **zscore at threshold 2.0 first**, **baseline candle3 second**, and **rsi_fade third**. Do **not** port wr14 until its timestamp logic is rebuilt. In the operator's honest folds 1-8, wr14 changes from **+5.26% over 381 trades at the same close** to **-14.64% over the same 381 trades at the next open**, a **19.90 percentage-point reversal**. Freqtrade warns that backtests can be inaccurate, that intra-candle paths are unknowable from candles, and that dry-run behavior must be compared with backtests [39][40]. The three surviving strategies retain positive next-open results, but that is only a necessary condition, not proof of a live edge.

- **Timing Decision**: Pass candle3, rsi_fade, and zscore through the timestamp-honesty gate; fail wr14. The same-close to next-open deterioration is **2.16 points for candle3**, **1.56 points for rsi_fade**, **0.33 points for zscore**, and **19.90 points for wr14**. Backtests that assume fills or use prices unavailable at decision time can be invalid even if their selection statistics look good [20]. The near-parity of zscore is the cleanest timing result, while wr14's sign flip identifies its apparent edge as execution-location dependent.

- **Live-Evidence Decision**: Put every strategy on promotion hold. The registry book has **110 closed exits** and every strategy mean is negative: candle3 **-0.498% per trade**, wr14 **-0.485%**, zscore **-0.759%**, and rsi_fade **-0.183%**. The supplied weighted mean is **-0.43% per trade**. Forward testing uses real-time exchange data and is a more reliable indicator of potential performance than backtesting, although it still does not open real exchange trades in a standard dry run [39]. These paper results therefore dominate the positive backtest as a debugging signal, even though 110 exits are insufficient to estimate long-run profitability without trade-level variance, timestamps, and strategy counts.

- **Mutation Decision**: Reject EVO-0003 threshold 1.5, keep EVO-0002 in research only, and preserve zscore 2.0 as the baseline. EVO-0002 adds **145 trades** and **1.56 points** at same-close execution, but only **0.16 points** at next-open execution. Thus **89.74%** of the headline incremental return disappears under the executable-timing proxy. EVO-0003 adds **37 trades** relative to threshold 2.0, produces no same-close improvement, and loses **0.96 points** next-open. Those are turnover increases, not demonstrated edge improvements.

- **Selection-Bias Decision**: Treat all naive t-statistics as descriptive, not confirmatory. The known search count is at least **11,312 + 2,874 + 222 = 14,408 cells**, before the uncounted parameter zoo. Deflated Sharpe Ratio, Probability of Backtest Overfitting, White's Reality Check, and Hansen's Superior Predictive Ability framework all require information not retained in the summary ledger, especially the complete return paths of the tried alternatives and a defensible estimate of independent trials [18][20][19]. The right response is not to apply a cosmetic haircut; it is to reconstruct the trial matrix.

- **Fundamental Decision**: Curve is active and technically evolving, not a dead protocol. Its official 2025 review reports **$126B** of trading volume versus **$119B** in 2024, average TVL of **more than $3.05B** versus **$2.86B**, **2,209** new pools, and more than **25.2M** pool interactions [8]. However, the current DefiLlama snapshot is only **$1.361B TVL**, with **$4.35M** of 30-day fees and **$1.3M** of 30-day protocol revenue [11]. Recovery in product activity therefore coexists with a much smaller current capital base and uneven protocol earnings.

- **Supply Decision**: Do not model a future private/team unlock cliff. Official Curve documentation says the last team vesting finished in **August 2024** and that all remaining tokens are emitted to liquidity providers over roughly **200 years** [1]. The live structural supply event is the annual emission step: Epoch 6 emits **97,161,875.06 CRV from August 2026 to August 2027**, and the next reduction is due **August 12, 2027**, to about **223,800 CRV per day** [12]. That is persistent flow supply, not a one-day unlock.

- **Value-Accrual Decision**: Do not credit CRV with an undocumented token burn or buyback. The official mechanism reviewed here is locking CRV into non-transferable veCRV for governance, reward boosting, and weekly fee revenue [4]. The documented mint-and-burn functions apply to **crvUSD**, not CRV [25]. Curve also began directing **10% of protocol revenue** to a DAO treasury in June 2025 [8]. These mechanisms may create demand or reduce liquid float, but neither is equivalent to burning CRV.

- **Confidence Decision**: Confidence is **high** that wr14 should be stopped, **high** that no strategy should receive real capital now, **high** that zscore 2.0 should precede the higher-turnover variants, and **moderate-high** that the two-vehicle BTC plus CRV design dominates the four alternatives. Confidence is only **moderate** on CRV's future regime because a complete 2025-2026 order-book, funding, and founder-wallet history was not publicly recoverable. The current evidence is sufficient for a research-governance decision, but not a capacity forecast or a token-price forecast.

**Decision-ready insight:** CRV remains a valuable laboratory precisely because it is not a clean, generic market. It should be used to challenge an edge discovered on a major, not to define the edge in the first place.

## Evidence Boundary: What Is Measured, Inferred, and Still Missing

The strategy figures in this report are the operator's execution-verified lab facts. They cover **9,601 one-hour CRVUSDT bars from July 7, 2025 through August 11, 2026**, an 11-fold walk-forward, candidate mutations, and a roughly 3.5-week Binance demo loop. They were supplied as inputs rather than published in an external corpus. I therefore reproduce them exactly and label calculations derived from them. External citations support the market, protocol, and methodological claims; they do not independently certify the private lab ledger.

That distinction matters. A private backtest can be internally correct while answering the wrong execution question. Freqtrade states that entries normally occur at the open unless custom price logic is specified [40], that its backtest assumes requested fills without slippage when the price lies inside the candle range [40], and that candle data cannot reveal whether the high or low occurred first [40]. The operator's same-close versus next-open comparison is therefore not a cosmetic sensitivity check. It tests whether a signal depends on a price that may be unavailable at decision time.

The external market data also have boundaries. The Binance and market-monitor values are rolling 24-hour or point-in-time snapshots. They do not establish a stable annual average. The September 2 table was updated at **2026-09-02 07:25:39 UTC** [26], while the direct CRV ticker is a later rolling window [2]. Order-book depth is displayed depth at one instant, not guaranteed executable depth after latency, cancellations, queue priority, and adverse selection. A microstructure study explicitly notes that latency, network jitter, and queue position are difficult to simulate [17].

The funding sample is similarly bounded. The retrievable CRV record contains 500 observations beginning at timestamp **1774166400007**, not a complete July 2025 through September 2026 history [10]. The fully computed 200-observation window covers only the later subperiod. It is appropriate for describing a recent regime, not for asserting the unconditional 2025-2026 distribution.

A complete current Egorov/team wallet inventory was not recoverable from a stable first-party source. The report therefore uses the documented 2023 sale and 2024 liquidation as historical concentration-risk cases, not as evidence of a current position. Likewise, no source reviewed names CRV or crvUSD in the US ETP order or GENIUS Act summary [30][29]. Regulatory implications are scenario analysis, not legal conclusions.

**Decision-ready insight:** The report can decide research architecture now, but it cannot honestly set production capacity until the team records at least 30 daily order-book snapshots, reconstructs the full funding history, and reconciles the paper ledger at the fill level.

## What the 11 Folds Actually Say

### Exact walk-forward results

| Strategy | Honest folds 1-8, same-close | Honest folds 1-8, next-open | Trades | Timing change | Full 11-fold tw | Gate |
|---|---:|---:|---:|---:|---:|---|
| wr14 | +5.26% | -14.64% | 381 | -19.90 pp | +12.14% | FAIL |
| candle3 | +12.70% | +10.54% | 438 | -2.16 pp | +14.91% | PASS timing, HOLD promotion |
| rsi_fade | +10.58% | +9.02% | 382 | -1.56 pp | +10.90% | PASS timing, HOLD promotion |
| zscore 2.0 | +11.40% | +11.07% | 93 | -0.33 pp | +10.54% | PASS timing, highest priority |

The table's exact strategy values come from the operator's lab ledger. The gate interpretation follows the broader principle that a backtest using information unavailable when the decision is made is flawed [20]. It is deliberately stricter than simply ranking the positive same-close totals.

For wr14, the execution penalty is:

`+5.26% - (-14.64%) = 19.90 percentage points.`

Distributed across 381 trades as a starting-capital-equivalent diagnostic:

`19.90 / 381 = 0.052231 percentage point per trade`

`0.052231 x 100 = 5.2231 basis points per trade.`

This is not the average trade return because the reported `tw` statistic may include sizing, overlap, and changing equity. It is a normalization of the aggregate timing loss. Its importance comes from the sign change: the candidate goes from positive to negative without changing the number of trades.

The other timing penalties are much smaller:

- candle3: `12.70 - 10.54 = 2.16 pp`; `2.16 / 438 x 100 = 0.4932 bp per trade`.
- rsi_fade: `10.58 - 9.02 = 1.56 pp`; `1.56 / 382 x 100 = 0.4084 bp per trade`.
- zscore: `11.40 - 11.07 = 0.33 pp`; `0.33 / 93 x 100 = 0.3548 bp per trade`.

Zscore loses the least in total and remains almost unchanged despite having only 93 trades. Candle3 loses more aggregate return but still retains **83.0%** of its same-close result: `10.54 / 12.70 = 0.8299`. Rsi_fade retains **85.3%**: `9.02 / 10.58 = 0.8526`. Zscore retains **97.1%**: `11.07 / 11.40 = 0.9711`. Wr14 retains no meaningful fraction because it reverses sign.

### Fold-by-fold stability

| Fold | wr14 net | candle3 net |
|---:|---:|---:|
| 1 | -6.6% | -20.13% |
| 2 | -22.8% | +6.49% |
| 3 | +20.3% | +27.74% |
| 4 | +5.6% | +14.22% |
| 5 | +34.4% | +20.71% |
| 6 | -9.6% | +29.39% |
| 7 | -15.1% | -7.25% |
| 8 | +11.3% | +20.30% |
| 9 | +13.8% | +5.16% |
| 10 | +43.5% | +2.65% |
| 11 | +51.8% | +48.05% |

Wr14 has **7 positive and 4 negative folds**. Candle3 has **9 positive and 2 negative folds**. That count makes candle3 look more stable, but adjacent folds are not independent experiments: their 60-day training windows overlap when the roll is 30 days, and adjacent test periods share the same broad market regime. A conventional t-statistic therefore understates dependence risk. White's data-snooping framework warns that reusing data for model selection can make apparently satisfactory results arise by chance [21].

For wr14, the arithmetic is:

1. Sum of folds: `-6.6 - 22.8 + 20.3 + 5.6 + 34.4 - 9.6 - 15.1 + 11.3 + 13.8 + 43.5 + 51.8 = 126.6`.
2. Mean: `126.6 / 11 = 11.5091%`.
3. Sample standard deviation: `sqrt(sum((fold - 11.5091)^2) / 10) = 24.3864%`.
4. Standard error under the independence assumption: `24.3864 / sqrt(11) = 7.3528%`.
5. Naive t-statistic: `11.5091 / 7.3528 = 1.5653`.

For candle3:

1. Sum: `147.33%`.
2. Mean: `147.33 / 11 = 13.3936%`.
3. Sample standard deviation: `18.8296%`.
4. Standard error under independence: `18.8296 / sqrt(11) = 5.6773%`.
5. Naive t-statistic: `13.3936 / 5.6773 = 2.3591`.

The candle3 statistic is stronger, but neither is a discovery-adjusted test. The multiple-testing literature says the relevant null is whether the best model found after the search is better than the benchmark, not whether a preselected model has a positive ordinary t-statistic [21][19].

A second reconciliation issue appears if the fold percentages are compounded mechanically. For wr14:

`Product(1 + fold_i / 100) - 1 = 160.69%.`

For candle3:

`Product(1 + fold_i / 100) - 1 = 245.62%.`

Those figures plainly do not equal the reported full-window `tw` values of **+12.14%** and **+14.91%**. This does not prove an error. It proves that the per-fold net statistic and full-window `tw` are not interchangeable capital-return series. They may use different normalization, exposure, weighting, or reset conventions. The report therefore uses fold means only to examine sign and dispersion. Before publication, the lab should document exactly how each fold net and `tw` are calculated.

### Case study: wr14 as an execution-location failure

Wr14 is the most informative failed strategy. If the team looked only at full-window `tw`, it would rank second at **+12.14%**, ahead of rsi_fade and zscore. If it looked only at the first eight same-close folds, it would still appear positive at **+5.26%**. Only the next-open substitution reveals the **-14.64%** result.

The mechanism is consistent with a signal harvesting movement already contained in the closing bar. A close-derived Williams %R value can only be known after that close is formed. If the simulation fills at that same close, it may award the strategy a price that existed before the signal was fully observable. Freqtrade's documentation identifies lookahead analysis and recursive analysis as tools for detecting basic strategy flaws [39], but even a strategy without explicit future leakage can have an execution-timing mismatch.

The implication is stronger than “apply more slippage.” A 19.90-point reversal is not plausibly repaired by changing a fee assumption from 10 bp round trip to 4 bp round trip. The recommendation is to reject the current implementation, rebuild entries using only completed-bar state, and test an explicit order-generation timestamp plus a subsequent executable fill. Until then, wr14 should not consume more hyperparameter budget.

**Decision-ready insight:** Fold averages favor candle3, but timestamp robustness favors zscore. The research sequence should follow robustness, not headline return.

## Mutations, Marginal Trades, and the Multiple-Testing Burden

### Exact mutation economics

| Candidate | Same-close | Next-open | Trades | Change versus baseline | Decision |
|---|---:|---:|---:|---|---|
| Baseline candle3 | +12.70% | +10.54% | 438 | Baseline | KEEP |
| EVO-0002 candle3 plus RSI(7)-cross-50 exit | +14.26% | +10.70% | 583 | +145 trades; +1.56 pp same-close; +0.16 pp next-open | HOLD research only |
| Baseline zscore threshold 2.0 | +11.40% | +11.07% | 93 | Baseline | KEEP, first priority |
| EVO-0003 zscore threshold 1.5 | +11.40% | +10.11% | 130 | +37 trades; 0.00 pp same-close; -0.96 pp next-open | REJECT |
| Zscore threshold 2.5 | +6.63% | Not supplied | 65 | -4.77 pp same-close versus 2.0 | RETAIN only as dose control |
| EVO-0004 candle3 long-only | -2.06% honest window | Not submitted | Not supplied | Failed author gate | REJECTED correctly |

For EVO-0002, the same-close marginal return per added trade is:

`14.26 - 12.70 = 1.56 pp.`

`583 - 438 = 145 added trades.`

`1.56 / 145 = 0.0107586 pp per added trade = 1.07586 bp.`

At next-open:

`10.70 - 10.54 = 0.16 pp.`

`0.16 / 145 = 0.00110345 pp = 0.110345 bp per added trade.`

The fraction of the apparent incremental improvement that disappears is:

`1 - (0.16 / 1.56) = 0.897436 = 89.7436%.`

The aggregate next-open result rises slightly, but return density falls. Baseline candle3 produces:

`10.54 / 438 x 100 = 2.4064 bp of tw per trade.`

EVO-0002 produces:

`10.70 / 583 x 100 = 1.8353 bp per trade.`

The density reduction is:

`1 - 1.8353 / 2.4064 = 23.73%.`

Again, this is not a literal trade expectancy because `tw` is not documented as a sum of equal-sized trade returns. It is an internally consistent marginal-efficiency diagnostic. It says the new exit obtains almost no executable-timing gain from substantially more turnover.

For EVO-0003:

`130 - 93 = 37 added trades.`

Same-close marginal result:

`11.40 - 11.40 = 0.00 pp`, so `0 / 37 = 0 bp per added trade.`

Next-open marginal result:

`10.11 - 11.07 = -0.96 pp.`

`-0.96 / 37 x 100 = -2.5946 bp per added trade.`

The threshold dose response is especially informative. Moving from 2.5 to 2.0 adds 28 trades and 4.77 points:

`93 - 65 = 28 trades.`

`11.40 - 6.63 = 4.77 pp.`

`4.77 / 28 x 100 = 17.0357 bp per added trade.`

Moving further from 2.0 to 1.5 adds 37 trades and no same-close return, then reduces next-open return. The response is therefore not monotonic. It has an apparent elbow at 2.0 followed by saturation. That shape argues for preserving 2.0, not for assuming that lower thresholds provide more samples and therefore more confidence.

### The known trial count is a lower bound

The ledger contains:

`11,312 catalog rows + 2,874 monster-hunt cells + 222 screen cells = 14,408 known cells.`

It also contains an uncounted strategy-specific parameter zoo. The monster hunt found **0 monsters** and killed **74 artifact positives**. Those negative and invalid trials remain part of the research history. PBO research explicitly warns that hidden trials create a file-drawer problem and underestimate overfitting [20]. Hansen's SPA test likewise controls the full set of alternatives and does not permit the researcher to erase inconvenient poor candidates after seeing their outcomes [19].

The 14,408 cells are not necessarily 14,408 independent trials. Many indicators and nearby parameters are highly correlated. Deflated Sharpe requires the variance of Sharpe ratios across trials and the number of independent trials, not merely the raw number of parameter combinations [18]. Estimating independence from a short, high-dimensional correlation matrix is itself unstable [18].

### Illustrative DSR stress test, not a valid DSR result

The following arithmetic is intentionally labeled a stress test. It cannot be published as the strategy's DSR because the complete trial return matrix and cross-trial Sharpe variance are missing.

Using the 11 fold nets as the observation series:

- wr14 fold Sharpe proxy: `11.5091 / 24.3864 = 0.47195`.
- candle3 fold Sharpe proxy: `13.3936 / 18.8296 = 0.71131`.

Observed fold skewness and kurtosis from the 11 values are approximately:

- wr14: skew `0.26075`, kurtosis `1.91517`.
- candle3: skew `0.01245`, kurtosis `2.64291`.

Now impose deliberately crude assumptions: `N = 14,408 independent trials`, `T = 11`, and null Sharpe standard deviation `1 / sqrt(T - 1) = 1 / sqrt(10) = 0.31623`. The expected maximum null Sharpe approximation is about **1.24880**. Substituting that benchmark into the non-normal Probabilistic Sharpe denominator gives illustrative z-scores of about **-2.5503 for wr14** and **-1.5523 for candle3**, with lower-tail Normal probabilities of about **0.0054** and **0.0603**.

Those numbers should not be interpreted as formal rejection probabilities. Setting raw cells equal to independent trials exaggerates multiplicity, while using `1/sqrt(10)` instead of the measured cross-trial Sharpe dispersion is arbitrary. The exercise's value is directional: a candidate Sharpe that looks acceptable in isolation can sit below the expected best noise outcome after a very large search. DSR was created specifically to correct Sharpe inflation from selection and non-normality [18].

### Why PBO and SPA cannot be reconstructed from summaries

PBO's Combinatorially Symmetric Cross-Validation starts with a matrix whose columns are all tried strategies and whose rows are common performance observations [20]. It repeatedly selects the best in-sample strategy and records its out-of-sample rank [20]. The current ledger has survivor summaries, not every candidate's aligned return path. PBO is therefore uncomputable.

SPA begins with a benchmark and each alternative's period-by-period loss differential [19]. It studentizes the best alternative and obtains a recentered bootstrap null distribution [19]. Aggregate `tw` and trade count do not supply that sequence. White's Reality Check has the same core requirement: the null concerns the best model encountered in the search [21].

The repair is operational. Every future run should write one immutable row containing strategy hash, parameter hash, data hash, cost model, timestamp convention, code commit, per-period return path, and rejection reason. Artifact-killed candidates should remain in the table with an invalidity flag. Only then can the lab estimate an effective number of trials, PBO, SPA, or a reality-check p-value.

### Case study: EVO-0002 as a false productivity gain

EVO-0002 illustrates why evolutionary search can reward activity rather than value. At the favored same-close timestamp, it appears to improve candle3 from **+12.70% to +14.26%**. That is visually attractive. Yet it requires **145 additional trades**, and nearly 90% of the incremental gain disappears at next-open.

The mechanism is likely an exit that reacts near the bar boundary and increases churn. More trades increase fee exposure, queue exposure, and the number of opportunities for a backtest fill assumption to diverge from reality. Empirical crypto research finds that elevated transaction costs can significantly dampen strategy profitability [15].

The implication is not that RSI exits are universally bad. It is that this mutation has failed to demonstrate incremental executable edge. The recommendation is to keep it out of the registry baseline, run it only as an ablation on BTC and CRV with identical fills, and require the added trades to have positive marginal PnL after all costs.

**Decision-ready insight:** The mutations mostly increase trade count. Under honest timing, the only clear dose improvement is 2.5 to 2.0 on zscore; the next step to 1.5 destroys marginal value.

## Paper Trading Is Now the Dominant Diagnostic

### Exact registry evidence

| Registry strategy | Mean per closed trade | Basis points per trade | Status |
|---|---:|---:|---|
| candle3 | -0.498% | -49.8 bp | FAIL current forward evidence |
| wr14 | -0.485% | -48.5 bp | FAIL |
| zscore | -0.759% | -75.9 bp | FAIL current forward evidence, retain research priority only |
| rsi_fade | -0.183% | -18.3 bp | Least bad, still FAIL |
| Supplied registry mean | -0.43% | -43.0 bp | Promotion HOLD |

The paper loop has **110 exits** over roughly 3.5 weeks. The unweighted average of the four strategy means is:

`(-0.498 - 0.485 - 0.759 - 0.183) / 4 = -0.48125% per trade.`

That differs from the supplied **-0.43%** registry mean. There is no necessary contradiction: -0.43% may be weighted by each strategy's number of exits, while -0.48125% gives each strategy equal weight. But the trade counts by strategy were not supplied, so the weighted figure cannot be reconstructed. This is a ledger-reconciliation requirement.

Multiplying the supplied mean by 110 gives:

`-0.43% x 110 = -47.3 percentage points of summed trade returns.`

That is **not** a portfolio loss of 47.3%. Trades can overlap, differ in size, and reuse capital. It is useful only as a scale indicator. Account PnL requires entry notional, exit notional, leverage, concurrency, realized fees, and funding for each trade.

### Fees cannot explain losses of this size by themselves

The backtest models **0.05% taker per side**, or **0.10% round trip**. The venue schedule supplied by the operator is **0.02% maker and 0.05% taker**, while the loop uses post-only maker orders. If both sides actually earn maker classification, the nominal round trip is:

`0.02% + 0.02% = 0.04%.`

The nominal advantage versus the backtest assumption is:

`0.10% - 0.04% = 0.06% = 6 bp per round trip.`

Across 110 equal-notional round trips, that is `110 x 0.06% = 6.6 percentage points of summed trade notional`, not account return. The observed means range from **-18.3 bp to -75.9 bp per trade**. A 6 bp favorable fee difference does not explain them. It also does not prove the signal failed, because post-only orders can miss favorable moves and fill preferentially before adverse moves.

Binance defines a maker order as one that adds liquidity by resting until matched, while a taker order executes immediately against existing liquidity [38]. Fees vary by VIP level [38]. Post-only therefore changes the sample of trades. The paper engine is not simply a lower-cost version of the next-open backtest; it is a different execution policy with queueing and selection.

### The six orphan positions must remain outside the registry

The six stop-variant positions are open and show **+24% to +55% unrealized**. They are not registry entries. Netting them against the 110 closed BASE exits would combine different strategy definitions and mix realized losses with mark-to-market winners. That would recreate a file-drawer problem inside the live test.

There is also censoring risk. Open winners can remain open precisely because they have not hit an exit, while losers may close more quickly. Until the positions close under their own frozen rules, their current gains cannot establish superiority. Inventory should be marked conservatively; one microstructure study marks longs to the bid and shorts to the ask so reported PnL is not created by optimistic pricing [17].

The proper accounting is three separate books:

1. `BASE registry`: all 110 exits and any remaining BASE positions.
2. `STOP-VARIANT experimental`: the six orphan positions from entry through rule-consistent exit.
3. `ACCOUNT income`: commissions, funding, transfers, and realized exchange PnL reconciled to both books.

### The income census is incomplete as a trade ledger

The census shows **24 commission events**, **1 funding event**, and **2 realized-PnL events totaling +6.70 USDT demo**. A registry with 110 exits would normally generate many more order and commission records if every entry and exit were included. The supplied explanation that 24 commissions came from one entry burst suggests the census is filtered, paginated, event-typed, or limited to a subset of the loop.

No conclusion about profitability should be drawn from the **+6.70 USDT** until it reconciles to trade IDs. Exchange income endpoints can report commissions and realized PnL as separate event types, so summing only realized-PnL rows omits fees. The correct check is:

`Starting wallet + deposits - withdrawals + realized PnL + funding - commissions + unrealized PnL = ending wallet.`

Every term should be tied to timestamps and strategy tags. The current evidence cannot complete that identity.

### Case study: why post-only can make a backtest look worse or better

Suppose candle3 submits a passive buy after a downward candle sequence. If price immediately rebounds, the order may never fill. The paper book misses exactly the profitable reversal the candle-close backtest captures. If price continues falling, the resting bid is more likely to fill before further adverse movement. This is adverse selection: makers provide liquidity but can be exposed when abrupt moves sweep their quotes [17].

The opposite can also happen. A patient limit order can improve entry enough to offset missed trades. Whether post-only helps depends on queue position, cancellation latency, volatility, and subsequent path. None is represented by a simple same-close or next-open fill.

The recommendation is to run three execution shadows from the same signal stream: next-open taker, passive maker with actual queue behavior, and a no-fill counterfactual that records the market path after every missed order. That decomposition reveals whether the problem is signal decay, missed winners, adverse fills, or bookkeeping.

### Required paper-loop repair

For every signal, persist:

- strategy and immutable version;
- bar close time and signal-computation time;
- order submission, acknowledgment, first queue observation, fill, cancellation, and rejection times;
- intended and filled quantity;
- decision mid, best bid/ask, limit price, fill price, and next-open price;
- maker/taker flag, fee, funding, slippage, and realized PnL;
- maximum favorable and adverse excursion after signal;
- missed-order counterfactual PnL;
- registry versus experiment tag.

Backtesting never replaces dry-run validation [40], and backtests assume fills that may not occur with limit orders or insufficient volume [39]. The live contradiction is therefore not an embarrassment to hide. It is the most valuable information in the project.

**Decision-ready insight:** Stop adding strategy mutations until the 110-exit ledger is reconciled. Otherwise the EVO loop will optimize against an unidentified execution bug or selection mechanism.

## Curve After the 2023 Exploit: Recovery Without Normalization

### The protocol is active

Curve's official 2025 review reports a protocol that continued expanding after the 2023 Vyper exploit. It created **2,209 new pools in 2025**, up from **2,042 in 2024**, and annual DEX volume rose from about **$119B to $126B** [8]. Average TVL rose from **$2.86B to more than $3.05B** [8]. Lending transactions increased from **234,000 to more than 421,000**, and pool interactions rose from **11.8M to more than 25.2M** [8].

The product mix also broadened. crvUSD supply grew from below **100M to more than 361M** during 2025 [8]. YieldBasis was using more than **200M crvUSD** by year-end [8]. Curve expanded DEX infrastructure to more than nine additional chains and deployed its Block Oracle across more than 20 chains [8]. These facts contradict a simple “post-hack decline” narrative.

Yet the latest snapshot is weaker than the 2025 average. DefiLlama reports **$1.361B** of TVL, up **7.4% over 30 days** [11]. Relative to the official 2025 average of more than $3.05B, the snapshot is at most:

`1.361 / 3.05 = 44.62%` of that average,

or a decline of at least:

`1 - 1.361 / 3.05 = 55.38%.`

This comparison is approximate because snapshot scope and annual-average methodology may differ. It nevertheless prevents the report from using the 2025 growth figures as if they described the present capital base.

The recent activity numbers are meaningful but lower in pace. DefiLlama shows **$3.45B** of 30-day DEX volume and **$202.84M** over 24 hours [11]. The 30-day average is:

`$3.45B / 30 = $115M per day.`

The official 2025 annual volume implies:

`$126B / 365 = $345.2M per day.`

The recent 30-day pace is roughly one-third of that annual average. Again, methodology and regime differ, so this is a scale comparison, not a precise growth rate.

### Fees, revenue, and incentives tell a mixed story

Current 30-day protocol fees are **$4.35M**, of which **$1.3M** is protocol revenue [11]. DefiLlama reports trailing annualized fees of **$63.09M** and revenue of **$31.98M** [11]. Multiplying the current month by 12 gives only **$52.2M fees** and **$15.6M revenue**, below the trailing figures. The gap indicates that the latest month is weaker than the trailing average or that the annualized series uses a different methodology.

The quarterly table reinforces that caution:

| Period | Gross revenue | Cost of revenue | Gross profit | Incentives | Earnings |
|---|---:|---:|---:|---:|---:|
| Q4 2025 | $21.51M | $9.70M | $11.82M | $13.88M | -$2.06M |
| Q1 2026 | $17.60M | $8.92M | $8.68M | $8.35M | +$327.92K |
| Q2 2026 | $12.04M | $6.78M | $5.26M | $6.45M | -$1.19M |
| Q3 2026, partial | $7.32M | $4.70M | $2.62M | $2.98M | -$357.81K |

The revenue figures are derived as cost plus gross profit from DefiLlama's table; the remaining values are reported directly [11]. Q3 is explicitly partial and should not be compared as a full quarter. The direction from Q4 2025 through Q2 2026 is still unfavorable: gross revenue and gross profit decline, while incentives exceed gross profit in Q4 and Q2.

This tension matters for CRV. Protocol usage can grow while token value accrual remains diluted by emissions and incentives. Conversely, lower incentive spending may reduce reported activity without destroying the protocol's core product. A trading vehicle need not be a good long-term investment, but unstable incentive economics can create discontinuities that contaminate research generalization.

### Security recovery is real but incomplete

DefiLlama records the July 30, 2023 incident as a **$61.7M** reentrancy exploit caused by a Vyper compiler bug [11]. A governance record concerning the affected JPEG'd community states that the team recovered **90%** of exploited funds and made JPEG'd users whole [5]. That response helped restore functionality and confidence, but it did not remove smart-contract, oracle, frontend, or collateral-contagion risk.

Curve's official review also describes a later DNS incident in which the frontend failed while the contracts continued operating [8]. That distinction is structurally important. A centralized interface compromise can disrupt users and prices even when core contracts are intact. For a CRV perp, the relevant event is not only permanent protocol loss; temporary uncertainty can change spot-perp basis, liquidations, and funding.

A March 2, 2026 LlamaLend event shows that post-2023 risk remains. DefiLlama classifies it as a **$240,000 token and share accounting donation attack** [11]. A detailed account says the sDOLA/crvUSD market attack hard-liquidated **27 active borrowers** [23]. The larger affected debt or position exposure should not be confused with the $240,000 incident amount. The case is a reminder that isolated-market design can contain direct losses while still creating borrower liquidations and reputational shocks.

### Case study: recovery without normalization

Curve's post-hack path combines three facts that are easy to oversimplify. First, the protocol survived a $61.7M exploit. Second, its 2025 volume, pools, crvUSD supply, and interactions expanded [8]. Third, current TVL and recent volume are materially below the 2025 averages [11].

The mechanism is product diversification rather than a return to a static pre-hack equilibrium. crvUSD, LlamaLend, YieldBasis, FXSwap, and multichain deployments add new revenue and risk channels. FXSwap moved from concept to pilot markets for currencies including CHF, BRZ, and IDR in 2025 [8]. LlamaLend V2 removes the requirement that crvUSD be the sole borrowable asset and supports markets such as ETH/USDC and BTC/USDT [8].

For researchers, that is a double-edged feature. More products create events, liquidity migrations, and mean-reversion opportunities, but they also make CRV returns increasingly conditional on protocol-specific governance and collateral decisions. The recommendation is to retain CRV as an event-rich testbed while estimating the base signal elsewhere.

**Decision-ready insight:** Curve has recovered operationally, but its changing product mix and weaker current capital base make CRV a moving target. That favors a secondary stress-test role.

## CRV Supply, Unlocks, Wallets, and Value Accrual

### Supply schedule and allocation

Curve launched CRV in August 2020 with a fixed maximum supply of approximately **3.03B tokens** [1]. The documented allocation is:

| Allocation | Share | Tokens |
|---|---:|---:|
| Community emissions | 57.0% | 1,879M CRV |
| Core team | 26.4% | 801M CRV |
| Early users | 5.0% | 152M CRV |
| Community reserve | 5.0% | 152M CRV |
| Investors | 3.6% | 108M CRV |
| Employees | 3.0% | 91M CRV |

These are the official token-documentation allocations [1]. The large team allocation explains why founder and team-wallet events have historically mattered, but allocation is not the same as current liquid ownership.

The critical 2026 conclusion is that there is no remaining private vesting cliff in the documented schedule. Curve says the initial **1.3B** vested supply completed in **August 2024**, the final team unlock finished then, and the remaining roughly **1.7B** is emitted to liquidity providers over approximately **200 years** [1]. A calendar listing a “team unlock” after August 2024 would therefore conflict with the official documentation unless it refers to a separate wallet transfer rather than contractual vesting.

### Epoch emissions are the actual known supply catalyst

CRV's immutable epoch schedule reduces emission by a factor of `2^(1/4)`, about **1.189**, each year, equivalent to roughly **15.9%** [12]. Epoch 5 emitted **115,545,593.17 CRV** from August 2025 to August 2026. Epoch 6 emits **97,161,875.06 CRV** from August 2026 to August 2027 [12].

The annual reduction is:

`115,545,593.17 - 97,161,875.06 = 18,383,718.11 CRV.`

The percentage decline is:

`18,383,718.11 / 115,545,593.17 = 15.91%.`

The next known step is due **August 12, 2027**, reducing emissions to about **223,800 CRV per day** [12]. An annualized approximation is:

`223,800 x 365 = 81,687,000 CRV per year.`

The exact annual total can differ slightly with epoch timing and contract arithmetic. The schedule is implemented by calling `update_mining_parameters()` after the one-year mark; in 2026, the new rate was applied 19 seconds after the epoch opened [12].

This is not a bullish “halving” in the Bitcoin sense. Emission falls, but positive supply continues. New CRV enters circulation through gauge-weighted emissions allocated by veCRV votes [12]. Those emissions can support liquidity and activity, while also creating natural sell pressure from recipients.

### Locking and revenue sharing are not burning

Users receive veCRV by locking CRV for between one week and four years, with longer locks receiving more veCRV [4]. veCRV is non-transferable; the holder regains CRV only when the lock expires [4]. Benefits include governance, boosted rewards, and a share of weekly fee revenue [4].

Locking can reduce immediately tradable supply, but it does not destroy the token. A buyback would use protocol assets to purchase CRV, and a burn would reduce CRV supply. The official materials reviewed here document neither a systematic CRV buyback nor a CRV burn.

The “mint and burn” documentation sometimes cited in this context belongs to crvUSD. crvUSD is minted by its authorized minter, and burning reduces crvUSD balances and total supply, including when debt ceilings are lowered [25]. It does not describe burning CRV. Confusing the two would materially overstate CRV's value-accrual mechanism.

Curve did add treasury retention. In June 2025, the DAO voted to direct **10% of protocol revenue** to a dedicated treasury; previously almost all fees were redistributed to stakeholders and liquidity providers [8]. A treasury can finance development or interventions, but it is not automatically a CRV buyback fund.

### Founder and team wallet risk

The strongest documented founder-risk case occurred in June 2024. CRV fell more than **25%** to about **$0.262** as Michael Egorov's collateralized positions were liquidated [7]. Arkham estimated **$140M of CRV positions** were liquidated across several protocols, after Egorov borrowed stablecoins from Inverse, UwU Lend, Fraxlend, and LlamaLend against CRV [7]. UwU liquidations added more than **$5M** [7].

The prior 2023 response also involved direct token sales. One report states that Egorov sold **106M CRV for $46M** in August 2023 [7]. Other contemporary reporting used a different dollar total, so the defensible fixed fact here is the 106M token amount and the existence of large negotiated sales, not a single universally agreed cash figure.

The mechanism is reflexive collateral concentration. A large holder borrows against CRV. Falling CRV lowers collateral value, triggering liquidation. Forced sales or anticipated liquidations pressure price further, changing perp liquidations, funding, and order-book depth. That regime is highly relevant to a mean-reversion strategy: a move that looks statistically extreme may be a self-reinforcing solvency event rather than a transient deviation.

No reliable current source in this research produced a complete 2026 Egorov or team-wallet inventory. It would be unsafe to say the concentration has disappeared, and equally unsafe to claim the 2024 exposure remains. The operational answer is to subscribe to labeled-wallet alerts and treat any position estimate as time-stamped data, not a permanent fundamental fact.

### Case study: the 2024 liquidation as a regime break

A generic oversold model expects price pressure to attract buyers and revert. In June 2024, the pressure was tied to collateral liquidation across multiple protocols. Each price decline mechanically weakened loans and increased the probability of additional forced sales. The statistical signal and the economic mechanism pointed in opposite directions.

This case explains why CRV is a strong stress test but a weak sole discovery market. A strategy that succeeds only by learning the frequency and recovery pattern of founder-liquidation episodes is not a general mean-reversion strategy. Conversely, a strategy first validated on BTC and then surviving CRV's reflexive events has stronger evidence of robustness.

**Decision-ready insight:** There is no future team-unlock cliff in the documented schedule, but continuing emissions and event-driven concentrated-holder risk remain. Do not replace one risk model with the other.

## Binance Perp Microstructure Versus CRV's Alternatives

### Two CRV snapshots reveal why “typical” needs a distribution

The September 2 market table records CRV at **$0.38**, with **$143.19M** of 24-hour volume, **$28.49M** of open interest, **+0.0100%** current funding, and **+0.0030%** seven-day average funding [26]. A later direct Binance snapshot records CRV at **$0.3527**, with **$44,942,806.41** of 24-hour quote volume, **122,915,933.4 CRV** of base volume, a **$0.3823 high**, a **$0.3512 low**, and **421,546 trades** [2].

The volume change is:

`44.9428M / 143.19M - 1 = -68.62%.`

That does not mean stable liquidity fell 68.62% in two days. Rolling 24-hour windows respond strongly to volatility and event turnover. It means a single observation cannot support a “typical daily volume” claim. A defensible typical value requires a median and percentile range over many daily snapshots.

At the direct order-book snapshot, CRV's best displayed prices implied a spread of approximately **2.8349 bp**. Displayed dollar depth was approximately:

| CRV depth band | Bid depth | Ask depth |
|---|---:|---:|
| Within 10 bp of midpoint | $31,243.57 | $19,243.02 |
| Within 50 bp of midpoint | $217,294.66 | $169,697.17 |

These values are calculated from the raw Binance order book [13]. They are snapshots, not guarantees. Orders can cancel before execution, and the team's own order joins behind existing queue volume.

### Peer snapshot matrix

| Perp | 24h quote volume | Open interest | Spread | 10 bp bid/ask depth | 50 bp bid/ask depth | Evidence status |
|---|---:|---:|---:|---:|---:|---|
| CRVUSDT | $44.94M later snapshot; $143.19M Sep 2 | $28.49M Sep 2 | 2.8349 bp | $31.24K / $19.24K | $217.29K / $169.70K | Complete point snapshot [2][13][26] |
| COMPUSDT | $4.839M | Not captured | 5.0904 bp | $2.014K / $2.209K | $40.456K / $49.069K | Ticker and depth captured [32][36] |
| 1INCHUSDT | Not captured reliably | Not captured | Not captured | Not captured | Not captured | Do not infer |
| SUSHIUSDT | $6.053M | Not captured | Not captured | Not captured | Not captured | Ticker only [33] |
| LDOUSDT | $24.298M | 41,767,103 LDO, about $16.48M at $0.3945 | Not captured | Not captured | Not captured | Ticker and OI captured [34][31] |

Among the measured peer values, CRV's later $44.94M volume is about **1.85 times LDO**, **7.42 times SUSHI**, and **9.29 times COMP**. CRV also dominates COMP's point depth:

- 10 bp bid: `31,243.57 / 2,013.53 = 15.52x`.
- 10 bp ask: `19,243.02 / 2,208.63 = 8.71x`.
- 50 bp bid: `217,294.66 / 40,456.46 = 5.37x`.
- 50 bp ask: `169,697.17 / 49,069.01 = 3.46x`.

CRV's spread is also narrower than COMP's: `5.0904 / 2.8349 = 1.80x`, meaning COMP is roughly 80% wider in this matched cache snapshot. This does not prove CRV is always the most liquid named DeFi alt. It does show that option (d), rotating automatically to COMP, SUSHI, or LDO, lacks support from the current liquidity evidence.

The 1INCH data gap is important. A comparison table should not silently substitute spot volume, another venue, or a stale date. Before any alt rotation, the lab should capture all five contracts from the same endpoint within the same minute for at least 30 days.

### BTC and ETH change the scale entirely

At the September 2 snapshot, BTCUSDT had **$16.52B** of 24-hour volume and **$8.45B** of open interest [26]. ETHUSDT had **$12.18B** and **$5.67B** [26]. Against CRV's same-snapshot **$143.19M** volume and **$28.49M** OI, BTC was about:

`16.52B / 143.19M = 115.37x` the volume,

and:

`8.45B / 28.49M = 296.60x` the open interest.

Using the later direct snapshots makes the volume difference still larger. BTC showed roughly **$19.84B** of 24-hour quote volume versus CRV's **$44.94M**, about **441x**. The point BTC spread was about **0.0123 bp**, versus CRV's **2.8349 bp**, making CRV roughly **230x wider**. Displayed BTC depth within 10 bp was approximately **$18.18M bid and $15.16M ask**, versus CRV's **$31.24K and $19.24K**. That is roughly **582x** and **788x** as much displayed depth. Within 50 bp, BTC's point depth was about **$32.10M bid and $30.83M ask**, around **148x** and **182x** CRV's.

These ratios should not be used to project fill size linearly. They make the structural point: BTC lets the lab test the indicator family with far less sensitivity to one queue, one protocol announcement, or one holder liquidation.

### Liquidity is not only a cost; it changes the observed signal

Crypto microstructure research finds that spreads, order-flow imbalance, and liquidity shocks predict both near-term returns and execution costs [17]. Wider spreads can reflect deteriorating liquidity or uncertainty [17]. Persistent order flow creates short-term market impact as liquidity providers adjust quotes [17].

That produces a nontrivial trade-off. Thin markets can exhibit larger apparent deviations, so backtested gross edge may be higher. But the same low liquidity raises impact, adverse selection, and missed-fill risk. Cross-sectional crypto research finds that low liquidity raises transaction costs and can dampen trading and strategy profitability [15].

For this project, moving to BTC is not based on a claim that BTC must have a larger gross mean-reversion edge. It is a falsification design. If zscore 2.0 fails on BTC but succeeds on CRV, the likely mechanisms narrow to CRV-specific volatility, microstructure, or events. If it succeeds on both, transferability becomes more credible. If it succeeds on BTC and fails on CRV, the alt execution layer is likely erasing it.

### Case study: CRV versus COMP

At the captured moment, CRV offered roughly nine times COMP's 24-hour quote volume, a narrower spread, and several times more displayed depth. Rotating from CRV to COMP would therefore trade one idiosyncratic DeFi governance token for another while making execution conditions worse.

The mechanism matters. A wider spread does not merely subtract a fixed cost. It changes when a passive order fills and increases the price movement required before a trade is profitable. A same-close edge measured in a few basis points can disappear even when the gross return series looks similar.

The implication is that option (d) is not supported by name-based peer substitution. The recommendation is to keep CRV as the alt benchmark unless a synchronized 30-day panel shows a peer with a better combination of depth, spread, volume, funding stability, and cross-asset edge.

**Decision-ready insight:** CRV is a relatively strong DeFi-alt perp, but a weak general-purpose primary market. That combination is exactly why option (c) beats both abandoning it and relying on it alone.

## Funding, Open Interest, and Execution Regimes

### Recent CRV funding distribution

The fully calculated recent subwindow contains **200 eight-hour CRVUSDT funding observations**. It has:

- mean: **+0.00167427% per funding event**;
- median: **+0.0022905%**;
- sample standard deviation: **0.00745299%**;
- minimum: **-0.025754%**;
- maximum: **+0.010000%**;
- positive observations: **64.5%**;
- zero observations: **0%**;
- simple annualized mean at three events per day: **1.83333%**.

These statistics are calculations from the raw Binance observations [27]. They describe the captured recent interval, not all of 2025-2026. The longer retrieved record contains 500 entries beginning in March 2026 [10], but the complete earlier history needed to meet the requested full-period distribution was not available in a safely computable form.

The annualization is:

`0.00167427% x 3 x 365 = 1.83333% per year.`

It is simple, not compounded, and assumes a trader is continuously positioned on the paying side for every interval. A strategy that alternates long and short, holds briefly, or is flat at funding time will realize a different amount.

The distribution is capped on the positive side at **+0.01%** in the sample but reaches **-0.025754%** on the negative side. That negative tail matters for short or long books depending on the funding sign convention and position direction. Funding must be assigned trade by trade, not represented by the mean.

### Open interest is modest relative to majors and variable within CRV

CRV's September 2 open interest was **$28.49M** [26]. A later direct snapshot implied about **$24.43M** when the reported contract quantity was multiplied by the $0.3527 last price. A roughly 14% difference over nearby snapshots is plausible in an event-driven alt and warns against treating OI as a fixed capacity parameter.

BTC's same-table OI was **$8.45B**, and ETH's was **$5.67B** [26]. A signal that needs CRV-specific leverage buildup may not transfer to BTC. Conversely, a signal that remains after normalizing by funding and OI change is more likely to reflect general price dynamics.

The paper loop recorded only **one funding event** in its income census. With positions across 3.5 weeks, that could mean most positions avoided funding timestamps, the endpoint was filtered, or records were missing. It cannot be reconciled without position holding intervals. Funding should be joined using `symbol`, `position direction`, `notional`, `funding timestamp`, and `funding rate`.

### Funding can create or erase mean reversion

Positive funding often indicates that longs pay shorts, while negative funding reverses the direction. An extreme positive rate can accompany crowded bullish positioning; a subsequent price reversal may look like technical mean reversion but is partly a leverage unwind. Negative funding can produce the opposite squeeze.

For zscore and candle3, the lab should add funding-state strata without optimizing thresholds. Predefine, for example, negative, near-zero, ordinary positive, and capped positive states using economically fixed boundaries or historical exchange conventions. Then report the frozen strategy in each stratum. Do not choose the best stratum after inspection; that would create another trial family.

Open-interest changes should be handled similarly. Price down plus OI up can indicate new shorts or trapped longs, while price down plus OI down can indicate deleveraging. Those interpretations are not uniquely identified from aggregate OI, so they should be treated as descriptive states rather than causal labels.

### Maker execution creates a different conditional sample

The live loop uses post-only maker execution, while the backtest charges taker fees. A maker adds liquidity by resting; a taker removes existing liquidity immediately [38]. This changes both costs and which signals become trades.

In a high-depth market such as BTC, a passive order may have many orders ahead of it, but the market is less likely to gap through a thin book. In CRV, the queue may be shorter in dollars, yet a modest market order can move through several levels. The choice is not simply “maker cheap, taker expensive.” It is “maker uncertain fill with adverse selection” versus “taker certain immediate execution with spread and impact.”

A useful execution frontier for each signal is:

1. Immediate marketable entry at observed bid/ask.
2. Passive entry at best bid/ask for a fixed time.
3. Passive entry one tick inside only if it remains maker.
4. Cancel and cross after a fixed timeout.
5. No trade after timeout.

The policy must be frozen before evaluating PnL. Otherwise timeout and price-offset tuning become another hidden grid.

### Failure scenarios

**Funding shock:** A protocol event drives CRV funding to the sample minimum or beyond. A strategy that appears profitable before funding loses after carrying a position through several events.

**OI liquidation cascade:** Price moves beyond a zscore threshold while OI remains high. Mean reversion is delayed by forced liquidation, reproducing the founder-collateral case.

**Thin-book mirage:** Displayed 10 bp depth cancels before the order arrives. Backtested price impact is understated.

**Missed rebound:** A post-only bid never fills during a sharp reversal. The signal is correct, but the paper strategy records no winner.

**Adverse maker fill:** The passive order fills only because price continues against it. The signal appears worse under maker execution than under a next-open taker rule.

**Decision-ready insight:** The recent average funding rate is small, but its dispersion and interaction with holding times matter more than its mean. Funding and OI must be features of evaluation, not extra optimization knobs.

## Structural Events Ahead: Known Dates, Product Catalysts, and Regulation

### Known token event: August 12, 2027

The clearest scheduled CRV event is the next annual emission reduction on **August 12, 2027**, to about **223,800 CRV per day** [12]. There is no documented future team or investor unlock cluster after the final August 2024 vesting [1].

The trading implication is nuanced. A predictable 15.9% emission reduction may already be anticipated. Its immediate price effect depends on how much emitted CRV is sold, locked, or recycled into gauges. The research design should mark the epoch transition as an event window but should not assume a bullish effect.

### LlamaLend V2 and protocol expansion

LlamaLend V2 is no longer merely a distant roadmap item. Curve's 2026 updates report that it went live on Ethereum, with average crvUSD borrow rates falling by nearly two-thirds and borrower-minted crvUSD increasing **29%** in the cited recap [9]. Earlier updates describe Optimism deployment, legacy LlamaLend V1 deprecation, and rising veCRV fee flows [9].

The architecture broadens the set of borrowable assets and isolated markets [8]. That can increase protocol revenue and CRV governance relevance. It can also create more oracle, share-accounting, and collateral-liquidation events, as the March 2026 donation attack illustrates [11].

FXSwap and cross-chain expansion add another catalyst family. Pilot fiat markets were being tested in 2025 [8], while Curve expanded across multiple additional chains [8]. These initiatives can change fee composition and user flows without translating one-for-one into CRV perp liquidity.

### ETF-adjacent access exists, but it is not a US CRV ETF

Valour Curve DAO (CRV) SEK is an exchange-traded product tracking CRV [24]. It launched on **May 7, 2025**, trades in SEK, carries a **1.9% management fee**, and is described as fully hedged by the respective digital asset [24]. Spotlight lists ISIN **CH1108679064** and instrument type **ETP** [37].

This product provides a regulated wrapper in its market, but it should not be described as a US spot ETF. The SEC's July 29, 2025 in-kind order applies to bitcoin and ether ETPs [29]. CRV is not named. The structural advantage therefore remains concentrated in BTC and ETH: large US ETPs can create and redeem in kind, while CRV's wrapper is smaller, regional, higher-fee, and not shown here to influence Binance perp flows.

### GENIUS Act scenario for crvUSD

The GENIUS Act became Public Law 119-27 on **July 18, 2025** [30]. Its summary establishes a framework for payment stablecoins redeemable at a fixed value, limits issuance for US persons to permitted issuers subject to exceptions, and requires one-to-one reserves and disclosures [30]. Three years after enactment, digital-asset service providers face restrictions on offering stablecoins not issued by permitted issuers [30]. The act takes effect at the earlier of 18 months after enactment or 120 days after final implementing regulations [30].

The OCC issued a proposed rule on June 22, 2026 concerning AML, sanctions, supervision, and enforcement for OCC-supervised permitted payment stablecoin issuers [28]. Neither source names crvUSD or CRV. Whether a decentralized overcollateralized protocol fits each definition, exception, or service-provider obligation requires legal analysis beyond this report.

The regime scenario is nevertheless relevant. If US interfaces or service providers restrict access to non-permitted stablecoins, crvUSD demand and Curve routing could change. If decentralized protocols receive workable treatment, regulatory clarity could support adoption. The correct research treatment is an event flag around final rules and major platform responses, not a predetermined long or short bias.

### Event matrix

| Event | Status | Date or horizon | Potential CRVUSDT regime effect | Research treatment |
|---|---|---|---|---|
| CRV team vesting | Complete | August 2024 | Removes private cliff narrative | Do not add future unlock shock |
| Epoch 6 emission | Active | Aug 2026-Aug 2027 | Ongoing gauge-recipient supply | Track daily emitted value |
| Next emission cut | Scheduled | Aug 12, 2027 | Lower flow issuance | Predefined event window |
| LlamaLend V2 | Live/expanding | 2026 | New revenue and liquidation channels | Protocol-event flag |
| Legacy LlamaLend V1 deprecation | Reported transition | 2026 | Liquidity migration | Track market-level TVL |
| Valour CRV SEK ETP | Live | May 7, 2025 launch | Regional wrapper demand | Track flows only if disclosed |
| US in-kind crypto ETP treatment | BTC/ETH only in cited order | July 29, 2025 | Strengthens major-perp structural case | Not a CRV catalyst |
| GENIUS implementation | Law plus rulemaking | Effective-date process ongoing | Possible crvUSD access change | Legal/event monitoring |
| Founder-wallet concentration | Current state unverified | Continuous | Potential liquidation or sale shock | On-chain alert, no static estimate |

### Case study: ETF adjacency favors the control market, not CRV

It would be tempting to call the Valour product proof of institutional CRV adoption. The more precise conclusion is that regulated access exists, while the major structural ETP machinery remains concentrated in BTC and ETH. The SEC's in-kind policy names those two assets, not CRV [29].

That divergence supports BTC as the primary control. BTC is not only deeper on Binance; it also has a more developed institutional creation-redemption channel. A mean-reversion effect that survives there is less likely to depend on a thin wrapper, a single DAO vote, or a founder wallet.

The recommendation is to monitor Valour trading and assets if reliable data become available, but not to promote CRV based on the product's existence. Its **1.9% fee** and regional SEK listing distinguish it sharply from the major US spot products [24].

**Decision-ready insight:** The known 2027 supply date is manageable; the larger regime risks are unscheduled governance, lending, regulatory, and wallet events. Those are reasons to preserve CRV as a stress test, not to center discovery on it.

## Four Vehicle Options Scored Against the Evidence

### Decision matrix

| Option | Edge discovery | Execution realism | Generalization | Event diversity | Current evidence | Call |
|---|---|---|---|---|---|---|
| (a) Keep CRV primary | High apparent deviations, but CRV-specific | Moderate to weak | Weak | High | Paper losses and timing failure unresolved | NO-GO |
| (b) Move entirely to BTC/ETH | Cleanest costs and scale | Strong | Strong for majors, weak for alts | Lower protocol-specific diversity | Best falsification, loses alt stress | CONDITIONAL, not preferred |
| (c) Major primary plus CRV testbed | Separates generic from idiosyncratic edge | Strong control plus hard stress | Strongest | High | Uses both liquidity and event evidence | GO |
| (d) Rotate to best alt | Potentially useful if synchronized panel supports it | Unknown | Still alt-specific | Medium-high | Named peers do not beat CRV in captured data | NO-GO now |

### Option (a): CRV remains primary

The best argument for (a) is that CRV is liquid enough for small research size and rich in the volatility, liquidation, funding, and governance events that mean-reversion systems seek. It is also more liquid than COMP, SUSHI, and LDO on the available volume snapshots, and much deeper than COMP at the captured instant [2][36][34][33][32].

The objection is identification. Every model has been discovered and tuned inside one CRV sample containing protocol changes, emission steps, and an evolving market. The paper loop then produces negative means for every registry strategy. Keeping CRV primary would encourage the next mutation to learn those same idiosyncrasies.

Call: **NO-GO, 85% confidence**. CRV should not remain the sole or primary discovery vehicle.

### Option (b): move entirely to BTC or ETH

The best argument for (b) is execution. BTC and ETH have orders of magnitude more volume and OI than CRV [26]. BTC's captured spread and depth make same-signal execution substantially less sensitive to a small order. Academic evidence also suggests BTC and ETH microstructure variables lead price changes and volatility in other cryptocurrencies [16].

The objection is domain shift. A strategy can work on BTC yet fail on the alt perps where the team ultimately wants to trade. Removing CRV would also remove the stress conditions most likely to expose liquidation, funding, and queue failures.

Call: **CONDITIONAL GO only if resources permit one market, 70% confidence**. If the team can maintain two synchronized pipelines, option (c) is superior.

### Option (c): BTC primary plus CRV testbed

This design makes each market answer a different question:

- BTC: Is the signal present under deep liquidity, narrow spreads, major-led information flow, and less protocol-specific event contamination?
- CRV: Does that frozen signal survive lower depth, wider spread, protocol governance, emissions, lending incidents, and concentrated-holder risk?

The same code, bar construction, signal timestamp, cost definitions, and reporting must run on both. Parameters should be frozen before viewing the second market. This is not a search for whichever asset gives the better backtest. It is a mechanism test.

Call: **GO, 82% confidence**. This is the recommended architecture.

### Why BTC rather than ETH as the first major

ETH is economically closer to Curve and DeFi. That similarity is useful later, but it is a weaker first falsification. A CRV strategy that transfers to ETH may still be learning DeFi beta, Ethereum gas/liquidity cycles, or correlated protocol positioning.

BTC supplies the cleanest contrast. Its September 2 volume and OI exceed CRV's by roughly 115x and 297x [26], and crypto microstructure research identifies BTC and ETH as leaders for other assets [16]. Testing BTC first asks whether the mean-reversion family exists without Curve-specific fundamentals.

ETH should be the third market after the BTC/CRV paired test, not a substitute for it. If BTC fails and both ETH and CRV pass under frozen rules, the evidence would point toward a DeFi or smart-contract-platform factor rather than a universal crypto effect.

### Option (d): rotate to another alt

The best candidate in the captured peer set by volume is LDO at **$24.30M**, below CRV's later **$44.94M** and far below its September 2 **$143.19M** [34][2][26]. SUSHI and COMP are lower still [33][32]. COMP's spread and depth are worse than CRV's at the captured instant [36][13].

The evidence does not support paying migration cost merely to exchange one governance token for a thinner one. A future synchronized panel could identify a better alt. The scoring function should be frozen in advance, perhaps combining median daily volume, median spread, 10 bp depth, funding variability, OI, data completeness, and frozen-strategy next-open performance.

Call: **NO-GO now, 78% confidence**. Reconsider only after a same-time, 30-day panel including 1INCH.

**Decision-ready insight:** Option (c) does not split the difference. It separates causal questions. BTC estimates portability; CRV estimates survivability.

## Migration Experiment: Which Strategies Go to BTC First

### Priority 1: zscore threshold 2.0

Zscore 2.0 is the first test because it has the smallest timing deterioration: **+11.40% same-close versus +11.07% next-open**, only **0.33 points** across **93 trades**. Its dose response has an economically interpretable elbow. Threshold 2.5 produces **+6.63% over 65 trades**; moving to 2.0 adds 28 trades and 4.77 points, while moving to 1.5 adds 37 trades and no same-close improvement.

The low trade count is both strength and weakness. It limits cost and mutation opportunities but produces wide uncertainty. On BTC, freeze threshold 2.0, lookback, side rules, exits, stops, and sizing. Do not retune because BTC has lower volatility; volatility normalization is already the zscore mechanism.

GO to BTC research: **Yes, first.** GO to capital: **No.**

### Priority 2: baseline candle3

Baseline candle3 supplies breadth. It retains **+10.54% next-open over 438 trades** from **+12.70% same-close**, and it is positive in 9 of 11 fold summaries. The larger sample makes execution diagnosis easier than zscore's 93 trades.

Do not port EVO-0002 as the default. Its next-open improvement is only 0.16 points for 145 added trades. Run the baseline first, then add EVO-0002 as a preregistered ablation. This sequence shows whether the RSI exit adds value on an untouched asset or only in the CRV discovery sample.

GO to BTC research: **Yes, second.** GO to capital: **No.**

### Priority 3: rsi_fade

Rsi_fade remains positive at **+9.02% next-open over 382 trades**, versus **+10.58% same-close**. It deserves replication, but it is conceptually closer to zscore mean reversion and offers less independent mechanism diversity than candle3.

GO to BTC research: **Yes, third.** GO to capital: **No.**

### Exclude wr14

Wr14's **-14.64% next-open** result fails the executable-timing gate. Porting it unchanged would spend a new asset as a debugging dataset. Rebuild the timestamp semantics first, then preregister a new version under a new strategy identifier. The old result should remain in the trial ledger.

GO to BTC unchanged: **No.** Rebuild research: **Only after core ledger work.**

### Experimental sequence

**Phase 0 - Reconciliation before new tests**

1. Explain `tw`, fold net, sizing, compounding, and reset conventions.
2. Reconcile 110 exits with strategy counts and exchange events.
3. Separate BASE and stop-variant books.
4. Confirm signal and order timestamps.
5. Freeze cost and execution policies.

**Phase 1 - Identical historical port**

Run zscore 2.0, candle3, and rsi_fade on BTCUSDT over exactly **2025-07-07 through 2026-08-11**, using the same 9,601 one-hour timestamp grid where exchange data exist. Use next-open as the primary fill. Report same-close only as a leakage sensitivity. Do not optimize any parameter.

**Phase 2 - Cross-market matrix**

Create aligned period returns for all frozen candidates on BTC and CRV. Include the rejected mutations as named alternatives, not hidden failures. This matrix enables PBO-style and SPA-style analysis, whose procedures require all trial paths [20][19].

**Phase 3 - Execution bounds**

For each signal, calculate:

- optimistic bound: same close, clearly labeled non-executable sensitivity;
- primary historical estimate: next open plus taker fees;
- immediate executable estimate: bid/ask plus impact;
- passive paper estimate: actual post-only fills;
- missed-order counterfactual.

The production expectation should sit between realistic taker and observed passive outcomes, not between same-close and next-open abstractions.

**Phase 4 - Untouched time test**

Freeze the entire process before opening a later sample. The sample must include every signal, including periods when orders miss. No mutation may be promoted based on interim results. Forward testing should run long enough to cover multiple volatility and funding states; cross-asset and multi-cycle validation is recommended because behavior can differ materially by pair [41].

**Phase 5 - Promotion rule**

Promotion requires all of the following:

1. Positive next-open result on BTC and CRV, or a preregistered rationale for a CRV-only effect.
2. No sign reversal under realistic costs.
3. Positive trade-level expectancy with a confidence interval calculated from the complete return series.
4. Paper results directionally consistent with historical results.
5. No unexplained wallet or income reconciliation difference.
6. Selection-adjusted evidence using the reconstructed trial matrix.
7. A maximum drawdown and tail-loss limit chosen before evaluation.

The exact numeric thresholds should be governance decisions made before the new results, not invented after seeing them.

### Failure interpretations

| BTC result | CRV result | Likely interpretation | Action |
|---|---|---|---|
| Pass | Pass | Candidate transferable | Continue paper on both |
| Pass | Fail | Alt execution or CRV event risk erases edge | Keep BTC, diagnose CRV |
| Fail | Pass | CRV-specific effect or overfit | Do not call universal; seek mechanism |
| Fail | Fail | Strategy family unsupported | Stop or redesign from first principles |

### Case study: zscore as the first falsification

Zscore's appeal is not its **+11.40%** headline. It is the combination of near-parity under next-open and a threshold response that improves from 2.5 to 2.0 but not from 2.0 to 1.5. That pattern is more plausible than a monotonic reward for adding trades.

BTC is the harsh test. Its lower spread and deeper book remove one excuse for failure, while its different fundamentals remove Curve-specific event dependence. If the frozen zscore model fails there, the result is informative even if disappointing.

The recommendation is therefore to spend the cleanest untouched major-market test on the cleanest existing timing result. Do not spend it on wr14 or on the higher-turnover EVO-0002 mutation.

**Decision-ready insight:** Test zscore 2.0, candle3 baseline, and rsi_fade in that order. Every other candidate is either execution-broken, turnover-dilutive, or already rejected.

## Synthesis: Edge, Liquidity, Fundamentals, and Evidence Quality

### Comparative framework

| Dimension | BTC primary | CRV primary | BTC plus CRV | Peer-alt rotation |
|---|---|---|---|---|
| Mechanism identified | General crypto price dynamics | CRV plus protocol events mixed | Separates general from idiosyncratic | Still mixes alt-specific effects |
| Execution friction | Lowest in evidence | Moderate and variable | Measured in both regimes | Often worse than CRV in captured peers |
| Scope | Major-perp portability | One DeFi token | Major plus DeFi stress | Another narrow alt |
| Evidence base | Deep market, institutional ETP channel | Rich lab history but negative paper loop | Strongest comparative design | Insufficient synchronized data |
| Time horizon | Best for scalable validation | Best for event stress | Best overall | Premature |
| Main trade-off | May have smaller gross deviations | Higher apparent edge may be untradeable | More engineering and data | Migration without clear benefit |

The central tension is that CRV's disadvantages as a primary market are advantages as a stress test. Its protocol is active, with expanding products and meaningful fees [8][11]. Those same products create governance, liquidation, stablecoin, and security events that can alter the return process. CRV's thinner book may show larger reversals, but it also makes passive fills more selective and taker execution more expensive.

BTC has the opposite profile. It offers much more volume, OI, and depth, and much narrower spreads [26]. That reduces measurement noise from execution but may also reduce the gross anomalies that attracted the search. A BTC failure does not prove CRV's result is false; it shows the result is not broadly portable under the frozen implementation.

The second tension is between historical breadth and execution truth. Candle3 has hundreds of trades and strong fold signs. Zscore has only 93 trades but much better timestamp parity. Wr14 has a positive full-window number but fails the honest timing substitution. The paper loop then puts all four means below zero. The evidence hierarchy should be:

1. Correct timestamp and fill semantics.
2. Reconciled forward behavior.
3. Selection-adjusted out-of-sample performance.
4. Aggregate backtest return.

The project currently has strength at level 4, partial evidence at level 3, a serious contradiction at level 2, and a clear wr14 failure at level 1.

The third tension is between protocol recovery and token value accrual. Curve's 2025 activity grew [8], yet current TVL is much lower than the 2025 average [11][8], quarterly earnings are mostly negative after incentives [11], and CRV continues emitting nearly 97.2M tokens in the current epoch [12]. veCRV locking and fee sharing may support demand [4], but no CRV burn or systematic buyback was documented. A healthy protocol does not mechanically imply a rising token or a stable perp regime.

The fourth tension is institutional access. CRV has a legitimate European ETP [37][24], but US in-kind ETP mechanics in the cited SEC order are specific to BTC and ETH [29]. This divergence strengthens BTC as the structural control while leaving CRV exposed to a narrower set of flows.

### Non-obvious implications

**The negative paper loop may be more about execution than signal, but that is not comforting.** If post-only misses winners and captures adverse continuation, the live implementation is still unsuitable for capital. A theoretically correct signal that cannot be executed by the chosen policy is not a usable strategy.

**The 2027 emission reduction is less dangerous than unknown wallet activity.** The epoch schedule is public and gradual [12]. A concentrated-holder transfer or collateral change can occur without a long calendar lead. Research controls should therefore emphasize real-time wallet and OI alerts rather than generic unlock calendars.

**CRV may be the best named alt without being a good primary.** The captured volumes and COMP depth support CRV over the peers [36][34][33][32]. This rejects option (d) without validating option (a).

**A cleaner major can reveal overfitting even if expected returns are lower.** The purpose of BTC is not to maximize the backtest. It is to reduce protocol-specific degrees of freedom. Data mining remains constructive when alternatives and failures are retained, but the comparison threshold must rise with the number of searches [19].

**The fold t-statistic and DSR stress result point in different directions because they answer different questions.** The naive candle3 t-statistic of 2.359 asks whether its 11 fold numbers average above zero under strong assumptions. The DSR stress test asks whether a Sharpe of that size is impressive after a vast search. The latter is the relevant discovery question, but a valid calculation requires the missing trial matrix.

### Integrated recommendation

Use BTC to estimate the generic component of the strategy family. Use CRV to estimate the penalty from alt microstructure and protocol-specific regimes. Preserve ETH for a second-stage factor bridge. Keep all peer alts in a liquidity monitor but do not tune on them yet.

Operationally, stop mutation generation until the paper discrepancy is resolved. Rebuild the trial ledger, execute the three-strategy BTC port, and continue CRV in parallel under identical signal logic. Only after both historical and forward evidence align should the lab consider real capital.

**Decision-ready insight:** The strongest research design is not the market with the best backtest. It is the pair of markets that makes competing explanations distinguishable. BTC plus CRV does that.

## VERDICT

### Vehicle calls

| Decision item | Call | Confidence | Reason |
|---|---|---:|---|
| (a) Keep CRV as primary/sole research vehicle | **NO-GO** | **85%** | Negative paper means, event contamination, variable volume, and much thinner execution than majors |
| (b) Move entirely to a major | **CONDITIONAL GO** | **70%** | Best if only one pipeline is possible, but loses the alt stress test |
| (c) BTC primary plus CRV alt testbed | **GO** | **82%** | Best separation of transferable signal from CRV-specific execution and event effects |
| (d) Rotate to COMP, 1INCH, SUSHI, or LDO now | **NO-GO** | **78%** | Captured peers do not show a superior liquidity case; 1INCH panel incomplete |
| BTC versus ETH as first major | **BTC FIRST** | **76%** | Deepest contrast, strongest liquidity, less DeFi-factor similarity; add ETH later |
| Real-capital deployment now | **NO-GO** | **95%** | All four paper strategy means are negative and the ledger is unreconciled |

### Strategy calls

| Strategy or mutation | Research call | Capital call | Confidence | Exact reason |
|---|---|---|---:|---|
| zscore threshold 2.0 | **GO, test first on BTC** | **NO-GO now** | 88% | +11.40% same-close, +11.07% next-open, only 0.33 pp timing loss, 93 trades |
| candle3 baseline | **GO, test second** | **NO-GO now** | 84% | +12.70% same-close, +10.54% next-open, 438 trades, 9/11 positive fold nets |
| rsi_fade baseline | **GO, test third** | **NO-GO now** | 79% | +10.58% same-close, +9.02% next-open, 382 trades |
| wr14 current implementation | **FAIL / STOP** | **NO-GO** | 97% | +5.26% same-close becomes -14.64% next-open over the same 381 trades |
| EVO-0002 RSI exit | **HOLD as preregistered ablation** | **NO-GO** | 86% | Adds 145 trades for only +0.16 pp next-open; 89.74% of same-close increment disappears |
| EVO-0003 threshold 1.5 | **REJECT** | **NO-GO** | 92% | Adds 37 trades, no same-close gain, -0.96 pp next-open versus 2.0 |
| EVO-0004 long-only | **REJECTED CORRECTLY** | **NO-GO** | 98% | -2.06% honest window and never submitted |

### Protocol and token calls

| Question | Verdict | Confidence |
|---|---|---:|
| Is Curve operationally alive after 2023? | **PASS**. Activity and products expanded in 2025 [8]. | 90% |
| Has the protocol fully normalized? | **FAIL that stronger claim**. Current TVL and recent volume are much lower than 2025 averages, and 2026 earnings are uneven [11]. | 85% |
| Is there a future team unlock cluster? | **NO under the documented vesting schedule**. Final team vesting ended August 2024 [1]. | 95% |
| Is supply pressure gone? | **NO**. Epoch 6 still emits 97,161,875.06 CRV through August 2027 [12]. | 98% |
| Is there a CRV burn or systematic buyback? | **NOT DOCUMENTED in reviewed official materials**. crvUSD burn is separate [25]. | 90% |
| Is current founder-wallet concentration known? | **NO**. Historical risk is documented, but a current complete inventory was not verified. | 90% |
| Is there ETF-adjacent access? | **YES, limited**. Valour CRV SEK ETP exists; the cited US in-kind order covers BTC and ETH, not CRV [24][29]. | 95% |

### Immediate operating orders

1. **Freeze PR7 promotion.** Do not merge EVO-0002 or EVO-0003 into the baseline registry.
2. **Retire wr14 vCurrent.** If rebuilt, assign a new identifier and preserve the failure.
3. **Reconcile the 110-exit book.** Produce strategy counts, trade-level returns, fees, funding, and account identity.
4. **Keep orphan positions separate.** Do not net their +24% to +55% unrealized marks against BASE exits.
5. **Port zscore 2.0, candle3 baseline, then rsi_fade to BTCUSDT with frozen parameters.** Use next-open as the historical primary and actual maker/taker fills in forward testing.
6. **Run CRV simultaneously as the alt stress test.** Do not retune between assets.
7. **Build the full trial matrix.** Include 11,312 catalog rows, 2,874 monster cells, 222 screen cells, 74 artifact positives, rejected mutations, and the parameter zoo.
8. **Collect synchronized microstructure data.** At least daily volume, OI, spread, 10 bp/50 bp depth, funding, and volatility for BTC, ETH, CRV, COMP, 1INCH, SUSHI, and LDO.
9. **Monitor known and unscheduled structural events.** Mark August 12, 2027, LlamaLend migrations, governance changes, security incidents, and labeled founder/team wallet activity.
10. **No real capital until forward and historical signs agree.** Backtesting cannot replace dry-run validation [40], and the current dry-run direction is negative.

### Final answer

**GO with option (c): BTCUSDT becomes the primary research and falsification vehicle; CRVUSDT remains the secondary alt-perp stress test. Confidence: 82%.**

**Test zscore threshold 2.0 first on BTC, baseline candle3 second, and rsi_fade third. Do not test the current wr14 implementation as a candidate for promotion.**

**NO-GO for real capital across all strategies today. Confidence: 95%.** The decisive evidence is not that the backtests are modestly positive. It is that wr14 fails executable timing, the known search burden is at least 14,408 cells plus an uncounted zoo, and every registry strategy is negative across 110 paper exits. Until the fill ledger is reconciled and the frozen strategies transfer to BTC while surviving CRV, the project has interesting hypotheses, not a deployable edge.

## References

1. *CRV | Curve Knowledge Hub*. https://docs.curve.finance/user/curve-tokens/crv
2. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/ticker/24hr?symbol=CRVUSDT
3. *Proposals*. https://gov.curve.finance/c/proposals/8
4. *veCRV | Curve Knowledge Hub*. https://docs.curve.finance/user/curve-tokens/vecrv
5. *Reimbursing costs incurred to JPEG’d DAO during the July exploit - Proposals - Curve.finance Governance*. https://gov.curve.finance/t/reimbursing-costs-incurred-to-jpeg-d-dao-during-the-july-exploit/9877
6. *crvUSD TVL, Fees & Revenue*. https://defillama.com/protocol/crvusd
7. *Curve Finance founder gets liquidated amid sharp drop in CRV token price | The Block*. https://www.theblock.co/news/defi/2024-06-13-curve-founder-loan-positions-liquidation-risk-299864
8. *Curve: 2025 Year in Review*. https://news.curve.finance/curve-2025-year-in-review
9. *Curve News | Stablecoins, DeFi & DAO Updates*. http://news.curve.finance/
10. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/fundingRate?symbol=CRVUSDT&limit=1000
11. *Curve Finance TVL, Fees, Revenue & Volume*. https://defillama.com/protocol/curve-finance
12. *CRV Emissions Fall Below 100 Million as Epoch 6 Begins*. https://news.curve.finance/crv-emission/
13. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/depth?symbol=CRVUSDT&limit=1000
14. *Research Paper: An Empirical Model of Market Impact in Cryptocurrency Trading: Decomposing Execution Costs into Spread, Temporary and Risk Components*. https://www.talos.com/insights/an-empirical-model-of-market-impact-in-cryptocurrency-trading
15. *Cross-sectional interactions in cryptocurrency returns - ScienceDirect*. http://sciencedirect.com/science/article/abs/pii/S1057521924007415
16. *stoye.economics.cornell.edu*. http://stoye.economics.cornell.edu/docs/Easley_ssrn-4814346.pdf
17. *Explainable Patterns in Cryptocurrency Microstructure*. https://arxiv.org/html/2602.00776v1
18. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. http://davidhbailey.com/dhbpapers/deflated-sharpe.pdf
19. *A Test for Superior Predictive Ability*. https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Hansen.pdf
20. *THE PROBABILITY OF BACKTEST OVERFITTING*. http://davidhbailey.com/dhbpapers/backtest-prob.pdf
21. *ssc.wisc.edu*. http://ssc.wisc.edu/~bhansen/718/White2000.pdf
22. *The veCRV Model That Defined DeFi Value Accrual*. https://tokenomics.com/articles/curve-tokenomics-the-vecrv-model-that-defined-defi-value-accrual
23. *LlamaLend sDOLA-long2 Post-mortem - Proposals - Curve.finance ...*. https://gov.curve.finance/t/llamalend-sdola-long2-post-mortem/11020
24. *Valour Curve DAO SEK*. https://www.valour.com/en/products/valour-curve-dao-sek
25. *crvUSD | Curve Knowledge Hub*. http://docs.curve.finance/developer/crvusd
26. *Binance Perpetual Futures | Volume, Open Interest, Funding Rates & Market Data | Loris Tools*. https://loris.tools/markets/exchanges/binance
27. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/fundingRate?symbol=CRVUSDT&startTime=1777593600000&limit=200
28. *GENIUS Act: Anti-Money Laundering/Countering the Financing of Terrorism and Sanctions Compliance: Notice of Proposed Rulemaking | OCC*. https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-28.html
29. *SEC.gov | SEC Permits In-Kind Creations and Redemptions for Crypto ETPs*. https://www.sec.gov/newsroom/press-releases/2025-101-sec-permits-kind-creations-redemptions-crypto-etps
30. *S.1582 - 119th Congress (2025-2026): GENIUS Act | Congress.gov | Library of Congress*. https://www.congress.gov/bill/119th-congress/senate-bill/1582
31. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/openInterest?symbol=LDOUSDT
32. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/ticker/24hr?symbol=COMPUSDT
33. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/ticker/24hr?symbol=SUSHIUSDT
34. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/ticker/24hr?symbol=LDOUSDT
35. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/fundingRate?symbol=COMPUSDT&limit=500
36. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/depth?symbol=COMPUSDT&limit=1000
37. *VALOUR CURVE DAO CRV SEK | Spotlight*. https://spotlightstockmarket.com/en/etp-about/?insref=7765138
38. *Binance Futures Fee Structure & Fee Calculations | Binance Futures,Binance Fee Structure,Binance Fee Calculations*. https://www.binance.com/en/support/faq/detail/360033544231
39. *http://docs.freqtrade.io/en/latest/strategy-101*. http://docs.freqtrade.io/en/latest/strategy-101
40. *http://freqtrade.io/en/stable/backtesting*. http://freqtrade.io/en/stable/backtesting
41. *http://help.3commas.io/en/articles/11477934-dca-bot-backtesting-guide*. http://help.3commas.io/en/articles/11477934-dca-bot-backtesting-guide
