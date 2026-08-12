# Quantum Market Models: Evidence, Limits, and CRV Tests

## Executive Summary

- **Best Near-Term Signal**: The lab's **TROUGH -> next-trade buy rate is 53.9%**, versus a **51.8%** buy rate after a CREST; the asymmetry rejects the proposed rule "crest = sell" and makes trough-conditioned order-flow prediction the first research priority.
- **Quantum Cognition Is Empirical**: Busemeyer and Wang tested the parameter-free QQ equality in **70 national surveys and 2 laboratory experiments**, with survey samples of **651-3,006** and most above **1,000**; the aggregate QQ deviation was nonsignificant at **p=.4625**, even though question-order effects were significant at **p=.0004** [2].
- **Quantum Cognition Is Not Quantum Alpha**: The QQ result concerns context-sensitive human judgments, while the CRV problem concerns a labeled sequence of aggressive fills; Khrennikov's probability-interference language can motivate a state representation, but it does not supply a profitable Binance estimator [2][54].
- **Schrodinger Pricing Has One Quantified but Weak Validation**: A Tehran Stock Exchange study of **30 call-option symbols over 2016-2022** reports Schrodinger **MAE 15.321**, versus **42.184** for Heston, **175.882** for binomial, and **416.507** for Black-Scholes, but the paper also identifies an in-sample error boxplot and does not document a clean walk-forward split [11].
- **Wave Equations Are Mostly Reparameterizations**: Ivancevic defines option-price density as **|psi|^2** in a nonlinear Schrodinger equation, while Li and Liang use synthetic cases with **S0=20, K=20, T=1, r=10%, sigma=25%**; neither result demonstrates live-trading alpha [31][19].
- **Superposition Until Fill Is a New Lab Model, Not an Established Fact**: Piotrowski and Sladkowski model quantum strategy states and transaction measurement, but the searched literature did not locate a trade-level implementation in which a pending CRV event is literally both buyer- and seller-initiated until exchange execution [24].
- **Extrema Evidence Supports Conditional Reversal, Not Symmetry**: Osler's **6-firm, 3-currency** stop-loss study finds a **60.8%** bounce rate at published levels versus **56.2%** at random levels, with **13 of 16** firm-currency comparisons significant; the mechanism is clustered orders around levels, not a universal sine-wave law [26].
- **Hawkes Is the Strongest Mechanistic Baseline**: The lab's branching ratio **0.276** already measures endogenous clustering, while Hardiman, Bercot, and Bouchaud estimate a near-critical integrated kernel over **1998-2011** and explicitly challenge a simple monotonic reflexivity narrative [5].
- **Power Laws Need Formal Testing**: Clauset, Shalizi, and Newman provide likelihood and goodness-of-fit methods for power-law data, so the lab's exponent **1.21** should be compared with lognormal, Weibull, and cutoff-power-law alternatives rather than accepted from a log-log line [64].
- **Ranked Action**: Test a calibrated two-state probability amplitude against logistic, Hawkes, queue-imbalance, and gradient-boosted baselines on purged walk-forward folds; retain the quantum label only if it adds **out-of-sample log loss, calibration, and net PnL** beyond those controls.

### Table 1. Master evidence map

| # | Research family | Best quantified evidence | Evidence level | Decision for CRV |
|---:|---|---|---|---|
| 1 | Busemeyer-Wang QQ equality | **72 studies**; aggregate order effect **p=.0004**, QQ deviation **p=.4625** [2] | Repeated human experiments | Use only as contextual-probability inspiration |
| 2 | Yukalov-Sornette QDT | **27 people x 200 choices = 5,400** observations [3] | Small controlled experiment | Benchmark a probability-plus-attraction decomposition |
| 3 | Markov critique of quantum cognition | RMSD **.0005** Markov vs **.0045** quantum; BIC **1124.50** vs **1163.17** [12] | Direct countermodel | Require classical nested baselines |
| 4 | Ivancevic adaptive wave model | NLS uses **3 objects**: volatility, market heat, and |psi|2 [31] | Analytic construction | Do not claim empirical validation |
| 5 | Tehran option implementation | Schrodinger RMSE **26.968**, Heston **65.029** [11] | One observational study | Replicate before use |
| 6 | Li-Liang market-force model | Synthetic **5-parameter** option setup [19] | Numerical illustration | Treat as scenario generator |
| 7 | Quantum market games | Demand and supply are quantum strategy states [24] | Theory | No direct fill predictor |
| 8 | Lab trough event | Buy probability **53.9%**, lift **1.10x** | Lab input | Priority 1 signal |
| 9 | Lab crest event | Buy probability **51.8%**, lift **1.05x** | Lab input | Reject symmetric crest-sell rule |
| 10 | Lo-Mamaysky-Wang patterns | **35-day** window plus **3-day** lag; **7/10** NYSE patterns significant [29] | Historical cross-section | Use event studies, not visual labels |
| 11 | Osler support-resistance | **60.8%** vs **56.2%** bounce; **13/16** significant [26] | Institutional-order study | Test clustered liquidity near extrema |
| 12 | Directional change | **13 FX pairs**, **5 years**, thresholds **.01%-5.05%** [13] | Large tick study | Build scale-free event labels |
| 13 | Persistent homology EWS | Best reported PSA **46.15%**, PEA **53.85%** [68] | Retrospective crisis study | Weak standalone classifier |
| 14 | Lab Hawkes | Branching ratio **0.276** | Lab input | Strong endogenous-burst baseline |
| 15 | Hardiman Hawkes | Integrated kernel near **1** over **1998-2011** [5] | Long futures study | Kernel choice and edge correction matter |
| 16 | NIFTY Hawkes OFI | SumExp SPA **p=.743**; CondLaw **p=.257** [16] | One-day forecast study | Compare kernels and uncertainty |
| 17 | Lab bursts | CV **28.3**, median **14 trades** at **1 second** | Lab input | Add burst-phase covariates |
| 18 | Lab arrival tail | CV **78**, exponent **1.21** | Lab input | Run formal tail-model selection |
| 19 | Execution timing | Time between trades changes spread and price adjustment [7] | Microstructure theory and evidence | Model duration as information |
| 20 | L2 queue state | Queue-reactive fill models condition intensities on book state [17] | Modern point-process implementation | Predict fill and sign jointly |

The master map ranks **Hawkes, queue state, and trough conditioning** above Schrodinger dynamics because the first 3 families connect directly to the lab's **583,907 trades** and **425K mid-price samples**.

## 1. Evidence Standard: Separate Mathematics, Metaphor, and Market Alpha

Quantum finance contains at least **4 distinct claims**: quantum probability as a model of judgment, Hilbert-space notation as a state representation, Schrodinger equations as pricing PDEs, and physical quantum causation in markets. Busemeyer-Wang support the first claim with a parameter-free equality, while Ivancevic and Baaquie primarily support the second and third through mathematical constructions [2][31][41]. No cited study demonstrates that CRVUSDT traders are physical qubits or that market orders exhibit laboratory entanglement.

### Table 2. Vocabulary that the lab should use precisely

| Term | Mathematical meaning | Market translation | Permitted claim |
|---|---|---|---|
| Superposition | State `|psi>=alpha|B>+beta|S>` with **2 amplitudes** | Unresolved probability of next aggressive side | A compact latent-state model |
| Born rule | `P(B)=|alpha|^2`, `P(S)=|beta|^2`, sum **1** | Convert state to calibrated class probabilities | A link-function choice, not particle physics |
| Collapse | Observation selects **1 label** | Binance reports buyer- or seller-initiated trade classification | A measurement analogy |
| Interference | Total probability contains an additional context term | L2 context changes side probability beyond additive features | A testable interaction term [2] |
| Mixed state | Density matrix represents population uncertainty | Heterogeneous traders or latent regimes | Better than a pure state when agents differ |
| Entanglement | Nonseparable joint state across **2+ subsystems** | Only justified if a nonseparable probability model beats classical dependence | Do not infer from correlation |

