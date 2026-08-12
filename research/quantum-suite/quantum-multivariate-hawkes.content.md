# Multivariate Hawkes Signals for CRVUSDT Execution

## Executive Summary

- **Exact Buy-Sell Benchmark**: Patrick Hewlett's 2006 EUR/PLN study fitted a symmetric buy-sell Hawkes model with baseline intensities **0.0033 s^-1**, same-side excitation amplitude **0.0169 s^-2**, decay **0.0286 s^-1**, and cross-side amplitude **0**. The implied integrated matrix is approximately `[,]`, and Hawkes improved log-likelihood over Poisson by **1,017** [38] -> use this as an exact, reproducible literature benchmark, not as a transferable CRV parameter prior.
- **Excitation Is Not Directional Alpha**: Hewlett's cross term was zero, but the author believed the procedure missed a small cross-exciting effect [38]; a 21-day China Vanke study instead found both self- and cross-excitation, with self-excitation dominant [21] -> forecast buy and sell intensities separately, then prove that their difference improves a directional baseline after fees.
- **Order-Book Network**: Achab, Bacry, Muzy, and Rambaldi used **338 EUREX trading days**, microsecond timestamps, and 8D, 12D, and 16D event systems covering price changes, trades, limit additions, and cancellations [6] -> reconstruct Binance events by side and action before attempting a full multivariate fit.
- **Near-Criticality Is Method-Dependent**: Filimonov and Sornette's exponential-window MLE rose from about **0.3** in 1998 toward **0.7-0.8** after 2007 [10], while Hardiman, Bercot, and Bouchaud obtained an integrated power-law kernel near **1** throughout 1998-2011 [12] -> report branching ratios with event definition, kernel family, horizon, timestamp treatment, and estimator.
- **Kernel Choice Must Be Tested**: In the one-day NIFTY OFI study, SumExp had SPA **p=.743**, conditional-law Hawkes **p=.257**, VAR **p=.101**, and single exponential **p=.002**; power law, EM, and Poisson were reported at **0** [7] -> begin with one-, two-, and three-exponential candidates, but let walk-forward residual and forecast tests choose.
- **Residuals Are a Deployment Gate**: Under a correctly specified conditional intensity, integrated inter-event intensities must be independent Exp(1); the equivalent probability transforms must be uniform [15] -> reject any model that wins likelihood but fails KS bands, serial-independence checks, or event-type calibration.
- **State Plus History Beats History Alone**: Queue-reactive Hawkes models combine current queue state with event history; on Bund and DAX, the Hawkes term materially improved pure queue-reactive models, while pure Hawkes and pure queue models were rejected at **p<1e-16** in reported comparisons [22] -> pair Hawkes intensity imbalance with L2 imbalance, spread, depth, volatility, and the lab's trough indicator.
- **Best Lab Bet**: The lab's branching ratio **0.276** implies a derived mean cluster size of about **1.38**, much lower than Hewlett's **2.4**, while burst direction is already more decided early than late -> prioritize a 2D SumExp buy-sell model as a burst-timing and execution feature, then test an 8D queue-reactive extension. Do not market Hawkes as stand-alone return alpha.

## Master Evidence Table

| ID | Question | Best quantitative evidence | What it supports | Main caveat |
|---:|---|---|---|---|
| 1 | Exact 2x2 buy-sell fit | Hewlett: mu=.0033 each; alpha_same=.0169; beta_same=.0286; alpha_cross=0 [38] | Reproducible empirical matrix | 2,308 EUR/PLN trades; symmetry imposed |
| 2 | Does Hawkes beat Poisson in-sample? | Log-likelihood improvement **1,017** [38] | Arrival clustering is material | Not an out-of-sample PnL comparison |
| 3 | Are self and cross effects both possible? | China Vanke: self-excitation dominates cross-excitation [21] | Fit all four 2x2 pathways | Parameters mostly graphical |
| 4 | Large LOB event network | EUREX: **338 days**, 1-microsecond timestamps [6] | 8D/12D/16D feasibility | Futures, Level I, not Binance L2 |
| 5 | How endogenous is EUREX flow? | DAX spectral norm about **.98** at H=500 s [6] | Strong network feedback | Near-one values are estimator-sensitive |
| 6 | Short-window branching trend | Filimonov-Sornette: .3 -> .7-.8, spikes .9 [10] | Regime monitoring | Exponential kernels, 10-30 minute windows |
| 7 | Long-memory estimate | Hardiman et al.: integrated kernel near **1**, 1998-2011 [5] | Long-horizon dependence | Near-critical model assumption is contestable |
| 8 | Kernel forecast comparison | NIFTY SumExp SPA **.743**, Exp **.002** [7] | Multi-timescale kernels | One trading day |
| 9 | Residual null | Rescaled gaps iid Exp(1) [15] | Formal goodness-of-fit gate | Parameter estimation affects finite-sample tests |
| 10 | Simple directional baseline | Queue imbalance AUC about .70-.80 for large-tick stocks, .60-.65 for small-tick stocks [31] | Hawkes must beat a strong simple baseline | Nasdaq stocks, not crypto |
| 11 | OFI-price relationship | Short-horizon price change approximately linear in OFI; slope inversely related to depth [29] | Hybrid OFI design | Association is not guaranteed trading profit |
| 12 | Crypto precedent | Bitfinex USDT/USD: 1,615,982 LOB records; Hawkes beat naive and 60 s MA [17] | Event-time forecasting can help | Fees omitted and zero returns removed |

The evidence supports Hawkes most strongly as a model of event timing, clustering, and interaction. Evidence that it independently forecasts tradable return sign is thinner and usually relies on narrow samples or incomplete cost accounting.

## 1. Multivariate Hawkes Mechanics: From 2x2 Flow to Stable Networks

For event type `i`, a linear multivariate Hawkes intensity is

`lambda_i(t) = mu_i(t) + sum_j integral_0^t phi_ij(t-s) dN_j(s)`.

The orientation matters: `phi_ij` is the effect of a past event of type `j` on the current intensity of type `i` [19]. Rows are affected processes and columns are triggering processes. Reversing this convention produces an apparently plausible but causally transposed heat map.

### Table 2. Core notation and trading interpretation

| Object | Definition | Trading interpretation |
|---|---|---|
| `N_i(t)` | Count of type-i events through t | Buy trades, sell trades, bid adds, ask cancels, etc. |
| `mu_i(t)` | Baseline or immigrant intensity | Activity not explained by observed event history |
| `phi_ij(u)` | Lag-u response from j to i | Self-excitation if i=j; cross-excitation otherwise |
| `G_ij` | `integral phi_ij(u) du` | Expected first-generation type-i children per type-j parent |
| `rho(G)` | Spectral radius | Network reproduction factor and stability diagnostic |
| `Lambda` | Mean event-rate vector | `Lambda=(I-G)^-1 mu` in the stationary linear model [19] |

The cluster representation treats background events as immigrants and their descendants as branching clusters [24]. In one dimension, `n=integral phi` is the expected number of first-generation children. In multiple dimensions, the full matrix matters: individual entries below one do not guarantee stability; the operative condition is `rho(G)<1` [19].

### Table 3. The buy-sell 2x2 structure

| Affected row / trigger column | Buy trigger | Sell trigger |
|---|---:|---:|
| Buy intensity | `phi_BB`: buy continuation | `phi_BS`: sell-to-buy reaction |
| Sell intensity | `phi_SB`: buy-to-sell reaction | `phi_SS`: sell continuation |

This matrix distinguishes four mechanisms. Large diagonal terms imply order splitting, herding, or common reaction times. Large off-diagonal terms can mean replenishment, two-sided market making, inventory response, or oscillation. None of these mechanisms alone establishes future price direction.

### Table 4. Stability and cluster diagnostics

