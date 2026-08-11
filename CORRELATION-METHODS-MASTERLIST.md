# CORRELATION-METHODS-MASTERLIST.md — the full universe of dependence tests

> Purpose: the complete list of ways to measure "does X move with Y" — beyond
> linear correlation. Status legend: ✅ RUNNING (battery v1/v2) · 🟡 QUEUED ·
> ⬜ NOT BUILT. User directive 2026-08-11: "don't be adamant on a single
> indicator — try all possible combinations."

## A. CLASSICAL CORRELATION COEFFICIENTS
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| A1 | Pearson r | linear | ✅ v1 |
| A2 | Spearman rho | any monotonic | ✅ v1 |
| A3 | Kendall tau | robust monotonic | ✅ v1 |
| A4 | Weighted Pearson (time-decay) | recent regime matters | 🟡 |
| A5 | Distance correlation (dCor) | ANY dependence (linear or not) | 🟡 v2 |
| A6 | Hoeffding's D | general dependence | 🟡 |
| A7 | Maximal Information Coefficient (MIC) | complex shapes | 🟡 v2 |
| A8 | Mutual information (kNN) | entropy-based, any dependence | 🟡 v2 |
| A9 | Chatterjee's xi | directional rank dependence | 🟡 v2 |
| A10 | Blomqvist's beta | median concordance | 🟡 |
| A11 | Goodman-Kruskal gamma | ordinal association | 🟡 |
| A12 | Somers' D | asymmetric ordinal | 🟡 |
| A13 | Theil's U | uncertainty reduction | 🟡 |
| A14 | Cramér's V (binned) | categorical association | 🟡 |

## B. REGRESSION-SHAPE FAMILIES (polynomials, powers, etc.)
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| B1 | Linear y=a+bx | straight line | ✅ v1 |
| B2 | Quadratic (+F-test) | U / ∩ shape | ✅ v1 |
| B3 | Cubic (+F-test) | S shape | ✅ v1 |
| B4 | Quartic / degree-N sweep | higher-order | 🟡 v2 |
| B5 | Power law y=a·x^b (log-log) | scale relationships | ✅ v1 |
| B6 | Exponential y=a·e^bx | growth/decay | ✅ v1 |
| B7 | Logarithmic y=a+b·ln x | saturating | 🟡 |
| B8 | Reciprocal y=a+b/x | hyperbolic | 🟡 |
| B9 | Logistic / sigmoid | threshold response | 🟡 |
| B10 | Rational P(x)/Q(x) | poles/asymptotes | 🟡 |
| B11 | Piecewise linear (breakpoints) | regime-dependent slope | 🟡 v2 |
| B12 | Spline / GAM (nonparametric) | any smooth shape | 🟡 v2 |
| B13 | LOESS local regression | local shape | 🟡 |
| B14 | Isotonic regression | monotone shape | 🟡 |
| B15 | Fractional polynomials (x^0.5, x^-1…) | power family | 🟡 |
| B16 | Orthogonal polynomials (Legendre) | stable high-degree | 🟡 |
| B17 | Box-Cox transform + linear | optimal power | 🟡 |

## C. TRIGONOMETRIC / PERIODIC
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| C1 | Single-freq sin/cos fit | one dominant cycle | ✅ v1 |
| C2 | Multi-freq Fourier fit (FFT) | several cycles | 🟡 v2 |
| C3 | Lomb-Scargle periodogram | uneven data periods | 🟡 |
| C4 | Wavelet coherence | time-varying freq coupling | 🟡 v2 |
| C5 | Phase-locking value | phase synchrony | 🟡 |
| C6 | Circular correlation | phase-phase | 🟡 |
| C7 | Hilbert instantaneous phase corr | phase lead/lag | 🟡 |
| C8 | Cross-spectral coherence | freq-domain coupling | 🟡 v2 |
| C9 | Harmonic regression (multi-harmonic) | stacked cycles | 🟡 |

## D. LAGGED / LEAD-LAG / CAUSALITY
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| D1 | Cross-correlation function (full profile) | lead-lag structure | ✅ v1 (max only) |
| D2 | Granger causality (both directions) | predictive causality | 🟡 v2 |
| D3 | Transfer entropy | info-theoretic causality | 🟡 v2 |
| D4 | Convergent cross mapping (CCM) | nonlinear causality | 🟡 |
| D5 | Time-delay mutual information | lagged dependence | 🟡 |
| D6 | Partial cross-correlation (vs BTC) | unique lead-lag | 🟡 v2 |
| D7 | Dynamic time warping distance | shape similarity | 🟡 |
| D8 | Hayashi-Yoshida (async data) | async lead-lag | 🟡 |

