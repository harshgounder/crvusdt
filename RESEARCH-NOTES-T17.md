# RESEARCH-NOTES-T17.md : deep research for tranche 17 (2801-2900) needs-other-data entries

> Status: COMPLETE (2026-08-13). Sources: catalog part-10 (risk/
> performance) definitions, standard risk-ratio literature, t12-t16
> precedents.

## The 11 needs-other-data entries

1. **Volatility Sharpe (2804)**: Sharpe = mean(r - rf)/std(r). Needs
   rf (risk-free rate). CRV perp has no rf; use 0. Kline-computable
   with rf=0. SWEEP.
2. **Volatility Sortino (2805)**: downside deviation instead of std.
   Needs rf. rf=0. SWEEP.
3. **Volatility Calmar (2806)**: CAGR / max drawdown. Needs CAGR
   (annualized return). Kline-computable. SWEEP.
4. **Volatility CVaR (2826)**: conditional value at risk, tail mean.
   Kline-computable (historical CVaR). SWEEP.
5. **Volatility Deflated-Sharpe (2829)**: Sharpe deflated by number
   of trials (Bailey-Lopez de Prado). Needs trial count. Use the
   catalog's own trial count (100 entries per tranche). SWEEP.
6. **Volatility Probabilistic-Sharpe (2830)**: P(Sharpe > 0) under
   normality. Kline-computable. SWEEP.
7. **Volatility Double-Sharpe (2831)**: Sharpe of Sharpe. Needs
   rolling Sharpe series. Kline-computable. SWEEP.
8. **Volatility Modified-Sharpe (2832)**: Cornish-Fisher adjusted
   Sharpe. Kline-computable. SWEEP.
9. **Volatility Adjusted-Sharpe (2833)**: Sharpe adjusted for
   autocorrelation (Lo). Kline-computable. SWEEP.
10. **Volatility Bootstrap (2839)**: bootstrap CI of vol. Needs
    resampling. Kline-computable (block bootstrap). SWEEP.
11. **Volatility Minimum-Variance (2853)**: min-variance portfolio
    weight. Needs a portfolio. CRV-only: degenerate. SKIP with
    evidence (single-asset).

## The 60+ meta entries (documented skip)

- "Volatility X" where X is a risk ratio (Omega, Profit Factor,
  Expectancy, Kelly, R-Multiple, System Quality, K-Ratio, Ulcer,
  Pain, Martin, Burke, Sterling, Treynor, Information, Appraisal,
  M2, M3, Rachev, STARR, Tail, Bernardo-Ledoit, Ex-Ante, Ex-Post,
  Rolling, Expanding, EWM): these are performance metrics applied
  to a vol series. The base vol series is the same family swept
  dead in t12-t15. The metrics are not signals, they are
  evaluation statistics. SKIP as meta (same class as t8's 80
  meta-entries, t11's MA-cross filters).
- "Volatility X" where X is an ML method (ML-Based, DL-Based,
  RL-Based, Ensemble, Stacking, Blending, Voting, Bagging,
  Boosting, AdaBoost, Gradient-Boost, XGBoost, LightGBM, CatBoost,
  HistGBM, Random-Forest, Extra-Trees, Isolation-Forest, SVM, SVR,
  GP, KNN, NB, LDA, QDA, Logistic, Probit, Tobit, Poisson,
  Negative-Binomial, Gamma): method names, not indicators. The
  base vol series is dead. SKIP as meta.
- "Volatility X" where X is a statistical property (Jackknife,
  Permutation, Monte-Carlo, Bayesian, Empirical, Parametric,
  Nonparametric, Semiparametric, Robust, Resistant, Efficient,
  Consistent, Unbiased, Maximum-Likelihood, MAP, Posterior,
  Predictive, Conformal, Distribution-Free, Model-Free,
  Assumption-Light, Data-Driven, Evidence-Based, Principle-Based,
  Theory-Based, Practice-Based, Experience-Based, Heuristic,
  Rule-Based): estimation flavors of the same dead vol series.
  SKIP as meta.

## Genuinely new computable primitives (SWEEP)

- vol_corr: rolling correlation of vol with itself lagged
- vol_beta: rolling beta of vol vs price
- vol_alpha: rolling alpha of vol vs price
- vol_omega: rolling omega ratio of vol changes
- vol_profit_factor: rolling PF of vol-change sign trades
- vol_expectancy: rolling expectancy of vol-change sign trades
- vol_kelly: rolling Kelly fraction of vol-change sign trades
- vol_rmult: rolling R-multiple of vol-change sign trades
- vol_kratio: rolling K-ratio of vol
- vol_ulcer: rolling Ulcer index of vol
- vol_pain: rolling Pain index of vol
- vol_martin: rolling Martin ratio of vol
- vol_burke: rolling Burke ratio of vol
- vol_sterling: rolling Sterling ratio of vol
- vol_rachev: rolling Rachev ratio of vol
- vol_starr: rolling STARR ratio of vol
- vol_tail: rolling tail ratio of vol
- vol_berledoit: rolling Bernardo-Ledoit ratio of vol
- vol_jackknife: jackknife vol estimate
- vol_perm: permutation vol estimate
- vol_mc: Monte-Carlo vol estimate
- vol_bayes: Bayesian vol estimate (conjugate)
- vol_mle: MLE vol estimate
- vol_map: MAP vol estimate
- vol_posterior: posterior vol estimate
- vol_conformal: conformal vol estimate
- vol_sharpe/sortino/calmar/cvar/psharpe/dsharpe/msharpe/asharpe:
  risk ratios of vol with rf=0

## Verdict

- 11 needs-other-data: 10 SWEEP (rf=0 or kline-computable), 1 SKIP
  (min-variance, single-asset degenerate).
- 60+ meta entries: SKIP with evidence (same class as t8/t11 skips).
- ~25 genuinely new primitives: SWEEP.