| Diagnostic | Formula | Interpretation | Deployment rule |
|---|---|---|---|
| Univariate branching | `n=integral phi` | Children per parent | Require `<1` with uncertainty buffer |
| Multivariate stability | `rho(G)` | Dominant feedback loop | Require upper confidence bound `<1` |
| Exogenous fraction | Approximately `1-n` in correct stationary 1D model | Background share | Do not interpret causally under misspecification |
| Mean cluster size | `1/(1-n)` | Total events per immigrant | Compare across regimes only with same event definition |
| Network mean rate | `(I-G)^-1 mu` | Baseline amplified by feedback | Validate against observed rates |

**Decision-ready insight:** Hawkes adds a causal-time decomposition of event arrivals, not a price equation. For CRVUSDT, the first production artifact should be the four integrated buy-sell pathways plus their uncertainty, not a single headline branching ratio.

## 2. Buy-Sell Case Studies: Excitation Is Not Directional Alpha

### Case study: Hewlett's EUR/PLN matrix

Hewlett used EUR/PLN records from Reuters D-2000/EBS. The complete source had 25,629 market orders over two months, while the fitted week beginning May 7, 2005 contained **2,308 cleaned trades** between 07:00 and 15:00; simultaneous trades were aggregated and volume was unavailable [38]. The fitted specification imposed buy-sell symmetry.

### Table 5. Exact fitted Hewlett parameters

| Parameter | Buy equation | Sell equation | Unit | Source status |
|---|---:|---:|---|---|
| Baseline `mu` | .0033 | .0033 | s^-1 | Fitted |
| Same-side amplitude `alpha_same` | .0169 | .0169 | s^-2 | Fitted |
| Cross-side amplitude `alpha_cross` | 0 | 0 | s^-2 | Boundary fit |
| Same-side decay `beta_same` | .0286 | .0286 | s^-1 | Fitted |
| Cross-side decay | Not identified | Not identified | s^-1 | Cross amplitude was zero |

The exact values are reported together in the paper [38]. With row=affected and column=trigger, the amplitude matrix is

`A = [,]`.

For `phi_ij(t)=alpha_ij exp(-beta_ij t)`, integration gives the following derived matrix.

### Table 6. Hewlett integrated-kernel matrix and derived implications

| Quantity | Value | Derivation or evidence |
|---|---:|---|
| `G_BB` | .5909 | `.0169/.0286` |
| `G_BS` | 0 | Cross amplitude zero |
| `G_SB` | 0 | Cross amplitude zero |
| `G_SS` | .5909 | `.0169/.0286` |
| `rho(G)` | .5909 | Largest eigenvalue |
| Mean cluster size | 2.44 derived; paper says about 2.4 | `1/(1-.5909)` and source [38] |
| Hawkes vs Poisson log-likelihood | +1,017 | Direct result [38] |

The fit strongly supports same-side arrival clustering. It does not prove that cross-side reaction is absent: Hewlett explicitly noted that the model or estimator seemed to miss a small cross-exciting effect and underestimated the unconditional mean [38]. The sample also loses trade size and aggregates simultaneous prints, both consequential for crypto bursts.

### Case study: China Vanke aggressive orders

Xu and coauthors modeled aggressive market buys and sells for China Vanke, 000002.SZ, over **21 trading days** from April 10 to May 20, 2003, fitting morning and afternoon sessions separately [21]. Timestamps were rounded to 10 ms and 0.61% of events shared a timestamp [21]. Their difference-of-exponentials kernel imposes a smooth response onset rather than an instantaneous jump [21].

### Table 7. What the two buy-sell studies do and do not establish

| Dimension | Hewlett EUR/PLN | Xu et al. China Vanke | Lab implication |
|---|---|---|---|
| Events | All cleaned buy/sell trades | Aggressive buy/sell orders | Define Binance aggressor side consistently |
| Sample | 2,308 trades, one fitted week | 21 days, 42 session fits | Use rolling days and session/regime splits |
| Symmetry | Imposed | General marked bivariate | Test symmetry rather than assume it |
| Kernel | Single exponential | Smooth cutoff biexponential | Include a reaction-delay candidate |
| Main result | Same-side only in fitted matrix | Self dominates cross, both represented | Expect diagonal dominance, not zero cross by default |
| Diagnostics | Likelihood gain over Poisson | Time-rescaled tests; all 42 radii <1 [21] | Require residual and stability gates |

One sell-session fit illustrates why a kernel shape can matter: after 20 seconds, the two exponential components were reported as .8369 and .0312, creating a slow net response [21]. Exact full 2x2 numerical matrices are not printed as machine-readable tables, so they should not be reconstructed from plot pixels.

**Decision-ready insight:** Hewlett supplies the requested exact empirical matrix, but its cross-zero result should be a benchmark hypothesis, not a constraint. The CRV model should estimate all four paths and report both amplitudes and integrals.

## 3. EUREX Across 338 Days: Adds, Cancels, and Executions in One Network

Achab, Bacry, Muzy, and Rambaldi analyzed Level-I DAX, EuroStoxx 50, Bund, and Bobl futures on EUREX for **338 trading days from July 2013 to October 2014**, with timestamps assigned by the exchange at one-microsecond precision [6]. This is the strongest case study for moving from a trade-only process to a book-event network.

### Table 8. The EUREX 8-dimensional event taxonomy

| Symbol | Event | Side or direction | Economic role |
|---|---|---|---|
| `P+` | Any upward mid-price move | Up | Price transition |
| `P-` | Any downward mid-price move | Down | Price transition |
| `Ta` | Non-price-changing market execution at ask | Buy aggressor | Liquidity taking |
| `Tb` | Non-price-changing market execution at bid | Sell aggressor | Liquidity taking |
| `La` | Limit-order addition at ask | Ask | Liquidity provision |
| `Lb` | Limit-order addition at bid | Bid | Liquidity provision |
| `Ca` | Cancellation at ask | Ask | Liquidity withdrawal |
| `Cb` | Cancellation at bid | Bid | Liquidity withdrawal |

The eight labels and their grouping are stated by the authors [6]. The 12D extension separates whether market orders, limit orders, or cancellations caused each price move; the 16D model joins two 8D assets, producing **256 directed interactions** [6].

### Table 9. EUREX model dimensions and what each buys

| Dimension | Construction | Number of kernels | Question answered | Cost |
|---:|---|---:|---|---|
| 2D | Buy trade, sell trade | 4 | Trade-flow clustering | Minimal |
| 8D | Price up/down plus 6 non-price LOB events | 64 | Side/action interaction | Moderate |
| 12D | Price-moving and non-price actions separated | 144 | Which action caused a move? | High |
| 16D | Two assets x 8D | 256 | Cross-asset propagation | Very high |

The EUREX study estimated the integrated matrix directly with the NPHC moment method and compared it with a Wiener-Hopf kernel estimator. The matrices were consistent, while average absolute asymmetry between nominally symmetric interactions was only about **.03** [6]. NPHC estimates norms rather than detailed lag shapes, making it valuable when the branching network is the target.

### Table 10. Quantitative EUREX findings

| Finding | Number | Interpretation |
|---|---:|---|
| Trading days | 338 | Stronger temporal breadth than one-day studies |
| Timestamp precision | 1 microsecond | Reduces, but does not eliminate, tied-event issues |
| DAX spectral norm at H=500 s | .98 | Highly endogenous network under that estimator |
| Intraday slots | 7 | Stability checked across the day [6] |
| Aggressive events with aggressive oldest ancestor | About 10% | Most aggressive flow traces back to passive activity |
| Passive events with passive oldest ancestor | More than 96% | Passive liquidity chains are persistent [6] |
| NPHC complexity | `O(n d^2 + N_iter d^3)` | Scales better than full kernel recovery [6] |

