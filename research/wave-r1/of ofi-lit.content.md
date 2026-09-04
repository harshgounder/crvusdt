# When OFI Is Worth Running on Small-Cap Perpetuals

## Executive Summary

- **Headline R-squared Is Not Alpha**: Cont, Kukanov, and Stoikov's average **65% R-squared** relates 10-second OFI to the **contemporaneous** 10-second mid-price change, versus 32% for trade imbalance; it is not a 10-second-ahead forecast [4] -> do not use 65% as a target for your CRVUSDT predictor.
- **Mechanical Fit Is Material**: Removing price-changing events from OFI lowered the original paper's R-squared to **35%-60%** [4] -> compute both inclusive CKS OFI and a lagged or non-price-changing-event version to expose mechanical leakage.
- **Deeper Books Improve Price-Impact Models**: Ten-level MLOFI lowered out-of-sample RMSE relative to L1 OFI by roughly **60%-75% for large-tick** stocks but only **5%-35% for small-tick** stocks, depending on OLS versus Ridge [6] -> test multiple levels, but regularize them and determine CRVUSDT's effective tick regime rather than assuming more depth is always better.
- **True Forecast Decay Is Very Fast**: Deep OFI's effective stock-specific horizon is approximately **two average price changes**, while queue imbalance predicts only the next mid-price move [15][18] -> a 60-second feature can be useful as a state variable, but it will probably dilute much of the raw sub-second signal.
- **Direct Crypto Evidence Is Unfavorable After Costs**: A 2026 Binance study spanning six assets on spot and perpetuals obtained **1.23% incremental out-of-sample R-squared** from linear microstructure features, but every strategy had a deeply negative net Sharpe after fees, slippage, and very high turnover [21] -> require cost-positive expectancy, not merely positive predictive fit.
- **Small-Cap Perpetual Evidence Is Missing**: The located crypto studies cover majors, a stablecoin spot book, or BTC/ETH perpetual liquidity states; none documents CKS-style quote OFI producing net alpha on a small-cap USDT-M perpetual -> treat CRVUSDT transferability as an unverified hypothesis, not a literature-backed expectation.
- **Conditioning Is More Credible Than Standalone Trading**: On BTCUSDT and ETHUSDT perpetuals, order flow added information after an L2-state model, especially for ETH under stressed liquidity, while its BTC increment was not established [20] -> retain your ALL_DOWN x OFI interaction as the primary test, but benchmark it against OFI-only and ALL_DOWN-only models.
- **Your Capture Is Sufficient Only If Reconstructed Correctly**: Binance's 100 ms diff stream carries update identifiers, while correct local-book maintenance requires snapshot bridging and continuous `pu` to prior-`u` checks [23][24] -> reject or restart across every sequence gap; never silently forward-fill a broken book.
- **Bounded Test, Not Infrastructure Expansion**: A reasonable statistical hurdle is incremental walk-forward OOS R-squared above **1%-2%**, or a stable **2-3 percentage-point** improvement over the ALL_DOWN baseline, with confidence intervals above zero; the binding hurdle is still positive net expectancy after actual account fees, spread, slippage, impact, latency, and missed fills -> run the repaired extractor through one fixed evaluation cycle, then kill the lane if it fails.

**Bottom line:** The literature supports OFI as a strong description of immediate price formation and a weak, short-lived predictor. It does **not** support expecting the original 65% R-squared, nor does it establish fee-surviving alpha on small-cap crypto perpetuals. The rational decision is a **limited go for your already pre-registered test, but a no-go for further engineering or live deployment unless strict out-of-sample and net-cost gates pass**.

## Cont-Kukanov-Stoikov: 65% Contemporaneous Fit Is Not a Forecast

The original CKS case study uses one month of April 2010 TAQ data for 50 randomly selected S&P 500 constituents [4]. It constructs L1 OFI from every change at the best bid and ask, including new limit orders, cancellations, size changes, and executions. Positive OFI means net pressure from increasing bid-side liquidity and/or decreasing ask-side liquidity; negative OFI represents the converse.