### Table 3. Four-level evidence ladder

| Grade | Minimum evidence | Example in this review | Trading interpretation |
|---:|---|---|---|
| 4 | Preregistered or repeated OOS market result with costs | None among the Schrodinger papers reviewed | Production candidate |
| 3 | OOS forecast with nested classical controls | NIFTY OFI uses SPA comparisons but only **1 day** [16] | Research candidate |
| 2 | Empirical fit without decisive OOS design | Tehran option study, **30 symbols** [11] | Replication required |
| 1 | Numerical or analytic illustration | Ivancevic NLS and Li-Liang force potentials [31][19] | Mathematical hypothesis |
| 0 | Physical language without measurable operator | Literal "market electron" or "price particle" | Metaphor only |

A model earns Grade **3** only when a quantum parameter improves an untouched test set over a nested classical model with the same information. The Markov prisoner-dilemma counterexample shows why this rule is necessary: a **2-parameter** Markov model obtained lower RMSD and BIC than a **3-parameter** quantum belief-action model [12].

### Table 4. Falsifiable claims versus unfalsifiable language

| # | Claim | Observable test | Failure condition |
|---:|---|---|---|
| 1 | Context produces interference | Compare additive logit with complex-amplitude model | No OOS log-loss gain |
| 2 | Fill acts like measurement | Calibrate pre-fill probability against realized aggressor sign | Reliability slope outside **0.9-1.1** |
| 3 | Trough changes state | Estimate conditional buy lift across purged folds | CI includes **1.00x** |
| 4 | Crest predicts selling | Test `P(sell|crest)>P(sell)` | Lab's current result points opposite |
| 5 | Hawkes excitation is endogenous | Estimate branching ratio with seasonality and edge correction | Ratio collapses toward **0** |
| 6 | Arrival tail is power law | Clauset likelihood ratio against alternatives [64] | Lognormal or cutoff wins |

The evidence ladder converts **6 poetic statements** into estimands, confidence intervals, and rejection rules. The lab should use "quantum-inspired" only for Grade **1-3** models and reserve "quantum market mechanism" for evidence that does not yet exist.

## 2. Quantum Cognition: Real Context Effects, No Direct Trading Edge

Busemeyer, Wang, Khrennikov, and Haven use quantum probability because classical total probability can fail when the measurement context changes the cognitive state. The Busemeyer-Wang QQ equality predicts a cancellation relation across two question orders without fitting a parameter to each question pair [2]. That result is empirical and reproducible, but its unit is a person's answer to sequential questions, not a Binance trade.

### Table 5. Busemeyer-Wang QQ case study

| Dataset | Sample or count | Order effect | QQ result |
|---|---:|---:|---:|
| Clinton-Gore | National survey within the **70-survey** set | Present | `q=-.003`, **p=.91** [2] |
| White-Black | National survey within the same archive | Present | `q=-.020`, **p=.46** [2] |
| Rose-Jackson | One known exception | Present | `q=.1514`, **p<.001** [2] |
| Pew aggregate | **66 datasets** | **p=.0004** | QQ deviation **p=.4625** [2] |
| Full scatter | **72 studies** | Variable | correlation **r=-.82** [2] |
| Scatter excluding 2 extremes | **70 studies** | Variable | correlation **r=-.73** [2] |

**Case study - QQ equality.** The Clinton-Gore and White-Black pairs show the intended pattern: order can move marginal answers while the QQ residual remains close to **0** [2]. Rose-Jackson fails at **p<.001**, and the authors connect the failure to an intervening cognitive process that violates the adjacent-measurement setup [2].

For CRV, the analogous experiment is not "buy and sell simultaneously"; it is whether the order of two information updates, such as a trough event followed by a queue-imbalance shock, changes the next-side probability noncommutatively. A **2x2** sequence design can compare `TROUGH -> IMBALANCE` with `IMBALANCE -> TROUGH`, but the timestamps must define genuine update order rather than arbitrary feature columns.

### Table 6. Yukalov-Sornette QDT experiment

| Component | Quantified design | Reported result | Limitation |
|---|---:|---|---|
| Participants | **27**, including **13 women** and **14 men** [3] | Mean age **25.8 +/- 3.6** [3] | Small convenience sample |
| Choices | **200 per person** | **5,400** total observations [3] | Repeated observations are dependent |
| Risky lottery | CHF **50** with probability `p` | `p=.05-.90` in **.05** steps [3] | Restricted payoff family |
| Certain option | CHF `x` | `x=0-49` [3] | No market microstructure |
| QDT equation | `P=f+q` | Attraction magnitude benchmark **.25** [3] | Quarter law is aggregate |
| Gender comparison | **2 groups** | KS **p=.02** [3] | No prespecified trading implication |
| Validation | **0** held-out folds reported | Reasonable aggregate, poor individual fit [3] | No cross-validation [3] |

QDT's useful contribution is the explicit decomposition `probability = utility factor + attraction factor`, which the lab can translate into `base microstructure probability + context residual`. The QDT paper itself states weaker individual than aggregate performance, so a CRV model must report both pooled and coin-by-coin results [3].

### Table 7. Quantum model versus classical Markov countermodel

| Metric | Empirical or model value | Quantum BAE | Markov alternative |
|---|---:|---:|---:|
| Defect when opponent defects | about **.97** in one dataset [12] | State-dependent | State-dependent |
| Defect when opponent cooperates | about **.84** [12] | State-dependent | State-dependent |
| Defect when opponent unknown | about **.63** [12] | Interference | Transition uncertainty |
| Average dataset probabilities | **.88, .78, .69** [12] | **.83, .77, .73** | **.90, .77, .69** |
| RMSD | Lower is better | **.0045** | **.0005** [12] |
| BIC | Lower is better | **1163.17** | **1124.50** [12] |
| Free parameters | Complexity count | **3** | **2** [12] |

The Markov result does not disprove quantum cognition, because it covers one-shot prisoner dilemmas and omits response times [12]. It does prove that a quantum vocabulary cannot substitute for a nested classical baseline.

## 3. Schrodinger and Wave-Function Finance: Implementations and Numbers

Schrodinger finance has **3 technical lineages**: Baaquie's path-integral reformulation of pricing, Ivancevic's adaptive nonlinear wave equation, and recent potential-force models that perturb Black-Scholes. Baaquie's program imports Hamiltonians and path integrals into interest-rate and derivative pricing, but a numerical method can be useful without implying physical quantum behavior [41].

### Table 8. Implemented wave-function model families

| Paper or author | State object | Equation or operator | Empirical status |
|---|---|---|---|
| Baaquie, *Quantum Finance* | Pricing state | Hamiltonian and path integral | Mathematical and numerical framework [41] |
| Ivancevic, 2010 | Complex `psi(s,t)` | Nonlinear Schrodinger equation | Analytic solutions, no cited market backtest [31] |
| Ivancevic coupled model | Option and volatility waves | **2** Manakov-type equations | Analytic construction [31] |
| Choustova, 2008 | Mental and financial variables | Bohmian-style dynamics | Theoretical behavioral model [46] |
| Piotrowski-Sladkowski, 2001 | Strategy vectors | Quantum game operators | Theory, not trade-level prediction [24] |
| Schaden, 2002 | Market state | Trading operators | Secondary-market theory [37] |
| Tehran option study | Option-price wave | Schrodinger numerical estimator | **30 symbols, 2016-2022** [11] |
| Li-Liang, 2026 | Price wave under potential | Modified Schrodinger equation | Synthetic option examples [19] |

Ivancevic writes `i*d_t psi = -(1/2)*sigma*d_ss psi - beta*|psi|^2*psi`, where `sigma` is volatility, `beta` is market heat, and `|psi|^2` is interpreted as an option-price probability density [31]. The adaptive version changes `beta` through weights, while the paper gives tanh, sech, Jacobi, and wave-packet solutions rather than a walk-forward trading record [31].

