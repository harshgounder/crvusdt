# Mutation Validation Under Search and Execution Stress

## Executive Summary

- **EVO-0002 Decision - HOLD**: The mutation raises the supplied folds-1-8 same-close result from **+12.70% / 438 trades** to **+14.26% / 583 trades**, but its advantage over candle3 falls from **+1.56 percentage points** at the same close to only **+0.16 points** at the next open. Therefore, **1.40 of 1.56 points, or 89.74%, of the apparent incremental edge disappears under the executable timing convention**. With no mutation-level fold vector, neither a paired sign test nor a paired t-test can be run. Hold the candidate and request the aligned returns; do not merge it as an improved strategy. Sign tests operate on the signs of paired differences, while paired t-tests require the mean and standard deviation of those same differences, not two aggregate totals [7][5].

- **EVO-0003 Decision - REJECT**: Reducing the z-score threshold from **2.0 to 1.5** increases trades from **93 to 130**, or by **37 trades / 39.78%**, while the supplied same-close score remains exactly **+11.40%**. Under next-open execution, the mutation produces **+10.11%**, below the threshold-2.0 baseline's **+11.07%** by **0.96 percentage point**. The 37 admitted observations therefore show no aggregate same-close increment and a negative next-open increment. Reject the mutation unless a preregistered rerun of the marginal slice independently overturns that result.

- **Baseline Candle3 Is Promising, Not Certified**: Across the supplied 11 candle3 fold nets, the arithmetic mean is **13.3936%**, sample standard deviation is **18.8296%**, standard error is **5.6773%**, and one-sample t-statistic is **2.3591** with 10 degrees of freedom. The ordinary one-sided p-value is **0.0200** and the ordinary two-sided p-value is **0.0400**. However, the exact sign result is **9 positive / 2 negative**, with one-sided p = **0.032715** but two-sided p = **0.065430**. Thus the baseline passes an unadjusted directional mean test, fails a two-sided 5% sign test, and remains far below the stronger hurdles appropriate after a large search. Finance research specifically warns that the usual t near 2 is inadequate after many tried signals and recommends materially higher multiple-testing thresholds [11].

- **The Honest Eight-Fold Slice Is Weaker**: EVO-0002's reported aggregate covers folds 1-8, so the comparable baseline vector is the first eight candle3 folds, not all 11. Those eight have **6 positive / 2 negative folds**, mean **11.43375%**, sample SD **17.44598%**, SE **6.16809%**, and t = **1.85369**. Its exact one-sided sign p-value is **0.144531**, so the baseline does not establish broad foldwise consistency in the mutation's actual comparison window. This distinction prevents folds 9-11 from being silently used to strengthen an eight-fold mutation claim.

- **Search Debt Blocks DSR Certification**: The disclosed search surfaces contain **11,312 catalog rows + 2,874 monster-hunt cells + 222 screen cells = 14,408 visible opportunities**, before the unspecified per-strategy zoo grids. This is not automatically 14,408 independent trials, but it proves that four retained registry strategies are not the complete experiment set. DSR needs the selected Sharpe ratio, sample length, skewness, kurtosis, cross-trial Sharpe variance, and an effective number of independent trials [6]. Those inputs cannot be reconstructed from four winner totals.

- **SPA Certification Is Also Not Computable**: SPA requires a time-aligned benchmark loss vector with T observations and a T-by-k matrix containing one loss column per alternative model [12]. The available packet gives aggregates, selected fold returns, counts, and partial search history, not the synchronized loss matrix for all tried candidates. White's Reality Check likewise evaluates the maximum performance among all encountered specifications, rather than pretending the selected winner was the only test [4]. Therefore, **DSR >= 0.95 and SPA p <= 0.05 are presently uncomputable**, not failed values that may be replaced with optimistic estimates.

- **Three Thresholds Do Not Establish a Plateau**: The points **1.5 -> +11.40% / 130**, **2.0 -> +11.40% / 93**, and **2.5 -> +6.63% / 65** show one tie and one decline. They do not estimate uncertainty, locate both edges of a flat region, or survive selection adjustment. The minimum grid I would accept is **{1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 2.75}**, frozen before a new confirmation period. A quadratic interpolant through the three current points predicts an apparent peak at 1.75, but it has zero residual degrees of freedom and is an illustration of underidentification, not validation.

- **Live Evidence Is a Deployment Veto**: The supplied post-only demo loop records **110 registry exits** with candle3 **-0.498%/trade**, wr14 **-0.485%/trade**, zscore **-0.759%/trade**, and rsi_fade **-0.183%/trade**, plus a stated book mean of **-0.43%/trade**. The simple unweighted mean of the four displayed strategy means is actually **-0.48125%/trade**, so the reported -0.43% presumably uses different trade weights and must be reconciled. Maker fills can be adversely selected, and empirical live-order research finds a negative relationship between fill probability and post-fill returns [13]. No candidate should receive production capital while this common execution layer remains loss-making.

- **Fee Conservatism Does Not Explain the Live Loss**: The backtest models **0.05% taker per side, or 0.10% round trip**. The supplied venue rates are **0.02% maker and 0.05% taker**, consistent with Binance's stated regular-user example [14]. A two-sided maker fill would nominally cost **0.04% round trip**, 0.06 point less than the backtest assumption, yet the live means remain strongly negative. That directs diagnosis toward signal timing, fill selection, exits, state reconciliation, and accounting rather than a claim that the backtest was simply undercharged.

- **Action**: Reconstruct the trial ledger, export aligned mutation and baseline fold vectors, build hourly net-loss matrices, and rerun both candidates on next-open execution with actual costs. EVO-0002 may return for review only if its paired next-open difference clears the statistical and economic gates below. EVO-0003 should leave the candidate branch; retain it only as a documented failed trial so that future DSR, SPA, and PBO calculations do not suffer a file-drawer bias. PBO research explicitly warns that hiding trials understates overfitting [8].

## 1. Evidence Status, Provenance, and Decision Standard

The numerical CRVUSDT results in this report come from the execution-verified laboratory packet supplied in the request: **9,601 one-hour bars from 2025-07-07 through 2026-08-11**, 11 walk-forward folds, two mutation summaries, selected per-fold vectors, live-demo summaries, fee assumptions, and search-history counts. They are private primary evidence in this review. No public repository, immutable result artifact, or URL for PR7 was supplied, so it would be misleading to attach an unrelated public citation to those proprietary numbers. The inline source markers instead bind the statistical methods, exchange mechanics, and empirical execution cautions to real external sources. A reproducible review should add a git commit, data hash, and result-CSV hash to the lab packet.

The review uses four different questions that must not be collapsed. First, does a strategy have positive performance in the observed sample? Second, does a mutation improve its parent on the same observations? Third, does the selected result survive the fact that many alternatives were searched? Fourth, does the implementation preserve the backtested payoff in an executable loop? A one-sample t-test addresses only the first question. A paired test on mutation-minus-parent returns addresses the second. DSR, SPA, White's Reality Check, or PBO addresses the third. The next-open and live-paper evidence addresses the fourth.

This separation matters because a positive mutant total does not prove incremental value. EVO-0002's **+14.26%** is positive, but its relevant comparison is the difference from candle3's **+12.70%** under the same eight folds. EVO-0003's **+11.40%** is also positive, but the parent is already **+11.40%**. The null for a mutation review is therefore not simply "return <= 0." It is "mutation-minus-parent performance <= 0," followed by a practical-effect requirement and selection adjustment.

The default statistical bar in this report is one-sided 5% only where a positive direction and one fixed candidate were declared before observing the test sample. Because the EVO loop already searched and surfaced these mutations, an unadjusted one-sided p-value is descriptive, not final certification. The sign test makes few distributional demands but discards magnitude; the paired t-test uses magnitude but relies on the behavior of paired differences. NIST notes that a paired t-test may not be valid for nonnormal populations, particularly with a small sample [7]. Reporting both exposes rather than conceals that trade-off.

The economic bar is stricter than statistical positivity. A candidate must be positive after the specified **0.10% round-trip fee**, observed slippage, funding, and any execution delay. Its one-sided 95% lower confidence bound must exceed zero in next-open results; its incremental effect must also remain positive under plausible block lengths. Finally, the candidate must pass the family-level selection test once the trial ledger exists. A small p-value on an isolated winner is not a substitute because repeated testing raises the chance of at least one false discovery [11].

**Decision-ready insight:** The current evidence can support research triage, but it cannot support a claim that either mutation is statistically certified after search. That is why the correct actions are HOLD and REJECT rather than MERGE.

## 2. Complete Numerical Inventory of the Supplied Experiment

### 2.1 Walk-forward and execution-timing results

