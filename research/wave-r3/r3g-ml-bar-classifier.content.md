# Can Supervised ML Clear CRV's 15-Minute Cost Floor?

## Executive Summary

- **Production Decision**: The lane has only **38,400 nominal bars in 400 days**, a **6 bp modeled round-trip floor**, no historical L2 book, a delayed REST entry, and a net target of only **2-5 bp per played bar**. Published, reasonably honest 15-minute crypto classifiers generally find weak directional structure near **53-54%**, while a broad 183-pair study finds mean AUC **0.531** but only about **1.3 bp gross edge per trade**, with no pair clearing even a 5 bp cost band [21]. -> **REJECT production ML as the lane's optimizer now; ADOPT the eight rule families plus a locked parameter sweep, while running one shallow boosted-tree model only in shadow mode. Confidence: 87%.**

- **Correct ML Role**: Raw next-close direction is not the economic question. The model must estimate whether a long or short entered at the **actual +12-second fill** reaches its profit barrier before its stop and before forced bar-close liquidation. This is a first-touch, triple-barrier-style problem: the established method uses upper, lower, and vertical barriers [22], and meta-labeling asks a secondary model whether a primary side signal should be acted upon [22]. -> **ADOPT an MFE/MAE first-touch meta-label or direct expected-payoff target; REJECT a generic up/down close label as the promotion target. Confidence: 97%.**

- **Economics Before Accuracy**: With symmetric correct/wrong move magnitude `m`, hit rate `p`, and cost `C=0.06%`, expected net return is `(2p-1)m-C`. At **55%**, this becomes `0.10m-0.06%`, so break-even requires `m > 0.60%`. Substituting the supplied **0.849% average high-low range** gives `0.0849%-0.06%=+0.0249%`, but that is only an optimistic bound because high-low range is not an executable open-to-TP gain in the predicted direction. -> **REJECT 55% accuracy as a sufficient criterion; optimize realized net expectancy and calibration by payoff bucket. Confidence: 99%.**

- **Oracle Reality Check**: Your **0.345% net oracle** is **$0.345 per $100 bar**. A real system capturing **2% of oracle** earns `0.345% x 0.02 = 0.0069%`, or **$0.0069 per bar**. Your **0.02-0.05%** target requires capturing **5.80-14.49% of oracle**, which is **2.90-7.25 times** the supplied 2%-of-oracle baseline. -> Treat the target as a difficult research hurdle, not the expected output of a large optimizer.

- **Boosting Versus Deep Learning**: In a matched minute-horizon Bitcoin study, 15-minute accuracy was **53.7282% for gradient boosting**, **53.6490% for GRU**, **53.1967% for LSTM**, and **53.7863% for an ensemble** [30]. The deep models did not establish a meaningful 15-minute advantage, and all methods became negative under that paper's 30 bp round-trip assumption [30]. -> If an ML candidate is built, **ADOPT one shallow GBDT plus regularized logistic regression as the mandatory baseline; REJECT LSTM, TCN, and transformer production work at this sample size. Confidence: 94%.**

- **Data-Advantage Penalty**: Stronger high-frequency results mostly use information you do not possess. A Binance study reconstructed millisecond L2 books, used the top 20 bid and ask levels and 64 recent snapshots, and reached **59.03%** accuracy at its shortest 300-500 ms horizon [24]. Equity evidence likewise places L2 order-flow and volume models in the superior set **84-89%** of the time, versus **11-22%** for several L1 variants [4]. -> Do not transfer L2 performance to bar-only CRV; treat it as evidence that the omitted state is important.

- **Leakage Claim Audit**: Leakage is severe, but the requested blanket statement that non-purged folds add **5-15 accuracy points** is not supported by the finance evidence retrieved. A controlled financial benchmark reports enormous **Sharpe**, not accuracy, inflation from centered windows and execution misalignment; for US LightGBM at a five-day horizon the leakage gains were **20.11** and **22.83 Sharpe units** [32]. A documented **5.2-point** random-versus-chronological accuracy gap came from an academic graph node-classification task, not crypto [17]. -> **REJECT quoting 5-15 points as a crypto fact; report the matched metric and domain instead. Confidence: 96%.**

- **Validation Geometry**: Exactly **96 bars/day x 365 = 35,040 bars/year**, not 38,000; **96 x 400 = 38,400** for the supplied 400-day pull. A defensible fixed design is 184 days initial training, then eleven blocks each containing a one-day boundary gap and 15 scored days, followed by a never-touched 40-day final holdout. -> **ADOPT this or an equally predeclared expanding-window design; require 10/11 positive folds, `t > 2.228`, the 20% plateau, PBO <=5%, DSR, and a final untouched holdout. Confidence: 95%.**

- **Iteration Discipline**: Internal boosting rounds are numerical optimization, not hundreds of thousands of independent discoveries. Every feature set, label, threshold, model family, cost assumption, fold geometry, and post-result tweak that a human inspects is a research trial. DSR explicitly adjusts a probabilistic Sharpe threshold for multiple trials and non-normal returns [2], while PBO asks whether the in-sample winner falls below the out-of-sample median [15]. -> Maintain the trial ledger from birth; refresh no more than monthly, and count any result-informed redesign as a new trial.

- **Drift And Operations**: CUSUM is designed to accumulate small, persistent departures from a benchmark and can detect small changes quickly [38]. Yet a drift alarm cannot repair an entry-timestamp mismatch: a signal submitted around **+12 seconds** is not a literal bar-open trade. -> **ADOPT separate CUSUMs for played-bar hit rate, calendar green rate, play rate, and net payoff, while backtesting the actual +12-second decision and fill. Reject any backtest that fills at the official open after using information observed after that open. Confidence: 98%.**

- **Six-Month Gate**: Six 30-day months add **17,280 bars**, but their greater value is a clean, as-of record of feature availability, signal timestamps, order acknowledgements, fills, intrabar trade paths, fees, forced exits, and failures. -> **ADOPT shadow ML now and reconsider production only after at least six months of this bar log. Whether the locked shallow model then beats all eight rule families by enough to clear the promotion bar is UNKNOWN. Confidence that it remains unknown today: 91%.**

## 1. The Decision Is Bar Selection, Not Generic Direction Forecasting

The narrow decision is whether supervised learning can choose CRVUSDT 15-minute perp bars better than the eight existing rule families, after the actual execution convention and the supplied 6 bp cost floor. It is not whether some neural network can obtain an accuracy above 50%. It is not whether an optimizer can run hundreds of thousands of gradient steps. It is not whether a paper reports a statistically significant AUC. The only useful comparison is synchronized net P&L on exactly the same candidate bars, entries, exits, costs, and walk-forward folds.

I therefore treat your measured values as premises: **0.345% net oracle**, **2% typical oracle capture**, **64.4% of bars with high-low range at least 0.6%**, **0.849% average range**, and a desired **+0.02% to +0.05% net per played bar**. These are not literature estimates and should not be replaced by generic crypto averages. External citations below support the method, benchmark effect sizes, and limitations; your own figures drive the arithmetic.

The deployable action set is also narrower than a three-class market forecast. For each new bar the system may choose long, short, or abstain. If it plays, it enters using a marketable order from a home Linux laptop over REST, attempts an intrabar TP, and otherwise liquidates at bar close. It cannot monetize a correct forecast that develops after the forced close. It cannot use a one-hour edge without changing the mandate. It cannot use queue position, depth changes, cancellation flow, or a websocket event stream because those inputs are absent.

This distinction changes the learning problem. A direction classifier estimates something like `P(close > entry | X)`. Your strategy needs at least four conditional quantities:

1. `P(long TP first | X, actual entry)`;
2. `P(short TP first | X, actual entry)`;
3. the conditional loss if the TP is not reached and the bar is force-closed or stopped; and
4. whether either side's expected return exceeds **0.06% plus the desired margin**.

A classifier can rank bars well while selecting economically bad trades if its correct calls capture tiny moves and its wrong calls coincide with large adverse paths. The matched Bitcoin literature makes exactly this separation visible: a study found all tested models above 50% directional accuracy, yet emphasized that higher prediction accuracy need not yield better trading performance [30]. Its models were not trained directly to maximize trading performance [30].

**Decision-ready insight:** The proposed ML system should be defined as a cost-aware abstaining policy layered over exact first-touch labels. If it is instead defined as 15-minute close direction, even a successful experiment would answer the wrong question.

## 2. Your $100 Unit Economics, Worked From First Principles

### 2.1 Modeled cost per played bar

For **$100 notional**, your modeled entry side is:

`0.02% taker fee + 0.01% slippage = 0.03%`.

In dollars:

`$100 x 0.0002 = $0.020` taker fee,

`$100 x 0.0001 = $0.010` slippage,

so one side is:

`$0.020 + $0.010 = $0.030`.

There are two sides, entry and exit:

`2 x $0.030 = $0.060`.

Equivalently:

`2 x (0.02% + 0.01%) = 0.06%`.

That is **6 basis points** or **$0.06 per played bar**.

The observed DEMO commission range is **0.011-0.020% per side**. On $100, commission alone is therefore:

- low: `2 x $100 x 0.00011 = $0.022`;
- high: `2 x $100 x 0.00020 = $0.040`.

Adding the modeled one-basis-point slippage per side adds `$0.020` round trip. The corresponding observed-commission-plus-modeled-slip range is therefore:

- low: `$0.022 + $0.020 = $0.042`, or **4.2 bp**;
- high: `$0.040 + $0.020 = $0.060`, or **6.0 bp**.

This does not justify lowering the research floor to 4.2 bp. DEMO fees are inconsistent, and DEMO fills do not establish production slippage. Keep **6 bp** as the promotion floor and report sensitivity at 4, 6, 8, and 10 bp. A strategy that exists only at 4 bp is not robust enough for a target whose lower endpoint is 2 bp.

### 2.2 Gross edge required

Your desired net per played bar is **2-5 bp**. With a fixed 6 bp cost, the required gross expectancy is:

- low target: `0.02% + 0.06% = 0.08%`, or **8 bp**;
- high target: `0.05% + 0.06% = 0.11%`, or **11 bp**.

On $100, the gross expected value must therefore be **$0.08-$0.11**, of which **$0.06** is consumed by modeled execution and **$0.02-$0.05** remains.

A one-basis-point execution error is `$0.01`. That is **50% of the 2 bp target** and **20% of the 5 bp target**. A two-basis-point error erases the entire low target. A five-basis-point error erases the high target. This is why the laptop, polling, order timing, and fill reconstruction are part of the model, not operational trivia.

### 2.3 Play-rate scaling

At 15-minute frequency there are:

`4 bars/hour x 24 hours/day = 96 bars/day`.