### Table 9. Tehran Stock Exchange option errors

| Model | MAE | RMSE | R-squared | Rank by RMSE |
|---|---:|---:|---:|---:|
| Black-Scholes | **416.507** | **767.292** | **.5091** | 4 [11] |
| Binomial tree | **175.882** | **283.539** | **.5776** | 3 [11] |
| Heston | **42.184** | **65.029** | **.6537** | 2 [11] |
| Schrodinger | **15.321** | **26.968** | **.6879** | 1 [11] |

**Case study - Tehran options.** The Schrodinger estimator's RMSE is **58.5% lower** than Heston's if computed as `(65.029-26.968)/65.029`, and its MAE is **63.7% lower** by the analogous calculation. Those arithmetic gains are large, but the paper's own presentation mixes an out-of-sample statement with an explicitly in-sample boxplot, and it does not report a transparent train-validation-test chronology [11].

The same study reports Diebold-Mariano significance without enough test-statistic, horizon, or multiplicity detail to establish robustness [11]. Tehran's shallow option liquidity, missing implied-volatility database, and omitted transaction-cost treatment further prevent direct transfer to Binance perpetuals [11].

### Table 10. Li-Liang numerical scenarios

| Scenario | Potential shape | Fixed market inputs | What is actually shown |
|---|---|---|---|
| Constant force | Linear potential | `S0=20, K=20, T=1` | Perturbed option curve [19] |
| Linear force | Quadratic potential | `r=10%, sigma=25%` | Synthetic sensitivity [19] |
| Quadratic force | Cubic potential | Same **5** base inputs | Gamma changes about **.063 to -.14** [19] |
| Quantum well | Bounded potential | Assumed boundary levels | Piecewise wave behavior [19] |
| Perturbative cases | Small assumed force | User-selected coefficients | Validity depends on weak perturbation [19] |

Li and Liang provide a useful stress-testing language for exogenous "market force," but the force potential is assumed rather than estimated from order flow. The paper's synthetic parameters and approximation restrictions make it Grade **1**, not evidence that a Schrodinger wave predicts CRV [19].

### Table 11. Reproducibility audit for wave models

| Requirement | Ivancevic | Tehran study | Li-Liang | CRV requirement |
|---|---:|---:|---:|---:|
| Public raw dataset | **0** identified | **0** linked files | Synthetic | Export immutable trade IDs |
| Walk-forward folds | **0** | Unclear | **0** | At least **6** temporal folds |
| Costs and slippage | **0** | **0** | **0** | Maker/taker plus adverse selection |
| Classical nested control | Linear limits only | **3** pricing controls | Black-Scholes base | Logit, Hawkes, GBDT, transformer |
| Calibration metric | **0** | R-squared only | **0** | Brier and reliability slope |
| Trading PnL | **0** | **0** | **0** | Net PnL and drawdown |

The reproducibility audit leaves no published Schrodinger implementation at Grade **4**. The strongest numerical result is Tehran's **30-symbol** comparison, and the strongest mathematical specification is Ivancevic's explicit NLS; neither is an execution-ready market-microstructure model.

## 4. Superposition and Collapse: Literature Match and a Defensible Lab Model

A securities fill always joins at least **1 buyer and 1 seller**, so "the trade is both buy and sell" is an accounting identity, not quantum superposition. The predictive label normally means aggressor side, and that label is uncertain before the next event but observed after matching. Piotrowski-Sladkowski and Schaden offer state-vector and measurement analogies, yet neither cited source reports a Binance-style classifier of pre-fill buy/sell amplitudes [24][37].

### Table 12. Literature match to "buy/sell until fill"

| Candidate literature | Superposed object | Collapse or observation | Direct match score |
|---|---|---|---:|
| Busemeyer-Wang | Human answer state | Asked question | **2/5** [2] |
| Yukalov-Sornette QDT | Choice prospect | Recorded choice | **2/5** [3] |
| Piotrowski-Sladkowski | Demand/supply strategy | Transaction algorithm | **3/5** [24] |
| Schaden quantum finance | Market state | Trading operator | **2/5** [37] |
| Ivancevic NLS | Option-price density | No discrete fill label | **1/5** [31] |
| Queue-reactive microstructure | Conditional event intensities | Actual LOB event | **4/5** [17] |
| Proposed CRV state model | Next aggressor side | Binance fill | **5/5** by construction |

The literature search therefore supports a **quantum-inspired probability encoding**, not a claim of physical superposition. The closest operational precedent is classical point-process microstructure, because queue-reactive models already represent several possible next events with state-dependent intensities [17].

### Table 13. Proposed two-state CRV model

| Element | Definition | Dimension | Classical equivalent |
|---|---|---:|---|
| State | `|psi_t>=alpha_t|B>+beta_t|S>` | **2 complex** amplitudes | Binary latent score |
| Normalization | `|alpha_t|^2+|beta_t|^2=1` | **1** constraint | Softmax sum |
| Buy probability | `P_t(B)=|alpha_t|^2` | **1** output | Logistic probability |
| Sell probability | `P_t(S)=|beta_t|^2` | **1** output | Complement |
| Relative phase | `phi_t=arg(alpha)-arg(beta)` | **1** angle | Interaction channel |
| Observation | `y_t in {B,S}` at next fill | **2** classes | Aggressor label |
| Update | Unitary-like map plus dissipative reset | Event time | Recurrent state update |

A complex amplitude earns its extra phase parameter only if phase-dependent interactions improve OOS performance over a real-valued **2-state softmax**. Without that ablation, `|psi|^2` is merely a more complicated way to write a probability.

### Table 14. Features for the pre-fill state

| Feature block | Example variable | Lookback | Hypothesis |
|---|---|---:|---|
| Extrema | TROUGH or CREST flag | **1-20** mid-price samples | Trough rotates state toward buy |
| Queue | `(bidQty-askQty)/(bidQty+askQty)` | Top **1-5** levels | Positive imbalance raises buy amplitude |
| Flow | Signed trade imbalance | **1, 5, 30** seconds | Recent buys self-excite buys |
| Duration | Time since last trade | Milliseconds to seconds | Long silence changes hazard [7] |
| Burst | Event count and burst age | **1** second | Early burst differs from late burst |
| Hawkes | Buy and sell intensities | Multi-kernel | Excitation controls baseline state |
| Candle | ALL-DOWN pattern | **1m and 5m** | Shape supplies slower context |
| Volatility | Realized range and spread | **10-300** events | High uncertainty increases entropy |

### Table 15. Collapse tests that can fail

| Test | Null | Statistic | Reject quantum addition when |
|---|---|---|---|
| Calibration | `P(B)` matches frequency | Brier and reliability slope | No gain beyond logit |
| Phase ablation | `phi=0` | Delta log loss | **95% CI** includes 0 |
| Order sensitivity | Feature order commutes | QQ-style residual | Residual stable at 0 |
| State reset | Fill changes latent state | Pre/post transition contrast | No discontinuity |
| Cross-coin transfer | Same operator works on 4 coins | Leave-one-coin-out score | CRV-only gain disappears |
| Economic value | Probability improves execution | Net bps per trade | Costs erase gross edge |

The collapse analogy becomes scientifically useful only through these **6 failure tests**. A model that cannot lose against logit, Hawkes, or a real-valued recurrent network is metaphor-only.

## 5. Local Extrema: Troughs, Crests, Directional Change, and Support Levels

The lab's strongest result is asymmetric: TROUGH predicts buys at **53.9%**, while CREST still predicts buys at **51.8%**. This pattern is compatible with bid replenishment, short-covering, or mean reversion after local lows, but it contradicts the symmetric wave rule `trough=buy, crest=sell`.

### Table 16. Extrema evidence across methods