| Strategy | Honest same-close, folds 1-8 | Trades | Next-open | Trades | Same-to-open change | Timing judgment |
|---|---:|---:|---:|---:|---:|---|
| wr14 | **+5.26% tw** | **381** | **-14.64% tw** | **381** | **-19.90 pp** | Flips sign |
| candle3 | **+12.70%** | **438** | **+10.54%** | **438** | **-2.16 pp** | Survives |
| rsi_fade | **+10.58%** | **382** | **+9.02%** | **382** | **-1.56 pp** | Survives |
| zscore, threshold 2.0 | **+11.40%** | **93** | **+11.07%** | **93** | **-0.33 pp** | Survives |
| EVO-0002 | **+14.26%** | **583** | **+10.70%** | **583** | **-3.56 pp** | Positive, weak increment |
| EVO-0003, threshold 1.5 | **+11.40%** | **130** | **+10.11%** | **130** | **-1.29 pp** | Positive, below parent |

A taker trade executes immediately against resting orders, while a maker order rests and adds liquidity [14]. That distinction makes the next-open column more than a cosmetic sensitivity check. A same-close signal that uses the completed close cannot normally assume execution at that already completed close without a precisely demonstrated auction or latency mechanism. Market orders are taker trades because they remove liquidity [14]. The supplied post-only loop instead seeks maker execution, introducing fill probability and queue selection.

Wr14 is the clean failure control. Its **+5.26%** becomes **-14.64%**, a **19.90-point** collapse with no change in the reported 381 trades. Candle3, rsi_fade, and zscore remain positive, but "survives" means only that the aggregate sign remains positive. It does not prove that returns are significant, independent, or available after selection correction.

The full-window, 11-fold supplied scores are **candle3 +14.91%**, **wr14 +12.14%**, **rsi_fade +10.90%**, and **zscore +10.54%**. These full-window values should not be substituted into an eight-fold mutation comparison. They also do not equal the arithmetic mean, sum, or compounded result of the displayed fold percentages. The metric labeled "tw" therefore needs an explicit formula before it can be used as a return series or Sharpe input.

### 2.2 Per-fold results

| Fold | Candle3 net | Sign | wr14 net | Sign |
|---:|---:|:---:|---:|:---:|
| 1 | **-20.13%** | - | **-6.6%** | - |
| 2 | **+6.49%** | + | **-22.8%** | - |
| 3 | **+27.74%** | + | **+20.3%** | + |
| 4 | **+14.22%** | + | **+5.6%** | + |
| 5 | **+20.71%** | + | **+34.4%** | + |
| 6 | **+29.39%** | + | **-9.6%** | - |
| 7 | **-7.25%** | - | **-15.1%** | - |
| 8 | **+20.30%** | + | **+11.3%** | + |
| 9 | **+5.16%** | + | **+13.8%** | + |
| 10 | **+2.65%** | + | **+43.5%** | + |
| 11 | **+48.05%** | + | **+51.8%** | + |

The two fold vectors have a computed Pearson correlation of approximately **0.5176**. That does not prove a common factor, especially with only 11 observations, but it shows why four selected strategy totals cannot be treated as four clean independent replications. The strong late results in fold 11 lift both strategies. Dependence among trials is central to estimating an effective, rather than raw, number of DSR trials [6].

### 2.3 Candidate, live, fee, and search facts

| Item | Exact supplied fact | Immediate implication |
|---|---|---|
| EVO-0002 | Candle3 entries plus RSI(7)-cross-50 exit; **+14.26% / 583** same-close; **+10.70% / 583** next-open | Needs aligned parent-mutant differences |
| EVO-0003 | Z threshold 1.5; **+11.40% / 130** same-close; **+10.11% / 130** next-open | 37 added trades do not improve aggregate |
| EVO-0004 | Long-only; **-2.06% honest window**; rejected at author gate | Must remain in failed-trial ledger |
| Dose grid | **1.5 -> +11.40% / 130; 2.0 -> +11.40% / 93; 2.5 -> +6.63% / 65** | Insufficient plateau evidence |
| Live registry | **110 exits** over about **3.5 weeks** | Material implementation sample, but accounting incomplete |
| Live means | candle3 **-0.498%/tr**, wr14 **-0.485%/tr**, zscore **-0.759%/tr**, rsi_fade **-0.183%/tr** | All four are negative |
| Orphans | **6** stop-variant positions, **+24% to +55% unrealized**, not registry entries | Exclude from registry performance |
| Income census | **24 commissions**, **1 funding event**, **2 realized-PnL records = +6.70 USDT demo** | Does not reconcile with 110 exits |
| Fees | Model **0.05% taker/side = 0.10% RT**; venue **0.02% maker / 0.05% taker** | Run both conservative and realized-cost views |
| Search | **11,312-row catalog + 2,874-cell monster hunt + 222-cell screen** | At least 14,408 visible opportunities |
| Monster outcome | **0 monsters; 74 artifact positives killed** | Strong evidence of false-positive filtering need |

**Decision-ready insight:** The packet is rich enough to identify the evidentiary defects and calculate baseline descriptive tests. It is not rich enough to calculate mutation-paired tests, DSR, SPA, or an auditable live return.

## 3. Candle3 Baseline: Step-by-Step Sign Test

The 11 candle3 fold nets are:

`[-20.13, 6.49, 27.74, 14.22, 20.71, 29.39, -7.25, 20.30, 5.16, 2.65, 48.05]` percent.

For a one-sample sign test against zero, replace each nonzero return with its sign. There are **9 positives, 2 negatives, and 0 ties**. NIST's procedure excludes ties and uses the remaining count under a binomial distribution with success probability 0.5 [7]. Under the directional alternative that the median fold return is positive:

1. `n = 11` nonzero folds.
2. `X = number of positive folds = 9`.
3. Under the null, `X ~ Binomial(11, 0.5)`.
4. `P(X >= 9) = [C(11,9) + C(11,10) + C(11,11)] / 2^11`.
5. `= (55 + 11 + 1) / 2,048`.
6. `= 67 / 2,048`.
7. `= 0.03271484375`.

The **one-sided exact sign p-value is 0.032715**, so it clears an unadjusted, predeclared directional 5% bar. The ordinary equal-tail two-sided value is:

`2 x 0.03271484375 = 0.0654296875`.

Thus the **two-sided sign test does not clear 0.05**. NIST also cautions that the discreteness of the binomial means the attained significance level is generally not exact [7]. With 11 observations, the sign test has coarse resolution. For example, 8 positives would give one-sided `P(X >= 8) = 232/2,048 = 0.11328125`; moving from eight to nine positives changes the conclusion abruptly.

This result says something specific and limited: positive fold signs are unlikely at the 3.27% one-sided level if independent fold signs were fair coin flips. It does not say the mean return is 13.39% with certainty. It ignores whether the positive folds were +2.65% or +48.05%. It does not adjust for searching thousands of specifications. It does not prove that folds are independent regimes. It also does not validate EVO-0002 because the mutation's signs and paired differences are absent.

The eight-fold compatibility slice is weaker. Folds 1-8 have signs `[-,+,+,+,+,+,-,+]`, or **6 positive and 2 negative**. Its one-sided exact p-value is:

`P(X >= 6; n=8) = [C(8,6)+C(8,7)+C(8,8)] / 2^8`

`= (28+8+1)/256 = 37/256 = 0.14453125`.

The two-sided value is **0.2890625**. This is the baseline sign evidence for the same horizon on which EVO-0002's +14.26% was reported. It does not pass either ordinary bar. If the author produces only eight mutation folds, the paired sign test must also use eight. Seven positive paired differences would be the minimum to make an unadjusted one-sided exact sign result below 0.05, because `(C(8,7)+C(8,8))/256 = 9/256 = 0.03515625`. Six of eight would fail.

The sign test's robustness is useful here because fold 11 is +48.05%, much larger than several other folds. But robustness comes with low power because magnitude is discarded. The paired t-test should therefore be reported beside it, not in place of it. Agreement between the two would be stronger than either alone; disagreement is diagnostic of magnitude concentration or distribution shape.

**Decision-ready insight:** Candle3's full 11-fold signs support a directional research signal, but the directly comparable first-eight signs do not. The baseline is not so stable that a 1.56-point aggregate mutation increment can be accepted without fold-level pairing.

## 4. Candle3 Baseline: Step-by-Step Mean, SD, and t-Test

The arithmetic uses the 11 supplied fold percentages as observations. This treats each 30-day test fold equally. It does not treat each trade equally and does not assume that the reported full-window "tw" metric is the arithmetic mean.

### 4.1 Mean

The fold sum is:

`-20.13 + 6.49 + 27.74 + 14.22 + 20.71 + 29.39 - 7.25 + 20.30 + 5.16 + 2.65 + 48.05 = 147.33`.

Therefore:

`mean = 147.33 / 11 = 13.39363636%`.

### 4.2 Sample standard deviation

For each fold, subtract 13.39363636%, square the deviation, and sum. The computed squared-deviation sum is:

`sum[(r_i - mean)^2] = 3,545.54785455 percentage-points squared`.

Use `n-1 = 10` in the sample variance:

`sample variance = 3,545.54785455 / 10 = 354.55478545`.

Then:

`sample SD = sqrt(354.55478545) = 18.82962521%`.

The standard error under the ordinary independent-fold calculation is:

`SE = 18.82962521 / sqrt(11)`

`= 18.82962521 / 3.31662479`

`= 5.67734561%`.

### 4.3 t-statistic