The result that most aggressive orders have passive ancestors is strategically important. A trade-only model can detect clustering but cannot identify liquidity additions and withdrawals that prepare the trade. Conversely, the study omitted order volume and jump size [6], so its network does not exhaust economically relevant state.

**Decision-ready insight:** An 8D process is the right second-stage CRV design. A 12D or cross-coin 16D model should wait until the lab can reconstruct event causes reliably and demonstrate that 8D residuals leave systematic structure.

## 4. Branching-Ratio Estimation: Why .276 and Near-One Can Coexist

A branching estimate is not a property of the symbol alone. It is conditional on event definition, observation horizon, baseline specification, kernel family, timestamp handling, and estimator. This explains why the lab's trade-arrival value of **.276** can coexist with near-critical estimates for E-mini mid-price changes or EUREX book networks.

### Table 11. Branching-ratio estimation methods

| Method | Estimates | Strength | Main failure mode | Best use |
|---|---|---|---|---|
| Parametric MLE | `mu`, amplitudes, decays, hence `G` | Efficient if form is right; exponential recursion can be O(N) [24] | Kernel misspecification, local maxima, regime bias | Low-dimensional rolling production model |
| EM branching | Parent probabilities and parameters | Interpretable latent genealogy; often stable in marked/multivariate settings [58] | O(N^2)-like parent bookkeeping without truncation | Offline audit or moderate samples |
| Wiener-Hopf | Full nonparametric kernels | Recovers lag shape from conditional laws [19] | Requires substantial data and numerical inversion | Kernel discovery |
| NPHC moments | Integrated branching matrix | Fast, direct, no assumed shape [6] | Does not supply detailed timing shape | Network screening and stability |
| Mean-variance | Scalar `n` from count moments | Simple and model-light | Window bias and nonstationarity | Sensitivity analysis, not sole production estimate |

Hardiman and Bouchaud's mean-variance approximation is

`n_hat approximately 1 - sqrt(mean_count_W / variance_count_W)`.

It follows from long-window Hawkes count moments [11]. The source emphasizes that finite `W` is biased and generally underestimates the relevant integrated covariance; convergence requires increasing the window toward the full correlation scale [11].

### Case study: Filimonov-Sornette

Filimonov and Sornette used E-mini S&P 500 data containing **2.431 billion records** and **298.586 million trades** from January 5, 1998 to August 29, 2010 [10]. They modeled mid-price changes, not trades, with an exponential kernel and MLE over 10-, 20-, and 30-minute windows stepped every five minutes [10].

### Table 12. Filimonov-Sornette branching timeline

| Period | Reported branching behavior | Interpretation in that model |
|---|---:|---|
| Q1 1998 to Q2 2000 | Around .3 | Lower short-window reflexivity |
| Q3 2000 to Q3 2002 | .3 -> .6 | Rising feedback |
| Q4 2002 to Q4 2006 | .6 -> .7 | Continued increase |
| After Q1 2007 | .7-.8, spikes near .9 | High endogenous amplification |
| May 6, 2010 flash crash | Peak about .95 from average .72 | Acute near-critical episode [10] |

Bootstrap uncertainty was material early in the sample: the standard deviation of `n` was approximately .13-.18 in 1998, .05-.07 in 2000, and .03-.04 after 2002 [10]. A branching time series without confidence bands can therefore overstate regime precision.

### Case study: Hardiman-Bercot-Bouchaud

Hardiman, Bercot, and Bouchaud studied E-mini mid-price changes over 1998-2011 using long-memory kernels and two-month periods. They found the integrated kernel fluctuating around **1** throughout the 14 years [12]. Their nonparametric and DFA evidence indicated two power-law regimes, with a short-scale decay near `t^-1.15` below roughly 1,000 seconds and a longer-scale decay near `t^-1.45` [5].

### Table 13. Why the estimates disagree

| Dimension | Filimonov-Sornette | Hardiman-Bercot-Bouchaud | Consequence |
|---|---|---|---|
| Kernel | Single exponential | Approximate long power law | Short memory misses long feedback |
| Window | 10-30 minutes | Two months plus long-lag analysis | Different integrated horizon |
| Estimator | Parametric MLE | Parametric and nonparametric checks | Different bias profile |
| Finding | .3 rising to .7-.8 | Near 1 throughout | Not directly comparable |
| Shared caution | Finite data and time variation | Hawkes is an approximation to markets | Neither is ground truth |

Filimonov and Sornette later showed that timestamp randomization and regime concatenation can create severe bias. In a simulation, randomizing bundled Poisson timestamps produced an estimated `n` around **.856**; concatenating regimes with true `n=.5` and `.2` could yield an estimate at **1** [24]. Finite windows also right-censor descendants and tend to underestimate `n` [24]. Both upward and downward biases are therefore possible.

**Decision-ready insight:** Keep the lab's .276, but rename it precisely: "univariate trade-arrival branching estimate under kernel X, window Y, timestamp policy Z." Under its fitted model, the derived exogenous fraction is .724 and cluster size is 1.38; neither number should be compared to EUREX .98 without harmonizing events and horizons.

## 5. Kernel Selection: SumExp p=.743 Beats Single-Exp p=.002 on NIFTY

An exponential kernel is Markovian and computationally attractive. A sum of exponentials preserves recursion while spanning several reaction speeds. A power law represents long memory parsimoniously but is harder to estimate and can confound intraday seasonality, slow regime movement, and true self-excitation.

### Table 14. Kernel families

| Family | Form | Integrated mass | Advantage | Risk |
|---|---|---|---|---|
| Single exponential | `a exp(-b t)` | `a/b` | Fast, interpretable half-life | One time scale |
| SumExp | `sum_m a_m exp(-b_m t)` | `sum_m a_m/b_m` | Fast recursions plus multiple scales | More parameters and label switching |
| Power law | `a/(delta+t)^p` | `a delta^(1-p)/(p-1)`, p>1 | Long memory and heavy tails | Slow likelihood and baseline confounding |
| Smooth cutoff | Difference of exponentials | Difference of component masses | Nonzero reaction delay; phi(0)=0 | Positivity and identifiability constraints |
| Nonparametric | Grid, basis, or conditional law | Numerical integral | Discovers shape | Variance and computational cost |

The China Vanke study found the smooth-cutoff difference of exponentials calibrated materially better than a monotonically decreasing sum form [9]. Lu and Abergel compared one- and two-exponential 12D LOB models and found that a nonlinear inhibitory version further improved fit and volatility signatures [18]. These are reminders that adding exponentials is not the only correction: negative or state-dependent responses may be structurally necessary.

### Case study: NIFTY OFI

Anantha and Jain used NIFTY futures tick data from September 19, 2018, producing **375 minute-level OFI observations** [7]. They fitted on a one-hour window, forecast one minute, and used 500 simulations per forecast [7]. OFI was the normalized difference between sell and buy trading volumes [7].

### Table 15. NIFTY sample statistics

| Statistic | OFI value |
|---|---:|
| Count reported in summary table | 315 |
| Mean | -.076 |
| Standard deviation | .323 |
| Minimum | -.779 |
| 25th percentile | -.311 |
| Median | -.111 |
| 75th percentile | .149 |
| Maximum | .765 |

These values come from the paper's summary table [7]. The discrepancy between 375 constructed minute observations and count 315 likely reflects the initial fitting window; it should be retained rather than silently reconciled.

### Table 16. NIFTY superior-predictive-ability results

| Model | SPA p-value | Paper's comparative reading |
|---|---:|---|
| Hawkes SumExp | **.743** | Best parametric candidate |
| Conditional-law Hawkes | **.257** | Best nonparametric candidate |
| VAR | **.101** | Competitive simple baseline |
| Hawkes single exponential | **.002** | Rejected relative to stronger candidates |
| EM Hawkes | **0** | Rejected in reported table |
| Hawkes power law | **0** | Rejected in reported table |
| Poisson | **0** | Rejected in reported table |