| Method or dataset | Extrema definition | Quantified result | What it predicts |
|---|---|---|---|
| CRV lab TROUGH | Local L2 mid-price minimum | Buy **53.9%**, lift **1.10x** | Next aggressive side |
| CRV lab CREST | Local L2 mid-price maximum | Buy **51.8%**, lift **1.05x** | Not a sell signal |
| Osler FX levels | Price within **.01%** of level | Bounce **60.8%** vs **56.2%** [26] | 15-minute reversal |
| Directional change | Threshold reversal **.01%-5.05%** | Overshoot about **1 threshold** [13] | Event geometry, not side alpha |
| Lo-Mamaysky-Wang | Kernel derivative sign changes | **7/10** NYSE patterns significant [29] | Conditional return distributions |
| Persistent homology | Topological EWS | PSA up to **46.15%** [68] | Crisis regime warning |

**Case study - Osler's clustered orders.** Osler studies stop-loss and take-profit levels from **6 firms**, in deutsche mark, yen, and pound against the dollar, from **January 1996 to March 1998** [26]. The study evaluates about **23.7K mark**, **22.8K yen**, and **17.7K pound** one-minute observations during New York hours [26].

The random-level bounce rate is **56.2%**, while published levels bounce **60.8%**; all **16** firm-currency pairs show positive differences and **13/16** are significant [26]. The best yen source adds **9.2 percentage points**, and the effect remains detectable for **5 days**, with only a **1.7-point** average decline [26]. This mechanism is order clustering around known levels, so the CRV analogue should test displayed depth, cancellations, and market-order arrivals near detected troughs.

### Table 17. Lo-Mamaysky-Wang pattern tests on NYSE/AMEX

| Pattern | GOF p-value | Significant at 5% | Geometry |
|---|---:|---:|---|
| Head-and-shoulders | **.000** | Yes | 3 peaks |
| Inverse head-and-shoulders | **.000** | Yes | 3 troughs |
| Broadening top | **.005** | Yes | Expanding extrema |
| Broadening bottom | **.051** | No | Expanding extrema |
| Triangle top | **.212** | No | Contracting peaks |
| Triangle bottom | **.047** | Yes | Contracting troughs |
| Rectangle top | **.007** | Yes | Bounded peaks |
| Rectangle bottom | **.000** | Yes | Bounded troughs |
| Double top | **.000** | Yes | 2 peaks |
| Double bottom | **.166** | No | 2 troughs |

The **10-pattern** algorithm uses kernel regression, a **35-day** window, and a **3-day** detection lag, producing a **38-day** information requirement [29]. The sample uses NYSE/AMEX and Nasdaq stocks over **1962-1996**, with **50 stocks** in each five-year period selected across **5 capitalization quintiles** [29]. Statistical significance does not establish implementable profits, and the paper does not provide a transaction-cost estimate for every rule [29].

### Table 18. Directional-change scaling program

| Law family | Count of scales | Data scope | Key ratio or range |
|---|---:|---|---|
| Price thresholds | Multiple values | **13 FX pairs** | **.01%-5.05%** [13] |
| Physical time | Multiple event sizes | **5 years** | **20-3,975,783 seconds** [13] |
| Overshoot size | One per threshold event | Tick data | Mean about **1x threshold** [13] |
| Total move | Directional change plus overshoot | Tick data | Mean about **2x threshold** [13] |
| Overshoot duration | Event-time comparison | Tick data | About **2x** directional-change duration [13] |
| Tick count | Event activity | Tick data | About **2x** directional-change ticks [13] |

Glattfelder, Dupuis, and Olsen discover **12 scaling laws**, but their paper presents the laws as empirical regularities and future building blocks rather than a net-return crest/trough strategy [13]. For CRV, directional change is valuable because thresholds avoid a fixed clock and can align event geometry with Hawkes burst time.

### Table 19. Topological and extrema-adjacent evidence

| Study | Year | Object | Quantified result or design |
|---|---:|---|---|
| Gidea-Katz | **2018** | Financial time-series landscapes | Crash-topology framework [68] |
| Guo et al. | **2020** | Financial-crisis TDA | Empirical crisis study [69] |
| Baitinger-Flegel | **2021** | Adverse market regimes | Persistent-homology forecast study [68] |
| Ismail et al. | **2022** | EWS and slowing down | Pearson: EWS **2**, FA **9**, FN **9**, TN **10** [68] |
| Correlation test A | **2022** | Same crisis task | PSA **42.31%**, PEA **57.69%** [68] |
| Correlation test B | **2022** | Same crisis task | PSA **40.00%**, PEA **60.00%** [68] |
| Correlation test C | **2022** | Same crisis task | PSA **46.15%**, PEA **53.85%** [68] |
| Rai et al. | **2024** | Stock extreme events | TDA classification study [69] |

The TDA studies support regime description, but Ismail's best PSA of **46.15%** and PEA of **53.85%** do not justify a standalone trading trigger [68]. The lab should compare topological summaries with the simpler TROUGH flag and reject TDA if it adds no purged OOS gain.

## 6. Trade Bursts, Hawkes Excitation, Avalanches, and Power Laws

Hawkes models provide the strongest bridge between the lab's observations and established microstructure. A multivariate Hawkes process assigns each event type a baseline intensity plus decaying excitation from past events, and the integrated excitation matrix quantifies endogenous propagation. The lab's univariate branching ratio **0.276** implies a subcritical fitted process with meaningful but non-dominant self-excitation.

### Table 20. Hawkes evidence and direct lab relevance

| Study or dataset | Market and period | Model scale | Main quantitative item |
|---|---|---|---|
| CRV lab | Binance, **37.4h** | Trade events | Branching **.276** |
| Filimonov-Sornette | E-mini S&P 500, **1998-2010** | High-frequency transactions | Estimated endogeneity rises from roughly **.3** toward **.7-.8** [38] |
| Hardiman-Bercot-Bouchaud | Futures, **1998-2011** | Long-memory kernel | Integrated kernel close to **1** [5] |
| Bacry et al. EUREX | **338 trading days**, 2013-2014 | **8-dimensional** events | DAX, EuroStoxx, Bund, Bobl [6] |
| NIFTY OFI | September **19, 2018** | **1h** fit, **1m** forecast | **500** simulations [16] |
| Hawkes review | Studies through **2015** | Price, trade, and LOB events | Broad HFT application review [51] |

Filimonov-Sornette's rising-endogeneity narrative and Hardiman's near-critical stationary account are not identical. Hardiman, Bercot, and Bouchaud explicitly argue that a long-memory kernel remains close to criticality over **1998-2011**, challenging the claim that reflexivity simply rose monotonically [5]. Kernel misspecification, finite windows, intraday seasonality, and edge effects can therefore move a branching estimate materially.

### Table 21. NIFTY OFI SPA comparison

| Forecast model | SPA p-value | Rejection status at 5% | Interpretation |
|---|---:|---:|---|
| Exponential Hawkes | **.002** | Rejected | Single decay too rigid [16] |
| Sum-exponential Hawkes | **.743** | Not rejected | Strong parametric candidate [16] |
| Conditional-law estimator | **.257** | Not rejected | Strong nonparametric candidate [16] |
| EM Hawkes | **.000** | Rejected | Poor in this setup [16] |
| Poisson | **.000** | Rejected | No self-excitation [16] |
| Power-law Hawkes | **.000** | Rejected | Tail form not sufficient [16] |
| VAR | **.101** | Not rejected | Classical linear benchmark survives [16] |

The same study reports that SumExp and ConditionalLaw have no clear winner, with alternative p-values of **.481** and **.518** in separate parametric and nonparametric comparisons [16]. Its use of **1 day** of NIFTY data prevents a claim of cross-regime stability [16].

### Table 22. Burst and avalanche evidence