If the model's play rate is `a`, then played bars per day are `96a`. If its net expectancy per played bar is 2-5 bp on $100, idealized expected dollars per day are:

`96a x $0.02` through `96a x $0.05`.

| Play rate | Plays/day | Net/day at 2 bp | Net/day at 5 bp |
|---:|---:|---:|---:|
| 10% | 9.6 | $0.192 | $0.480 |
| 20% | 19.2 | $0.384 | $0.960 |
| 50% | 48.0 | $0.960 | $2.400 |
| 100% | 96.0 | $1.920 | $4.800 |

These are expectations, not promised cash flows, and they assume fixed $100 notional rather than compounding. They show why both dials must be published. A high per-play edge at 5% play rate can have less calendar value than a smaller robust edge at 30% play rate. Conversely, maximizing calendar green count can destroy per-play expectancy.

**Decision-ready insight:** Preserve the 6 bp floor and require at least 8-11 bp gross expected return. Any model comparison that ignores one or two basis points of timestamp or fill error is too coarse for this lane.

## 3. Oracle, Range, And Target Arithmetic

### 3.1 The supplied oracle is much richer than the expected real system

Your perfect-hindsight, fee- and funding-corrected oracle earns approximately **0.345% net per bar**. On $100:

`$100 x 0.00345 = $0.345 per bar`.

If real systems capture **2% of oracle**, expected capture is:

`0.345% x 0.02 = 0.0069%`.

That is **0.69 bp**, or:

`$100 x 0.000069 = $0.0069 per bar`.

Your low target requires:

`0.02% / 0.345% = 0.057971 = 5.7971% of oracle`.

Your high target requires:

`0.05% / 0.345% = 0.144928 = 14.4928% of oracle`.

Relative to the 2%-capture premise:

- low target multiple: `5.7971% / 2% = 2.8986x`;
- high target multiple: `14.4928% / 2% = 7.2464x`.

Thus the honest target asks for roughly **2.9-7.25 times** the edge expected from the supplied real-system capture heuristic. That does not make it impossible. It does make a massive search dangerous: if the true attainable mean is around 0.69 bp, a search through enough variants can easily find a backtest showing 2-5 bp.

For scale, if every one of 96 daily bars could earn the 2%-oracle result at fixed $100 notional, expected daily profit would be:

`96 x $0.0069 = $0.6624`.

Over 365 days:

`35,040 x $0.0069 = $241.776`.

The all-bar target range would instead be:

- `35,040 x $0.02 = $700.80`;
- `35,040 x $0.05 = $1,752.00`.

Actual results scale by play rate and are much noisier than these deterministic products.

### 3.2 What the range statistics do and do not imply

You measured **64.4%** of 15-minute CRV bars with high-low range at least **0.6%**. At 96 bars/day that is:

`96 x 0.644 = 61.824 bars/day`.

This is a large opportunity set in a geometric sense. It is not a 64.4% achievable hit rate. A high-low range can lie mostly below the entry, mostly above it, or straddle both barriers in an order that makes the desired trade lose. The official bar open may differ from the fill around +12 seconds. A bar can have a 0.8% range while offering only 0.1% favorable excursion after the actual entry.

Because more than half of bars meet the 0.6% threshold, one limited statement follows: the median high-low range is at least **0.6%**. The exact median is not supplied. More importantly, neither the median absolute open-close move nor the median long/short MFE can be recovered from the average range and exceedance rate. Those medians must be computed from the 1-minute or trade path. Claiming them from the current inputs would be fabrication.

The average range is **0.849%**. The modeled cost consumes:

`0.06% / 0.849% = 0.070671 = 7.0671%` of average high-low range.

The net oracle captures:

`0.345% / 0.849% = 0.40636 = 40.636%` of average range.

The required gross edge of 0.08-0.11% is:

- `0.08% / 0.849% = 9.423%` of average range;
- `0.11% / 0.849% = 12.956%` of average range.

That sounds modest, but high-low range is a hindsight envelope. Capturing even 10% of the envelope consistently from a delayed one-sided entry can be demanding.

**Decision-ready insight:** The range data establishes opportunity, not predictability. Use it to stratify labels by volatility and liquidity, never as the payoff magnitude in a promotion calculation unless the actual entry-to-exit path supports that substitution.

## 4. Case Study: The Matched 15-Minute Published Record

The best direct architecture comparison found is Jaquart and coauthors' short-term Bitcoin prediction study. It uses minute observations from March 4 through December 10, 2019 and predicts 1-, 5-, 15-, and 60-minute directions using technical, blockchain, sentiment, interest, and other-asset features [30]. The model set includes GRU, LSTM, a feed-forward neural network, logistic regression, gradient boosting, random forest, and an ensemble [30].

Its 15-minute results are unusually relevant because they put tree boosting and recurrent networks on the same task:

| Model | 1-minute accuracy | 5-minute accuracy | 15-minute accuracy | 60-minute accuracy |
|---|---:|---:|---:|---:|
| GRU | 51.8411% | 52.4562% | **53.6490%** | 55.6653% |
| LSTM | 51.9286% | 52.4931% | **53.1967%** | 56.0067% |
| Feed-forward NN | 50.9438% | 52.1988% | **52.0820%** | 52.9587% |
| Logistic regression | 51.1272% | 51.7926% | **51.9595%** | 53.8552% |
| Gradient boosting | 51.1093% | 52.9268% | **53.7282%** | 55.7026% |
| Random forest | 51.1947% | 52.6662% | **53.4641%** | 55.6356% |
| Ensemble | 51.4626% | 52.6092% | **53.7863%** | 55.7579% |

The values come directly from the paper's model table [30]. At 15 minutes, the ensemble beats gradient boosting by only:

`53.7863% - 53.7282% = 0.0581 percentage point`.

Gradient boosting beats GRU by:

`53.7282% - 53.6490% = 0.0792 percentage point`.

GRU beats LSTM by:

`53.6490% - 53.1967% = 0.4523 percentage point`.

Those are not compelling deep-learning gains. The practical cluster is around 53.2-53.8%, and the simple logistic baseline is weaker. The paper concludes that recurrent networks or gradient boosting are the strongest methods depending on horizon [30]. That is evidence for using boosting as the nonlinear candidate, not evidence that an LSTM is necessary.

The evaluation deserves caution. The first five ninths of observations train the models, the next ninth tunes hyperparameters, and the last third tests them [30]. This is chronological and better than random shuffling, but the paper does not document the full purged, embargoed, repeated walk-forward protocol demanded here. It is one historical Bitcoin period, not CRVUSDT perps, and it has richer off-chain and cross-asset features than your base lane.

The economic result is still instructive. The authors close each position at the prediction horizon and separately calculate trading returns [30]. Despite statistically significant directional performance, all methods become negative when a **30 bp round-trip cost** is imposed [30]. Your cost is lower at 6 bp, so their economic rejection cannot simply be copied. But the study proves a central point: 53-56% accuracy can coexist with cost failure.

A second study sometimes cited for much larger numbers reports XGBoost mean accuracy of **67.2%**, but it uses daily Yahoo Finance data, forecasts next-day closes, and derives trading signals using rule thresholds rather than training the exact intraday decision [5]. It is not evidence for 67% on CRV 15-minute bars.

**Decision-ready insight:** The most comparable architecture record says shallow boosting is at least competitive with recurrent deep learning. It does not show that any family clears your 6 bp floor, and it gives no basis for spending the present data budget on a transformer.

## 5. Case Study: 183 Crypto Pairs Show Signal Without Tradable Edge

A newer matched-frequency study provides a cleaner estimate of how much bar-only 15-minute directional structure exists. It examines the 183 highest-volume Binance USDT spot pairs and 187 liquid US stocks and ETFs from January 1, 2025 through February 11, 2026 [21]. Each crypto bar is labeled by its open-to-close sign [21]. The primary model uses the previous 12 soft-clipped returns, with a constrained decaying kernel and an unconstrained AR(12) logit fitted in parallel [21].

The design is not identical to your first-touch target, but its discipline is valuable. It uses chronological training and validation, fixed model choices, multiple-testing control, moving-block bootstrap uncertainty, and a later frozen holdout [21]. Shuffled labels produced **0 significant results among 370 assets**, an important negative control [21].

The headline statistical effect is real but small:

- mean crypto AUC: **0.531**;
- **98%** of crypto pairs above 0.5;
- **90%**, or 164 of 183, significant after joint false-discovery control;
- stock mean AUC: **0.499**;
- crypto-stock gap: **+0.031**, with 95% confidence interval **+0.027 to +0.035** [21].

The authors then attack artifacts. Restricting the scoring to non-flat bars leaves crypto at **0.5200** versus stocks at **0.4985**, a **+0.022** gap [21]. Combining the non-flat restriction with a one-bar gap leaves crypto at **0.5093** versus **0.4980**, a **+0.011** gap with 95% confidence interval **+0.008 to +0.014** [21]. A simple one-lag version performs nearly as well as the 12-lag model, showing that most of the effect is immediate mean reversion rather than a rich long-memory pattern [21].

Most important for this lane, statistical prediction does not survive the cost comparison. Gross edge per trade peaks near **1.3 bp**. Not one of the 183 pairs clears a **5 bp** maker cost band at any threshold, and the median pair produces only **0.46 bp per trade** at a representative threshold [21]. Your floor is **6 bp**, before demanding another 2-5 bp net. A directly transferable 1.3 bp gross edge would produce:

`1.3 bp - 6 bp = -4.7 bp net`.

At $100 that is **-$0.047 per play**, not the desired +$0.02 to +$0.05.

There are limits. The universe is spot, not perpetual futures. CRV-specific conditional structure may differ. The target is open-close direction, not TP-first probability. Universe membership was ranked using volume measured after the main sample, which the authors identify as a degree of freedom [21]. Yet the evidence is more relevant than high-accuracy daily forecasting because it matches 15-minute crypto bars and evaluates gross edge against cost.

This study also undermines a simplistic claim about a weeks-to-months alpha half-life. Every focal coin-year since 2021 is significant, all 24 coin-years report AUC between **0.523 and 0.550**, and the sign coupling is negative in essentially every quarter [21]. The statistical reversal persisted for years. What failed was economic magnitude, not necessarily statistical persistence.

**Decision-ready insight:** A robust 15-minute direction effect can be genuine and still be several basis points too small. Your model should be judged by incremental net edge over the best rule, not by whether its AUC is statistically above 0.5.

## 6. Case Study: Why L2 Papers Must Be Haircut Heavily

The strongest short-horizon classification numbers usually come from order-book data. A 2025 Binance study reconstructs L2 at millisecond frequency, uses the top 20 bid and ask levels, creates 80 price and volume features per snapshot, and feeds the 64 most recent snapshots to each model [24]. That is a fundamentally different information set from 15-minute klines, aggregate public trades retrieved after the fact, funding, and open interest.

