# Queue Imbalance Signals: Evidence, Failure Modes, and CRVUSDT Deployment

## Executive Summary

- **Terminology Correction**: Cont, Kukanov, and Stoikov study event-based Level-1 order-flow imbalance, or OFI, rather than static queue imbalance; on 50 S&P 500 stocks in April 2010, OFI explains **65%** of 10-second price-change variation, versus **32%** for trade imbalance and **67%** for the joint model [60]. -> The CRVUSDT lab should calculate OFI and static queue imbalance as separate features.
- **One-Tick Predictability**: Gould and Bonart's static best-queue imbalance produces out-of-sample AUCs of **0.752-0.805** for five large-tick Nasdaq stocks but only **0.581-0.642** for five small-tick stocks [20]. -> CRVUSDT deployment should be conditional on relative tick size and spread state.
- **Probability Metric Correction**: Gould and Bonart report mean squared residual reductions of **20%-30%** for large-tick stocks and **2%-6%** for small-tick stocks; the paper does **not** report log-loss [20]. -> The lab should publish log-loss, Brier score, AUC, and calibration rather than relabeling squared-error gains as log-loss gains.
- **Depth Adds Signal Unevenly**: Reported 10-level MLOFI ridge models reduce RMSE by **65%-75%** for large-tick names and **15%-30%** for small-tick names, with ORCL improving from **0.25 to 0.08 ticks** and AMZN from **9.72 to 8.05 ticks** [14]. -> Top-5 and weighted depth deserve testing, but deeper volume should not automatically replace top-1.
- **Fill Risk Reverses the Trade**: Lipton, Pesavento, and Sotiropoulos find an unfavorable-move probability near **90%** at extreme imbalance and estimate that queue/trade interaction removes about **60%** of the theoretical spread captured by a passive fill [53]. -> A price-direction signal must be paired with fill and five-second markout models.
- **State and History Both Matter**: Queue-reactive Hawkes models reject simpler queue-reactive and pure-Hawkes alternatives at **p < 10^-16**, while self- and cross-excitation explain about **60%-80%** of average event intensity [62]. -> The lab's Hawkes branching ratio of 0.276 should enter beside queue state, not replace it.
- **Displayed Size Is Revocable**: Across five US futures case groups, spoof-order cancellation rates are **98.13%-99.83%**, versus genuine flip-order rates of **27.81%-62.47%**; one Michael Franko pattern multiplied displayed volume at an affected price by **50** [55]. -> Raw imbalance should be filtered by order lifetime, add-cancel persistence, and depth replenishment.
- **Maker Economics Are Contrarian**: A live Binance BTC perpetual study finds all simple imbalance strategies negative, a taker strategy near **+1 bp before fees** but unprofitable after a **1.5 bp** fee, and a narrowly specified contrarian maker model at **+0.71 bp per roundtrip** with Sharpe **11.97** under a **0.5 bp rebate** [42]. -> Directional AUC is not an economic acceptance criterion.
- **Extrema Interaction Is Unproven**: The reviewed queue-imbalance papers condition on queue state, tick regime, trade arrival, or spread, but none of the located studies reports a causal local-trough x imbalance coefficient [20][53]. -> The lab's **53.9%** trough-buy result should be treated as a new preregistered interaction test, with causal trough definitions that use no future prices.
- **Highest-EV Lab Path**: The lab's 652,831 L2 samples, 587,865 trades, and 425K mid-prices are sufficient for top-1 QI, L1 OFI, top-5 MLOFI, cancellation persistence, queue-reactive hazards, and trough interactions. -> Begin with blocked logistic and hazard models, then admit deep models only if they improve net executable PnL.

### Table 1. Master table of decision-relevant findings

| Finding | Market and sample | Exact result | Decision for CRVUSDT |
|---|---|---:|---|
| L1 OFI explains short-horizon price changes | 50 S&P 500 stocks, 21 days, April 2010 | R2 **65%** | Build event-based OFI first [60] |
| Trade imbalance is weaker than OFI | Same Cont sample | R2 **32%** alone; **67%** jointly with OFI | Do not substitute signed trades for book events [60] |
| Static QI works best for large ticks | 10 Nasdaq stocks, 2014 | AUC **0.752-0.805** large tick; **0.581-0.642** small tick | Condition on relative tick size [20] |
| Probabilistic gain is tick-sensitive | Same Gould-Bonart sample | MSE residual reduction **20%-30%** versus **2%-6%** | Require CRV-specific calibration [20] |
| Extreme QI creates adverse fills | VOD.L, Q1 2012 | Unfavorable move probability almost **90%** | Model fill and markout jointly [53] |
| Multi-level OFI can reduce error | Named Nasdaq stocks | RMSE reduction **15%-75%** | Test top-5, top-10, and shrinkage [14] |
| QRH needs state plus history | Bund and DAX, 2013-2014 | Excitation explains **60%-80%** of intensity | Combine queue state with lab Hawkes state [62] |
| Spoof orders cancel rapidly | 166 US futures spoofing cases; 5 have rate comparisons | Spoof cancellation **98.13%-99.83%** | Penalize short-lived depth [55] |
| Naive maker fills are adverse | Live Binance BTC perpetual experiments | Expected markout about **-0.8 bp**, or **-0.3 bp** after rebate | Forecast markout, not fill alone [42] |
| Simple imbalance may not survive fees | Same Binance study | Taker **+1 bp pre-fee**, erased by fees | Optimize net executable PnL [42] |

The master finding is a separation principle: **prediction, execution, and manipulation resistance are three different models**, and a feature must pass all three before deployment [42][55].

## What Cont 2014 Actually Proved: OFI, Not Static Queue Imbalance

Cont, Kukanov, and Stoikov use NYSE TAQ quotes and trades for **50 randomly selected S&P 500 stocks**, covering **21 trading days in April 2010**; the baseline aggregation interval is **10 seconds**, with robustness checks from roughly sub-second quote-event windows through **10 minutes** [60]. Their feature is an event accumulator, not a snapshot ratio: each best-bid or best-ask price or size update contributes a signed amount, and interval OFI is the sum of those contributions [60].

For event n, a compact implementation is:

```text
e_n = 1(Pb_n >= Pb_n-1) qb_n - 1(Pb_n <= Pb_n-1) qb_n-1
    - 1(Pa_n <= Pa_n-1) qa_n + 1(Pa_n >= Pa_n-1) qa_n-1
OFI_k = sum(e_n in interval k)
DeltaP_k = alpha + beta * OFI_k + error_k
```

The signs encode four mechanisms: bid additions or upward repricing are positive; bid cancellations or downward repricing are negative; ask additions or downward repricing are negative; and ask cancellations or upward repricing are positive [1][60]. Static QI instead asks whether current displayed bid size exceeds current ask size, so QI can remain unchanged while OFI captures rapid cancellation and replenishment.

### Table 2. OFI and queue-imbalance terminology

| Name | State or flow | Core input | Main interpretation |
|---|---|---|---|
| Static top-1 QI | State | Current best bid and ask sizes | Which best queue is heavier [20] |
| Top-k depth imbalance | State | Current volumes across k levels | Which side has more displayed depth [14] |
| Weighted depth imbalance | State | Distance-weighted volumes | Which nearby side is heavier |
| L1 OFI | Flow | Signed best-quote updates | Net demand created by adds, cancels, and repricing [1] |
| MLOFI | Flow vector | Signed updates at multiple levels | Where in depth net demand changed [14] |
| Trade imbalance | Flow | Buyer- versus seller-initiated trades | Net aggressive flow, excluding passive book changes [60] |

