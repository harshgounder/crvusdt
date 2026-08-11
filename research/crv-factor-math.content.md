# CRV Factor Math: A Leakage-Safe Hourly Modeling Playbook

## Executive Summary

- **Model Returns, Not the Price Level**: CRV, BTC, ETH, stablecoin supply, and TVL can all trend, making a raw-price regression look excellent while forecasting nothing. Model CRV's next-hour log return, residual return, or net trade payoff instead; test price-level relationships only after cointegration is established [11].
- **Start With a Baseline Ladder**: A regularized distributed-lag model, a spline/GAM, and a dynamic-beta Kalman model offer the best complexity-to-sample-size trade-off for this use case. Institutional research emphasizes that financial return prediction is a small-sample, low-signal problem in which modestly flexible models are more credible than unconstrained complexity [19].
- **Treat the Reported Correlations as Conditional**: The user's BTC correlation of **0.59 [M]** is not a structural constant. A simple contemporaneous linear interpretation gives `0.59^2 = 34.81% [E]` of variance associated with BTC, but only under the same sample, standardization, and single-regressor assumptions; it is not an out-of-sample forecast R-squared.
- **Use Regimes as Probabilities, Not Labels From the Future**: Estimate filtered bull, bear, and choppy probabilities using information available at time `t`. Crypto HMM research finds state-specific linear and nonlinear predictor effects and identifies distinct bull, bear, and calm states [6].
- **Put Numerical Methods in Their Proper Lane**: Runge-Kutta numerically propagates a specified differential equation; Newton's method finds a root or optimizes an objective; Taylor series gives a local approximation. None discovers `CRV_price = f(factors)` without an estimation objective and data [25][21].
- **Expect ML Edge to Be Fragile**: Boosted trees are valuable for interactions and nonlinear thresholds, but finance has weak signal, adaptive competition, and a changing data-generating process. Known signals invite trading that erodes the predictability itself [19].
- **Do Not Interpret 153 Trades as a Stable Law**: A **71% [M]** win rate over **153 [M]** trades has an approximate Wilson **95% [E]** interval of **63.4%-77.6% [E]** when the rounded win rate is treated as binomial. Dependence, regime clustering, model selection, and costs make the effective uncertainty wider; data reuse can turn chance into an apparently satisfactory result [23].
- **There Is No Universal Minimum Backtest Length**: Under a simple independent-binomial design, approximately **317 [E]** trades would target a **+/-5 percentage-point [P]** margin around a **71% [M]** rate. That is not sufficient by itself: the test also needs multiple distinct volatility and trend regimes, a locked holdout, and enough net PnL observations for serial-correlation-aware inference [67].
- **Interpret the 40% Ceiling Carefully**: If the user's measured decomposition leaves **60% [M]** of hourly CRV return variance idiosyncratic, the measured common component is **40% [E]**. CRV-specific fees, TVL, crvUSD supply, funding, OI, and liquidity may explain part of the residual only if it contains omitted structure; genuinely irreducible news remains unforecastable.
- **Use the Factor Model as a Gate**: Keep the existing **1h [M]**, **$5-$40 [M]** mean-reversion setup as the base strategy. Let the factor model veto entries, lower size, or require a higher expected net payoff in adverse regimes rather than trying to predict every candle.

### Numerical-label convention

`[M]` means measured or source-reported. `[E]` means calculated or estimated in this report. `[P]` means a tunable design placeholder that must be selected inside training data. Constants and indices inside equations, citation identifiers, years in bibliographic records, and numbers embedded in URLs or API paths are syntax or identifiers rather than empirical claims.

| Input or derived fact | Status | Correct interpretation | Evidence |
|---|---|---|---|
| CRVUSDT on Binance | User-selected market | Exchange-specific microstructure and futures availability matter; results do not automatically transfer to another venue. | Binance klines are keyed by open time and provide OHLCV bars [16]. |
| **1h [M]** holding horizon | Measured design | All labels, embargoes, costs, and feature timestamps must be aligned to the next-hour decision. | Rolling-origin evaluation must train only on observations preceding each forecast [58]. |
| **71% [M]** wins over **153 [M]** trades | Measured result | Promising descriptive evidence, not a stable population parameter. | The Wilson method is designed for interval estimation of proportions [14]. |
| BTC correlation **0.59 [M]** | Measured association | Re-estimate by time and regime; do not convert it directly into a forecast claim. | HMM evidence finds different predictor effects conditional on hidden states [6]. |
| Idiosyncratic share **60% [M]** | Measured decomposition | It is residual variance relative to the factor set and estimator used, not necessarily metaphysically unexplainable noise. | Crypto studies report common factor structure in both returns and volatility [17]. |
| Common share **40% [E]** | Arithmetic complement | This bounds only the contribution of the measured common component, not a future model's realized forecast R-squared. | Financial prediction remains a weak-signal problem despite richer methods [19]. |

## Eight Functional-Form Families, One Baseline Ladder

The first modeling decision is the target. Let `p_t = log(CRV_price_t)` and `r_{t+1} = p_{t+1} - p_t`. A practical factor model is

`r_{t+1} = alpha + sum_k sum_j beta_(k,j) x_(k,t-j) + phi r_t + epsilon_(t+1)`.

For the trading application, an even better target may be the base trade's net outcome:

`y_t = gross_PnL_(t,t+h) - fees_t - spread_t - slippage_t`,

estimated only when the existing mean-reversion setup produces an entry. This makes the model a meta-label or gate rather than a replacement signal.

| Functional form | Mathematical form | Appropriate use | Data and principal failure mode | Institutional or research context |
|---|---|---|---|---|
| Historical mean | `r_(t+1)=alpha+epsilon` | Mandatory no-factor benchmark. | Minimal data; exposes whether complexity beats a constant honestly. | Financial ML gains must be judged against simple benchmarks [19]. |
| Linear ARX factor model | `r_(t+1)=alpha+phi r_t+beta'x_t+epsilon` | Direction, exposure, and a transparent BTC/ETH beta. | Moderate data; unstable coefficients and omitted nonlinearities. | Linear factor structures remain the interpretable baseline for return modeling [19]. |
| Ridge distributed lag | Minimize `sum e_t^2 + lambda||beta||_2^2`. | Correlated BTC, ETH, funding, OI, and lag blocks. | Handles collinearity; shrinkage can hide structural breaks. | Ridge is least squares with an L2 penalty [65]. |
| Lasso or elastic net | Penalize `L1`, or combine `L1` and `L2`. | Sparse lag and factor screening. | Selection becomes unstable when predictors are highly correlated. | Regularization constrains model size to improve out-of-sample prediction [19]. |
| Polynomial regression | Add `x_k^2`, `x_k x_l`, and selected higher powers. | A few theory-motivated curvatures or interactions. | Global high-degree powers oscillate, extrapolate badly, and explode the trial count. | Extensive data mining requires a higher significance hurdle [68]. |
| Piecewise spline regression | `r=alpha+sum_m theta_m B_m(x)+epsilon`. | Smooth thresholds in funding, volatility, or residual z-score. | Knot and smoothness selection require nested validation. | Smoothing and nonparametric regression are core GAM tools [10]. |
| Generalized additive model | `g(E[y|x])=alpha+sum_k f_k(x_k)`. | Nonlinear but inspectable one-factor effects. | Additivity misses interactions unless explicitly included. | GAMs use additive regression and smoothing rather than an unrestricted surface [4]. |
| Logistic GAM gate | `logit P(win|entry,x)=alpha+sum_k f_k(x_k)`. | Probability that an existing entry finishes net profitable. | Needs calibration and enough positive and negative trades. | pyGAM supports generalized additive models with configurable links and spline terms [63]. |
| Robust or quantile regression | Estimate a conditional median or quantile instead of a mean. | Heavy tails, asymmetric downside, and expected shortfall gates. | Quantile estimates become noisy in sparse tails. | Crypto returns exhibit state-dependent risk and return magnitudes [6]. |
| VAR | `z_t=c+A_1 z_(t-1)+...+A_p z_(t-p)+u_t`. | Joint short-run dynamics among stationary CRV, BTC, ETH, funding, and OI series. | Parameters grow rapidly with variables and lags. | Granger's framework analyzes predictive ordering in multivariate time series [7]. |
| VECM | `Delta z_t=Pi z_(t-1)+sum Gamma_i Delta z_(t-i)+u_t`. | Nonstationary levels with a defensible cointegrating relation. | Invalid if the level series are not integrated and cointegrated. | Engle and Granger formalize cointegration and error correction [11]. |
| Static state-space model | `y_t=Z alpha_t+epsilon_t`; `alpha_t=T alpha_(t-1)+eta_t`. | Separates a noisy observation from a latent fair value. | State specification and noise covariance determine results. | State-space estimation treats latent quantities sequentially rather than as fixed coefficients [69]. |
| Dynamic-beta Kalman model | `r_CRV,t=beta_t r_BTC,t+gamma_t r_ETH,t+epsilon_t`; `beta_t=beta_(t-1)+eta_t`. | Smoothly drifting market beta and real-time residuals. | Overreacts if state noise is too large and freezes if too small. | Financial relationships adapt, making fixed coefficients fragile [19]. |
| Markov-switching regression | `r_t=alpha_(s_t)+beta_(s_t)'x_t+epsilon_(s_t)`. | Abrupt bull, bear, and choppy changes. | State labels can swap; rare states overfit. | Hamilton models autoregressive parameters as outcomes of a discrete-state Markov process [13]. |
| Hidden Markov model | `P(s_t|s_(t-1))=Q`; state-specific emission density. | Probabilistic latent regimes and regime-dependent gates. | Gaussian emissions can understate crypto tails. | A crypto study found a **4-state [M]** non-homogeneous HMM best among its competitors for one-step forecasts [6]. |
| Random forest | Average many decorrelated decision trees. | Thresholds, nonlinearities, and interaction discovery. | Poor extrapolation, unstable importance, and temporal leakage. | ML is useful for high-dimensional prediction but needs regularization and honest validation [19]. |
| Gradient boosting | `F_M(x)=F_(M-1)(x)+eta h_M(x)`. | Shallow interaction model and challenger for factor selection. | Fits transient splits; gain importance is biased toward flexible variables. | XGBoost provides validation monitoring and early-stopping facilities [30]. |
| Neural network or LSTM | Repeated nonlinear layers, possibly recurrent hidden state. | Very large, stable, high-frequency panels or order-book sequences. | High variance, weak interpretability, and large effective sample needs. | In broad asset pricing, trees and neural nets achieved positive but small out-of-sample R-squared values of **1.08%-1.80% [M]** per month [70]. |