At the shortest 300-500 ms horizon, reported accuracies are:

| Model | Accuracy |
|---|---:|
| SVM | 56.40% |
| Ridge regression | 53.99% |
| Random forest | 58.66% |
| MLP | 56.21% |
| LSTM | 57.31% |
| ViT | 56.89% |
| DeepLOB | 57.66% |
| TransLOB | 58.84% |
| LiT | **59.03%** |

The full table reports LiT F1 of **58.99%** and accuracy of **59.03%** [24]. At longer sub-second windows the best accuracy rises, reaching **68.34%** in one 300-1000 ms setup [24]. These are classification metrics on thresholded mid-price changes, not user-executable returns after a 6 bp round trip. The paper uses time-series cross-validation, but it does not establish a cost-clearing CRV 15-minute strategy.

The architecture comparison is nevertheless useful. At the shortest horizon, LiT beats random forest by only:

`59.03% - 58.66% = 0.37 percentage point`.

It beats LSTM by:

`59.03% - 57.31% = 1.72 points`.

That is a modest improvement bought with dense L2 state, specialized architecture, and far more nominal observations. It does not imply that transformer capacity will manufacture missing order-book information from OHLCV.

An equity order-book study offers a more direct feature ablation. It distinguishes L1 best quotes, L2 all displayed levels, and L3 individual queue orders [4]. Across 55 weeks split into eleven five-week periods, it trains on four weeks and tests on the fifth [4]. At a 1% model-confidence threshold, the shares of predictable horizons in the superior model set were approximately:

| Representation/model | Superior-set frequency |
|---|---:|
| Benchmark | 0% |
| deepLOB using L1 | 11% |
| deep order flow using L1 | 22% |
| deepLOB using L2 | 11% |
| deep order flow using L2 | **89%** |
| deep volume using L2 | **84%** |
| deep volume using L3 | **86%** |

These figures show a large gain from L2 order-flow or volume representation, but no clear incremental benefit from L3 over L2 [4]. They also come with a crucial warning: the paper evaluates mid-to-mid returns that are not directly tradable, and real execution introduces spread, latency, market impact, and nonzero access time [4].

For CRV, the proper inference is not that ML cannot work without L2. It is that the literature's strongest deep-learning evidence embeds predictive state your lane lacks. Bar aggregates preserve realized price path, volume, taker share, and trade count, but lose queue imbalance, depth slope, cancellation pressure, replenishment, spread state, and event timing inside the polling interval.

**Decision-ready insight:** Apply a severe data-advantage haircut to deep LOB results. They justify starting a clean recorder for future research, not promoting a deep model trained on 38,400 bar rows today.

## 7. Leakage: What Is Documented And What Is Not

### 7.1 Three concrete failure modes for this lane

**Decision-time leakage** occurs if the backtest claims a bar-open entry but uses any part of that same bar to calculate the signal. For your implementation, a decision around +12 seconds cannot use the official 15-minute bar's final high, low, close, volume, or trade count. Even its first 12 seconds are unavailable at the literal open. A controlled financial benchmark defines a clean setup in which information available by day `t` close produces a trade at day `t+1` open [32]. It shows that chronological ordering alone is insufficient if feature timestamps and execution timestamps are misaligned [32].

**Centered or future-aware preprocessing** occurs if rolling normalization, volatility, imputation, feature selection, or scaling uses observations from both sides of the prediction time. The same benchmark explicitly contrasts trailing rolling features with centered temporal statistics [32]. For CRV, every scaler, winsorization threshold, feature-selection score, class weight, and calibration map must be fitted inside the training window only.

**Resampling leakage** occurs when 1-minute data are aggregated into 15-minute features with the wrong interval closure or timestamp. A feature labeled 12:15 can accidentally contain the 12:15-12:30 bar rather than the completed 12:00-12:15 bar. Another version normalizes the target return by the next bar's realized range or volatility, thereby inserting future path information. The cure is an explicit availability timestamp per raw field and a unit test that reconstructs each feature from a truncated tape ending at the decision time.

### 7.2 The requested 5-15 point inflation claim fails the evidence audit

The premise that non-purged folds generally inflate financial accuracy by **5-15 percentage points** is too specific for the retrieved evidence. The controlled finance benchmark reports leakage gains in several metrics, but its dramatic table is in **Sharpe units**. For US LightGBM at the five-day horizon, centered temporal features add **20.11** to Sharpe and execution misalignment adds **22.83**; corresponding ridge values are **19.43** and **21.65** [32]. Those numbers show catastrophic inflation, but relabeling them as accuracy points would be false.

A separate machine-learning study documents an approximately **5.2 percentage-point** difference between random and chronological evaluation, but the task is semi-supervised node classification on an academic citation graph, not finance [17]. It demonstrates the general danger of temporal distribution shift. It cannot quantify CRV inflation.

The honest report is therefore:

- documented financial leakage can turn a modest strategy into a fantastic-looking one;
- the size is architecture-, metric-, label-, and dataset-dependent;
- the retrieved matched literature does not justify a universal 5-15 accuracy-point adjustment;
- the actual inflation for this lane must be measured by running a deliberately leaky shadow protocol beside the clean protocol, never by subtracting a borrowed constant.

### 7.3 Purging and embargoing here

Purging removes training events whose label interval overlaps the test interval. Embargoing leaves an additional gap around fold boundaries to reduce dependence and stop near-boundary information from contaminating selection. Financial time-series CV implementations explicitly use purging and embargoing to prevent leakage [3].

There is a subtle but important lane-specific result. If there is exactly one event per 15-minute bar and every event exits by that same bar's close, adjacent label intervals do **not** overlap except at the boundary timestamp. The label purge required strictly for event overlap is therefore only the last training event at the boundary. If, however, labels are seeded every minute with a 15-minute horizon, then up to 15 events coexist; at least the final 14 training starts overlap the first test label interval and must be purged.

Rolling features create serial dependence even where labels do not overlap. That is why the design below uses a conservative one-day, 96-bar boundary gap, provided no feature lookback exceeds one day. A 7-day feature requires a 7-day gap if the goal is zero shared raw inputs; alternatively, predeclare a shorter gap and use block-robust inference. The chosen rule must be fixed before seeing results.

**Decision-ready insight:** Treat the 5-15 point claim as rejected, not as a calibration prior. Enforce timestamp correctness, training-only transforms, event purging, and a predeclared dependence gap, then measure the lane's own leakage delta.

## 8. Accuracy Versus Money At 15 Minutes

### 8.1 The symmetric-payoff diagnostic

Let:

- `p` be directional hit rate on played bars;
- `m` be the average gross gain when right and average gross loss magnitude when wrong, assumed symmetric only for this diagnostic;
- `C = 0.06%` be the round-trip floor.

Then:

`E_net = p*m - (1-p)*m - C`

`E_net = (2p-1)*m - C`.

At `p=0.55`:

`2p-1 = 1.10-1 = 0.10`,

so:

`E_net = 0.10m - 0.06%`.

Break-even is:

`0.10m = 0.06%`,

`m = 0.60%`.

The break-even hit rate for other symmetric move sizes is:

`p_BE = (1 + C/m)/2`.

| Executable symmetric move `m` | Break-even hit rate at 6 bp |
|---:|---:|
| 0.10% | 80.00% |
| 0.20% | 65.00% |
| 0.30% | 60.00% |
| 0.40% | 57.50% |
| 0.50% | 56.00% |
| 0.60% | 55.00% |
| 0.849% | 53.53% |

The last line is mathematically correct but economically optimistic. Your **0.849%** is average high-low range, not an executable symmetric move from the actual entry. If one nevertheless uses it as an upper-bound thought experiment:

`E = 0.55 x 0.849% - 0.45 x 0.849% - 0.06%`

`E = 0.46695% - 0.38205% - 0.06%`

`E = +0.02490%`.

That lands inside the low end of your target. But it assumes the classifier captures the entire average high-low range in its chosen direction when right and loses the entire same amount when wrong. No bar-open directional classifier can generally do that. The useful conclusion is conditional: **55% works only if the average executable right-versus-wrong separation is at least 60 bp.**

### 8.2 Required hit rate for the 2-5 bp target

For symmetric `m`, the hit rate needed for desired net target `R` is:

`p_target = (1 + (C+R)/m)/2`.

If `m=0.30%`:

- for `R=0.02%`: `p=(1+0.08/0.30)/2=63.33%`;
- for `R=0.05%`: `p=(1+0.11/0.30)/2=68.33%`.

If `m=0.60%`:

- 2 bp target: `(1+0.08/0.60)/2=56.67%`;
- 5 bp target: `(1+0.11/0.60)/2=59.17%`.

If the unattainable full-range proxy `m=0.849%` is used:

- 2 bp target: `(1+0.08/0.849)/2=54.71%`;
- 5 bp target: `(1+0.11/0.849)/2=56.48%`.

This table explains why a 53.7% paper result is neither automatically good nor bad. Its value depends on conditional payoff size, asymmetry, abstention, and fill costs.

### 8.3 The general asymmetric equation

For profit `W`, loss magnitude `L`, and cost `C`:

`E_net = pW - (1-p)L - C`.

Break-even hit rate is:

`p_BE = (L+C)/(W+L)`.

The hit rate required for target `R` is:

`p_target = (R+L+C)/(W+L)`.

This is the equation the model should optimize by volatility, side, hour, funding proximity, and confidence bucket. A global accuracy number discards all of those dimensions.

**Decision-ready insight:** A reported 55% hit rate is economically uninterpretable until the played-bar `W`, `L`, cost, and abstention threshold are supplied. For your lane, 55% requires at least 0.60% symmetric executable move just to break even.

## 9. Does 55% Make Money At One Hour?

There are two different one-hour questions.

First, suppose the system enters once, holds for one hour, exits once, pays the same 6 bp round trip, and has symmetric executable move `m_1h`. At 55%:

`E_1h = 0.10m_1h - 0.06%`.

It breaks even if:

`m_1h > 0.60%`.

Your inputs contain no one-hour MFE, MAE, open-close distribution, or fee-corrected oracle. Therefore, whether a 55% one-hour classifier makes money on CRV is **UNKNOWN** from the supplied figures.

Second, suppose one hour means four independent 15-minute round trips. Cost is then:

`4 x 0.06% = 0.24% per hour`.

Expected hourly result is:

`4 x (0.10m_15 - 0.06%)`

`= 0.40m_15 - 0.24%`.

Break-even again requires:

`0.40m_15 > 0.24%`,

`m_15 > 0.60%`.

The algebraic threshold is the same because both edge and cost are multiplied by four. The risk distribution is not the same: errors can cluster, bar returns are dependent, and the model may abstain.