### Table 3. Exact Cont-Kukanov-Stoikov numerical results

| Test | Predictor | Exact result | Interpretation |
|---|---|---:|---|
| Linear price-change regression | OFI | Mean R2 **65%** | Strong contemporaneous short-interval fit [60] |
| Significance frequency | OFI beta | Significant in **97%** of subsamples | Stable within the studied month [60] |
| Nonlinearity test | Quadratic OFI term | Significant in **9%** | Linear form usually sufficient [60] |
| Depth relation | beta versus average depth | R2 **74%** | Impact falls as depth rises [60] |
| Depth exponent | lambda | **0.98** | Approximately inverse depth [60] |
| Restriction test | lambda = 1 | Not rejected for **35 of 50** stocks | Inverse-depth approximation is broadly plausible [60] |
| Competing flow | Trade imbalance alone | R2 **32%** | Aggressive trades omit informative book events [60] |
| Joint flow | OFI plus trade imbalance | R2 **67%** | Trades add only about 2 R2 points [60] |
| Absolute movement | Absolute OFI | R2 **58%** | OFI also explains move magnitude [60] |
| Volume benchmark | Traded volume | R2 **23%** | Volume is substantially weaker [60] |

### Table 4. What the Cont result does and does not establish

| Question | Established? | Evidence | Lab treatment |
|---|---|---|---|
| Does OFI co-move with 10-second price changes? | Yes | Mean R2 **65%** [60] | Replicate on CRV event and clock time |
| Does static QI predict the next tick? | No | Static QI is not the paper's primary regressor | Use Gould-Bonart for this claim |
| Is the relation out-of-sample? | Not in the modern ML sense | Half-hour OLS subsamples, about **180 observations** each [60] | Use chronological holdouts |
| Is it profitable after fees? | Not tested | No executable strategy or fee model | Require net-PnL validation |
| Is causality established? | No | OFI includes price-changing events and may contain mechanical identity [60] | Separate pre-move predictors from contemporaneous attribution |
| Does deeper book state matter? | Left open | Hidden orders and deeper-book dynamics are listed limitations [60] | Add top-5 MLOFI as an ablation |

The exact conclusion is therefore narrower than a trading claim: Cont et al. provide a strong **price-impact accounting relation**, while Gould and Bonart provide the cleaner **one-tick-ahead static-QI classification test** [60][20].

## One-Tick Queue Imbalance Across Tick Regimes

Gould and Bonart define top-queue imbalance as `I = (nb - na)/(nb + na)`, where `nb` and `na` are current best-bid and best-ask queue sizes [20]. They sample **100 observations per stock per day** across **252 trading days**, producing **25,200 observations per stock**, then split each stock randomly into **20,160 training** and **5,040 testing** observations [20]. The target is the sign of the next mid-price change, not the next trade sign [20].

The five large-tick names are MSFT, INTC, MU, CSCO, and ORCL; the five small-tick names are GOOG, AMZN, TSLA, PCLN, and NFLX [20]. This grouping matters because a one-cent tick constrains prices more strongly for low-priced names, making queue depletion a larger fraction of the next-price transition mechanism [20].

### Table 5. Out-of-sample one-tick AUC by stock

| Stock | Tick group | ROC AUC | Gain over 0.5 null |
|---|---|---:|---:|
| MSFT | Large | **0.762** | **0.262** [20] |
| INTC | Large | **0.798** | **0.298** [20] |
| MU | Large | **0.752** | **0.252** [20] |
| CSCO | Large | **0.805** | **0.305** [20] |
| ORCL | Large | **0.770** | **0.270** [20] |
| GOOG | Small | **0.581** | **0.081** [20] |
| AMZN | Small | **0.642** | **0.142** [20] |
| TSLA | Small | **0.602** | **0.102** [20] |
| PCLN | Small | **0.583** | **0.083** [20] |
| NFLX | Small | **0.627** | **0.127** [20] |

### Table 6. Probabilistic error by stock

| Stock | Tick group | Mean squared residual | Reduction versus 0.25 null |
|---|---|---:|---:|
| MSFT | Large | **0.198** | **20.8%** [20] |
| INTC | Large | **0.183** | **26.8%** [20] |
| MU | Large | **0.202** | **19.2%** [20] |
| CSCO | Large | **0.180** | **28.0%** [20] |
| ORCL | Large | **0.195** | **22.0%** [20] |
| GOOG | Small | **0.246** | **1.6%** [20] |
| AMZN | Small | **0.235** | **6.0%** [20] |
| TSLA | Small | **0.243** | **2.8%** [20] |
| PCLN | Small | **0.245** | **2.0%** [20] |
| NFLX | Small | **0.239** | **4.4%** [20] |

The null assigns probability **0.5** to every observation, giving expected AUC **0.5** and mean squared residual **0.25** [20]. The paper calls the large-tick improvements approximately **50%-60%** for binary discrimination and **20%-30%** for probabilistic error, but it does not report classification accuracy or log-loss [20]. Local logistic regression improves slightly over global logistic regression, while small-tick local fits can become non-monotonic, which is a warning against transferring a smooth sigmoid relation to CRVUSDT without testing [20].

## Eight Imbalance Families From Top-1 to MLOFI

A useful feature family separates three choices: **state versus flow**, **depth horizon**, and **weighting rule**. Static state measures are cheap and interpretable, while event-flow measures use the path between snapshots and can distinguish replenishment from cancellation [1]. Multi-level features add information when the best queue is thin or rapidly replaced, but they also expose the model to stale or spoofed volume [14][55].

### Table 7. Feature-capability matrix

| Feature | Levels | Uses updates? | Primary advantage | Primary risk |
|---|---:|---|---|---|
| Top-1 QI | 1 | No | Best documented one-tick signal [20] | Revocable best-quote size |
| Top-5 volume imbalance | 5 | No | Captures nearby support and resistance | Equal weights overvalue distant depth |
| Exponentially weighted imbalance | 5-10 | No | Tunable locality | Decay parameter can overfit |
| Order-count imbalance | 1-5 | No | Distinguishes many small orders from one large order | L2 feeds may omit order identity |
| Microprice | 1 plus spread | No | Converts QI into a price-scale estimate [47] | Weak when spread or QI regime changes |
| L1 OFI | 1 | Yes | Captures additions, cancellations, and repricing [1] | Can be contemporaneous with price move |
| MLOFI | 5-10 | Yes | Locates flow across depth [14] | Collinearity across levels |
| Persistent imbalance | 1-10 | Yes | Discounts rapidly cancelled volume [55] | Requires reliable update sequencing |
| Queue-reactive intensity | 1-5 | Yes | Predicts event and fill hazards [37] | Calibration cost and state sparsity |
| Hawkes plus queue state | 1 or more | Yes | Combines excitation with state [62] | Parameter growth and instability |

### Table 8. Recommended formulas for the lab