### Case study: what an institutional research process implies for CRV

AQR researchers describe return prediction as a small-data problem: the binding resource is the number of independent return observations, not merely the number of predictor columns [19]. They also argue that competition pushes simple predictability toward zero and that markets change as participants trade on known signals [19]. That is directly relevant to an hourly CRV model: thousands of candles are not thousands of independent regimes, and adding hundreds of polynomial terms does not create information.

The institutional lesson is therefore a model ladder, not a single fashionable algorithm. Fit the historical-mean and linear-ridge models first, then GAM and dynamic-beta challengers, and finally shallow boosting. Promote complexity only when it improves locked, cost-adjusted, regime-spanning results. The AQR survey itself explicitly presents a research framework rather than a specific investment product [5], so it supports the process, not a claim that any institution trades CRV this way.

**Decision-ready insight:** for this trader, the best first functional form is a regularized model of next-hour CRV residual return or trade payoff. Splines, dynamic beta, and regimes should be incremental extensions; unrestricted high-degree polynomials and deep networks should not be the starting point.

## Runge-Kutta Is Not Regression: Put Each Numerical Tool in Its Lane

A numerical algorithm and a statistical model answer different questions. A model states what generated observations and which unknown parameters must be estimated. A numerical method computes an approximate solution once that model and objective already exist.

| Tool or concept | What it actually computes | Does it discover `CRV=f(factors)`? | Correct CRV use | Evidence |
|---|---|---|---|---|
| Runge-Kutta | Advances a known ODE `dy/dt=F(t,y,theta)` through time. | No. It assumes `F` rather than learning it from candles. | Simulate a previously estimated continuous-time latent-price, liquidity, or volatility system. | SciPy's RK45 is an explicit Runge-Kutta ODE solver of embedded orders **5 and 4 [M]** [25]. |
| Adaptive RK step size | Compares approximations to control local integration error. | No. Smaller numerical error does not imply better statistical specification. | Check whether a continuous-time model's simulation is numerically stable. | RK45 controls integration through an error-estimating embedded pair [25]. |
| Newton root finding | Iterates `theta_new=theta-H(theta)^(-1)g(theta)` toward a root. | No. It needs a defined equation or score. | Solve estimating equations or a nonlinear equilibrium after specification. | Newton's method uses curvature or a Hessian to take a more direct optimization route [21]. |
| Newton optimization | Applies the same local quadratic logic to a likelihood or loss. | Indirectly: it can estimate model parameters, but it is not the model. | Maximize an HMM likelihood, fit logistic regression, or tune a nonlinear least-squares model. | Likelihood-based models rely on numerical optimization after their probability model is defined [4]. |
| Taylor series | Approximates `f(x+dx)` locally using derivatives at `x`. | No. It is a local representation, not evidence that price follows a global polynomial. | Delta-method uncertainty, local sensitivity, or deriving Newton updates. | Newton's quadratic local approximation uses first and second derivatives [21]. |
| High-degree global polynomial | Estimates powers of observed factors over the whole domain. | It is a regression form, but usually a poor one. | Use only low-order, theory-chosen terms as challengers. | Multiple factor searches require stronger significance control than ordinary single-test thresholds [68]. |
| Spline basis | Joins low-order local polynomials with continuity constraints. | Yes, through regression on basis functions. | Model smooth nonlinear effects without explosive global behavior. | GAM references describe nonparametric regression and smoothing as data-analysis tools [10]. |
| Penalized GAM | Fits smooth functions while penalizing wiggliness. | Yes. It estimates a controlled nonlinear relationship. | Funding saturation, volatility thresholds, and nonlinear residual reversion. | pyGAM exposes spline count, spline order, penalties, tolerance, and constraints [63]. |
| Kalman filter | Recursively updates a latent-state distribution after each observation. | Yes, if the factor relation is written as a state-space model. | Online BTC/ETH beta, latent fair value, and standardized innovation. | The method is suited to sequential latent-state estimation rather than an ODE solution [69]. |
| Expectation-maximization | Alternates expected latent-state assignments and parameter updates. | Yes, for latent-variable models such as HMMs. | Estimate transition probabilities and state-dependent means, betas, and variances. | A Gaussian HMM application used expectation-maximization for regime estimation [18]. |
| Gradient descent | Updates parameters opposite the loss gradient. | It estimates a specified model; it does not validate the form. | Fit boosted or neural models with training-only early stopping. | Financial ML combines flexible functions with regularization and cross-validation [19]. |
| Numerical differentiation | Approximates derivatives of a loss or likelihood. | No. It supports estimation and diagnostics. | HMM standard errors or sensitivity analysis when analytic derivatives are unavailable. | Curvature-based optimization depends on gradient and Hessian information [21]. |
| Bootstrap or simulation | Repeats estimation under resampled or simulated paths. | It quantifies uncertainty conditional on the procedure. | Reality Check, confidence bands, cost stress, and regime stability. | White's Reality Check addresses the chance that the best result arose from reused data [23]. |

### Case study: the tempting but wrong ODE route

Suppose the user writes `dP_CRV/dt = a P_BTC + b TVL - c funding` and integrates it with Runge-Kutta. The solver may trace that equation to high numerical precision, but the equation's coefficients, state variables, noise process, and causal direction remain unverified. Numerical precision can therefore disguise specification error.

The correct workflow reverses the order. Define a predictive target, estimate a regression, GAM, state-space model, or HMM, validate it out of sample, and only then use Runge-Kutta if a continuous-time structural model genuinely needs simulation. Newton's method may optimize the likelihood, and Taylor expansions may explain local sensitivity, but neither supplies empirical validity.

**Decision-ready insight:** replace the search for an exotic numerical solver with the search for a stable target, causal timestamp alignment, regularization strength, smoothness penalty, and state-transition specification.

## Find Who Leads CRV: Distributed Lags, VAR/VECM, and Causality

Lead-lag analysis should ask a precise forecast question: does information available for factor `x` by the CRV decision time improve prediction of `r_CRV,t+1` beyond CRV's own history and the other controls?