The matched Bitcoin paper reports 60-minute accuracies of **55.6653% for GRU, 56.0067% for LSTM, 55.7026% for gradient boosting, and 55.7579% for the ensemble** [30]. Those are somewhat higher than its 15-minute values, but all methods were negative after the paper's 30 bp round-trip assumption [30]. That does not answer the 6 bp CRV question because its payoffs, costs, period, and asset differ.

A one-hour hold also violates the stated lane. It introduces cross-bar exposure, potentially crosses funding timestamps, and changes label overlap and fold purging. If the intent is to compare horizons, create a separate lane with a separate oracle, costs, target, and promotion ledger. Do not let stronger one-hour paper results leak into the 15-minute decision.

**Decision-ready insight:** At either one one-hour trade or four 15-minute trades, a symmetric 55% classifier needs more than 0.60% average executable magnitude under the stated cost assumptions. The current data only supplies 15-minute range, so the one-hour profitability call is UNKNOWN.

## 10. Green-Rate Maximization Can Select The Worse Strategy

Your definition is useful:

`green-rate = play-rate x hit-rate`.

Let `a` be play rate and `p` be the fraction of played bars that end net green. Then `a*p` is the fraction of all calendar bars producing green trades. It is operationally transparent, but it is not an objective function for money because it ignores win and loss magnitudes.

Consider two illustrative policies. These are not estimates of CRV's empirical distribution; they are arithmetic examples built to expose the objective conflict.

**Policy A: high green-rate, bad expectancy**

- hit rate `p_A = 0.644`;
- gross win `W_A = 0.10%`;
- gross loss `L_A = 0.50%`;
- cost `C = 0.06%`.

Expected net per played bar:

`E_A = 0.644 x 0.10% - 0.356 x 0.50% - 0.06%`

`E_A = 0.0644% - 0.1780% - 0.0600%`

`E_A = -0.1736%`.

Each gross win remains green after cost because `0.10%-0.06%=+0.04%`. Its calendar green-rate is:

`G_A = a_A x 0.644`.

**Policy B: low green-rate, good expectancy**

- hit rate `p_B = 0.30`;
- gross win `W_B = 0.80%`;
- gross loss `L_B = 0.10%`;
- cost `C = 0.06%`.

Expected net:

`E_B = 0.30 x 0.80% - 0.70 x 0.10% - 0.06%`

`E_B = 0.2400% - 0.0700% - 0.0600%`

`E_B = +0.1100%`.

Its calendar green-rate is:

`G_B = a_B x 0.30`.

At equal play rates, Policy A produces more than twice as many green bars but loses heavily; Policy B wins only 30% of plays but exceeds your target. A green-rate optimizer would select A. An expectancy optimizer selects B.

The reverse distortion also occurs. Setting a tiny TP increases the chance of touching it, especially when 64.4% of bars have range at least 0.6%, but tiny wins can be smaller than cost. Widening a stop may increase hit rate while allowing rare forced-close losses to dominate. Conversely, a very selective model can maximize per-play expectancy while making too few trades for the estimate to be reliable.

Report four dials for every fold:

1. play rate `a`;
2. conditional green hit rate `p`;
3. calendar green rate `a*p`;
4. net expectancy `pW-(1-p)L-C`, with uncertainty.

For model training, rank candidates by predicted expected net payoff, not raw probability alone:

`score_long = p_long*W_long - (1-p_long)*L_long - C`.

Trade only when the lower confidence bound or a conservative calibrated estimate exceeds zero plus the target margin. The same applies to short.

**Decision-ready insight:** Keep green-rate as a diagnostic and product metric, but make net expectancy, downside tail, and fold stability the selection objective. Otherwise the optimizer will learn to manufacture green pennies in front of red steamrollers.

## 11. The Correct Label: First-Touch MFE/MAE From The Actual Fill

### 11.1 Formal label

For bar `b`, let:

- `e_b` be the actual or realistically simulated entry fill around +12 seconds;
- `P_b(t)` be the executable trade-price path from entry through bar close;
- `T` be the gross TP threshold;
- `S` be the stop threshold;
- `v_b` be the forced close time.

For a long:

`MFE_long = max_t[P_b(t)/e_b - 1]`,

`MAE_long = max_t[1 - P_b(t)/e_b]`.

Define first upper and lower touch times:

`tau_T_long = first t such that P_b(t)/e_b - 1 >= T`,

`tau_S_long = first t such that P_b(t)/e_b - 1 <= -S`.

Then the binary winnability label is:

`y_long(T,S)=1` if `tau_T_long < min(tau_S_long, v_b)`;

otherwise `y_long(T,S)=0`.

For a short, reverse the favorable and adverse directions. If neither barrier touches, compute the actual forced-close return. If both touch at the same recorded timestamp and ordering is unknowable, mark the case ambiguous and either resolve it from finer trades, use pessimistic ordering, or exclude it under a predeclared rule.

MFE alone is insufficient. A bar can eventually exceed `T` after first breaching the stop. Calling it winnable from maximum favorable excursion would grant hindsight resurrection. The label must encode **first passage**.

This is a lane-specific version of the triple-barrier framework, which combines an upper profit barrier, lower stop barrier, and vertical time barrier [22]. The associated event functions store first-touch times and profit-taking and stop-loss widths [22]. Your vertical barrier is not an arbitrary horizon: it is the current 15-minute bar close.

### 11.2 Meta-labeling versus direct policy learning

There are two defensible designs.

**Side plus meta-label:** Let each of the eight rules propose long or short. Train a secondary classifier to predict whether that proposed action reaches TP before stop or close. This follows the established meta-label concept in which a primary model determines side and a secondary model decides whether the signal is a true or false positive [22]. It directly asks whether ML improves the rules rather than replacing them.

**Two-sided expected-payoff model:** Train separate long and short outcome models, or one model with side as an input. Estimate probabilities and conditional forced-close payoffs for each side. Choose the side with the highest positive net expectation, otherwise abstain.

The first is safer at this sample size because it narrows the hypothesis class and creates an apples-to-apples incremental test. The second has more upside but doubles action search and increases trial multiplicity.

### 11.3 Costs and funding belong in the outcome

A correct first-touch label is still not the final target. Attach realized net payoff:

`r_net = r_exit - entry_fee - exit_fee - entry_slip - exit_slip - funding`.

Because positions never cross bars, funding is usually zero unless a position is open at the exchange's funding assessment timestamp. The official funding endpoint returns funding rate, funding time, and associated mark price [9]. Bars that straddle a funding timestamp need the actual assessment rule, not an average funding-rate feature.

For classification, a nominal TP touch can still be red if `T < C`. Therefore define a green label from realized net P&L, not from gross touch alone. For training across different T/S choices, store the full path once and derive labels deterministically inside each training fold.

**Decision-ready insight:** ADOPT first-touch labels from the actual fill, with forced-close payoff and costs attached. The model should learn whether an admissible action is worth taking, not merely whether the official candle closes green.

## 12. Intrabar Path Reconstruction Is A Binding Data Problem

A 15-minute OHLC bar cannot determine whether TP or stop touched first. Even 1-minute OHLC can be ambiguous when both barriers lie inside the same minute's high-low range. Since the economic target is first-touch order, label quality depends on the finest trustworthy path.

The futures aggregate-trade endpoint is valuable here. Binance documents that `/fapi/v1/aggTrades` returns compressed public trades; fills occurring within 100 ms at the same price and with the same taking side are aggregated [16]. Records include aggregate ID, price, quantity, first and last trade IDs, timestamp, and whether the buyer was the maker [16]. That is enough to build an event-ordered trade path and signed aggressor aggregates, though it is not an L2 book.

There are two constraints. First, the endpoint supports futures trade history no older than one year, and time-bounded queries may span at most one hour [16]. Archive it now. Second, your existing 22-day tape has holes. A hole exactly where both barriers could have crossed can flip the label. Do not silently forward-fill path order.

Use this hierarchy for every candidate bar:

1. **Actual order and fill log** for entry and exit prices.
2. **Complete aggregate-trade path** between fill and close.
3. **One-minute sub-bars** if only one barrier can have touched within each minute.
4. **Ambiguous flag** if both barriers are inside one minute and trade order is missing.
5. Under a predeclared stress test, resolve ambiguous cases against the strategy: stop first for apparent winners and unfavorable fill for exits.

Record a `label_quality` field such as `trade_exact`, `1m_unambiguous`, `ambiguous`, or `missing`. Run promotion twice: once on all usable observations under pessimistic ordering, and once on the exact subset. If conclusions change, the model is learning label reconstruction assumptions rather than market structure.

The official kline endpoint returns open, high, low, close, volume, close time, quote volume, trade count, and taker-buy volume fields [14]. Those fields are useful for completed-bar features but cannot recover within-bar ordering. Binance's public data archive supports standard intervals including 1 minute and 15 minutes, and publishes checksums [8]. Checksums and ID-continuity tests should be part of ingestion.

Entry semantics require equal care. If the model wakes at the quarter-hour plus 12 seconds, downloads the just-closed bar, computes a signal, and submits a market order, `e_b` is the resulting fill, not the new bar's official open. Backtesting at the official open after observing those 12 seconds creates a free option. Either precompute and commit the signal before the boundary or rename the system a **+12-second entry lane** and simulate that timing.

**Decision-ready insight:** Without exact path and fill reconstruction, improvements of 2-5 bp are not distinguishable from label error. The next six months of data collection should prioritize timestamped fills and aggregate-trade continuity over adding model layers.

## 13. Honest Features Available Without Historical L2

### 13.1 Features that survive the information audit

Every feature must have an `available_at` timestamp no later than the live decision. For a +12-second entry, use completed data ending at the prior bar close plus only those current-bar observations explicitly included in both live and backtest semantics.

A compact bar-only feature set can include:

| Family | Examples | Why it may help | Main danger |
|---|---|---|---|
| Returns | 1m and 15m lags, cumulative 15/30/60m return, gap from prior close | Captures short reversal or continuation | Overlapping windows and scale drift |
| Candle shape | body/range, upper and lower wick, close location, range percentile | Describes recent path and rejection | Same-bar leakage if current candle incomplete |
| Volatility | trailing realized variance, bipower-style proxy, range z-score | Conditions payoff size and thresholds | Future-normalized labels |
| Volume | quote volume, volume surprise, trade count, average trade size | Conditions information intensity | Regime and exchange-specific scale |
| Aggressor flow | taker-buy share, signed aggregate volume, buy/sell burst counts | Preserves some order-flow information | Public trades do not reveal resting depth |
| Cross-asset | BTC and ETH 1m/5m/15m lags, shock interactions | Tests leader-follower structure | Simultaneity mistaken for lead |
| Derivatives | funding level/change, OI change, price x OI interaction | Separates positioning and squeeze states | Sparse history and publication timing |
| Calendar | hour-of-day, day-of-week, funding-window flags, cyclical sine/cosine | Captures recurring liquidity schedules | Multiple-testing and regime decay |
| Operations | observed spread proxy, recent REST latency, missing-data flag | Predicts whether theoretical edge is executable | Can encode future fill if built incorrectly |

