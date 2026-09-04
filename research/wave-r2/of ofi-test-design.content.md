# Definitive OFI Gate for the CRVUSDT Tape

## Executive Summary

The immediate decision is not a simple GO. It is a split decision:

- **Current CRVUSDT-only confirmatory run: NO-GO, 95% confidence.** With about 600 hourly bars and only 50-80 `ALL_DOWN` observations, the interaction contains roughly 45.8-69.3 IID-equivalent information units before any adjustment for serial dependence. Under a conventional two-sided 5% test and 80% power, that can reliably detect only an interaction partial `R^2` of about **16.3% to 11.0%**, not the proposed **1%-2%** incremental OOS effect. The single-symbol tape can support pipeline validation and exploratory effect estimation, but it cannot support a definitive small-edge claim.

- **Data-quality and reusable feature build: GO, 95% confidence.** Quarantine all **3,734 `p=0` rows**, distinguish duplicate phantom rows from missing unique trade IDs, rebuild and sequence-check the 100 ms L2 book, and produce blinded feature files. Do not run the interaction regression until the 23-night aggregation failure is repaired and its coverage report passes. A kline snapshot can validate hourly coverage, but it cannot recreate missing order-book states or event ordering. CKS OFI is explicitly built from changes in best-bid and best-ask prices and queues, so an hourly OHLC substitute is not equivalent [36].

- **Pre-registered pooled test: CONDITIONAL GO, 85% confidence.** Proceed only if a design-only simulation, run without observed OFI outcomes, demonstrates at least 80% power for the frozen **+1.5 percentage-point incremental OOS `R^2`** hurdle. At a 10% `ALL_DOWN` rate, the conservative analytic calculation requires about **521 effective interaction observations**, or approximately **5,789 hourly symbol-bars and 579 events** before dependence penalties. A 7-day burn-in and rolling-origin OOS evaluation increase the required raw panel. A practical starting target is **15-22 pre-selected symbol equivalents**, not a post-result collection of whichever symbols happen to work.

- **Primary feature: Level-1 L2 OFI, not trade-only imbalance.** CKS defines OFI from best-bid and best-ask price and queue changes, thereby incorporating trades, new limit orders, and cancellations [36]. Trade tape alone observes aggressive executions but not displayed liquidity additions and cancellations. Call the trade-derived measure `TFI`, not `OFI`, and treat it as a pre-specified secondary comparator.

- **The 65% CKS result is not a forecast prior.** CKS regresses 10-second mid-price changes on OFI measured over the same 10-second interval [36]. Its average `R^2` is **65%**, versus **32%** for trade imbalance, but that is contemporaneous explanatory power [36]. CKS also notes a possible tautological component because OFI includes price-changing events [36]. The correct question for this project is whether a feature known at time `T` improves a genuinely future, rolling-origin forecast after `T`.

- **Use OFI as a conditioner, not a standalone alpha claim.** Queue imbalance has documented one-tick-ahead information, but that evidence is about the direction of the next mid-price change, not an hour-long return. In Gould and Bonart, the target is the next mid-price direction, the data are sampled between price changes, and reported OOS AUC is about **0.70-0.80** for large-tick stocks and **0.60-0.65** for small-tick stocks [33]. Deep OFI research reports an effective stock-specific forecast horizon of about **two average price changes** [6]. That supports a very recent event-time feature interacting with `ALL_DOWN`; it does not support aggregating OFI over an arbitrary hour and calling it predictive.

- **Execution timing already identified one false edge.** In the supplied lab record, `wr14` changes from **+5.26% / 381 trades** at same-close to **-14.64% / 381 trades** at next-open, a **-19.90 percentage-point** change. By contrast, `candle3`, `rsi_fade`, and `zscore` remain positive at next-open. This is exactly why the interaction target must begin after the signal is observable. Bar engines generally fill ordinary market orders at the next bar open unless a special trade-on-close mode is selected [116]; using the current close changes the information and execution contract [116].

- **EVO-0002 and EVO-0003 do not pass an execution-honest promotion gate.** EVO-0002 improves same-close performance by **+1.56 points**, from **+12.70% / 438** to **+14.26% / 583**, but its next-open advantage is only **+0.16 points**, from **+10.54%** to **+10.70%**. Thus only `0.16 / 1.56 = 10.26%` of the apparent uplift survives, while **89.74%** disappears. EVO-0003 adds **37 trades** at threshold 1.5, produces no same-close improvement over threshold 2.0, and is **0.96 points worse** at next-open. Both are NO-GO for promotion.

- **The paper loop overrides reassuring backtest narratives.** The supplied registry book has **110 exits** averaging **-0.43% per trade** over about 3.5 weeks. The modeled taker cost is **0.10% round trip**, while two VIP0 maker fills cost **0.04%**, a nominal **0.06-point fee advantage**. Even adding back two maker fees gives an approximate pre-fee mean of `-0.43% + 0.04% = -0.39%`, so fees alone cannot explain the negative paper result. Passive execution also faces a documented negative relationship between fill likelihood and post-fill return [115]. The six orphan positions at **+24% to +55% unrealized** are not registry observations and must remain excluded.

- **Freeze one primary specification.** The primary confirmatory feature is the causal, depth-scaled Level-1 CKS OFI over the final two valid BBO price-change intervals, standardized using the 60 immediately preceding non-overlapping two-change blocks. The primary unrestricted model adds only `ALL_DOWN x zOFI60` to a restricted model containing the hierarchy-respecting main effects. Trade TFI, deeper-book OFI, 20/120-block normalizers, OI, funding, and taker snapshots are secondary or exploratory. They cannot rescue a failed primary result.

- **Exact success gate.** A result passes only if all of the following hold: `(1)` one-sided Clark-West `p < 0.05`; `(2)` incremental rolling-origin OOS `R^2 >= +0.015`; `(3)` `ALL_DOWN` hit-rate point uplift for the frozen `zOFI60 > 0` gate is at least **+2.5 percentage points**; `(4)` the interaction sign is positive; `(5)` the CRVUSDT transfer estimate is nonnegative; and `(6)` conservative next-open, 0.10%-round-trip costed expectancy is positive. Clark-West is appropriate because the restricted model is nested inside the model containing the interaction [29]. Failure of any item is a NO-GO.

**Decision-ready insight:** Spend modest compute on repair, QA, feature generation, and design simulation. Do not spend the full compute budget to proclaim a CRV-specific edge from the present 26-day sample. Spend that budget only on a frozen pooled design that first clears the power gate.

## Evidence Scope and Citation Boundary

The numerical lab results in this report are quoted exactly from the execution-verified facts supplied in the prompt. They are proprietary observations and therefore have no public URL that can independently verify them. I do not attach an unrelated public citation to pretend otherwise. Inline citations bind the external methodological claims, execution semantics, and literature comparisons; the lab tables are explicitly marked as supplied evidence.

That distinction matters. The lab record can establish what the current code reported. It cannot by itself establish that the code implemented the intended estimand, that all trials are in the ledger, or that the result survives a different execution clock. Public backtesting documentation confirms that bar data lack the within-bar sequence of prices and that a bar engine simulates a plausible path rather than reconstructing actual trades [117]. It also confirms that ordinary market orders are generally filled at the next open, while trade-on-close changes that convention [116]. Those sources support the audit interpretation, not the private return numbers.

The research literature is also mixed rather than uniformly pro-OFI or pro-technical trading. Some cryptocurrency studies report technical-rule profitability, while others find no Bitcoin OOS predictability and negative OOS risk-adjusted metrics [107]. A newer study similarly reports no Bitcoin OOS outperformance after its full selection process [118]. This report therefore uses the literature to design a falsifiable test, not to declare that the answer must be positive.

## 1. The Lab Record Changes the Prior Before OFI Is Tested

### 1.1 Same-close versus next-open is the dominant existing experiment

| Strategy | Honest folds | Same-close result | Next-open result | Exact timing change | Trade count | Gate now |
|---|---:|---:|---:|---:|---:|---|
| `wr14` | 1-8 | **+5.26%** | **-14.64%** | **-19.90 pp** | **381 / 381** | **FAIL** |
| `candle3` | 1-8 | **+12.70%** | **+10.54%** | **-2.16 pp** | **438 / 438** | Survives timing test; research-only |
| `rsi_fade` | 1-8 | **+10.58%** | **+9.02%** | **-1.56 pp** | **382 / 382** | Survives timing test; research-only |
| `zscore` | 1-8 | **+11.40%** | **+11.07%** | **-0.33 pp** | **93 / 93** | Best timing stability; research-only |

*Source for numbers: supplied execution-verified lab facts. The execution interpretation is anchored by next-open market-order semantics [116] and the warning that current-bar close execution is a special mode [116].*

The subtraction for `wr14` is:

```text
next-open minus same-close
= -14.64% - (+5.26%)
= -19.90 percentage points
```

Trade count remains **381**, so the change is not caused by fewer entries. It is caused by the price assigned to those entries or exits. That isolates a timing sensitivity: the strategy's edge is concentrated in a price that is not safely available after the bar-generated decision. In a bar simulator, an order submitted from an `on_bar` callback arrives only after that bar's synthetic OHLC path has been processed [117]. A strategy may use a completed bar without lookahead, but the next bar open can be processed before the callback for that next bar [117]. The proposed OFI test must not repeat this mistake by letting the end of the target interval leak into the feature.

The three survivors are materially different. Their next-open reductions are **2.16**, **1.56**, and **0.33 points**, not 19.90 points. This is evidence of timing robustness relative to `wr14`, but it is not production validation. It says only that changing one execution assumption did not reverse their aggregate folds 1-8 result. It does not answer selection bias, dependence, live fills, or whether the last three favorable folds dominate the full-window headline.

### 1.2 Full-window results hide sharp fold concentration

| Strategy | Full 11-fold trade-weighted result | Folds 1-8 honest result available? | Important qualification |
|---|---:|---:|---|
| `candle3` | **+14.91%** | **+12.70% same-close; +10.54% next-open** | Later folds improve headline |
| `wr14` | **+12.14%** | **+5.26% same-close; -14.64% next-open** | Full-window headline coexists with execution flip |
| `rsi_fade` | **+10.90%** | **+10.58% same-close; +9.02% next-open** | Positive but paper-negative |
| `zscore` | **+10.54%** | **+11.40% same-close; +11.07% next-open** | Fewest trades, only 93 in folds 1-8 |

*Source for numbers: supplied execution-verified lab facts. Holding out data is useful, but a simple holdout does not account for how many configurations were tried before selection [30].*

For `wr14`, the fold nets are:

```text
-6.6, -22.8, +20.3, +5.6, +34.4, -9.6,
-15.1, +11.3, +13.8, +43.5, +51.8 percent
```

The first eight sum to **17.5 points**, giving an unweighted mean of:

```text
17.5 / 8 = +2.1875% per fold
```

The final three sum to:

```text
13.8 + 43.5 + 51.8 = 109.1 points
109.1 / 3 = +36.3667% per fold
```

Across all 11 folds:

```text
sum = 126.6 points
mean = 126.6 / 11 = +11.5091%
sample SD = 24.3864 points
SE = 24.3864 / sqrt(11) = 7.3528 points
t = 11.5091 / 7.3528 = 1.5653
```

Using a naive `t(10)` interval with critical value about 2.228:

```text
95% CI = 11.5091 +/- 2.228 x 7.3528
       = 11.5091 +/- 16.3820
       = [-4.87%, +27.89%]
```

This fold-level t calculation is descriptive, not a valid post-selection significance test. It treats 11 fold returns as if the strategy had not been selected from a large search and as if the fold returns were suitably independent and identically distributed. DSR and SPA exist precisely because those assumptions fail after model search [21][27]. Still, the arithmetic shows why the **+12.14%** full-window trade-weighted figure should not dominate judgment: three late folds contain most of the unweighted fold sum.

For `candle3`, the 11 fold nets sum to **147.33 points**:

```text
mean = 147.33 / 11 = +13.3936%
sample SD = 18.8296 points
SE = 18.8296 / sqrt(11) = 5.6773 points
t = 13.3936 / 5.6773 = 2.3591
naive 95% CI = 13.3936 +/- 2.228 x 5.6773
             = [+0.74%, +26.04%]
```

The first eight folds have:

```text
sum = 91.47 points
mean = 91.47 / 8 = +11.4338%
sample SD = 17.4460
SE = 17.4460 / sqrt(8) = 6.1681
t = 11.4338 / 6.1681 = 1.8537
naive 95% CI with t(7) about 2.365
= 11.4338 +/- 14.588
= [-3.15%, +26.02%]
```