The results are reported directly in Table 4 [7]. The authors state there is no unambiguous winner between SumExp and conditional-law Hawkes and note that the one-day, all-data design can favor SumExp [7]. This is useful evidence, not a universal ranking.

### Table 17. Kernel-selection protocol for CRVUSDT

| Stage | Candidate | Gate | Reason |
|---:|---|---|---|
| 1 | Exponential 2D | Out-of-sample likelihood and residuals | Minimum viable Hawkes |
| 2 | Two- or three-SumExp 2D | Material residual and forecast improvement | Capture subsecond, seconds, and tens-of-seconds effects |
| 3 | Smooth cutoff | Better very-short-lag calibration | Handle reaction latency and timestamp batching |
| 4 | Power law or exponential basis approximation | Stable improvement across days | Test lab's candidate exponent 1.21 formally |
| 5 | Nonlinear or queue-reactive | Remaining state-dependent residuals | Avoid forcing inhibition into positive kernels |

**Decision-ready insight:** Use SumExp as the leading candidate because it balances several time scales with online recursion. The lab's power-law exponent 1.21 is a hypothesis to test with likelihood, residuals, and held-out forecasts, not evidence that a power-law Hawkes kernel is correct.

## 6. Residual Diagnostics: The Time-Rescaling Gate

For each event of component `i`, calculate

`z_k,i = integral_(t_(k-1),i)^(t_k,i) lambda_i(s) ds`.

If the conditional-intensity model is correct, these gaps are independent Exp(1) [15]. Equivalently, `u_k=1-exp(-z_k)` should be independent Uniform(0,1). This is stronger than inspecting raw inter-arrival times: a Hawkes process is designed precisely because raw gaps need not be exponential.

### Table 18. Required residual battery

| Test | Null implication | Detects | Pass criterion |
|---|---|---|---|
| Exponential Q-Q | Rescaled gaps follow Exp(1) | Tail and scale error | Points broadly inside simulation bands |
| Uniform KS | `u_k` is Uniform(0,1) | Marginal misspecification | Predefined alpha after multiplicity control |
| Lag autocorrelation | Residuals independent | Unmodeled excitation or seasonality | No persistent significant lags |
| Ljung-Box | Joint zero autocorrelation | Distributed serial dependence | Do not reject at selected lags |
| Event-type count calibration | Predicted and realized type rates agree | Wrong cross-kernel or baseline | Stable error by event and regime |
| Superposed residual process | Combined compensator is Poisson | Network-wide misspecification | Exp(1) and independence jointly |
| PIT-by-state | Uniform within depth/spread bins | Missing queue state | No systematic state distortion |

Brown and coauthors derive KS confidence bands for the transformed uniforms [15]. Filimonov and Sornette recommend Q-Q or cusum plots plus independence and Ljung-Box tests [24]. The China Vanke analysis used time-deformed durations and KS tests; nearly all smooth-cutoff fits passed by a large margin, whereas the monotonically decreasing alternative mostly failed [9].

### Table 19. Residual failure signature -> likely repair

| Observed failure | Likely cause | Repair to test |
|---|---|---|
| Too many very small z | Missing fast excitation or tied-event policy | Add fast SumExp term; test deterministic tie ordering |
| Heavy right tail | Missing slow component or inactive regimes | Slow term, piecewise baseline, or regime split |
| Daily U-shape in residuals | Constant baseline is wrong | Time-of-day baseline |
| Buy residuals serially correlated after sells | Missing `phi_BS` | Free the cross term |
| Cancel residuals depend on depth | Missing state dependence | Queue-reactive intensity |
| Negative short-lag dependence | Linear positive Hawkes cannot inhibit | Nonlinear/inhibitory model |
| Good in-sample, bad held-out | Overfit or regime shift | Regularization and shorter rolling window |

Do not run a KS test on parameters estimated and evaluated on the identical sample and treat its textbook p-value as exact. Use parametric bootstrap or held-out residuals, and inspect tests by event type, hour, volatility regime, and spread state.

**Decision-ready insight:** A likelihood winner that fails time-rescaling is not deployable. Residual independence is especially important because an apparently profitable intensity signal can simply be omitted seasonality or timestamp batching.

## 7. Hawkes Plus OFI Forecasting: Signal Design and Baseline Ladder

OFI aggregates pressure from liquidity supply and demand. Cont, Kukanov, and Stoikov found that short-horizon price changes for 50 NYSE stocks were mainly driven by OFI across limit orders, market orders, and cancellations, with a linear slope inversely related to depth [29]. A Hawkes model adds a forecast of how those event flows evolve, but it does not replace current book state.

### Table 20. Forecast features from a 2D or 8D Hawkes model

| Feature | Construction | Intended information |
|---|---|---|
| Trade intensity imbalance | `(lambda_buy-lambda_sell)/(lambda_buy+lambda_sell)` | Forecast aggressor-side pressure |
| Expected count imbalance | `E[N_buy(t+h)-N_buy(t)] - E[N_sell(t+h)-N_sell(t)]` | Multi-event horizon flow |
| Endogenous share | `(lambda_i-mu_i)/lambda_i` | Burst maturity and excitation state |
| Decay-weighted burst age | Time since triggering events weighted by kernels | Whether a burst is accelerating or fading |
| LOB intensity imbalance | Adds and cancels combined by side | Prospective depth pressure |
| Price-move hazard | `lambda_P+/(lambda_P+ + lambda_P-)` | Conditional next-move probability |
| Network shock score | Dominant-eigenvector weighted intensity | System-wide excitation |

The lab should not use expected trade-count imbalance as a market order trigger without conditioning on spread and depth. High buy intensity can predict more buys while price remains unchanged because liquidity replenishes at the ask.

### Table 21. Hybrid OFI architecture

| Layer | Inputs | Output | Why it is needed |
|---|---|---|---|
| Current state | L2 depth, queue imbalance, spread, microprice | Immediate pressure | Strong simple benchmark |
| Event history | 2D or 8D Hawkes intensities | Near-future arrival pressure | Captures clustering |
| Price context | Trough/crest, short return, volatility | Conditional asymmetry | Uses established lab signal |
| Burst state | Burst age, count, early decidedness | Continuation probability | Uses early resolution finding |
| Execution state | Fees, slippage, inventory, latency | Net expected value | Converts prediction into tradability |
| Final forecaster | Regularized logit or boosted shallow tree | Probability and expected net edge | Tests incremental Hawkes value |

### Case study: simple queue imbalance

Gould and Bonart fitted a logistic next-mid-price-move model on 10 Nasdaq stocks using 2014 LOBSTER data, with **252 days** and a common sample of **25,200 observations per stock** split 80/20 [31]. Queue imbalance achieved AUC about **.70-.80** for large-tick stocks and **.60-.65** for small-tick stocks, versus .50 random [31]. All linear coefficients were significant at the 99% level [31].

### Table 22. Mandatory baseline ladder

| Rank | Baseline | What Hawkes must beat |
|---:|---|---|
| 1 | Unconditional class rate | Any directional information |
| 2 | Last-event or last-sign rule | Persistence without model complexity |
| 3 | Poisson with time-of-day rate | Clustering beyond seasonality |
| 4 | EWMA event rate by side | Flexible recent-activity memory |
| 5 | AR/VAR on binned buy-sell counts or OFI | Linear discrete-time dependence |
| 6 | Queue-imbalance logistic | Strong top-of-book direction signal |
| 7 | OFI plus spread/depth logistic | Full simple microstructure baseline |
| 8 | Queue-reactive model without Hawkes | State dependence alone |
| 9 | Hybrid state plus Hawkes | Candidate production model |