The official futures kline response already contains trade count and taker-buy base/quote volume in addition to OHLCV [14]. Aggregate trades add timestamped price, size, and taker side [16]. Those are the strongest free substitutes for full order flow.

The most robust published bar-only effect is short-memory reversal. The 183-pair study's one-lag model nearly matches its 12-lag model, and the effect survives a one-bar gap, though at reduced magnitude [21]. Therefore include the last bar sign and magnitude, but do not bury them in hundreds of correlated indicators. A logistic one-lag reversal is a mandatory baseline.

Daily crypto evidence also finds that lagged return interacted with volume contains predictive information, with reversal premiums concentrated in low-volume assets [26]. Because that study is daily and cross-sectional, it supports a candidate interaction, not a 15-minute CRV effect. Test `lag_return x relative_volume` and `lag_return x trade_count_percentile` in a predeclared ablation.

### 13.2 Funding and OI history are less complete than they appear

Binance's funding-history API allows time-bounded requests and a maximum limit of 1,000 records [9]. That is adequate if paginated and archived.

The official open-interest-history endpoint supports a 15-minute period and returns aggregate open interest and value [10]. However, Binance states that **only the latest one month is available** [10]. Therefore, “400 days of OI history” cannot be assumed from the live endpoint unless you already archived it or obtained a separate verified archive. Start storing every response now and mark older missing OI as unavailable rather than filling it backward.

Funding and OI should enter only as an ablation layer after a price-volume baseline. Their incremental value is **UNKNOWN**. A nonlinear model can easily use stale OI updates as a timestamp proxy or overfit rare funding events.

**Decision-ready insight:** Build 30-60 carefully timestamped features, not thousands of technical variants. Price lags, path shape, realized volatility, volume surprise, taker imbalance, BTC/ETH lags, and limited derivatives state are defensible; L2 queue proxies are not.

## 14. Cross-Asset Lead, Clock Effects, And What May Survive Aggregation

A Binance study of BTC-to-altcoin transmission uses 1-minute closes and trade counts and tests several market regimes [6]. It finds large and medium-cap altcoins reacting largely contemporaneously to BTC, while a few smaller, lower-trade-count coins such as QKC, BIFI, and CITY show a slightly stronger lag-one relationship [6]. Granger tests support one-minute BTC-to-alt predictability for selected assets [6]. The paper then uses LightGBM classifiers and a BTC-lag trading policy [6].

This supports a narrow feature hypothesis: BTC shocks may lead some less liquid altcoins briefly. It does not prove that CRV is one of them, that the effect lasts 15 minutes, or that it survives your entry at +12 seconds. Indeed, if CRV behaves like the paper's large and medium-cap assets, the reaction may be simultaneous and gone before the REST order arrives.

Predeclare a small cross-asset block:

- BTC 1-minute returns at lags 1, 2, 3, 5, 10, and 15;
- ETH equivalents;
- current CRV beta-adjusted residual;
- BTC shock x CRV volume percentile;
- BTC shock x CRV prior-bar direction;
- no future 15-minute BTC close aligned to the CRV entry.

Add the entire block as one ablation. If it improves only one fold or only after dozens of lag choices, reject it.

Clock effects are also real enough to test cautiously. A seven-exchange Bitcoin study finds positive returns concentrated in minutes 0, 15, 30, and 45, averaging **0.58 bp per minute**, while other minutes average negative [36]. In 2021 the turn-of-candle gain ranges from **0.55 to 0.66 bp** across exchanges [36]. A Bitfinex January-August 2022 holdout finds the anomaly remains statistically significant, and a simulated strategy reports net profitability after fees and spread [36].

That case has two implications for your lane. First, time-of-day and quarter-hour structure can be genuine. Second, the reported average **0.58 bp** is less than one-tenth of your **6 bp** cost. More importantly, your intended entry is about 12 seconds into exactly those turn minutes. If the effect is concentrated near the boundary, it may already be partly realized before your order.

Because every 15-minute bar begins at a quarter-hour, a generic “turn-of-candle” dummy does not distinguish bars. Hour-of-day, day-of-week, funding proximity, and the prior minute's boundary return can. Treat them as conditioning variables, not standalone alpha.

**Decision-ready insight:** ADOPT a compact BTC/ETH lag and calendar block as a registered ablation. The existence and economic size of CRV-specific lagged edge remain UNKNOWN; do not transfer small-alt or Bitcoin clock results without an exact fold test.

## 15. What Is Missing Without L2, Websocket, And Colocation

The absent variables are not merely extra predictors. They describe whether a marketable order can capture the forecast:

- best bid and ask at decision and fill;
- spread and short-term spread volatility;
- depth at and behind the touch;
- queue imbalance;
- cancellation and replenishment rates;
- microprice and depth slope;
- signed event intensity;
- liquidation bursts and depth gaps;
- actual sequence between REST polls.

The L2/L3 study defines L1 as best bid and ask, L2 as all displayed levels, and L3 as individual queued orders [4]. Its large performance difference between L1-style and L2 order-flow representations indicates that aggregation can discard much of the useful state [4]. Yet L3 does not clearly improve on L2 for return prediction, so a clean top-10 or top-20 depth recorder would be a rational future investment before market-by-order infrastructure.

For this specific 15-minute lane, lack of colocation is not automatically fatal. The holding horizon is vastly longer than sub-second HFT horizons, and $100 notional has negligible market impact in a normal CRV market. But the **target** is only 2-5 bp. A few seconds of post-boundary drift or an unmodeled spread can consume it. The issue is not racing nanoseconds; it is measuring the actual 12-second implementation shortfall honestly.

REST polling has another asymmetry. Historical aggregate trades can reconstruct the path for research, but live polling cannot instantly protect against a transient TP unless the TP is resting at the exchange. The safe architecture is to submit an exchange-native reduce-only TP immediately after the entry fill, rather than relying on the next cron wakeup to notice a touch. The forced close likewise needs a dedicated quarter-hour process, not a 10-minute cron that can wake off-grid.

Your earlier recorder's **22 days plus holes** is not enough to train a deep event model. It is useful for three narrower tasks:

1. estimate how often 1-minute OHLC produces ambiguous barrier order;
2. test aggregate-trade-derived features in a short shadow analysis;
3. quantify path and data-loss behavior before restarting capture.

Do not merge those 22 days into the 400-day bar dataset without a missing-modality indicator and fold control. Otherwise the model can learn “period with recorder” as a regime label.

**Decision-ready insight:** The absent L2 state reduces the ceiling for model selection and makes execution labels less certain. Start a recorder for future optionality, but do not delay the bar-only shadow test or pretend L2-derived paper accuracy belongs to the current system.

## 16. Model Class: The Only Defensible Candidate At This Scale

### 16.1 Recommendation

The production candidate should be **one shallow gradient-boosted decision-tree model**, preferably a predeclared LightGBM or XGBoost implementation, plus **regularized logistic regression** as the baseline. “One” matters: trying LightGBM, XGBoost, CatBoost, random forests, five neural networks, and many probability calibrators turns the architecture choice into another search dimension.

Why boosting fits:

- 38,400 nominal rows is adequate for low-depth trees but small for deep sequence models after dependence and folds are considered;
- mixed nonlinear interactions such as reversal x volume x hour are plausible;
- missingness and threshold effects are natural;
- training and inference are easy on a home laptop;
- the matched 15-minute paper puts gradient boosting at **53.7282%**, essentially tied with the best ensemble and above its LSTM [30];
- a BTC-alt lag study also uses LightGBM for practical entry and hold classifiers [6].

A defensible initial capacity box is depth 2-4, a large minimum leaf size, L1/L2 regularization, feature subsampling, and early stopping inside the training period. Those values are engineering recommendations, not literature facts. Lock a very small grid before running the 11 folds.

### 16.2 Reject deep models now

An LSTM, TCN, or transformer has many ways to memorize regime, clock, and overlapping windows. Nominal sequence count overstates independent information. A leak-controlled JEPA study notes that **46 million** LOB snapshots cover only six weeks and are heavily autocorrelated, so effective sample size is much smaller [18]. Scaling its encoder sixfold did not improve the relevant result [18].

Its lower-frequency case is especially cautionary: a first-pass 15-minute single-month backtest showed **+102 bp per trade** at a 16-hour horizon, but a four-month leak-safe walk-forward reduced the linear baseline to about **+1 bp per trade**, while JEPA was negative at most horizons [18]. That is the optimizer trap in miniature: capacity and an attractive local period do not create durable alpha.

Foundation-model evidence is no rescue. In a rolling-origin daily benchmark, pretrained time-series models win many rank comparisons, but only two asset-model cases achieve significant improvement over the random-walk benchmark, and the authors warn that forecast error is not investment utility [20].

### 16.3 Objective and outputs

Train the GBDT to estimate calibrated first-touch probability or expected net payoff. For probability output, convert to action using fold-local estimates:

`EV_side(x)=p_hat(x)*W_hat(x)-(1-p_hat(x))*L_hat(x)-0.06%`.

Choose long or short only if expected value exceeds a locked threshold and the confidence bucket has enough support. Otherwise abstain. Report reliability diagrams and payoff by probability decile. If `p_hat=0.65` events win only 54% out of sample, the model is not action-calibrated even if its AUC is decent.

**Decision-ready insight:** ADOPT shallow GBDT plus logistic baseline in shadow mode. REJECT deep sequence and foundation models until the lane has much more clean event data or historical L2 and a demonstrated nonlinear residual that boosting cannot capture.

## 17. A Non-Negotiable 400-Day, 11-Fold Protocol

The arithmetic first:

`96 bars/day x 365 days = 35,040 bars/year`.

The user's “38k/year” is close to the **400-day** count, not the annual count:

`96 x 400 = 38,400 bars`.

A 30-day month adds:

`96 x 30 = 2,880 bars`.

Six 30-day months add:

`2,880 x 6 = 17,280 bars`.

### 17.1 Exact proposed split

Use the 400 days as follows:

| Component | Days | Bars | Purpose |
|---|---:|---:|---|
| Initial training history | 184 | 17,664 | First fold's training set |
| Eleven boundary gaps | 11 x 1 | 1,056 | Conservative purge/dependence buffer |
| Eleven scored tests | 11 x 15 | 15,840 | Promotion folds, 1,440 bars each |
| Final untouched holdout | 40 | 3,840 | One-time post-selection gate |
| **Total** | **400** | **38,400** | Exact reconciliation |