The apparent all-11-fold significance is therefore not stable to using only the first eight folds, even before a search correction. A sign check tells the same story more cautiously. `candle3` is positive in **9 of 11** folds; under a fair-sign null, the exact one-sided probability of 9 or more positives is:

```text
[C(11,9) + C(11,10) + C(11,11)] / 2^11
= (55 + 11 + 1) / 2048
= 67 / 2048
= 0.0327
```

The corresponding two-sided value is about **0.0654**, before correcting for selection. `wr14` is positive in **7 of 11** folds, for which the one-sided sign probability is:

```text
[C(11,7)+C(11,8)+C(11,9)+C(11,10)+C(11,11)] / 2048
= (330+165+55+11+1) / 2048
= 562 / 2048
= 0.2744
```

These calculations do not rehabilitate or reject a strategy by themselves. They expose concentration and uncertainty that aggregate trade-weighted numbers hide.

### 1.3 Mutation arithmetic: EVO-0002's apparent gain is mostly a timing artifact

| Candidate | Same-close | Next-open | Baseline comparison | Added trades | Decision |
|---|---:|---:|---:|---:|---|
| Baseline `candle3` | **+12.70% / 438** | **+10.54% / 438** | Reference | - | Research-only |
| EVO-0002 | **+14.26% / 583** | **+10.70% / 583** | Same-close **+1.56 pp**; next-open **+0.16 pp** | **+145** | **REJECT promotion** |
| Baseline zscore 2.0 | **+11.40% / 93** | **+11.07% / 93** | Reference | - | Research-only |
| EVO-0003 zscore 1.5 | **+11.40% / 130** | **+10.11% / 130** | Same-close **0.00 pp**; next-open **-0.96 pp** | **+37** | **REJECT** |
| zscore 2.5 | **+6.63% / 65** | Not supplied | Versus 2.0: **-4.77 pp** | **-28** | No dose evidence |
| EVO-0004 long-only | **-2.06% honest window** | Not submitted | Failed author gate | Not supplied | **REJECT remains final** |

*Source for numbers: supplied execution-verified lab facts. Testing many alternatives and then presenting only the winner creates the selection problem addressed by PBO and DSR [30][27].*

EVO-0002's calculations are:

```text
same-close uplift = 14.26 - 12.70 = +1.56 pp
next-open uplift  = 10.70 - 10.54 = +0.16 pp
retained fraction = 0.16 / 1.56 = 0.102564 = 10.26%
evaporated fraction = 1 - 0.102564 = 89.74%
trade increase = 583 - 438 = 145
relative trade increase = 145 / 438 = 33.11%
```

A naive division gives:

```text
same-close headline gain per added trade
= 1.56 pp / 145
= 0.01076 percentage points per added trade

next-open headline gain per added trade
= 0.16 pp / 145
= 0.00110 percentage points per added trade
```

Neither quotient is marginal-trade expectancy. Expectancy requires each added trade's return, capital allocation, overlap, compounding convention, and the counterfactual baseline path. If `tw` is a compounded test-window metric, returns are not additive. Even if it is an arithmetic trade-weighted mean, the counts and aggregate percentages are insufficient unless the exact weighting rule is known. The required marginal calculation is:

```text
For each added trade i:
net_i = exit_value_i / entry_value_i - 1 - fees_i - slippage_i

Marginal expectancy = sum(weight_i x net_i) / sum(weight_i)
```

It must be evaluated on the **145 trades present in EVO-0002 and absent from baseline**, not inferred from two portfolio summaries. The honest conclusion is therefore stronger than a weak positive: the supplied aggregate data cannot establish that the added trades have positive expectancy, and the next-open portfolio improvement is only **0.16 points**.

EVO-0003 is more clearly negative. Lowering the threshold from 2.0 to 1.5 adds:

```text
130 - 93 = 37 trades
37 / 93 = 39.78% more trades
```

Same-close result remains exactly **+11.40%**, while next-open result falls from **+11.07%** to **+10.11%**:

```text
10.11 - 11.07 = -0.96 pp
```

Raising the threshold from 2.0 to 2.5 removes **28 trades**, a **30.11%** reduction, and lowers same-close performance by **4.77 points**. The three-point dose grid is neither monotone nor a smooth optimum: 1.5 and 2.0 tie on one metric, 1.5 is worse on next-open, and 2.5 is worse on same-close. Selecting 1.5 because it creates more trades would reward activity rather than evidence.

### 1.4 Paper trading is a contradictory case study, not a minor caveat

| Paper item | Exact supplied observation | Audit implication |
|---|---:|---|
| Registry exits | **110** | Enough to expose a sign conflict, not enough alone to estimate tails |
| `candle3` mean | **-0.498%/trade** | Backtest survivor is paper-negative |
| `wr14` mean | **-0.485%/trade** | Consistent with next-open failure |
| `zscore` mean | **-0.759%/trade** | Worst paper result despite stable backtest timing |
| `rsi_fade` mean | **-0.183%/trade** | Least negative, still below zero |
| Stated weighted mean | **-0.43%/trade** | Production gate fails |
| Orphan positions | **6 open at +24% to +55% unrealized** | Exclude from registry estimate |
| Income census | **24 commissions, 1 funding event, 2 realized-PnL rows, +6.70 USDT demo** | Ledger reconciliation required |

*Source for numbers: supplied paper-loop facts. Post-only fills are not costless observations; empirical microstructure work documents a negative relationship between maker fill probability and post-fill return [115].*

The unweighted mean of the four displayed strategy means is:

```text
(-0.498 - 0.485 - 0.759 - 0.183) / 4
= -1.925 / 4
= -0.48125% per strategy-mean
```

That differs from the stated overall **-0.43% per trade**, which is entirely possible if strategies have different exit counts or if the overall statistic uses different weights. The discrepancy is not an accusation of error. It is a requirement to export the denominator and per-strategy counts before using the overall mean.

Fee arithmetic cannot close the gap:

```text
modeled taker round trip = 0.05% + 0.05% = 0.10%
VIP0 maker round trip    = 0.02% + 0.02% = 0.04%
nominal maker advantage  = 0.10% - 0.04% = 0.06 pp
approximate pre-fee mean = -0.43% + 0.04% = -0.39%
```

Commission is normally charged at entry and exit [116]. Even under the favorable assumption that every registry trade receives maker treatment on both sides, the negative mean is far larger than the round-trip maker fee. Queue position, missed fills, adverse selection, state-machine divergence, and exit timing remain plausible mechanisms. A recent maker study reports that higher fill likelihood is negatively correlated with post-fill return [115]. Therefore the fact that the loop is post-only does not make the result automatically better than a taker backtest.

The **six orphan positions** cannot offset the registry loss. They are from a stop-variant book, remain unrealized, and are explicitly not registry entries. Adding them would mix strategies, count open winners without closing losers, and create survivorship bias. Keep them in a separate incident report.

The income census also needs reconciliation. **110 registry exits** do not map transparently to **24 commission records** and **2 realized-PnL records**. Possible explanations include endpoint pagination, aggregation, partial fills, demo-account reporting conventions, or registry events that are not exchange exits. No explanation should be selected without an order-ID join. Until every registry exit joins to order, fill, commission, funding, and realized-PnL records, the paper loop is a monitoring signal, not a clean return sample.

### 1.5 The trial ledger makes naive t-statistics non-decisive

The known search units sum to:

```text
11,312 indicator-catalog rows
+ 2,874 monster-hunt cells
+   222 screen cells
= 14,408 known inspected units
```

The monster hunt produced **0 monsters** and **74 artifact positives that were killed**. The per-strategy zoo then tried many additional parameter combinations, but its exact count is unavailable. Therefore **14,408** is a lower bound on inspected units, not a defensible number of independent strategy trials.

The DSR adjusts a selected Sharpe ratio for non-normality and the expected maximum across trials [27]. In the notation of the source:

```text
DSR = Phi(
  (SR_hat - SR_0) /
  sqrt([1 - skew x SR_hat + ((kurtosis - 1)/4) x SR_hat^2] / (T - 1))
)
```

`SR_0` depends on the variance of Sharpe ratios across trials and the effective number of independent trials [27]. A valid project DSR therefore requires:

| DSR input | Available? | Reason |
|---|---|---|
| Selected strategy Sharpe `SR_hat` | **No** | Only aggregate returns/trade counts supplied |
| Return sample length `T` | Ambiguous | 9,601 bars exist, but exact DSR return frequency is not frozen |
| Skewness | **No** | Trade or bar return path not supplied |
| Kurtosis | **No** | Return path not supplied |
| Variance of trial Sharpes | **No** | Full trial performance vector absent |
| Independent-trial count `N_eff` | **No** | 14,408 search units are dependent and not all return series |

The DSR source explicitly distinguishes raw dependent trials from an implied number of independent trials and discusses estimating non-redundant sources [27]. Substituting `N=4` because four registry strategies survived would be severe undercounting. Substituting `N=14,408` as if every cell were an independent strategy would also be wrong. The correct verdict is **DSR not computable from supplied aggregates**.

PBO has the same ledger requirement. CSCV forms a matrix whose columns are all tried configurations, repeatedly selects the in-sample winner, and records its relative OOS rank [30]. `PBO` is the fraction of selected winners whose OOS logit rank is below zero [30]. Without the full matrix, PBO cannot be reconstructed from the four survivors.

**Decision-ready insight:** The existing record lowers, rather than raises, the prior for another small feature. Execution timing killed `wr14`, mutation gains collapsed at next-open, and all four paper strategies are negative. The OFI test must therefore clear a higher evidentiary bar than an ordinary exploratory feature screen.

## 2. What the OFI Literature Does and Does Not License

### 2.1 CKS is a contemporaneous price-impact case study

CKS studies 50 US stocks and defines event-level OFI from changes at the best bid and ask [36]. For event `n`:

```text
e_n = I(Pb_n >= Pb_n-1) qb_n
    - I(Pb_n <= Pb_n-1) qb_n-1
    - I(Pa_n <= Pa_n-1) qa_n
    + I(Pa_n >= Pa_n-1) qa_n-1
```

The interval OFI is:

```text
OFI_k = sum of e_n for events in interval k
```

A bid-size decrease is negative whether caused by a sell market order or a cancellation; ask-side changes receive the reversed sign [36]. This is why L2 OFI is richer than signed trades. It measures changes in displayed supply and demand, not merely executed demand.

CKS then estimates:

```text
Delta midprice_k = alpha + beta x OFI_k + error_k
```

Both terms are measured over the same short interval [36]. The empirical grid uses 10-second price changes and contemporaneous OFI, with regressions estimated within half-hour subsamples [36]. The average reported `R^2` is **65%**, individual results range roughly **35%-79%**, and trade imbalance alone averages **32%** [36]. The impact coefficient is inversely related to depth, with the depth exponent near one [36].

That is useful for construction and normalization. It is not proof that `OFI_T` forecasts `return_(T,T+1h)`. The source describes instantaneous impact, and it explicitly notes that including price-changing events can create a tautological component [36]. Removing those events lowers `R^2`, even though substantial contemporaneous fit remains [36]. The project's Wave-r1 conclusion is therefore correct: **65% is contemporaneous, not forecast `R^2`.**

### 2.2 Gould-Bonart is genuinely predictive but extremely short horizon

Gould and Bonart use LOBSTER event data for 10 Nasdaq stocks over 252 trading days in 2014 [33]. Their queue imbalance is:

```text
I(t) = [best_bid_size(t) - best_ask_size(t)]
       / [best_bid_size(t) + best_ask_size(t)]
```

Positive values mean a longer bid queue; negative values mean a longer ask queue [33]. The target is not a one-hour return. It is the direction of the **next mid-price movement** [33].

They report statistically significant imbalance coefficients for all 10 stocks. OOS AUC is about **0.70-0.80** for large-tick stocks and **0.60-0.65** for small-tick stocks, with probabilistic mean-squared-residual improvements of about **20%-30%** and **2%-6%**, respectively [33]. These are strong results for a one-tick problem.

There are limits. The train/test split is random rather than chronological [33]. The study evaluates one-step direction and leaves longer-horizon predictability unresolved [33]. It uses queue imbalance, not the exact CKS flow feature. It also concerns centralized equity LOBs, not CRVUSDT perpetuals. The transferable principle is event-time recency; the numeric AUC is not a prior for CRV.

### 2.3 Deep OFI supports the phrase "a few price events"

The Deep OFI study forecasts high-frequency returns for 115 Nasdaq stocks using stationary order-book-derived inputs [6]. Its reported effective, stock-specific forecast horizon is approximately **two average price changes** [6]. That result directly argues against a slowly aggregated hourly standalone OFI signal.