NIST gives the one-sample statistic as `(sample mean - hypothesized mean) / (sample SD / sqrt(n))`, with `n-1` degrees of freedom [5]. Testing a zero mean:

`t = (13.39363636 - 0) / 5.67734561`

`= 2.35913705`, with `df = 10`.

Numerical integration of the Student t distribution gives:

- One-sided p-value: **0.020006**.
- Two-sided p-value: **0.040012**.
- Standardized mean, `d = mean/SD`: `13.39363636 / 18.82962521 = 0.711307` fold-SD units.

Under an isolated, prespecified experiment with acceptable fold independence and difference shape, the baseline clears both ordinary t-test bars. That conclusion is less robust than it looks. Removing fold 11 reduces the mean to **9.928%** and the t-statistic to approximately **1.997**. Removing fold 1 raises t to approximately **3.306**. The inference is therefore sensitive to individual regimes.

The first eight folds yield:

- Sum = **91.47%**.
- Mean = `91.47/8 = 11.43375%`.
- Squared-deviation sum = **2,130.5365875**.
- Sample SD = `sqrt(2,130.5365875/7) = 17.44598434%`.
- SE = `17.44598434/sqrt(8) = 6.16808692%`.
- t = `11.43375/6.16808692 = 1.85369470`, with `df=7`.

This first-eight t is below the usual two-sided critical value and approximately at, but not convincingly beyond, an unadjusted one-sided boundary. More importantly, ordinary critical values ignore the search that produced candle3.

The four strategy registry came from a very large selection process. Harvey, Liu, and Zhu argue that a newly discovered factor after extensive testing should exceed a t-ratio near 3 rather than the conventional 2, while noting that even 3 can be too low when unpublished attempts are omitted [11]. That paper concerns factor research rather than this exact crypto system, so its threshold is a warning benchmark, not a drop-in correction. Still, candle3's **2.359** does not clear it.

Serial correlation creates another limitation. Sharpe and mean-return inference depends on the return series' time-series properties; naive annualization can materially overstate or understate risk-adjusted performance [10]. The 30-day test windows do not overlap if the 30-day roll is implemented as stated, but market regimes and overlapping 60-day training sets can still induce dependence. Eleven observations are too few to estimate a stable long-run variance. A sample lag-one correlation of approximately **-0.1897** is descriptive only; it must not be used to claim an effective sample larger than 11.

Finally, if the 11 fold percentages were sequential simple returns, compounding them would produce approximately **+245.62%**, not the supplied **+14.91% full-window tw**. That discrepancy does not imply an error; it proves that the metrics use different weighting, scaling, or denominators. The author must define `tw` before any Sharpe, DSR, or marginal-expectancy calculation uses it.

**Decision-ready insight:** Baseline candle3 passes an ordinary unadjusted mean test on 11 folds but not a search-adjusted research standard. It is a viable parent for controlled mutation testing, not a statistically certified production edge.

## 5. EVO-0002 Case Study: Aggregate Gain Versus Executable Increment

EVO-0002 keeps candle3 entries and replaces or augments the exit with an **RSI(7)-cross-50 exit**. On folds 1-8, the supplied same-close result changes from **+12.70% / 438 trades** to **+14.26% / 583 trades**. At first glance, the mutation appears better. The exact increment is:

`14.26 - 12.70 = +1.56 percentage points`.

The trade-count increment is:

`583 - 438 = 145 trades`.

Relative trade growth is:

`145 / 438 = 0.33105023 = 33.105%`.

If, only as a rough diagnostic, the aggregate percentage-point difference were additively attributable to the added trades, the increment would be:

`1.56 / 145 = 0.0107586 percentage point per added trade`.

That is not a valid per-trade expectancy because exits can alter every common trade's return, holding period, overlap, and subsequent opportunity set. It is a scale diagnostic. It says that a 33.1% increase in trades buys only 1.56 aggregate points before timing stress.

Under next-open execution, the parent is **+10.54% / 438** and EVO-0002 is **+10.70% / 583**. The mutation's executable increment is:

`10.70 - 10.54 = +0.16 percentage point`.

The same rough scale diagnostic is:

`0.16 / 145 = 0.00110345 point per added trade`.

The mutation's incremental edge loss from same-close to next-open is:

`1.56 - 0.16 = 1.40 points`.

As a fraction of its apparent same-close advantage:

`1.40 / 1.56 = 0.8974359 = 89.7436%`.

This is the central result for EVO-0002. The mutation's total remains positive, but nearly nine-tenths of its claimed advantage over its parent is timing-sensitive. The relevant question is not whether +10.70% is attractive in isolation. It is whether +0.16 point over the parent, spread across 145 additional trades, is reproducible after costs and selection.

A naive ratio also shows declining score efficiency. Same-close score per reported trade is `14.26/583 = 0.02446` for EVO-0002 versus `12.70/438 = 0.02900` for candle3. The mutation ratio is about 84.3% of the parent's. Next-open, the corresponding ratios are `10.70/583 = 0.01835` and `10.54/438 = 0.02406`, so the mutant is about 76.3% of the parent. These are not expected returns because `tw` is undefined, but they show why more trades must not be mistaken for more evidence.

There are plausible counterexamples. The RSI exit could reduce tail risk or holding time even if mean return barely rises. It could distribute returns more evenly across folds, which an aggregate cannot reveal. It could reduce drawdown or exposure enough to justify a small mean increment. Conversely, it could create many tiny winners while worsening occasional losses. Without per-fold and per-trade data, none of those mechanisms can be evaluated.

Execution also matters. An exit rule using an RSI crossing can be especially sensitive to bar completion. If the crossing is known only at the close, a same-close exit may use information that was unavailable before the execution price. The next-open result is therefore the minimum credible aggregate for review unless the author demonstrates an intrabar event and executable order timestamp. The market-making literature shows that seemingly profitable public signals can be destroyed by fees or by the subset of maker orders that actually fill [13].

**Decision-ready insight:** EVO-0002's positive total survives, but its incremental claim almost disappears. The candidate remains potentially useful as a risk-shaping exit, yet the supplied evidence does not establish that it improves candle3.

## 6. Exact EVO-0002 Data Request and Paired Tests

The author should return one immutable row per fold for both parent and mutation. Because the published mutation summary is folds 1-8, the first valid paired test has **n=8**. Folds 9-11 may be added only by running the previously frozen mutation on those untouched windows without changing code, parameters, fees, or selection rules. If those folds have already informed development, label them contaminated and do not present an 11-fold confirmatory p-value.

### 6.1 Required fold-level fields

| Field | Exact requirement | Why it is needed |
|---|---|---|
| Identity | strategy ID, parent ID, mutation ID, git SHA, result CSV hash | Prevent code drift |
| Fold | fold number, train start/end, test start/end | Prove alignment |
| Execution | same-close and next-open as separate frozen runs | Test lookahead sensitivity |
| Return | exact unrounded net fold return for parent and mutant | Form paired differences |
| Components | gross PnL, entry fees, exit fees, slippage, funding | Explain the difference |
| Activity | entries, exits, fills, cancels, holding hours, exposure hours | Detect path changes |
| Risk | max drawdown, volatility, worst trade, tail loss | Check risk-shaping claims |
| Time series | hourly net return or PnL for every test hour, including zeros | Bootstrap and SPA |
| Trades | entry signal time, order time, fill time/price, exit time/price, side, quantity | Audit executability |
| State | position before/after each event and collision rules | Detect opportunity displacement |

### 6.2 Paired arithmetic to run immediately

For each aligned fold `i`, define:

`d_i = EVO0002_net_i - candle3_net_i`.

Do not calculate the standard deviation of the two strategies separately and combine them as if independent. The strategies use the same market windows, so the covariance is valuable. The paired t statistic is based on the standard deviation of the differences [5].

The exact sequence is:

1. List all `d_i` at full precision.
2. Report `n`, minimum, maximum, median, mean, sample SD, and a fold plot.
3. Count `d_i > 0`, `d_i < 0`, and ties.
4. Run the paired sign test, excluding exact ties as NIST specifies [7].
5. Calculate `mean_d = sum(d_i)/n`.
6. Calculate `sd_d = sqrt(sum[(d_i-mean_d)^2]/(n-1))`.
7. Calculate `SE_d = sd_d/sqrt(n)`.
8. Calculate `t_pair = mean_d/SE_d`, with `df=n-1`.
9. Report one-sided and two-sided p-values, not only the favorable one.
10. Inspect a Q-Q plot and leave-one-fold-out t statistics because n is small.
11. Bootstrap the aligned hourly return differential with stationary blocks.
12. Repeat for next-open; that is the decision series.

The paired sign null is that positive and negative mutation effects are balanced. The paired t null is `mean(d_i) <= 0` for the preregistered directional claim. NIST's paired formulation tests the mean of matched differences and uses `n-1` degrees of freedom [5].

For n=8, my minimum unadjusted descriptive gate is at least **7 positive differences**, one-sided sign p = **0.03515625**, plus paired t p <= 0.05. For n=11, at least **9 positive differences** gives one-sided sign p = **0.03271484**. These sign thresholds are not enough after search; they are first-stage consistency checks.