Each walk-forward block is 16 days: one unscored gap day followed by 15 scored test days. Train on all data before the gap, using only training-internal validation. After scoring a fold, its outcomes may enter the expanding training set for the next fold, but no parameter or feature decision may be changed from looking at the fold unless a new trial is logged.

Training size grows from 17,664 bars before fold 1 to:

`17,664 + 10 x 1,536 = 33,024 bars`

before fold 11. Each test has 1,440 calendar bars. At a 20% play rate that is only:

`1,440 x 0.20 = 288 trades per fold`.

At 5% play rate it is 72 trades, too few for stable tail estimates. The fold report must therefore include trade count and uncertainty, not only sign.

### 17.2 Inner selection

Inside each expanding training window:

1. fit all scalers, winsorization limits, and missing-value rules on past data only;
2. use a final chronological tail or inner walk-forward blocks for early stopping and the tiny hyperparameter grid;
3. generate labels from path data available in that training period;
4. calibrate probabilities on an inner chronological validation segment;
5. lock play threshold before the outer test;
6. never balance classes by sampling across the outer boundary.

If the one-day gap is used, cap raw feature lookback at one day for the primary model. Longer research features should be a separately logged trial with a correspondingly larger gap or block-robust sensitivity analysis.

### 17.3 Same protocol for rules and ML

Every one of the eight rule families and every ML candidate must receive:

- the same bar universe;
- the same actual-entry simulation;
- the same first-touch/forced-close engine;
- the same 6 bp baseline and cost stress table;
- the same missing-data exclusions;
- the same eleven test folds;
- the same final holdout.

The fair primary comparison is incremental fold P&L:

`Delta_b = PnL_ML,b - PnL_best_locked_rule,b`,

or, for a meta-label:

`Delta_b = PnL_rule_plus_filter,b - PnL_same_rule,b`.

This pairing removes much market-regime noise. Test whether the fold-level incremental mean is positive, not merely whether both systems make money in bull periods.

**Decision-ready insight:** ADOPT the exact expanding geometry or predeclare an equivalent one before training. The final 40 days must remain untouched until the model family, features, label, and threshold are frozen.

## 18. Interpreting The Promotion Bar Mathematically

### 18.1 Ten of eleven positive folds

Under an unrealistic null of independent folds with a 50% chance of positive sign, the probability of at least ten positive folds is:

`[C(11,10)+C(11,11)] / 2^11`

`= (11+1)/2048`

`= 12/2048`

`= 0.005859375`

`= 0.58594%`.

That appears strong. But the folds share expanding training data, adjacent market regimes, the same model, and the same feature engineering. They are not independent coin flips. The 10/11 condition is a stability filter, not a valid standalone p-value.

### 18.2 The t threshold

For eleven fold returns, define:

`t = mean_fold / (sd_fold/sqrt(11))`.

The required `t > 2.228` implies:

`mean_fold/sd_fold > 2.228/sqrt(11)`

`> 2.228/3.316625`

`> 0.67177`.

If fold means are expressed as net percent per played bar and the mean is exactly the low target **0.02%**, the fold standard deviation must be below:

`0.02% / 0.67177 = 0.02977%`.

At the high target **0.05%**:

`0.05% / 0.67177 = 0.07443%`.

Use heteroskedasticity- and dependence-aware bootstrap intervals as a sensitivity check because eleven observations are few and fold P&L can be skewed.

### 18.3 Plateau within 20%

Define the local parameter neighborhood before results. For TP, stop, confidence threshold, depth, and lookback, collect adjacent settings. If `E_best` is selected expectancy, require a broad neighborhood whose median or conservative quantile is at least:

`0.80 x E_best`.

Do not define “adjacent” after viewing the heatmap. A single spike is exactly what hundreds of thousands of combinations produce under noise.

### 18.4 PBO <=5%

Combinatorially symmetric cross-validation begins with a matrix whose columns are candidate strategy P&L series on a common time index [15]. It partitions rows into an even number of blocks and evaluates all combinations of half the blocks as training and the complement as test; `S=16` yields **12,870**? The source states **12,870** combinations in its example? More precisely, the combinatorial value is `C(16,8)=12,870`; use the computed combinatorial value rather than a mistyped secondary rendering. For each split it picks the best in-sample strategy and records that candidate's relative out-of-sample rank [15]. The rank is transformed into a logit, and PBO is the fraction of logits at or below zero, meaning the in-sample winner falls below the OOS median [15].

Your **5%** cutoff is a stringent user policy, not a universal guarantee. PBO also requires the full candidate matrix. Omitting failed variants creates a file-drawer problem.

### 18.5 DSR from birth

The Deflated Sharpe Ratio adjusts the rejection threshold for multiple trials and non-normal returns [2]. Its inputs include estimated Sharpe, sample length, skewness, kurtosis, variance of Sharpe estimates across trials, and the effective number of independent trials [2]. As trial count or trial dispersion increases, the expected maximum Sharpe under the null increases [2].

Record every inspected pipeline. Correlated variants need an effective independent-trial estimate, but correlation does not justify pretending there was one trial. DSR must be computed on a return series at a declared frequency, preferably synchronized calendar-bar P&L including zero for abstention, with a separate per-play report.

**Decision-ready insight:** Keep all five gates. Add trade-count minima, cost stress, and the untouched holdout. No single gate, including 10/11 folds, is sufficient by itself.

## 19. The Safe Iteration Loop: Optimization Without Research Amnesia

“Hundreds of thousands of iterations” can mean two very different things.

**Harmless numerical iterations** are gradient or boosting updates inside one predeclared model and training window. Early stopping chooses the number of rounds using training-internal validation. These iterations do not each become a separate strategy trial.

**Research iterations** are choices whose outcomes a human or agent inspects: new label, feature family, side policy, horizon, cost, fold split, threshold, model family, random seed selected for performance, missing-data rule, or post-hoc exception. These are trials. An automated agent that evaluates 100,000 configurations has conducted a massive multiple search even if it finally publishes one line.

DSR was created for precisely this setting: competition and low financial signal-to-noise make impressive backtests likely when many candidates are searched [2]. The expected maximum Sharpe rises with the number of independent trials [2]. A recent leak-controlled strategy-discovery framework likewise records every strategy evaluation and deflates performance by the search count [19].

### 19.1 Monthly cadence

One refresh per month is a sensible maximum, not because the laptop cannot fit a tree daily, but because evidence arrives slowly:

- 30 days: **2,880 calendar bars**;
- at 20% play: **576 new trades**;
- at 10% play: **288 new trades**;
- at 5% play: **144 new trades**.

A daily refresh adds only 96 bars and may add fewer than ten played trades. It creates a stream of highly correlated models and encourages reacting to noise.

Use this cadence:

1. **Daily:** ingest, reconcile, score the locked production rules and shadow ML, and update monitoring. No refit.
2. **Monthly:** refit the identical locked pipeline on the expanding window. Produce a versioned model hash and shadow it for the next month.
3. **Quarterly at most:** consider one pre-registered research batch of feature or label changes.
4. **After six months:** run the complete frozen 11-fold comparison plus untouched holdout for the candidate specification selected before opening the holdout.

A mechanical refit of an unchanged pipeline can reasonably be viewed as deployment maintenance rather than a new research hypothesis. Under your conservative “each retrain is a new search” rule, log it as a trial anyway. Any decision to retain, discard, or modify the refit based on observed performance definitely counts.

### 19.2 Champion, challenger, and kill switch

Keep the best locked rule policy as champion. The GBDT is a challenger. It may produce signals and paper fills but cannot route orders until promotion. After promotion, keep the old champion alive in shadow and calculate paired incremental P&L.

Do not auto-retrain because CUSUM fires. An alarm means “the current process may have changed,” not “the newest model is better.” Freeze trading or reduce play, investigate data/execution, then run the registered retraining path.

**Decision-ready insight:** The safe loop is slow in research degrees of freedom but fast in data collection and monitoring. Numerical iteration is cheap; evidential iteration is scarce and must be debited from the trial ledger.

## 20. Drift Detection With Green-Rate CUSUM

CUSUM accumulates deviations from a target and is designed to reveal slow, persistent changes that individual observations may hide [38]. It is more efficient than a basic Shewhart chart for detecting small shifts [37]. That makes it suitable for a low-edge lane, provided the monitored quantities are separated.

### 20.1 Four monitoring streams

1. **Conditional hit CUSUM:** among played bars only, `X_t=1` if the trade is net green.
2. **Calendar green CUSUM:** on every bar, `G_t=1` if a played trade is green and 0 otherwise. Its mean is green-rate `a*p`.
3. **Play-rate CUSUM:** `A_t=1` if the policy plays. This catches a model preserving conditional hit rate by almost never trading.
4. **Net-payoff CUSUM:** winsorized or robust net basis points per calendar bar. This catches payoff deterioration with stable hit rate.

A drop in calendar green-rate can come from lower play rate, lower conditional hit rate, or both. Reporting only their product makes diagnosis impossible.

### 20.2 Bernoulli lower-shift design

Let `p0` be the locked validation hit rate and `p1 < p0` be the smallest deterioration worth alarming on. For each played outcome `X_t`:

`ell_t = X_t*ln(p1/p0) + (1-X_t)*ln[(1-p1)/(1-p0)]`.

For a detector that accumulates evidence for deterioration:

`C_t = max(0, C_(t-1) + ell_t)`.

Alarm when:

`C_t > h`.

When `p1<p0`, wins tend to reduce the statistic and losses raise it. Set `h` from a target false-alarm average run length using block bootstrap or simulation from the validation sequence, not from an arbitrary number. CUSUM design requires acceptable and unacceptable levels and a decision interval tied to error rates [38].

For example, do not set `p0=55%` merely because 55% sounds good. Estimate `p0` from locked OOS folds for the exact confidence bucket and side. Choose `p1` based on economic break-even. If average payoff requires 57.5% to break even, a fall from 60% to 57% is operationally important even though both look high.

At a 10% play rate there are only 9.6 plays/day. A hit-rate CUSUM may need weeks to distinguish drift. The calendar and execution streams update every bar, but zeros from abstention change their interpretation. Publish expected alarm delay under each play-rate scenario.

### 20.3 Actions after an alarm

Predeclare an action ladder:

- first alarm: verify feed completeness, clock sync, fee schedule, and order states;
- repeated alarm: cut play threshold or notional according to a locked rule;
- severe payoff alarm: disable ML and revert to champion rules;
- only then start a separately logged retraining evaluation.

**Decision-ready insight:** ADOPT CUSUM, but monitor hit, green-rate, play, and payoff separately. A single green-rate alarm is not evidence that model weights need updating.