The key regression is run inside half-hour subsamples, with 10-second mid-price changes regressed on OFI accumulated during those **same 10 seconds** [4]. The mean R-squared is 65%, compared with 32% for signed trade imbalance [4]. The estimated impact coefficient varies approximately inversely with displayed market depth [4]. This is a useful microstructure result: quote additions and cancellations contain information that aggressor trades alone omit.

However, price-changing events contribute directly to both OFI and the dependent mid-price change. CKS explicitly acknowledges this possible tautology [4]. When those events are removed, R-squared falls to 35%-60% [4]. Even that reduced result is still a contemporaneous price-impact regression. It does not establish that OFI observed by time t forecasts the return from t to t+10 seconds, much less that a trader can capture the move after spread, fees, and latency.

| CKS statistic | Documented result | Correct interpretation for CRVUSDT |
|---|---:|---|
| Universe | 50 US stocks, 21 trading days in April 2010 [4] | Large equity sample, but short period and different market design |
| Time aggregation | 10 seconds [4] | OFI and return are measured over the same bin |
| OFI R-squared | 65% average [4] | Contemporaneous explanatory fit |
| Trade-imbalance R-squared | 32% average [4] | Quote events add information beyond trades |
| OFI excluding price-changing events | 35%-60% [4] | Part of headline fit is mechanical |
| Impact-depth relation | Impact is inversely related to market depth [4] | Normalize or condition OFI by contemporaneous depth |

The practical replication is therefore not `future_return[t:t+60] ~ OFI[t:t+60]`. It is `future_return[t:t+h] ~ OFI[<=t]`, with the feature frozen before the target begins. A same-window regression can be retained as a recorder sanity check, but it must be labeled **price-impact reconstruction**, not alpha.

**Decision-ready insight:** If your reconstructed CRVUSDT same-window R-squared is much lower than the CKS range, first investigate data loss, wrong event signs, and depth normalization. If it is high, that still says nothing about tradability until the feature is strictly lagged.

## Multi-Level and Deep OFI, 2019-2026: Depth Helps, but Lead Time Remains Short

### Xu-Gould-Howison MLOFI: six stocks, ten levels, regularized

The MLOFI extension defines a vector of order-flow changes across book levels; at one level it reduces to ordinary OFI [6]. Its case study uses event-by-event LOBSTER data for AMZN, TSLA, NFLX, ORCL, CSCO, and MU during 2016, with 10-second observations fitted inside 30-minute windows [6].

At ten levels, adjusted R-squared is approximately 0.60-0.65 for AMZN and TSLA, 0.85-0.90 for NFLX, and close to 1 for ORCL, CSCO, and MU [6]. Again, these are same-interval price-impact relationships. The more useful result is that, on held-out observations, ten-level MLOFI reduces RMSE relative to L1 OFI in every studied stock. OLS improvement is about 60%-70% for large-tick and 5%-35% for small-tick names; Ridge improvement is about 65%-75% and 15%-30%, respectively [6].

Depth levels are highly correlated, making unconstrained OLS coefficients unstable [6]. Ridge cross-validation reduces overfitting; for AMZN and TSLA, OLS test RMSE starts increasing after roughly five levels, whereas Ridge continues improving [6]. For CRVUSDT, this argues for a small regularized MLOFI vector, not dozens of freely estimated level coefficients.

### GOFI and Deep OFI: impressive fits, narrow forecasting horizon

Su, Sun, Li, and Yuan's 2021 generalized OFI study addresses non-minimum quote changes using Chinese equity snapshots sampled every three seconds. Across ten CSI 500 stocks, its reported out-of-sample R-squared values are 32.89%, 38.13%, and 42.57% for ordinary OFI at 30 seconds, one minute, and five minutes; log-GOFI reports 83.57%, 85.37%, and 86.01% [16]. These are striking price-impact fits, but the documented target is the corresponding mid-price change and the evidence does not establish an executable lead-lag strategy [16].

Kolm, Turiel, and Westray's 2023 Deep OFI paper is the clearer forecasting extension. It studies forward high-frequency returns for 115 Nasdaq stocks and finds that neural models trained on stationary order-flow inputs outperform most models trained on raw book states [15]. Yet the effective stock-specific forecast horizon is only about **two average price changes**, and the available paper text reports neither a net-cost trading result nor a numerical OOS R-squared suitable for direct comparison [15].