| Source | Observable | Scale or exponent | Evidence type |
|---|---|---:|---|
| CRV lab bursts | Trades per 1-second burst | Median **14**, CV **28.3** | Direct lab estimate |
| CRV electron cloud | Interarrival variability | CV **78**, tail **1.21** | Direct lab estimate |
| Scalas et al. | Intertrade durations | Non-exponential waiting-time family | Empirical finance [42] |
| Lillo-Mike-Farmer | Order-sign persistence | **20** LSE stocks | Hidden-order mechanism [45] |
| Zovko-Farmer | Relative limit prices | About **7M** LSE orders [66] | Order-placement tails |
| Gabaix et al. | Trade size and returns | Tail exponents near **1.5** and **3** | Institutional-size mechanism [35] |
| Cont-Bouchaud | Herd clusters | Heavy-tailed cluster sizes | Agent-based model [47] |
| SOC review | Avalanches and excess volatility | Multiple model families | Review, not a single estimator [40] |

The burst table contains **3 different heavy-tail objects**: waiting times, trade sizes, and price returns. An exponent for one object cannot validate the same exponent for another, and the lab's arrival exponent **1.21** needs an explicit `xmin`, standard error, and model-comparison p-value under the Clauset-Shalizi-Newman procedure [64].

### Table 23. Hawkes versus self-organized criticality

| Dimension | Hawkes process | SOC or avalanche model | CRV discriminator |
|---|---|---|---|
| Primitive | Conditional intensity | Slowly driven critical system | Estimate event hazard |
| Endogeneity | Branching matrix | Cascade-size distribution | Compare branching **.276** with cascade fit |
| Time structure | Explicit kernel | Often scale-free avalanche duration | Time-rescaling residuals |
| Event types | Multivariate marks | Cluster or avalanche labels | Buy, sell, cancel, add |
| Falsification | KS residual and likelihood | Tail and finite-size scaling | Rolling OOS tests |
| Main risk | Kernel misspecification | Post hoc avalanche definition | Predefine **1s** and event-time alternatives |

Hawkes and SOC can both generate clustered activity, so CV **28.3** does not identify either mechanism by itself. The lab can discriminate them by comparing Hawkes time-rescaling residuals with avalanche-size and duration scaling under fixed event definitions.

### Table 24. Power-law validation protocol

| Step | Required output | Minimum comparison | Rejection rule |
|---:|---|---|---|
| 1 | Estimate `xmin` | All **583,907** trades | No visual threshold |
| 2 | Maximum-likelihood exponent | Report estimate and SE | Do not use OLS log-log slope |
| 3 | Goodness-of-fit bootstrap | At least **1,000** resamples | Reject if **p<.10** |
| 4 | Likelihood ratio | Lognormal | Record sign and p-value |
| 5 | Likelihood ratio | Weibull | Record sign and p-value |
| 6 | Likelihood ratio | Cutoff power law | Prefer cutoff if significant |
| 7 | Stability | Rolling **6h** and **24h** windows | Flag regime drift |
| 8 | Cross-coin check | CRV, BICO, HOME, BEAT | Reject universality if exponents diverge |

Clauset-Shalizi-Newman's title and method directly address empirical power-law detection [64]. A lab exponent of **1.21** becomes publishable only after these **8 outputs** distinguish a true tail law from finite-window heterogeneity.

## 7. The Decision Moment: Submission, Waiting, Queueing, and Fill

The market-microstructure literature separates at least **4 times**: latent decision time, order-submission time, exchange-acknowledgment time, and execution time. Easley and O'Hara show that time between trades affects spreads and that no-trade intervals carry information, while Foucault-Kadan-Kandel and Rosu model patient liquidity supply versus impatient marketable demand [7][65][62].

### Table 25. Decision-moment literature

| Author or model | Decision object | Timing mechanism | Empirical or theoretical status |
|---|---|---|---|
| Easley-O'Hara | Trade or no trade | Duration changes information inference | Theory plus market implications [7] |
| Lo-MacKinlay-Zhang | Limit-order execution | Survival time to fill | Econometric execution model [43] |
| Cho-Nelling | Limit-order placement | Price, size, spread, volatility | Empirical execution-probability study [10] |
| Foucault-Kadan-Kandel | Market versus limit | Patient and impatient traders | Equilibrium theory [65] |
| Rosu | Dynamic order choice | Strategic LOB state | Continuous-time theory [62] |
| Queue-reactive model | Next LOB event | State-dependent intensities | Operational point process [17] |
| Zovko-Farmer | Relative limit price | Placement distribution | About **7M** orders [66] |
| Hasbrouck | Trade and quote revisions | Vector autoregression | Dynamic impact framework [56] |

The literature does not observe private intention time directly, so "decision moment" is usually proxied by the timestamp of message submission or inferred from hazard changes. For Binance, the lab can observe public trade and L2 update times but not a trader's private click, algorithm trigger, or canceled intention.

### Table 26. Fill and next-event predictors

| Predictor | Expected sign for buy fill | Mechanism | Required control |
|---|---:|---|---|
| Bid queue imbalance | Positive | More displayed bid support | Spoofing and cancellation |
| Ask distance | Negative | Farther ask reduces immediate buy execution | Tick size |
| Order size ahead | Negative | Longer queue | Partial fills |
| Spread | Ambiguous | Changes market-order urgency | Volatility |
| Recent buy intensity | Positive | Hawkes self-excitation | Intraday seasonality |
| Silence duration | Regime dependent | No-trade conveys information [7] | Time of day |
| TROUGH flag | Positive in lab | Reversal or replenishment | Threshold and look-ahead |
| CREST flag | Not negative in lab | Current rule unsupported | Same base rate |

### Table 27. Four timestamps and available observability

| Timestamp | Definition | Binance public observability | Lab treatment |
|---|---|---:|---|
| `t_intent` | Human or algorithm decides | **0%** direct | Latent variable |
| `t_submit` | Message leaves trader | Usually **0%** | Unobserved latency |
| `t_book` | L2 book reflects event | Sampled in **425K** mids | Observable with feed delay |
| `t_fill` | Match occurs | Observable in **583,907** trades | Label time |
| `t_candle` | Exchange aggregates trades | **1m/5m** | Slow context only |
| `t_receive` | Lab receives update | Locally observable | Measure network jitter |

Calling `t_fill` a collapse is defensible as an analogy because it resolves the next-event label. Calling `t_fill` the actual trader decision is false whenever `t_intent < t_submit < t_fill`, so any wave model must preserve the **4-clock** distinction.

### Table 28. Hazard formulation for the lab

| Hazard | Event | Candidate link | Evaluation |
|---|---|---|---|
| `lambda_B(t)` | Buy-initiated trade | Hawkes plus queue state | Time-rescaling KS |
| `lambda_S(t)` | Sell-initiated trade | Hawkes plus queue state | Time-rescaling KS |
| `lambda_A(t)` | Limit add | Queue-reactive intensity | Event log loss |
| `lambda_C(t)` | Cancellation | Queue-reactive intensity | Event log loss |
| `lambda_T(t)` | Trough occurrence | Directional-change state | Event-time Brier |
| `lambda_K(t)` | Crest occurrence | Directional-change state | Event-time Brier |

A joint competing-risks model converts "decision moment" into **6 observable hazards** rather than an unmeasurable mental timestamp. The quantum-inspired state can sit on top of these hazards, but it must beat their normalized classical probabilities.

## 8. Honest Assessment: What Is Real, What Is Rebranding, What Is Metaphor

Quantum cognition is real in the narrow sense that Hilbert-space probability generates parameter-free constraints that fit many question-order datasets. Quantum option models are real as differential equations and numerical algorithms. Physical superposition of buy and sell intention, quantum collapse caused by Binance matching, and entanglement inferred from cross-coin correlation remain unsupported by the cited empirical record.

### Table 29. Evidence scorecard