| Test or design item | Mathematical implementation | What it establishes | Main safeguard | Evidence |
|---|---|---|---|---|
| Availability timestamp | Store `event_time`, `publication_time`, and `ingestion_time`. | Whether a value was knowable before entry. | Lag revised macro and end-of-period TVL to first public availability. | FRED offers bulk histories and series-level incremental data, but the observation value alone is not a live-time guarantee [2]. |
| Stationarity screen | Apply ADF/KPSS-style tests to levels and returns; inspect breaks. | Whether a level VAR is statistically defensible. | Prefer log differences unless cointegration is established. | Cointegration/error-correction methods were developed for nonstationary systems [11]. |
| Cross-correlation scan | Compute `corr(r_CRV,t, x_(t-j))` for candidate lags `j`. | A descriptive lag profile. | Prewhiten and correct for testing many lags. | Granger's original framework uses temporal predictive ordering, not contemporaneous correlation alone [7]. |
| Prewhitening | Remove each series' own autocorrelation before cross-correlation. | Reduces peaks caused by shared persistence. | Fit prewhitening filters only on training data. | Time-series forecasting must avoid using future observations in model construction [58]. |
| Distributed-lag ridge | Include each factor at several past lags with L2 shrinkage. | Which lag block improves forecast jointly. | Select lag grid and penalty inside each training fold. | Ridge stabilizes correlated regressors through an L2 penalty [65]. |
| Almon-style lag | Constrain lag coefficients to a smooth low-order curve. | A parsimonious response shape across delays. | Keep the degree low and validate the restriction. | Smooth restrictions reduce effective model flexibility, consistent with finance's small independent sample [19]. |
| ARDL | Regress CRV on its own lags and current/past stationary factors. | Short-run response conditional on CRV persistence. | Use only values observable by the prediction cutoff. | Rolling-origin evaluation uses only prior observations for each forecast [58]. |
| Pairwise Granger test | Compare restricted CRV autoregression with one that adds lagged `x`. | Incremental predictive content under the model. | It does not prove structural causality. | Granger's Econometrica paper introduced econometric tests of predictive causal relations [7]. |
| Conditional Granger test | Add BTC, ETH, volatility, and liquidity controls before testing `x`. | Whether `x` adds beyond common market information. | Avoid attributing a common driver to the tested factor. | Crypto HMM evidence finds several predictors operate jointly and differently by state [6]. |
| VAR | Estimate all stationary variables as jointly endogenous. | Multivariate lag propagation and forecast interaction. | Limit dimension or use regularized VAR. | The original causality framework is explicitly econometric and multivariate [7]. |
| Lag-order selection | Compare training-only information criteria, then out-of-sample loss. | A candidate dynamic horizon. | Do not choose lag length on the final holdout. | Data reuse for model selection creates chance discoveries [23]. |
| Cointegration test | Test whether a linear combination of integrated price levels is stationary. | Whether a long-run level relation may exist. | Structural breaks can invalidate a full-sample vector. | Engle and Granger's paper is specifically about cointegration representation, estimation, and testing [11]. |
| VECM adjustment | Estimate the coefficient on lagged equilibrium error. | Speed and direction of return toward a long-run relation. | Require economically sensible sign and rolling stability. | Error correction is the appropriate framework only for cointegrated variables [11]. |
| Impulse response | Shock one VAR innovation and propagate expected responses. | Model-implied timing, sign, and persistence. | Orthogonalization order changes interpretation. | A model-implied response is not automatically a causal market intervention [7]. |
| Rolling lead score | Refit each candidate lag over expanding or rolling windows. | Stability of the selected lead through time. | Report the full distribution, not only the best window. | Financial markets adapt as participants act on information [19]. |
| Mixed-frequency design | Carry daily or weekly data forward only after release; add age variables. | Prevents slow factors from masquerading as hourly updates. | Do not interpolate future endpoints backward. | Alternative.me describes its sentiment measure as updated daily [49]. |

### Exact lead-lag protocol

For each factor, create lagged changes at `{1, 2, 4, 8, 24}h [P]`, plus an `age_since_update` feature. In each expanding training window, fit the CRV-only autoregression and a ridge-ARDL challenger. Record the change in one-step-ahead log-loss, MAE, and net gate PnL when the factor's entire lag block is added. Test the lag block jointly rather than celebrating the largest single t-statistic.

Next, run conditional Granger tests inside the training window and retain only factors whose incremental benefit has the same sign in most walk-forward folds. If CRV and a driver appear cointegrated in levels, test the relation on training data and verify that the error-correction coefficient has a stable, economically sensible sign out of sample. Otherwise remain in returns.

### Case study: BTC appears to lead CRV

A peak at `corr(r_CRV,t, r_BTC,t-1)` could mean BTC genuinely incorporates market news first. It could also arise from CRV's thinner liquidity, exchange timestamp mismatch, autocorrelation, or a shared ETH move. The conditional ridge-ARDL asks whether lagged BTC improves the forecast after CRV history, ETH, volatility, and spread controls; the rolling analysis asks whether the result survives multiple regimes.

If the best lag repeatedly changes from one window to another, the actionable conclusion is not "BTC leads by exactly one hour." It is that the relationship is unstable and should enter through a dynamic-beta or regime model. Granger predictability is useful for feature selection, not proof that buying BTC causes CRV to move.

**Decision-ready insight:** rank leads by repeated, cost-adjusted, out-of-sample incremental value, not by the largest full-sample cross-correlation.

## One Correlation Cannot Span Bull, Bear, and Chop

A regime model replaces a fixed conditional mean with a mixture:

`E[r_(t+1)|x_t] = sum_s P(s_(t+1)=s|I_t) (alpha_s + beta_s'x_t)`.

The probabilities must be filtered using information through time `t`. Smoothed states, which use later observations, are valid for historical description but leak future information when used as trading features.

| Regime method or decision | Form | Strength | Failure mode and control | Evidence |
|---|---|---|---|---|
| Observable trend regime | Define regime from lagged BTC trend and realized volatility. | Transparent and cheap. | Threshold mining; fix thresholds in training only. | Regime-conditioned investment models are a documented use of HMM-style state allocation [18]. |
| Volatility bucket | Low, medium, high based on rolling volatility percentile. | Directly relevant to mean reversion and stops. | Percentiles must use past data only. | Crypto states differ materially in risk and return magnitudes [6]. |
| HMM state | Latent discrete state with transition matrix `Q`. | Soft probabilities and persistence. | State labels have no intrinsic order. | HMMs infer hidden market states from observed returns and volatility [18]. |
| Gaussian emission | `r_t|s_t ~ N(mu_s,sigma_s^2)`. | Simple and stable baseline. | Crypto tails violate normality; compare Student-t or robust emissions. | Crypto regime studies distinguish states partly through volatility and kurtosis [6]. |
| State-specific beta | `beta_BTC,s`, `beta_ETH,s`, and state-specific intercept. | Direct test of the user's regime-dependent correlation thesis. | Too many coefficients for rare states. | Hidden-state crypto models find both linear and nonlinear predictor effects vary by state [6]. |
| Markov-switching ARX | State-specific intercept, beta, AR term, and variance. | Combines persistence with abrupt switches. | Local maxima; use multiple training-only starts. | Hamilton views autoregressive parameters as generated by a discrete-state Markov process [13]. |
| Non-homogeneous HMM | Transition probabilities depend on observable variables. | Funding, volatility, or liquidity can alter switch risk. | Easily overparameterized. | A **4-state [M]** NHHM was the strongest one-step model in a BTC, ETH, and XRP comparison [6]. |
| Duration model | Transition hazard depends on time already spent in state. | Avoids unrealistic memoryless duration. | More parameters and weaker identification. | Reported crypto states display distinct persistence as well as risk-return profiles [6]. |
| Kalman beta | Continuous random walk in factor exposure. | Best for gradual beta drift. | Cannot represent a truly abrupt crash switch without large state noise. | Adaptive financial relationships undermine fixed coefficients [19]. |
| HMM plus Kalman | HMM controls discrete volatility; Kalman tracks beta within state. | Flexible and economically interpretable. | High complexity; must beat each component separately. | Complex gains should be incremental and out of sample, not assumed [19]. |
| Filtered probability | `P(s_t|I_t)`. | Tradable real-time feature. | No future leakage if computed recursively. | Sequential regime use is consistent with one-step-ahead HMM forecasting [6]. |
| Smoothed probability | `P(s_t|I_T)` for `T>t`. | Better retrospective labels. | Direct future leakage in a backtest. | Time-series validation must not use future observations to construct a forecast [58]. |
| State-count selection | Compare simple state counts using training likelihood, BIC, stability, and OOS value. | Controls needless states. | Choosing by in-sample likelihood alone always favors flexibility. | One application used **3 states [M]** for bull, bear, and neutral regimes [18]. |