| Extension | Market and representation | Target and horizon | Main documented result | Tradability limitation |
|---|---|---|---|---|
| MLOFI, first released 2019 | Six Nasdaq stocks, event data, 10 levels | Same-bin 10-second mid-price change | OOS RMSE improvement of 5%-75%, depending on tick regime and estimator [6] | Not a forward PnL test |
| Generalized/log-GOFI, 2021 | Ten CSI 500 stocks, 3-second snapshots | 30-second to 5-minute mid-price change | Log-GOFI OOS R-squared of 83.57%-86.01% [16] | Lead-lag executability and costs are not established |
| Deep OFI, 2023 | 115 Nasdaq stocks, granular order flow | Forward high-frequency return | Stationary flow inputs outperform most raw-book models [15] | Effective horizon is about two price changes; no net-cost result [15] |
| State-dependent L2, 2026 | BTCUSDT and ETHUSDT perps, top-20 book plus trades | 1- and 5-minute post-event liquidity state | Flow adds conditionally, especially ETH in stressed states [20] | Target is liquidity classification, not return or PnL [20] |

**Decision-ready insight:** Multi-level features deserve one regularized benchmark. They do not justify a deep model by default. The evidence favors stationary flow features and shallow regularization, while the useful horizon remains extremely short.

## Crypto Evidence, 2021-2026: Positive Signal, Negative Net Economics

The crypto literature is materially thinner than the equity literature and often changes the meaning of "OFI." Some papers use CKS quote changes; others use top-of-book state imbalance, taker buy-minus-sell volume, VPIN, or generic global order flow. These are not interchangeable.

### Cestari et al.: promising direction prediction, omitted fees

A 2023 Hawkes study uses 1,615,982 Bitfinex LOB records for **USDT/USD spot**, not a Bitcoin or perpetual contract. Records have at least one-second resolution and depth through 50 levels [13]. A base-imbalance feature from levels 1 and 10 is combined with a Hawkes event-timing forecast to predict the sign of the next return over a five-second window [13].

The method reportedly beats naive and moving-average sign benchmarks and approaches an oracle in short simulations, but the extracted paper does not provide a usable numerical hit rate. More importantly, every signal triggers a $10,000 long or short and transaction fees are omitted [13]. The paper itself lists fee omission and event-matching approximations as limitations [13]. This is evidence of predictability, not net alpha.

### Pindza: the most relevant cost-aware failure case

The closest located test to your question is Pindza's 2026 study of BTC, ETH, SOL, AVAX, LINK, and DOT on Binance spot and perpetual futures. It uses 3,417,972 one-minute observations and predicts five-minute forward returns [21]. Its OFI is a 30-minute rolling taker-buy-minus-sell-volume feature, not CKS quote OFI [21].

On a chronological holdout, LightGBM falls from 35.9% in-sample R-squared to **-28.8% OOS**. Under purged walk-forward validation, OLS microstructure features obtain **1.23% incremental OOS R-squared**, while LightGBM produces **-10.94%** [21]. OFI ranks only tenth in stability selection, behind features including spread, volatility, momentum, trade intensity, and VPIN [21].

The study assumes 2 bps maker and 5 bps taker fees per futures side, adds half-spread slippage, and observes 124-204 times notional daily two-way turnover. Every net Sharpe is severely negative; the futures values range from -10.68 to -18.42 [21]. Queue position, funding, and latency are omitted, so the realistic result could be worse [21].

| Crypto study | Instrument and frequency | Forward result | Costs included? | Relevance to CRVUSDT |
|---|---|---|---|---|
| Cestari et al., 2023 | Bitfinex USDT/USD spot, event records with at least 1-second resolution | Next-return sign over a 5-second Hawkes window; qualitative improvement [13] | No [13] | Low: different asset, venue, and no fees |
| Easley et al., 2024 | Binance BTC, ETH, XRP, SOL, ADA, 1-minute bars | Aggregate accuracy about 0.53 for next-day changes in market statistics, not returns [19] | No trading test reported | Context for weak microstructure predictability, not OFI alpha |
| Pindza, 2026 | Six Binance assets, spot and perps, 1-minute bars | OLS incremental OOS R-squared 1.23%; LightGBM -10.94% [21] | Yes: fees and spread slippage | Highest relevance, but OFI is trade-volume based and net results fail |
| Jeon, 2026 | BTCUSDT and ETHUSDT perps, top-20 book sampled once per minute | Flow improves a liquidity-state score by 0.010 pooled; ETH drives the gain [20] | No return/PnL test [20] | Supports conditional use, not tradable return alpha |