The practical gate is more demanding:

- Next-open `mean_d > 0` after all fees, slippage, and funding.
- One-sided 95% stationary-bootstrap lower bound for mean hourly PnL differential greater than zero.
- No single fold contributes more than half of total differential PnL.
- Mutation does not increase drawdown or tail loss enough to erase its mean benefit.
- SPA p <= 0.05 against candle3 when all current EVO candidates are included.
- Registry-level search correction documented separately.

A possible counterexample is that the mutation improves risk rather than mean. If the next-open return difference remains near +0.16 point but max drawdown falls materially and consistently, the candidate may be reconsidered as a risk-control mutation. That must be a preregistered endpoint with a corresponding paired risk statistic; it cannot be invented after the mean claim fails.

**Decision-ready insight:** The single most important missing object is the vector of eight or eleven aligned mutation-minus-parent fold returns. Until it exists, every superiority statement is an aggregate impression rather than a statistical test.

## 7. EVO-0003 Case Study: The 37 Marginal Trades

EVO-0003 lowers the z-score entry threshold from **2.0 to 1.5**. The supplied same-close totals are:

- Threshold 2.0: **+11.40% / 93 trades**.
- Threshold 1.5: **+11.40% / 130 trades**.

The admitted count is:

`130 - 93 = 37 trades`.

Relative to the baseline count:

`37 / 93 = 0.39784946 = 39.7849%`.

The displayed aggregate increment is:

`11.40 - 11.40 = 0.00 percentage point`.

If returns were additive, unrounded, and the 93 baseline trades were an unchanged subset, the 37 marginal trades would sum to zero net contribution. None of those conditions is established. The totals are rounded to two decimals, compounding may be involved, and an extra trade can occupy the strategy when a later threshold-2.0 signal arrives. Therefore, **37 count difference does not automatically identify 37 causally separable trades**.

Next-open results are more adverse:

- Threshold 2.0 baseline: **+11.07% / 93**.
- Threshold 1.5 mutation: **+10.11% / 130**.
- Difference: `10.11 - 11.07 = -0.96 percentage point`.

The mutation thus increases activity by nearly 40% while reducing executable aggregate performance by 0.96 point. Its same-close score-per-trade diagnostic is `11.40/130 = 0.08769` versus `11.40/93 = 0.12258`, a 28.46% reduction. Next-open it is `10.11/130 = 0.07777` versus `11.07/93 = 0.11903`, a 34.66% reduction. Again, these ratios are not expectancy unless `tw` is defined as additive PnL; they demonstrate dilution.

The causal marginal set should begin with the raw entry signal, not the closed-trade list. If the z-score rule is symmetric, label every eligible bar satisfying `1.5 <= abs(z_entry) < 2.0` before applying position-state constraints. If long and short rules use signed thresholds, retain the signed definitions separately. Then run two shadow state machines on the same bars: one at 1.5 and one at 2.0. Log whether each raw marginal signal becomes an order, is suppressed by an existing position, changes a later exit, or displaces a baseline trade.

This distinction creates four categories:

1. **Pure added trades**: the mutation opens and closes a position while the baseline remains flat, without displacing a baseline opportunity.
2. **Modified common trades**: both variants trade the same signal but entry or exit timing differs due to state.
3. **Displaced baseline trades**: a prior marginal position prevents the mutation from taking a later threshold-2.0 entry.
4. **Path-dependent tails**: a marginal trade changes exposure through funding, stops, liquidation distance, or overlapping signals.

Only category 1 has a simple "37 marginal trades" interpretation. The full mutation-versus-parent test must include all four through an aligned hourly PnL differential.

A favorable counterexample remains possible: the marginal trades might earn a small positive mean but reduce the return of displaced common trades. In that case the threshold mutation is still harmful as implemented, though the raw marginal signal might be useful in a multi-position architecture. The opposite is also possible: pure marginal trades lose, but changed exits on common trades help. That would refute the claim that the 1.5-to-2.0 slice itself carries the benefit.

**Decision-ready insight:** The observed executable outcome already points against EVO-0003. A forensic marginal slice is valuable for learning, but the burden is now on the candidate to reverse a measured -0.96-point next-open deficit, not merely to show that some of the 37 trades won.

## 8. EVO-0003 Per-Trade Expectancy and Block Bootstrap Procedure

### 8.1 Data slicing

Export one row per candidate trade and one row per hour. Required trade fields are signal timestamp, z-score computed from data available at that timestamp, threshold classification, side, order timestamp, fill timestamp, fill price, quantity, exit trigger, exit order and fill, gross PnL, commission on both legs, funding, slippage benchmark, holding time, maximum favorable excursion, and maximum adverse excursion. Keep rejected and unfilled post-only orders in a separate order table; filled trades alone cannot diagnose selection.

For a long trade, calculate gross simple return as:

`g_i = exit_price_i / entry_price_i - 1`.

For a short trade:

`g_i = 1 - exit_price_i / entry_price_i`,

or use a consistently defined log-return formulation. Then calculate net trade return:

`r_i = g_i - entry_fee_i - exit_fee_i - funding_i - slippage_i`.

The conservative modeled fee is:

`0.05% entry + 0.05% exit = 0.10% round trip`.

The supplied venue example gives 0.02% maker and 0.05% taker for a regular user [14]. Run three cost columns: conservative all-taker 0.10%, theoretical all-maker 0.04%, and actual demo ledger costs. A maker order must rest until matched to qualify as maker [14], so label from the fill record rather than from order intent.

### 8.2 Point estimate

For the pure marginal set of size `m`, calculate:

`mean_marginal = sum(r_i)/m`.

`sd_marginal = sqrt(sum[(r_i-mean_marginal)^2]/(m-1))`.

`SE_IID = sd_marginal/sqrt(m)`.

For a genuine 37-trade set, `m=37`. Report median, win rate, profit factor, worst trade, expected shortfall, and PnL concentration beside the mean. The IID standard error is descriptive because trades close in market-time clusters and can share regimes.

Also calculate the aligned hourly differential:

`d_t = net_PnL_threshold1.5_t - net_PnL_threshold2.0_t`.

Include zero-return hours. This series captures marginal trades, changed common trades, and displaced opportunities. It is the primary series for the strategy-level decision.

### 8.3 Stationary block bootstrap

A standard IID bootstrap shuffles individual trades and breaks serial dependence. White's implementation uses the Politis-Romano stationary bootstrap for dependent processes [4]. It samples blocks of geometrically distributed random length with mean `b`; with probability `q=1/b` a new random starting observation is chosen, otherwise the next chronological observation is continued [4].

Use this exact protocol:

1. Sort the 37 marginal trade returns by signal time.
2. Preserve simultaneous or overlapping trades in deterministic order, or preferably bootstrap the hourly differential series.
3. Predeclare 10,000 replicates and a fixed random seed.
4. Estimate an initial block length from the PnL and sign autocorrelation, but do not trust one estimate with 37 trades.
5. Run sensitivity mean block lengths `b = 2, 3, 5, 8, 13` trades. For hourly PnL, include lengths covering typical holding time and at least one day.
6. In each replicate, generate a length-m series by concatenating random geometric blocks with wraparound.
7. Calculate replicate mean net return.
8. Use the fifth percentile as the one-sided 95% lower confidence limit.
9. Repeat for all-taker, all-maker, and actual-cost returns.
10. Repeat on aligned hourly mutation-minus-baseline PnL.

Block length one degenerates toward the ordinary bootstrap, while larger lengths preserve more dependence [4]. If conclusions change sign across reasonable block lengths, classify the result as unstable rather than selecting the favorable length.

### 8.4 Pass/fail threshold

EVO-0003 passes the marginal gate only if all of the following hold:

- At least 37 events are fully reconciled and the causal categories sum to the observed activity difference.
- Mean pure-marginal net return is positive under 0.10% round-trip fees plus observed slippage and funding.
- The one-sided 95% stationary-bootstrap lower bound is **strictly above 0.0000% per trade** for every predeclared central block length.
- The aligned hourly mutation-minus-parent lower bound is also above zero.
- Next-open aggregate difference is positive on a new untouched sample.
- No single trade or single fold supplies more than half the marginal PnL.
- SPA consistent p-value is <= 0.05 for the threshold family after its full grid is included.

The present candidate fails before bootstrap: displayed same-close increment is zero and next-open increment is -0.96 point. The bootstrap is therefore a diagnostic request, not a reason to delay removing the mutation from the merge queue.

**Decision-ready insight:** Use the 37-trade bootstrap to understand failure and preserve the trial record. Do not use it to rescue a candidate by searching block lengths, cost conventions, or trade classifications after seeing the result.

## 9. Dose-Response Analysis: Why Three Points Do Not Make a Plateau

The supplied dose grid is:

| Z threshold | Same-close score | Trades | Change from prior threshold |
|---:|---:|---:|---:|
| **1.5** | **+11.40%** | **130** | Reference mutation |
| **2.0** | **+11.40%** | **93** | 0.00 pp; -37 trades |
| **2.5** | **+6.63%** | **65** | -4.77 pp; -28 trades |