### Case study: crypto event-time prediction

Cestari and coauthors used **1,615,982** Bitfinex USDT/USD LOB records from April 13 to May 7, 2019, with depth to 50 levels and at least one-second resolution [17]. Their design trained Hawkes for 20 minutes, a conditional-output estimator for 50 minutes, warmed up 2.5 minutes, and predicted over five seconds in 50 two-minute scenarios [17]. Hawkes beat a one-second naive timing rule and a 60-second moving average and approached an oracle [17].

### Table 23. Forecasting evidence and its boundary

| Study | Target | Hawkes result | Critical limitation |
|---|---|---|---|
| NIFTY | 1-minute OFI | SumExp strongest parametric SPA result | One day; 375 values |
| Bitfinex USDT/USD | Next-event time feeding return sign | Beat naive and moving average | Zero returns removed; fees excluded [17] |
| Bitcoin HawkesTime | Short-horizon return sign | Timing model beat sign-only and benchmark across tests [36] | Fixed $1,000 notional; costs not established [36] |
| Queue imbalance | Next mid-price direction | AUC up to about .80 | No Hawkes; stock tick-size dependence |
| EUREX QRH | Event-rate fit | State plus history improved pure-state and pure-history | Mainly generative goodness-of-fit |

**Decision-ready insight:** The most defensible alpha test is incremental: does Hawkes intensity add out-of-sample log loss, calibration, and net PnL beyond OFI, queue imbalance, trough state, and recent-event EWMA? A Hawkes-versus-Poisson victory is insufficient.

## 8. Honest Boundary Conditions: When Hawkes Wins and When It Fails

### Table 24. Conditions under which Hawkes is likely to add value

| Condition | Mechanism | Observable evidence | Best application |
|---|---|---|---|
| Strong burst clustering | Events trigger follow-on events | Residual dependence under Poisson/EWMA | Arrival-time forecast |
| Stable cross-event pathways | Adds, cancels, and trades interact repeatedly | Kernel heat maps stable across days | LOB simulation and execution |
| Several reaction speeds | Fast machines plus slower participants | SumExp beats single exponential | Online intensity features |
| Event-time target | Target is next arrival or count | Likelihood and calibration improve | Queue management |
| State is separately modeled | Depth/spread explain baseline | QRH beats pure Hawkes | Hybrid microstructure model |
| Adequate event volume | Enough observations per type and regime | Tight bootstrap bands | High-dimensional estimation |

Hawkes often beats Poisson because Poisson intentionally excludes self-excitation. Lu and Abergel found Poisson failed to capture recurrence-time distributions and produced a flat volatility signature, while one- and two-exponential Hawkes models improved those stylized facts [18]. That is a valid generative gain, but it is a low bar for trading alpha.

### Table 25. Conditions under which Hawkes fails or misleads

| Failure | Why it happens | Evidence | Mitigation |
|---|---|---|---|
| Nonstationary baseline | Activity shifts are mistaken for offspring | Regime concatenation can estimate n=1 [24] | Piecewise baseline and change-point segmentation |
| Timestamp bundling | Fake very-short-lag clustering | Randomized Poisson example estimated n about .856 [24] | Preserve exchange sequence IDs; sensitivity tests |
| Wrong kernel | Long memory forced into one exponential | Hardiman-Filimonov divergence | Compare SumExp, power law, nonparametric shape |
| Positive-only kernels | Inhibition cannot be represented | DAX LOB shows inhibitory effects [18] | Nonlinear/inhibitory Hawkes |
| Omitted queue state | History proxies for depth | QRH materially improves pure Hawkes | Add spread and queue functions |
| Parameter explosion | `d+2d^2` parameters for full exponential matrix | 10D can require 210 parameters [24] | Symmetry tests, sparsity, block structure |
| Local optima | Likelihood is non-concave | Multiple maxima observed in LOB calibration [18] | Multistart, global search audit, parameter bounds |
| Thin event types | Cross-kernels become noise | Nonparametric methods need substantial data [19] | Pool or reduce dimensions |
| No price transmission | More same-side trades do not move mid | Replenishment absorbs pressure | Couple with OFI and depth |
| Costs dominate | Accuracy gain is economically too small | Crypto case omitted fees [17] | Full maker/taker and slippage simulation |

A further identification problem comes from Hawkes' original theory: a self-exciting process can share second-order properties with a suitable doubly stochastic process, so covariance evidence alone may not distinguish endogenous excitation from a changing latent rate [16]. Causal language should therefore remain conditional on the model.

### Table 26. Claim-strength hierarchy

| Claim | Evidence required | Acceptable wording |
|---|---|---|
| Events cluster | Poisson/EWMA residual rejection | "Arrivals are clustered" |
| Hawkes fits arrivals | Held-out likelihood plus residual pass | "Hawkes describes event timing" |
| Event j predicts event i | Stable out-of-sample cross-kernel | "j improves prediction of i" |
| Event j causes event i | Exogenous identification beyond history | Usually do not claim |
| Hawkes predicts direction | Incremental calibrated classification gain | "Intensity adds directional information" |
| Hawkes is tradable | Net PnL after latency, fees, and slippage | "Strategy has positive tested net value" |

**Decision-ready insight:** Hawkes should survive four nested competitions: seasonality, recent-rate memory, queue state, and economic costs. It is most likely to win on timing and simulation, and least likely to win as a naked return-sign predictor.

## 9. Implementation Blueprint for Binance Perpetuals

The lab has enough event volume for a serious low-dimensional test: 587,865 trades over about 48 hours is approximately **3.40 trades/s** on average; 652,831 L2 samples is about **3.78 samples/s**; 425K mid samples is about **2.46 samples/s**. These are averages derived from the supplied counts, not exchange event rates, because sampling and batching may differ.

### Table 27. Event reconstruction specification

| Event type | Rule | Required fields | Ambiguity check |
|---|---|---|---|
| Buy execution | Aggressor buys at ask | trade time, side, price, quantity, ID | Binance aggressor convention |
| Sell execution | Aggressor sells at bid | Same | Correct buyer-maker inversion |
| Bid add | Best-bid quantity increases without price loss | L2 sequence, price, quantity | Trade and update ordering |
| Ask add | Best-ask quantity increases | Same | Snapshot aliasing |
| Bid cancel | Best-bid quantity decreases excluding executions | L2 plus matched trades | Cannot infer cleanly from sparse snapshots |
| Ask cancel | Best-ask quantity decreases excluding executions | Same | Same problem |
| Price up | Mid increases | Synchronized best bid/ask | Crossed or stale book |
| Price down | Mid decreases | Same | Packet reordering |

If L2 data are periodic samples rather than exchange-delta messages, an observed quantity reduction cannot always be separated into cancel, execution, and multiple hidden updates. In that case, fit a four-event trade/price model first or label generic bid/ask depletion rather than fabricating cancellations.

### Table 28. Candidate model sequence

| Model | Dimension | Kernel | Purpose | Promote only if |
|---|---:|---|---|---|
| M0 | 2 | None: Poisson/EWMA | Baseline | Reference only |
| M1 | 2 | One exponential | Minimum Hawkes | Held-out likelihood and residual gain |
| M2 | 2 | Two or three exponentials | Multi-timescale trade flow | Better residuals and net forecast value |
| M3 | 2 marked | SumExp with size bins or log size | Large-trade response | Stable across days |
| M4 | 4 | Buy, sell, price up, price down | Link flow to moves | Improves next-move calibration |
| M5 | 8 | EUREX-like LOB taxonomy | Adds/cancels/executions | Event reconstruction is reliable |
| M6 | 8 state-dependent | Queue-reactive SumExp | History plus depth/spread | Beats state-only and Hawkes-only |
| M7 | Sparse cross-coin | Selected CRV/BICO/HOME/BEAT events | Propagation | Synchronized event data exist |