| Claim family | Mathematical specificity, /5 | Empirical replication, /5 | Market PnL evidence, /5 | Verdict |
|---|---:|---:|---:|---|
| Busemeyer-Wang QQ equality | **5** | **4** | **0** | Real cognitive regularity [2] |
| Yukalov-Sornette QDT | **4** | **2** | **0** | Small-sample decision model [3] |
| Khrennikov contextual probability | **5** | **2** | **0** | Formal probability framework |
| Baaquie path integrals | **5** | **2** | **0** | Pricing mathematics [41] |
| Ivancevic NLS | **5** | **1** | **0** | Analytic wave construction [31] |
| Tehran Schrodinger options | **4** | **2** | **0** | Promising errors, weak validation [11] |
| Quantum market games | **4** | **1** | **0** | Theory [24] |
| Hawkes microstructure | **5** | **5** | **2** | Strong event mechanism [5][51] |
| Directional change | **4** | **4** | **1** | Strong scaling, weak alpha evidence [13] |
| Literal market particles | **1** | **0** | **0** | Metaphor only |

### Table 30. Failure cases and contradictions

| # | Attractive claim | Counterevidence | Required response |
|---:|---|---|---|
| 1 | Quantum models uniquely explain uncertainty | **2-parameter** Markov model beats **3-parameter** quantum BAE [12] | Use nested controls |
| 2 | Crest means sell | Lab CREST still gives buy **51.8%** | Reject symmetry |
| 3 | Significant pattern means profit | Lo et al. omit complete cost-based profitability [29] | Backtest net costs |
| 4 | Schrodinger dominates standard pricing | Tehran split is unclear [11] | Replicate walk-forward |
| 5 | Power-law line proves SOC | Clauset method requires formal fit tests [64] | Compare alternatives |
| 6 | High CV proves Hawkes | Regime mixtures also raise CV | Use likelihood and residuals |
| 7 | Correlation proves entanglement | Classical copulas and common factors fit dependence | Test nonseparability incrementally |
| 8 | Fill equals decision | At least **4 timestamps** intervene | Model latent intent separately |

### Table 31. Claims the lab may and may not publish

| Wording | Status | Numerical support needed | Replacement |
|---|---|---:|---|
| "Quantum-inspired two-state classifier" | Allowed | OOS metrics on **4 coins** | Keep |
| "Trade collapses at fill" | Allowed only as analogy | Explicit **2-class** label | Add "analogy" |
| "Every trade is physically both buy and sell" | Reject | No identified experiment | Say counterparties plus uncertain aggressor |
| "Crests predict sells" | Reject now | Current buy rate **51.8%** | Report asymmetry |
| "Troughs predict buys" | Provisional | **53.9%**, CI99 excludes base | Replicate across folds |
| "Arrival law is power law 1.21" | Provisional | `xmin`, SE, GOF, alternatives | Say candidate tail exponent |
| "Hawkes self-excitation is present" | Supported in sample | Branching **.276** plus residual tests | Preserve window qualifier |
| "Quantum model creates alpha" | Not established | Net OOS PnL after costs | Do not publish yet |

The honest conclusion is not that quantum-inspired finance is useless. The conclusion is that Busemeyer-style probability constraints and Ivancevic-style state equations become valuable only when translated into testable operators and compared with simpler probabilistic mechanisms.

## 9. APPLICATION TO OUR LAB: Ranked Tests by Expected Value

The lab has enough data for a strict event-time program: **583,907 trades**, **37.4 hours**, **425K mid-price samples**, **4 coins**, and **90 days** of candles. The ranking below weights direct relevance, implementation cost, expected statistical power, and the probability that the test changes a trading decision.

### Table 32. Ranked next tests

| Rank | Test | Expected value, /10 | Primary endpoint | Go criterion |
|---:|---|---:|---|---|
| 1 | TROUGH replication by coin and regime | **9.5** | Next-side log loss | Positive lift in **>=3/4** coins |
| 2 | Queue imbalance plus TROUGH interaction | **9.2** | Delta Brier | **>=1%** relative improvement |
| 3 | Buy/sell multivariate Hawkes | **9.0** | Event log likelihood | Beats Poisson in every fold |
| 4 | Burst-phase model | **8.6** | Side and price response | Monotone effect across burst quartiles |
| 5 | Real two-state softmax baseline | **8.4** | OOS log loss | Establish baseline before complex phase |
| 6 | Complex-amplitude state with phase | **7.2** | Delta log loss vs rank 5 | **95% CI >0** |
| 7 | Directional-change extrema | **7.0** | Stability across thresholds | Gain over fixed-window extrema |
| 8 | Fill-time competing risks | **6.8** | Concordance and calibration | Better than static queue model |
| 9 | Power-law versus alternatives | **6.5** | GOF and likelihood ratio | Power law not rejected |
| 10 | 1m/5m context fusion | **6.0** | Net PnL | Adds beyond event features |
| 11 | Persistent-homology regime feature | **4.2** | Delta log loss | Survives simple-volatility ablation |
| 12 | Full Schrodinger PDE for price | **2.5** | Forecast and PnL | Beats ranks **1-8** after costs |

**Rank 1 case study - trough replication.** Freeze the existing trough detector before retesting, because threshold tuning on the same **425K** samples would inflate the reported **53.9%**. Split each coin into chronological folds, embargo the detector's lookback, and report base buy rate, conditional rate, lift, count, CI99, Brier, and log loss for every fold.

**Rank 3 case study - marked Hawkes.** Estimate at least a **2x2** excitation matrix for buy and sell trades, then extend to adds and cancels if raw L2 messages are available. Compare exponential, sum-exponential, and power-law kernels because the NIFTY study rejected the single exponential at **p=.002** while retaining sum-exponential at **p=.743** [16].

**Rank 6 case study - quantum state.** Train the real softmax and complex-amplitude variants with identical features, optimizer budget, and fold boundaries. If the phase model wins prediction but not net PnL, retain it as a probability forecaster but do not call it trading alpha.

### Table 33. Required experimental outputs

| Output | Unit | Report by | Minimum standard |
|---|---|---|---|
| Sample count | Events | Coin and fold | No pooled-only total |
| Base rate | Probability | Coin and regime | Include buy/sell imbalance |
| Brier score | Squared error | Fold | Lower than baseline |
| Log loss | Nats or bits | Fold | Predeclare unit |
| Calibration slope | Slope | Decile and fold | Target **0.9-1.1** |
| AUROC | Rank metric | Fold | Secondary only |
| Net return | bps | Cost scenario | Maker and taker cases |
| Turnover | Trades/day | Strategy | Capacity check |
| Max drawdown | Percent | Walk-forward path | Risk gate |
| Deflated significance | p-value | Full search | Correct model selection |

### Table 34. Purged walk-forward design

| Block | Data assignment | Purpose | Leakage control |
|---:|---|---|---|
| 1 | Earliest **15%** | Initial fit | No future normalization |
| 2 | Next **15%** | Validation | Purge extrema lookback |
| 3 | Next **15%** | Test 1 | Freeze hyperparameters |
| 4 | Next **15%** | Refit window | Expanding or rolling, predeclared |
| 5 | Next **15%** | Test 2 | Embargo candle overlap |
| 6 | Final **25%** | Locked final test | One opening only |

A **6-block** design is preferable to random cross-validation because Hawkes excitation, candles, and local extrema create temporal dependence. The final **25%** should remain untouched until ranks **1-9** and their hyperparameters are fixed.

### Table 35. Model ablation matrix

| Model ID | Trough | Queue | Hawkes | Phase | Purpose |
|---|---:|---:|---:|---:|---|
| M0 | 0 | 0 | 0 | 0 | Base-rate predictor |
| M1 | 1 | 0 | 0 | 0 | Trough-only lift |
| M2 | 0 | 1 | 0 | 0 | Queue baseline |
| M3 | 1 | 1 | 0 | 0 | Extrema-queue interaction |
| M4 | 0 | 0 | 1 | 0 | Hawkes-only intensity |
| M5 | 1 | 1 | 1 | 0 | Strong classical composite |
| M6 | 1 | 1 | 1 | 1 | Quantum-inspired full state |
| M7 | 1 | 1 | 0 | 1 | Phase without Hawkes |