A plateau requires more than equal rounded responses at two settings. The tie could reflect rounding, offsetting PnL, a broad flat region, or a local crossing. The 2.5 point establishes deterioration on one side but does not locate the left edge. There are no standard errors, simultaneous intervals, or independent confirmation points.

A three-point quadratic illustrates the danger. Center the threshold at 2.0, so `x = z - 2.0`, and fit:

`y = a + b*x + c*x^2`.

At `x=0`, `a=11.40`. At 1.5, `x=-0.5` and:

`11.40 = 11.40 - 0.5b + 0.25c`, so `-0.5b + 0.25c = 0`.

At 2.5, `x=+0.5` and:

`6.63 = 11.40 + 0.5b + 0.25c`, so `0.5b + 0.25c = -4.77`.

Adding the equations gives `0.5c = -4.77`, hence `c=-9.54`. Substitution gives `b=-4.77`. The fitted curve is:

`y = 11.40 - 4.77x - 9.54x^2`.

Its vertex is:

`x* = -b/(2c) = 4.77/(-19.08) = -0.25`,

so the apparent optimum is `z*=1.75`, with:

`y(1.75) = 11.40 + 1.1925 - 0.59625 = 11.99625%`.

This number is not a forecast. Three observations determine three coefficients exactly, leaving **zero residual degrees of freedom** and no error estimate. A different functional form can produce a different optimum while matching every point. The calculation demonstrates why a visually plausible plateau or peak is underidentified.

My minimum convincing grid is:

`{1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 2.75}`.

The grid adds resolution on both sides of 2.0 while limiting additional search. It must be frozen before running a new confirmation window. For each threshold, retain exact next-open hourly PnL, trades, exposure, drawdown, and costs. Use 2.0 as the parent benchmark and include all seven alternatives in a simultaneous SPA or step-down comparison.

A plateau claim passes only if at least three consecutive interior points have economically similar next-open performance under a predeclared equivalence margin, their simultaneous uncertainty intervals overlap that margin, and no one point is selected solely because it wins the sample. The equivalence margin should be denominated in net return per unit exposure or per hour, not in the undefined `tw` score. The current 1.5 point cannot qualify because it is already 0.96 point below 2.0 next-open.

A broader nine-point exploratory grid, adding 1.00 and 3.00, could reveal tails, but those extra points increase trial burden. If run, they must enter the ledger even when poor. The seven-point set is the minimum confirmatory design; the nine-point set is exploratory and requires a later holdout.

**Decision-ready insight:** Do not call the current shape a plateau. At most, it is a rounded tie between 1.5 and 2.0 followed by deterioration at 2.5. The minimum seven-point, next-open, selection-adjusted grid is required.

## 10. Trial-Ledger Burden: What 14,408 Visible Opportunities Mean

The disclosed surfaces total:

`11,312 + 2,874 + 222 = 14,408`.

The monster hunt generated **74 artifact positives** among 2,874 cells:

`74 / 2,874 = 0.0257481 = 2.57481%`.

The final four registry strategies represent:

`4 / 14,408 = 0.000277624 = 0.0277624%`

of the visible opportunities. Neither ratio is a p-value. They quantify how much filtering occurred and why winner-only inference is unsafe.

There are two opposite errors to avoid. Counting every catalog row as an independent completed backtest could grossly overstate multiplicity if many rows were merely indicator observations, duplicates, or deterministic screens. Counting only four registry winners grossly understates multiplicity if the catalog, cells, zoo grids, and mutations were scored on the same CRVUSDT sample and influenced selection. The correct unit is each actually considered model configuration or terminal guided search that could have been selected.

The PBO framework requires a T-by-N matrix whose columns are tried configurations and whose rows are synchronous performance observations [8]. For guided searches, the paper advises representing the final outcome of each converged guided search rather than every intermediate steering step [8]. That nuance is directly relevant to the external agent's EVO loop. A blind grid cell is naturally a trial column. A mutation sequence in which Kiki used earlier outcomes to choose the next mutation may be one guided-search path plus separately selectable terminal candidates, depending on the governance rule. The ledger must preserve enough information to make that classification auditable.

An illustrative Bonferroni calculation shows the scale, but it is not the recommended final test. If all 14,408 opportunities were independent hypotheses, familywise alpha 0.05 would allocate:

`0.05 / 14,408 = 0.00000347029`

per two-sided test, corresponding to a normal z magnitude of approximately **4.6408**. The independence assumption is false for neighboring indicators and thresholds, while Bonferroni can be conservative. Still, it shows why t=2.359 cannot be advertised as search-adjusted proof.

The DSR expected-maximum correction also illustrates sensitivity to effective trial count. The standard-normal expected-maximum factor is approximately:

| Effective independent trials N | Expected-maximum factor |
|---:|---:|
| 10 | **1.5746** |
| 100 | **2.5306** |
| 1,000 | **3.2551** |
| 14,408 | **3.9490** |

The factor multiplies the cross-trial standard deviation of estimated Sharpe ratios and is added to their mean in the DSR threshold [6]. It is not itself the required Sharpe. Because N and cross-trial variance are missing, the table is a sensitivity illustration only.

The unspecified zoo grids make 14,408 a visible-opportunity count, not a firm upper bound. Conversely, correlation could make the effective N far lower. DSR literature explicitly warns against substituting the raw number of dependent trials for independent N and proposes correlation or information-based estimates [6]. The responsible report is therefore a range analysis after reconstruction, not a made-up N.

The 74 killed artifacts are evidence that the gate caught some errors, which is good engineering. They do not reduce trial count to zero. A false positive that was examined and rejected still belongs in the research history. EVO-0004's **-2.06%** author-gate rejection similarly belongs in the mutation ledger. PBO warns that hiding trials underestimates overfit [8].

**Decision-ready insight:** The disclosed history makes post-selection correction mandatory but does not provide the data required to calculate it. The registry must remain uncertified until the actual tried set and aligned PnL paths are reconstructed.

## 11. DSR >= 0.95: Exact Inputs and Current Computability

The Deflated Sharpe Ratio corrects for two inflation sources: selection among multiple trials and nonnormal returns [6]. Its threshold uses the expected maximum estimated Sharpe over N effective independent trials, and its probability denominator adjusts for sample length, skewness, and kurtosis [6].

For the selected strategy, the required calculation is conceptually:

`DSR = NormalCDF[(SR_hat - SR_threshold) / SE_non_normal]`,

where:

`SE_non_normal = sqrt[(1 - skew*SR_hat + ((kurtosis-1)/4)*SR_hat^2)/(T-1)]`.

The expected-maximum threshold depends on the mean and variance of Sharpe estimates across trials and effective N [6]. A DSR of at least 0.95 means the selected Sharpe clears that deflated threshold with at least 95% probability under the model.

### 11.1 Input audit

| DSR input | Required form | Present? | Why current data are insufficient |
|---|---|:---:|---|
| Selected SR | Sharpe from a specified frequency of net returns | No | `tw` aggregate is not a Sharpe |
| T | Count of return observations used in SR | Ambiguous | 9,601 bars exist, but exposure-adjusted return vector is absent |
| Skewness | Skew of selected net-return series | No | Cannot derive from totals or 11 fold returns reliably |
| Kurtosis | Kurtosis of selected net-return series | No | Same limitation |
| Cross-trial SR variance | Variance of comparable SR estimates for all trials | No | Only selected aggregates are reported |
| Raw trial count | Every actually selectable test | Partial | 14,408 visible opportunities plus unknown zoo |
| Effective N | Dependence-adjusted independent-trial count | No | Needs trial-return correlation or redundancy model |
| Common costs | Same fee/slippage/funding convention | Partial | Backtest fee is known; per-trial actual components are not |

The fact that there are 9,601 bars does not solve T. If the strategy is flat for many bars, one may use hourly portfolio returns including zeros, but the capital denominator and exposure convention must be specified. Using only trade returns gives a different T and dependence structure. Mixing annualized Sharpe values computed from different activity frequencies corrupts the cross-trial variance.

The 11 fold returns are also inadequate. With only 11 points, skewness and kurtosis are unstable, and the values do not correspond to the same `tw` metric. More importantly, DSR selection correction needs performance dispersion across all trials, not only within the winner. Winner-only records hide unsuccessful experiments and selection bias [6].

A defensible reconstruction should calculate every strategy's net hourly portfolio return on the same 9,601-bar index, including zeros when flat and actual funding when exposed. Compute comparable Sharpe estimates, their variance, pairwise correlations, and a range of effective N. Then report DSR under at least three N methods: raw N as a conservative sensitivity, a correlation-based effective N, and a family-cluster count. Do not choose the method that makes DSR exceed 0.95.

DSR should be calculated separately for two claims. Registry DSR asks whether the selected base strategy survives the entire catalog, hunt, screen, and zoo search. Mutation-family DSR asks whether EVO-0002 or EVO-0003 survives all mutations tried after the parent was frozen. Passing only the smaller mutation-family correction does not erase the parent's earlier search debt.

