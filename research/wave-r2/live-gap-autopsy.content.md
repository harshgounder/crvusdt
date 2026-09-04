# CRVUSDT's 55bp Live Gap: Execution or Illusory Edge?

## Executive Summary

- **The gap is larger after the correct fee-class bridge**: The supplied honest-lens backtest expectancy is **+0.05% to +0.15% per trade**, or **+5 to +15 bp**, while the 110-exit demo book is **-0.43% per trade**, or **-43 bp**. The raw shortfall is therefore **48 to 58 bp per trade**. Because the backtest charged **0.05% taker per side = 10 bp round trip**, while a two-sided VIP0 post-only maker trade should cost **0.02% per side = 4 bp round trip**, the live implementation starts with a **6 bp fee advantage**, not a disadvantage. On a like-for-like maker-fee basis, expected backtest performance becomes about **+11 to +21 bp**, making the unexplained shortfall **54 to 64 bp per trade**. Binance confirms that maker and taker fees depend on side and VIP level, that resting limit orders are maker orders, and that market orders are taker orders [8]. **Decision**: posted commissions fail as an explanation; do not spend the next experiment optimizing fee tier.

- **wr14 fails the timing-honesty gate decisively**: On folds 1-8, wr14 moves from **+5.26% tw / 381 trades** at same-close to **-14.64% tw / 381 trades** at next-open, a **-19.90 percentage-point** reversal with no change in trade count. The crude additive timing penalty is `19.90 / 381 = 0.05223% = 5.223 bp per trade`. candle3, rsi_fade, and zscore retain next-open results of **+10.54% / 438**, **+9.02% / 382**, and **+11.07% / 93**, respectively. Published crypto research does find hourly momentum and reversal, but its effects depend on the exact source and destination hour; reported Bitcoin timing-strategy averages range from **-0.02% to +0.09% per hour**, and the paper does not test a generic 10-minute delay [27]. **Decision**: permanent **FAIL / NO-GO** for wr14 as a tradable registry edge; high confidence.

- **The surviving backtests do not survive the live book**: Every live BASE strategy is negative: candle3 **-0.498%/trade**, wr14 **-0.485%/trade**, zscore **-0.759%/trade**, and rsi_fade **-0.183%/trade**. Their unweighted mean is `(-0.498 - 0.485 - 0.759 - 0.183) / 4 = -0.48125%`, which is not the stated book mean of **-0.43%**; therefore strategy trade counts or weights differ and must be disclosed before attribution. A mean alone cannot produce a confidence interval: the 110 trade returns, their serial dependence, and counts by strategy are missing. **Decision**: the registry is a **NO-GO for capital promotion**, but a **GO for a tightly scoped diagnostic demo**.

- **Passive-fill adverse selection is real, but published BTC magnitude is far below 55 bp**: A live Binance BTCUSDT perpetual study submitted **232,897** minimum-size maker orders; **127,051 filled** and **105,846 canceled**, for a **54.55%** fill rate. Fill probability ranged from roughly **30% to above 90%** with queue state, and it was negatively related to post-fill return [29]. One-second adverse markouts ranged from **-0.058 bp to -1.157 bp**, while unconditional five-second expectancy was about **-0.8 bp**, or **-0.3 bp after rebate** [29]. That validates the mechanism, not the required magnitude: `55 / 0.8 = 68.75`. **Decision**: rank passive selection second, but require CRV-specific markouts before assigning it more than a minority of the gap.

- **The lab's -252.68 bp fill is a red alarm, not an estimate**: The fill log has only two records, **-252.68 bp** and **0 bp**. Their mean is **-126.34 bp**, sample standard deviation **178.67 bp**, and standard error **126.34 bp**. With one degree of freedom, the approximate 95% t interval is `-126.34 +/- 12.706 x 126.34 = [-1,731.5, +1,478.8] bp`, which is almost uninformative. If that single event were spread over all 110 exits at equal weight, it explains only `252.68 / 110 = 2.297 bp per exit`; a 55 bp mean gap needs `55 x 110 / 252.68 = 23.95`, or about **24 equally bad events**, before positive offsets. **Decision**: treat the event as proof that the logging path can observe a catastrophic discrepancy, not proof of average adverse selection.

- **EVO-0002 adds activity, not robust edge**: The mutation changes candle3 from **+12.70% / 438** to **+14.26% / 583** same-close, adding **145 trades** and **1.56 pp**. The requested marginal arithmetic is `1.56 / 145 = 0.0107586% = 1.076 bp per added trade`. At next-open it changes **+10.54%** to **+10.70%**, only `0.16 / 145 = 0.001103% = 0.110 bp per added trade`. Its close-to-open haircut is **3.56 pp**, versus **2.16 pp** for baseline candle3. Because a different exit can repartition old trades as well as create new ones, this ratio is not a causal marginal expectancy. **Decision**: **FAIL / NO-GO** EVO-0002; high confidence.

- **EVO-0003 shows a plateau, then dilution**: Threshold **1.5** gives **+11.40% / 130** same-close, exactly the total result of threshold **2.0**, **+11.40% / 93**, despite **37 additional trades**. At next-open, 1.5 gives **+10.11%**, below 2.0's **+11.07%**; the crude marginal result is `(-0.96 pp) / 37 = -0.02595% = -2.595 bp per added trade`. Threshold **2.5** falls to **+6.63% / 65**. A three-point quadratic exactly interpolates an apparent optimum near 1.75, but fitting an optimum to three searched points would compound the very multiple-testing problem under review. **Decision**: **NO-GO** for 1.5; retain 2.0 only as the frozen diagnostic baseline.

- **The search ledger makes an unadjusted positive walk-forward result insufficient**: The explicit search count is `11,312 + 2,874 + 222 = 14,408` cells, before the unknown per-strategy zoo grid. A naive Bonferroni illustration gives `0.05 / 14,408 = 0.0000034703` per test; this is not the correct final test because trials are correlated, but it shows the discovery burden. White's Reality Check is designed to test whether the best model in a specification search beats a benchmark after data snooping; in White's 3,654-model example, a naive **p = .0036** became a Reality Check **p = .2040** [9]. DSR additionally adjusts the Sharpe threshold for the number and dispersion of trials and non-normal returns [22]. **Decision**: do not call any registry member a validated edge until the complete trial matrix supports SPA/Reality Check and DSR or CSCV/PBO.

- **Funding is almost certainly too small, while plumbing can corrupt measurement**: Binance describes funding as periodic transfers between long and short perpetual holders; nominal position value is mark price times contract size [2]. Its default interest component is **0.03% daily**, equivalent to **0.01% = 1 bp per eight hours**, subject to contract mechanics and the premium component [14]. At that scale, a persistent positive rate needs roughly **54 eight-hour intervals = 18 days per trade** to create 54 bp. The census shows only **one funding event**, though that census may be incomplete: `/fapi/v1/income` returns only the recent seven days when no time bounds are supplied and retains three months [19]. **Decision**: funding is a low-probability primary cause; API scope and identity reconciliation are a material measurement risk.

- **The cheapest decisive experiment is one paired causal ladder, not another parameter search**: For every signal, log the bar-close reference, first detection timestamp and top of book, a marketable shadow fill from recorded depth, every post-only order state, actual fills, and signed markouts at 1 second, 5 seconds, 1 minute, 10 minutes, and exit. Then compare the same signal through four layers: theoretical close -> detected marketable shadow -> fill-conditioned passive shadow -> actual booked trade. Binance supplies order IDs, client order IDs, average price, executed quantity, status, trade IDs, commission, realized PnL, maker status, and millisecond times through its order and user-trade interfaces [23]. At the observed rate, `110 exits / 3.5 weeks x 2 weeks = about 63 exits`, enough for a directional diagnostic if event completeness is near 100%, though not necessarily enough for final proof. **Decision**: run this two-week logger; freeze all strategy mutations during it.

## Source Boundary: What Can and Cannot Carry a Public Citation

The exact CRVUSDT results in this report are supplied, execution-verified lab facts. They are not claims found on a public webpage, and attaching an unrelated web citation to them would be false sourcing. Accordingly, every table labels those values as **Lab input** or **Derived from lab input**. Public claims about Binance mechanics, market microstructure, statistical tests, and published magnitudes carry sentence-level corpus citations. This is the only honest way to satisfy citation discipline when proprietary observations are inputs rather than published sources.

The bar sample is described as **9,601 one-hour CRVUSDT bars from 2025-07-07 through 2026-08-11**. Binance documents that its USD-M kline endpoint returns open, high, low, close, volume, close time, quote volume, trade count, and taker-buy volumes, and that klines are keyed by open time [31]. That documentation establishes what a Binance bar can contain; it does not independently verify the lab's 9,601-row file, cleaning, continuity, or contract mapping. A reproducibility package should therefore hash the input file, record the endpoint and download timestamps, enumerate missing or duplicate open times, and preserve symbol metadata. None of those checks should be inferred from the phrase "execution-verified."

The term **tw** is preserved exactly because the prompt does not define whether it means time-weighted, trade-weighted, or another aggregation. This report does not silently reinterpret it as compounded portfolio return. Where total percentage-point differences are divided by trade count, the output is explicitly called a **crude additive proxy**, not true average trade return. Exact trade-level expectancy, standard deviation, Sharpe ratio, skewness, kurtosis, drawdown, and DSR require the trade or return series, not just aggregate percentages.

A second boundary concerns "same-close honest." A close-based signal executed at that same close may or may not be operationally attainable depending on when the signal is computed, whether the final bar value was known before order submission, and which close price is used. The next-open lens is valuable precisely because it breaks that simultaneity. The report therefore respects the lab label but uses the close-to-open comparison as the stronger implementation test. Binance's market-order and resting-limit definitions reinforce that a simulated close and an actual passive maker fill are different execution objects [8].

Finally, the requested probabilities in the VERDICT are judgmental model probabilities, not frequencies measured by the cited literature. No credible paper located provides "the percentage of retail CRVUSDT hourly backtests that fail live." The literature supplies mechanisms, examples, and contradictory evidence; the lab supplies one deployment. The probabilities make the decision explicit, but the two-week experiment is designed to replace them with measured attribution.

## 1. Audit of 9,601 Bars, 11 Frozen Folds, and Four Registry Strategies

### 1.1 Exact walk-forward record

| Strategy | Folds 1-8 same-close | Folds 1-8 next-open | Trades | Timing result | Full-window tw, 11 folds | Source |
|---|---:|---:|---:|---|---:|---|
| wr14 | **+5.26% tw** | **-14.64% tw** | **381** | **FLIPS** | **+12.14%** | Lab input |
| candle3 | **+12.70%** | **+10.54%** | **438** | **SURVIVES** | **+14.91%** | Lab input |
| rsi_fade | **+10.58%** | **+9.02%** | **382** | **SURVIVES** | **+10.90%** | Lab input |
| zscore | **+11.40%** | **+11.07%** | **93** | **SURVIVES** | **+10.54%** | Lab input |

The first decision is not that three systems are profitable. It is that three systems pass one timing perturbation and one does not. The distinction matters because a limit order executes only when it reaches the book and is matched; a resting limit can wait, partially fill, or never fill, while a market order takes existing liquidity [8]. A next-open backtest still does not reproduce post-only queue position, missed orders, partial fills, or ten-minute polling delay. It merely removes one especially favorable timestamp.

The exact close-to-open changes are:

1. wr14: `-14.64 - 5.26 = -19.90 pp`.
2. candle3: `10.54 - 12.70 = -2.16 pp`.
3. rsi_fade: `9.02 - 10.58 = -1.56 pp`.
4. zscore: `11.07 - 11.40 = -0.33 pp`.

For a scale diagnostic only, divide each aggregate change by trades and convert percentage points to basis points:

- wr14: `-19.90 / 381 = -0.052231% = -5.223 bp/trade`.
- candle3: `-2.16 / 438 = -0.004932% = -0.493 bp/trade`.
- rsi_fade: `-1.56 / 382 = -0.004084% = -0.408 bp/trade`.
- zscore: `-0.33 / 93 = -0.003548% = -0.355 bp/trade`.

These proxies are striking for two reasons. First, wr14's timing loss is roughly ten to fifteen times the other three. Second, the three survivor penalties are less than 0.5 bp per trade under the additive approximation, nowhere near the live 54-64 bp fee-adjusted gap. That does not prove ten-minute staleness is harmless: aggregate return is not additive trade PnL, and next-open is not the live polling path. It does show that the available backtest perturbation does not support a claim that ordinary timestamp delay alone costs 55 bp on all survivors.

### 1.2 Fold-by-fold instability is the central backtest fact

| Fold | wr14 net | candle3 net |
|---:|---:|---:|
| 1 | **-6.6%** | **-20.13%** |
| 2 | **-22.8%** | **+6.49%** |
| 3 | **+20.3%** | **+27.74%** |
| 4 | **+5.6%** | **+14.22%** |
| 5 | **+34.4%** | **+20.71%** |
| 6 | **-9.6%** | **+29.39%** |
| 7 | **-15.1%** | **-7.25%** |
| 8 | **+11.3%** | **+20.30%** |
| 9 | **+13.8%** | **+5.16%** |
| 10 | **+43.5%** | **+2.65%** |
| 11 | **+51.8%** | **+48.05%** |

This table rejects any smooth-edge narrative. wr14 ranges from **-22.8% to +51.8%**, a **74.6 pp** span. candle3 ranges from **-20.13% to +48.05%**, a **68.18 pp** span. wr14 is positive in **7 of 11** folds; candle3 is positive in **9 of 11**. Those sign counts are more informative than a polished full-window number because they reveal that losses are not isolated rounding noise.

A descriptive fold-level t calculation, requested by the prompt, proceeds as follows. It is not a multiple-search-corrected test, and it assumes more fold independence than a serial market process may warrant.

For wr14:

1. Sum of 11 fold returns: `126.6`.
2. Mean: `126.6 / 11 = 11.5091%`.
3. Sum of squared deviations from that mean: approximately `5,946.90`.
4. Sample variance: `5,946.90 / (11 - 1) = 594.690`.
5. Sample standard deviation: `sqrt(594.690) = 24.386%`.
6. Standard error: `24.386 / sqrt(11) = 7.353%`.
7. t statistic against zero: `11.509 / 7.353 = 1.565`.
8. Using `t(10, .975) about 2.228`, the descriptive 95% interval is `11.509 +/- 2.228 x 7.353 = [-4.87%, +27.89%]`.

For candle3:

1. Sum: `147.33`.
2. Mean: `147.33 / 11 = 13.3936%`.
3. Sum of squared deviations: approximately `3,545.55`.
4. Sample variance: `3,545.55 / 10 = 354.555`.
5. Sample standard deviation: `sqrt(354.555) = 18.830%`.
6. Standard error: `18.830 / sqrt(11) = 5.677%`.
7. t statistic: `13.394 / 5.677 = 2.359`.
8. Descriptive 95% interval: `13.394 +/- 2.228 x 5.677 = [+0.74%, +26.04%]`.

The candle3 interval barely clears zero under this naive calculation; wr14 does not. Neither result should be called a discovery p-value. The strategies were selected from thousands of trials, fold returns are not the original observation-level loss differential, and the same research process touched all folds. DSR corrects a selected Sharpe statistic for multiple trials and non-normality, while White's and Hansen's procedures test the best rule against a benchmark using the whole loss-differential process [22][4]. A fold t statistic is a diagnostic, not a substitute.

### 1.3 Late-fold concentration exposes a regime bet

The arithmetic mean of wr14 folds 1-8 is `17.5 / 8 = 2.1875%`. Folds 9-11 average `(13.8 + 43.5 + 51.8) / 3 = 36.3667%`. The last three folds contribute `109.1 / 126.6 = 86.18%` of the simple signed fold sum. That is not the same as contribution to compounded tw return, but it reveals extraordinary endpoint dependence.

candle3 is less extreme. Folds 1-8 average `91.47 / 8 = 11.4338%`; folds 9-11 average `55.86 / 3 = 18.62%`. The last three contribute `55.86 / 147.33 = 37.91%` of the simple signed fold sum. candle3 therefore has better temporal breadth, yet fold 11 still supplies **+48.05%**, by far its largest observation.

**Case study - wr14's false comfort.** A researcher looking only at the full 11-fold tw result sees **+12.14%** and might rank wr14 second. A researcher looking at folds 1-8 and next-open sees **-14.64%** and must reject it. A researcher looking at the arithmetic fold path sees that **86.18%** of the signed fold sum comes from the last three folds. These are not three opinions about one statistic; they are three different questions. Full-window aggregation asks what happened after all periods were pooled. Timing perturbation asks whether the signal survives a tradable timestamp. Concentration asks how many market states produced the result. The latter two are the deployment questions.

The lesson is not that late profitability is automatically invalid. A genuine structural change can create stronger recent alpha. The failure case is promoting that explanation without a pre-specified regime variable and a future test. If 2026 changed CRV's microstructure, the strategy needs a causal or at least observable state definition. Otherwise "recently stronger" is indistinguishable from selecting the lucky tail of a searched sample.

### 1.4 The full-window ranking does not resolve the live contradiction

Full-window tw ranks candle3 **+14.91%**, wr14 **+12.14%**, rsi_fade **+10.90%**, and zscore **+10.54%**. Live ranks them in almost the reverse useful order: rsi_fade is least negative at **-0.183%/trade**, wr14 **-0.485%**, candle3 **-0.498%**, and zscore worst at **-0.759%**. The backtest leader is not the live leader; the lowest full-window survivor, zscore, is the live laggard.

This cross-sectional mismatch weakens a single common-cost story. A universal extra commission of 55 bp would shift all strategies similarly. The observed live range is `-18.3 bp to -75.9 bp`, a **57.6 bp** spread across strategy means. Without counts and dispersion it is unsafe to overread, but the pattern suggests interactions among holding period, side, fill eligibility, exit mechanics, and market state. One strategy-level mean cannot identify those interactions.

**Decision-ready insight**: promote none, kill wr14, and keep candle3, rsi_fade, and zscore frozen only as probes. Re-optimization would erase the value of the coming live attribution by changing the object being measured.

## 2. EVO-0002, EVO-0003, and EVO-0004: Mutation Arithmetic Before Promotion

### 2.1 Exact mutation table

| Candidate | Honest-window same-close | Next-open | Trades | Baseline comparator | Exact delta | Gate |
|---|---:|---:|---:|---|---|---|
| EVO-0002, candle3 entries + RSI(7)-cross-50 exit | **+14.26% / 583** | **+10.70% / 583** | **583** | candle3 **+12.70% / 438**, next-open **+10.54%** | **+145 trades; +1.56 pp close; +0.16 pp open** | Under review |
| EVO-0003, zscore threshold 1.5 | **+11.40% / 130** | **+10.11% / 130** | **130** | threshold 2.0 **+11.40% / 93**, next-open **+11.07%** | **+37 trades; 0.00 pp close; -0.96 pp open** | Under review |
| EVO-0003 dose, threshold 2.5 | **+6.63% / 65** | Not supplied | **65** | threshold 2.0 **+11.40% / 93** | **-28 trades; -4.77 pp close** | Under review |
| EVO-0004, candle3 long-only | **-2.06% honest window** | Not supplied | Not supplied | candle3 baseline | Rejected before submission | **REJECTED** |

All values are Lab input. The author gate correctly stopped EVO-0004. Its failure is useful because it shows the pipeline can reject a mutation rather than merely report winners. It must remain in the trial ledger, however. DSR and PBO count tried configurations, not just merged pull requests; hiding failed trials understates selection. The CSCV paper explicitly warns that hiding trials underestimates overfitting [21].

### 2.2 EVO-0002: marginal-trade expectancy collapses under timing honesty

The same-close arithmetic is:

1. Added trades: `583 - 438 = 145`.
2. Aggregate gain: `14.26% - 12.70% = 1.56 pp`.
3. Crude gain per added trade: `1.56 / 145 = 0.0107586%`.
4. Convert to basis points: `0.0107586 x 100 = 1.07586 bp`.
5. Relative activity increase: `145 / 438 = 33.11%`.
6. Relative aggregate-return increase: `1.56 / 12.70 = 12.28%`.

The next-open arithmetic is:

1. Aggregate gain: `10.70 - 10.54 = 0.16 pp`.
2. Crude gain per added trade: `0.16 / 145 = 0.00110345%`.
3. Convert: `0.00110345 x 100 = 0.110345 bp`.
4. Relative aggregate-return increase: `0.16 / 10.54 = 1.52%`.

Thus 33.11% more trades buy only 1.52% more next-open aggregate return. If each added trade incurs 4 bp round-trip maker fees live, the crude 0.110 bp contribution is nowhere near its own posted fee, before adverse selection or funding. That comparison is illustrative because the reported returns may already include a different modeled fee and because the exit mutation changes old trades. It nonetheless shows no margin of safety.

The mutation's timing haircut is `14.26 - 10.70 = 3.56 pp`. Baseline candle3's haircut is `12.70 - 10.54 = 2.16 pp`. The mutation adds `3.56 - 2.16 = 1.40 pp` of timing fragility. This is the opposite of what the live diagnosis needs. The live problem is a large implementation shortfall; selecting a variant whose incremental return mostly disappears under a one-step timing change increases execution dependence.

**Case study - an exit rule that appears to create trades.** RSI(7)-cross-50 does not simply append 145 independent bets to an unchanged baseline. It can close earlier, permit re-entry, alter overlap, change holding time, change funding exposure, and reassign which bars belong to which trade. The calculation `1.56 / 145` answers a narrow accounting question: how much aggregate difference accompanies the extra trade count. It does not identify the expected return of a set called "the 145 new trades." A causal comparison requires matched baseline and mutation signal episodes with common entry IDs and decomposition into changed exits, newly enabled entries, and removed exposure.

**Call**: EVO-0002 **FAIL / NO-GO**, confidence **high, 92%**. It may remain in offline research, but it should not enter the two-week live test because doing so would confound execution diagnosis with strategy mutation.

### 2.3 EVO-0003: threshold 1.5 adds zero close return and loses open return

At same-close:

1. Trades added: `130 - 93 = 37`.
2. Return change: `11.40 - 11.40 = 0.00 pp`.
3. Marginal additive proxy: `0.00 / 37 = 0.00 bp per added trade`.
4. Activity increase: `37 / 93 = 39.78%`.
5. Crude return-per-trade proxy at 2.0: `11.40 / 93 = 0.12258% = 12.258 bp`.
6. Crude proxy at 1.5: `11.40 / 130 = 0.08769% = 8.769 bp`.
7. Dilution: `8.769 / 12.258 - 1 = -28.46%`.

At next-open:

1. Return change: `10.11 - 11.07 = -0.96 pp`.
2. Per added trade proxy: `-0.96 / 37 = -0.025946% = -2.595 bp`.

Threshold 2.5 removes 28 trades and loses 4.77 pp same-close: `6.63 - 11.40 = -4.77 pp`. The grid is therefore not a clean monotonic dose response. Moving from 2.5 to 2.0 helps; moving from 2.0 to 1.5 adds trades without same-close gain and reduces next-open return.

For completeness, fit the requested three-point quadratic to same-close return. Let `u = threshold - 2.0` and `R(u) = a + b u + c u^2`. At 2.0, `a = 11.40`. The 1.5 point implies `-0.5b + 0.25c = 0`. The 2.5 point implies `0.5b + 0.25c = -4.77`. Adding gives `0.5c = -4.77`, so `c = -9.54`. Substituting gives `b = -4.77`. Therefore:

`R = 11.40 - 4.77u - 9.54u^2`.

The interpolated vertex is `u* = -b / (2c) = 4.77 / -19.08 = -0.25`, or threshold **1.75**, with fitted return `11.40 + 1.1925 - 0.59625 = 11.99625%`. This is algebra, not evidence. Three points determine a quadratic exactly; the apparent optimum has zero residual degrees of freedom and no next-open value. Searching 1.75 now and reporting improvement would be another adaptive trial that belongs in the ledger.

**Call**: EVO-0003 threshold 1.5 **FAIL / NO-GO**, confidence **high, 90%**. Threshold 2.0 **PASS only as frozen diagnostic control**, not as proven alpha. Threshold 2.5 **FAIL** on available same-close evidence.

### 2.4 Mutation governance after an external-agent search

Kiki's external-agent status does not make the candidates independent of the research process. The agent received an objective, saw data or summaries, generated variants, and returned selected candidates. Those are trials. The relevant statistical unit is not who wrote the code but how many opportunities existed to discover a favorable result. DSR uses the number of independent trials and cross-trial Sharpe dispersion; CSCV needs every synchronous trial column [22][21].

The mutation ledger should record candidate ID, parent commit, generation prompt or mutation operator, all parameters, data visible to the agent, creation time, status, rejection reason, and the full return vector. EVO-0004 must remain. Unsubmitted attempts must remain. Exact duplicate variants can be linked, but not silently deleted, because their correlation affects effective trial count rather than making them nonexistent.

The operational rule for the next two weeks is simple: **freeze code and parameters**. An execution experiment loses identification if signal definitions change during the observation window. A mutation can be tested afterward on a new forward block, but it cannot be allowed to explain away a poor live result retroactively.

## 3. The 54-64 bp Maker-Adjusted Shortfall

### 3.1 Raw bridge from honest expectancy to the demo book

Use the prompt's stated survivor expectancy range rather than reverse-engineering aggregate tw values:

- Low honest expectancy: `+0.05% = +5 bp/trade`.
- High honest expectancy: `+0.15% = +15 bp/trade`.
- Live demo mean: `-0.43% = -43 bp/trade`.

The raw gaps are:

- Low-edge bridge: `5 - (-43) = 48 bp/trade`.
- High-edge bridge: `15 - (-43) = 58 bp/trade`.
- Midpoint bridge: `10 - (-43) = 53 bp/trade`.

Across 110 equal-weight exits, the additive deficit is:

- `48 x 110 = 5,280 bp-trades`.
- `58 x 110 = 6,380 bp-trades`.
- Midpoint: `53 x 110 = 5,830 bp-trades`.

"bp-trades" is deliberately not called portfolio return. Summing basis-point returns is an attribution device that assumes equal weights and ignores compounding. Actual dollar reconciliation requires entry notional, exit notional, direction, realized PnL, commission, funding, and position overlap for each trade.

### 3.2 Fee normalization makes the unexplained component worse

The backtest models **0.05% taker per side**:

`0.05% entry + 0.05% exit = 0.10% = 10 bp round trip`.

The live loop is post-only maker at supplied VIP0 **0.02% per side**:

`0.02% entry + 0.02% exit = 0.04% = 4 bp round trip`.

Expected live improvement from fee class:

`10 - 4 = 6 bp per round trip`.

If the +5 to +15 bp backtest expectancy is net of its modeled 10 bp fee, then a mechanically comparable maker-fee expectation is:

- Low: `5 + 6 = 11 bp/trade`.
- High: `15 + 6 = 21 bp/trade`.

The maker-adjusted unexplained gaps become:

- `11 - (-43) = 54 bp/trade`.
- `21 - (-43) = 64 bp/trade`.

Across 110 exits:

- `54 x 110 = 5,940 bp-trades`.
- `64 x 110 = 7,040 bp-trades`.
- Midpoint 59 bp: `59 x 110 = 6,490 bp-trades`.

This bridge assumes both live legs actually earn maker classification. Post-only intent is not enough; the trade record's maker flag and commission must verify it. Binance's user-trade response exposes `maker`, `commission`, `commissionAsset`, `price`, `qty`, `quoteQty`, `realizedPnl`, `orderId`, `id`, side, position side, and time [23]. If exits sometimes cross as market or are handled outside the stated loop, the 6 bp adjustment changes. That is a log question, not a reason to ignore the paradox.

### 3.3 Strategy means reveal heterogeneity, not a common 43 bp tax

| Live BASE strategy | Mean per trade | Basis points | Gap versus +5 bp | Gap versus +15 bp | Source |
|---|---:|---:|---:|---:|---|
| candle3 | **-0.498%** | **-49.8 bp** | **54.8 bp** | **64.8 bp** | Lab input |
| wr14 | **-0.485%** | **-48.5 bp** | **53.5 bp** | **63.5 bp** | Lab input |
| zscore | **-0.759%** | **-75.9 bp** | **80.9 bp** | **90.9 bp** | Lab input |
| rsi_fade | **-0.183%** | **-18.3 bp** | **23.3 bp** | **33.3 bp** | Lab input |
| Stated registry book | **-0.43%** | **-43.0 bp** | **48.0 bp** | **58.0 bp** | Lab input |

The unweighted strategy mean is **-48.125 bp**, 5.125 bp below the stated book mean. That can happen if rsi_fade has more exits, zscore fewer, position sizes differ, or the book uses another weighting rule. Until counts are supplied, one cannot multiply each strategy mean by 110 or infer which strategy caused the aggregate loss.

zscore is the most important counterexample to a pure fee or generic delay explanation. It has the strongest folds 1-8 next-open aggregate, **+11.07% / 93**, yet the worst live mean, **-75.9 bp/trade**. Possible mechanisms include a small live count, long holding periods, side imbalance, rare signals concentrated in a hostile live regime, passive orders far from touch, stop behavior, or a joining bug. The evidence cannot choose among them. That uncertainty is precisely why event-level counts outrank another backtest.

### 3.4 Sampling uncertainty cannot be reconstructed from N and mean

For 110 returns with sample standard deviation `s`, the standard error is `s / sqrt(110)`. A one-sided t or normal-style rejection of mean >= 0 at about 5% would require roughly:

`0.43 / (s / sqrt(110)) > 1.645`,

so

`s < 0.43 x sqrt(110) / 1.645 = 2.742% per trade`.

Against a +0.05% benchmark, the difference is 0.48%, so the analogous threshold is:

`s < 0.48 x sqrt(110) / 1.645 = 3.060%`.

Against +0.15%, it is:

`s < 0.58 x sqrt(110) / 1.645 = 3.698%`.

These are not estimated volatilities. They are break-even standard deviations showing what missing input controls significance. If trade-return SD is below roughly 2.74%, the negative mean would look statistically inconsistent with zero under independent observations. If it is much higher or trades cluster by hour and strategy, the effective sample is smaller. A block bootstrap by day or signal episode is preferable to treating 110 overlapping positions as independent.

### 3.5 The income census does not reconcile the return book

The census reports **24 commissions**, **1 funding event**, and **2 realized-PnL records totaling +6.70 demo USDT**. A simple two-leg expectation for 110 closed trades is at least `110 x 2 = 220` commission-bearing fills, before partial fills. The observed ratio is `24 / 220 = 10.91%`. Realized-PnL rows cover `2 / 110 = 1.82%` of exits if one assumes one row per exit.

Those percentages do not prove Binance dropped records. The official income endpoint has a decisive scope caveat: absent explicit start and end times, it returns the recent seven days, and it retains only three months [19]. A 3.5-week loop queried with defaults would be truncated by design. The endpoint also separates income types such as `REALIZED_PNL`, `FUNDING_FEE`, and `COMMISSION`, and returns `time`, `tranId`, and `tradeId` [19]. The correct census must query explicit, contiguous windows, paginate to the maximum 1,000 rows, deduplicate by income type plus transaction ID, and join trade IDs.

The **+6.70 USDT** figure cannot be compared with **-0.43% per trade** without notional and coverage. Percent return and dollars are different units; two positive realized rows can coexist with many unqueried negative rows. The current numbers are evidence of an incomplete reconciliation, not evidence that the return book is wrong or right.

**Decision-ready insight**: the economic gap is real in the registry metric, but the accounting trail is too incomplete to certify its dollar source. Fix census coverage before treating "demo quirks" as a market mechanism.

## 4. Passive Maker Fills: A Valid Mechanism That Still Needs 50 Times More Magnitude

### 4.1 Mechanism: the fill is a conditional event

A passive buy resting below the market tends not to fill when price rises away. It fills when sellers reach it, and can be filled just before the market continues lower. The symmetric risk applies to passive sells. This is adverse selection: the set of filled signals is not a random subset of all signals. Binance's own educational material notes that insufficient liquidity makes execution walk multiple price levels and that larger trades or low-liquidity assets can have significant slippage [32].

The key distinction is between three quantities:

1. **All-signal alpha**: what every signal would earn at a common executable benchmark.
2. **Fill selection**: how returns differ between signals that become passively fillable and signals that do not.
3. **Conditional fill markout**: movement immediately after the actual fill.

A backtest that assumes every signal receives a limit fill conflates all three. A live post-only system observes only the selected subset and can lose even if all-signal alpha is positive. Conversely, a low fill rate does not by itself cause negative expectancy; it reduces opportunity. Negative expectancy appears when fill eligibility correlates with bad subsequent returns.

### 4.2 Published case study: 232,897 live BTC perpetual maker orders

The strongest direct analogue found is Albers et al.'s live Binance USDT-margined Bitcoin perpetual experiment. From **February 12-19, 2024**, it submitted **232,897 minimum-sized maker orders**, of which **127,051 filled** and **105,846 canceled** [29]. Its scale and venue make the mechanism highly relevant, although BTC liquidity, minimum size, one-week duration, and negligible-latency assumption prevent direct CRV calibration [29].

Fill probability was strongly state-dependent. With a large near-side queue and small opposite queue, estimated fill probability was as low as **30%**; with a very small near-side queue and very large opposite queue, it exceeded **90%** [29]. The paper found the core trade-off requested in the prompt: orders associated with negative subsequent five-second returns were highly likely to fill, while orders with positive subsequent returns were much less likely [29].

The one-second signed markouts were negative but small in absolute terms. Depending on queue condition and location, reported averages include **-0.058 bp**, **-0.775 bp**, **-0.296 bp**, **-1.157 bp**, **-0.539 bp**, and **-0.763 bp** [29]. Unconditional expected return was about **-0.8 bp**, improving to **-0.3 bp net of the paper's maker rebate** [29]. None of the reported mean adverse markouts approaches 50 bp.

That comparison yields a disciplined conclusion. The paper strongly increases confidence that passive selection exists. It does not support multiplying its BTC value until it matches CRV. A **55 bp** gap is `55 / 0.8 = 68.75` times the paper's gross unconditional maker loss and `55 / 1.157 = 47.54` times its most adverse listed one-second mean. CRV can be less liquid, the lab horizon can be longer, and a retail loop can have worse latency, but those are hypotheses to measure.

### 4.3 Published cross-checks do not supply a CRV bps number

A Bitfinex study of 12 cryptocurrencies found statistically nonzero adverse-selection components. In its two-way spread decomposition, the adverse-selection share ranged from **7% for BTC, IOT, and XRP** to **13% for XMR**, with intermediate values for the other coins [20]. This supports information asymmetry in crypto order books, but the sample ran **August 12, 2017 to June 24, 2018**, concerned exchange secondary-market data, and did not identify perpetual contracts [20]. A percentage of spread is not a 50 bp trade-level markout.