There is therefore **no documented answer that CKS OFI survives costs on small-cap perps**. Absence of evidence is not proof that the signal fails on CRVUSDT, but it eliminates any defensible prior that the lane should work simply because equities show high R-squared.

**Decision-ready insight:** Use the literature to set a skeptical prior: expect low-single-digit or negative OOS R-squared, rapid decay, and a high probability that turnover consumes the gross edge.

## Sampling Architecture for a 100 ms Binance Recorder

Your recorder can support a valid experiment, but only if "100 ms L2" means a sequence-checked local book rather than independently sampled partial snapshots.

Binance's USD-M diff-depth stream offers 100, 250, or 500 ms updates and includes first, final, and prior final update identifiers (`U`, `u`, and `pu`) [24]. Correct reconstruction buffers diff events, obtains a REST snapshot, finds the event bridging the snapshot's `lastUpdateId`, then requires every new `pu` to equal the preceding `u`; otherwise the book must be reinitialized [23]. Quantities are absolute, not deltas [23].

The partial-depth stream exposes only the top 5, 10, or 20 levels and excludes RPI orders [25]. It is useful for state imbalance but is inferior for CKS flow because multiple additions, cancellations, and repricings can occur between observations and collapse into one net state change. Binance's aggregate trade stream also updates every 100 ms, combining fills with the same price and taking side [22]. It supports taker-flow imbalance, but it is not a substitute for quote-driven OFI.

| Input | What it measures | Best use | Main failure mode |
|---|---|---|---|
| Sequence-checked diff L2 | Quote additions, cancellations, executions, and repricing batches | Primary CKS L1 OFI and regularized MLOFI | Gaps or reconnects create fictitious flows unless the book is reset |
| Partial top-5/10/20 depth | Periodic displayed book state | State imbalance, spread, depth, slope, stress regime | Misses the path between snapshots; excludes RPI orders [25] |
| `aggTrade` tape | Aggressor fills grouped every 100 ms | Taker imbalance, CVD, trade intensity, confirmation | Same-price/same-side fills are aggregated; quotes and cancellations are absent [22] |
| 1-second bars | Coarse price/volume state | Cheap baseline and slower interaction variables | Erases event ordering and much of the short-horizon edge |
| 10-60 second feature windows | Aggregated pressure | Stable model input and your pre-registered 60-second test | Longer windows mix signal decay, reaction, and possible reversal |

Recommended construction is dual-channel:

1. Build L1 CKS OFI and levels 1-5 MLOFI from the reconstructed diff stream.
2. Build signed taker imbalance separately from `aggTrade`, using the maker flag consistently.
3. Retain state features such as spread, top-level depth, book slope, open interest, funding, and long/short ratio. Lag every slower field by its actual exchange timestamp; never backfill a value into an earlier feature window.
4. Aggregate event contributions into right-closed 100 ms, 1-second, 10-second, and 60-second windows. Keep 60 seconds as the registered primary window; use the others only as labeled robustness diagnostics.
5. Normalize OFI by contemporaneous depth or rolling volatility, then z-score using training-history information only.

**Decision-ready insight:** Do not choose trade tape versus L2. Maintain both as distinct variables. Quote OFI measures displayed liquidity flow; taker imbalance measures executed pressure. Their agreement and divergence are potentially more informative than either alone.

## Why Naive OFI Underperforms Paper R-squared

The first reason is target mismatch. Same-bin OFI contains events that move the price inside that bin, whereas a production signal acts only after those events have been received. Moving the return window one step forward removes both mechanical fit and part of the genuinely fast information.