### Case study: the reported BTC correlation of 0.59

The user's **0.59 [M]** estimate is an unconditional average over the chosen sample. A fixed-beta model assumes the same exposure during deleveraging, calm consolidation, and broad risk-on rallies. Crypto HMM evidence instead identifies bull, bear, and calm states and finds predictor effects conditional on those states [6].

Fit a dynamic-beta model first and plot filtered `beta_BTC,t`, innovation variance, and residual z-score. Then fit a simple HMM using lagged BTC trend, CRV realized volatility, and market breadth. The key test is not whether the HMM draws attractive historical colored bands; it is whether filtered probabilities improve next-hour net expectancy and calibration on unseen folds.

**Decision-ready insight:** use the Kalman model for smooth exposure drift and add an HMM only if it detects abrupt states that improve a locked gate after costs.

## Trees Find Interactions, But They Also Find Leakage

Tree ensembles are well suited to rules such as "mean reversion works only when CRV is oversold, BTC is flat, funding is positive, and OI is falling." Their weakness is that they can discover hundreds of unstable variants of that sentence.

| ML item | Proper role | Honest implementation | Principal risk | Evidence |
|---|---|---|---|---|
| Random forest | Nonlinear challenger and interaction discovery. | Shallow trees, large leaves, blocked validation. | Averaging reduces variance but does not remove temporal leakage. | Flexible financial prediction still faces weak signal and adaptive competition [19]. |
| Extra trees | Stress whether exact split points matter. | Compare to random forest under identical folds. | Highly randomized thresholds can mask instability. | Model comparison must be out of sample rather than based on fit [19]. |
| XGBoost | Strong tabular challenger for lagged factors. | Small depth, low learning rate, early stopping inside training. | Sequential boosting follows residual noise. | XGBoost records best iteration and validation score when early stopping is used [30]. |
| LightGBM | Fast boosting for larger feature panels. | Constrain leaves and minimum observations per leaf. | Leaf-wise growth can overfit small data. | Finance model richness is limited primarily by independent time observations [19]. |
| HistGradientBoosting | Free scikit-learn alternative. | Use identical temporal folds and cost objective. | Convenience is not evidence of robustness. | Regularization and cross-validation are needed to constrain flexible searches [19]. |
| Squared-error loss | Forecast next-hour return magnitude. | Winsorize only with training thresholds and report MAE too. | Tail observations dominate fit. | Crypto regimes have distinct volatility and tail behavior [6]. |
| Logistic loss | Forecast profitable-versus-unprofitable base entries. | Calibrate probabilities on a later validation slice. | A high AUC may not imply positive net expectancy. | Economic evaluation should accompany statistical forecast scores [6]. |
| Quantile loss | Forecast downside or upside quantiles. | Evaluate pinball loss and conditional coverage. | Sparse tail observations produce unstable quantiles. | State-dependent risk magnitudes motivate distributional rather than mean-only forecasts [6]. |
| Split-gain importance | Fast diagnostic of what a tree used. | Treat as exploratory only. | Biased toward continuous and high-cardinality variables. | Leakage can create spurious feature relationships and irreproducible superiority [24]. |
| Permutation importance | Measures OOS loss after shuffling a feature. | Shuffle in blocks to preserve autocorrelation. | Correlated BTC and ETH substitute for each other. | Factor interpretation must account for correlated predictors and time structure [19]. |
| SHAP values | Local decomposition of a fitted tree prediction. | Compute on unseen folds and summarize stability. | Explains the model, not market causality. | Financial ML is a prediction framework, not automatic structural identification [5]. |
| Neural MLP | Approximate broad nonlinear functions. | Strong weight decay, early stopping, repeated temporal folds. | Excess capacity relative to independent regimes. | Return prediction benefits are expected to be evolutionary, not revolutionary [19]. |
| LSTM or transformer | Learn sequence state from long lag histories. | Use only after tabular lag models establish incremental sequence value. | Expensive hyperparameter search and hidden leakage through sequence construction. | High-capacity methods face a low signal-to-noise ratio in returns [19]. |
| Probability calibration | Convert raw scores into usable gate probabilities. | Fit isotonic or logistic calibration on a separate validation slice. | Calibrating on the test set invalidates coverage. | A gate needs reliable conditional probabilities, not merely ranking [6]. |
| Champion-challenger rule | Promote ML only if it beats ridge/GAM on net PnL, calibration, and stability. | Lock folds and costs before training challengers. | Retrying models until one wins is multiple testing. | Data snooping can make the best of many methods look successful by chance [23]. |

### Case study: a profitable-looking hourly BTC learner

A recent hourly BTC study explicitly evaluates ML trading with walk-forward forecasting and transaction costs rather than relying on random train/test splits [12]. Its framing is the correct one: forecast accuracy must survive realistic execution. The broader lesson is stronger than any single reported result because a CRV strategy has different liquidity, spread, and beta dynamics.

For CRV, boosted trees should therefore be used after the clean factor table and fold structure are frozen. Compare shallow XGBoost against ridge and GAM with the same labels, timestamps, folds, fees, spread, and slippage. If its importance ranking changes drastically across folds, use that as evidence against deployment, not as an invitation to tune harder.

Published anomalies also decay after discovery: McLean and Pontiff report that the average predictor's long-short return shrank **58% [M]** after publication [71]. This is not a crypto-specific constant, but it is a strong warning that apparent edge is endogenous to adoption.

**Decision-ready insight:** use boosting as a nonlinear auditor and challenger. Do not let it choose its own data cleaning, split scheme, lag search, and gate threshold.

## A 153-Trade Backtest Needs Purging and Multiplicity Control

Validation is part of the model. The real hypothesis is not "does this model fit?" but "does the complete research-and-selection procedure generate unseen, executable, net-positive decisions?"