The appropriate adaptation is to sample a very recent event-time feature at the already defined hourly `ALL_DOWN` decision point. The hourly candle selects the context; the microstructure feature asks whether the final state transition confirms the proposed reversal. This is an interaction hypothesis:

```text
candle state says: "a three-down-bar setup exists"
recent OFI says:    "buy-side book flow is or is not confirming now"
```

It is not:

```text
"OFI accumulated over an hour predicts the next hour by itself."
```

### 2.4 Evidence comparison

| Evidence | Feature | Clock | Target | Validation | What transfers |
|---|---|---|---|---|---|
| CKS | Level-1 event OFI | 10-second intervals | Same-interval mid-price change | Contemporaneous regression | Formula, sign, depth scaling [36] |
| Gould-Bonart | Best-queue imbalance | Between price changes | Next mid-price direction | Random 80/20 split | Event-time recency, not one-hour magnitude [33] |
| Deep OFI | Stationary order-book features | High-frequency horizons | Future returns | Multi-horizon forecasting | Effective horizon about two average price changes [6] |
| This project | Recent L2 OFI x `ALL_DOWN` | Hourly decisions, event-time micro window | Next-hour future return | Rolling-origin OOS | Must be tested, not assumed |

The non-obvious tension is that the strongest published `R^2` is the least relevant number for forecasting, while the genuinely predictive evidence operates at the shortest horizon. This is why the primary CRV feature should cover the last two price-change intervals and why the target must start after feature formation.

**Decision-ready insight:** Use the literature to freeze construction and clock discipline. Do not borrow its effect sizes. The CRV effect must earn its own OOS improvement.

## 3. Exact Estimand: `ALL_DOWN x zOFI60`

### 3.1 Unit of observation and candle indicator

The primary unit is one symbol-hour. Let `T_t` be the close timestamp of completed hourly bar `t`. Define:

```text
A_t = 1 if all three completed bars t-2, t-1, and t are bearish
    = 1 if C_j < O_j for j in {t-2, t-1, t}
    = 0 otherwise
```

A doji with `C_j == O_j` is not down. Missing or non-final bars make `A_t` missing, not zero. The candle label comes only from the frozen, repaired hourly-bar pipeline and must byte-match the Aug 12 anchor wherever that snapshot has coverage.

If the project's existing `ALL_DOWN` implementation differs from this definition, replace the prose with the exact production predicate and freeze its code hash. Do not silently change the historical strategy definition to match this report.

### 3.2 Feature timestamp and latency guard

Set a fixed decision latency:

```text
L = 500 milliseconds
D_t = T_t + L
```

A market-data event is eligible only if:

```text
exchange_event_time <= T_t
and local_receive_time <= D_t
```

The first condition prevents post-close exchange events from entering the feature. The second makes the test implementable under a finite processing delay. The target begins at the first valid BBO observation at or after `D_t`. If local receive timestamps do not exist, the project cannot verify this latency contract; that is an automatic data-gate failure.

The 500 ms value is not optimized. It is fixed at five nominal 100 ms capture cycles and applies to every symbol and event. If production's measured pre-test p99 end-to-end delay exceeds 500 ms, replace `L` with the rounded-up p99 before freezing the registration. Once outcomes are opened, `L` cannot change.

### 3.3 Primary outcome

Let `M_s(t)` be the valid midquote for symbol `s`. Define the future one-hour response:

```text
y_s,t = 10,000 x ln[M_s(D_t + 1 hour) / M_s(D_t)]
```

This is in basis points. Both endpoints use the first valid synchronized BBO at or after the requested timestamp, subject to a maximum 1-second staleness rule. If either endpoint is missing or crosses a book-gap blackout, the observation is missing.

This fixed one-hour target has four benefits. First, it is entirely after the signal. Second, adjacent hourly targets do not overlap except at a shared boundary. Third, every bar receives a comparable outcome, allowing estimation of main effects and an interaction. Fourth, it avoids using a variable strategy exit that could make holding periods overlap and could entangle the feature test with exit logic.

The one-hour midquote target is a forecasting outcome, not a claim of executable profit. A separate economic replay applies bid/ask execution and the frozen **0.10% round-trip taker cost**. Transaction costs are essential because a strategy with nonpositive net returns is worthless to an investor [107].

### 3.4 Restricted and unrestricted models

The hierarchy-respecting restricted model is:

```text
y_s,t = alpha_s + H_t + b1 A_s,t + b2 Z_s,t + error_s,t
```

The unrestricted model is:

```text
y_s,t = alpha_s + H_t + b1 A_s,t + b2 Z_s,t
        + b3 (A_s,t x Z_s,t) + error_s,t
```

Where:

- `alpha_s` is a symbol intercept in a pooled panel.
- `H_t` is a frozen set of hour-of-week indicators known before prediction.
- `A` is `ALL_DOWN`.
- `Z` is primary `zOFI60`.
- `b3` is the interaction.

No lagged OI, funding, taker ratio, volatility, spread, or deeper-book variable enters the primary model. Adding controls after seeing the result can move the coefficient and create another garden of forking paths. Those variables receive a secondary robustness model specified in advance.

The directional hypothesis is:

```text
H0: the interaction does not improve future OOS prediction
H1: b3 > 0 and the unrestricted model has lower OOS squared error
```

A positive `b3` means recent buy-side OFI is more favorable during `ALL_DOWN` states than outside them. It does not prove that OFI causes the future return. Common news, liquidation cascades, latency differences, and omitted market state can drive both OFI and price. The estimand is predictive interaction value.

### 3.5 Deployment translation

The frozen operational gate is:

```text
Take the baseline ALL_DOWN long candidate only when zOFI60 > 0.
```

Zero is chosen before outcomes because it is the standardized neutral point. Do not search thresholds `-1, -0.5, 0, 0.5, 1` and report the winner. The ungated baseline includes every eligible `A=1` event. The gated hit rate is the fraction of `A=1, Z>0` events with `y>0`.

Because the gated sample is a subset of the baseline, ordinary independent-proportion standard errors are inappropriate. Use a day-blocked, symbol-clustered bootstrap for the difference, while retaining the point threshold described below. The stationary bootstrap was created to construct standard errors and confidence regions for weakly dependent observations [16].

**Decision-ready insight:** The test asks one narrow question: does a fully lagged, recent L2 OFI feature add future predictive value specifically in `ALL_DOWN` hours? It does not test all OFI ideas, all horizons, or all exits.

## 4. Exact Data Contract and Feature Construction

### 4.1 Trade-tape sanitation: the 3,734 phantom rows

Run validation before aggregation. Each aggregate-trade row must satisfy:

```text
symbol == expected symbol
aggregate_trade_id is present
exchange_trade_time is present
price p is finite and p > 0
quantity q is finite and q > 0
maker flag m is boolean
```

Every row failing any predicate goes to an immutable quarantine table with raw payload, source file, byte offset, local receive time, and rejection reason. Do not forward-fill `p`, replace zero with the prior price, or keep its quantity. A zero price would corrupt notional, tick tests, returns, and any volume-weighted measure.

The exact `p=0` procedure is:

1. Group quarantined and valid records by `(symbol, aggregate_trade_id)`.
2. If a valid row and a `p=0` row share the same ID and all non-price identity fields agree, classify the zero row as a duplicate parser artifact and retain only the valid row.
3. If a `p=0` row has a unique trade ID with no valid counterpart, classify it as an unresolved missing trade, not a harmless duplicate.
4. For each unresolved ID, mark a tape-gap interval from the prior valid ID/time to the next valid ID/time.
5. Invalidate every TFI feature window crossing a tape-gap interval.
6. Report the **3,734** rows by day, hour, capture host, file, and proximity to `ALL_DOWN` events.
7. Freeze the count after refresh. Any change requires a versioned data-manifest amendment before outcomes are computed.

The spatial distribution matters. If all phantom rows are random duplicates, filtering may be benign. If they cluster in high-load selloffs, simply dropping them produces informative missingness exactly where `ALL_DOWN` occurs. That failure scenario must be visible before regression.

Aggregate-trade streams combine fills with the same price and taking side at 100 ms cadence [56]. For sign, use the aggressor. If Binance's buyer-maker flag is true, the buyer provided liquidity and the seller was the taker [78]. Therefore:

```text
s_i = -1 if m_i == true   # seller initiated
s_i = +1 if m_i == false  # buyer initiated
```

Do not infer sign from price ticks when the maker flag is available. Deduplicate by aggregate trade ID, sort by exchange time and then ID, and separately record out-of-order local arrivals.

### 4.2 L2 reconstruction is the primary data path

Buffer 100 ms diff-depth updates, fetch the snapshot, and apply the venue's sequence contract. The first retained update must straddle the snapshot's `lastUpdateId`, conventionally `U <= lastUpdateId <= u` [68]. Each subsequent update must continue the previous sequence. A quantity in a diff event is an absolute level quantity, not a delta; quantity zero removes that price level [5].

For every update:

```text
if quantity > 0: set level quantity to that absolute value
if quantity == 0: delete level
```

Reject or blackout the book when:

- update IDs gap or regress;
- the previous-update pointer does not match the prior final update;
- best bid is greater than or equal to best ask after update;
- either side is empty;
- receive-time silence exceeds the frozen threshold;
- a snapshot restart is in progress;
- exchange timestamps regress beyond the allowed tie rule.

On a gap, do not bridge with the last book. Restart from a fresh snapshot and begin a new valid segment. Any feature or target endpoint spanning the invalid segment is missing.

Only Level 1 is used in the primary CKS feature. Deeper levels can be affected by posting distance and cancellation behavior; spoofing studies show spoof orders can have cancellation rates above **98%** in examined futures markets [42]. Deeper-book variants are therefore exploratory unless independently registered.

### 4.3 Primary CKS event contribution

For each consecutive valid BBO state `n-1 -> n`, compute the CKS contribution exactly:

```text
e_n = 1[Pb_n >= Pb_n-1] x qb_n
    - 1[Pb_n <= Pb_n-1] x qb_n-1
    - 1[Pa_n <= Pa_n-1] x qa_n
    + 1[Pa_n >= Pa_n-1] x qa_n-1
```

Where `Pb, Pa` are best prices and `qb, qa` are displayed quantities. CKS's signs mean that stronger bid flow and weaker ask supply contribute positively, while weaker bid flow and stronger ask supply contribute negatively [36].

A single 100 ms message may summarize several venue events, so this is an OFI computed on captured BBO state transitions, not a reconstruction of every native matching-engine event. That limitation must be reported. It is still superior to an hourly snapshot because it retains the observed sequence of book changes.

### 4.4 Primary recent-event window

At each hourly decision `T_t`, find the three most recent valid mid-price change boundaries before or at `T_t`:

```text
tau_-2 < tau_-1 < tau_0 <= T_t
```

Define the current micro window:

```text
W_t = (tau_-2, T_t]
```

This contains the two most recent observed mid-price-change intervals, plus any size-only BBO updates inside them. Compute:

```text
OFI2_t = sum(e_n for valid BBO updates in W_t)
Dpre_t = (qb_at_tau_-2 + qa_at_tau_-2) / 2
nOFI2_t = OFI2_t / Dpre_t
```

If `Dpre_t <= 0`, the feature is missing. Pre-window depth is used because CKS finds that price impact varies inversely with market depth [36]. Using depth measured after the current window would introduce an outcome of the same events into the denominator.

Why two changes? It operationalizes the reported effective forecast horizon of approximately two average price changes [6]. It is not optimized on CRV outcomes. Why include size-only updates between those changes? Because CKS OFI treats limit orders and cancellations as part of supply-demand flow, not just price transitions [36].

### 4.5 `zOFI60` normalization

Here, `60` means **60 prior non-overlapping event blocks**, not 60 minutes and not 60 seconds.

Starting immediately before `W_t`, partition the preceding history into 60 non-overlapping blocks, each containing exactly two mid-price changes. Compute the same depth-scaled `nOFI2_j` for each block. Then:

```text
mu_t = (1/60) x sum(nOFI2_j)

sd_t = sqrt{
  [1/(60-1)] x sum[(nOFI2_j - mu_t)^2]
}

zOFI60_t = (nOFI2_t - mu_t) / sd_t
```

The current block is excluded from `mu_t` and `sd_t`. If fewer than 60 complete reference blocks exist, if any block crosses an L2 gap, or if `sd_t == 0`, the feature is missing. Do not winsorize in the primary analysis. Record raw, normalized, and z-scored values so that errors can be audited.

This construction prevents three common leakages:

1. A centered rolling window cannot use future observations because only prior blocks enter.
2. Reference blocks do not overlap the current block.
3. Event-time normalization avoids averaging stale OFI over an hour when the literature's useful horizon is only a few price changes [6][33].

### 4.6 Secondary trade-flow imbalance on the same clock

For all valid trades whose exchange timestamps lie in `W_t`, compute:

```text
signed_volume_t = sum(s_i x q_i)
total_volume_t  = sum(q_i)
TFI_t = signed_volume_t / total_volume_t
```

If `total_volume_t == 0`, `TFI_t` is missing, not zero. Standardize it against the 60 immediately preceding, non-overlapping two-price-change windows using the same causal formula. Name the result `zTFI60`.

This same-window design makes the comparison interpretable. If L2 `zOFI60` works and trade `zTFI60` does not, cancellations and limit-order changes may carry incremental information. If both work similarly, executed flow may capture most of the signal. If trade TFI works but L2 OFI fails, investigate book-sequence quality and displayed-liquidity manipulation before concluding that trades are theoretically superior. CKS found contemporaneous OFI fit of **65%** versus **32%** for trade imbalance, but that comparison remains contemporaneous [36].

Trade TFI is secondary. It cannot replace a failed primary L2 result without a new registration and new data.

### 4.7 Sampling frequency and bar alignment

The raw L2 state updates at the captured 100 ms cadence. OFI is calculated on each valid BBO transition. It is sampled into the model once per completed hourly bar, exactly at the decision clock. Do not create 100 ms regression rows and then pretend that millions of micro-events are independent evidence for the rare hourly interaction.

Use half-open time intervals consistently:

```text
Candle t:        [T_t - 1 hour, T_t)
Eligible feature events: exchange time <= T_t, receive time <= T_t + 500 ms
Future target:  [first BBO after T_t + 500 ms,
                 first BBO after T_t + 1 hour + 500 ms]
```

Document Binance timestamp precision and tie-breaking in code. If multiple updates have the same exchange timestamp, order by sequence ID, not file order.

### 4.8 OI, funding, and taker snapshots

These assets are useful, but not in the primary model. Create the following pre-specified secondary fields:

```text
dOI_1h = ln(OI_latest_at_or_before_T / OI_latest_at_or_before_T-1h)
funding = latest published funding observation at or before T
taker_log_ratio = ln[(buy_volume + epsilon)/(sell_volume + epsilon)]
```

Set `epsilon` once as the smallest positive quantity unit and record it. Never join a snapshot whose publication or exchange timestamp is after `T_t`. Funding-history endpoints use millisecond timestamps and inclusive end-time semantics [105], so an as-of join must explicitly exclude observations after the decision.

Use these variables only in one frozen robustness model:

```text
primary model terms
+ dOI_1h + funding + taker_log_ratio
+ their interactions with ALL_DOWN only if explicitly registered
```

The safer choice is no auxiliary interactions. Otherwise three new interactions create three new opportunities to select a favorable story.

### 4.9 Feature matrix

| Feature | Source | Clock | Primary status | Missing rule | Rationale |
|---|---|---|---|---|---|
| `A_t` | Repaired 1h klines | Completed bars only | Primary | Any missing candle -> missing | Frozen candle state |
| `zOFI60` | 100 ms L2 BBO | Last 2 price-change intervals; 60 prior blocks | **Primary** | Gap, insufficient blocks, zero SD -> missing | CKS flow plus short-horizon evidence [36][6] |
| `zTFI60` | Valid agg trades | Same event-time windows | Secondary | Tape gap or no volume -> missing | Executed-flow comparator |
| Queue imbalance | L2 BBO | At decision | Secondary | Invalid book -> missing | One-tick predictive benchmark [33] |
| Deeper-book OFI | L2 levels 2+ | Event time | Exploratory | Any depth gap -> missing | Manipulation and posting-distance risk [42] |
| `dOI_1h` | OI snapshots | Strict as-of | Secondary control | Stale -> missing | Regime descriptor |
| Funding | Funding snapshots | Strict as-of | Secondary control | Future publication excluded | Carry/regime descriptor [105] |
| Taker ratio | Taker snapshots | Strict as-of | Secondary control | Stale -> missing | Aggregate aggressor context |

**Decision-ready insight:** This design spends microstructure compute where published information is most plausible: the final two price changes before a known candle event. It also keeps every alternative visible without allowing alternatives to become an unregistered rescue mission.

## 5. The Preregistration Document to Freeze

The following text should be copied into a versioned markdown file, reviewed, and content-hashed before the first outcome-bearing OFI regression is run.

### 5.1 Identity and immutable artifacts

```text
Title: CRV-OFI-INT-001: ALL_DOWN x zOFI60
Registration time: [UTC timestamp]
Repository commit: [40-character commit]
Container digest: [SHA256]
Raw-data manifest hash: [SHA256]
Hourly anchor: Binance kline snapshot frozen Aug 12 [exact year/file/hash]
Feature schema version: 1.0
Analyst: [name]
External-agent contributions: Kiki/PR7 code listed but no post-freeze changes
```

Registering hypotheses before analysis guards against changing or misremembering them after results are known [95]. Any amendment after the hash is created must be timestamped, state whether outcomes were seen, and leave the original visible.

### 5.2 Confirmatory hypothesis

```text
H0: Adding ALL_DOWN x zOFI60 to the restricted model does not
    improve one-hour-ahead out-of-sample squared-error prediction.

H1: The interaction coefficient is positive and the unrestricted
    model improves rolling-origin out-of-sample prediction.
```

The hypothesis is directional because positive recent buy-side flow is the proposed confirmation for a contrarian long `ALL_DOWN` setup. If the team is not willing to defend that sign before seeing outcomes, change to a two-sided hypothesis now and use the more conservative power requirement. Do not switch signs later.

### 5.3 Inclusion and exclusion rules

Include a symbol-hour only when:

1. Three final hourly candles exist for `ALL_DOWN`.
2. The L2 book is sequence-valid through the feature and both target endpoints.
3. At least two current price changes and 60 prior two-change reference blocks exist.
4. Feature and target timestamps satisfy the 500 ms latency rule.
5. The target endpoint is no more than 1 second stale.
6. The symbol is in the frozen panel selected without OFI outcomes.

Exclude and count separately:

- quarantined `p=0` records;
- unresolved unique trade-ID gaps;
- L2 sequence gaps or restart intervals;
- 23-night pipeline-failure intervals lacking reconstructable raw data;
- crossed or empty books;
- duplicate hour labels;
- observations with zero feature variance;
- delisted or halted symbol-hours under the frozen rule.

No exclusion may depend on return sign, OFI sign, strategy profitability, or whether the observation makes the result stronger.

### 5.4 Model and forecast protocol

Use an expanding rolling origin. Reserve the first **7 complete UTC days** as burn-in. Beginning on day 8:

1. Fit restricted and unrestricted models on all valid prior observations only.
2. Freeze coefficients for the next UTC day.
3. Predict every valid hour in that day.
4. Advance by one day and repeat.

This creates genuine OOS predictions. Rolling-origin evaluation requires every training set to occur before its test observation; no future observation can enter the forecast [25]. Both models must use identical rows and identical retraining dates.

For a pooled panel, include symbol intercepts and frozen hour-of-week indicators. Do not use future timestamp fixed effects. Do not standardize using the full sample. `zOFI60` is already standardized causally at the feature level; any outcome or control scaling must be estimated inside each training window.

### 5.5 Primary statistic and significance test

The primary effect-size statistic is:

```text
R2_OS_incremental = 1 - SSE_unrestricted / SSE_restricted
```

where both SSE values use the same rolling-origin OOS rows. Report as an absolute number and percentage points. `+0.015` means the interaction model reduces OOS squared error by 1.5% relative to the restricted model.

The primary inferential test is the one-sided Clark-West test for nested models. Its adjusted loss differential is:

```text
f_t = e_R,t^2 - [e_U,t^2 - (forecast_R,t - forecast_U,t)^2]
```

Use a dependence-robust standard error and test whether mean `f_t > 0`. Clark-West is designed for a larger forecast model nested around a parsimonious benchmark, and a one-sided 5% test uses a critical value of about 1.645 [29]. Report the statistic, p-value, raw MSPEs, and unadjusted loss difference.

### 5.6 Exact practical hurdles

The result is confirmatory PASS only if all conditions hold:

```text
1. Clark-West one-sided p < 0.05.
2. R2_OS_incremental >= +0.015.
3. b3 interaction sign > 0 in the aggregate model.
4. ALL_DOWN gated hit-rate uplift >= +0.025.
5. CRVUSDT-only transfer interaction estimate >= 0.
6. Conservative next-open costed expectancy > 0 after 0.10% RT.
7. No pre-registered data-quality abort is triggered.
```

Why **1.5%**? Wave-r1 proposed 1%-2%. The midpoint prevents choosing 1% after a weak result or demanding 2% only after a strong one. It is an absolute OOS hurdle, not an in-sample fit statistic. Why **2.5 points**? It is the midpoint of the proposed 2-3-point hit-rate range for the same reason. These are practical thresholds, not claims that the current sample can estimate them precisely.

The hit rates are:

```text
HR_base = mean(1[y > 0] for A=1 OOS observations)
HR_gate = mean(1[y > 0] for A=1 and zOFI60>0 OOS observations)
Delta_HR = HR_gate - HR_base
```

Report the counts and a day-blocked, symbol-clustered interval. Because the gated set is nested within the baseline, do not use an independent two-sample z-test.

### 5.7 Multiplicity hierarchy

| Tier | Tests | Can determine primary GO? | Adjustment |
|---|---|---|---|
| Confirmatory | L2 `zOFI60`, two-change horizon, 60-block z-window, positive interaction | Yes | Single frozen test |
| Secondary | Trade `zTFI60`; queue imbalance; auxiliary-control model | No rescue | Holm across secondary tests |
| Sensitivity | 20- and 120-block z-windows; one- and five-change horizons | No rescue | Report all; family-adjusted |
| Exploratory | Deeper levels, nonlinear models, threshold grid, OI/funding interactions | No | New hypothesis only |

Hansen's SPA is more powerful and less sensitive to poor, irrelevant alternatives than White's Reality Check because it studentizes performance and uses a sample-dependent null [21]. Use SPA only if the project knowingly promotes the work from one frozen interaction into a model competition. For the confirmatory test, the better guard is not to create the competition.

### 5.8 Reporting rule

Publish a complete result packet even when negative:

- inclusion funnel and every exclusion count;
- coverage heatmap by symbol and day;
- `p=0` quarantine distribution;
- L2 gap and restart report;
- primary and restricted forecasts;
- all OOS residuals;
- primary statistic and Clark-West result;
- hit-rate numerator and denominator;
- costed replay;
- all secondary and sensitivity results labeled correctly;
- every deviation from registration.

A failed primary with a successful secondary remains **primary FAIL**. It may justify a newly registered replication on future data, not immediate promotion.

**Decision-ready insight:** The preregistration converts a vague OFI search into one falsifiable interaction. Most of its value comes from stating in advance what cannot rescue a failure.

## 6. Power: Why 600 Bars Cannot Resolve a 1.5-Point Edge

### 6.1 Rare-interaction information

The interaction regressor is `X=A x Z`, while the model also includes `Z`. If `Z` has unit variance and is approximately independent of the event indicator under the null, residualizing `A x Z` against `Z` leaves information proportional to:

```text
N_info = N x p x (1-p)
```

where `p` is the `ALL_DOWN` prevalence. This approximation shows why 600 total bars do not behave like 600 independent interaction observations.

For 50 events:

```text
N = 600
p = 50/600 = 0.083333
N_info = 600 x 0.083333 x 0.916667
       = 45.8333
```

For 80 events:

```text
p = 80/600 = 0.133333
N_info = 600 x 0.133333 x 0.866667
       = 69.3333
```

A 60-block hourly warmup is not required under the proposed event-block z-score, but a 7-day rolling-origin burn-in means only about `19/26 = 73.08%` of the available days produce OOS predictions. If event density is stable, OOS interaction information is closer to:

```text
50-event case: 45.8333 x 19/26 = 33.49
80-event case: 69.3333 x 19/26 = 50.67
```

That makes the practical OOS test weaker than the optimistic full-sample screen.

### 6.2 Minimum detectable interaction correlation

Use the Fisher-z planning approximation:

```text
r_MDE = tanh[(z_alpha + z_power) / sqrt(N_eff - 3)]
```

For a conservative two-sided alpha of 0.05, `z_alpha=1.95996`; for 80% power, `z_power=0.84162`. Their sum is:

```text
1.95996 + 0.84162 = 2.80158
```

For 50 events:

```text
r_MDE = tanh[2.80158 / sqrt(45.8333 - 3)]
      = tanh[2.80158 / 6.5447]
      = tanh[0.4281]
      = 0.4037
partial R2_MDE = 0.4037^2 = 0.1630 = 16.30%
```

For 80 events:

```text
r_MDE = tanh[2.80158 / sqrt(69.3333 - 3)]
      = tanh[2.80158 / 8.1445]
      = tanh[0.3440]
      = 0.3310
partial R2_MDE = 0.3310^2 = 0.1096 = 10.96%
```

These are planning approximations, not an exact mapping from partial in-sample `R^2` to rolling OOS `R^2`. They are generous because they ignore estimation error, heavy tails, missing windows, symbol/day clustering, and OOS burn-in.

A directional one-sided alpha of 0.05 uses `z_alpha=1.64485`, reducing the optimistic detectable partial `R^2` to about **13.2%** for 50 events and **8.8%** for 80 events. That is still many times larger than 1.5%.

### 6.3 Dependence scenarios

For a simple AR(1)-style planning penalty, apply:

```text
design factor = (1-rho)/(1+rho)
N_eff = N_info x design factor
```

| Events | Raw interaction info | Assumed rho | Dependence-adjusted info | Two-sided detectable partial `R^2` |
|---:|---:|---:|---:|---:|
| 50 | 45.83 | 0.0 | 45.83 | **16.30%** |
| 50 | 45.83 | 0.2 | 30.56 | **23.83%** |
| 50 | 45.83 | 0.4 | 19.64 | **35.51%** |
| 80 | 69.33 | 0.0 | 69.33 | **10.96%** |
| 80 | 69.33 | 0.2 | 46.22 | **16.17%** |
| 80 | 69.33 | 0.4 | 29.71 | **24.46%** |

The table is deliberately a sensitivity analysis, not an estimate that CRV has exactly `rho=0.2`. The actual design simulation must preserve the observed `ALL_DOWN` clustering and day structure. Stationary or day-block bootstrap inference is appropriate because weakly dependent time series do not support naive IID standard errors [16].

### 6.4 Effective sample needed for 1%, 1.5%, and 2%

Invert the Fisher-z equation:

```text
N_eff = 3 + [(z_alpha + z_power) / atanh(sqrt(R2_target))]^2
```

Using the conservative two-sided values:

| Target interaction `R^2` | Required effective information | Raw bars at p=10% | Approximate events |
|---:|---:|---:|---:|
| **1.0%** | **782.65** | **8,696** | **870** |
| **1.5%** | **521.02** | **5,789** | **579** |
| **2.0%** | **390.20** | **4,336** | **434** |

For the primary 1.5% target:

```text
r = sqrt(0.015) = 0.122474
atanh(r) about 0.123094
N_eff = 3 + (2.80158 / 0.123094)^2
      about 521.02

At p=0.10:
N_raw = 521.02 / [0.10 x 0.90]
      = 5,789.1 symbol-hours
events = 0.10 x 5,789.1
       = 578.9
```

At the observed event-rate range, the one-symbol time requirement is:

```text
p=50/600=0.08333:
raw bars = 521.02 / (0.08333 x 0.91667)
         about 6,820 bars
         about 284 days

p=80/600=0.13333:
raw bars = 521.02 / (0.13333 x 0.86667)
         about 4,509 bars
         about 188 days
```

A `rho=0.2` design penalty divides effective information by about 0.667, extending the rough range to **282-426 days** before allowing for burn-in and missing data. Therefore waiting only a few more weeks on CRV is not enough.

### 6.5 Hit-rate power is even worse

At 50% baseline hit rate, the one-sample normal-approximation MDE is:

```text
Delta = (z_alpha + z_power) x sqrt[0.25/n]
```

For 50 event observations:

```text
Delta = 2.80158 x sqrt(0.25/50)
      = 2.80158 x 0.070711
      = 0.1981 = 19.81 points
```

For 80 events:

```text
Delta = 2.80158 x sqrt(0.25/80)
      = 0.1566 = 15.66 points
```

If the zero gate retains about half the events, the gated sample has only 25-40 observations. Its one-sample detectable movement is roughly **28.02-22.15 points**. A naive two-independent-group calculation is worse, although the actual nested comparison should use blocked resampling.

For a two-arm planning approximation with baseline 50% and target 52.5%, the required sample per arm is:

```text
p0 = 0.500
p1 = 0.525
pbar = 0.5125
Delta = 0.025

n about {
 [1.95996 x sqrt(2 x pbar x (1-pbar))
  + 0.84162 x sqrt(p0(1-p0)+p1(1-p1))]^2
 / Delta^2
}

n about 6,274 observations per arm
```

Thus **+2.5 points** is a sensible practical hurdle but cannot be a precisely estimated standalone claim in 50-80 events. One event changes the observed hit rate by **2.00 points** when `n=50` and **1.25 points** when `n=80`. The team should report the point estimate and uncertainty honestly rather than treating 2.5 points as statistically resolved.

### 6.6 Is pooling enough?

Using full-sample IID information, a CRV-equivalent symbol contributes about **45.8-69.3** information units. Reaching 521 therefore needs:

```text
high-event case: 521 / 69.3 = 7.52 symbol equivalents
low-event case:  521 / 45.8 = 11.37 symbol equivalents
```

A 7-day burn-in leaves about 73% of days for rolling OOS evaluation:

```text
7.52 / 0.7308 = 10.29
11.37 / 0.7308 = 15.56
```

With a moderate 0.667 dependence factor:

```text
10.29 / 0.667 = 15.43
15.56 / 0.667 = 23.33
```

That supports a planning range of **15-22 matched symbols**, subject to design simulation. Pooling 3 or 4 neighbors is not enough for a 1.5% edge.

Pooling changes the estimand. It tests a general matched-symbol interaction, not a CRV-specific effect. That is why the success gate also requires a nonnegative CRV transfer estimate and later CRV-only forward replication.

### 6.7 Required design-only simulation

Before outcome analysis:

1. Use only timestamps, `ALL_DOWN` labels, missingness masks, and symbol IDs.
2. Generate synthetic residuals with the observed per-symbol variance and day-block dependence, but without observed OFI-return covariance.
3. Generate a standardized synthetic `Z` with the observed missingness and planned event-clock autocorrelation.
4. Inject interaction effects corresponding to `R^2` values from 0% to 3% in 0.25-point increments.
5. Run the exact rolling-origin pipeline and Clark-West test.
6. Repeat at least 5,000 times with a fixed simulation seed.
7. Report rejection rate, median OOS `R^2`, and false-positive rate.
8. Proceed only if power at 1.5% is at least 80% and size under zero effect is at most 5.5%.

Because this simulation does not use the observed OFI-return relationship, it can refine power without consuming the hypothesis.

**Decision-ready insight:** The current tape is useful for estimating event frequency and debugging clocks, but not for adjudicating a 1.5-point OOS edge. The power deficit is about an order of magnitude in event information.

## 7. Failure Analysis and Pre-Committed Guards

| Failure mode | How a false positive appears | Pre-committed guard | Abort or sensitivity? |
|---|---|---|---|
| Centered z-window | Future OFI enters mean/SD | Use only 60 prior non-overlapping blocks | Abort |
| Current-block normalization | Current extreme inflates its own denominator | Exclude current block from reference | Abort |
| Post-close events | OFI after `T` predicts return after `T` | Require exchange time `<=T` and receive time `<=T+500ms` | Abort |
| Same-close target | Signal uses price assigned before decision | Target starts after decision latency; next-open economic replay | Abort [116] |
| L2 sequence gap | Stale or corrupted book creates artificial queue jumps | Snapshot restart and blackout all crossing windows | Abort |
| Absolute quantity treated as delta | Repeated updates accumulate fictitious depth | Set absolute quantity; zero deletes [5] | Abort |
| `p=0` forward fill | Phantom quantity receives a fabricated price/sign | Quarantine; never impute | Abort |
| Unique phantom IDs | Dropping rows hides missing trades in volatile periods | Mark tape-gap interval; invalidate crossing TFI | Abort |
| Duplicate IDs | Same trade counted twice | Deduplicate on symbol and aggregate ID | Abort |
| File-order signing | Out-of-order arrivals reverse sequence | Sort by exchange time and sequence/ID | Abort |
| Outcome overlap | Multi-hour exits reuse the same return path | Primary fixed one-hour target | Sensitivity for strategy exits |
| Consecutive `ALL_DOWN` runs | Events cluster in one selloff | Day blocks, event-cluster report, leave-one-regime-out | Required diagnostic |
| Regime concentration | One crash day drives result | Report contribution by day; cap no observations, but require sign stability | Gate failure if one day supplies >50% of gain |
| Symbol concentration | One pooled symbol drives result | Leave-one-symbol-out and cluster by symbol | Gate failure if pooled sign reverses without one symbol |
| Window shopping | 1, 2, 5, 20, 60 events tried and winner reported | One primary two-change/60-reference specification | Secondary adjusted only |
| Threshold shopping | Best gate selected from many z cutoffs | Freeze `z>0` | Abort if changed |
| Model shopping | Linear, tree, neural net winner selected | Freeze linear nested pair | New registration |
| Control shopping | OI/funding controls added until significant | No controls primary; one frozen secondary model | No rescue |
| Random train/test split | Future regimes inform training | Expanding rolling origin [25] | Abort |
| In-sample `R^2` mislabeled OOS | Contemporaneous fit appears predictive | Store predictions before joining outcomes; compute only held-out SSE | Abort |
| CKS citation misuse | 65% contemporaneous fit becomes expected forecast edge | State same-interval design [36] | Interpretation guard |
| Multiple strategy zoo | Selected feature receives naive p-value | Full trial ledger, DSR/SPA/PBO where applicable [30] | Gate failure if ledger absent |
| Passive-fill bias | Only favorable-looking filled subset is evaluated | Separate midpoint forecast and conservative taker replay | Required |
| Spoofed depth | Cancelable displayed orders create transient OFI | Level 1 primary, trade comparator, cancellation diagnostics [42] | Sensitivity |
| Kline backfill of L2 | Hourly snapshot falsely substitutes event path | Never impute microstructure from OHLC | Abort |
| 23-night missingness | Missing periods line up with high-load regimes | Coverage heatmap; rebuild from raw only; missing indicators | Abort if raw unrecoverable for primary window |
| Funding timestamp leakage | Future funding record joined backward incorrectly | Strict as-of join using publication time [105] | Abort |
| Trial delegation opacity | External agent tries unseen mutations | Import Kiki/PR7 query and result logs before test | Gate failure |
| Negative result suppression | Only successful modality is reported | Publish complete packet and primary label | Governance failure |

### 7.1 Lookahead in the z-window

The easiest accidental leak is a centered rolling z-score. A data-frame operation such as a centered 60-row rolling mean can include future events. Another subtle leak occurs when the current block enters its own mean and standard deviation: the observation is not using future data, but its scaling responds mechanically to its own extreme value. The frozen formula excludes the current block and uses only 60 completed blocks ending before it.

A third leak occurs at bar boundaries. Exchange events with timestamps a few milliseconds after `T` can arrive before local candle processing finishes. They are not eligible simply because they were present in memory when the callback ran. Eligibility requires exchange time no later than the candle close.

### 7.2 Overlapping windows and event clusters

The primary one-hour targets are adjacent. A variable strategy-exit target could overlap for several hours, causing the same price shock to appear in multiple event outcomes. Bar data also do not reveal the original intrabar trade order, and protective stops and profit targets can change order depending on the assumed path [117]. Fixed horizon avoids both problems in the confirmatory forecast.

`ALL_DOWN` itself can cluster. A six-bar decline generates several three-down endings. Those are separate deployable hourly decisions, but they are not independent regimes. Define an event cluster as consecutive `A=1` hours separated by no more than one non-event hour. Report cluster count, maximum cluster size, and result by cluster. Bootstrap whole UTC days and cluster standard errors by symbol.

Pre-commit a concentration diagnostic:

```text
Compute each UTC day's contribution to
SSE_restricted - SSE_unrestricted.

If one day contributes more than 50% of the total positive improvement,
classify the result as concentration FAIL, even if p<0.05.
```

This is a practical robustness gate, not a deletion rule. The day remains in the reported result.

### 7.3 Multiple OFI windows

The project could plausibly try:

```text
raw horizon: 1, 2, 5, 10 price changes
z reference: 20, 60, 120, 300 blocks
book depth: L1, L5, L10
normalization: raw, depth-scaled, signed ratio
threshold: -1, -0.5, 0, 0.5, 1
```