M6 is informative only against M5, because that comparison isolates the **1 phase channel** while holding trough, queue, and Hawkes information fixed. M7 tests whether phase is simply proxying omitted self-excitation.

### Table 36. Trough and crest event-study grid

| Axis | Levels | Count | Reason |
|---|---|---:|---|
| Extrema side | TROUGH, CREST | **2** | Test asymmetry |
| Radius | 1, 2, 4, 8, 16 samples | **5** | Scale sensitivity |
| Horizon | Next 1, 2, 5, 10 trades | **4** | Decay curve |
| Coin | CRV, BICO, HOME, BEAT | **4** | Transferability |
| Volatility | Low, medium, high | **3** | Regime interaction |
| Burst phase | Pre, early, middle, late | **4** | Hawkes interaction |

The full grid has **2 x 5 x 4 x 4 x 3 x 4 = 1,920** cells before filters, so the lab must predefine a primary slice and control false discovery. The primary endpoint should remain CRV, next **1 trade**, current trough radius, with all other cells labeled exploratory.

### Table 37. Production gates

| Gate | Threshold | Failure action | Rationale |
|---|---:|---|---|
| Data integrity | Candle-trade identity **>=96.6%** | Investigate remaining mismatch | Lab baseline |
| Calibration | Slope **0.9-1.1** | Recalibrate or reject | Probability must mean frequency |
| Cross-fold sign | Same sign in **>=5/6** blocks | Reject unstable feature | Regime robustness |
| Cross-coin sign | Same sign in **>=3/4** coins | Restrict claim to CRV | Scope control |
| Cost robustness | Positive under **2** fee scenarios | Do not deploy | Execution realism |
| Capacity | Slippage below edge in **95%** of trades | Reduce size | Market impact |
| Phase value | M6 beats M5 with CI **>0** | Drop quantum phase | Parsimony |
| Tail validity | Power-law GOF **p>=.10** | Use alternative distribution | Tail honesty |

The first production candidate should be M5, the classical composite, because it combines the lab's strongest extrema evidence with queue and Hawkes structure. M6 earns deployment only if its phase channel passes the explicit incremental gate.

## 10. Synthesis: One State Model, Four Competing Mechanisms

The reviewed literature resolves the central tension by separating representation from mechanism. A two-amplitude state can represent uncertainty compactly, but Hawkes excitation, queue imbalance, clustered orders, or ordinary regime switching may generate the observed probabilities. Busemeyer's QQ equality shows that noncommutative context can be real in human judgment, while the Markov prisoner-dilemma result shows that classical dynamics can fit the same behavioral anomaly more parsimoniously [2][12].

### Table 38. Cross-cutting comparison

| Framework | Mechanism | Scope | Main number | Trade-off | CRV role |
|---|---|---|---:|---|---|
| Quantum cognition | Context changes judgment state | Human decisions | **72 studies** [2] | Strong experiments, indirect market link | Interaction hypothesis |
| Schrodinger pricing | Wave PDE evolves density | Options and prices | Tehran RMSE **26.968** [11] | Flexible, weak validation | Low-priority benchmark |
| Quantum market games | Strategy vectors and operators | Abstract markets | **0** cited live PnL tests [24] | Elegant, theory-heavy | Naming precedent only |
| Directional change | Threshold-defined extrema | Event geometry | **12 laws**, **13 FX pairs** [13] | Robust scaling, no automatic alpha | Better extrema labels |
| Hawkes | Past events excite hazards | Trades and LOB | Lab branching **.276** | Interpretable, kernel-sensitive | Core mechanism |
| SOC | Critical avalanches | Aggregate bursts | Lab exponent **1.21** candidate | Scale-free, hard identification | Tail hypothesis |
| Queue-reactive model | Book state drives event intensity | Execution | At least **4** event types [17] | Direct, data intensive | Core fill baseline |
| Technical patterns | Kernel-detected extrema | Daily stocks | **7/10** NYSE significant [29] | Significance not PnL | Event-study control |

The non-obvious divergence is between **representation** and **causation**. The same `P(next buy)=53.9%` can be encoded as a Born-rule amplitude, generated by a logistic score, or produced by normalized Hawkes hazards; predictive equivalence means the quantum label adds no evidence unless relative phase or noncommutative update order improves an untouched test set.

A second divergence is between trough and crest behavior. Directional-change geometry is approximately symmetric in threshold and overshoot size [13], but the lab's aggressor-side response is asymmetric, and Osler's support-resistance effect arises from clustered institutional orders rather than sinusoidal price physics [26]. The practical model should therefore learn separate TROUGH and CREST operators instead of forcing one wave equation to mirror them.

A third divergence is between near-critical aggregate markets and the lab's subcritical short sample. Hardiman's integrated kernel near **1** over **1998-2011** and the lab's **.276** estimate can both be correct under different instruments, windows, kernels, and seasonality corrections [5]. The lab should report rolling branching matrices rather than treating **.276** as a universal CRV constant.

### Table 39. Final decision matrix

| Decision | Evidence threshold | Current status | Action |
|---|---:|---|---|
| Keep trough signal | CI99 excludes base and OOS repeats | Promising at **53.9%** | Run rank 1 |
| Drop crest-sell rule | Sell lift must exceed **1.00x** | Fails; buy is **51.8%** | Reject symmetry |
| Keep Hawkes mechanism | Stable positive branching and residual fit | Present at **.276** | Expand to marks |
| Call tail a power law | GOF and alternatives passed | Not yet; exponent **1.21** only | Run rank 9 |
| Use quantum state label | M6 beats M5 | Not tested | Run rank 6 |
| Use full Schrodinger PDE | Net OOS edge beats ranks 1-8 | No evidence | Defer |
| Claim physical quantum market | Direct nonclassical experiment | **0** evidence | Do not claim |
| Deploy strategy | Positive locked net PnL | Not established | Wait for final 25% |

The final recommendation is a **superposition model, not a full Schrodinger price equation**, but the superposition must be presented as a two-state probabilistic representation. Hawkes and queue dynamics should supply the mechanism, TROUGH should supply the leading observed context, and the fill should supply the measurement label. That combination honors the lab's **583,907-trade** evidence while keeping every quantum claim falsifiable.

## References