## E. REGIME / STATE-DEPENDENT
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| E1 | Rolling correlation (mean/std) | drift | ✅ v1 |
| E2 | HMM 2-state regime correlation | hidden regimes | 🟡 v2 |
| E3 | GARCH-DCC conditional corr | time-varying vol corr | 🟡 |
| E4 | Tail dependence (upper/lower) | crash coupling | 🟡 v2 |
| E5 | Copula fit (Gaussian/t/Clayton/Gumbel/Frank) | dependence structure | 🟡 v2 |
| E6 | Quantile dependence (5%/95%) | extreme coupling | 🟡 v2 |
| E7 | Exceedance correlation | moves past threshold | 🟡 |
| E8 | Asymmetric corr (up vs down moves) | bull/bear asymmetry | 🟡 v2 |
| E9 | Correlation breakdown detection (CUSUM) | regime breaks | 🟡 |

## F. VOLATILITY / SECOND-MOMENT
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| F1 | Vol-vol correlation | vol coupling | ✅ v1 |
| F2 | Realized vol correlation (intraday) | high-freq vol | 🟡 |
| F3 | Range-based vol corr (Parkinson) | OHLC vol | 🟡 |
| F4 | GARCH conditional vol corr | vol spillover | 🟡 |
| F5 | Cross-bicorrelation | nonlinear vol dep | 🟡 |

## G. DISTRIBUTIONAL / ENTROPY
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| G1 | Mutual information (done in A8) | any dependence | 🟡 v2 |
| G2 | KL divergence of conditional dists | distribution shift | 🟡 |
| G3 | Jensen-Shannon divergence | dist similarity | 🟡 |
| G4 | Wasserstein distance | dist distance | 🟡 |
| G5 | KS test: y|x-low vs y|x-high | conditional shift | 🟡 v2 |
| G6 | Conditional entropy H(y|x) | residual uncertainty | 🟡 |
| G7 | Copula entropy | dependence info | 🟡 |

## H. MACHINE-LEARNING DEPENDENCE
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| H1 | MLP (neural net) fit R² | ANY shape (universal) | 🟡 v2 |
| H2 | RBF-kernel ridge regression R² | smooth nonlinear | 🟡 v2 |
| H3 | Gaussian process R² | smooth + uncertainty | 🟡 |
| H4 | Random forest importance (x→y) | feature dependence | 🟡 |
| H5 | XGBoost + SHAP | lag/feature attribution | 🟡 |
| H6 | Symbolic regression | THE actual formula | 🟡 |
| H7 | SINDy | governing equation | 🟡 |
| H8 | Decision tree on lagged features | rule-based dep | 🟡 |

## I. STRUCTURAL / GEOMETRIC
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| I1 | Cointegration (Engle-Granger / Johansen) | long-run equilibrium | 🟡 v2 |
| I2 | OU half-life of mean reversion | reversion speed | 🟡 v2 |
| I3 | Beta + stability | market exposure | 🟡 |
| I4 | Drawdown correlation | loss coupling | 🟡 |
| I5 | Drawup correlation | gain coupling | 🟡 |
| I6 | Partial correlation (vs BTC/market) | unique dependence | 🟡 v2 |
| I7 | PCA common factor | shared factor | 🟡 |
| I8 | Canonical correlation (CCA) | multivariate | 🟡 |

## J. TIME-FREQUENCY
| # | Method | What it catches | Status |
|---|--------|-----------------|--------|
| J1 | Wavelet coherence (in C4) | time-freq coupling | 🟡 v2 |
| J2 | Cross-wavelet power | shared power bands | 🟡 |
| J3 | Spectral coherence (in C8) | freq coupling | 🟡 v2 |
| J4 | Hilbert-Huang correlation | adaptive modes | 🟡 |

---

## RUN ORDER (v2 tranche — next build)
1. A5 dCor, A7 MIC, A8 MI, A9 Chatterjee xi
2. B4 degree-4/5 sweep, B11 piecewise, B12 spline
3. C2 FFT dominant periods, C8 coherence
4. D2 Granger, D3 transfer entropy, D6 partial vs BTC
5. E2 HMM regime corr, E4 tail dep, E5 copulas, E6 quantile, E8 asymmetric
6. G5 KS conditional, H1 MLP R², H2 kernel R²
7. I1 cointegration, I2 OU half-life, I6 partial corr

## HONESTY RULES (from the external review — apply to ALL of this)
- Multiple-testing correction on EVERY sweep (Bonferroni; the 54-pattern p=0.022
  finding died on this — don't repeat it)
- Report the selection path: if we pick the best of N methods, say so
- Split results by long/short and by regime (the 400d window is one downtrend)
- Any "finding" needs out-of-sample or cross-asset replication before it's REAL