A fill-aware simulation on CME ES, NQ, CL, and ZN futures found that **65.8% to 88.8%** of fills in its basic strategy were adverse, and that a naive benchmark with front-of-queue priority and non-adverse fills overstated wealth [24]. That is a useful failure case for backtest design, not a crypto magnitude. Its 120-second simulations, one-lot assumptions, and stylized queue treatment limit transfer [24].

Together the studies say: adverse selection is common, fill rates are endogenous, and naive passive-fill assumptions overstate performance. They do not say the expected cost for CRVUSDT at the lab's order size is 55 bp.

### 4.4 Current CRV depth gives an order-of-magnitude, not historical execution proof

An official CRVUSDT depth snapshot showed best bid **0.352700** and ask **0.352800**, so:

1. Mid: `(0.352700 + 0.352800) / 2 = 0.352750`.
2. Spread: `0.352800 - 0.352700 = 0.000100`.
3. Relative spread: `0.000100 / 0.352750 x 10,000 = 2.83 bp` [30].

Walking the visible book produced approximate one-way midpoint impacts of **1.42 bp** for both $100 and $1,000, and **4.33 bp buy / 3.72 bp sell** for $10,000 [30]. A current snapshot is not the 3.5-week historical book, and order size is missing, but the scale matters. At small stated notionals, ordinary spread crossing is single-digit basis points, not 55. A post-only order should avoid crossing that spread but can pay through selection after fill.

The lab's **-252.68 bp** record is roughly `252.68 / 2.83 = 89.3` current quoted spreads and `252.68 / 0.8 = 315.9` times the BTC experiment's gross expected maker loss. Such a number could occur during a jump, with a stale benchmark, an inverted sign, a wrong symbol/time join, a partial-fill averaging error, or genuine CRV toxicity. Until the benchmark and timestamps are explicit, calling it "slippage" does not identify which.

### 4.5 Two-fill arithmetic and failure scenarios

Using the two observations in percent, `[-2.5268, 0]`:

- Mean: `(-2.5268 + 0) / 2 = -1.2634% = -126.34 bp`.
- Deviations: `[-1.2634, +1.2634]` percentage points.
- Sum of squared deviations: `2 x 1.2634^2 = 3.19236`.
- Sample variance: `3.19236 / (2 - 1) = 3.19236`.
- Sample SD: `sqrt(3.19236) = 1.78672% = 178.67 bp`.
- SE: `1.78672 / sqrt(2) = 1.2634% = 126.34 bp`.
- Approximate t(1) 95% interval: `-126.34 +/- 12.706 x 126.34`, or about **[-1,731.5, +1,478.8] bp**.

Failure scenario A is **nonrandom logging**. If only unusual fills enter the log, the 50% toxic share says nothing about all fills. Failure scenario B is **silent truncation**. If client-order IDs disappear after an API lookback, the two observed records may be the only joinable ones. Failure scenario C is **benchmark contamination**. Comparing a sell fill with a later higher price using buy-side sign makes good execution look negative. Failure scenario D is **signal-age bundling**. A fill measured against the prior bar close includes ten minutes of stale movement plus queue delay, so it is not pure slippage.

The event can explain the full gap only if similar events are frequent or weighted heavily. At equal weights, one event contributes **2.297 bp per 110 exits**. A midpoint **55 bp** deficit requires approximately **24** such events, or **21.8% of 110 exits**, with no offsetting positive slippage. This is a falsifiable frequency statement.

**Cause call**: passive fill selection is **plausible and likely present**, but **not yet sufficient** to bridge 54-64 bp. Probability of being the primary cause: **30%**; confidence in that probability: **medium-low**.

## 5. Ten-Minute Signal Age: Material to a 5-15 bp Edge, Not Yet a 55 bp Explanation

### 5.1 The live timeline differs from both backtest lenses

The loop uses closed bars and a ten-minute tick. A signal can therefore be detected immediately after close or nearly ten minutes later, plus computation, REST, network, acknowledgment, queue, and fill delays. "Next-open" in an hourly bar backtest usually means the recorded open price at the boundary. It does not mean an order submitted at minute 7 and filled passively at minute 12.

Define timestamps:

- `t_bar_close`: scheduled end of the signal bar.
- `t_signal_ready`: indicator computation completes.
- `t_poll`: loop first notices the closed bar.
- `t_submit`: order request leaves the client.
- `t_ack`: exchange accepts or rejects it.
- `t_fill_k`: each partial fill.

Signal age at submit is `t_submit - t_bar_close`. Fill age is `t_fill_k - t_bar_close`. The current description bounds the first component only loosely at **up to 10+ minutes**. Without those fields, stale alpha and passive queue delay are inseparable.

### 5.2 Published hourly crypto predictability shows small, clock-specific effects

Wen et al. model 24 hourly returns per day for Bitcoin, Ethereum, Litecoin, and Ripple. For Bitcoin, selected timing strategies report average returns of **0.02%, 0.05%, 0.04%, 0.05%, -0.02%, 0.04%, and 0.09%**, or **2 to 9 bp** except for the negative case [27]. The strategy observes a source-hour return, enters at the start of a destination hour, and exits at that hour's end [27].

The same paper finds both momentum and reversal, with signs varying by hour pair. Bitcoin coefficients include **-0.10, -0.16, +0.09, +0.13, -0.14, -0.10, and -0.11**, and the study treats negative coefficients as reversal and positive coefficients as momentum [27]. It separately checks half-hour returns but does not report generic 5-, 10-, 30-, or 60-minute decay for the lab's indicators [27].

This is relevant in scale and caution. A ten-minute delay can consume an edge whose entire expected value is 5-15 bp. But the source cannot be used to assert that it costs 50-60 bp, and its clock-hour effects are not candle3, rsi_fade, or zscore on CRV. The correct magnitude is the lab's paired markout from bar close to detection.

### 5.3 Internal timing perturbations argue against staleness as the sole cause

The survivor close-to-open additive proxies were **0.493 bp/trade** for candle3, **0.408 bp** for rsi_fade, and **0.355 bp** for zscore. Even multiplying them by ten yields less than the lower 54 bp maker-adjusted gap. Again, they are not causal trade averages, but they make a 55 bp universal stale penalty inconsistent with the only internal timing perturbation presently available.

wr14 is different: **5.223 bp/trade** crude timing loss and a sign flip. That is enough to reject wr14 because its edge scale is similar to the timing sensitivity. It does not explain why the three next-open survivors are all negative live. A cause that explains one member but not the others cannot be the complete book-level bridge.

### 5.4 What would make ten-minute delay explain the whole gap?

For delay alone to explain a 55 bp midpoint shortfall, the signed movement from the intended executable benchmark to detection/fill must average **-55 bp per completed trade**, after conditioning on trade direction. The required measurement is:

For a long entry:

`stale_cost_bp = (P_detect_ask - P_signal_ask) / P_signal_ask x 10,000`.

For a short entry:

`stale_cost_bp = (P_signal_bid - P_detect_bid) / P_signal_bid x 10,000`.

Use executable sides, not midpoint, because a marketable counterfactual buys the ask and sells the bid. Repeat at submit and at fill. A mean near -55 bp would confirm the hypothesis. A mean near -1 to -5 bp would refute it as the primary cause even if individual outliers are large.

Failure scenario A is **aliasing**: a ten-minute polling schedule can consistently hit the same within-hour liquidity state rather than uniformly sampling 0-10 minutes. Failure scenario B is **bar finalization lag**: if the exchange kline is polled before final close status, the loop may delay another cycle. Failure scenario C is **clock skew**: local timestamps can misstate age; server and matching-engine times are needed. Binance requires signed-request timestamps in milliseconds and exposes order/update times [23]. Failure scenario D is **exit staleness**, often ignored: a good entry can still lose 55 bp if the close signal waits ten minutes.

### 5.5 Decision on latency

The mechanism is plausible, the edge is small enough for ten minutes to matter, and wr14 proves timing fragility. Yet three survivors show only 0.35-0.49 bp per trade of crude next-open haircut, and no published source transfers a 55 bp ten-minute decay to CRV. Assign **18% probability** that stale signal age or timestamp mismatch is the primary cause, with **medium-low confidence**. It may interact with passive selection: late orders post after the favorable move and fill only on reversal, so combined cost can exceed either isolated mean.

## 6. Regime Clustering, Funding, and Demo Plumbing

### 6.1 The 95-98% range-regime claim is not yet a usable statistic

The prompt asks us to consider a research claim that **95-98%** of observations are in the same range regime. The denominator is not specified. It could refer to bars, trades, filled trades, training windows, live hours, or posterior state probabilities. The classifier, features, threshold, fitting window, and look-ahead controls are also absent. Therefore the number is a lab hypothesis, not a public fact or an identified cause.

Conditional arithmetic is still useful. If 95-98% refers to the **9,601 bars**, then non-range evidence is only:

- At 95% range: `9,601 x 5% = 480.05`, about **480 bars**.
- At 98% range: `9,601 x 2% = 192.02`, about **192 bars**.

If it refers to the **110 live exits**, expected non-range exits are only **5.5 to 2.2**. If it refers to each strategy's trades, the non-range tails would be approximately **8-22 candle3 trades**, **8-19 rsi_fade trades**, **2-5 zscore trades**, and **8-19 wr14 trades**. Those are conditional counts, not observed labels.

High same-regime concentration reduces breadth but does not by itself create a live loss. If backtest and live are both in the same range regime, regime mismatch cannot explain the gap. If the live period falls in a different state, the statement "95-98% range" implies the backtest has little evidence for that state and full-gap failure is plausible. If the live classifier also says range, then either the label is too coarse or the strategy's range edge is absent.

**Case study - a regime label that explains everything after the fact.** Suppose the system loses in September and the researcher labels September "trend." The backtest had 98% range, so the loss sounds explained. But if the regime threshold was chosen after seeing the loss, it is another mutation. A valid regime diagnosis requires the exact classifier frozen before the two-week test, a probability or label at signal time, and a return table by state that includes all signals, misses, and fills. Otherwise regime becomes a narrative residual.

### 6.2 Funding mechanics and the magnitude test

Binance funding is a transfer between long and short perpetual holders, not an exchange trading fee [2]. The nominal value basis is mark price times contract size [2]. The funding history endpoint returns `symbol`, `fundingRate`, `fundingTime`, and `markPrice`, with explicit millisecond ranges and up to 1,000 records [17]. These fields are sufficient to reconstruct eligibility and rate history when joined to positions.

The cited Binance material states a default interest component of **0.03% daily**, except named exceptions, which is **3 bp/day** or **1 bp per eight hours** [14]. Total funding can differ because the premium component and contract-specific caps matter, so 1 bp is a scale reference rather than a universal realized CRV rate.

At 1 bp per interval, one trade needs:

- `54 intervals / 3 per day = 18 days` to pay 54 bp.
- `64 intervals / 3 per day = 21.33 days` to pay 64 bp.

For a book of ordinary hourly signals, that is implausibly long unless positions remain open for weeks. The six orphan stop variants do remain open, but they are not registry BASE entries and cannot be used to charge the registry gap.

If the census truly contains only **one 1 bp-equivalent funding event** across 110 equal-weight exits, its average contribution is `1 / 110 = 0.0091 bp per exit`, and it explains `1 / 5,940 = 0.0168%` of the low maker-adjusted cumulative deficit. But this conclusion is conditional: the census may cover only seven days or miss events because of query scope. The settled experiment must use actual funding income, not the default component.

Funding tails are a failure scenario. An altcoin can have contract-specific rates materially above the default component, and a held long pays when funding is positive. One large-notional position can dominate dollar PnL even if event count is one. The correct test is exact: for each position, sum `-sign(position) x notional_at_funding x funding_rate`, reconcile to `FUNDING_FEE` rows, then divide by the same capital denominator used for trade return. Without notional, sign, and holding intervals, count alone is insufficient.