1. *Critical reflexivity in financial markets: a ...*. https://arxiv.org/abs/1302.1405
2. *Context effects produced by question orders reveal quantum ... - PMC - NIH*. http://pmc.ncbi.nlm.nih.gov/articles/PMC4084470
3. *Quantum Decision Theory in Simple Risky Choices - PMC*. https://pmc.ncbi.nlm.nih.gov/articles/PMC5148595/
4. * Autoregressive Conditional Duration: A New Model for Irregularly Spaced Transaction Data on JSTOR *. http://jstor.org/stable/2999632
5. *Critical reflexivity in financial markets: a Hawkes process ...*. https://link.springer.com/article/10.1140/epjb/e2013-40107-3
6. *estimation of the branching ratio matrix - arXiv.org*. https://arxiv.org/pdf/1706.03411
7. *Time and the Process of Security Price Adjustment - EASLEY ...*. https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1992.tb04402.x
8. *The Self-Organized Criticality Paradigm in Economics & Finance*. https://arxiv.org/html/2407.10284v1
9. [[quant-ph/0104006] Quantum Market Games - arXiv.org](https://arxiv.org/abs/quant-ph/0104006)
10. *The Probability of Limit-Order Execution*. https://ideas.repec.org/a/taf/ufajxx/v56y2000i5p28-33.html
11. *Empirical and Comparative Analysis of the Efficiency of*. https://www.bmfopen.com/index.php/bmfopen/article/download/342/265/2205
12. *A More Realistic Markov Process Model for Explaining the ...*. https://www.mdpi.com/2227-7390/10/5/834
13. *Patterns in high-frequency FX data: discovery of 12 empirical ...*. https://www.sg.ethz.ch/publications/2011/glattfelder2011patterns-in-high-frequency/Patterns_in_high_frequency_FX_data_discovery_of_12_empirical_scaling_laws.pdf
14. *Support for Resistance: Technical Analysis and Intraday ...*. https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html
15. *Adaptive Wave Models for Option Pricing Evolution: Nonlinear ...*. https://arxiv.org/abs/1001.0615
16. *Forecasting high frequency order flow imbalance using Hawkes processes*. http://arxiv.org/pdf/2408.03594
17. *Fill Probabilities in a Limit Order Book with State-Dependent Stochastic Order Flows*. https://arxiv.org/pdf/2403.02572
18. *par.nsf.gov*. https://par.nsf.gov/servlets/purl/10096619
19. *Option Pricing beyond Black-Scholes Model:Quantum Mechanics Approach*. https://arxiv.org/pdf/2601.00293
20. *Anomalous waiting times in high-frequency financial data*. https://arxiv.org/abs/physics/0505210
21. *Cond Mat*. https://arxiv.org/pdf/cond-mat/0412703
22. *The Price Impact of Order Book Events by Rama Cont, Arseniy ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1712822
23. *Predicting Stock Movements: Using Multiresolution Wavelet ...*. https://www.mdpi.com/2078-2489/12/10/388
24. *Quant Ph*. https://arxiv.org/pdf/quant-ph/0104006
25. *PRICE IMPACT*. https://arxiv.org/pdf/0903.2428
26. *Support for Resistance: Technical Analysis and Intraday Exchange Rates*. https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf
27. *arxiv.org*. https://arxiv.org/pdf/1302.1405
28. [arXiv:cond-mat/9905305v1  [cond-mat.stat-mech]  20 May 1999](https://arxiv.org/pdf/cond-mat/9905305)
29. *NBER WORKING PAPER SERIES COMPUTATIONAL ALGORITHMS, STATISTICAL INFERENCE, AND EMPIRICAL IMPLEMENTATION Andrew W. Lo Jiang Wang Working Paper 7613 http://www.nber.org/papers/w7613*. https://www.nber.org/system/files/working_papers/w7613/w7613.pdf
30. *arxiv.org*. https://arxiv.org/pdf/physics/0607182
31. *arxiv.org*. https://arxiv.org/pdf/1001.0615
32. *Econometric models of limit-order executions*. https://web.mit.edu/Alo/www/Papers/JFE2002_Pub.pdf
33. *Data-Snooping, Technical Trading Rule Performance, and the Bootstrap | JSTOR*. https://www.jstor.org/stable/222500
34. *Ubiquitous Quantum Structure: From Psychology to Finance | Springer Nature Link*. https://link.springer.com/content/pdf/10.1007/978-3-642-05101-2.pdf
35. *A theory of power-law distributions in financial market fluctuations | Nature*. https://www.nature.com/articles/nature01624
36. *A Formula of Total Probability with the Interference Term and the Hilbert Space Representation of the Contextual Kolmogorovian Model | Theory of Probability &amp; Its Applications*. https://epubs.siam.org/doi/abs/10.1137/S0040585X97982505
37. *Quantum finance - ADS*. http://ui.adsabs.harvard.edu/abs/2002PhyA..316..511S/abstract
38. *Quantifying reflexivity in financial markets: Toward a prediction of flash crashes  |  Phys. Rev. E*. https://link.aps.org/doi/10.1103/PhysRevE.85.056108
39. *Quantum Decision Theory in Simple Risky Choices | PLOS One*. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0168045
40. *The Self-Organized Criticality Paradigm in Economics and Finance — SFI Press*. https://www.sfipress.org/eecs-iv-09
41. *api.pageplace.de*. https://api.pageplace.de/preview/DT0400.9780511262265_A23690789/preview-9780511262265_A23690789.pdf
42. *Anomalous waiting times in high-frequency financial data M*. https://arxiv.org/pdf/physics/0505210
43. *Econometric models of limit-order executions - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0304405X02001344
44. *The Profitability of Technical Analysis: A Review by Cheol-Ho Park, Scott H. Irwin :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=603481
45. *M*. https://arxiv.org/pdf/cond-mat/0412708
46. *Quantum probability and financial market - ScienceDirect*. https://www.sciencedirect.com/science/article/abs/pii/S0020025508002636
47. *rama.cont.perso.math.cnrs.fr*. http://rama.cont.perso.math.cnrs.fr/pdf/herd.pdf
48. *arxiv.org*. https://arxiv.org/pdf/1308.6756
49. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book*. https://arxiv.org/pdf/1512.03492
50. *A random matrix theory approach to financial cross- ... Amaral Lab https://amaral.northwestern.edu › publication_pdfs*. https://amaral.northwestern.edu/media/publication_pdfs/Plerou-2000-PhysicaA-287-374.pdf
51. *Hawkes processes in finance : Emmanuel Bacry : Free Download ...*. https://archive.org/details/arxiv-1502.04592
52. *Market impacts and the life cycle of investors orders*. https://arxiv.org/abs/1412.0217
53. *Nowcasting directional change in high frequency FX markets*. https://dl.acm.org/doi/abs/10.1002/isaf.1552
54. *Quantum cognition - Wikipedia*. https://en.wikipedia.org/wiki/Quantum_cognition
55. *Power-Law Distributions in Empirical Data | SIAM Review*. https://epubs.siam.org/doi/10.1137/070710111
56. *Measuring the Information Content of Stock Trades*. https://www.jstor.org/stable/2328693
57. *Quantum Cognition and Decision Notes*. https://jbusemey.pages.iu.edu/quantum/Quantum%20Cognition%20Notes.htm
58. *The Probability of Limit-Order Execution - Taylor & Francis*. https://www.tandfonline.com/doi/abs/10.2469/faj.v56.n5.2387
59. *Fluctuations and response in financial markets: the subtle ...*. https://www.tandfonline.com/doi/abs/10.1080/14697680400000022
60. *(PDF) Quantum Cognition: Modeling Decision-Making with ...*. https://www.researchgate.net/publication/390108050_Quantum_Cognition_Modeling_Decision-Making_with_Quantum_Theory
61. *A Directional-Change Event Approach for Studying Financial ...*. https://www.researchgate.net/publication/228316274_A_Directional-Change_Event_Approach_for_Studying_Financial_Time_Series
62. *A Dynamic Model of the Limit Order Book*. https://people.hec.edu/rosu/wp-content/uploads/sites/43/2020/03/limit_RFS_2009.pdf
63. *The power of patience: A behavioral regularity in limit order ...*. https://www.researchgate.net/profile/Ilija-Zovko/publication/227624170_The_power_of_patience_A_behavioral_regularity_in_limit_order_placement/links/59fb7fd6aca272347a1df77a/The-power-of-patience-A-behavioral-regularity-in-limit-order-placement.pdf?_sg%5B0%5D=started_experiment_milestone&origin=journalDetail
64. *Power-law distributions in empirical data*. https://arxiv.org/abs/0706.1062
65. *Limit Order Book as a Market for Liquidity 1 - Semantic Scholar*. https://www.semanticscholar.org/paper/Limit-Order-Book-as-a-Market-for-Liquidity-1-Foucault-Kandel/ea8b94633881990f5a1fd563ef654a48d3003bcd
66. [[cond-mat/0206280] The power of patience: A behavioral ...](https://arxiv.org/abs/cond-mat/0206280)
67. *An Empirical Analysis of the Limit Order Book and the Order ...*. https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1995.tb05192.x
68. *http://frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2022.940133/full*. http://frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2022.940133/full
69. *http://dl.acm.org/doi/full/10.1145/3770177.3770214*. http://dl.acm.org/doi/full/10.1145/3770177.3770214