| Feature | Formula | Range or unit | Implementation note |
|---|---|---|---|
| QI1 | `(B1-A1)/(B1+A1)` | `[-1,1]` | Match Gould-Bonart [20] |
| QIk | `(sum Bi-sum Ai)/(sum Bi+sum Ai)` | `[-1,1]` | Compute k = 3, 5, 10 |
| Weighted QI | `(sum wi*Bi-sum wi*Ai)/(sum wi*Bi+sum wi*Ai)` | `[-1,1]` | Test `wi=exp(-lambda*(i-1))` |
| Microprice | `(ask*B1 + bid*A1)/(B1+A1)` | Price | Compare with mid and weighted mid [47] |
| L1 OFI | `sum e_n` | Contracts | Preserve signed quote events [60] |
| MLOFI | Vector `(OFI1,...,OFIk)` | Contracts by level | Standardize by level depth [14] |
| Cancel pressure | `(bid cancels-ask cancels)/(all cancels)` | `[-1,1]` | Use 100 ms, 1 s, and burst windows |
| Persistence QI | Time-weighted QI after minimum lifetime | `[-1,1]` | Test 50, 100, 250, 500 ms gates |
| Slope imbalance | Bid-depth slope minus ask-depth slope | Contracts per tick | Robust-scale within day |
| Replenishment ratio | Added volume after depletion / removed volume | Nonnegative | Separate absorption from exhaustion |

Stoikov's microprice is empirically reported as a better short-term predictor than both the mid-price and weighted mid-price, but the accessible article summary does not provide a universal numerical gain [47]. The correct lab response is an ablation, not an assumed ranking.

### Table 9. Named MLOFI error comparisons

| Stock | Best-level OFI RMSE | 10-level MLOFI RMSE | Reduction |
|---|---:|---:|---:|
| AMZN | **9.72 ticks** | **8.05 ticks** | **17%** [14] |
| TSLA | **5.35 ticks** | **4.53 ticks** | **15%** [14] |
| NFLX | **2.03 ticks** | **1.41 ticks** | **31%** [14] |
| ORCL | **0.25 ticks** | **0.08 ticks** | **68%** [14] |
| CSCO | **0.19 ticks** | **0.05 ticks** | **74%** [14] |
| MU | **0.22 ticks** | **0.08 ticks** | **64%** [14] |

The first principal component reportedly captures more than **89%** of cross-level MLOFI variance, which supports ridge regression, PCA, or monotonic depth weights instead of an unconstrained 10-level model [14]. Because this numerical summary is secondary rather than the primary paper, the lab should treat the magnitudes as design guidance and estimate its own top-1 versus top-5 curve.

## Queue-Reactive Intensities Turn Book State Into Fill Hazards

Huang, Lehalle, and Rosenbaum model a constant-reference-price period as a continuous-time Markov jump process with queue state `X(t)=(q_-K,...,q_-1,q_1,...,q_K)` [37]. In Model I, limit-add intensity is `f_i(q)=lambda_L,i(q_i)`, while removal intensity is `g_i(q)=lambda_C,i(q_i)+lambda_M,i(q_i)` [37]. Their Euronext Paris data run from January 2010 through March 2012 and include five displayed levels; experiments use `K=3` because levels 4 and 5 resemble level 3 [37].

### Table 10. Queue-reactive model progression

| Model | State dependence | History dependence | Evidence | Main use |
|---|---|---|---|---|
| Independent Poisson | None | None | Overestimates execution probability [37] | Reject as naive baseline |
| Queue-reactive Model I | Own queue size | None | Matches invariant queue distributions [37] | State-dependent fills |
| Full queue-reactive | Multiple queues | None | Better cross-queue representation [37] | Book simulation |
| QRH-I | Baseline intensity depends on queues | Hawkes kernels | Better AIC/BIC than QR [62] | Event timing |
| QRH-II | Baseline and Hawkes terms scaled by bid/ask queues | Hawkes kernels | Beats pure Hawkes at p < 10^-16 [62] | State plus excitation |
| SAQR | State and order-size aware | Model-dependent | Volatility error about **1%** [40] | Higher-fidelity simulation |

### Table 11. Exact queue-reactive and QRH calibration facts

| Quantity | Bund or France Telecom | DAX or Alcatel-Lucent | Meaning |
|---|---:|---:|---|
| Constant-price samples | Bund **1,207,099** | DAX **417,581** | Large calibration base [62] |
| Average spread | France Telecom **1.43 ticks** | Alcatel-Lucent **1.99 ticks** | Different queue regimes [37] |
| Daily orders | France Telecom **159,250** | Alcatel-Lucent **129,400** | High event intensity [37] |
| Daily trades | France Telecom **7,282** | Alcatel-Lucent **8,626** | Orders greatly outnumber trades [37] |
| QRH likelihood gain | Bund LR p **<10^-16** | DAX LR p **<10^-16** | History adds information [62] |
| Excitation share | About **60%-80%** | About **60%-80%** | Most average intensity can be endogenous [62] |
| QRH-II intensity error | About **10%** | About **10%** | Useful but not exact [62] |
| Mechanical volatility | Model **5 bp** | France Telecom empirical **14 bp** | Book mechanics alone underfit volatility [37] |

The queue-reactive mechanism is economically intuitive: market-order intensity decreases as the same-side queue becomes large, cancellation intensity rises for sufficiently large queues, and insertion intensity also decreases with queue size [62]. QRH-II additionally finds that both bid and ask queues matter and that volume imbalance explains most state variation [62].

### Table 12. Fill probability and adverse-selection evidence

| Book or queue state | Fill result | Five-second or post-fill result | Trading implication |
|---|---:|---:|---|
| Balanced one-tick book, no cancellation assumption | **50%** fill | Unrealistic benchmark | Never assume automatic touch fill [42] |
| Other participants in same setup | **<2%** fill | Queue competition dominates | Queue position is essential [42] |
| Large near-side, small opposite queue | Fill as low as **30%** | Front markout **-0.058 bp**; back **-0.775 bp** | Good direction, poor fill [42] |
| Large near-side, large opposite queue | State-dependent | Front **-0.296 bp**; back **-1.157 bp** | Back-of-queue is toxic [42] |
| Small near-side, large opposite queue | Fill **>90%** | Front **-0.539 bp**; back **-0.763 bp** | High fill flags adverse selection [42] |
| All negative five-second outcomes | Highly likely to fill | Expected about **-0.8 bp** | Fill and markout are negatively linked [42] |
| After best maker rebate | Same fills | About **-0.3 bp** | Rebate does not remove toxicity [42] |
| Logistic fill regression | R2 **0.946** | State variables strongly explain fills | Start with interpretable hazards [42] |

The lab should therefore estimate three labels at every candidate order: `P(fill before cancel)`, `E(markout at 1s,5s | fill)`, and `E(net PnL | action)`. A maker order should be accepted only when `rebate + expected spread capture + conditional markout - opportunity cost` is positive under observed queue position [42].

## Cancellations, Spoofing, and Hidden Liquidity Break Naive QI

Bonart and Gould show that cancellations are not a rare correction: across MSFT, INTC, YHOO, MU, and CSCO, cancellations form **43.8%-46.4%** of best-quote events, while market orders form only **1.7%-3.3%** [61]. Their Nasdaq sample spans March 1 through September 1, 2015, with nanosecond timestamps and tens of millions of events per stock [61].

### Table 13. Cancellation intensity in five Nasdaq stocks

| Stock | Best-quote events | Limit additions | Cancellations | Market orders |
|---|---:|---:|---:|---:|
| MSFT | **59,966,351** | **52.9%** | **45.4%** | **1.7%** [61] |
| INTC | **31,821,544** | **53.1%** | **44.7%** | **2.2%** [61] |
| YHOO | **29,325,492** | **52.7%** | **44.9%** | **2.4%** [61] |
| MU | **25,321,792** | **52.9%** | **43.8%** | **3.3%** [61] |
| CSCO | **24,364,686** | **51.7%** | **46.4%** | **1.9%** [61] |