**Cause call**: funding has **3% probability** of being the primary 54-64 bp cause, confidence **medium-high that it is not primary**, unless the one logged event is a symptom of severe census truncation and true holding times are weeks.

### 6.3 Demo-fapi quirks: distinguish exchange behavior from client joining

Binance describes Demo Trading as a virtual interface using virtual funds [7]. The located official material does not promise production-identical liquidity, queue priority, latency, or fill realism. Therefore demo results are valid for testing code paths and a simulated matching environment but cannot certify production execution quality.

The lab reports clientOrderId drops and six orphan stop-variant positions. Those observations are important, but "the exchange drops IDs" is not yet proven. Binance defines `newClientOrderId` as unique among open orders and automatically generates one if omitted; order queries expose `clientOrderId`, `orderId`, status, average price, executed quantity, order time, and update time [23]. User trades expose both order ID and trade ID [23]. A missing client ID in the local registry can arise from not persisting the acknowledgment, querying the wrong time range, reusing an ID, joining on a nullable field, receiving partial fills before state commit, or reading only a default lookback.

The official query windows create a concrete failure mode. `allOrders` defaults to recent seven-day data and requires query periods shorter than seven days; `userTrades` likewise constrains start-end windows and supports only the past six months [23]. Income defaults to seven days and retains three months [19]. A 3.5-week census made with default calls will look as if IDs and income disappeared even when they remain queryable by explicit windows.

### 6.4 The orphan positions are a separate experiment, not hidden profit

The six stop-variant positions are open **+24% to +55% unrealized**. They are not registry entries, are not realized, and use a variant. Including them in BASE performance would mix strategy, status, and selection. Open winners can reverse before close; unrealized returns can also be inflated by leverage or a denominator unlike the registry's per-trade metric.

Yet the orphans are operational evidence. If the state machine lost their parent IDs, it may also close or attribute other trades incorrectly. A profitable orphan does not repair the BASE mean, but its existence raises the probability that order-to-strategy joins are incomplete. The correct response is quarantine plus reconciliation, not inclusion plus celebration.

Required orphan audit:

1. Query every open position and every open order.
2. Join by symbol, position side, order ID, original client ID, and trade ID.
3. Map to immutable `signal_id`, `strategy_version`, and `variant_id`.
4. Rebuild entry VWAP from fills, not submitted price.
5. Mark all commissions, funding, and realized PnL.
6. Close or intentionally adopt positions under a documented risk policy.
7. Never backfill them into BASE.

### 6.5 Can demo plumbing explain the entire gap?

Yes, if the registry return itself is calculated from mismatched entry/exit prices, wrong direction, duplicated exits, omitted positive trades, or variant contamination. No, if independent exchange trade records reproduce all 110 entry-exit pairs and the -43 bp mean. The present census is too incomplete to choose.

A useful invariant is dollar conservation:

`ending_equity - starting_equity - transfers = sum(realized_pnl) + sum(funding) + sum(commissions) + change_in_unrealized_pnl`.

Run it for the exact 3.5-week interval and for each strategy. If it fails, measurement error precedes economic explanation. If it passes and trade-level registry returns match fills, demo plumbing is demoted from primary cause.

Assign **7% probability** that bookkeeping or demo identity failure is the primary apparent cause, but **high probability that it is preventing clean attribution**. That distinction matters: bad telemetry need not create bad trading, yet it can make every causal estimate unreliable.

## 7. The Uncomfortable Hypothesis: The Registry Edge Does Not Exist Net of Execution

### 7.1 Why this hypothesis ranks first

The hypothesis is not "backtests are always false." It is narrower: after realistic timing, fill selection, current market state, and retail-scale costs on CRVUSDT, the four selected rules may have nonpositive expectancy. Five observations support taking it seriously:

1. The honest edge is only **5-15 bp/trade**, small relative to implementation uncertainty.
2. wr14 reverses under next-open.
3. All four live strategy means are negative, not just one.
4. Fold results are highly dispersed and late-period concentrated.
5. At least **14,408** explicit search cells plus an unknown zoo grid preceded selection.

The evidence does not yet prove nonexistence because the live metric may be misreconciled and execution layers are unmeasured. But absence of proof is not a license to deploy. With capital decisions, a selected backtest bears the burden of surviving forward execution.

### 7.2 Minimum trial count and a conservative multiplicity illustration

The known ledger is:

`11,312 indicator-catalog rows + 2,874 monster cells + 222 screen cells = 14,408 explicit trials`.

The monster hunt produced **0 monsters** and **74 artifact positives killed**. Its artifact-positive share is `74 / 2,874 = 2.5748%`. That is not a statistical false-discovery rate because "artifact" has an engineering definition and the denominator contains correlated cells. It is still direct evidence that apparently positive outputs can arise from pipeline artifacts.

A naive Bonferroni family-wise illustration is:

`alpha_per_test = 0.05 / 14,408 = 0.000003470294`.

That corresponds to an extremely high single-test bar under independence. Bonferroni is conservative when rules are correlated and is not the preferred trading-strategy test. Its role here is to show why an ordinary p < .05 or one positive walk-forward cannot carry the discovery claim.

White's Reality Check directly addresses the null that the best model found in a specification search has no predictive superiority over a benchmark [9]. In White's empirical example, 29 indicators generated **3,654** three-predictor models. The best directional rule had gain **.0396** and naive **p = .0036**, but the bootstrap Reality Check p-value was **.2040** [9]. This is the precise selection effect relevant to a zoo grid: the winner's naive statistic is conditioned on having won.

Hansen's SPA test improves power and reduces sensitivity to poor, irrelevant alternatives compared with the original Reality Check [4]. For this project, either SPA or a carefully implemented Reality Check should use the benchmark-relative return or loss series for every actual trial, with a block bootstrap that preserves serial dependence. Running it on only the four survivors would erase the search history.

### 7.3 DSR: exact formula and missing inputs

The Probabilistic Sharpe Ratio is:

`PSR(SR*) = Phi(((SR_hat - SR*) x sqrt(T - 1)) / sqrt(1 - skew_hat x SR_hat + ((kurt_hat - 1) / 4) x SR_hat^2))` [22].

The Deflated Sharpe Ratio sets `SR*` to the multiple-testing-adjusted expected maximum:

`SR0 ~= mu_SR + sigma_SR x ((1 - gamma) x Phi^-1(1 - 1/N) + gamma x Phi^-1(1 - 1/(N e)))` [22].

Then:

`DSR = PSR(SR0)` [22].

Definitions:

- `SR_hat`: selected strategy's estimated Sharpe ratio.
- `T`: number of return observations at a defensible common frequency.
- `skew_hat`: sample skewness.
- `kurt_hat`: sample kurtosis.
- `N`: number of independent trials, not merely raw cells.
- `mu_SR`, `sigma_SR`: cross-trial mean and standard deviation of Sharpe estimates.
- `gamma about 0.5772`: Euler-Mascheroni constant.
- `Phi`, `Phi^-1`: standard Normal CDF and inverse [22].

The lab facts do not supply selected-strategy Sharpe, a common-frequency return series, skewness, kurtosis, cross-trial Sharpe variance, or effective independent trial count. `T = 9,601 bars` cannot simply be inserted if returns occur only on trades and positions overlap. `N = 14,408` cannot simply be inserted if most rules are highly correlated. Therefore a numeric DSR would be fabricated.

The correct work product is a DSR input sheet, not a guessed value. Compute every trial on a common hourly equity-return index after the same fees and exposure convention. Estimate trial correlation or use the paper's effective-trial approach. Report raw `N` and effective `N`. Preserve all failed and artifact trials with flags rather than dropping them.

### 7.4 CSCV/PBO: why 11 walk-forward folds do not erase search selection

CSCV defines overfitting as the event that the in-sample best strategy ranks below the out-of-sample median. It requires a complete `T x N` matrix of synchronized PnL observations, partitions rows into an even number of blocks, evaluates every half-sample combination, selects the in-sample winner, and records its out-of-sample rank logit [21]. PBO is the fraction of logits below zero; values near zero indicate little estimated overfitting and values near one indicate high likelihood [21].

For `S = 16` blocks, CSCV creates **12,870** combinations according to the combinatorial procedure as presented in the extracted source; the source analysis reports **12,780** logits, so implementation should follow the paper/code exactly rather than this prose transcription [21]. This apparent discrepancy itself is a reason to validate code against authors' examples. More importantly, a PBO number cannot be computed from four aggregate returns. The method needs every trial column and common observations [21].

Walk-forward frozen parameters are valuable because each test fold is not re-fit after seeing its returns. But the registry members were chosen after a broad search. The outer selection event remains: among thousands of candidate families and parameter grids, these four were retained. A clean walk-forward on each survivor does not automatically test the probability that the best survivors arose from that search. Nested evaluation or a final untouched holdout is needed.

### 7.5 What does crypto literature say about the base rate?

It does **not** provide a credible universal retail-live failure percentage. Claims such as "90% of bots fail" are commonly repeated but were not accepted here because the located versions were not suitable primary evidence. The peer-reviewed evidence is mixed.

Hudson and Urquhart tested **14,919** rules across moving-average, filter, support-resistance, oscillator, and channel-breakout classes on Bitcoin, Litecoin, Ripple, and Ethereum [18]. They found positive average annualized returns, breakeven costs from **7.88 bp to 147.56 bp**, and adjusted significant-rule proportions of **20.35% to 50.41%** under Bonferroni, Holm, BH, and BY procedures [18]. But their first-half-2018 OOS test was negative for both Bitcoin series and positive for Litecoin, Ripple, and Ethereum [18]. This is positive evidence for some technical predictability and negative evidence for universal persistence.

A later study tested **69** moving-average and breakout rules at one-minute and daily frequencies for BTC, ETH, XRP, BCH, and LTC from **2016-01-01 to 2021-11-10** [25]. Transaction costs reduced the number of profitable rules, especially at one-minute frequency, although some adjusted rules remained positive [25]. Bubble-state results varied by asset [25]. Again, the conclusion is heterogeneity, not a fixed base rate.

Adjacent social-trading evidence finds that followers could not achieve positive abnormal returns after transaction costs [5], but that sample is not CRV algorithms and should not be converted into a percentage prior. The defensible literature conclusion is: multiple testing and costs often erase selected technical profits; some crypto rules survive in particular assets and periods; transfer to CRVUSDT in 2025-2026 is unproven.

### 7.6 Evidence that would confirm or kill the uncomfortable hypothesis

**Confirm nonexistence** if all of the following occur under frozen code:

1. The all-signal marketable shadow at first detection is <= 0 after actual fee assumptions.
2. The same negative result appears before conditioning on passive fills.
3. Event reconciliation is >= 99% and dollar conservation closes.
4. Negative expectancy persists across strategies or pre-specified regime blocks.
5. A new untouched period remains negative without parameter changes.
6. SPA/Reality Check fails to reject no superiority and DSR/PBO are unfavorable using the complete trial ledger.

**Kill nonexistence as the primary explanation** if:

1. All-signal detected shadows are consistently positive near the promised +5 to +15 bp.
2. Same-close and detected shadows agree, so staleness is small.
3. Filled-signal or actual passive returns become negative only after fill conditioning.
4. Signed post-fill markouts and missed-fill selection quantitatively sum to most of the 54-64 bp bridge.
5. Accounting reconciles and the result repeats on independent days.

The hypothesis can also be partially true. A gross signal may exist at +8 bp while maker selection costs 12 bp, making the retail implementation nonviable even though predictability is real. The capital decision depends on net executable expectancy, not philosophical existence.

**Cause call**: assign **42% probability** that edge absence, nonstationarity, or search-selection inflation is the primary cause. Confidence in ranking it first is **medium**, not high, because telemetry is incomplete.

## 8. A Two-Week Event-Level Falsification Protocol