| Validation item | Exact action | Why it matters for CRV | Pass criterion | Evidence |
|---|---|---|---|---|
| Immutable raw data | Preserve original exchange and API responses. | Prevents silent historical revision. | Rebuild features deterministically from raw timestamps. | Availability, not merely observation date, controls whether a forecast is tradable [2]. |
| Point-in-time join | Join each feature using the last value published by entry time. | TVL, macro, and sentiment are slower than candles. | No future endpoint or revision can enter a row. | Daily sentiment is not an hourly contemporaneous measurement [49]. |
| Expanding walk-forward | Train on past, validate on the next block, then roll forward. | Mimics deployment and structural change. | Report every fold, not an average alone. | Rolling-origin CV uses only observations prior to each test point [58]. |
| Rolling-window variant | Restrict training to recent history. | May adapt faster to token and market changes. | Compare window lengths only inside nested training. | Markets change as participants and opportunities adapt [19]. |
| Nested tuning | Tune lags, penalties, states, and thresholds in an inner temporal split. | Prevents the outer test from choosing complexity. | Outer folds are touched once per frozen pipeline. | Cross-validation and regularization are distinct defenses against overfit [19]. |
| Purging | Remove training rows whose label horizon overlaps a test interval. | A **1h [M]** payoff label can share future price information with adjacent samples. | No training label uses a price inside the test label window. | Purged validation is designed to eliminate overlapping-label contamination [72]. |
| Embargo | Leave a buffer around each test block. | Reduces leakage from nearby autocorrelated events and rolling features. | Embargo is at least the maximum information overlap, then stress-tested. | Temporal dependence makes ordinary random folds inappropriate [57]. |
| CPCV | Evaluate multiple purged path combinations. | Produces a distribution of backtest paths rather than one lucky chronology. | Low PBO and stable path-wise outcomes. | Controlled experiments find CPCV more resistant to overfitting than conventional alternatives [20]. |
| Locked final holdout | Reserve the last untouched chronological block. | Separates model development from final evidence. | Use once after all design choices are frozen. | Reusing the same data for inference and selection can manufacture chance results [23]. |
| White's Reality Check | Bootstrap the best performance relative to a benchmark across tried specifications. | Corrects for searching many factors, lags, and gates. | Report the adjusted significance, including every serious trial. | White defines data snooping as repeated data use for inference or model selection [23]. |
| Deflated Sharpe Ratio | Compare observed Sharpe with the expected maximum under multiple trials, skew, and kurtosis. | Hourly crypto returns are non-normal and researchers try many variants. | Positive evidence only after trial-count and non-normality adjustment. | DSR was created to correct selection bias, backtest overfitting, and non-normality [61]. |
| Probability of Backtest Overfitting | Use CSCV-style train/test rankings to estimate how often the in-sample winner underperforms out of sample. | Directly measures specification-search risk. | Report PBO beside Sharpe and win rate. | The PBO framework was proposed specifically for investment simulations [29]. |
| Trial ledger | Record every feature set, lag set, model, seed, threshold, and cost assumption. | "Forgotten" failed trials otherwise make DSR and Reality Check optimistic. | Immutable experiment IDs and a complete candidate count. | Analysts can backtest extremely many alternatives, creating selection bias [61]. |
| Wilson interval | Treat wins as a proportion only as a first approximation. | A point win rate hides material uncertainty. | Publish interval and exact win/loss counts. | Wilson intervals are recommended for proportion uncertainty [14]. |
| Current uncertainty | With rounded `p=0.71` and `n=153`, Wilson interval is about **63.4%-77.6% [E]**. | The true independent-trade win rate could be materially lower than **71% [M]**. | Recompute from the exact integer wins, not the rounded percentage. | Proportion inference requires an interval rather than a point estimate [14]. |
| Independence adjustment | Cluster by day, episode, or volatility regime; use block bootstrap or HAC inference. | Several entries during one selloff are not independent experiments. | Effective sample and uncertainty reflect serial dependence. | Ignoring serial correlation can distort annualized Sharpe by more than **65% [M]** in some hedge-fund examples [67]. |
| Sample-size design | For independent Bernoulli outcomes near **71% [M]**, about **317 [E]** trades target **+/-5 percentage points [P]** at approximately **95% [E]** confidence. | **153 [M]** is less than half that design target and cannot support many regime/model splits. | Treat **317 [E]** as arithmetic guidance, not a universal trading minimum. | Wilson-style binomial uncertainty is only a starting point [14]. |
| Regime coverage | Report results separately in bull, bear, choppy, high-volatility, and low-liquidity periods. | Aggregate success can be dominated by one favorable state. | No essential regime relies on a tiny number of independent episodes. | HMM evidence identifies distinct bear, bull, and calm crypto states [6]. |
| Cost stress | Recalculate spread, fee, slippage, and missed-fill assumptions above baseline. | A small **$40 [M]** order has little market impact but still crosses spreads and pays fees. | Gate remains positive under adverse but plausible costs. | Implicit costs can substantially erode expected factor-strategy excess returns [73]. |
| Multi-metric scorecard | Report MAE, log-loss or Brier score, calibration, coverage, turnover, net expectancy, Sharpe, drawdown, and tail loss. | Accuracy alone ignores payoff asymmetry and abstention. | No deployment based on a single optimized metric. | Economic and statistical forecast evaluation answer different questions [6]. |

### Why 153 trades are not enough for the claimed purpose

Under an independent binomial model, the reported **71% [M]** is already inconsistent with a fair-coin win rate at ordinary thresholds. The weakness is not that **153 [M]** contains no information. It is that the intended research program adds many factors, lag grids, nonlinear forms, regime definitions, and gate thresholds, while the trades are likely clustered. Splitting **153 [M]** across several regimes and outer folds leaves very few independent outcomes per decision.

There is no honest universal answer such as "backtest for exactly one year." Minimum history depends on trade frequency, dependence, regime diversity, edge size, payoff distribution, and the number of tried specifications. A defensible release criterion is event based: meet a predeclared confidence target, cover multiple distinct market states, survive a locked holdout, and show positive net expectancy under stressed costs. As a planning value, **317 [E]** independent trades targets only **+/-5 percentage points [P]** around the current rounded win rate; a complex gate may need materially more.

### Case study: how a 71% winner becomes a false discovery

Suppose the base strategy produced **153 [M]** trades. The researcher tries several factor subsets, many lag sets, several tree depths, multiple HMM state counts, and many probability thresholds, then reports only the best gate. Even if every individual run used a chronological split, the final choice has seen the validation set indirectly.

The remedy is procedural: freeze an experiment ledger, use nested temporal splits, apply purging and embargo, estimate PBO or a Reality Check across all serious variants, and touch the final holdout only once. This validates the research process rather than the prettiest backtest.

**Decision-ready insight:** keep the existing result as an exploratory baseline. Do not claim a robust improvement until the gate survives a locked, cost-adjusted, regime-spanning evaluation with multiplicity correction.

## The 40% Common-Variance Bound Is Not Forecast R-Squared

Variance explanation, forecastability, and trading win rate are different quantities. Let

`r_CRV,t = beta_t' f_t + u_t`,

so that, under the fitted decomposition,

`Var(r_CRV) = Var(beta'f) + Var(u) + 2 Cov(beta'f,u)`.

Only with an orthogonal fitted residual does the usual explained-versus-residual split add cleanly.

| Ceiling question | Correct answer | Trading implication | Evidence |
|---|---|---|---|
| What does **60% [M]** idiosyncratic mean? | The measured model left **60% [M]** of variance in its residual. | It is conditional on the sample, factors, lags, and estimator. | Crypto returns and volatility can contain common factor structure, but not all movement is common [17]. |
| What is the measured common share? | Approximately **40% [E]** if the decomposition is exhaustive and orthogonal. | That is descriptive in-sample variance allocation. | Financial return signal is generally small relative to noise [19]. |
| What does BTC correlation **0.59 [M]** imply? | In a same-sample, bivariate, contemporaneous linear model, `rho^2=34.81% [E]`. | It does not identify lagged or causal BTC predictability. | Predictive causality requires temporal models beyond correlation [7]. |
| Can ETH add the remaining variance? | Possibly, but much of ETH may overlap BTC's information. | Incremental OOS value matters, not standalone correlation. | Correlated predictors increase effective model complexity relative to independent observations [19]. |
| Can TVL and stablecoins explain idiosyncratic variance? | They can explain omitted systematic structure if changes are timely and genuinely predictive. | Slow updates are more plausible regime variables than every-hour directional signals. | DefiLlama provides protocol, stablecoin, fees, and related data categories [9]. |
| Can funding and OI help? | They may capture leverage, crowding, and liquidation risk not present in spot returns. | Test changes, surprises, and interactions rather than raw levels alone. | Binance exposes funding-rate history and open-interest statistics as distinct endpoints [31][32]. |
| Is raw price-level R-squared useful? | Usually not without cointegration because shared trends can produce a spurious high fit. | Prefer returns, stationary spreads, or error-correction residuals. | Cointegration/error correction is the formal framework for nonstationary level relations [11]. |
| Is in-sample explained variance a forecast ceiling? | No. Estimation error and regime change generally lower OOS R-squared, which may be negative. | Evaluate rolling OOS loss relative to a historical-mean forecast. | Financial relationships adapt and known predictability is competed away [19]. |
| Is **40% [E]** an absolute ceiling? | Only if the **60% [M]** residual is truly irreducible. If it contains omitted CRV-specific structure, some can migrate into the explained component. | Call it the current measured common-factor ceiling, not a law of nature. | Multi-state crypto models find additional financial and crypto-specific predictors can matter by regime [6]. |
| Does explained variance map to win rate? | No. Win rate also depends on entry selection, threshold, payoff asymmetry, and costs. | A low-R-squared model can still veto a small set of bad entries. | Statistical forecast scores and economic value must be evaluated separately [6]. |
| Can a gate improve **71% [M]**? | It may increase conditional precision by trading less, but the improvement is uncertain. | Plot precision or expectancy against coverage; never report win rate without trade count. | Model selection across thresholds creates a multiple-testing problem [23]. |
| What is the realistic target? | Small, stable, net improvement in conditional expectancy and drawdown, not a large universal forecast R-squared. | A gate that rejects damaging regimes can help without explaining most candles. | Institutional research expects ML improvements to be evolutionary rather than revolutionary [19]. |
| What remains unknowable? | Unscheduled news, exploits, liquidations, listing changes, and token-specific order flow can be irreducible at the decision time. | Position limits and stops remain necessary even with a strong factor model. | Crypto regimes contain abrupt changes and high-volatility states [6]. |