## 21. Alpha Half-Life: The Requested Weeks-To-Months Claim Is Unsupported

The retrieved evidence does not establish a universal **weeks-to-months** half-life for crypto intraday alpha from 2021-2025. Reporting that number would confuse a plausible practitioner heuristic with a documented empirical estimate.

There is evidence of market maturation. A Bitcoin study using one-minute data from 2012-2025 identifies structural breaks around 2017 and 2021, with Wald statistics **379.16** and **1140.28** [29]. It reports realized volatility declining from **0.0095 to 0.0011**, substantial liquidity improvement, and variance-ratio and Hurst measures moving toward random-walk behavior [29]. Binance BTC and ETH perpetual-futures evidence from 2020-2024 also describes increasing participation, reduced return variance, and strong microstructure noise at one-minute aggregation [27]. These findings support nonstationarity and maturation, not a specific alpha half-life.

There is also counterevidence to rapid statistical decay:

- the broad 15-minute reversal remains significant in every focal coin-year since 2021 and nearly every quarter, although its gross edge is below realistic cost [21];
- the Bitcoin turn-of-candle anomaly emerged in 2020 and remained significant in a 2022 holdout [36].

The non-obvious synthesis is that **statistical pattern half-life and economic alpha half-life are different**. A directional effect can persist for years while being economically dead from inception because its gross edge is 1.3 bp against a 5-6 bp cost. Conversely, a cost-clearing execution edge can vanish quickly when spreads narrow or participants crowd it.

The user asks what was arbitraged away from 2021-2025 at minute horizons. The sources retrieved do not support naming a clean list of specific signals with measured pre/post crowding decay. The honest calls are:

- raw short-horizon reversal: **statistically persistent, economically sub-cost** in the broad study;
- turn-of-candle: **persisted into a later holdout**, not shown arbitraged away;
- single-period deep-model alpha: often **fails walk-forward**, but failure does not prove crowding caused it;
- broad market inefficiency: appears to decline as liquidity and institutional participation rise, without a measured weeks-months half-life.

For CRV, estimate operational half-life directly. Store monthly paired incremental P&L for each frozen signal. Fit no elaborate decay model until there are enough months. Report the number of months until the confidence interval crosses zero, while recognizing that one regime shift is not a general half-life estimate.

**Decision-ready insight:** REJECT the universal weeks-to-months half-life claim as unverified. Design monthly monitoring because change is real, but do not use an unsupported decay constant to justify frequent retraining.

## 22. Home-Laptop And REST Execution Design

The home CachyOS laptop, residential CGNAT, and lack of colocation do not prevent outbound REST trading. They create reliability and timestamp risks. For a 15-minute, $100 strategy, market impact is probably secondary; the 2-5 bp target makes timing and state reconciliation primary.

Replace the 10-minute cron with quarter-hour-aligned orchestration, but define the timeline precisely:

1. synchronize system clock and record exchange server-time offset;
2. at bar boundary plus 12 seconds, request the just-completed kline by open-time ID;
3. reject any response whose close time or bar identity is inconsistent;
4. construct features only from records with `available_at <= decision_time`;
5. compute the locked rule and shadow-ML outputs;
6. submit at most one idempotent order with a unique bar-based client ID;
7. poll until fill or a short timeout, recording acknowledgement and fill timestamps;
8. immediately place an exchange-native reduce-only TP and, if used, stop;
9. before bar close, cancel stale exits and force-close reduce-only;
10. reconcile position, order, fees, and realized P&L before the next bar.

The kline endpoint uniquely identifies bars by open time [14] and allows up to 1,500 observations per request [14]. Do not repeatedly request “latest” and assume position; request exact times and deduplicate.

Operational safeguards should include:

- one-position-per-symbol invariant;
- idempotent retry after network ambiguity;
- no new entry if prior position reconciliation fails;
- local append-only journal plus remote backup;
- watchdog for missed ticks;
- NTP or equivalent clock monitoring;
- explicit stale-data and high-latency abstention;
- startup reconciliation before any order;
- kill switch if forced close is not confirmed.

CGNAT mainly prevents convenient inbound access; it does not itself add a known basis-point cost. Residential outages, laptop sleep, process crashes, clock drift, and DNS/API failures matter. Measure them rather than assigning generic latency.

Paper accounting should recompute fees and slippage independently. Keep three P&L columns:

1. exchange-reported DEMO P&L and commission;
2. actual fill-to-fill gross return;
3. research net using the conservative 6 bp floor and actual funding.

Promotion uses column 3. If live observed production cost later exceeds 6 bp, increase the floor; do not grandfather the backtest.

**Decision-ready insight:** ADOPT the +12-second lane explicitly and instrument it end to end. REJECT any claim of “bar-open” performance unless the signal is committed before the boundary and the fill model reflects that submission.

## 23. Six-Month Data Plan Before Production ML

“Wait six months” does not mean do nothing. It means collect the observations that resolve today's largest uncertainties while the rules continue paper trading.

For each of the next **17,280 bars** over six 30-day months, log:

- symbol and official bar open/close timestamps;
- scheduler wake, request, response, feature-complete, signal, order-send, acknowledgement, fill, TP/stop, and forced-close timestamps;
- exact feature vector and model/rule version hash;
- long, short, abstain scores and selected reason;
- play threshold and all barriers;
- actual fills, fees, funding, and order-state transitions;
- complete aggregate-trade IDs and continuity status;
- 1m and 15m OHLCV snapshots as observed, not revised silently;
- OI and funding retrieval time and source timestamp;
- missingness, stale data, latency, and ambiguity flags;
- counterfactual rule and ML outcomes under the same path engine.

The key phrase is **as observed**. A historical API pull months later can repair market data but cannot recreate what the laptop knew at +12 seconds, whether the request was late, or whether a fill arrived before the TP order.

Run three frozen shadow policies:

1. best locked rule family;
2. rule plus GBDT meta-label;
3. standalone two-sided GBDT, research only.

Keep regularized logistic reversal as a statistical baseline. Do not change features monthly. Refit the exact pipelines on schedule, but treat redesigns as new ledger entries.

After six months, answer these gates in order:

1. Does the GBDT beat logistic and the best rule in paired net basis points?
2. Does the increment persist in at least 10/11 folds?
3. Does it survive 8 and 10 bp stress costs?
4. Does the probability-to-payoff calibration hold?
5. Does performance survive exact-trade labels only?
6. Is the local parameter surface within 20% of the maximum?
7. Is PBO <=5% using the complete candidate ledger?
8. Is DSR above the declared confidence bar using the effective trial count?
9. Does the untouched 40-day holdout remain positive?
10. Did operational failure or stale data create any apparent winners?

A model that fails gate 1 should be abandoned without rescuing it through deep learning. A model that passes 1 but fails cost stress may be scientifically predictive but operationally unusable. A model that passes all gates can be promoted at the same $100 notional with a rollback rule.

**Decision-ready insight:** ADOPT six months of disciplined shadow data, not six months of architecture search. The bar count is useful, but exact decision/fill/path provenance is the main asset being accumulated.

## 24. Direct Contest Against The Eight Rule Families

The right contest has four entrants, not an unrestricted model zoo:

| Entrant | Purpose | Search allowance | Promotion role |
|---|---|---|---|
| Best locked rule | Current champion | Existing registered sweep only | Baseline production candidate |
| Logistic reversal/meta-label | Minimal statistical baseline | One regularization path inside training | Tests whether complexity is needed |
| Shallow GBDT meta-label | Primary ML challenger | Tiny predeclared capacity grid | Tests incremental bar selection |
| Standalone two-sided GBDT | Exploratory challenger | One separately logged design | Tests whether rules omit side information |

Use one common P&L vector per calendar bar. An abstention is zero. This avoids flattering a low-play model by comparing only its best selected trades with every trade from a rule. Then report per-play metrics alongside calendar-bar metrics.

For each fold and candidate, publish:

- number of eligible bars;
- plays and play rate;
- wins, hit rate, and calendar green-rate;
- gross mean, median, and quantiles;
- fee, slippage, funding, and net mean;
- maximum drawdown and worst 1% played outcome;
- long/short mix;
- TP, forced-close, and stop proportions;
- exact versus ambiguous label counts;
- paired delta versus champion;
- turnover and failure counts.

The main null is not “accuracy equals 50%.” It is:

`H0: mean(PnL_ML - PnL_champion) <= 0`.

The economic superiority threshold should be stronger:

`mean delta >= 0.02% per incremental played bar`

or another predeclared margin that covers implementation complexity. If ML beats the rule by 0.2 bp, the estimate may be statistically interesting but not worth maintaining.

Also test the union and intersection:

- **rule AND ML:** lower play, potentially higher conditional edge;
- **rule OR high-confidence ML:** higher play, possibly diluted edge;
- **ML veto only:** preserves rule side and lets ML abstain;
- **ML side override:** highest risk of overfit and should be a separate trial.

The veto design is most defensible. It asks the model to identify when a known rule is likely to fail. This is the natural meta-label role and reduces action complexity.

**Decision-ready insight:** The ML model earns adoption only through stable paired incremental net P&L over all eight rules. Winning an accuracy table or selecting a different subset of easy bars is not enough.

## 25. Synthesis: Signal, Data, Validation, And Execution Point In The Same Direction

The major strategies differ along four dimensions:

| Approach | Mechanism | Data advantage | Main trade-off | Evidence for this lane |
|---|---|---|---|---|
| Eight rule families | Predefined threshold logic | Fully compatible with current bars | Lower flexibility, transparent search | Best immediate champion if sweep is honestly logged |
| Logistic reversal | One or few linear lag effects | Needs only completed bars | Misses interactions | Strong mandatory baseline because broad 15m reversal is mostly lag one |
| Shallow GBDT meta-label | Nonlinear veto of rule signals | Uses current free feature set | More trials and calibration risk | Only defensible ML challenger now |
| Standalone GBDT | Chooses side and abstention | Same features, larger policy space | More overfit and action risk | Shadow research only |
| LSTM/TCN/transformer | Learns temporal representations | Usually benefits from far more sequences or L2 | High capacity, weak interpretability | Rejected at 38,400 dependent bar rows |
| Deep LOB model | Learns queue/depth dynamics | Millisecond L2 top levels | Requires recorder, realistic fills, low latency | Inapplicable to current historical data |

Three tensions define the answer.

**First, predictability versus profitability.** The broadest 15-minute study finds highly significant reversal with mean AUC 0.531, yet gross edge peaks around 1.3 bp and no pair clears 5 bp [21]. The mechanism is plausible and persistent, but your required 8-11 bp gross expectancy is much larger. ML may improve ranking, but the published base rate says the margin is thin.