A full exponential `d`-variate model has `d+2d^2` parameters if every pair has its own amplitude and decay. Filimonov and Sornette illustrate the explosion: a general 6D example has 78 parameters and 10D has 210 [24]. Fixing a shared decay grid and estimating amplitudes converts SumExp into a more stable, interpretable design.

### Table 29. Walk-forward experiment design

| Element | Recommended design | Leakage prevented |
|---|---|---|
| Ordering | Strict exchange sequence before local timestamp | Packet-arrival hindsight |
| Training | Rolling historical block only | Future regimes |
| Kernel selection | Inner validation inside training period | Test-set model choice |
| Evaluation | Multiple untouched chronological blocks | Dependence leakage |
| Residuals | Held-out by event type and state | In-sample optimism |
| Forecast horizon | 100 ms, 500 ms, 1 s, 5 s where data permit | Horizon cherry-picking |
| Labels | Next trade side, next mid move, h-second OFI | Target ambiguity |
| Costs | Binance maker/taker schedule, queue delay, slippage | Paper-profit inflation |
| Uncertainty | Day/block bootstrap, not random event bootstrap | Serial dependence |

### Table 30. Online monitoring and kill criteria

| Metric | Warning | Kill or refit trigger |
|---|---|---|
| `rho(G)` | Rising toward 1 | Confidence bound reaches/exceeds 1 |
| Baseline share | Abrupt shift | Persistent break across windows |
| KS uniformity | Marginal drift | Rejection across consecutive blocks |
| Residual autocorrelation | New lag peak | Material serial dependence remains |
| Type-rate calibration | One event family biased | Error exceeds predefined tolerance |
| Parameter drift | Decay grid weights jump | Regime change or data defect |
| Incremental log loss | Gain shrinks | No gain over state-only baseline |
| Net expected value | Below cost buffer | Stop trading signal |
| Data integrity | Sequence gaps or crossed book | Disable event reconstruction immediately |

Operationally, exponential or fixed-grid SumExp kernels permit recursive state updates, avoiding full history scans. General likelihood can be O(N^2), while exponential recursion can reduce it to O(N) [24]. This is the main reason to prefer SumExp over a direct power law in the online path even if a power law is used offline as a diagnostic.

**Decision-ready insight:** Build the event tape and baseline ladder before optimizing Hawkes. A clean 2D test on 48 hours is more valuable than an 8D fit whose cancel labels were inferred incorrectly from snapshots.

## Synthesis: What Hawkes Adds, What It Cannot Add

### Table 31. Cross-study comparison

| Entity or strategy | Mechanism | Scope | Evidence base | Time horizon | Trade-off |
|---|---|---|---|---|---|
| Hewlett EUR/PLN | Same-side exponential clustering | 2D buy/sell | 2,308 fitted trades | Seconds to minutes | Exact matrix, small symmetric sample |
| Xu et al. China Vanke | Marked self/cross smooth-cutoff response | 2D aggressive flow | 21 days, 42 fits | Tens of seconds | Rich mechanism, matrix values largely graphical |
| Achab et al. EUREX | Integrated event-network branching | 8D/12D/16D | 338 days, four futures | Up to 500-1,000 s lag | Strong breadth, Level I and no volume |
| Filimonov-Sornette | Rolling exponential MLE | 1D mid-price changes | 298.586M trades behind event tape | 10-30 minute fit windows | Regime sensitivity, short memory |
| Hardiman et al. | Long-memory power-law reflexivity | 1D mid-price changes | 1998-2011 | Milliseconds to weeks | Broad memory, near-critical interpretation risk |
| NIFTY OFI | Simulated intensity-to-OFI forecast | 2D trade flow | One day, 375 minutes | 1-minute forecast | Useful kernel comparison, weak breadth |
| Queue-reactive Hawkes | Book state times history | 8D Level I | Bund and DAX over about a year | Intraday | Better fit, more state parameters |
| Simple queue logistic | Current depth imbalance | One feature plus logit | 10 stocks, 252 days | Next mid move | Cheap and strong, no event genealogy |
| Crypto Hawkes timing | Next-event timing feeding return sign | Univariate/hybrid LOB | 1.616M records, 50 scenarios | 5 seconds | Beats naive timing, fees omitted |

Three non-obvious tensions emerge.

First, the strongest branching evidence and the strongest trading evidence are not the same. EUREX's DAX network norm near .98 demonstrates intense endogenous interaction [6], but it does not establish a profitable directional signal. The queue-imbalance logit has no branching interpretation yet produces substantial next-move AUC [31]. Mechanistic richness and predictive utility must be scored separately.

Second, a lower branching ratio can be operationally better. Near-critical systems produce long clusters and unstable estimation; the lab's .276 implies shorter clusters and faster forgetting. That may reduce pure Hawkes forecast gain, but it also makes a rolling model easier to control. The right question is not "Is CRV critical?" but "Does cross-type intensity improve the next decision after state controls?"

Third, kernel flexibility and causal interpretability pull in opposite directions. A single exponential has a clean half-life but can miss multiple scales. Power laws absorb broad dependence but may also absorb seasonality and regime variation. Fixed-grid SumExp offers a useful compromise: identifiable time buckets, recursive computation, and enough flexibility to challenge the single-exponential null.

The integrated conclusion is narrow but actionable. Hawkes adds value when the trading decision depends on when and what event occurs next, especially inside bursts or around queue depletion. It cannot, by itself, tell whether repeated buys will move price, whether liquidity will replenish, or whether gross predictability exceeds fees.

## APPLICATION TO OUR LAB

### Table 32. Ranked program by expected value

| Rank | Project | Expected value | Effort | Primary success metric | Why now |
|---:|---|---|---|---|---|
| 1 | 2D buy-sell SumExp intensity feature | High | Low-medium | Incremental held-out log loss and net PnL | 587,865 trades and known burst structure |
| 2 | Trough-conditioned intensity imbalance | High | Low | Lift over trough-only 53.9% buy baseline | Directly combines two established signals |
| 3 | Residual and timestamp audit | High | Low | Exp(1), uniformity, independence pass | Prevents fake excitation from batching |
| 4 | Burst-age execution policy | Medium-high | Medium | Fill quality and adverse selection | Early decidedness .445 > late .399 |
| 5 | 8D queue-reactive Hawkes | Medium-high | High | Gain over OFI/depth-only baseline | 652,831 L2 samples, if events are reconstructable |
| 6 | Rolling branching-regime monitor | Medium | Low | Stable relation to spread/volatility/liquidations | Existing .276 benchmark |
| 7 | Formal power-law kernel test | Medium | Medium | Out-of-sample residual and likelihood gain | Candidate exponent 1.21 and extreme CV |
| 8 | Marked size/liquidation model | Medium | Medium-high | Better large-move hazard | Perpetual futures have heterogeneous marks |
| 9 | Cross-coin Hawkes network | Low initially | High | Incremental CRV forecast | Only worthwhile with synchronized event tapes |
| 10 | Direct Hawkes-only market-order strategy | Low | Medium | Positive cost-adjusted PnL | Most likely to confuse activity with alpha |

### Priority 1: 2D SumExp buy-sell model

Fit M1 and M2 on the exact same trade tape. Use rows as affected types and columns as triggers. Report `G_BB`, `G_BS`, `G_SB`, `G_SS`, `rho(G)`, baseline rates, and confidence intervals. Compare the result to Hewlett's diagonal .591 benchmark, but do not regularize toward it because the market, era, asset class, and sample construction differ.

The supplied .276 univariate ratio implies a cluster size of `1/(1-.276)=1.381`. The multivariate fit can reveal whether aggregation hid asymmetric pathways. For example, moderate buy-to-buy excitation plus sell-to-buy response can produce the same aggregate ratio as a different network with no cross terms.