That is already:

```text
4 x 4 x 3 x 3 x 5 = 720 combinations
```

before model and target choices. The existing project has at least **14,408** known inspected catalog/screen units plus an uncounted zoo. Adding an unlogged 720-cell OFI grid would reproduce the same selection problem.

Freeze one primary cell. If sensitivities are run, publish the entire matrix and adjust the family. Hansen SPA compares candidate predictive models while reducing sensitivity to poor alternatives [21]. DSR adjusts the selected Sharpe threshold for multiplicity and non-normality [27]. Neither method licenses hiding trials.

### 7.4 Regime and symbol concentration

Twenty-six days can contain one dominant liquidation or recovery regime. An interaction could appear because all positive-OFI `ALL_DOWN` observations occur after one broad market shock. Required reports are:

- event count by UTC day and hour;
- return and OFI distributions by day;
- BTC or broad-market contemporaneous state as a descriptive variable only;
- leave-one-day-out effect;
- leave-one-event-cluster-out effect;
- pooled leave-one-symbol-out effect;
- first-half versus second-half sign.

Do not add broad-market future returns as controls because they are not known at forecast time. A lagged market-state control can be registered later, but it cannot rescue the primary.

### 7.5 Phantom rows and missing nights can be outcome-dependent

The worst case is not random data loss. It is load-dependent loss during volatile `ALL_DOWN` episodes. If `p=0` rows or dropped bars are concentrated in crashes, filtering can leave a calmer, more favorable sample. Compare defect rates between `A=1` and `A=0` hours before computing OFI outcomes. If the relative defect rate exceeds 2:1, flag informative missingness and require a replication after the pipeline has run cleanly prospectively.

The Aug 12 frozen kline snapshot can prove that an hourly bar should exist and can validate OHLC aggregation. It cannot prove that every 100 ms depth update was captured. Do not mark L2 complete merely because the kline exists.

### 7.6 Displayed-depth manipulation and cancellations

CKS deliberately includes cancellations because they change displayed supply and demand [36]. That is economically reasonable, but it also means a rapidly canceled order can move OFI without executing. Empirical spoofing evidence finds spoof orders canceled much more often than genuine comparison orders, with at least one reported spoof cancellation rate of **98.13%** [42].

Guards:

1. Primary uses Level 1, where orders are closest to execution.
2. Report the fraction of OFI caused by price moves, size additions, and size removals.
3. Compare L2 OFI with trade TFI.
4. Report cancellation-heavy extreme observations.
5. Do not delete cancellation observations because they are unfavorable.
6. Treat deeper-level OFI as exploratory.

A positive L2 result with negative trade TFI is not automatically spoofing, but it is a reason to demand forward replication.

### 7.7 Post-only live execution is a separate selection mechanism

A maker order fills conditional on future order flow reaching it. That fill event selects adverse states. Research documents a negative association between maker fill likelihood and post-fill return [115]. Therefore a midpoint OFI forecast can be correct while a post-only implementation loses money because only the worst subset fills.

The runbook separates:

```text
Forecast test: future midpoint return, every valid event.
Economic test: conservative next-open/taker execution, every signaled event.
Paper test: actual post-only orders, with fill and non-fill denominators.
```

For paper results, report signal count, order count, fill count, fill latency, cancellation count, post-fill return, and missed-trade return. A strategy that looks profitable only after dropping unfilled signals fails.

### 7.8 Search-history contamination

The OFI hypothesis is not born in a vacuum. Wave-r1 already considered CKS, standalone versus conditional OFI, horizon, and hurdles. Those choices belong in the trial ledger. If any OFI windows or interactions were already run, they must be marked prior trials, not called preregistered.

The full ledger should include:

```text
trial_id, timestamp, proposer, code commit, dataset hash,
feature definition, parameters, target, split, cost model,
primary metric, result, accepted/rejected, and reason
```

The PBO paper warns that hidden trials underestimate overfitting, while padding the matrix with hopeless trials can also bias the estimate [30]. Include theoretically reasonable, actually attempted configurations, not fabricated negatives.

**Decision-ready insight:** Most false positives here would not come from a wrong regression formula. They would come from clocks, missingness, event clustering, and unlogged variant search. The data contract and governance controls are therefore part of the statistical test.

## 8. Pooling Neighboring Symbols Without Cherry-Picking

### 8.1 Pool only for a general microstructure hypothesis

A pooled result estimates whether the interaction transfers across a pre-defined class of Binance USDT perpetuals. It does not prove CRV-specific profitability. If the only business objective is CRV deployment, the honest alternatives are to wait roughly 188-284 IID-equivalent days, wait longer under dependence, or accept an exploratory result.

If a general mechanism is useful, freeze a matched panel before OFI outcomes. Use a market snapshot dated before the test and select symbols by deterministic distance from CRV on variables that do not include future return or OFI performance:

```text
Eligible universe:
- Binance USDT-margined perpetual
- continuously listed over the common capture interval
- complete raw trade and L2 coverage under the same collector
- no symbol migration or contract reset

Matching variables measured only in the burn-in window:
- median hourly quote volume
- median top-of-book spread in basis points
- median hourly realized volatility
- median top-of-book depth in quote currency
```

Standardize these four variables cross-sectionally and calculate Euclidean distance from CRV. Select the nearest symbols until the design simulation clears 80% power, subject to a hard maximum fixed before outcomes. Do not manually remove a losing symbol after results.

### 8.2 Panel inference

Use symbol intercepts and known hour-of-week effects. Cluster inference by symbol and UTC day or use a two-dimensional block bootstrap. Refit daily using prior data only. Report:

- pooled incremental OOS `R^2`;
- pooled Clark-West statistic;
- interaction estimate by symbol;
- leave-one-symbol-out result;
- CRV-only point estimate and interval;
- distribution of hit-rate uplift;
- fraction of symbols with positive interaction.

Set a breadth guard:

```text
At least 60% of included symbols must have a nonnegative
interaction point estimate.
```

This prevents one liquid neighbor from carrying the pooled result. It is a robustness gate, not a second significance test.

### 8.3 Required panel size

The analytic starting range is **15-22 symbols** after allowing for burn-in and moderate dependence. The final count is not chosen from observed outcomes. It is selected by the design-only simulation and frozen. If the available capture covers only CRV, the project should not synthesize neighbors from hourly klines. Collect equivalent trade and 100 ms L2 data prospectively.

**Decision-ready insight:** Pooling is worthwhile only if the team accepts a cross-symbol estimand and captures every symbol under one data contract. Otherwise it converts a CRV power problem into an external-validity problem.

## 9. Exact Compute Runbook

### Phase 0: Freeze governance

1. Export the complete existing trial ledger, including the 11,312-row catalog, 2,874-cell monster hunt, 222-cell screen, zoo parameters, Wave-r1 choices, and Kiki/PR7 mutation work.
2. Assign `CRV-OFI-INT-001` and create the preregistration file above.
3. Freeze repository commit, container digest, raw-data hashes, snapshot hash, and a random seed list.
4. Declare that no outcome-bearing OFI analysis has been run. If it has, reclassify this sample as exploratory and reserve new future data for confirmation.

**Abort:** missing trial logs or inability to identify prior OFI runs.

### Phase 1: Repair hourly coverage

5. Re-run the root-caused aggregation pipeline against the frozen Aug 12 kline anchor.
6. Produce expected-versus-observed bar keys for every symbol-hour.
7. For each of the 23 affected nights, classify the defect as recoverable from raw events or permanently missing.
8. Byte-compare recomputed `ALL_DOWN` labels with the frozen baseline wherever both exist.

**Abort:** any label mismatch not explained and versioned, or any attempt to fill missing L2 from kline OHLC.

### Phase 2: Sanitize trade tape

9. Parse all trades into a typed schema.
10. Quarantine the **3,734 `p=0` rows** plus any nonfinite, nonpositive-quantity, wrong-symbol, or malformed records.
11. Join phantom rows to valid rows by aggregate ID and classify duplicate artifacts versus unresolved unique IDs.
12. Check ID monotonicity, duplicates, exchange-time order, receive-time order, and missing ranges.
13. Generate a tape coverage heatmap and defect-rate comparison for `ALL_DOWN` versus other hours.

**Abort:** unresolved unique-ID gaps crossing more than 1% of proposed primary event windows, or defect concentration greater than 2:1 in `ALL_DOWN` without a prospective replication plan.

### Phase 3: Reconstruct L2

14. Buffer diff events, fetch snapshot, and require the first processed event to straddle `lastUpdateId` [68].
15. Apply absolute quantities and delete zero levels [5].
16. Enforce sequence continuity and restart after every gap.
17. Record every invalid segment, snapshot restart, crossed book, empty side, and stale interval.
18. Emit BBO state transitions with exchange time, receive time, sequence IDs, best prices, and quantities.
19. Unit-test CKS event signs on hand-built bid/ask transitions.

**Abort:** any sequence discontinuity that is silently bridged, or no local receive timestamp.

### Phase 4: Build blinded features

20. Compute event contributions `e_n` exactly.
21. Identify the final two mid-price-change intervals before each hourly close.
22. Compute `OFI2`, pre-depth, `nOFI2`, and causal `zOFI60` from 60 prior non-overlapping blocks.
23. Compute secondary `zTFI60` from valid signed trades in the same windows.
24. Build OI, funding, and taker as-of fields without future joins.
25. Store features with symbol-hour keys but do not join future returns in the analyst-facing file.
26. Hash the feature table.

**Abort:** any centered rolling operation, any use of full-sample normalization, or a difference between reference Python and production implementations.

### Phase 5: Select and freeze the panel

27. If CRV-only, stop after QA and classify later analysis as exploratory.
28. If pooled, select neighbors by frozen burn-in volume, spread, volatility, and depth distance.
29. Run the design-only power simulation.
30. Freeze panel when power at `R^2=1.5%` is at least 80% and simulated null size is at most 5.5%.

**Abort:** fewer effective observations than required, or panel membership changed after outcomes are visible.

### Phase 6: Create future outcomes

31. Build `y` from the first valid midquote after `T+500ms` to the first valid midquote after `T+1h+500ms`.
32. Enforce the 1-second endpoint staleness rule.
33. Create economic next-open returns with bid/ask and **0.10% round-trip** cost.
34. Keep midpoint and economic outcomes distinct.
35. Hash the outcome table before model fitting.

### Phase 7: Rolling-origin estimation

36. Burn the first 7 UTC days.
37. Fit restricted and unrestricted models on prior data.
38. Freeze coefficients for the next day and write predictions before revealing that day's outcomes to the fitting process.
39. Repeat through the sample.
40. Assert identical OOS rows for both models.

Rolling-origin methods require training observations to precede each test observation [25].

### Phase 8: Primary inference

41. Compute restricted and unrestricted SSE.
42. Compute incremental OOS `R^2`.
43. Compute the Clark-West adjusted differential and one-sided p-value [29].
44. Estimate day-blocked, symbol-clustered uncertainty.
45. Compute baseline and `z>0` gated hit rates.
46. Check positive interaction sign, CRV transfer sign, 60% symbol breadth, day concentration, and leave-one-symbol-out stability.
47. Apply the all-conditions success gate without discretion.

### Phase 9: Economic replay

48. Replay every baseline and gated event at next-open using the frozen **0.10% RT** cost.
49. Report gross return, fees, spread/slippage allowance, net return, turnover, drawdown, and event count.
50. Do not infer maker profitability from taker profitability.
51. If the forecast passes, begin a new prospective post-only paper test with signal, order, fill, non-fill, and adverse-selection accounting.

### Phase 10: Secondary analysis

52. Run `zTFI60`, queue imbalance, and the single auxiliary-control model.
53. Run 20/120 reference windows and one/five price-change horizons only as labeled sensitivity checks.
54. Apply Holm adjustment within the secondary family.
55. Do not promote a secondary winner on the same data.

### Phase 11: Publish and lock

56. Render the full inclusion funnel, QA reports, primary outputs, all sensitivity outputs, and deviations.
57. Write a machine-readable decision file: `PASS`, `FAIL`, or `ABORT` with triggered rules.
58. Archive raw manifests, code, containers, predictions, residuals, and report.
59. Add every run to the trial ledger, including failures.
60. If primary passes, preregister a fresh CRV-forward replication before live capital.

**Decision-ready insight:** The expensive regression is near the end of the runbook. Most compute should first prove that the event clock, book sequence, and sample size are fit for purpose.

## 10. Synthesis: Execution, Microstructure, Inference, and Deployment