About **10%** of market orders arrive within roughly `10^-4` seconds of the previous market order, while the minimum observed inter-arrival time is about **0.7 microseconds** [61]. A CRVUSDT pipeline sampled every 100-250 ms can therefore miss the sequence that created a displayed imbalance even when it captures the final snapshot.

### Table 14. Spoof cancellation rates by futures market

| Market | Spoof-order cancellation | Genuine flip-order cancellation | Separation |
|---|---:|---:|---:|
| Copper | **99.11%** | **55.70%** | **43.41 pp** [55] |
| Crude oil | **98.13%** | **30.17%** | **67.96 pp** [55] |
| Natural gas | **99.49%** | **49.24%** | **50.25 pp** [55] |
| VIX | **99.06%** | **62.47%** | **36.59 pp** [55] |
| E-mini S&P 500 | **99.43%-99.83%** | **27.81%-37.90%** | At least **61.53 pp** [55] |

Only **5 of 166** reviewed spoofing cases disclose directly comparable genuine-versus-spoof execution proportions, so the table is powerful but not a population estimate [55]. Spoof orders are generally active for a shorter time than genuine, large-lot, or non-event orders, while cancellation rate alone is insufficient without strategy context [55].

### Table 15. Four integrity failures and practical defenses

| Failure | Observable symptom | Evidence | Defensive feature |
|---|---|---|---|
| Layering or spoofing | Large depth appears, then rapidly cancels | Spoof cancellation **98.13%-99.83%** [55] | Lifetime-weighted QI |
| Fleeting liquidity | Add-cancel response follows a market event at microsecond scale | Tens of millions of add/cancel events [61] | Event-sequence OFI |
| Native iceberg | Displayed peak is smaller than tradeable hidden reserve | Hidden volume is present but unobserved [59] | Replenishment and overfill flags |
| Synthetic iceberg | Repeated child orders replenish a level | Detection must combine order and trade sequences [59] | Refill clustering |
| RPI omission | Feed excludes a class of resting interest | Binance says RPI orders are not visible [70] | Treat public depth as lower bound |
| Snapshot gap | Missing update corrupts all later queue sizes | Binance recommends snapshot plus depth stream [71] | Enforce sequence continuity |
| Cross-venue migration | Liquidity moves to another venue | Crypto books are fragmented | Add venue-relative basis and spread |
| Liquidation shock | Forced flow consumes displayed queues | Bybit exposes side, size, price, and timestamp [72] | Liquidation-regime flag |

The manipulation defense should not attempt to label criminal intent. It should estimate **depth reliability** using observable lifetime, cancellation, replenishment, and cross-level coherence, then downweight unreliable displayed volume [55].

## Extrema x Imbalance: A High-Value but Unproven Interaction

The lab's supplied result says a detected mid-price trough precedes a next-trade buy **53.9%** of the time, versus **51.8%** after a crest, with crests not predicting sells. The reviewed literature does not provide a directly comparable causal `trough x QI` test: Gould and Bonart predict the next mid-price direction from QI, while Lipton et al. condition price and trade-arrival probabilities on QI alone [20][53].

The first risk is lookahead leakage. A local trough defined by prices on both sides of time t is knowable only after future observations, so it can be used for retrospective mechanism analysis but not live entry. The production feature must use a past-only definition, such as a rolling minimum followed by one or more observed upticks, and its signal timestamp must be the confirmation time rather than the minimum time.

### Table 16. Extrema x imbalance hypotheses

| Causal state at signal time | QI or OFI state | Mechanism | Predicted outcome |
|---|---|---|---|
| Confirmed trough | Bid-heavy QI and positive OFI | Rebound plus active replenishment | Strongest buy probability |
| Confirmed trough | Bid-heavy QI but negative OFI | Static support is being cancelled | Weak or false rebound |
| Confirmed trough | Ask-heavy QI and negative OFI | Falling-knife continuation | Sell or abstain |
| Confirmed trough | Ask-heavy QI but positive OFI | Ask absorption and bid recovery | Delayed rebound candidate |
| Confirmed crest | Ask-heavy QI and negative OFI | Adds book confirmation absent from crest alone | Possible sell rescue |
| Confirmed crest | Bid-heavy QI and positive OFI | Breakout continuation | Do not fade crest |
| Neither extremum | Extreme QI | Standard one-tick mechanism | Benchmark QI effect |
| Burst onset | QI aligns with early burst direction | Queue state and self-excitation agree | Larger but shorter-lived edge [62] |

### Table 17. Required nested models for the interaction test

| Model | Predictors | Main comparison | Acceptance statistic |
|---|---|---|---|
| M0 | Intercept and time-of-day | Unconditional base | Log-loss and Brier |
| M1 | Trough, crest | Existing extrema signal | Delta log-loss versus M0 |
| M2 | QI spline or deciles | Queue-only signal | AUC and calibration versus M0 |
| M3 | Trough, crest, QI | Additive combination | Delta log-loss versus M1/M2 |
| M4 | M3 plus trough x QI and crest x QI | Incremental interaction | Block-bootstrap CI |
| M5 | M4 plus L1 OFI | State plus event flow | Out-of-sample delta log-loss |
| M6 | M5 plus MLOFI and cancel persistence | Deeper reliable flow | Net-PnL gain |
| M7 | M6 plus Hawkes/burst state | Excitation-conditioned interaction | Regime stability |

The primary endpoint should be **next mid-price direction**, because the published QI target is the next mid-price move [20]. Next-trade buy should remain a secondary endpoint because a buy trade can occur without moving the mid-price, and the lab already knows that trades aggregate accurately into candles but not that every trade is price-forming.

The interaction adds value only if M4 improves held-out log-loss or Brier score over M3, remains calibrated across days, and improves net executable PnL after the lab's actual fees. A larger interaction coefficient without those three outcomes is not deployment evidence.

## Accuracy, AUC, Log-Loss, and Baseline Discipline

LOB studies often report incompatible targets and metrics. Gould and Bonart report AUC and mean squared residual for a binary next-mid-price target [20]. DeepLOB reports accuracy, precision, recall, and F1 for three-class future-price labels over event horizons [54]. Cont reports contemporaneous regression R2 [60]. These numbers should never be placed in one ranking without target and horizon columns.

### Table 18. FI-2010 benchmark results at selected horizons

| Model | Horizon | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| Random regression | 10 | **48.00%** | **41.80%** | **43.50%** | **41.00%** [54] |
| MCSDA | 10 | **83.66%** | **46.11%** | **48.00%** | **46.72%** [54] |
| C(TABL) | 10 | **78.01%** | **72.03%** | **74.04%** | **72.84%** [54] |
| DeepLOB | 10 | **78.91%** | **78.47%** | **78.91%** | **77.66%** [54] |
| C(TABL) | 50 | **74.81%** | **74.58%** | **74.27%** | **74.32%** [54] |
| DeepLOB | 50 | **75.01%** | **75.10%** | **75.01%** | **74.96%** [54] |
| C(TABL) | 100 | **74.07%** | **73.51%** | **73.80%** | **73.52%** [54] |
| DeepLOB | 100 | **76.66%** | **76.77%** | **76.66%** | **76.58%** [54] |