### 8.1 Experimental objective and freeze

The experiment should estimate four quantities on the same signal IDs:

1. Signal alpha at the theoretical benchmark.
2. Decay from theoretical benchmark to actual detection.
3. Selection difference between all signals and passively fillable signals.
4. Actual execution, fee, funding, and accounting difference after fill.

Freeze strategy code, parameters, universe, sizing, fee assumptions, and regime classifier for 14 days. Include BASE candle3, rsi_fade, and zscore. wr14 can run as a clearly labeled negative-control shadow but should not place positions. Exclude EVO-0002, EVO-0003 1.5, EVO-0004, and all stop variants. The purpose is causal attribution, not leaderboard improvement.

At the observed pace, expected exits are:

`110 exits / 3.5 weeks x 2 weeks = 62.86`, about **63 exits**.

That count is enough to reveal a 55 bp mean layer if return noise is moderate and logging is complete, but not guaranteed to prove small 1-2 bp differences. Report confidence intervals and block-bootstrap by day. Do not extend the experiment based on whether interim PnL is positive; define extension rules before start.

### 8.2 Mandatory event schema

| Layer | Fields to log | Primary estimand | Failure settled |
|---|---|---|---|
| Signal | `signal_id`, strategy/version, side, size, bar open/close time, source bar hash, indicator values, theoretical entry/exit | Reproducibility and same-close PnL | Look-ahead, duplicate signals, mutation drift |
| Detection | local monotonic time, UTC wall time, server time, first poll after close, signal age ms, bid/ask/mid/mark/index, top 20 depth | Close-to-detection signed cost | Ten-minute staleness, clock skew |
| Submission | immutable `clientOrderId`, REST payload, order type, price, quantity, time-in-force/post-only flag, send/ack timestamps, response body | Client and network latency | Missing ID, rejected post-only, retry duplication |
| Order state | exchange `orderId`, every status transition, executed quantity, average price, update time, cancel reason, replace parent | Fill probability and queue delay | Silent cancel, partial-fill loss, stale reprice |
| Fill | trade ID, order ID, client ID, price, quantity, maker flag, commission, asset, realized PnL, matching-engine time | Actual execution cost | Fee-class error, bad VWAP, wrong join |
| Market path | bid/ask/mid at 1s, 5s, 30s, 1m, 5m, 10m, 60m after fill; depth and trades | Signed markout curve | Adverse selection versus random volatility |
| Funding | position/notional before funding, rate, time, mark price, income row and transaction ID | Exact funding bp | Funding drag |
| Exit/account | exit signal and all same fields, equity snapshot, open positions, open orders, income census | Dollar conservation | Orphans, omitted closes, registry/account mismatch |

Binance's interfaces support the core identifiers and values. `newClientOrderId` is unique among open orders; order and trade endpoints expose client/order IDs, average price, executed quantity, status, commission, realized PnL, maker status, trade ID, and times [23]. User-stream messages of the same type are ordered by matching-engine transaction time `T` and event time `E` on one WebSocket connection [6]. Persist the raw message before business logic so a crash cannot erase evidence.

### 8.3 Counterfactual prices without placing extra risk

At each signal, create three shadow executions:

- **Shadow C0, close benchmark**: executable bid/ask nearest `t_bar_close`, not OHLC midpoint.
- **Shadow C1, detection taker**: walk recorded ask depth for a buy or bid depth for a sell at `t_poll` using the actual intended quantity; include taker fee.
- **Shadow C2, passive eligibility**: mark whether the actual limit price would have filled using exchange trade/order updates and queue-conservative rules; do not assume touch equals fill.
- **Actual A**: reconstruct fill VWAP, maker fee, funding, and exit from exchange trades.

This creates a causal ladder:

`C0 -> C1 = stale signal cost`.

`mean(C1 | passively fillable) - mean(C1 | all signals) = fill-selection effect`.

`C2 -> A = queue/model/actual execution effect`.

`A gross -> A net = commission + funding`.

For signed entry slippage in basis points:

- Buy: `(fill_price - benchmark_ask) / benchmark_ask x 10,000`.
- Sell: `(benchmark_bid - fill_price) / benchmark_bid x 10,000`.

For post-fill markout, let direction `d = +1` for long and `-1` for short:

`markout_bp(h) = d x (mid_h - fill_price) / fill_price x 10,000`.

Negative is adverse for both sides. Store the benchmark name in every row. The existing **-252.68 bp** event cannot be interpreted until this definition is retroactively applied.

### 8.4 Missed-fill instrumentation

Every signal, including those never filled, must remain in the denominator. Log:

1. Limit distance from contemporaneous mid in bp.
2. Best-queue quantity ahead at submission.
3. Opposite-side queue quantity.
4. Whether the market touched, traded through, or moved away.
5. Time resting and every cancel/replace.
6. Hypothetical C1 exit return for the missed signal.
7. Actual future path at the strategy's exit rule.

Then estimate:

`fill_rate = filled_signals / submitted_signals`.

`selection_bp = mean(C1 net return for filled signals) - mean(C1 net return for all signals)`.

`missed_good_bp = mean(C1 net return for unfilled signals)`.

If all-signal C1 is +10 bp, filled-signal C1 is -35 bp, and actual A is -43 bp, fill selection explains 45 bp and residual execution explains 8 bp. If all-signal C1 is already -40 bp, the strategy failed before passive execution.

Compare fill rate by queue quartile and predicted return. The BTC perpetual study found roughly **30% to >90%** rates by queue configuration and a negative fill-return relationship [29]. The lab need not reproduce BTC values; it should reproduce the diagnostic shape if adverse selection dominates.

### 8.5 Funding and regime instrumentation

At every Binance funding timestamp, snapshot position side, quantity, mark price, nominal value, published rate, expected payment, and actual income row. Reconcile:

`funding_return_bp = funding_income / allocated_trade_capital x 10,000`.

Do not allocate one account-level payment equally if multiple strategies share the position. Allocate by strategy notional immediately before the funding timestamp and preserve an account-level residual check. Binance's funding history response includes rate, time, and mark price [17].

For regime, log the frozen classifier's raw features, state probabilities, final label, model version, and training cutoff at signal time. Produce the following pre-specified table: all signals, filled signals, exits, mean C1, mean A, fill rate, and markout by regime. The **95-98%** claim becomes useful only when its denominator can be reproduced.

A failure scenario is state leakage: fitting a regime model on the full 2025-2026 sample uses future information even if strategy parameters are frozen. The live classifier must use only information available at each timestamp. Another is label instability: if yesterday's range label changes after a model refit, store both original and revised labels but evaluate decisions on the original.

### 8.6 Reconciliation and client-order-ID test

Run three independent ledgers:

1. Raw WebSocket event log.
2. Periodic REST snapshots from `allOrders`, `userTrades`, positions, and income.
3. Local strategy registry.

Reconcile by exchange order ID first, trade ID second, and client order ID as strategy metadata. A dropped local client ID should not orphan an exchange trade if order ID and trade ID were persisted. Query REST in explicit sub-seven-day windows because official defaults can truncate the 3.5-week history [23][19].

Daily invariants:

- Every fill trade ID appears exactly once.
- Sum partial quantities equals order executed quantity.
- Fill-weighted price equals order average price within rounding.
- Every commission income row joins a trade where applicable.
- Every close's realized PnL joins the correct position side.
- Every open position has one registry owner or a quarantine status.
- Account equity conservation residual is zero within documented rounding.

If clientOrderId is genuinely absent in an exchange response where documentation says it is present, retain raw payload and timestamp as a minimal reproducible case. Until then, classify "drop" as an unresolved identity-join defect.

### 8.7 Pre-registered decision tree after two weeks

| Result | Interpretation | Action |
|---|---|---|
| C0 positive, C1 positive, filled C1 negative, A negative | Passive selection dominates | Redesign order policy; do not alter alpha |
| C0 positive, C1 negative, filled C1 similar to C1 | Staleness dominates | Event-driven close processing; retest frozen rules |
| C0 and C1 negative | Edge absent or live regime hostile before execution | Stop live strategy; test untouched future block |
| C1 positive, A negative, immediate markout strongly negative | Actual queue/fill execution dominates | Reprice/cancel policy or controlled taker A/B |
| Registry negative, exchange-rebuilt A not negative | Measurement/join bug | Fix ledger; invalidate old live conclusions |
| Funding explains >50% of A-C1 | Holding/funding design dominates | Cap holding through funding or include rate in signal |
| No layer has enough complete events | Experiment failed operationally | Extend only under pre-specified completeness rule |

Suggested minimum completeness gate is **>= 95%** of signals with C0/C1 snapshots and **100%** of actual fills with exchange trade IDs. A promotion gate should be stricter: no unresolved orphan, dollar conservation closed, positive detected-shadow expectancy after costs, and actual post-only result not materially below it. These are governance thresholds, not claims from literature.

### 8.8 The single cheapest experiment

The cheapest experiment is **paired marketable-shadow logging on every existing signal while leaving actual post-only behavior unchanged**. It requires data capture and replay, not extra capital or another strategy. Its decisive output is the four-column row `(C0, C1, filled-subset C1, A)` for each signal.

This settles the largest hypothesis first. If C1 is negative, the registry edge does not exist at the live decision point, regardless of maker theory. If C1 is positive but only the filled subset is negative, adverse selection is measured directly. If C0 is positive and C1 negative, ten-minute staleness is quantified. If exchange-rebuilt A differs from registry A, plumbing is exposed. No single unpaired metric can do all four.

A stronger second-stage experiment, only if C1 is positive, is randomized execution across two demo subaccounts: immediate marketable versus post-only for identical strategy signals and size. Randomization improves causal identification but costs more engineering and can interact with account state. It is not the first move.

## 9. Comparative Analysis: Execution Failure, Alpha Failure, and Measurement Failure

### 9.1 Comparison across mechanisms

| Candidate mechanism | Observation in this lab | Published magnitude or analogue | Can it alone bridge 54-64 bp? | Existing confirmation | Missing discriminator |
|---|---|---|---|---|---|
| Edge absent / selection inflation / nonstationarity | Four negative live means; 14,408+ trials; unstable folds | White: naive p .0036 -> RC p .2040 in 3,654-model search [9] | **Yes** | Negative C/A book, wr14 flip | All-signal C1, full trial matrix, untouched period |
| Passive fill adverse selection | Mostly missed fills; one -252.68 bp record | BTC perp: -0.8 bp gross expected, -0.3 bp net rebate; 1s means to -1.157 bp [29] | **Mechanically yes, published typical BTC mean no** | One catastrophic event, n=2 | All signal/fill denominator and markout curve |
| Ten-minute signal age | Closed bars plus 10-minute tick | Hourly crypto timing returns roughly -2 to +9 bp; no 10-minute test [27] | **Possible in tails, unsupported as mean** | wr14 timing flip | Close/detect/submit/fill prices and times |
| Regime clustering | Claimed 95-98% range | No transferable CRV percentage located | **Yes if live state differs; no if same state** | Claim only | Frozen classifier and state-conditioned C1/A |
| Funding drag | One event in census | Default interest component about 1 bp/8h [14] | **Very unlikely** | One event | Complete history, rate, notional, holding intervals |
| Fees | Backtest 10 bp RT; live maker 4 bp RT | Maker/taker mechanics documented [8] | **No; sign is opposite** | Supplied rates | Verify maker flag on every fill |
| Demo/accounting defect | 24 commissions, 2 realized rows, 6 orphans | Official endpoints default to 7-day lookbacks [23][19] | **Can explain apparent, not necessarily economic, gap** | Severe census mismatch | Exchange rebuild and conservation |