| Dimension | Existing candle/indicator work | CKS/Gould/Deep OFI evidence | Proposed confirmatory test | Live deployment implication |
|---|---|---|---|---|
| Mechanism | Price-pattern or oscillator state | Supply-demand flow and queue state | OFI conditions an existing candle event | Signal can still lose through fill selection |
| Clock | 1h bars | 10 sec or price-event time | Hourly decision plus two-change micro window | Must include processing and order latency |
| Main risk | Same-close optimism and parameter search | Contemporaneous fit mistaken for forecast | Leakage, rarity, dependence, window shopping | Adverse selection and non-fills |
| Evidence base | 9,601 bars, 11 folds, selected zoo | 50 stocks or 10 stocks in equity LOB studies | 26 days CRV or frozen matched panel | 110 registry exits to date |
| Horizon | Strategy-specific | Same interval, next tick, or a few changes | Future one-hour midpoint return | Actual holding and queue path |
| Cost treatment | 0.10% modeled RT | Usually predictive/price-impact focus | Separate forecast and costed replay | 0.04% nominal maker RT plus fill costs |
| Decision | Survivors are research-only | Construction prior, not return prior | Pool or wait; one frozen interaction | New prospective replication required |

Three tensions matter.

First, **better execution honesty weakened the strategy set**. `wr14` lost **19.90 points** under next-open, and EVO-0002 lost almost 90% of its incremental uplift. That makes it irrational to evaluate OFI at same-close merely to preserve comparability with older headlines. The new test must improve the standard.

Second, **OFI is strongest where sample size is weakest**. Published predictive evidence concerns the next price move or roughly two price changes [6][33]. Sampling that information only at `ALL_DOWN` hours yields very few events. The correct response is not to widen the OFI window until the sample looks smooth; it is to pool a pre-defined panel or collect longer history.

Third, **forecast success and maker profitability are different estimands**. A midpoint interaction can pass while post-only trading loses because fills select adverse paths. The paper book's **-0.43% per trade** is consistent with that risk. Empirical work finds a negative fill-probability/post-fill-return relationship [115]. Therefore the project needs a forecast gate, a conservative economic gate, and a prospective fill gate in sequence.

The contrast with technical-rule research is also instructive. Large searches can report attractive in-sample results, yet one study finds mean portfolio Sharpe dropping from **0.66 in sample to 0.06 OOS**, with modest costs eliminating the OOS returns [113]. Bitcoin-specific evidence is mixed: some papers report OOS success, while others find no Bitcoin OOS predictability or negative OOS risk-adjusted metrics [101]. The project should treat this disagreement as a reason for stricter local evidence, not a reason to select the paper matching its preferred conclusion.

The resulting research architecture is:

```text
Existing candle event
        |
        v
Recent, causal L2 OFI conditioner
        |
        v
Rolling-origin nested forecast comparison
        |
        v
Conservative next-open cost replay
        |
        v
Prospective post-only fill validation
        |
        v
Only then: production consideration
```

This architecture also contains failure. A negative primary result ends the current feature. A positive secondary result becomes a new hypothesis. A positive pooled result still requires CRV transfer. A positive forecast still requires economic and fill validation.

**Decision-ready insight:** The most valuable output of this test may be a clean rejection. Given the existing timing failures, mutation attrition, paper losses, and trial count, preventing another false promotion is itself a high-return use of compute.

## 11. Final VERDICT

### 11.1 Project-level calls

| Decision item | Call | Confidence | Exact reason |
|---|---|---:|---|
| Run full confirmatory test on current 26-day CRV tape alone | **NO-GO** | **95%** | 50-80 events detect roughly 11%-16% partial `R^2`, not 1.5% |
| Repair 23-night pipeline and validate against Aug 12 anchor | **GO** | **99%** | Required for any trustworthy sample |
| Quarantine and classify 3,734 `p=0` rows | **GO** | **99%** | Zero-price rows cannot enter sign, notional, or return calculations |
| Build reusable L2 `zOFI60` and trade `zTFI60` features | **GO** | **90%** | Useful engineering artifact if outcomes remain blinded |
| Use L2 CKS OFI as primary | **GO** | **85%** | Captures trades, limit orders, and cancellations [36] |
| Use trade-tape measure as primary OFI | **NO-GO** | **90%** | It is TFI and omits book additions/cancellations |
| Treat CKS 65% `R^2` as expected forecast performance | **FAIL** | **99%** | CKS uses same-interval 10-second OFI and returns [36] |
| Pool a post-selected set of winning symbols | **NO-GO** | **99%** | Recreates selection bias |
| Run a pre-selected 15-22-symbol panel after power simulation | **CONDITIONAL GO** | **85%** | Proceed only if simulated power at 1.5% is at least 80% |
| Promote a positive pooled result directly to CRV live | **NO-GO** | **95%** | Pool estimates a general effect, not CRV-specific edge |

### 11.2 Existing strategy and mutation calls

| Strategy/candidate | Call | Confidence | Exact evidence |
|---|---|---:|---|
| `wr14` promotion | **FAIL / NO-GO** | **99%** | **+5.26%** same-close becomes **-14.64%** next-open; **-19.90 pp** |
| `candle3` timing robustness | **PASS** | **90%** | Remains **+10.54% / 438** next-open |
| `candle3` production promotion | **NO-GO** | **95%** | Paper mean **-0.498%/trade** and no search-adjusted proof |
| `rsi_fade` timing robustness | **PASS** | **90%** | Remains **+9.02% / 382** next-open |
| `rsi_fade` production promotion | **NO-GO** | **95%** | Paper mean **-0.183%/trade** |
| `zscore` timing robustness | **PASS** | **90%** | Only **-0.33 pp** timing loss, next-open **+11.07% / 93** |
| `zscore` production promotion | **NO-GO** | **95%** | Paper mean **-0.759%/trade**, worst of four |
| EVO-0002 | **REJECT promotion** | **95%** | Adds **145 trades**; only **+0.16 pp** survives next-open |
| EVO-0003 | **REJECT** | **97%** | Adds **37 trades**, no same-close gain, **-0.96 pp** next-open |
| EVO-0004 | **REJECT remains final** | **99%** | **-2.06%** honest author-gate result |
| Six orphan positions | **EXCLUDE** | **99%** | Not registry entries and still unrealized |
| Current paper loop as production proof | **FAIL** | **99%** | **110 exits**, overall **-0.43%/trade**, unreconciled income census |

A timing PASS is not a strategy PASS. It means only that one execution perturbation did not reverse the backtest. The live paper evidence and search history keep all three survivors at research-only status.

### 11.3 Exact OFI success rule

The OFI interaction receives **GO FOR FORWARD REPLICATION**, not immediate production, only if:

```text
Clark-West one-sided p < 0.05
AND incremental rolling OOS R2 >= +0.015
AND ALL_DOWN gated hit-rate uplift >= +0.025
AND interaction coefficient > 0
AND at least 60% of pooled symbols have nonnegative estimates
AND CRVUSDT transfer estimate >= 0
AND no day contributes >50% of total model improvement
AND next-open net expectancy after 0.10% RT > 0
AND every data-quality gate passes
```

If every condition passes, confidence for **forward replication** is medium-high, approximately **80%**, because the test is powered and pre-registered but still relies on cross-symbol evidence and one market era. Production remains NO-GO until a new prospective CRV-only sample and a reconciled post-only paper loop pass.

If Clark-West is significant but incremental `R^2` is below 1.5%, verdict is **NO-GO: statistically detectable but economically too small**. If `R^2` passes but hit-rate uplift is below 2.5 points, verdict is **NO-GO: continuous forecast gain does not translate to the frozen gate**. If pooled metrics pass but CRV is negative, verdict is **NO-GO for CRV; possible new cross-symbol hypothesis**. If only TFI or a secondary window passes, verdict is **PRIMARY FAIL; preregister a future replication**. If QA fails, verdict is **ABORT**, not a negative feature result.

### 11.4 Bottom line

**NO-GO for spending the full compute budget on a definitive CRVUSDT-only OFI claim today.**

**GO now for the bounded engineering work:** repair bars, classify all **3,734** phantom rows, validate L2 sequences, build blinded primary and secondary features, and run design-only power simulation.

**CONDITIONAL GO for the inferential compute only after a frozen 15-22-symbol-equivalent panel demonstrates at least 80% simulated power for the exact +1.5-point OOS `R^2` hurdle.** Use the runbook above without window, threshold, model, or symbol shopping.

**Confidence in the underpower NO-GO: 95%. Confidence in the conditional pooled route: 85%. Confidence that any present strategy is ready for production: below 10%, given the -0.43%/trade paper book and unresolved ledger reconciliation.**

## References