### Case study: two very different meanings of 40%

If the **60% [M]** figure came from an in-sample regression using only contemporaneous BTC, then the complementary **40% [E]** says little about one-hour-ahead forecasting. It may include same-hour CRV reaction that was not knowable at entry. The true forecastable share can be much lower.

If, instead, the decomposition came from strictly lagged, point-in-time factors on held-out data, **40% [E]** would be extraordinary for hourly returns and would deserve intensive leakage review. The distinction is why the report should publish three separate values: descriptive in-sample R-squared, rolling out-of-sample R-squared, and economic gate lift.

**Decision-ready insight:** plan for a modest gate improvement. Treat **40% [E]** as a decomposition of the current measurement, not a promised forecast ceiling or win-rate gain.

## Free-Data Build: Residual GAM Plus Kalman/HMM Gate

### Free factor matrix

| Factor block | Free source and raw field | Transformation available at decision time | Expected role | Caveat and evidence |
|---|---|---|---|---|
| CRV spot | Binance `CRVUSDT` klines: open, high, low, close, volume, open time. | Log return, range, volume surprise, residual z-score. | Target, base mean-reversion state, and liquidity control. | Binance klines are identified by opening time [74]. |
| BTC spot | Binance `BTCUSDT` klines. | Lagged returns, trend, realized volatility, jump flag. | Common crypto market factor and regime input. | A common factor structure exists in crypto returns and volatility [17]. |
| ETH spot | Binance `ETHUSDT` klines. | Lagged returns and BTC-orthogonal ETH residual. | Smart-contract and DeFi beta beyond BTC. | Correlated inputs require shrinkage because independent time observations remain scarce [19]. |
| CRV funding | Binance `GET /fapi/v1/fundingRate`. | Last known rate, change, percentile, time to next funding. | Positioning and carry stress. | The endpoint returns symbol, rate, funding time, and associated mark price [31]. |
| CRV OI | Binance present OI and `openInterestHist`. | Log change, OI-value change, price/OI divergence. | Leverage buildup and liquidation risk. | Historical OI supports several intraday periods and has a finite record limit [32]. |
| Mark/index basis | Binance premium-index or mark-price endpoint. | `(mark-index)/index`, change, percentile. | Futures crowding and dislocation. | Binance exposes mark price and latest funding information [43]. |
| Curve TVL | DefiLlama protocol history. | Last published log change, deviation from slow trend, age. | Protocol health and medium-speed regime. | DefiLlama exposes protocol and TVL data categories [9]. |
| Curve fees/revenue | DefiLlama fees and revenue histories. | Lagged change, standardized surprise, age. | Usage and value-accrual proxy. | Fees and revenue are explicit DefiLlama API categories [9]. |
| Stablecoin supply | DefiLlama stablecoin history. | Total and chain-level change, crvUSD share, peg stress. | Liquidity regime rather than immediate hourly direction. | DefiLlama tracks stablecoin supply and chain distributions [75]. |
| crvUSD measures | DefiLlama stablecoin data plus protocol data when available. | Supply change, peg deviation, relative growth. | CRV-specific omitted factor candidate. | Stablecoin data must be timestamped to its public update, not interpolated backward [9]. |
| Macro rates | FRED series observations. | Last released change, surprise if release calendar is available, age. | Slow risk-liquidity regime. | FRED APIs provide complete histories and incremental series data [2]. |
| Dollar or broad risk proxy | FRED or another point-in-time free source. | Lagged daily change carried forward after close or release. | Macro control. | Slow macro observations should not be treated as hourly contemporaneous updates [2]. |
| Fear and Greed | Alternative.me `/fng/`. | Last published value, daily change, age. | Sentiment regime. | The source describes one daily sentiment number and exposes a free API [49][48]. |
| Calendar | Local deterministic features. | UTC hour, weekday, funding-window distance, weekend flag. | Seasonality and liquidity. | Deterministic features still require OOS testing because searching many calendars is data snooping [23]. |
| Data age | Derived from every source's publication timestamp. | Hours since last genuine update. | Lets the model discount stale slow factors. | Point-in-time construction is necessary for valid rolling forecasts [58]. |

### Exact build sequence

| Build step | Exact action | Default starting choice | Promotion or rejection rule | Evidence |
|---|---|---|---|---|
| Define decision | Fix entry timestamp, side, fill convention, **1h [M]** exit, and net-cost formula. | Preserve the current base signal unchanged. | No model work until labels reproduce the original **153 [M]** trades. | Execution costs can materially erode expected excess returns [73]. |
| Reproduce baseline | Recalculate exact wins, losses, average win, average loss, net expectancy, and drawdown. | Use integer outcomes, not only rounded **71% [M]**. | Stop if the baseline cannot be deterministically reproduced. | A win-rate point estimate requires uncertainty and payoff context [14]. |
| Download candles | Pull CRV, BTC, and ETH klines to a common UTC grid. | Use closed candles only. | Reject any row with ambiguous close availability. | Binance defines klines by open time and returns OHLCV fields [16]. |
| Download derivatives | Collect CRV funding, mark/index, and OI; archive forward because free history may be limited. | Begin permanent snapshots immediately. | Mark missing history explicitly; never fill it with future values. | Binance separates current OI, historical OI, and funding histories [26][31][32]. |
| Download fundamentals | Pull Curve TVL, fees, revenue, stablecoin supply, and crvUSD data. | Carry forward only after observed publication. | Add `age_since_update` for every slow factor. | DefiLlama documents protocol, stablecoin, fees, and related endpoints [9]. |
| Download slow controls | Pull FRED macro and daily Fear and Greed. | Use last vintage available at the decision time when possible. | Drop a slow factor if point-in-time availability cannot be reconstructed. | FRED and Alternative.me differ materially in update frequency [2][49]. |
| Engineer stationary features | Use log returns, log changes, rolling z-scores, percentiles, and interactions. | Fit scalers and clipping thresholds in training only. | Reject raw trending levels unless a cointegration test justifies them. | Cointegration/error correction is required for defensible nonstationary level relations [11]. |
| Create market residual | Fit training-only ridge on lagged BTC and ETH; compute CRV innovation. | Residual z-score becomes the main mean-reversion state. | Residual must remain approximately stationary in outer folds. | Ridge regularization stabilizes correlated factor estimates [65]. |
| Freeze candidate lags | Use `{1, 2, 4, 8, 24}h [P]` initially for fast variables; use update-based lags for slow data. | One predeclared grid. | Change only through nested CV and log it as a new trial. | Searching many lags raises the data-snooping burden [68][23]. |
| Fit benchmark A | Ridge distributed-lag regression for next-hour residual return. | Continuous target plus net-payoff diagnostic. | Must beat historical mean in most outer folds. | Finance model complexity must be earned from independent observations [19]. |
| Fit benchmark B | Logistic ridge meta-label on base entries. | Predict `P(net_profit>0|entry,x)`. | Require calibration and positive net expectancy by probability bucket. | Statistical and economic forecast value should both be examined [6]. |
| Fit challenger GAM | Smooth residual z-score, volatility, funding, OI change, and regime probabilities. | Low effective degrees of freedom and only a few theory-driven interactions. | Promote only if smooth shapes and gains are fold-stable. | GAMs provide controlled nonparametric smoothing [10][63]. |
| Fit dynamic beta | Kalman model for BTC and ETH exposure; use filtered innovation and uncertainty. | Random-walk coefficients with training-estimated noise. | Promote if innovations improve gate calibration and crash behavior. | Fixed financial relationships are vulnerable to adaptation and regime change [19]. |
| Fit HMM challenger | Use lagged returns and volatility to estimate simple filtered regime probabilities. | Start with **2 [P]** states; allow **3 [P]** only if stable and OOS useful. | Reject decorative regimes that do not improve net outcomes. | Crypto evidence supports state-dependent bull, bear, and calm dynamics [6]. |
| Fit tree auditor | Shallow XGBoost on the frozen feature table. | Strong regularization and training-only early stopping. | Keep only if it beats ridge/GAM after DSR or Reality Check adjustment. | XGBoost supports explicit validation monitoring and best-iteration tracking [30]. |
| Build outer folds | Expanding or rolling walk-forward with purge and embargo. | Test blocks long enough to contain multiple trades. | Publish every fold and regime, including failures. | Rolling-origin forecasts exclude future observations [58]. |
| Reserve holdout | Lock the most recent untouched chronological block before feature selection. | Size chosen before model search, such as **20% [P]** of usable history. | Open only after the pipeline and gate rule are frozen. | Repeated data use creates chance selection [23]. |
| Tune gate threshold | Calculate expected net payoff by predicted-probability bucket. | Trade only when expected payoff exceeds costs plus a safety margin. | Threshold belongs to nested training, not the holdout. | Threshold search is another model trial and must enter multiplicity control [61]. |
| Choose gate action | `allow`, `reduce`, or `veto`; never reverse the base trade initially. | Preserve **$40 [M]** maximum and compare smaller sizes. | Reject if lift comes solely from very low coverage. | Economic value depends on both conditional precision and participation [6]. |
| Monitor live drift | Track feature ranges, calibration, beta, state probabilities, coverage, and net PnL. | Shadow mode before capital changes. | Retrain only on a predeclared schedule or drift rule. | Financial data-generating processes change as markets adapt [19]. |
| Keep a kill switch | Disable the gate on missing/stale data, extreme extrapolation, or failed calibration. | Fall back to the independently validated base strategy or no trade. | No silent imputation during live outages. | Model explanation does not remove irreducible crypto-event risk [6]. |