### Table 33. Exact outputs for the first experiment

| Output | Required form | Decision use |
|---|---|---|
| Amplitude matrices | One per decay scale | Immediate jump strength |
| Integrated `G` | 2x2 with bootstrap bands | Branching and pathway comparison |
| `rho(G)` | Estimate plus upper band | Stability |
| Half-lives | Seconds for each fixed decay | Burst horizon |
| Baseline `mu(t)` | Hour or regime profile | Exogenous activity |
| Held-out residuals | Q-Q, KS, ACF, Ljung-Box | Model validity |
| Expected h-counts | h=100 ms to 5 s | Forecast feature |
| Incremental forecast gain | Against EWMA, VAR, OFI, trough | Economic relevance |

### Priority 2: combine intensity with the trough asymmetry

The lab already knows troughs are the cleaner signal: trough -> next-trade buy is **53.9%**, lift **1.10x**, with a 99% confidence interval excluding the base, while crests still predict buys at **51.8%** and therefore do not predict sells. This asymmetry argues against a symmetric reversal rule.

Define a pre-event feature `H=(lambda_buy-lambda_sell)/(lambda_buy+lambda_sell)`. Test a regularized model with trough, crest, H, spread, queue imbalance, recent return, and interactions `trough x H` and `crest x H`. The high-value hypothesis is not simply `H>0 -> buy`; it is that positive Hawkes pressure at a trough identifies continuation of the lab's observed buy skew, while negative pressure may veto weak troughs.

### Table 34. Trough-Hawkes hypothesis grid

| State | Hawkes imbalance | Hypothesis | Action before validation |
|---|---:|---|---|
| Trough | Strong positive | Highest buy continuation probability | Candidate long feature |
| Trough | Neutral | Existing 53.9% effect only | Baseline trough behavior |
| Trough | Negative | Hawkes may veto trough | Avoid automatic long |
| Crest | Positive | Consistent with observed 51.8% buy rate | Do not force short |
| Crest | Negative | Possible sell only if independently validated | Research cell, not rule |
| Neither | Extreme either way | Pure burst pressure | Compare with EWMA burst baseline |

Primary metrics should be log loss, Brier score, calibration slope, precision at economically actionable thresholds, and cost-adjusted PnL. Overall accuracy is secondary because small changes around a 50% base can be misleading.

### Priority 3: validate excitation against data artifacts

The lab's arrival CV of **78** is extraordinarily large, but CV alone does not distinguish self-excitation, time-varying baseline, outages, liquidations, or timestamp batching. Preserve exchange trade IDs and sequence ordering. Repeat fits under at least three tie policies: exchange order, deterministic grouped marks, and small within-timestamp jitter used only as a sensitivity test. A large swing in fast-kernel mass means the model is learning the clock.

Split the 48 hours by hour, volatility, spread, and known data gaps. Fit separate baselines or exclude broken intervals rather than concatenate regimes. Filimonov and Sornette's calibration experiments show exactly why this matters: mixed regimes and randomized ties can generate near-critical estimates even when the underlying mechanism is not near-critical [24].

### Table 35. Data-audit checklist

| Check | Pass condition | Failure response |
|---|---|---|
| Trade-ID monotonicity | No unexplained reversals | Reorder or isolate packet |
| Duplicate identity | Exact duplicates removed once | Preserve genuine separate fills |
| Timestamp ties | Stable fast mass across policies | Downgrade sub-timestamp inference |
| L2 sequence gaps | No hidden interval in event construction | Reset state and censor window |
| Trade-book synchronization | Execution matches contemporaneous quote | Estimate and correct lag |
| Crossed/stale book | Rare and explainable | Exclude or repair |
| Outage intervals | Explicitly labeled | Do not bridge with one kernel |
| Candle identity | Preserve established 96.6% exact rate | Investigate remaining 3.4% before aggregation use |

### Priority 4: exploit early burst resolution

The lab's median burst has 14 trades at the one-second definition, burst CV is 28.3, and decidedness is stronger early, **.445**, than late, **.399**. A Hawkes model naturally provides burst age, current endogenous intensity, and expected remaining offspring. That makes it more suitable for deciding when to join or stop joining a burst than for predicting a distant candle return.

At each event, estimate expected remaining buy and sell counts over 250 ms, 1 s, and 5 s. Compare them with a simpler exponentially weighted signed-count feature. If Hawkes does not improve fill quality or adverse selection over that EWMA, use the simpler model.

### Table 36. Burst execution experiment

| Decision | Hawkes feature | Baseline | Metric |
|---|---|---|---|
| Enter with burst | Expected same-side descendants | First-k trade sign majority | Post-entry microprice move |
| Delay entry | Fast intensity still accelerating | Inter-arrival shortening | Slippage vs missed move |
| Stop joining | Endogenous share decaying | Fixed trade count | Adverse selection |
| Passive quote | Opposite cancel/add hazards | Static queue imbalance | Fill probability and markout |
| Exit | Predicted cross-side response | Fixed holding time | Net markout after fees |

### Priority 5: build 8D only if L2 event labels are defensible

Map CRV to `P+`, `P-`, buy execution, sell execution, bid add, ask add, bid cancel/depletion, and ask cancel/depletion. If the 652,831 L2 samples are snapshots rather than deltas, call the last four "observed add/depletion" and avoid claiming true order submissions or cancellations.

Use NPHC first to screen the 64 integrated interactions. Retain stable pathways and then fit a fixed-grid SumExp QRH model. This follows the EUREX division of labor: integrated-matrix discovery before detailed lag calibration. In production, benchmark against a state-only model because EUREX QRH evidence shows that both state and history matter [22].

### Table 37. Promotion gates and expected-value stop rules

| Gate | Minimum requirement | If it fails |
|---|---|---|
| Data validity | Reproducible event labels | Stop at 2D/4D |
| Arrival fit | Held-out likelihood gain | Use EWMA/VAR |
| Residual fit | No persistent marginal or serial failure | Change kernel/state model |
| Stability | `rho(G)` safely below 1 | Shorten window or constrain model |
| Incremental prediction | Better than trough+OFI+queue baseline | Do not expose Hawkes to strategy |
| Economic value | Positive after fees, slippage, latency | Retain only for simulation/monitoring |
| Regime robustness | Gain on multiple chronological blocks | Treat as research-only |
| Complexity value | Gain justifies latency and maintenance | Use simpler baseline |

The ranked conclusion is clear: **2D SumExp plus trough and burst state has the highest expected value**. An 8D queue-reactive model is the best second-stage research program. A cross-coin or stand-alone directional Hawkes strategy should receive no production capital until the simpler hierarchy is beaten.

## References