1. *Backtest Overfitting in the Machine Learning Era*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4686376_code4361537.pdf?abstractid=4686376&mirid=1
2. *The Deflated Sharpe Ratio: Correcting for Selection Bias ...*. https://www.researchgate.net/publication/286121118_The_Deflated_Sharpe_Ratio_Correcting_for_Selection_Bias_Backtest_Overfitting_and_Non-Normality
3. *Choosing the Right Preregistration Template: A Guide for ...*. https://www.cos.io/blog/choosing-preregistration-template-guide-for-researchers
4. *Welcome to Registrations & Preregistrations! - OSF Support*. https://help.osf.io/article/330-welcome-to-registrations
5. *How to manage a local order book correctly - Binance*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/websocket-market-streams/How-to-manage-a-local-order-book-correctly
6. *Deep order flow imbalance: Extracting alpha at multiple ...*. http://onlinelibrary.wiley.com/doi/full/10.1111/mafi.12413
7. *Clark-West Forecast Comparison Test | Quant Interview Prep*. https://myntbit.com/training/clark-west-test
8. *(PDF) The Probability of Backtest Overfitting (2015)*. https://scispace.com/papers/the-probability-of-backtest-overfitting-4ublh83xkm
9. *Stationary Bootstrap (Politis-Romano) Calculator*. https://metricgate.com/docs/stationary-bootstrap-politis-romano/
10. *Stochastic Price Dynamics in Response to Order Flow Imbalance ...*. https://arxiv.org/pdf/2505.17388
11. *The Deflated Sharpe Ratio: Correcting for Selection Bias ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
12. *Order Flow Imbalance (OFI) and Price Predictability*. https://twowaymind.com/article-ofi-alpha
13. *THE PROBABILITY OF BACKTEST OVERFITTING*. https://carmamaths.org/resources/jon/backtest2.pdf
14. *GitHub - DhanyaSNaik/limit-order-book-ofi-study*. https://github.com/DhanyaSNaik/limit-order-book-ofi-study
15. *The Stationary Bootstrap: Resampling Data That Has a Memory*. https://www.quantmemo.com/writing/paper-politis-romano-stationary-bootstrap
16. *The Stationary Bootstrap - JSTOR*. https://www.jstor.org/stable/pdf/2290993.pdf
17. *How Politis–Romano Stationary-Bootstrap Algorithms Resample ...*. https://bukittimahtutor.com/2026/09/04/how-politis-romano-stationary-bootstrap-algorithms-resample-dependent-financial-time-series-geometric-blocks-dependence-preservation-block-length-choice-regime-failure/
18. *Local Order Book Tutorial Part 3: Keeping the ... - Binance*. https://www.binance.com/en/academy/articles/local-order-book-tutorial-part-3-keeping-the-websocket-connection
19. *GitHub - nvinnikov/binance-orderbook-sync*. https://github.com/nvinnikov/binance-orderbook-sync
20. *How to manage a local order book correctly | Binance ...*. https://developers.binance.com/en/docs/products/derivatives-trading-options/websocket-market-streams/How-to-manage-a-local-order-book-correctly
21. *A Test for Superior Predictive Ability | JSTOR*. https://www.jstor.org/stable/27638834
22. *Cross Impact of Order Flow Imbalances: Contemporaneous and ...*. https://arxiv.org/pdf/2112.13213v3
23. *Forecasting High Frequency Order Flow Imbalance*. http://arxiv.org/abs/2408.03594
24. *Pre-Registration Template for Survey Research (OSF-Compatible)*. https://explonia.com/tools/preregistration-template/
25. *Cross-validation for time series – Rob J Hyndman*. http://robjhyndman.com/hyndsight/tscv
26. *OSF Preregistration: Step by Step + 7 Things to Specify*. https://analisisdedatospsicologia.com/en/blog/pre-registro-osf
27. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. http://davidhbailey.com/dhbpapers/deflated-sharpe.pdf
28. *A Test for Superior Predictive Ability: Journal of Business & Economic Statistics: Vol 23, No 4*. https://www.tandfonline.com/doi/abs/10.1198/073500105000000063
29. *Clark-West Test Forecast Comparison Calculator | MetricGate*. https://metricgate.com/docs/clark-west-test/
30. *THE PROBABILITY OF BACKTEST OVERFITTING*. http://davidhbailey.com/dhbpapers/backtest-prob.pdf
31. *Clark-West Test for Predictive Ability of Nested Models — cw_test • forecastdom*. https://gabbocg.github.io/forecastdom/reference/cw_test.html
32. *Clark-West Nested Forecast Test Calculator | MetricGate*. https://metricgate.com/docs/clark-west-nested-forecast/
33. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book*. http://arxiv.org/pdf/1512.03492
34. *The price impact of order book events*. https://arxiv.org/pdf/1011.6402
35. *Forecasting high frequency order flow imbalance using Hawkes processes*. http://arxiv.org/pdf/2408.03594
36. *The price impact of order book events*. https://ar5iv.labs.arxiv.org/html/1011.6402
37. *High Frequency Data Filtering*. https://s3-us-west-2.amazonaws.com/tick-data-s3/pdf/Tick_Data_Filtering_White_Paper.pdf
38. *Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading/usds-futures/websocket-market-streams/How-to-manage-a-local-order-book-correctly
39. *Queue Imbalance as a One-Tick-Ahead Price Predictor in ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2702117
40. *Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading/usds-futures/websocket-market-streams/Aggregate-Trade-Streams
41. *Outlier - Data Visualization Society*. https://www.datavisualizationsociety.org/outlier
42. *Spoofing in US futures markets: an interdisciplinary approach*. https://academic.oup.com/cmlj/article/20/3/kmaf012/8257809
43. *Working with High-Frequency Tick Data – Cleaning the Data*. https://quantpedia.com/working-with-high-frequency-tick-data-cleaning-the-data
44. *Nowcasting bitcoin’s crash risk with order imbalance*. https://link.springer.com/article/10.1007/s11156-023-01148-1
45. *An Empirical Model of Market Impact in Cryptocurrency Trading*. https://www.talos.com/insights/an-empirical-model-of-market-impact-in-cryptocurrency-trading
46. *Forecasting Bitcoin price movements using multivariate Hawkes ...*. https://link.springer.com/article/10.1007/s10203-026-00570-z
47. *Working with high-frequency market data*. https://medium.databento.com/working-with-high-frequency-market-data-data-integrity-and-cleaning-f611f9834762
48. *Queue Imbalance as a One-Tick-Ahead Price Predictor in ...*. https://www.worldscientific.com/doi/10.1142/S2382626616500064
49. *Queue Imbalance as a One-Tick-Ahead Price ...*. http://arxiv.org/abs/1512.03492
50. *CFTC Orders HSBC Bank USA, N.A. to Pay a $45 Million Penalty ...*. https://www.cftc.gov/PressRoom/PressReleases/8702-23
51. *Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading/usds-futures/websocket-market-streams/Diff-Book-Depth-Streams
52. *Exploring Microstructural Dynamics in Cryptocurrency Limit ...*. https://arxiv.org/html/2506.05764v2
53. *Order-Flow Imbalance and Short-Horizon Return Predictability ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6938742
54. *Learning the Spoofability of Limit Order Books With ...*. https://arxiv.org/html/2504.15908v1
55. *aggTrades - Binance Data Collection*. https://data.binance.vision/?prefix=data%2Fspot%2Fdaily%2FaggTrades%2F
56. *Market - Futures (USDⓈ-M) WebSocket Market Streams*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/ws-streams/market
57. *Tests of Equal Forecast Accuracy and Encompassing for ... National Bureau of Economic Research | NBER https://users.nber.org › ~confer › mccracken2*. https://users.nber.org/~confer/2000/si2000/mccracken2.pdf
58. *btcusdt - Binance Data Collection*. https://data.binance.vision/?prefix=data%2Fspot%2Fmonthly%2FaggTrades%2FBTCUSDT%2F
59. *Order Flow Imbalance Indicator: Complete Trading Guide 2026*. https://theledgermind.com/order-flow-imbalance-indicator
60. *Order Book | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/market-data/websocket-api/Order-Book
61. *Event-Time Confounding Under Bursty Human Dynamics*. http://arxiv.org/html/2608.21294v1
62. *Approximately normal tests for equal predictive accuracy in ...*. https://www.sciencedirect.com/science/article/pii/S0304407606000960
63. *Event Study - an overview*. https://www.sciencedirect.com/topics/economics-econometrics-and-finance/event-study
64. *Approximately normal tests for equal predictive accuracy in ...*. https://users.ssc.wisc.edu/~kdwest/publications/2000/Approximately%20Normal%20Tests%20for%20Equal%20Predictive%20Accuracy%20in%20Nested%20Models.pdf
65. *Market Data - Futures (USDⓈ-M) WebSocket API - Binance*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/websocket-api/Order-Book
66. *Event-Time Confounding Under Bursty Human Dynamics*. http://arxiv.org/abs/2608.21294
67. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Diff-Book-Depth-Streams
68. *How to manage a local order book correctly*. https://developers.binance.com/en/docs/products/derivatives-trading-coin-futures/websocket-market-streams/How-to-manage-a-local-order-book-correctly
69. *Multi-Level Order-Flow Imbalance in a Limit Order Book*. http://arxiv.org/abs/1907.06230
70. *Binance USDS-M Futures*. https://docs.tardis.dev/historical-data-details/binance-futures
71. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/trade
72. *The Price Impact of Generalized Order Flow Imbalance*. http://arxiv.org/abs/2112.02947
73. *How to manage futures order book properly - dev.binance.vision*. https://dev.binance.vision/t/how-to-manage-futures-order-book-properly/35828
74. *Approximately normal tests for equal predictive accuracy in ...*. https://www.sciencedirect.com/science/article/abs/pii/S0304407606000960
75. *Public - Futures (USDⓈ-M) WebSocket Market Streams | Binance ...*. https://developers.binance.info/docs/derivatives/usds-margined-futures/websocket-market-streams/All-Book-Tickers-Stream
76. *Deep Order Flow Imbalance: Extracting Alpha at Multiple ...*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=3900141
77. *Overlapping Window Tests for Correlation and Trend - arXiv.org*. https://arxiv.org/html/2607.13173v1
78. [Which means exactly: [isBuyerMaker] => 1 - Spot/Margin API ...](https://dev.binance.vision/t/which-means-exactly-isbuyermaker-1/16198)
79. *Preregistration plan for "Investigating whether baseline ... DOI https://doi.org › OSF.IO*. https://doi.org/10.17605/OSF.IO/8MTG6
80. *Sample Size Calculator for Correlation | Power Analysis*. https://correlationcoefficientcalculator.org/sample-size-for-correlation
81. *Sample Size Calculator*. https://www.calculator.net/sample-size-calculator.html
82. *Crypto Futures Trading Data | Long/Short Ratio - Binance*. https://www.binance.com/en/markets/trading_data/futures/perpetual/trading-data
83. *Fisher's Exact Test for Two Proportions*. https://www.ncss.com/wp-content/themes/ncss/pdf/Procedures/PASS/Fishers_Exact_Test_for_Two_Proportions.pdf
84. *Sample size calculator Universität Wien https://homepage.univie.ac.at › ...*. https://homepage.univie.ac.at/robin.ristl/samplesize.php?test=correlation
85. *power.mpe.known.var: Multiple Co-Primary Endpoints with Known Covariance in MKpower: Power Analysis and Sample Size Calculation*. http://rdrr.io/cran/MKpower/man/power.mpe.known.var.html
86. *Crypto Futures Trading Data | Long/Short Ratio - Binance*. https://www.binance.com/en/futures/funding-history/perpetual/trading-data
87. *Preregistration Guide for Psychological Research*. https://wicsc.ca/wp-content/uploads/2025/07/50a36-osf-guide-2023-wicsc-final.pdf
88. *Z-test and T-test sample size calculator Statistics Kingdom https://www.statskingdom.com › sample_size_t_z*. https://www.statskingdom.com/sample_size_t_z.html
89. *The predictive ability of technical trading rules: an ...*. https://link.springer.com/article/10.1007/s11408-023-00433-2
90. *Queue Position Value: A Large-Scale Empirical Study of Limit ...*. https://themicrostructurelab.substack.com/p/queue-position-value-a-large-scale
91. *Sample-Size Formula for the Proportional-Hazards ...*. https://www.jstor.org/stable/2531021
92. *Power calculations*. https://www.povertyactionlab.org/resource/power-calculations
93. *Power calculator for binary outcome superiority trial*. https://www.sealedenvelope.com/power/binary-superiority
94. *Testing the Applicability of the Technical Trading Strategy ...*. https://pubs.sciepub.com/jfe/11/4/2/index.html
95. *Not all pre-registrations are equal - PMC - NIH*. https://pmc.ncbi.nlm.nih.gov/articles/PMC9630412
96. *preregistration*. https://search.app.goo.gl/?al=googleapp%3A%2F%2Flens%3Flens_data=KAw&amv=301204913&apn=com.google.android.googlequicksearchbox&ct=4815459-oo-lens-isb-bar-lens-cam&ct=4815459-oo-lens-isb-bar-lens-cam&efr=1&ibi=com.google.GoogleMobile&ifl=https%3A%2F%2Fapps.apple.com%2Fus%2Fapp%2Fgoogle%2Fid284815942%3Fppid=1ac8cc35-d99c-4a1d-b909-321c8968cc74&isi=284815942&ius=googleapp&lens_data=KAw&link=https%3A%2F%2Fgoo.gl%2Fiosgoogleapp%2Fdefault%3Furl=googleapp%3A%2F%2Flens%3Fmin-version=180&mt=8&mt=8&ofl=https%3A%2F%2Flens.google&pt=9008&pt=9008
97. *Sample Proportions: Formula, Calculator & Inference Guide*. https://statisticsfundamentals.com/sampling-distributions/sample-proportions
98. *Preregistration - American Psychological Association (APA)*. https://www.apa.org/pubs/journals/resources/preregistration
99. *The profitability of technical trading rules in the Bitcoin market*. https://www.sciencedirect.com/science/article/abs/pii/S1544612319303770
100. *Social Science Computing Cooperative*. https://users.ssc.wisc.edu/~behansen/718/Politis%20Romano.pdf
101. *Are simple technical trading rules profitable in bitcoin ...*. https://ideas.repec.org/a/eee/reveco/v93y2024ipbp858-874.html
102. *Politis , D. N. and Romano , J. P. (1994). Limit theorems for ...*. https://www3.stat.sinica.edu.tw/statistica/j4n2/j4n25/j4n25.htm
103. *The Stationary Bootstrap - JSTOR*. https://www.jstor.org/stable/2290993
104. *false discoveries, persistence tests, and transaction costs*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID1095202_code517200.pdf?abstractid=1095202
105. *Get Funding Rate History | Binance Open Platform*. https://developers.binance.me/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History
106. *Taker Buysell Volume | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Taker-BuySell-Volume
107. *Technical trading and cryptocurrencies | Annals of Operations ...*. https://link.springer.com/article/10.1007/s10479-019-03357-1
108. *Learning and predictability via technical analysis: Evidence ...*. https://onlinelibrary.wiley.com/doi/10.1111/fima.12310
109. *Data-Snooping, Technical Trading Rule Performance, and the ... - jstor*. https://www.jstor.org/stable/222500
110. *Adverse Selection in Trading: Why Limit Orders Fill at the ...*. https://blockcircle.com/blog/adverse-selection-limit-orders
111. *Microstructure Essentials: Fill Probability vs Distance from Mid*. https://themicrostructurelab.substack.com/p/fill-probability-vs-distance-from
112. *Technical Trading-Rule Profitability, Data Snooping, and ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=788013
113. *Technical trading rule profitability in currencies: It’s all ...*. https://www.sciencedirect.com/science/article/pii/S0275531922001659
114. *Market Data - Futures (USDⓈ-M) REST API*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
115. *The Market Maker's Dilemma: Navigating the Fill Probability ...*. https://arxiv.org/pdf/2502.18625
116. *http://kernc.github.io/backtesting.py/doc/backtesting/backtesting.html*. http://kernc.github.io/backtesting.py/doc/backtesting/backtesting.html
117. *http://nautilustrader.io/docs/latest/concepts/backtesting/bar-execution*. http://nautilustrader.io/docs/latest/concepts/backtesting/bar-execution
118. *http://sciencedirect.com/science/article/abs/pii/S1059056024003010*. http://sciencedirect.com/science/article/abs/pii/S1059056024003010