### Gate pseudocode

```text
at the close of hour t:
    build x_t from values published no later than t
    compute filtered BTC/ETH beta and CRV innovation z_t
    compute filtered regime probabilities q_t

    if base_mean_reversion_signal_t is false:
        do nothing
    else:
        p_win = calibrated_gate(x_t, z_t, q_t)
        ev_net = p_win * avg_win_train - (1 - p_win) * avg_loss_train - costs_t

        if data_stale or out_of_distribution:
            veto
        elif ev_net <= safety_margin:
            veto
        elif regime_risk is high:
            reduce size
        else:
            allow original trade, capped at $40 [M]
```

The averages, calibration map, safety margin, and regime rule must come from the current training window. The code must not recompute them using the live trade's eventual outcome.

### Verdict: the three models most likely to help

| Rank | Model | Why it fits this exact trader | Free implementation | Deployment verdict |
|---|---|---|---|---|
| Best | Dynamic BTC/ETH beta plus residual mean reversion | It directly addresses the instability hidden by the **0.59 [M]** average correlation, uses all hourly observations, and produces an interpretable innovation and uncertainty. | `statsmodels` state-space/Kalman components; linear algebra in `numpy` and `scipy`. | **Build first.** Gate when the CRV innovation is extreme but market beta and innovation variance are not destabilizing [19]. |
| Second | Ridge distributed-lag logistic meta-model | It handles correlated lag blocks, remains auditable, and is appropriate when only **153 [M]** base trades exist. | `sklearn.linear_model.Ridge`, `LogisticRegression`, and time-series split utilities. | **Primary gate.** Predict the base entry's net success, calibrate temporally, and require positive expected net payoff [65]. |
| Third | Low-degree GAM with filtered regime probabilities | It captures smooth funding, OI, volatility, and residual thresholds without the instability of a high-degree polynomial or deep network. | `pyGAM`, or scikit-learn spline basis plus ridge/logistic regression. | **Nonlinear challenger.** Promote only if partial effects and cost-adjusted lift are stable across outer folds [10][63]. |

XGBoost is the next challenger, not one of the first three deployment models. Its best role is to reveal interactions the GAM omitted; those interactions should then be simplified and retested. A standalone HMM is likewise more useful as a regime-probability feature than as a direct long/short oracle.

**Decision-ready insight:** the immediate build is not a giant `CRV_price=f(all data)` neural network. It is a point-in-time factor table, a dynamic market-residual estimate, and a small calibrated meta-model that sometimes says "do not take this otherwise valid mean-reversion trade."

## Synthesis

| Approach | Mechanism | Scope and horizon | Evidence base | Main trade-off | CRV decision |
|---|---|---|---|---|---|
| Linear ridge | Shrinks correlated factor and lag coefficients toward zero. | Short-run return and trade-payoff prediction. | Strong statistical baseline and aligned with finance's small independent sample [19]. | Misses nonlinear thresholds. | Mandatory champion baseline. |
| Spline/GAM | Estimates smooth nonlinear marginal effects. | Funding, OI, volatility, residual, and sentiment response curves. | Established nonparametric regression framework [10]. | Mostly additive unless interactions are specified. | Best nonlinear challenger. |
| Kalman state-space | Updates latent fair value and beta continuously. | Hourly drift in BTC/ETH exposure. | Directly addresses adaptive relationships [19]. | Sensitive to state-noise assumptions. | Best residual engine. |
| HMM/Markov switching | Mixes state-specific distributions using filtered transition probabilities. | Abrupt bull, bear, calm, or turbulent changes. | Crypto evidence supports state-dependent effects and regimes [6]. | State instability and future leakage through smoothing. | Use probabilities as gate features. |
| VAR/VECM | Models joint lags or error correction among several series. | Lead-lag analysis and, if valid, long-run equilibrium. | Canonical Granger and Engle-Granger frameworks [7][11]. | Parameter growth and fragile cointegration. | Research tool, not first live gate. |
| Gradient boosting | Sequentially fits nonlinear residual structure and interactions. | Frozen tabular factors and lag panels. | Powerful but exposed to data leakage and adaptive decay [24][19]. | Instability and multiplicity. | Auditor and challenger only. |
| Neural sequence model | Learns a high-capacity nonlinear state from histories. | Large, rich order-book or multi-asset sequences. | Broad asset-pricing evidence finds positive but small OOS gains [70]. | Data hunger and opacity. | Defer until simpler models establish residual sequence value. |
| Purged nested validation | Simulates repeated deployment while controlling overlap and selection. | Every model and gate threshold. | Reality Check, CPCV, DSR, and rolling-origin literature [23][72][61][58]. | Fewer apparent discoveries and wider uncertainty. | Non-negotiable release process. |

The central tension is between adaptation and estimation error. A fixed linear model is too rigid when CRV beta changes, but an HMM, boosted tree, or neural network can interpret noise as adaptation. Kalman beta and GAM smoothing occupy the productive middle: they permit controlled change while exposing their assumptions.

A second tension is between explanatory and trading models. Contemporaneous BTC or ETH may explain a meaningful share of CRV movement without forecasting the next hour. Conversely, a gate can add economic value by identifying a narrow set of unfavorable entries even when aggregate forecast R-squared is tiny. This is why return R-squared, calibrated trade probability, coverage, and net expectancy must be reported separately.

A third tension is between more data columns and more information. Stablecoin supply, TVL, fees, macro, and sentiment broaden the model, but most update more slowly than **1h [M]**. Their likely value is regime conditioning. Funding, OI, basis, and market returns are better candidates for immediate dynamics, while protocol fundamentals may alter the prior probability that mean reversion is safe.

The holistic conclusion is conservative but actionable: first estimate a changing BTC/ETH fair-value relation, then model whether the existing entry is profitable conditional on the innovation, derivatives positioning, liquidity, and filtered regime. Use GAM or shallow boosting only after the regularized gate is stable. Treat the **71% [M]**, **0.59 [M]**, and **60% [M]** values as hypotheses to reproduce point in time, not immutable properties of CRV.

## References