1. *Hawkes processes in finance*. https://arxiv.org/abs/1502.04592
2. *The time-rescaling theorem and its application to neural spike train data analysis - PubMed*. https://pubmed.ncbi.nlm.nih.gov/11802915
3. *tick.hawkes — tick 0.8.0.2 documentation*. https://x-datainitiative.github.io/tick/modules/hawkes.html
4. *Hawkes Processes in High-Frequency Trading*. https://arxiv.org/pdf/2503.14814
5. *Critical reflexivity in financial markets: a Hawkes process analysis | The European Physical Journal B | Springer Nature Link*. https://link.springer.com/content/pdf/10.1140/epjb/e2013-40107-3.pdf
6. *Analysis of order book flows using a nonparametric estimation of the branching ratio matrix*. https://arxiv.org/pdf/1706.03411
7. *Forecasting high frequency order flow imbalance using Hawkes processes*. https://arxiv.org/pdf/2408.03594
8. *Queue-reactive Hawkes models for the order flow*. https://arxiv.org/abs/1901.08938
9. *Modeling aggressive market order placements with Hawkes factor models | PLOS One*. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0226667
10. *arxiv.org*. https://arxiv.org/pdf/1201.3572
11. *O X*. https://arxiv.org/pdf/1403.5227
12. *arxiv.org*. https://arxiv.org/pdf/1302.1405
13. *journals.plos.org*. https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0226667&type=manuscript&download=1
14. *journals.plos.org*. https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0226667&type=manuscript
15. *Time Rescaling*. https://sites.stat.columbia.edu/liam/teaching/neurostat-fall17/papers/brown-et-al/time-rescaling.pdf
16. *h Jl, ~^ ( ) = h { JL "> ) h { JL ) •*. https://www.dcscience.net/Hawkes-Biometrika-1971.pdf
17. *Untitled*. https://arxiv.org/pdf/2312.16190
18. *High dimensional Hawkes processes for limit order books Modelling, empirical analysis and numerical calibration*. https://hal.science/hal-01686122/file/LuAbergelHawkes.pdf
19. *arxiv.org*. https://arxiv.org/pdf/1401.0903
20. *Introduction*. https://arxiv.org/html/2503.14814
21. *arxiv.org*. https://arxiv.org/pdf/1811.08076
22. *arxiv.org*. https://arxiv.org/pdf/1901.08938
23. *Hawkes Pe Tl Ll*. https://people.math.ethz.ch/~embrecht/ftp/Hawkes_PE_TL_LL.pdf
24. *arxiv.org*. https://arxiv.org/pdf/1308.6756v3
25. *Hawkes-based models for high frequency financial data: Journal of the Operational Research Society: Vol 73 , No 10  - Get Access*. https://www.tandfonline.com/doi/full/10.1080/01605682.2021.1952116
26. *Hawkes Process Models for High-Frequency Trade Arrivals*. https://zamrik.com/wp-content/uploads/2026/04/research_hawkes_hft-8.pdf
27. *http://frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2022.940133/full*. http://frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2022.940133/full
28. *http://dl.acm.org/doi/full/10.1145/3770177.3770214*. http://dl.acm.org/doi/full/10.1145/3770177.3770214
29. *Price Impact of Order Book Events | Journal of Financial Econometrics | Oxford Academic*. https://academic.oup.com/jfec/article/12/1/47/816163
30. *ieeexplore.ieee.org*. https://ieeexplore.ieee.org/document/11251862
31. *Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book*. https://arxiv.org/pdf/1512.03492
32. *NealLovesProgramming (Neal Batra) · GitHub*. https://github.com/NealLovesProgramming
33. *GitHub - NealLovesProgramming/Hawkes-Processes-in-High-Frequency-Trading: Modeling High-Frequency Data with Bivariate Hawkes Processes: Power-Law vs. Exponential Kernels. A study*. https://github.com/NealLovesProgramming/Hawkes-Processes-in-High-Frequency-Trading
34. *Hawkes-Processes-in-High-Frequency-Trading/README.md at main · NealLovesProgramming/Hawkes-Processes-in-High-Frequency-Trading · GitHub*. https://github.com/NealLovesProgramming/Hawkes-Processes-in-High-Frequency-Trading/blob/main/README.md
35. *Introduction*. https://arxiv.org/html/2503.14814v1
36. *Forecasting Bitcoin price movements using multivariate Hawkes processes and limit order book data | Decisions in Economics and Finance | Springer Nature Link*. https://link.springer.com/article/10.1007/s10203-026-00570-z
37. [
            Analysis of Individual High-Frequency Traders’ Buy–Sell Order Strategy Based on Multivariate Hawkes Process - PMC
        ](https://pmc.ncbi.nlm.nih.gov/articles/PMC8871091)
38. *Hewlett2006 Price Impact*. https://users.iems.northwestern.edu/~armbruster/2007msande444/Hewlett2006%20price%20impact.pdf
39. *(PDF) Hawkes Processes in Finance ResearchGate https://www.researchgate.net › ... › birds › Hawks*. https://www.researchgate.net/publication/272422571_Hawkes_Processes_in_Finance
40. *Brown EN, Barbieri R, Ventura V, Kass RE, Frank LM (2002)*. https://ordb.biotech.ttu.edu/odordb/Data/78279?db
41. *Statistical Models for Earthquake Occurrences and*. https://www.jstor.org/stable/2288914
42. *GitHub - sb2714/hawkes-ofi: forecasting order-flow imbalance ...*. https://github.com/sb2714/hawkes-ofi
43. *Forecasting High Frequency Order Flow Imbalance using Hawkes ...*. https://link.springer.com/article/10.1007/s10614-025-11039-3
44. *Hawkes processes in finance : Emmanuel Bacry : Free Download ...*. https://archive.org/details/arxiv-1502.04592
45. *Market Microstructure in the Crypto World - Binance*. https://www.binance.com/en/square/post/28353786779530
46. *(PDF) Stability of nonlinear Hawkes processes - ResearchGate*. https://www.researchgate.net/publication/38351813_Stability_of_nonlinear_Hawkes_processes
47. *Hawkes Process-Driven Models for Limit Order Book Dynamics*. https://www.maths.ox.ac.uk/system/files/attachments/Hawkes%20Process-Driven%20Models%20for%20Limit%20Order%20Book%20Dynamics_0.pdf
48. *Statistical model for standard seismicity and detection of ...*. https://www.sciencedirect.com/science/article/pii/0040195189901911
49. *Forecasting high frequency order flow imbalance using Hawkes ...*. https://arxiv.org/html/2408.03594v1
50. *Estimation of branching ratio for Hawkes processes*. https://www.fbc.keio.ac.jp/~potiron/Potiron2025estimationworkingpaper.pdf
51. *Limit Order Book dynamics and order size modelling using ...*. https://www.sciencedirect.com/science/article/pii/S1544612324011863
52. *Statistical Models for Earthquake Occurrences and Residual ...*. https://bemlar.ism.ac.jp/zhuang/Refs/Refs/ogata1988.pdf
53. *A Deterministic Limit Order Book Simulator with Hawkes-Driven ...*. https://arxiv.org/pdf/2510.08085v1
54. *A Cluster Process Representation of a Self-Exciting Process - jstor*. https://www.jstor.org/stable/3212693
55. *Limit theorems for nearly unstable Hawkes processes*. https://djalil.chafai.net/wiki/_media/dauphine2014hawkes%3A20140319-dauphine-hawkes-rosenbaum.pdf
56. *The Long Memory of Order Flow in the Foreign Exchange Spot Market*. https://arxiv.org/abs/1504.04354
57. [[PDF] The Long Memory of Order Flow in the Foreign Exchange Spot Market](https://people.maths.ox.ac.uk/porterm/papers/long-memory-published.pdf)
58. *Estimating the Hawkes Process From a Discretely Observed ...*. https://www.tandfonline.com/doi/pdf/10.1080/10618600.2025.2450463
59. *Stability of nonlinear Hawkes processes - Project Euclid*. https://projecteuclid.org/journals/annals-of-probability/volume-24/issue-3/Stability-of-nonlinear-Hawkes-processes/10.1214/aop/1065725193.short
60. *Binance BTC Spot Order Book Depth Microstructure Backtesting ...*. https://www.holysheep.ai/articles/en-binance-btc-xianhuo-order-book-depth-microstructur-2026-06-27-0018.html
61. *Forecasting High Frequency Order Flow Imbalance*. https://arxiv.org/abs/2408.03594
62. *Analysis of order book flows using a ...*. https://ar5iv.labs.arxiv.org/html/1706.03411
63. *Branching-ratio approximation for the self-exciting Hawkes ...*. https://link.aps.org/doi/10.1103/PhysRevE.90.062807
64. *Market Microstructure Paper | PDF | High Frequency Trading ...*. https://www.scribd.com/document/1038515235/Market-Microstructure-Paper-1