**Decision-ready insight:** **DSR >= 0.95 is not computable from the supplied packet.** Any numeric DSR now would require invented moments, invented cross-trial variance, or invented effective N.

## 12. SPA p <= 0.05: Exact Matrix and Current Computability

SPA asks whether any alternative model has superior predictive ability relative to a benchmark while accounting for the set of alternatives. The operational implementation requires a T-element benchmark loss vector and a T-by-k array of alternative-model losses [12]. It can use stationary, circular, or moving-block bootstraps, with studentization enabled by default [12].

For mutation review, define loss at each hour as negative net portfolio PnL after fees, slippage, and funding:

`loss_parent_t = -net_PnL_parent_t`.

`loss_candidate_j,t = -net_PnL_candidate_j,t`.

Then the performance differential is benchmark loss minus model loss. A positive mean differential indicates that the candidate has lower loss, or higher net PnL, than the parent. All columns must share the same timestamps and capital denominator.

Use candle3 as the benchmark for the candle3 mutation family and zscore threshold 2.0 as the benchmark for the threshold family. Include every attempted mutation that was actually eligible for selection, including EVO-0004 and unsuccessful variants. The implementation reports lower, consistent, and upper p-values reflecting different recentering choices [12]. Report all three and predesignate the consistent p-value as the decision statistic.

For registry-level validation, use a no-trade or explicitly chosen benchmark and include every selectable base strategy column. Testing only candle3, wr14, rsi_fade, and zscore after they were selected from a much larger search would condition away the very multiplicity SPA is intended to address. White's null is that the best encountered model has no superiority over the benchmark, and its statistic takes the maximum across alternatives [4].

The bootstrap must preserve dependence. The available implementation defaults block size to approximately the square root of T when unspecified, but advises choosing it appropriately for the data [12]. Rather than accept a silent default, report sensitivity over block sizes linked to holding period, one day, several days, and observed PnL autocorrelation. Use at least 10,000 replications for final governance even though software examples may default to fewer.

The current packet lacks every time-indexed loss column. Fold totals cannot be expanded back into hourly losses. Trade counts cannot reveal the timing of exposure. The four selected strategies also omit the alternatives whose search created selection bias. Therefore, **SPA p <= 0.05 is not currently computable**.

A useful interim test, once trade exports arrive, is a family-level SPA for the seven z thresholds. That can decide whether any threshold beats 2.0. It does not certify the entire registry, but it answers the mutation question. Similarly, an EVO family SPA can place EVO-0002, EVO-0003, EVO-0004, and all other attempted mutations in one comparison against their parents, provided loss scales are compatible.

**Decision-ready insight:** SPA is the most direct final test for mutation superiority, but only after reconstruction of aligned net-loss columns and inclusion of all eligible alternatives. Four winner aggregates cannot substitute for that matrix.

## 13. PBO and White Reality Check as Cross-Checks

PBO answers a different question from DSR and SPA: how often does the model selected as best in-sample rank below the median out-of-sample? The method constructs a synchronous T-by-N performance matrix, partitions rows into an even number of blocks, considers combinations of half the blocks as in-sample, and evaluates the selected strategy on the complement [8].

This is attractive for the registry because it directly studies selection instability. It could reveal that the apparent best threshold or strategy changes when regimes are recombined. However, PBO is not valid on a winner-only matrix. Its columns must represent the tried configurations, and the performance metric must be estimable on row subsets [8].

PBO also cannot repair a flawed backtest. Its authors explicitly note that incorrect transaction costs or use of unavailable information cause the method to assess flawed inputs [8]. That warning applies to same-close execution. The loss matrix should therefore use next-open or verified intrabar execution before PBO is interpreted.

White's Reality Check provides a complementary maximum-statistic bootstrap. Its bootstrap statistic recenters each model's performance and compares the observed maximum with maxima from dependent resamples [4]. SPA generally improves power by reducing sensitivity to poor or irrelevant alternatives, but both require the encountered model set.

Use the methods as follows:

1. DSR for the selected strategy's Sharpe significance after nonnormality and effective trial count.
2. SPA for candidate-versus-benchmark superiority across a model family.
3. PBO for instability of the selection procedure across regime combinations.
4. White's Reality Check as a conservative robustness comparison.

Agreement is not guaranteed. A candidate might have positive DSR but high PBO if it wins overall through a few regimes and selection rank is unstable. It might pass a small family SPA but fail registry DSR because the parent came from a huge search. Those are informative tensions, not reasons to choose the favorable test.

The minimum PBO ledger is the same synchronous hourly matrix needed for SPA, plus labels describing which configurations were genuinely selectable. The paper notes that too few columns make relative ranks coarse and that sensitivity to PBO below one-tenth requires N much greater than 10 [8]. The disclosed search is large enough in principle; the obstacle is missing paths, not too few nominal ideas.

**Decision-ready insight:** PBO and Reality Check should be reported as cross-checks after executable loss paths are rebuilt. Neither can be calculated honestly from the current summaries.

## 14. Live Paper Loop: The Strongest Counterevidence

The post-only demo loop has run for about **3.5 weeks** and produced **110 registry exits**. The supplied per-trade means are all negative:

| Registry strategy | Live mean per exit | Rank |
|---|---:|---:|
| rsi_fade | **-0.183%/trade** | Least negative |
| wr14 | **-0.485%/trade** | 2 |
| candle3 | **-0.498%/trade** | 3 |
| zscore | **-0.759%/trade** | Worst |

The unweighted average of those four displayed means is:

`(-0.498 - 0.485 - 0.759 - 0.183) / 4`

`= -1.925 / 4`

`= -0.48125% per trade`.

The packet separately states the registry-book mean as **-0.43%/trade**. Both can be true if strategy trade counts differ and -0.43 is exit-weighted. The exact weighting must be published. Multiplying the stated book mean by 110 gives **-47.3 percentage-trade units**, but that is not portfolio return because position sizes, overlap, compounding, and capital denominators are unknown.

The result is difficult to blame on the stated fee difference. Modeled all-taker cost is **0.10% round trip**. Two VIP0 maker legs would be **0.04%**, nominally 0.06 point cheaper. The live strategy means are negative by 0.183% to 0.759% per trade, larger than that nominal saving. Moreover, live maker execution changes which trades fill. Research using 232,897 live minimum-sized maker orders documents a negative relationship between maker fill likelihood and post-fill returns [13]. Maker rebates or lower fees do not guarantee a profitable fill set.

The same research finds that simple imbalance-based taker and maker strategies were negative after fees or adverse filling; favorable price moves often escaped maker fills, while reversals filled [13]. Its exact BTC perpetual market is not CRVUSDT and its strategy is not candle3, so it does not prove the mechanism here. It establishes that adverse selection is a credible failure mode requiring order-level analysis.

The six orphan stop-variant positions at **+24% to +55% unrealized** cannot be used to offset registry losses. They are not registry entries, remain open, and represent a different strategy/state definition. Marking them into the registry would create survivorship and boundary errors. Their existence instead proves the need for a position ownership invariant: every live position must map to one registry strategy, version, entry event, and exit policy.

The live data may still be too short to estimate long-run expectancy, but it is long enough to reject an assumption that the implementation is behaving like the backtest. A candidate mutation built on that common loop inherits the execution uncertainty. Production promotion before reconciliation would test software, accounting, fill selection, and signal alpha simultaneously.

**Decision-ready insight:** Treat the live loop as a deployment veto, not as a final estimate of strategy value. Stop adding strategic complexity until the 110 exits reconcile to orders, commissions, funding, and realized PnL.

## 15. Income Census and Accounting Failure Scenarios

The income census contains **24 commission records from one entry burst, 1 funding event, and 2 realized-PnL records totaling +6.70 USDT demo**. That is not an obvious accounting match for **110 registry exits**. Several benign explanations exist: the API range may be incomplete, commissions may be aggregated, realized PnL may be reported under another income type, exits may be partial, or the registry's "exit" may be a logical event rather than an exchange fill. None should be assumed.

Reconciliation should begin from exchange order and trade IDs, not strategy summaries. For every registry exit:

1. Identify the strategy and position ID.
2. Identify all exchange orders associated with entry and exit.
3. Expand orders into fills and partial fills.
4. Sum fill quantities and verify that position quantity returns to the expected state.
5. Join each fill to commission currency and amount.
6. Join all funding events during the holding interval.
7. Join realized-PnL income records.
8. Recalculate gross and net PnL from fill prices and quantities.
9. Compare with registry PnL and flag residuals.
10. Confirm that orphan positions are excluded from registry totals.

A post-only flag is not enough to classify fee treatment. Confirm actual maker status on every fill. Binance defines maker as liquidity that rests until matched [14]. If an order is rejected because it would cross, the absence of a fill is part of strategy performance. If the loop cancels and replaces repeatedly, queue position changes and can reduce fill quality. Queue-position research finds that being at the front of a queue carries value, with magnitude varying by symbol [15].

Failure scenarios include duplicate entry bursts, stale position state after reconnect, wrong hedge/one-way position mode, exits applied to the wrong strategy, commission currency conversion errors, funding omitted, partial closes counted as full exits, and stop variants sharing the same symbol-level position. Each can create a registry mean that is mathematically correct relative to its own events but economically unrelated to the exchange account.