The second is under-resolved order-book activity. Bonart and Gould document algorithmic cancellation and replenishment responses that begin within microseconds and continue through roughly 316 ms after a market order; the depleted queue is restored after about three seconds [17]. A 100 ms feed can observe the broad reaction but not its internal sequence. Independent snapshots may see only the final net change.

The third is execution. Gould and Bonart's one-tick queue-imbalance study obtains AUC around **0.7-0.8 for large-tick stocks** but only **0.6-0.65 for small-tick stocks** [18]. Its probabilistic error reduction is about 20%-30% for large-tick and 2%-6% for small-tick stocks [18]. Even those results predict the next mid-price direction, not whether a passive order at your queue position fills before an adverse move.

| Pitfall | Why backtest fit inflates | Required control |
|---|---|---|
| Same-window leakage | OFI includes the price-changing event | Freeze features before target start; report contemporaneous and predictive tests separately |
| Sequence gaps | A missing update appears as a large add/cancel event | Enforce `pu == previous u`; invalidate windows spanning resets [23] |
| Snapshot aliasing | Opposing events cancel within a 100 ms snapshot interval | Derive flow from diff events, not state snapshots |
| Cross-level collinearity | Adjacent MLOFI levels describe similar activity | Ridge or PCA fitted only on training folds [6] |
| Hidden liquidity and RPI exclusion | Displayed depth is not total executable liquidity | Treat depth as a noisy proxy; partial streams exclude RPI orders [25] |
| Queue-position optimism | A correct direction forecast does not guarantee a fill | Replay queue ahead, cancellations, partial fills, and adverse selection |
| Taker/maker confusion | A maker backtest may assume fills that require crossing | Run separate taker, maker-best-case, and conservative maker scenarios |
| Overlapping labels | 60-second targets sampled every second are highly dependent | Purge/embargo folds and use block-based confidence intervals |
| Nonstationarity | Depth, tick regime, volatility, and participants change | Walk-forward estimation and regime-stratified reporting |
| Turnover blindness | Tiny gross edge is repeatedly taxed | Charge fees, half/full spread, impact, funding, and missed-fill opportunity cost |

The Pindza case demonstrates the combined effect: a flexible model shows 35.9% in-sample R-squared but -28.8% OOS, while the modest 1.23% OLS OOS gain is overwhelmed by costs [21]. More model complexity is not the obvious remedy.

**Decision-ready insight:** Your first implementation benchmark should be a linear or Ridge model with strict timestamps and a conservative execution simulator. If this cannot produce stable net value, a deeper model will probably amplify overfit rather than rescue the lane.

## OFI as a Conditioning Variable: Gating Beats Blind Addition Only If Pre-Specified

There is no located study directly validating a candle-pattern x CKS-OFI interaction on crypto perpetuals. Your exact ALL_DOWN x 60-second zOFI hypothesis is novel relative to the evidence found. It should remain a pre-registered test, not be presented as literature replication.

The closest supportive case is Jeon's 2026 BTCUSDT/ETHUSDT perpetual study. A nonlinear L2-shape model first predicts post-announcement liquidity state. Adding pooled order flow improves its proper score by 0.010 at both one and five minutes [20]. The increment is almost absent for BTC but reaches 0.020 and 0.016 for ETH; under stressed ETH liquidity it rises to 0.038 and 0.030 [20]. This demonstrates **state dependence and complementarity**, although the target is liquidity stress, not return.

Pindza's model provides a second caution. OFI enters alongside spread, volatility, momentum, intensity, and toxicity measures, but ranks tenth in stability selection and does not rescue net trading performance [21]. Deep OFI likewise finds that forecastability varies with stock-level microstructure characteristics [15]. Together, these studies favor treating OFI as one conditional input rather than an autonomous trade trigger.

For ALL_DOWN, use a nested design:

```text
M0: future_return ~ controls + ALL_DOWN
M1: future_return ~ controls + ALL_DOWN + zOFI
M2: future_return ~ controls + ALL_DOWN + zOFI + ALL_DOWN*zOFI
```

`M2` is preferable to immediately imposing a hard gate because it separately identifies the OFI main effect and the interaction. The registered interaction coefficient and its out-of-sample contribution should be the primary statistic. A hard trading gate can then be learned only within training folds and evaluated once on untouched data.