**Second, capacity versus information.** Deep L2 models can reach 59-68% in specialized sub-second tasks [24], and L2 order-flow representations materially beat L1 variants [4]. Your system lacks that state. A transformer cannot reconstruct canceled depth from a completed candle. At current scale, boosting is the better bias-variance compromise.

**Third, iteration speed versus evidential speed.** The laptop can fit thousands of trees rapidly, but only 96 new bars arrive daily. At a 10% play rate, that is fewer than ten trades. DSR and PBO exist because a fast search can outrun the data's ability to falsify candidates [2][15]. Monthly refits and a complete ledger align research speed with evidence.

The user's range statistics create a real opportunity set: 61.824 of 96 daily bars meet a 0.6% high-low threshold on average. Yet the target is ambitious relative to the oracle heuristic: 5.8-14.5% oracle capture versus the supplied 2% real-system norm. This is exactly the setting where transparent rules can beat a flexible optimizer after selection penalties, even if the optimizer wins in sample.

Operationally, the +12-second REST entry is the final convergence point. If the target is 2 bp and two basis points vanish between official open and fill, architecture choice becomes irrelevant. Accurate decision-time simulation and exact first-touch labels are more valuable than another network layer.

**Holistic conclusion:** Rules and ML are not mutually exclusive. The optimal sequence is rules now, GBDT as a vetoing shadow meta-label, clean recorder and fill log, then a frozen paired contest. The evidence does not support replacing the eight rules today, but it does support a tightly bounded ML experiment designed to prove incremental value.

## 26. Final VERDICT

### 26.1 Explicit calls

| Decision | Call | Confidence | Reason |
|---|---|---:|---|
| Use supervised ML as production optimizer now | **REJECT** | **87%** | 6 bp floor, 2-5 bp target, only 38,400 nominal bars, no historical L2, and matched bar-only effects are generally sub-cost |
| Continue eight rule families with locked sweep | **ADOPT** | **91%** | Lower search complexity, direct compatibility with available data, and transparent plateau/PBO accounting |
| Run shallow GBDT in shadow | **ADOPT** | **94%** | Best complexity/data compromise; boosting matches or beats deep recurrent models at 15 minutes in the direct comparison [30] |
| Use logistic reversal baseline | **ADOPT** | **98%** | Broad evidence says much of 15-minute crypto structure is a one-lag reversal [21] |
| Use rule-side plus ML veto/meta-label first | **ADOPT** | **93%** | Answers whether ML selects the rules' winnable bars better while minimizing action-space search |
| Train LSTM, TCN, or transformer now | **REJECT** | **95%** | Data scale and modality do not justify capacity; direct evidence shows no meaningful 15-minute deep advantage |
| Use raw close-direction as primary label | **REJECT** | **99%** | Does not encode TP-first, stop-first, forced close, actual fill, or payoff asymmetry |
| Use first-touch MFE/MAE path label | **ADOPT** | **97%** | Matches the actual lane and triple-barrier logic [22] |
| Treat 55% accuracy as enough | **REJECT** | **99%** | At 6 bp and symmetric payoff it needs more than 0.60% executable move; range is not executable move |
| Quote non-purged inflation as 5-15 accuracy points | **REJECT** | **96%** | Retrieved finance evidence documents severe but metric-specific inflation, not that universal range |
| Assume weeks-months crypto alpha half-life | **REJECT AS GENERAL CLAIM** | **94%** | Persistent multi-year statistical effects contradict a universal number; economic decay is separate |
| Include BTC/ETH lags and clock variables | **ADOPT AS ABLATION** | **76%** | Plausible and published in selected markets, but CRV-specific net edge is unproven |
| Expect funding/OI to add edge | **UNKNOWN** | **82% confidence in unknown status** | OI history is limited and no matched evidence establishes incremental CRV value |
| Claim ML will beat all eight rules after six months | **UNKNOWN** | **91% confidence in unknown status** | Only synchronized shadow results can answer it |
| Promote after six months if every gate passes | **ADOPT CONDITIONAL** | **95%** | The specified 11 folds, t test, plateau, PBO, DSR, cost stress, and final holdout form a coherent hurdle |

### 26.2 The single decision sentence

**Run rules plus the predeclared parameter sweep now; start one shallow GBDT meta-label and one logistic baseline in shadow; do not deploy ML or any deep model; reconsider only after at least six months of clean +12-second decision, fill, fee, funding, and intrabar-path logs, and promote only if the locked GBDT beats every rule on paired net P&L while passing 10/11 positive folds, `t > 2.228`, the 20% plateau, PBO <=5%, DSR, 8-10 bp cost stress, and the untouched holdout.**

This is not “ML never.” It is “ML has not yet earned the right to control this lane.” The only defensible current ML class is shallow gradient boosting, and the non-negotiable evaluation is purged, boundary-gapped, expanding-window, cost- and fill-correct, with every inspected variant in the trial ledger.

## 27. Top Three Ways This Conclusion Could Be Wrong

### 1. CRV has a stronger path-specific edge than broad crypto evidence

The matched studies are dominated by Bitcoin, spot pairs, or other assets. CRVUSDT perpetuals may have unusually strong mean reversion, positioning squeezes, recurring liquidity gaps, or BTC-lag behavior. Your measured **64.4%** high-range share and **0.345%** net oracle could contain a conditional pocket that a GBDT isolates at more than 8-11 bp gross. If six months of exact shadow data show stable paired improvement across sides and regimes, today's rejection should reverse.

### 2. The true execution cost differs by only a few basis points

The conclusion is highly sensitive because the target is 2-5 bp. If real all-in cost is reliably 3-4 bp, more published weak edges become relevant. If +12-second drift, spread, failed exits, and production commissions make it 8-10 bp, even the rules may fail. DEMO commission inconsistency does not resolve this. Exact fill logs are the fastest way to move confidence.

### 3. Path reconstruction or timestamp semantics corrupt the labels

A model trained from 1-minute OHLC can receive the wrong TP/stop order when both barriers touch inside one minute. Trade-tape holes can selectively contaminate volatile bars. Filling at the official open after a +12-second signal can create several basis points of lookahead. Because the desired edge is tiny, label error can reverse the model ranking. Promotion must survive exact-trade labels and pessimistic ambiguous-bar treatment.

## References

1. *Intraday return predictability in the cryptocurrency markets SSRN eLibrary https://papers.ssrn.com › sol3 › Delivery.cfm › S...*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4135239_code2537556.pdf?abstractid=4080253&mirid=1
2. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS ...*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
3. *Cross-Validation - ML4T Diagnostic*. http://ml4trading.io/docs/diagnostic/user-guide/cross-validation
4. *The short-term predictability of returns in order book ...*. https://www.sciencedirect.com/science/article/pii/S0169207024000062
5. *Machine learning approaches to cryptocurrency trading ...*. https://link.springer.com/article/10.1007/s44163-025-00519-y
6. *Price Transmission from Bitcoin to Altcoins: High-Frequency ...*. https://link.springer.com/article/10.1007/s10690-026-09589-z
7. *Cross-Validation | quantopian/mlfinlab | DeepWiki*. https://deepwiki.com/quantopian/mlfinlab/5.2-cross-validation
8. *GitHub - binance/binance-public-data: Details on how to get Binance public data · GitHub*. https://github.com/binance/binance-public-data
9. *Get Funding Rate History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History
10. *Open Interest Statistics | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics
11. *Leakage and the reproducibility crisis in machine-learning-based science - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S2666389923001599
12. *When Alpha Disappears: A One-Switch Benchmark for Decision-Time Leakage in Financial Backtests*. https://arxiv.org/abs/2605.23959
13. *Cryptocurrency factor momentum: Quantitative Finance: Vol 23 , No 12  - Get Access*. https://www.tandfonline.com/doi/full/10.1080/14697688.2023.2269999
14. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
15. *THE PROBABILITY OF BACKTEST OVERFITTING*. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
16. *Compressed Aggregate Trades List | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Compressed-Aggregate-Trades-List
17. *IMPaCT GNN: Imposing invariance with Message Passing in Chronological split Temporal Graphs*. https://arxiv.org/html/2411.10957
18. *Does JEPA Find Alpha? A Feasibility Study of Self-Supervised Representation Learning on Financial Markets*. https://bryanvine.github.io/jepa-trader
19. *What survives honest evaluation? Leakage-safe, search-aware assessment of LLM-driven trading strategy discovery*. https://arxiv.org/abs/2608.27734
20. *Pretrained Time-Series Foundation Models for Financial Return Forecasting*. https://arxiv.org/html/2606.27100v1
21. *Short-horizon mean reversion in cryptocurrency markets:a matched cross-market measurement*. https://arxiv.org/html/2608.21888v1
22. *Data Labelling¶*. https://mlfinpy.readthedocs.io/en/stable/Labelling.html
23. *Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1062940822000833
24. *Frontiers | LiT: limit order book transformer*. https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1616485/full
25. *arxiv.org*. https://arxiv.org/pdf/2102.06189
26. *Trading volume and liquidity provision in cryptocurrency markets - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0378426622001418
27. *High-frequency dynamics of Bitcoin futures: An examination of market microstructure - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S2214845025001188
28. *Deep Order Flow Imbalance: Extracting Alpha at Multiple Horizons from the Limit Order Book by Petter N. Kolm, Jeremy Turiel, Nicholas Westray :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3900141
29. *Maturation of Bitcoin market microstructure: Evidence of institutional-grade liquidity and efficiency (2012–2025) - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S221484502600089X
30. *Short-term bitcoin market prediction via machine learning - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S2405918821000027
31. *Market efficiency of cryptocurrency: evidence from the Bitcoin market | Scientific Reports*. https://www.nature.com/articles/s41598-023-31618-4
32. *When Alpha Disappears: A One-Switch Benchmark for Decision-Time Leakage in Financial Backtests*. https://arxiv.org/pdf/2605.23959
33. *Cryptocurrency Price Prediction Algorithms: A Survey and Future Directions*. https://www.mdpi.com/2571-9394/6/3/34
34. *When Alpha Disappears: A One-Switch Benchmark for Decision-Time Leakage in Financial Backtests*. https://arxiv.org/html/2605.23959
35. *Anticipating Cryptocurrency Prices Using Machine Learning - Alessandretti - 2018 - Complexity - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/10.1155/2018/8983590
36. *Turn-of-the-candle effect in bitcoin returns - PMC*. https://pmc.ncbi.nlm.nih.gov/articles/PMC10015199
37. *6.3.2.3. Cusum Control Charts*. https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc323.htm
38. [
            Monitoring surgical quality: the cumulative sum (CUSUM) approach - PMC
        ](https://pmc.ncbi.nlm.nih.gov/articles/PMC8794397/)