FI-2010 covers five Nasdaq Nordic stocks over **10 consecutive days**; one setup uses anchored day-by-day forward splits, while another trains on seven days and tests on three [54]. Its useful role is architecture benchmarking, not proof that a model transfers to Binance CRVUSDT.

### Table 19. LOBFrame shows tick regime dominates headline accuracy

| Tick group | Horizon | Mean MCC without threshold | Additional result |
|---|---:|---:|---|
| Small tick | H10 | **0.11** | SD **0.04** [38] |
| Medium tick | H10 | **0.13** | SD **0.03** [38] |
| Large tick | H10 | **0.29** | Highest short-horizon MCC [38] |
| Small tick | H50 | **0.04** | SD **0.029** [38] |
| Medium tick | H50 | **0.085** | Weak discrimination [38] |
| Large tick | H50 | **0.36** | Strongest reported group result [38] |
| Small tick | H100 | **0.01** | Near-zero MCC [38] |
| Large tick | H100 | **0.26** | Signal remains material [38] |

LOBFrame studies **15 Nasdaq stocks from 2017-2019** and explicitly states that historical-only backtesting requires assumptions of timely execution, certain fills, zero impact, and zero transaction costs [38]. Probability thresholds can push reported large-tick F1 above **0.7** and accuracy above **0.9**, but thresholding also reduces coverage and cannot establish profitability [38].

### Table 20. Metric hierarchy for the CRVUSDT study

| Metric | What it answers | Baseline | Failure it catches |
|---|---|---|---|
| AUC | Does ranking separate up from down? | **0.5** | Weak discrimination [20] |
| Log-loss | Are probabilities sharp and honest? | Empirical-class prior | Overconfident errors |
| Brier score | Are probability levels accurate? | Prior-probability forecast | Miscalibration [7] |
| Reliability curve | Does predicted 0.60 occur about 60%? | Diagonal | Regime-dependent bias [5] |
| MCC | Is three-class prediction balanced? | **0** | Class-imbalance inflation [38] |
| Coverage | How often does a threshold trade? | 100% unfiltered | Cherry-picked high confidence |
| Net bp per opportunity | Does edge exceed cost? | **0 bp** | Fee and spread erosion [42] |
| Net bp per fill | Does passive execution pay? | Rebate-only outcome | Adverse selection [42] |
| Capacity | Does edge survive larger size? | Minimum size | Non-scalability [42] |
| Stability | Does result persist by day/regime? | Same-sign effect | Temporal overfit |

AUC, log-loss, and Brier score should be reported together. Accuracy alone can improve when the no-move class dominates, while AUC alone can remain acceptable despite probabilities too weak to clear transaction costs.

## Which Imbalance Features Survive Transaction Costs?

The strongest direct crypto evidence is cautionary. In live Binance linear BTC perpetual experiments, simple imbalance maker strategies fill mainly when subsequent returns are unfavorable, while a taker strategy earns about **+1 bp before fees** but loses its edge after a **1.5 bp** taker fee [42]. The same study assumes a best-tier **0.5 bp maker rebate** and finds a narrowly tuned logistic contrarian strategy with average **+0.71 bp per roundtrip**, Sharpe **11.97**, p-value **0.0160**, and **654 fills per day** [42]. The authors warn that minimum order size and the best rebate are essential and that the result is unlikely to scale [42].

### Table 21. Economic-survival evidence

| Signal or simulator | Gross result | Cost or fill result | Honest verdict |
|---|---:|---:|---|
| Static QI predictor, Gould-Bonart | AUC up to **0.805** | No fee or trading simulation | Predictive only [20] |
| Cont OFI | R2 **65%** | No executable strategy | Impact model, not alpha proof [60] |
| Lipton passive fill | Avoids quoted spread in theory | About **60%** of theoretical capture lost | Adverse-selection warning [53] |
| Cartea volume-imbalance control | Profits reported as considerably higher | Accessible summary gives no exact fee-adjusted amount | Promising but not independently sized [32] |
| Naive Binance maker | Not applicable | Nearly **-60%**, Sharpe **-109.0** | Reject [42] |
| Binance imbalance taker | About **+1 bp** pre-fee | **1.5 bp** taker fee erases profit | Reject at stated fee [42] |
| Binance logistic contrarian maker | **+0.71 bp** per roundtrip | Includes **1 bp** roundtrip rebate | Tentative, minimum size only [42] |
| Binance random-forest maker | Model-based | **-0.39 bp**, Sharpe **-34.28** | Reject [42] |
| LOBFrame deep forecast | Accuracy can exceed **0.9** after thresholding | Assumes zero cost, zero impact, certain execution | No economic proof [38] |
| Queue-reactive fill model | More realistic fill probabilities | Poisson baseline overestimates fills | Required simulator component [37] |

### Table 22. Expected survival by feature family

| Feature | Prediction durability | Turnover | Manipulation exposure | Expected net survival |
|---|---|---|---|---|
| Raw top-1 QI taker | Medium in large-tick states | Very high | High | Low |
| Raw top-5 depth | Medium | High | Very high | Low |
| L1 OFI | Medium-high | High | Medium | Medium if used as filter |
| MLOFI with ridge | Medium-high | High | Medium-high | Medium |
| Microprice deviation | Medium | High | High | Low-medium |
| Persistent QI | Medium | Medium | Lower | Medium-high |
| QI plus queue-reactive fill | Medium | Selective | Medium | High for execution |
| Contrarian maker against prevailing QI | State-dependent | Medium | Medium | Tentative high at low fees [42] |
| Trough plus reliable positive OFI | Unproven | Lower if selective | Lower | Highest research priority |
| Deep LOB classifier | Potentially high | Model-dependent | Learns unstable artifacts | Unknown until net backtest |

The likely survivor is not a standalone imbalance direction rule. It is an **action filter** that decides when to join, cancel, cross, or abstain after accounting for fill probability and adverse markout [42].

## CRVUSDT Data Architecture and Validation

Binance advises maintaining a local book with a depth snapshot plus incremental depth updates [71]. Its aggregate-trade stream groups same-price, same-taking-side fills every **100 ms** and excludes insurance-fund and ADL trades [44]. RPI orders are also excluded from displayed public-book messages, so the lab's L2 state is an incomplete but still usable public-liquidity view [70].

### Table 23. Venue-feed facts that shape transferability

| Venue or source | Observable data | Exact fact | Relevance |
|---|---|---|---|
| Binance USD-M | Depth stream and snapshot | Snapshot plus depth maintains local book [71] | Enforce sequence integrity |
| Binance USD-M | Aggregate trades | Same price and taking side aggregated every **100 ms** [44] | Trade bursts are feed-defined partly |
| Binance USD-M | Public depth | RPI orders excluded [70] | Displayed imbalance is incomplete |
| BitMEX | L2 updates | Price-level id is unique and supports update/delete [73] | Venue schemas differ |
| MEXC futures | Contract depth | Updates every **200 ms** [74] | Sampling cadence affects QI |
| Coinbase Exchange | BBO fields | Best bid and ask indicate anticipated BBO after matching [75] | Event semantics differ |
| Upbit | WebSocket order book | Provides subscription payloads for order-book data [76] | Cross-venue portability needs adapters |
| Hyperliquid | Onchain perps and spot | Both use order books [77] | Onchain visibility differs from Binance |
| Kalshi | Incremental order book | Streams real-time price-level changes [78] | State reconstruction is universal |
| Polymarket | Market WebSocket | Streams book changes, prices, and trades [79] | Event-target definitions differ |
| Bybit | Liquidation stream | Side, size, price, and millisecond timestamp are exposed [72] | Liquidation regimes can be modeled |
| Coinalyze | Intraday derivatives history | Retains only **1,500-2,000** intraday points [80] | External backfill may be shallow |