Mechanistically, an ALL_DOWN path with negative OFI may represent continuation, while ALL_DOWN with positive OFI may represent absorption or exhaustion. That is a hypothesis, not an established empirical law. If your preregistration specifies one direction, keep the opposite case as a secondary diagnostic and correct for multiple testing.

| Combination | Benefit | Risk | Recommended role |
|---|---|---|---|
| Additive OFI | Uses information on every observation | Dilutes state-specific effects and increases turnover | Baseline M1 |
| Explicit interaction | Directly tests whether OFI changes ALL_DOWN's conditional expectation | Needs enough ALL_DOWN observations | Primary registered M2 |
| Hard gate | Can raise average move and reduce fee-paying trades | Threshold mining and low sample size | Economic policy after M2 succeeds |
| Divergence gate | Tests absorption/reversal mechanism | Easy to invent after seeing results | Secondary only unless pre-registered |
| State-conditioned gate | Restricts trades by spread, depth, volatility, OI, or funding state | More parameters and multiple comparisons | Later validation, not first pass |

**Decision-ready insight:** Continue with the interaction lane, not an OFI-only strategy. Use the full interaction regression for inference; use hard gating only as a downstream execution rule if the interaction is stable and monotonic.

## A Pre-Registered CRVUSDT Go/No-Go Test

### 1. Data-integrity gate

Reject every observation window spanning a depth-stream gap, reconnect, snapshot reset, timestamp reversal, or unexplained book-crossing state. Log exchange event time, transaction time, local receipt time, `U`, `u`, and `pu`. The first audit should reconcile aggregate trade IDs and report the fraction of time lost to resets, rather than silently repairing it.

### 2. Feature and target gate

Keep your registered 60-second z-scored OFI and ALL_DOWN interaction unchanged for the primary result. Compute these additional controls without changing the primary hypothesis:

- L1 quote OFI, levels 1-5 Ridge MLOFI, and taker-volume imbalance as separate features.
- Spread, depth, realized volatility, trade intensity, and recent return.
- Open interest, funding, and long/short ratios lagged to actual availability.
- Mid-to-mid forward returns at the registered horizon. Mark-price and executable bid/ask returns should be secondary economic labels.

Fit on chronological folds. Use a purge at least as long as the longest target horizon and an embargo long enough to prevent rolling-feature overlap. Pindza's study used five-minute purges and a 60-minute embargo for a five-minute target [21]; your exact settings should follow your own feature and target overlap.

### 3. Statistical gate

Report:

- Incremental OOS R-squared relative to a constant/random-walk forecast and relative to the ALL_DOWN-only model.
- Change in MAE/RMSE, sign balanced accuracy, AUC, Brier score, and calibration.
- The OOS interaction coefficient by fold, month, spread regime, and volatility regime.
- Stationary-block or day-clustered confidence intervals.

A realistic research threshold is:

| Incremental result versus ALL_DOWN-only baseline | Lane decision |
|---|---|
| OOS R-squared <= 0 or sign uplift <= 0 | Kill OFI lane |
| OOS R-squared 0%-1% or uplift below 2 points | Archive as descriptive; no new infrastructure |
| OOS R-squared 1%-2% or stable 2-3 point uplift | Continue only if net-cost test is positive |
| OOS R-squared above 2%, lower confidence bound above 0, stable across folds | Strong enough to justify execution research, not yet live trading |

These are decision thresholds, not universal laws. The 1%-2% range is intentionally anchored near the **1.23%** linear OOS gain in the most relevant cost-aware crypto study, which still failed economically [21].

For rough sample planning, detecting a 3 percentage-point hit-rate difference around 50% requires about 1,100 independent observations for a simple two-sided 95% interval; a 2-point difference requires about 2,400. Overlapping 60-second labels reduce effective sample size, so use block inference rather than raw signal count.

### 4. Economic gate

For approximately symmetric gross winning and losing moves of magnitude `M` bps and all-in round-trip cost `C` bps:

```text
break-even hit rate = (1 + C/M) / 2
```