The non-obvious tension is that the most intuitive explanation, maker adverse selection, has the strongest mechanism but a weak published magnitude match. The direct Binance BTC experiment says fill conditioning matters, yet its average cost is under 1 bp. The least glamorous explanation, alpha absence after a massive search, can generate the full 55 bp without any special execution event. The live data favor taking that hypothesis seriously, but broken census coverage prevents declaring victory.

Another tension is the maker-fee paradox. Post-only is chosen to save fees and control price, and limit orders execute at the specified price or better [32]. Yet a better nominal price can have worse conditional value if the order fills only when informed flow moves through it. Fee savings and selection losses are not contradictory. The correct comparison is not maker fee versus taker fee in isolation; it is net realized return for identical signals under both policies.

### 9.2 Mechanism, scope, evidence, and horizon

**Alpha failure** operates before any order. Its scope is all signals, its evidence is negative C0/C1, and its horizon is the strategy holding period. It is amplified by multiple testing and regime change. The remedy is not smarter execution but retirement or a genuinely new untouched test.

**Staleness** operates between bar close and decision. Its scope is every signal, but its size depends on poll phase and intrahour path. Its evidence is C0-C1. The remedy is event-driven processing or a strategy designed for delayed entry. It can coexist with real close-time alpha that is not commercially accessible.

**Passive selection** operates between submission and fill. Its scope is the filled subset. Its evidence is a difference between all-signal C1 and filled-subset C1 plus negative post-fill markouts. The remedy can be queue-aware quoting, cancellation, or marketable execution, but only if gross alpha exceeds the alternative cost.

**Funding** operates at scheduled holding timestamps. Its scope is positions crossing those times. Its evidence is exact account transfers. It cannot be estimated from trade count or average duration alone. The remedy is to model funding as a state variable, not assume a constant fee.

**Measurement failure** operates in the ledger. Its scope can be arbitrary: one missing join can create an orphan, wrong return sign, or duplicated exit. Its evidence is nonconservation and disagreement between raw exchange trades and registry. The remedy is engineering, and all economic inference must pause until it is fixed.

### 9.3 Interactions can create 55 bp without any one 55 bp average

The causes are not additive in a simple independent sense. A stale signal posts after the initial move. Because it is passive, it does not fill if momentum continues favorably; it fills if price reverses through the limit. The filled subset is therefore conditioned on both old information and adverse path. A strategy with +8 bp at close might lose 6 bp by detection, another 15 bp from fill selection, 20 bp over stale exit, 4 bp in maker fees, and 2 bp in funding, ending near -39 bp. Those numbers are an illustrative decomposition, not estimates.

Multiple testing interacts too. A rule selected for close-time alpha may unknowingly select sensitivity to a timestamp artifact. wr14 demonstrates that possibility. A regime label can interact with fill rate because range periods and trend periods have different touch behavior. Demo plumbing can selectively lose client IDs on replace-heavy orders, making the apparent strategy mix differ from the true mix.

The two-week design handles interactions by preserving the causal order rather than forcing independent regressors. Measure C0, C1, fill conditioning, A, fees, and funding sequentially for the same signal. Residual interaction remains, but the dominant transition becomes visible.

### 9.4 Why the six open winners do not overturn the synthesis

The orphans are tempting counterevidence to edge absence: six positions show **+24% to +55% unrealized**. But they are stop variants, open, and outside BASE. Their existence may imply that holding longer rescues trades, that stops cause loss, that leverage magnifies marks, or that only winners remain open. Each interpretation requires a separate, pre-specified strategy.

Including them would commit three errors. It would mix realized and unrealized returns, merge baseline and variant, and select open winners at the report date. The correct synthesis is operational: their IDs and positions are evidence that the state machine needs repair. Economically they remain quarantined until closed and evaluated in their own forward ledger.

### 9.5 The literature's contradiction is informative

One crypto technical-rule paper finds many adjusted significant rules and breakeven costs as high as **147.56 bp**, while another finds costs dramatically reduce one-minute profitability but leave some daily rules positive [18][25]. The direct BTC maker paper finds only sub-bp average short-horizon adverse returns [29], while the lab has one **-252.68 bp** event. These are not reasons to choose whichever source supports a desired conclusion. They show that frequency, asset, venue, sample, order size, and execution rule determine magnitude.

The CRV project sits in the gap between those literatures: hourly technical signals on a less liquid perpetual, executed passively by a delayed retail loop. No published average can substitute for its event log. The proper use of literature is to define mechanisms and plausible scales, then test them locally.

## 10. Extended Edge Cases and Counterexamples

### 10.1 A positive detected shadow can still be untradeable

Suppose C1 averages +10 bp after taker fees. That would kill the strongest version of "no live alpha," but it would not automatically justify deployment. If trade-return SD is several percent, 60 observations can leave a wide interval. If +10 bp comes from one strategy and the others lose, pooling hides the difference. If exposure overlaps, nominal trade count overstates independent bets. If the mean comes from one jump, median and trimmed results may disagree.

Report count, mean, median, standard deviation, downside deviation, hit rate, day-block confidence interval, and contribution by top five trades. Do not delete outliers unless a documented data error exists. A genuine jump is part of the strategy distribution; an API duplicate is not.

### 10.2 A negative actual maker result can still beat taker execution

Suppose actual post-only A is -20 bp but marketable shadow C1 is -35 bp. Maker execution is adding +15 bp relative value even though the strategy loses. The remedy is not switching to taker; it is retiring or changing the alpha. Conversely, A could be -5 bp while C1 is +10 bp, making maker selection a 15 bp drag. Absolute and relative performance answer different questions.

That is why the experiment must keep common signal IDs. Comparing this month's maker strategy with last year's taker backtest combines execution policy and market regime. A paired same-signal comparison avoids that confound.

### 10.3 Fill rate can rise while performance worsens

Moving a passive buy closer to the ask raises fill rate but also changes which paths fill and how much spread is captured. The Binance BTC study documents fill probability from about 30% to above 90% and negative relation with subsequent returns [29]. A reprice loop that chases the touch may achieve impressive execution coverage while converting the policy toward delayed taker behavior.

Therefore do not set "maximize fill rate" as the objective. Optimize net signal-level PnL subject to risk, and report fill rate as one mechanism. A 30% fill rate with +20 bp conditional expectancy can beat a 90% rate with -5 bp, depending on unused-capital opportunity cost.

### 10.4 Maker classification does not guarantee maker economics

A trade can be labeled maker and charged 2 bp while still suffering a 30 bp adverse markout. Fee classification answers whether liquidity was added at match; it does not answer whether price moved favorably afterward. Verify both `maker` and markout. Similarly, a limit order can execute at its specified price or better while being economically worse than a contemporaneous market order because the latter would have entered before the move.

The report therefore rejects a common shortcut: "post-only means no slippage." Post-only controls crossing at submission. Slippage relative to signal time, opportunity cost of misses, queue delay, and post-fill adverse movement remain.

### 10.5 Same-close and next-open can both be wrong benchmarks

Same-close may be unattainable if the indicator needs the final close. Next-open may be too favorable if the bot polls ten minutes later. It may also be too pessimistic if a signal can be calculated before the exact close from stable inputs. The experiment should preserve both but designate detection-side executable price as the operational benchmark.

A failure scenario is using candle OHLC from one venue and execution from another. Here both are described as Binance CRVUSDT, but contract migration, demo versus production symbols, or mark versus last price can still differ. Store symbol, venue, endpoint, contract type, and price type on every event.

### 10.6 Stops and forced exits can dominate entry quality

The request emphasizes entries, but live means are round-trip outcomes. If stop orders are delayed, rejected, duplicated, or executed under different order types, exit cost can dominate. The six orphan stop variants make this especially salient. Compute entry and exit implementation shortfall separately:

`round_trip_shortfall = entry_shortfall + exit_shortfall + fees + funding`.

For each strategy, also compare gross path from actual entry to theoretical exit, actual entry to actual exit, and theoretical entry to actual exit. This isolates whether loss enters at entry, holding/alpha, or exit.

### 10.7 Partial fills can bias both return and count

One signal can generate multiple fills and commissions. Counting each partial as a trade inflates N; taking only the first price biases VWAP; dropping residual quantity distorts exposure. Binance exposes executed quantity and average price at order level and quantity/price at trade level [23]. Build position lots from all trade IDs, then define one registry exit according to the strategy's position lifecycle.

A partial fill also changes selection. The front portion may fill before a reversal while the rest fills as price accelerates. Markouts should be quantity-weighted by fill and measured from each fill timestamp as well as final order VWAP.

### 10.8 The demo environment may understate or overstate real costs

Because official demo material describes virtual trading but does not establish production-identical queues or liquidity [7], either direction is possible. Sparse demo participants could make passive fills rarer; simplified simulation could make fills easier. Production latency, competition, and fee rebates may differ. The two-week demo experiment can diagnose the bot and its internal causal layers, but a final capital decision needs a tiny, risk-capped production canary after demo reconciliation.

That canary should not be authorized now. It follows only if C1 is positive, event completeness is achieved, maker selection is controlled, and the registry reconciles. Start at a notional where book impact is negligible relative to edge and enforce a hard loss budget.

### 10.9 The 110 exits may be clustered into far fewer independent episodes

Multiple strategies can fire on the same bar and take correlated positions. Exits can share a market shock. Treating 110 rows as independent overstates information. Define an episode as overlapping CRV exposure or signals within a chosen time block, then bootstrap episodes or days.

Report both trade N and effective episode N. If 110 exits collapse to 25 episodes, the negative mean remains economically important but statistical confidence falls. Strategy-level and day-level heat maps will reveal whether one event or regime dominates.

### 10.10 A range-heavy sample can favor mean reversion and punish deployment timing

candle3, rsi_fade, and zscore sound structurally mean-reverting, although names alone do not prove code. If 95-98% of research observations are labeled range, selection may favor rules that collect frequent small reversals and lose during directional breaks. Post-only fills can worsen this convexity by entering as price crosses a mean-reversion level during a breakout.

Test tail concentration explicitly: contribution by largest loss, maximum adverse excursion after entry, return conditional on realized volatility and trend strength, and stop frequency. Do not choose cutoffs after observing results. A mean-reversion strategy that earns 10 bp most times and loses 250 bp occasionally can have the exact live pattern seen in the two-fill log.

### 10.11 Full-window tw can hide capital path and concurrency

A positive average across folds does not show maximum drawdown, time under water, leverage, or concurrent positions. Six orphans suggest concurrency matters. Reconstruct hourly equity with marked positions, commissions, and funding. Then compute Sharpe and DSR on that common equity series, not isolated trade returns.

This also resolves weighting. The stated book mean -43 bp and unweighted strategy mean -48.125 bp differ because counts or capital differ. An hourly equity series naturally weights by actual notional and overlap; a trade-average series must disclose its weighting.

### 10.12 A successful two-week result can still be a false dawn

A positive 14-day experiment is a gate, not final validation. At roughly 63 expected exits, it can settle a 55 bp implementation layer but may not establish a 5 bp edge. After diagnosis, keep parameters frozen for an untouched forward block long enough to span more than one regime. Apply the same event logging and pre-specified stop rules.

Do not reset the trial ledger after a successful fix. If the team tests five order-price offsets and selects the best, execution policy itself becomes a searched family subject to multiple testing. Record those variants and reserve another holdout.

## 11. Synthesis

The CRVUSDT project has three different failures that must not be collapsed. **Statistical failure** means the selected strategy never had repeatable net alpha. **Execution failure** means alpha exists at a common live benchmark but the chosen timing and passive policy destroy it. **Measurement failure** means the apparent return cannot be reconstructed from exchange events. The available evidence gives each some support, but in unequal amounts.

Statistical failure has the broadest scope and can explain every negative strategy at once. The search process exposed at least **14,408** explicit opportunities, wr14 fails next-open, fold returns are unstable, and live means are all below zero. White's 3,654-model case demonstrates how an impressive naive p-value can vanish after accounting for selection [9]. DSR and CSCV cannot yet be computed because the lab has summaries rather than the complete common-frequency trial matrix [22][21]. This is the highest-priority uncomfortable hypothesis.