1. *Cryptocurrency factor momentum: Quantitative Finance: Vol 23 , No 12  - Get Access*. https://www.tandfonline.com/doi/full/10.1080/14697688.2023.2269999
2. *St. Louis Fed Web Services: FRED® API*. https://fred.stlouisfed.org/docs/api/fred
3. *The Bitcoin VIX and Its Variance Risk Premium | Portfolio Management Research*. https://www.pm-research.com/content/iijaltinv/23/4/84
4. * Generalized Additive Models on JSTOR *. https://www.jstor.org/stable/2245459
5. *Financial Machine Learning*. http://aqr.com/Insights/Research/Working-Paper/Financial-Machine-Learning
6. *Exploring the predictability of cryptocurrencies via Bayesian hidden Markov models - ScienceDirect*. http://sciencedirect.com/science/article/abs/pii/S0275531921001756
7. *econ.uiuc.edu*. http://www.econ.uiuc.edu/~econ508/Papers/granger69.pdf
8. *Factors Investing in Cryptocurrency - Alpha Architect*. https://alphaarchitect.com/factors-investing-in-cryptocurrency
9. *API Docs - DefiLlama*. http://api-docs.defillama.com/
10. *Generalized Additive Models - T.J. Hastie, R.J. Tibshirani - Google Books*. https://books.google.com/books/about/Generalized_Additive_Models.html?id=qa29r1Ze1coC
11. *Co-integration and error correction: representation, estimation, and testing*. https://scispace.com/pdf/co-integration-and-error-correction-representation-526ukpb882.pdf
12. *Machine Learning-Based Bitcoin Trading Under Transaction Costs: Evidence From Walk-Forward Forecasting*. http://arxiv.org/abs/2606.00060
13. *ssc.wisc.edu*. https://www.ssc.wisc.edu/~bhansen/718/Hamilton1989.pdf
14. *7.2.4.1. Confidence intervals*. https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm
15. *Cross-Sectional Alpha Factors in Crypto: 2+ Sharpe Ratio Without Overfitting*. https://blog.unravel.finance/p/cross-sectional-alpha-factors-in
16. *Klines | Binance Open Platform*. https://developers.binance.com/docs/alpha/market-data/rest-api/klines
17. *(PDF) Factor Structure in Cryptocurrency Return and Volatility*. https://www.researchgate.net/publication/352550633_Factor_Structure_in_Cryptocurrency_Return_and_Volatility
18. *Regime-Switching Factor Investing with Hidden Markov Models*. https://www.mdpi.com/1911-8074/13/12/311
19. *Aqr Alternative Thinking 2Q19 Can Machines Learn Finance*. http://aqr.com/-/media/AQR/Documents/Alternative-Thinking/AQR-Alternative-Thinking-2Q19-Can-Machines-Learn-Finance.pdf?sc_lang=en
20. *Backtest Overfitting in the Machine Learning Era: A Comparison of Out-of-Sample Testing Methods in a Synthetic Controlled Environment by Hamid R. Arian, Daniel Norouzi M., Luis A. Seco :: SSRN*. http://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4686376_code4361537.pdf?abstractid=4686376&mirid=1
21. *Newton's method in optimization - Wikipedia*. https://en.wikipedia.org/wiki/Newton%27s_method_in_optimization
22. *Binance API Documentation*. https://binance-docs.github.io/apidocs/delivery_testnet/en
23. *ssc.wisc.edu*. https://www.ssc.wisc.edu/~bhansen/718/White2000.pdf
24. *Leakage and the reproducibility crisis in machine-learning-based science - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S2666389923001599
25. *RK45 — SciPy v1.18.0 Manual*. https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.RK45.html
26. *Open Interest | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest
27. *Get Funding Info | Binance Open Platform*. http://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-Info
28. *The probability of backtest overfitting*. https://escholarship.org/uc/item/4w1110bb
29. *The Probability of Backtest Overfitting by David H. Bailey, Jonathan Borwein, Marcos Lopez de Prado, Qiji Jim Zhu :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
30. *Python Package Introduction*. https://xgboost.readthedocs.io/en/stable/python/python_intro.html
31. *Get Funding Rate History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History
32. *Open Interest Statistics | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics
33. *Stablecoin Market Cap Chart, Supply & Peg Data - DefiLlama*. https://defillama.com/stablecoins
34. *statsmodels.tsa.regime_switching.markov_regression - statsmodels 0.14.6*. https://www.statsmodels.org/stable/_modules/statsmodels/tsa/regime_switching/markov_regression.html
35. *DeFi Total Value Locked Slides Every Month in 2026 to $70 Billion*. https://finance.yahoo.com/markets/crypto/articles/defi-total-value-locked-slides-072657247.html
36. *DeFi Total Value Locked Slides Every Month in 2026 to $70 Billion*. https://beincrypto.com/defi-tvl-decline-2026-downtrend
37. *Crypto API - Documentation - Alternative.me*. https://alternative.me/crypto/api
38. *statsmodels/statsmodels/tsa/regime_switching/markov_regression.py at main · statsmodels/statsmodels · GitHub*. https://github.com/statsmodels/statsmodels/blob/main/statsmodels/tsa/regime_switching/markov_regression.py
39. *Crypto Fear & Greed Index - Bitcoin Sentiment - Alternative.me*. http://alternative.me/crypto/fear-and-greed-index
40. *DefiLlama - DeFi Dashboard & Crypto Analytics*. https://defillama.com/
41. *The Probability of Backtest Overfitting by David H. Bailey, Jonathan Borwein, Marcos Lopez de Prado, Qiji Jim Zhu :: SSRN*. https://papers.ssrn.com/sol3/Papers.cfm?abstract_id=2326253
42. *Chain Rankings by TVL - DeFi Analytics - DefiLlama*. https://defillama.com/chains
43. *Binance Developer Docs*. http://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Mark-Price
44. *Cryptocurrency Futures Market Data: Open Interest, Funding Rate and Liquidations*. https://coinalyze.net/
45. *statsmodels/examples/python/markov_regression.py at main · statsmodels/statsmodels · GitHub*. https://github.com/statsmodels/statsmodels/blob/main/examples/python/markov_regression.py
46. *Predicting cryptocurrency returns for real-world investments: A daily updated and accessible predictor - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S154461232300778X
47. *Predicting cryptocurrency returns with machine learning: Evidence from high-dimensional factor modeling - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0927538X25003701
48. *Fear & Greed Index API — Free JSON Endpoint | FearGreedChart.com*. https://feargreedchart.com/api-docs
49. *Crypto Fear & Greed Index - Bitcoin Sentiment - Alternative.me*. http://alternative.me/crypto/fear-and-greed-index#api
50. *Backtest Overfitting Calculator: Bailey & López de Prado | AuditZK*. http://auditzk.com/tools/backtest-overfitting
51. *Robot Challenge Screen*. http://otexts.com/fpp3/tscv.html
52. *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality | Portfolio Management Research*. http://pm-research.com/content/iijpormgmt/40/5/94
53. [[PDF] The Statistics of Sharpe Ratios | Semantic Scholar](https://www.semanticscholar.org/paper/The-Statistics-of-Sharpe-Ratios-Lo/05561b77acfdd034a585c32048819cc9ba6d1434)
54. *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality by David H. Bailey, Marcos Lopez de Prado :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
55. *The Statistics of Sharpe Ratios*. https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios
56. *Welcome to pyGAM’s documentation! — pyGAM  documentation*. https://pygam.readthedocs.io/en/latest
57. *TimeSeriesSplit — scikit-learn 1.9.0 documentation*. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
58. *Cross-validation for time series – Rob J Hyndman*. https://robjhyndman.com/hyndsight/tscv
59. *Welcome to pyGAM’s documentation! — pyGAM 0.5.5 documentation*. https://lightrefrain.net/pygam-docs
60. *The Deflated Sharpe Ratio - by Heather Dempsey*. https://dempseyh.substack.com/p/the-deflated-sharpe-ratio
61. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
62. *ridge_regression — scikit-learn 1.9.0 documentation*. https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ridge_regression.html
63. *GAM — pyGAM 0.5.5 documentation*. https://lightrefrain.net/pygam-docs/api/gam.html
64. *(PDF) The Statistics of Sharpe Ratios*. https://www.researchgate.net/publication/228139699_The_Statistics_of_Sharpe_Ratios
65. *Ridge — scikit-learn 1.9.0 documentation*. https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html
66. *Purged & Embargoed Cross-Validation, Explained | Quant Memo*. http://quantmemo.com/concepts/purged-embargoed-cv
67. * The Statistics of Sharpe Ratios on JSTOR *. https://www.jstor.org/stable/4480405
68. *http://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF*. http://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF
69. *Using the Kalman Filter for State-Space Model Estimation in ...*. https://theeconprofessor.com/article/using-the-kalman-filter-for-state-space-model-estimation-in-economics
70. *http://academic.oup.com/rfs/article/33/5/2223/5758276*. http://academic.oup.com/rfs/article/33/5/2223/5758276
71. *http://jstor.org/stable/43869094*. http://jstor.org/stable/43869094
72. *http://sciencedirect.com/science/article/abs/pii/S0950705124011110*. http://sciencedirect.com/science/article/abs/pii/S0950705124011110
73. *http://papers.ssrn.com/sol3/papers.cfm?abstract_id=3359947*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=3359947
74. *Market Data endpoints | Binance Open Platform*. http://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints
75. *Stablecoins by Chain - Market Cap & Supply - DefiLlama*. https://defillama.com/stablecoins/chains