The two realized-PnL records totaling +6.70 USDT do not invalidate the negative per-trade means because their bases may differ. Nor do they validate profitability. The only acceptable statement is that the two summaries currently fail an obvious count reconciliation. Publish a waterfall:

`gross trading PnL`

`- entry commissions`

`- exit commissions`

`+/- funding`

`- slippage versus decision benchmark`

`= net realized PnL`.

Repeat by strategy and by position. The sum must equal the account income and balance change after excluding deposits, transfers, and orphan marks.

**Decision-ready insight:** Until the accounting waterfall closes, neither live losses nor the +6.70 USDT can be used as a precise validation statistic. The directional warning remains, but strategy promotion must wait for reconciliation.

## 16. Minimal Ledger to Reconstruct From Git and CSV History

The reconstruction must preserve failures and decision chronology. A final winners table is inadequate because it omits the alternatives that made the winner look exceptional. White defines data snooping as reusing the same data for inference or model selection, which creates the possibility that satisfactory results arose by chance [4].

### 16.1 Trial metadata table

Create one row per actually evaluated configuration or terminal guided search with:

- Stable `trial_id` and parent `trial_id`.
- Strategy family and human-readable hypothesis.
- Author or agent, including Kiki.
- Git commit SHA, branch, dirty-state flag, and code hash.
- Data-source identifier, 9,601-bar file hash, timezone, and missing-bar policy.
- Generation timestamp and decision timestamp.
- Full parameter JSON, including indicator periods, thresholds, exits, stops, side restrictions, position sizing, cooldowns, and collision rules.
- Train/test fold definition and exact fold boundaries.
- Execution convention: same-close, next-open, intrabar, maker, taker, or mixed.
- Fee, slippage, spread, funding, and latency assumptions.
- Objective optimized and all secondary metrics viewed by the selector.
- Search batch, catalog row, grid coordinate, mutation generation, and guided-search path.
- Eligibility status: genuinely selectable, diagnostic only, duplicate, invalid artifact, or code failure.
- Rejection reason without deleting the result.

### 16.2 Performance tables

For each eligible trial, store:

- One hourly row for every common timestamp with net PnL, exposure, equity, and loss.
- One fold row with gross return, net return, counts, exposure, drawdown, and costs.
- One signal row for every raw signal, including suppressed signals.
- One order row for submitted, rejected, canceled, expired, and filled orders.
- One fill row for each partial fill.
- One closed-trade row with exact component PnL.

Time alignment is mandatory. PBO requires synchronous observations across columns [8], and SPA requires T rows for every model and benchmark [12]. A strategy that is flat should have zero PnL, not a missing row.

### 16.3 Reconstruction order

1. Parse git history for experiment scripts, configs, result paths, and PR comments.
2. Hash and index every result CSV before deduplication.
3. Extract parameter sets and map them to commits.
4. Recover failed runs and artifact positives as labeled trials.
5. Determine which catalog rows were merely source observations and which were scored candidates.
6. Group correlated grid variants into families without discarding columns.
7. Identify guided-search paths and terminal outcomes.
8. Recompute all valid trials under one audited next-open engine where source signals permit.
9. Produce the synchronized hourly matrix.
10. Freeze a ledger manifest and calculate DSR, SPA, PBO, and Reality Check.

If a historical path cannot be recomputed because code or data are missing, retain a tombstone row describing what is known. Do not silently reduce N. Run sensitivity bounds in which ambiguous trials are counted at the family level and at the configuration level.

**Decision-ready insight:** The minimal ledger is not a spreadsheet of four winners. It is an immutable map from every selection opportunity to code, data, parameters, time-aligned performance, and disposition.

## 17. Failure Scenarios and Counterexamples That Could Change the Votes

### 17.1 EVO-0002 favorable scenarios

EVO-0002 could deserve promotion if its fold differences are positive in at least seven of eight honest folds, its next-open paired mean clears zero with a stable block-bootstrap bound, and its exit materially reduces drawdown. A small +0.16-point mean improvement might still be valuable if exposure, left-tail loss, or capital use falls enough. That would change the candidate's hypothesis from "higher return" to "better risk-adjusted exit," requiring a newly frozen endpoint.

Another favorable case is rounding. The reported +10.70 and +10.54 could hide a difference closer to +0.169 than +0.151, though not enough by itself to solve selection or trade-cost uncertainty. Exact full-precision outputs are therefore needed.

### 17.2 EVO-0002 adverse scenarios

The RSI crossing may be detected at the close and filled at that same close, creating a timing advantage that vanishes next-open. The 89.74% incremental decay already supports this concern. Additional trades may also cluster in choppy periods, increasing commissions and adverse exits. A few strong folds could supply the entire +1.56 points while most paired differences are negative.

### 17.3 EVO-0003 favorable scenarios

The 37 raw marginal signals might be profitable in isolation but harmful only because the one-position state machine displaces stronger 2.0 entries. That would support a different architecture, such as separately budgeted subpositions, not the submitted threshold mutation. Alternatively, the marginal trades might reduce drawdown despite slightly lower total return. That would need a preregistered utility function and independent test.

### 17.4 EVO-0003 adverse scenarios

The marginal slice may consist of weak mean-reversion entries that trigger earlier in a continuing move. Post-only maker execution could selectively fill the most adverse subset. The exact same-close aggregate could conceal many small losses offset by changes elsewhere. Its next-open -0.96-point deficit may widen after actual slippage and funding.

### 17.5 Statistical failure scenarios

Fold returns may be nonnormal, regime-dependent, or dominated by fold 11. Trial correlations may be so high that raw Bonferroni is too conservative, but they cannot justify counting only four winners. A trial ledger may reveal fewer true searches than 14,408, which would improve DSR, or many more zoo trials, which would worsen it. Either outcome should be accepted rather than reverse-engineered toward a pass.

SPA can also be gamed by defining a narrow family after seeing which competitors are weak. The candidate set must follow the actual selection process. PBO can look favorable if failed configurations are omitted. DSR can look favorable if effective N or cross-trial Sharpe variance is understated. Each method depends on honest experiment accounting.

### 17.6 Operational failure scenarios

The demo loop may use maker entries but taker or stop exits, invalidating a blanket 0.04% fee assumption. Orders may miss favorable moves and fill reversals, consistent with empirical maker-order findings [13]. Registry exits may not correspond to exchange closes. Orphan positions may share capital or position state with registry strategies. Any of these can dominate a one-point backtest difference.

**Decision-ready insight:** There are plausible paths for EVO-0002 to return as a risk-control mutation and for EVO-0003's raw signal to inform a different architecture. None supports merging the submitted candidates now.

## 18. Governance Protocol for the Next Review

The next review should be a frozen, sequential gate rather than another open-ended search.

### Gate 0: Reproducibility

Pass only if the data hash, code SHA, dependency lock, exact configs, fold boundaries, and metric definitions reproduce every supplied aggregate. Define `tw` explicitly. Reconcile the baseline's 11 fold percentages with the full-window score.

### Gate 1: Timing integrity

The primary execution must be next-open or a verified intrabar model using only information available before order submission. Same-close remains a diagnostic. Wr14's **+5.26% to -14.64%** flip demonstrates the value of this gate.

### Gate 2: Parent stability

Report candle3 and zscore parent fold distributions, signs, t statistics, drawdowns, and hourly bootstrap intervals. Do not require that every parent pass registry DSR before learning from mutations, but label uncertified parents honestly.

### Gate 3: Mutation pairing

For EVO-0002, provide eight or eleven exact paired differences. For EVO-0003, provide causal marginal classification and aligned hourly difference. No aggregate-only superiority claims pass.

### Gate 4: Economic significance

Use net PnL after 0.10% round-trip fees, observed slippage, and funding as the conservative case. Require lower confidence bound above zero and no unacceptable drawdown increase. Report actual-maker costs as a secondary execution scenario.

### Gate 5: Dependence robustness

Use stationary-bootstrap block-length sensitivity. The method's random-length blocks are designed to preserve weak dependence [4]. Failure at one central plausible length is a fail; do not average p-values across lengths.

### Gate 6: Search adjustment

Run family SPA with the parent benchmark and all mutations or dose settings. Run registry DSR and PBO only after reconstructing the larger search ledger. DSR >= 0.95 and SPA consistent p <= 0.05 are mandatory for a statistical certification label.

### Gate 7: Live shadow

Before capital, run candidates in shadow using the same live signal, order, and accounting stack. Require complete order-to-income reconciliation and no orphan state. Compare decision price, submitted price, fill price, and exit price to isolate delay, spread, and selection.

### Gate 8: Promotion

Promotion requires all prior gates and an untouched confirmation period. A research-branch merge that adds instrumentation is different from merging a strategy into the registry. Instrumentation can merge immediately; strategy behavior cannot.

Stopping rules are essential. For EVO-0003, permit the frozen seven-point grid once. If it fails, close the family. For EVO-0002, permit one aligned rerun and one untouched confirmation. Repeatedly modifying exits after each failure creates a new guided search and increases trial burden.