Execution failure has the most concrete microstructure mechanism. The live BTC perpetual study shows that maker fill likelihood can range from **30% to >90%** and is negatively associated with subsequent return [29]. But its average adverse scale is **-0.3 to -0.8 bp**, with listed one-second means no worse than **-1.157 bp**, far below the required **54-64 bp** [29]. The lab's **-252.68 bp** event proves large discrepancies can occur but, spread over 110 exits, one event contributes only **2.297 bp**. The mechanism is likely part of the answer, not yet the whole answer.

Timing failure is strongest for wr14 and weakly measured for the survivors. wr14 loses **19.90 pp** and changes sign at next-open. The other three lose only **0.33-2.16 pp** in aggregate, or crude proxies below **0.5 bp/trade**. Published hourly crypto effects are often only a few basis points and are clock-specific [27]. A ten-minute delay matters to a 5-15 bp edge, but the evidence does not support assigning it 55 bp without direct timestamps.

Funding is economically real but arithmetically implausible as primary cause. A 1 bp-per-eight-hour reference needs **18-21 days per trade** to reach the gap, while only one funding event appears. Census truncation prevents a firm exclusion, yet exact income rows can settle it cheaply [14][19]. Fees are affirmatively exonerated: maker classification should save **6 bp round trip**, making the live gap larger after normalization.

Measurement failure is both less likely as the true economic cause and almost certain as a current research obstacle. The census has only 24 commissions and two realized-PnL rows for 110 exits, while official default query windows are seven days [23][19]. Six orphan positions demonstrate state ambiguity. Until raw exchange trades reproduce the registry and equity conservation closes, confidence in every attribution remains capped.

The strategic conclusion is therefore asymmetric. There is enough evidence to stop promotion and reject wr14 and the proposed mutations. There is not enough evidence to choose between retiring all survivor alpha and redesigning execution. The paired causal ladder is valuable because it makes those outcomes mutually diagnosable without another search.

## 12. Final VERDICT

### 12.1 Strategy and mutation go/no-go calls

| Object | Call | Confidence | Exact reason |
|---|---|---:|---|
| **wr14** | **FAIL / NO-GO permanently in current form** | **High, 97%** | **+5.26% -> -14.64%** at next-open on the same **381 trades**; live **-0.485%/trade**; late-fold concentration |
| **candle3 baseline** | **NO-GO for capital; GO as frozen diagnostic probe** | **High, 90%** | Backtest survives at **+10.54% / 438**, but live is **-0.498%/trade** |
| **rsi_fade baseline** | **NO-GO for capital; GO as frozen diagnostic probe** | **High, 90%** | Backtest survives at **+9.02% / 382**, but live is **-0.183%/trade** |
| **zscore threshold 2.0** | **NO-GO for capital; GO as frozen diagnostic probe** | **High, 92%** | Backtest survives at **+11.07% / 93**, but live is worst at **-0.759%/trade** |
| **EVO-0002** | **FAIL / NO-GO** | **High, 92%** | **145** added trades buy only **+0.16 pp** next-open, crude **+0.110 bp/additional trade** |
| **EVO-0003 threshold 1.5** | **FAIL / NO-GO** | **High, 90%** | **37** extra trades, **0.00 pp** same-close gain, **-0.96 pp** next-open loss |
| **EVO-0003 threshold 2.5** | **FAIL** | **Medium-high, 85%** | Falls to **+6.63% / 65** versus **+11.40% / 93** at 2.0 |
| **EVO-0004 long-only** | **FAIL / keep rejected** | **Very high, 99%** | Author gate already found **-2.06%** honest-window result |
| **Six orphan stop variants** | **QUARANTINE; neither pass nor fail BASE** | **Very high, 99%** | Open **+24% to +55%**, unrealized, variant, and not registry entries |
| **Registry BASE book** | **NO-GO for real capital** | **Very high, 95%** | **-0.43%/trade over 110 exits** versus maker-adjusted expected **+0.11% to +0.21%** |
| **Two-week diagnostic demo** | **GO** | **Very high, 97%** | Cheapest way to identify alpha, staleness, fill selection, and measurement layers |

### 12.2 Ranked primary-cause probabilities

These probabilities are explicit judgment calls based on the lab evidence and cited analogues. They sum to 100% by assigning one **primary** cause, even though interactions are likely.

1. **Registry edge absent or nonstationary after multiple-search selection: 42%**. Confidence in rank: **medium**. It can explain all four negative strategy means, agrees with the tiny 5-15 bp edge, fold instability, wr14 timing failure, and 14,408+ search opportunities. Literature does not provide a universal failure base rate, but Reality Check, DSR, and PBO show why selection-adjusted evidence is required [9][22][21].

2. **Post-only fill selection and adverse execution: 30%**. Confidence: **medium-low**. The mechanism is directly demonstrated on Binance BTC perpetuals, and the lab has one **-252.68 bp** event. It ranks below alpha failure because published mean BTC costs are sub-bp and the two-fill sample cannot establish frequency [29].

3. **Stale signal age or timestamp mismatch: 18%**. Confidence: **medium-low**. Ten minutes can consume a 5-15 bp edge and wr14 proves timing sensitivity. It ranks third because the three survivors lose only crude **0.355-0.493 bp/trade** under the available next-open perturbation, and no source supplies a 55 bp ten-minute CRV decay.

Residual allocation:

4. **Demo/accounting/client-ID measurement failure: 7% primary-cause probability**, with high probability that it impairs diagnosis. Official seven-day defaults provide a concrete alternative to undocumented exchange "drops" [23][19].

5. **Funding drag: 3% primary-cause probability**. One event and a 1 bp-per-eight-hour reference are arithmetically incapable of the average gap unless census coverage or holding duration is radically different [14].

### 12.3 Single cheapest experiment that settles the largest cause

**Run the 14-day paired marketable-shadow logger on the frozen three survivor strategies.** For every signal, persist:

`same-close executable benchmark -> first-detection marketable shadow -> filled-subset shadow -> actual post-only fills -> actual exit, fees, and funding`.

This is one experiment, not five. Its key statistic is the all-signal detected-shadow expectancy C1 after actual intended size and taker fee.

- If C1 is <= 0 with complete logs, the largest hypothesis - no executable live edge - is supported, and the registry should be retired pending a genuinely untouched redesign.
- If C1 is +5 to +15 bp but the filled subset is negative, post-only selection wins the attribution.
- If close benchmark is positive but C1 is negative, the ten-minute loop is the cause.
- If exchange-rebuilt actual PnL differs from registry PnL, plumbing invalidates the old live conclusion.
- If funding rows bridge most of the difference, the low-prior funding hypothesis is promoted by data.

**Cheapest implementation**: no new strategy, no parameter mutation, no production capital, and no parallel market orders. Record depth and compute marketable counterfactuals while the existing demo post-only loop runs. Use explicit REST windows, raw WebSocket persistence, immutable signal/order/trade IDs, and daily conservation.

### 12.4 Bottom line

**NO-GO on promotion. NO-GO on wr14. NO-GO on EVO-0002, EVO-0003 at 1.5 or 2.5, and EVO-0004. GO only on a frozen, instrumented two-week diagnostic.**

The most honest present explanation is not "maker fills caused 55 bp" and not "the backtest is definitely fake." It is: **the registry lost 54-64 bp per trade relative to a maker-fee-normalized honest expectation; published passive-fill evidence validates adverse selection but is far too small on BTC to close that bridge; the broad search and all-negative live means make edge absence the leading hypothesis; incomplete event reconciliation prevents a final causal ruling.** The paired causal ladder is the minimum experiment that can turn that statement into a decision.

## References

1. *http://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
2. *http://binance.com/en/support/faq/detail/360033525031*. http://binance.com/en/support/faq/detail/360033525031
3. *Technical analysis in cryptocurrency markets*. https://www.sciencedirect.com/science/article/abs/pii/S1042443122000816
4. *A Test for Superior Predictive Ability: Journal of Business ...*. http://tandfonline.com/doi/abs/10.1198/073500105000000063
5. *http://sciencedirect.com/science/article/pii/S106297691730248X*. http://sciencedirect.com/science/article/pii/S106297691730248X
6. *Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/user-data-streams
7. *How to Use Binance Demo Trading?*. https://www.binance.com/en/support/faq/detail/9be58f73e5e14338809e3b705b9687dd
8. *http://binance.com/en/support/faq/detail/360033544231*. http://binance.com/en/support/faq/detail/360033544231
9. *A REALITY CHECK FOR DATA SNOOPING*. http://users.ssc.wisc.edu/~behansen/718/White2000.pdf
10. *http://papers.ssrn.com/sol3/Papers.cfm?abstract_id=2326253*. http://papers.ssrn.com/sol3/Papers.cfm?abstract_id=2326253
11. *Adverse selection in cryptocurrency markets - Tiniç - 2023 ...*. https://onlinelibrary.wiley.com/doi/10.1111/jfir.12317
12. *Intraday return predictability in the cryptocurrency markets ...*. https://www.sciencedirect.com/science/article/pii/S1062940822000833
13. *Technical trading and cryptocurrencies | Annals of Operations ...*. https://link.springer.com/article/10.1007/s10479-019-03357-1
14. *http://binance.com/en/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b*. http://binance.com/en/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b
15. *Intraday Return Predictability in the Cryptocurrency Markets: Momentum, Reversal, or Both by Zhuzhu Wen, Elie Bouri, Yahua Xu, Yang Zhao :: SSRN*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4135239_code2537556.pdf?abstractid=4080253&mirid=1
16. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/user-data-streams/Event-Order-Update
17. *Get Funding Rate History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History
18. *Technical trading and cryptocurrencies*. https://centaur.reading.ac.uk/85715/8/Hudson-Urquhart2019_Article_TechnicalTradingAndCryptocurre.pdf
19. *Get Income History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/account/rest-api/Get-Income-History
20. *nottingham-repository.worktribe.com*. https://nottingham-repository.worktribe.com/OutputFile/40584797
21. *THE PROBABILITY OF BACKTEST OVERFITTING*. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
22. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
23. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/New-Order
24. *Market Simulation under Adverse Selection*. https://arxiv.org/html/2409.12721v2
25. *Technical analysis in cryptocurrency markets: Do transaction costs and bubbles matter? - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1042443122000816
26. *Research Paper: An Empirical Model of Market Impact in Cryptocurrency Trading: Decomposing Execution Costs into Spread, Temporary and Risk Components*. https://www.talos.com/insights/an-empirical-model-of-market-impact-in-cryptocurrency-trading
27. *Intraday return predictability in the cryptocurrency markets: momentum, reversal, or both*. https://www.cuats.co.uk/wp-content/uploads/2026/02/ssrn-4080253.pdf
28. *Technical Trading Revisited: False Discoveries, Persistence Tests, and Transaction Costs by Pierre Bajgrowicz, Olivier Scaillet  :: SSRN*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID1095202_code517200.pdf?abstractid=1095202
29. *The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns Trade-Off*. https://arxiv.org/pdf/2502.18625
30. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/depth?symbol=CRVUSDT&limit=1000
31. *http://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data*. http://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
32. *http://binance.com/en/academy/articles/bid-ask-spread-and-slippage-explained*. http://binance.com/en/academy/articles/bid-ask-spread-and-slippage-explained
33. *http://aqr.com/-/media/AQR/Documents/Insights/White-Papers/AQR-Transactions-Costs---Practical-Application.pdf?sc_lang=en*. http://aqr.com/-/media/AQR/Documents/Insights/White-Papers/AQR-Transactions-Costs---Practical-Application.pdf?sc_lang=en