### Table 24. CRVUSDT feature ablation ladder

| Stage | Added features | Parameters | Required improvement |
|---|---|---:|---|
| A0 | Time-of-day, spread, volatility | Low | Establish honest baseline |
| A1 | QI1 continuous plus deciles | Low | Positive held-out delta log-loss |
| A2 | QI3, QI5, QI10 | Medium | A2 beats A1 after complexity penalty |
| A3 | Weighted QI and microprice | Medium | Better calibration or net bp |
| A4 | L1 OFI over 100 ms, 1 s, burst | Medium | Stable gain across days |
| A5 | MLOFI levels 1-5 with ridge | Medium | Gain over L1 OFI |
| A6 | Cancellation and persistence | Medium | Lower spoof-sensitive loss |
| A7 | Queue-reactive fill hazards | Medium-high | Better fill log-loss |
| A8 | Trough/crest interactions | Medium | Interaction CI excludes zero |
| A9 | Hawkes branching and burst state | High | Incremental net PnL |
| A10 | Deep sequence model | Very high | Beats A9 net of latency and compute |

### Table 25. Leakage-resistant split design

| Split component | Rule | Why | Failure prevented |
|---|---|---|---|
| Time order | Train earliest, validate middle, test latest | Markets are nonstationary | Random-split leakage |
| Purge | Remove overlapping label horizons at boundaries | Future moves share events | Label overlap |
| Embargo | Delay next fold by maximum horizon | Nearby states are autocorrelated | Boundary dependence |
| Daily blocks | Bootstrap complete day or multi-hour blocks | Events are clustered | False narrow CIs |
| Burst grouping | Keep one burst in one fold | Median lab burst is 14 trades | Burst leakage |
| Extremum timestamp | Use confirmation time | Trough may require future observation | Lookahead bias |
| Book integrity | Exclude sequence gaps | One missed update corrupts future state | State error |
| Fee schedule | Use actual account tier and rebates | Fee determines sign of edge [42] | Fictional profitability |
| Queue position | Simulate volume ahead and cancellation | Touch does not mean fill [42] | Optimistic fills |
| Final lockbox | Evaluate once after model freeze | Multiple testing inflates discovery | Selection bias |

The 48-hour sample supports a high-powered event-level test but a weak regime test because it covers only a small number of daily cycles. The 90-day candles can define volatility, trend, funding, and cross-coin regimes, but they cannot reconstruct historical queue state.

## Synthesis

Cont's OFI, Gould-Bonart QI, Huang-Lehalle-Rosenbaum queue-reactive models, Wu-Rambaldi-Muzy-Bacry QRH, and the Binance maker study answer different questions. OFI explains price changes from signed book events; QI ranks the next mid-price direction; queue-reactive models forecast event and fill hazards; QRH adds endogenous history; and the Binance study evaluates executable maker economics [60][20][37][62][42].

### Table 26. Cross-cutting comparison

| Framework | Mechanism | Horizon | Evidence strength | Main trade-off |
|---|---|---|---|---|
| Cont L1 OFI | Net quote-event pressure | 10 seconds baseline | 50 stocks, R2 **65%** [60] | Partly contemporaneous |
| Gould-Bonart QI | Relative best-queue depletion risk | Next mid-price tick | 10 stocks, AUC **0.581-0.805** [20] | Tick-regime dependence |
| Lipton quote model | Queue diffusion plus trade arrival | Next quote or trade | VOD.L, adverse probability near **90%** [53] | Extreme-state calibration error |
| MLOFI | Signed depth changes | Short horizon | RMSE gains **15%-75%** [14] | Dimensionality and spoofing |
| Queue-reactive | State-dependent Poisson intensities | Next event or fill | Real Euronext calibration [37] | Omits flow memory |
| QRH | State plus self/cross excitation | Event time | p **<10^-16** versus simpler models [62] | Many parameters |
| Persistent QI | Durable displayed pressure | 100 ms to seconds | Mechanism supported by cancellation data [55] | Threshold choice |
| DeepLOB | Learned spatial-temporal state | 10-100 events | F1 up to **77.66%** in shown benchmark [54] | Economic realism absent |
| Binance contrarian maker | Fill-toxicity reversal | Fill plus 5-second markout | **+0.71 bp**, Sharpe **11.97** under best rebate [42] | Low capacity and assumption sensitivity |
| Trough x imbalance | Reversal state plus queue confirmation | Next trade or tick | No direct published estimate located | Highest novelty and leakage risk |

Three tensions matter. First, a bid-heavy queue predicts an upward price move but can reduce the probability that a buy limit order fills; when the order finally fills, the book may already be reversing [42]. Second, deeper displayed volume can reduce forecast error while increasing exposure to spoofed or hidden liquidity [14][55][59]. Third, a high AUC can coexist with negative trading PnL because a one-tick expected move is smaller than the taker fee or because maker fills select adverse paths [20][42].

The holistic decision rule is therefore: use QI and OFI to estimate direction, queue-reactive state to estimate fill, cancellation persistence to estimate reliability, and markout plus actual fees to choose the action. No single imbalance statistic spans all four mechanisms.

## APPLICATION TO OUR LAB

### Table 27. Ranked actions by expected value

| Rank | Action | Expected value | Why now | Kill criterion |
|---:|---|---|---|---|
| 1 | Reconstruct integrity-checked L2 event stream | Very high | All later features depend on sequence correctness [71] | Any unresolved update gaps |
| 2 | Compute QI1 and L1 OFI separately | Very high | They represent state versus flow [1][20] | No held-out gain over baseline |
| 3 | Test causal trough x QI1 x OFI | Very high | Directly extends the lab's **53.9%** trough-buy finding | Interaction fails blocked CI |
| 4 | Add 50-500 ms persistence and cancel pressure | High | Spoof cancellations exceed **98%** in cases [55] | No robustness or PnL gain |
| 5 | Fit queue-reactive fill and markout models | High | Fill probability and return are negatively linked [42] | Calibration no better than empirical bins |
| 6 | Add top-5 MLOFI with ridge | Medium-high | Multi-level RMSE gains reach **15%-75%** [14] | No gain over OFI1 |
| 7 | Condition on Hawkes and burst state | Medium-high | QRH excitation explains **60%-80%** of intensity [62] | Branching feature adds no OOS value |
| 8 | Build maker/taker/abstain policy | Medium-high | Taker **+1 bp** can be erased by fees [42] | Net PnL <= 0 after conservative fills |
| 9 | Add cross-coin regimes from BICO, HOME, BEAT | Medium | 90-day candles expand regime coverage | No stable interaction |
| 10 | Train deep sequence model | Low initially | DeepLOB benchmark F1 is strong [54] | Must beat interpretable stack after costs |

### Table 28. Exact first-pass feature set