| Gross move M | All-in cost C | Break-even hit rate |
|---:|---:|---:|
| 10 bps | 4 bps | 70.0% |
| 10 bps | 10 bps | 100.0% |
| 20 bps | 4 bps | 60.0% |
| 20 bps | 10 bps | 75.0% |
| 30 bps | 4 bps | 56.7% |
| 30 bps | 10 bps | 66.7% |

Use your actual fee tier. Add spread, slippage, impact, funding, and missed/partial fills to `C`; do not use fee alone. This table also shows why a seemingly attractive 53%-55% hit rate can be economically worthless at short horizons.

Require all of the following before deployment:

1. Positive net expectancy in each of at least two later walk-forward folds.
2. Lower confidence bound on total net expectancy above zero.
3. Gross expected edge at least **1.5 times** modeled all-in cost as a safety buffer.
4. Positive results under taker execution and a conservative maker queue simulation, or an explicit decision to use only the surviving mode.
5. No dependence on one volatility spike, one month, or a handful of extreme signals.
6. Shadow-live results that reproduce backtest feature values and fill assumptions.

**Decision-ready insight:** A statistically positive interaction is necessary but insufficient. For this lane, net expectancy and robustness must overrule R-squared and hit rate.

## Synthesis

The major strands answer different questions and should not be combined into one headline performance number.

| Strand | Mechanism | Scope | Evidence base | Horizon | Main trade-off |
|---|---|---|---|---|---|
| CKS L1 OFI | Net best-quote additions, cancellations, and executions move the current mid | 50 US equities | Strong contemporaneous linear fit | Same 10-second bin | High explanatory power, minimal proof of forecastability |
| MLOFI/GOFI | Deeper levels and flexible price moves describe liquidity pressure more completely | Small equity samples | Large R-squared or RMSE gains | Same or corresponding short interval | Better fit, more collinearity and overfitting risk |
| Deep OFI | Stationary flow history forecasts near-future returns | 115 Nasdaq stocks | Forward prediction with cross-sectional variation | About two price changes effectively | Genuine forecast, very short life and no demonstrated net PnL |
| Queue imbalance | Current queue asymmetry predicts next price direction | Ten Nasdaq stocks | AUC 0.6-0.8 depending on tick regime [18] | One mid-price move | Direction does not equal executable profit |
| Crypto bar-level microstructure | Flow combines with spread, volatility, momentum, and toxicity | Six Binance majors, spot and perps | 1.23% linear OOS R-squared; negative net Sharpe [21] | Five minutes | Weak gross signal overwhelmed by turnover and costs |
| State-conditioned perpetual flow | Order flow adds information after L2 state and shape | BTCUSDT and ETHUSDT | Conditional proper-score gains [20] | One to five minutes | Supports gating, but target is liquidity state rather than return |

Three tensions matter. First, deeper data raises contemporaneous fit while execution lead time remains tiny. Second, a more flexible model can look much better in sample and much worse OOS, as the Pindza LightGBM result demonstrates [21]. Third, smaller or stressed markets may make imbalance more informative, but they also impose wider spreads, thinner queues, more impact, and less reliable passive fills. That final proposition is a risk hypothesis to test on CRVUSDT, not a documented small-cap-perp result.

For your setup, the literature's most defensible translation is:

- The 100 ms diff stream is valuable for reconstructing flow, not necessarily for trading every 100 ms.
- Aggregate to the registered 60-second state, but preserve event-level components so you can measure how much signal decays before the candle completes.
- Compare quote OFI with taker flow. Do not merge them under one name.
- Make ALL_DOWN x OFI the hypothesis and OFI-only the control.
- Start with linear/Ridge models. The literature does not justify paying a complexity tax before they pass.
- Let realized net edge decide whether the recorder and extractor deserve further maintenance.

## VERDICT: Limited Go for Validation, No-Go for Expansion

### Decision

**GO** for exactly one bounded, pre-registered, low-compute CRVUSDT validation cycle now that alignment is fixed.

**NO-GO** for additional infrastructure, deep models, multi-symbol rollout, or live taker deployment unless the test clears all data, statistical, and economic gates.

### Confidence by conclusion