**Decision-ready insight:** The protocol turns missing evidence into finite work. It prevents HOLD from becoming indefinite optionality and prevents REJECT from erasing an informative failed trial.

## 19. Synthesis: Candidate, Statistical, Search, and Execution Evidence

| Dimension | Candle3 baseline | EVO-0002 | Zscore 2.0 baseline | EVO-0003 |
|---|---|---|---|---|
| Mechanism | Three-candle entry logic | Candle3 entries plus RSI(7)-cross-50 exit | Z-score threshold 2.0 | Threshold relaxed to 1.5 |
| Honest same-close | **+12.70% / 438** | **+14.26% / 583** | **+11.40% / 93** | **+11.40% / 130** |
| Next-open | **+10.54% / 438** | **+10.70% / 583** | **+11.07% / 93** | **+10.11% / 130** |
| Increment over parent | Reference | **+1.56 pp same; +0.16 pp open** | Reference | **0.00 pp same; -0.96 pp open** |
| Added trades | Reference | **+145 / +33.105%** | Reference | **+37 / +39.785%** |
| Per-fold mutation vector | Baseline available | **Missing** | Baseline aggregate available | **Missing marginal path** |
| Timing robustness | Positive after delay | Increment nearly disappears | Most stable base timing gap | Worse than parent after delay |
| Search adjustment | Not computable | Not computable | Not computable | Not computable |
| Live context | **-0.498%/trade** base loop | Not independently established | **-0.759%/trade** base loop | Not independently established |
| Vote | Research parent only | **HOLD** | Research parent only | **REJECT** |

The first non-obvious tension is that positive total performance and positive incremental performance point in different directions. EVO-0002 remains +10.70% next-open, but the parent is already +10.54%. The mutation question concerns +0.16 point, not +10.70%. EVO-0003 remains +10.11%, but it is 0.96 point worse than the parent. Reporting only candidate totals would reverse the correct governance interpretation.

The second tension is between fold-mean significance and search significance. Candle3's 11-fold t = 2.359 passes a conventional isolated test, while the sign test is only one-sided significant and the first-eight sign test fails. The 14,408 visible search opportunities make the isolated t insufficient. Multiple-testing research explains why ordinary per-test significance does not control the probability of at least one false discovery [11].

The third tension is between conservative modeled fees and poor live results. The backtest's 0.10% taker round trip is more expensive than a theoretical 0.04% two-maker-leg round trip, yet the live book loses around 0.43% per trade by its stated mean. That makes "fees were underestimated" an incomplete explanation. Maker fill selection, timing, state, and accounting are more plausible priorities. Empirical research documents the fill-probability versus post-fill-return trade-off [13].

The fourth tension is between broad search accounting and effective independent trials. The raw visible count of 14,408 should not be inserted mechanically into DSR because neighboring tests are correlated. But dependence does not justify using N=4. The correct solution is to reconstruct all returns and estimate a transparent effective N range [6].

The fifth tension is between learning and promotion. EVO-0003's 37 trades are worth studying because they can reveal where weaker z-score entries fail. That scientific value does not make the submitted strategy mergeable. Retaining a failed trial strengthens future selection correction and can improve design without exposing capital.

Across mechanism, scope, trade-offs, evidence, and time horizon, EVO-0002 is the closer call. Its mechanism changes exits, so it might improve risk even when mean increment is thin. EVO-0003 simply relaxes entry selectivity and already loses under next-open comparison. EVO-0002 therefore earns HOLD; EVO-0003 earns REJECT.

**Decision-ready insight:** The holistic result is not "all backtests are invalid." It is that candle3 and zscore remain research parents, the submitted mutations do not meet incremental proof, the trial registry lacks selection certification, and the live stack is not ready for deployment.

## 20. Final VERDICT

### EVO-0002: HOLD - NO MERGE

**Personal vote: HOLD. Confidence: 95%.**

**Single most decisive reason:** The mutation's advantage over candle3 collapses from **+1.56 percentage points same-close** to **+0.16 point next-open**, so **89.74% of the claimed incremental edge disappears**, and no fold-level mutation vector exists to test whether even the remaining increment is consistent.

| Gate | Result | Call |
|---|---|---|
| Positive total next-open | +10.70% | PASS as a descriptive total |
| Improvement over parent next-open | +0.16 pp | WEAK PASS in sign only |
| Paired sign test | Mutation fold vector absent | FAIL / not computable |
| Paired t-test | Mutation fold vector absent | FAIL / not computable |
| Bootstrap differential | Hourly loss paths absent | FAIL / not computable |
| DSR >= 0.95 | Trial moments and effective N absent | FAIL / not computable |
| SPA p <= 0.05 | Loss matrix absent | FAIL / not computable |
| Live readiness | Common loop negative and unreconciled | FAIL |
| Final | Evidence incomplete | **HOLD** |

To return: provide exact parent and mutation returns for the same eight folds, generate untouched folds 9-11 only if uncontaminated, pass next-open paired sign and t checks, pass stationary-bootstrap lower bound above zero, and demonstrate either a material return increment or a preregistered risk reduction. Do not market +14.26% as mutation alpha; the current executable incremental estimate is +0.16 point.

### EVO-0003: REJECT - NO MERGE

**Personal vote: REJECT. Confidence: 97%.**

**Single most decisive reason:** The 1.5 threshold adds **37 trades / 39.78% more activity** yet changes the same-close score by **0.00 point** and reduces next-open performance by **0.96 point** versus threshold 2.0.

| Gate | Result | Call |
|---|---|---|
| Positive total next-open | +10.11% | PASS as a descriptive total |
| Improvement over parent same-close | 0.00 pp | FAIL |
| Improvement over parent next-open | -0.96 pp | FAIL |
| Marginal-trade expectancy | Raw trade path absent | Not computable; burden on candidate |
| Dose plateau | Only 1.5, 2.0, 2.5 | FAIL |
| DSR >= 0.95 | Inputs absent | FAIL / not computable |
| SPA p <= 0.05 | Matrix absent | FAIL / not computable |
| Live context | Zscore base is worst at -0.759%/trade | FAIL for deployment |
| Final | No observed incremental edge | **REJECT** |

Retain EVO-0003 and EVO-0004 in the failed-trial ledger. A future strategy may revisit the raw `1.5 <= abs(z) < 2.0` signal only as a new, preregistered hypothesis after the seven-point grid and causal state analysis. That would be a new candidate, not retroactive validation of EVO-0003.

### Registry and Deployment Calls

- **Candle3 baseline significance:** PASS at ordinary unadjusted one-sample t, PASS only one-sided on the 11-fold sign test, FAIL the two-sided sign test, and **NOT CERTIFIED after search**. Confidence: 95%.
- **DSR >= 0.95:** **NOT COMPUTABLE** for the registry or mutations. Confidence: 99%.
- **SPA p <= 0.05:** **NOT COMPUTABLE** from aggregates. Confidence: 99%.
- **Current three-point dose plateau:** **FAIL**. Confidence: 98%.
- **Production deployment:** **NO-GO** until live order, position, commission, funding, and realized-PnL reconciliation closes and forward expectancy is nonnegative. Confidence: 99%.
- **Instrumentation and ledger work:** **GO NOW**. This is the only merge-ready scope.

## References

1. *The Stationary Bootstrap | JSTOR*. https://www.jstor.org/stable/2290993
2. *The Stationary Bootstrap: Journal of the American Statistical Association: Vol 89, No 428*. https://www.tandfonline.com/doi/abs/10.1080/01621459.1994.10476870
3. *A Test for Superior Predictive Ability: Journal of Business & Economic Statistics: Vol 23, No 4*. http://tandfonline.com/doi/abs/10.1198/073500105000000063
4. *270econ.p*. https://users.ssc.wisc.edu/~behansen/718/White2000.pdf
5. [
T TEST
](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/t_test.htm)
6. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
7. [
Sign Test
](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm)
8. *THE PROBABILITY OF BACKTEST OVERFITTING*. http://davidhbailey.com/dhbpapers/backtest-prob.pdf
9. *Client Challenge*. https://www.jstor.org/stable/pdf/4480405.pdf
10. *The Statistics of Sharpe Ratios: Financial Analysts Journal: Vol 58, No 4*. https://www.tandfonline.com/doi/abs/10.2469/faj.v58.n4.2453
11. *. . . and the Cross-Section of Expected Returns*. https://www.nber.org/system/files/working_papers/w20592/w20592.pdf
12. *arch.bootstrap.SPA - arch v8.0.1 (+45)*. https://bashtage.github.io/arch/devel/multiple-comparison/generated/arch.bootstrap.SPA.html
13. *http://arxiv.org/html/2502.18625v2*. http://arxiv.org/html/2502.18625v2
14. *http://binance.com/en/support/faq/detail/360033544231*. http://binance.com/en/support/faq/detail/360033544231
15. *http://moallemi.com/ciamac/papers/queue-value-2016.pdf*. http://moallemi.com/ciamac/papers/queue-value-2016.pdf