| Group | Features | Windows or levels | Normalization |
|---|---|---|---|
| Static state | QI1, QI3, QI5, QI10 | Every valid snapshot | Per-day robust scale |
| Weighted state | Exponential QI | lambda grid 0.25, 0.5, 1, 2 | Keep in `[-1,1]` |
| Price state | Spread, microprice-mid, relative tick | Snapshot | Divide by tick or mid |
| Event flow | OFI1 | 100 ms, 250 ms, 1 s, burst | Divide by median L1 depth |
| Multi-level flow | OFI levels 1-5 | Same windows | Level-wise depth scale |
| Cancellation | Cancel QI, cancel/add ratio | 100 ms to 5 s | Event-count and volume versions |
| Persistence | QI after lifetime gate | 50, 100, 250, 500 ms | Same QI formula |
| Extrema | Causal trough, causal crest | Multiple past-only radii | Timestamp at confirmation |
| Excitation | Hawkes intensity, branching state | Event time | Refit only on training window |
| Burst | Age, size, early decidedness | Lab's 1-second burst rule | Avoid using future burst end |
| Execution | Volume ahead, estimated fill hazard | Per candidate order | Side-symmetric coding |
| Regime | Volatility, funding, liquidation proxy | 1 m, 5 m, 1 h | Training-only quantiles |

### Table 29. Four labels prevent target confusion

| Label | Definition | Published analogue | Use |
|---|---|---|---|
| Y1 next trade side | Buyer- versus seller-initiated next trade | Lipton trade arrival [53] | Compare with existing 53.9% result |
| Y2 next mid move | Sign of next mid-price change | Gould-Bonart [20] | Primary queue-direction target |
| Y3 fill | Candidate order fills before cancel/horizon | Queue-reactive model [37] | Maker execution target |
| Y4 markout | Mid return 1 s and 5 s after fill | Binance maker study [42] | Adverse-selection target |
| Y5 net action value | Realized PnL after fees and slippage | Binance cost case [42] | Final policy target |

### Table 30. Go/no-go gates

| Gate | Minimum requirement | Reason | Decision |
|---|---|---|---|
| Data | No unresolved sequence discontinuity | Corrupt queues invalidate all QI | Stop pipeline if failed |
| Direction | Positive locked-test delta log-loss | AUC alone is insufficient | Reject feature if failed |
| Calibration | Reliability slope near 1 with narrow block CI | Action values need probabilities | Recalibrate or reject |
| Interaction | Trough x QI gain over additive M3 | Tests actual research question | Do not claim synergy otherwise |
| Fill | Better log-loss than state-bin frequency | Queue model must add information | Keep empirical bins if failed |
| Markout | Positive conditional EV after rebate | High fill can be toxic [42] | Reject maker state if failed |
| Taker | Expected move exceeds fee plus slippage | **1 bp** can lose to **1.5 bp** [42] | Abstain if failed |
| Stability | Same effect sign across day blocks and regimes | Forty-eight hours is narrow | Collect more days if unstable |
| Capacity | PnL remains positive above minimum size | Best published maker result may not scale [42] | Cap size or reject |
| Multiple testing | Survives false-discovery control across feature grid | Many levels and windows inflate chance | Confirm in lockbox |

### Table 31. Implementation sequence

| Phase | Work | Output | Decision point |
|---|---|---|---|
| 1 | Validate depth sequence and snapshot joins | Integrity report | Proceed only with continuous books |
| 2 | Generate QI1, OFI1, spread, microprice | Baseline feature store | Verify side symmetry |
| 3 | Reproduce Gould-style next-mid model | AUC, log-loss, Brier, calibration | Estimate CRV tick regime |
| 4 | Add causal trough and crest | Additive model M3 | Confirm prior trough effect live-causally |
| 5 | Add interaction terms | Model M4 | Test incremental predictive power |
| 6 | Add persistence and MLOFI | Models M5-M6 | Retain only stable features |
| 7 | Fit fill and markout hazards | Execution simulator | Reject optimistic touch fills |
| 8 | Evaluate maker, taker, abstain | Net-PnL ledger | Apply actual account fees |
| 9 | Condition on Hawkes/burst regimes | Model M7 | Test state-history complementarity |
| 10 | Lock model and evaluate final period once | Research verdict | Deploy, collect more data, or stop |

The highest-value experiment is **not** a 10-level neural network. It is a four-way causal comparison of `trough only`, `QI/OFI only`, `additive trough + imbalance`, and `trough x reliable imbalance`, evaluated on next-mid direction and net executable PnL. The result should be reported as an interaction only if it improves a proper probability score and the fee-aware action policy.

## References