| Conclusion | Confidence | Reason |
|---|---|---|
| The original 65% CKS R-squared is contemporaneous, not tradable forecast R-squared | **High** | Explicit paper design and robustness test [4] |
| Multi-level OFI can improve short-horizon price-impact fit | **High** | Consistent MLOFI held-out RMSE gains across six stocks [6] |
| Useful forward OFI information decays within a few price events | **Moderate-high** | Deep OFI and one-tick queue evidence [15][18] |
| OFI is more defensible as a conditioned feature than a standalone trigger | **Moderate-high** | Crypto state-dependent and multifeature evidence [20][21] |
| Published evidence proves net OFI alpha on small-cap crypto perps | **High confidence that it does not** | No direct fee-surviving study was located; the closest cost-aware evidence is negative |
| CRVUSDT will fail | **Low** | No direct CRVUSDT study; only your clean walk-forward test can answer it |
| Proposed 1%-2% OOS R-squared and 2-3 point uplift hurdles are appropriate | **Moderate** | Practical decision thresholds anchored to the closest crypto evidence, not universal constants |

The lane earns further compute only if its interaction adds stable OOS information **and** produces positive conservative net expectancy. If either fails, stop. The literature does not support trying to engineer your way from a failed linear interaction test to a deep OFI strategy.

## References

1. *Order Flow - Trading Strategy documentation*. https://tradingstrategy.ai/docs/learn/order-flow.html
2. *Deep Order Flow Imbalance: Extracting Alpha at Multiple ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3900141
3. *Multi-Level Order-Flow Imbalance in a Limit Order Book*. https://arxiv.org/abs/1907.06230
4. *The price impact of order book events*. http://arxiv.org/pdf/1011.6402
5. *Deep order flow imbalance: Extracting alpha at multiple ...*. http://onlinelibrary.wiley.com/doi/full/10.1111/mafi.12413
6. *Multi-Level Order-Flow Imbalance in a Limit Order Book*. http://arxiv.org/pdf/1907.06230
7. *The Price Impact of Generalized Order Flow Imbalance*. https://arxiv.org/abs/2112.02947
8. *Order Flow Analysis of Cryptocurrency Markets*. https://medium.com/%40eliquinox/order-flow-analysis-of-cryptocurrency-markets-b479a0216ad8
9. *Order-Flow Imbalance and Short-Horizon Return Predictability ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6938742
10. *btc-order-flow-imbalance/README.md at main - GitHub*. https://github.com/diyag0809/btc-order-flow-imbalance/blob/main/README.md
11. *Order flow and cryptocurrency returns - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1386418126000029
12. *High-frequency dynamics of Bitcoin futures*. https://www.sciencedirect.com/science/article/pii/S2214845025001188
13. *Hawkes-based cryptocurrencyforecasting via Limit OrderBook data*. https://arxiv.org/pdf/2312.16190
14. *The short-term predictability of returns in order book ...*. https://www.sciencedirect.com/science/article/pii/S0169207024000062
15. *Deep order flow imbalance: Extracting alpha at multiple horizons from the limit order book - Kolm - 2023 - Mathematical Finance - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/pdf/10.1111/mafi.12413
16. *<4D6963726F736F667420576F7264202D20CAFDD7D6BEADBCC3BBE1D2E9B2DDB8E5A3A8D3A2CEC42BB8F1CABDA3A9>*. https://arxiv.org/pdf/2112.02947
17. *Latency and Liquidity Provision in a Limit Order Book*. https://arxiv.org/pdf/1511.04116
18. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book*. http://arxiv.org/pdf/1512.03492
19. *stoye.economics.cornell.edu*. https://stoye.economics.cornell.edu/docs/Easley_ssrn-4814346.pdf
20. *When Does Order Flow Matter? State-Dependent L2 Liquidity-State Transitions in Crypto Futures*. https://arxiv.org/html/2607.09230v1
21. *Microstructure alpha: hierarchical learning and cross-asset transfer in cryptocurrency markets*. https://www.frontiersin.org/journals/blockchain/articles/10.3389/fbloc.2026.1811716/pdf
22. *Aggregate Trade Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Aggregate-Trade-Streams
23. *How To Manage A Local Order Book Correctly | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/How-to-manage-a-local-order-book-correctly
24. *Diff Book Depth Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Diff-Book-Depth-Streams
25. *Partial Book Depth Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Partial-Book-Depth-Streams