1. *Order Flow Imbalance (OFI) | QuestDB*. https://questdb.com/docs/cookbook/sql/finance/order-flow-imbalance
2. *Returns and Order Flow Imbalances: Intraday Dynamics and ...*. https://arxiv.org/html/2508.06788v4
3. *How Order Book Imbalances Predict Price Moves Before They ...*. https://medium.com/@thewealthacademyyt/how-order-book-imbalances-predict-price-moves-before-they-happen-crystal-ball-series-part-2-fd9fc66f86a5
4. *The Price Impact of Order Book Events - arXiv.org*. https://arxiv.org/abs/1011.6402
5. *Brier Score vs Log Loss vs Calibration - MetricGate*. https://metricgate.com/blogs/brier-score-vs-log-loss-vs-calibration
6. *Prediction Market Liquidity: How Depth, Spread, and Slippage ...*. https://marketmath.io/blog/prediction-market-liquidity
7. *Calibration Checks: Brier Score and Reliability Diagrams*. https://www.statstest.com/calibration-checks-brier-score-reliability-diagrams
8. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a ...*. https://arxiv.org/abs/1512.03492
9. *Queue Position Value: A Large-Scale Empirical Study of Limit ...*. https://themicrostructurelab.substack.com/p/queue-position-value-a-large-scale
10. *Trade Arrival Dynamics and Quote Imbalance in a Limit Order ...*. https://lydieberget.github.io/second-brain/papers/lipton-quote-imbalance
11. *Queue-reactive Hawkes models for the order flow*. https://arxiv.org/abs/1901.08938
12. *Market Simulation under Adverse Selection - arXiv.org*. https://arxiv.org/html/2409.12721v2
13. *Forecasting High Frequency Order Flow Imbalance*. https://arxiv.org/abs/2408.03594
14. *Multi-Level Order-Flow Imbalance (MLOFI) - emergentmind.com*. https://www.emergentmind.com/topics/multi-level-order-flow-imbalance-mlofi
15. *Order flow and cryptocurrency returns☆, - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1386418126000029
16. *Order Book Imbalance Trading: Research-Backed Strategies and ...*. https://electronictradinghub.com/leveraging-limit-order-book-imbalances-for-profitable-trading-a-deep-dive-into-recent-research-and-practical-tools/
17. *Deep Order Flow Imbalance: Extracting Alpha at Multiple ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3900141
18. *Simulating and analyzing order book data: The queue-reactive model*. https://arxiv.org/abs/1312.0563
19. *Order spoofing, price impact, and market quality - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0927538X26000235
20. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a ...*. https://arxiv.org/pdf/1512.03492
21. *Does Orderbook Imbalance Predict Crypto Returns? A 24-Asset ...*. https://imbalancelabs.com/research/orderbook-imbalance-predictive-power
22. *Order-Book Perpetuals: A New Playbook for Crypto Traders*. https://quantstrategy.io/blog/order-book-perpetuals-a-new-playbook-for-crypto-traders
23. *Microprice - ArXiv Second Brain*. https://lydieberget.github.io/second-brain/methods/microprice
24. *The Price Impact of Order Book Events by Rama Cont, Arseniy Kukanov, Sasha Stoikov :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1712822
25. [[PDF] Universal features of price formation in financial markets: perspectives from deep learning | Semantic Scholar](https://www.semanticscholar.org/paper/Universal-features-of-price-formation-in-financial-Sirignano-Cont/1a8dfa7978e5f528fa52d6a5db3b94964073370a)
26. *Deep order flow imbalance: Extracting alpha at multiple horizons from the limit order book - Kolm - 2023 - Mathematical Finance - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/abs/10.1111/mafi.12413
27. *GitHub - jvallikivi/lobsim: Simple Experimental Limit Order Book Simulation · GitHub*. https://github.com/jvallikivi/lobsim
28. *Enhancing trading strategies with order book signals: Applied Mathematical Finance: Vol 25 , No 1  - Get Access*. https://www.tandfonline.com/doi/full/10.1080/1350486X.2018.1434009
29. *Universal features of price formation in financial markets: perspectives from Deep Learning*. https://arxiv.org/abs/1803.06917
30. *Market Simulation under Adverse Selection*. https://arxiv.org/abs/2409.12721
31. *Enhancing trading strategies with order book signals*. https://ideas.repec.org/a/taf/apmtfi/v25y2018i1p1-35.html
32. *Enhancing Trading Strategies with Order Book Signals by Álvaro Cartea, Ryan Francis Donnelly, Sebastian Jaimungal :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2668277
33. *DeepLOB: Deep Convolutional Neural Networks for Limit Order Books*. https://arxiv.org/abs/1808.03668
34. [
        Enhancing trading strategies with order book signals
      -  King's College London](https://kclpure.kcl.ac.uk/portal/en/publications/enhancing-trading-strategies-with-order-book-signals)
35. *Cont Swissquote2018*. https://www.epfl.ch/schools/cdm/wp-content/uploads/2019/02/Cont-Swissquote2018.pdf
36. *Fee Structure and Order Flow Informativeness in the Cryptocurrency Market | Springer Nature Link*. https://link.springer.com/chapter/10.1007/978-3-032-18109-1_13
37. *Simulating and analyzing order book data: The queue-reactive model*. https://arxiv.org/pdf/1312.0563
38. *Deep Limit Order Book Forecasting A microstructural guide*. https://arxiv.org/html/2403.09267v1
39. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book - ArXiv Second Brain*. https://lydieberget.github.io/second-brain/papers/gould-bonart-queue-imbalance
40. *A Novel Approach to Queue-Reactive Models: The Importance of Order Sizes*. https://arxiv.org/pdf/2405.18594
41. *Order Book Filtration and Directional Signal Extraction at High Frequency*. https://arxiv.org/html/2507.22712v1
42. *The Market Maker’s Dilemma:Navigating the Fill Probability vs. Post-Fill Returns Trade-Off*. https://arxiv.org/html/2502.18625v2
43. *Order Book | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/market-data/websocket-api/Order-Book
44. *Aggregate Trade Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Aggregate-Trade-Streams
45. *Trade arrival dynamics and quote imbalance in a limit order book*. https://arxiv.org/abs/1312.0514
46. *High resolution microprice estimates from limit orderbook data using hyperdimensional vector Tsetlin Machines*. https://arxiv.org/abs/2411.13594
47. *The micro-price: a high-frequency estimator of future prices: Quantitative Finance: Vol 18 , No 12  - Get Access*. https://www.tandfonline.com/doi/full/10.1080/14697688.2018.1489139
48. *The price impact of order book events: market orders, limit orders and cancellations: Quantitative Finance: Vol 12 , No 9  - Get Access*. https://www.tandfonline.com/doi/full/10.1080/14697688.2010.528444
49. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book by Martin Gould, Julius Bonart :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2702117
50. *From Glosten-Milgrom to the whole limit order book and applications to financial regulation M*. https://arxiv.org/pdf/1902.10743v2
51. *Spoofing and Price Manipulation in Order Driven Markets by Álvaro Cartea, Sebastian Jaimungal, Yixuan Wang :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3431139
52. *Transformers for limit order books*. https://arxiv.org/pdf/2003.00130
53. *Trade arrival dynamics and quote imbalance in a limit order book*. https://arxiv.org/pdf/1312.0514
54. *I*. https://arxiv.org/pdf/1808.03668
55. *Spoofing in US futures markets: an interdisciplinary approach | Capital Markets Law Journal | Oxford Academic*. https://academic.oup.com/cmlj/article/20/3/kmaf012/8257809
56. *On Detecting Spoofing Strategies in High Frequency Trading*. https://arxiv.org/abs/2009.14818
57. *Dataset - etsin.fairdata.fi*. https://etsin.fairdata.fi/dataset/73eb48d7-4dbc-4a10-a52a-da745b47a649
58. *Information content of order imbalance in the index options market - ScienceDirect*. http://sciencedirect.com/science/article/abs/pii/S1059056021002367
59. *CME Iceberg Order Detection and Prediction*. https://arxiv.org/pdf/1909.09495
60. *The price impact of order book events*. https://arxiv.org/pdf/1011.6402
61. *Latency and Liquidity Provision in a Limit Order Book*. https://ar5iv.labs.arxiv.org/html/1511.04116
62. *arxiv.org*. https://arxiv.org/pdf/1901.08938
63. *Binance to Adjust Tick Size for USDⓈ-M Perpetual Futures Contracts | Binance News on Binance Square*. https://www.binance.com/en/square/post/04-17-2026-binance-to-adjust-tick-size-for-usd-m-perpetual-futures-contracts-313440156716145
64. *Binance to Adjust Tick Sizes for 14 USDⓈ-M Perpetual Futures Contracts | Binance News on Binance Square*. https://www.binance.com/en/square/post/06-09-2026-binance-to-adjust-tick-sizes-for-14-usd-m-perpetual-futures-contracts-332178184611314
65. *Diff Book Depth Streams | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/coin-margined-futures/websocket-market-streams/Diff-Book-Depth-Streams
66. *Exchange Information | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Exchange-Information
67. *Diff Book Depth Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Diff-Book-Depth-Streams
68. *Learning the Spoofability of Limit Order Books With Interpretable Probabilistic Neural Networks*. https://arxiv.org/html/2504.15908v1
69. *Order Book | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/websocket-api/Order-Book
70. *http://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams*. http://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams
71. *http://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/websocket-api*. http://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/websocket-api
72. *http://bybit-exchange.github.io/docs/v5/websocket/public/all-liquidation*. http://bybit-exchange.github.io/docs/v5/websocket/public/all-liquidation
73. *http://bitmex.com/app/wsAPI*. http://bitmex.com/app/wsAPI
74. *http://mexc.com/api-docs/futures/websocket-api/order-book-depth*. http://mexc.com/api-docs/futures/websocket-api/order-book-depth
75. *http://docs.cdp.coinbase.com/exchange/websocket-feed/channels*. http://docs.cdp.coinbase.com/exchange/websocket-feed/channels
76. *http://global-docs.upbit.com/reference/websocket-orderbook*. http://global-docs.upbit.com/reference/websocket-orderbook
77. *http://hyperliquid.gitbook.io/hyperliquid-docs*. http://hyperliquid.gitbook.io/hyperliquid-docs
78. *http://docs.kalshi.com/websockets/orderbook-updates*. http://docs.kalshi.com/websockets/orderbook-updates
79. *http://docs.polymarket.com/trading/orderbook*. http://docs.polymarket.com/trading/orderbook
80. *http://api.coinalyze.net/v1/doc*. http://api.coinalyze.net/v1/doc
