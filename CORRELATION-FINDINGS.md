# CORRELATION-FINDINGS.md — CRVUSDT vs the universe (v1 + v2 batteries)

> Status: v1 COMPLETE (526 coins 5m + top-20 1h + 12 macro daily).
> v2 COMPLETE (top-20 1h + 12 macro daily: dCor/MIC/MI/xi/poly-sweep/piecewise/
> spline/FFT/coherence/Granger/partial/HMM/tail/copula/quantile/asymmetric/KS/
> MLP/kernel/cointegration/OU). Updated 2026-08-11.

## 1. THE BIG PICTURE

### 1.1 CRV is a "normal" altcoin — no special relationship
- CRV's 5m returns correlate r=0.5-0.64 with the whole mid-cap alt universe
  (SOL/DOT/ZEN/FIL/AVAX top the list). Nothing exotic.
- The correlation is CONTEMPORANEOUS (lag=0) — no coin leads CRV by more than
  a bar or two. The "leads" that show up (LINK +1, DOGE +1, ETH +1) are within
  noise of the market-wide factor.
- Rolling correlation is UNSTABLE (σ=0.17-0.26) for the correlated coins —
  the relationship drifts regime to regime. The stable-correlation coins
  (HEMI/BAS/ARIA ±0.05) are all ~zero-correlation microcaps — stable because
  they're independent, not because they're coupled.

### 1.2 THE NONLINEAR FINDING (your point, proven — 3 independent methods agree)
**CRV's coupling to the market is concentrated in EXTREME moves.**

(a) QUADRATIC (5m, 526 coins): 39 coins have a U/∩-shape dependence on CRV
significant after Bonferroni while their LINEAR correlation is ~zero:

| Coin | Linear r | Quad ΔR² | Bonf p |
|------|----------|----------|--------|
| ASTRUSDT | +0.023 | +0.00396 | 0.0 |
| WOOUSDT | +0.017 | +0.00152 | 1.2e-06 |
| ETHUSDT | -0.007 | +0.00148 | 2.1e-06 |
| BTCUSDT | -0.003 | +0.00142 | 4.5e-06 |
| NEOUSDT | -0.016 | +0.00139 | 7.3e-06 |
| LTCUSDT | -0.014 | +0.00133 | 1.6e-05 |
| IOTAUSDT | -0.007 | +0.00132 | 1.9e-05 |
| XTZUSDT | 0.000 | +0.00128 | 3.0e-05 |
| ONTUSDT | -0.004 | +0.00128 | 3.1e-05 |
| ETCUSDT | -0.010 | +0.00127 | 3.3e-05 |

(b) QUANTILE DEPENDENCE (1h, top-20): correlation in the extreme tails
(bottom/top 5% of CRV moves) is 0.72-0.78 — ~2.5x the center-50% correlation
(0.11-0.30):

| Pair | Center-90% | Center-50% | Tails (5%) |
|------|-----------|------------|------------|
| SOLUSDT | 0.552 | 0.297 | 0.778 |
| DOTUSDT | 0.563 | 0.251 | 0.774 |
| ZENUSDT | 0.508 | 0.223 | 0.749 |
| FILUSDT | 0.515 | 0.264 | 0.755 |
| AVAXUSDT | 0.499 | 0.267 | 0.746 |

(c) TAIL DEPENDENCE: P(coin extreme | CRV extreme) = 0.30-0.51 for both
upper and lower tails — far above the unconditional rate (0.05).

INTERPRETATION: on big CRV days the market moves WITH it; on small days the
coupling nearly vanishes. This is a VOLATILITY-COUPLING signature — the
linear-only view said "no relationship"; the nonlinear view says "they
co-move in extremes". This is exactly the class of dependence the old
analysis was blind to.

### 1.3 ASYMMETRY: CRV falls with the market more than it rises with it
Every top-20 pair: down-move correlation (0.49-0.59) > up-move correlation
(0.37-0.49). CRV has downside beta — it drops with the market harder than it
rallies with it. (Consistent with a Gumbel copula fit on 19/20 pairs — upper
tail dependence — though the copula fit is crude, see §3.)

### 1.4 NO cointegration, NO pairs trades
- Engle-Granger ADF on all top-20 pairs: p>0.05 everywhere. CRV is NOT
  cointegrated with any top-20 coin. No mean-reverting spread to trade.
- OU half-life of the CRV-coin spread: 95-593 hours (4-25 days) — slow,
  consistent with no cointegration.
- EXCEPTION (suggestive): VIX daily coint_p=0.002, spread half-life 2.3 days.
  CRV and VIX may share a long-run equilibrium. LOW POWER (n≈90 daily) — flag
  for re-test with more history, not a trade yet.

### 1.5 Macro: metals/equities/rates — all WEAK (corrected alignment)
| Entity | Linear r | Quad ΔR² (p) | Trig R² (p) | dCor | MIC | Granger p |
|--------|----------|--------------|-------------|------|-----|-----------|
| BTC | -0.044 | +0.0217 (0.170) | 0.0236 (0.357) | 0.153 | 0.075 | 0.233 |
| Crude | +0.266 | +0.0106 (0.322) | 0.0812 (0.026) | 0.239 | 0.059 | 0.726 |
| Dollar | +0.251 | 0.0000 (0.980) | 0.0631 (0.061) | 0.237 | 0.064 | 0.300 |
| Gold | -0.135 | +0.0016 (0.711) | 0.0197 (0.425) | 0.188 | 0.095 | 0.468 |
| Silver | -0.200 | +0.0149 (0.247) | 0.0549 (0.088) | 0.194 | 0.092 | 0.172 |
| Platinum | -0.212 | 0.0001 (0.910) | 0.0451 (0.137) | 0.196 | 0.125 | 0.144 |
| Palladium | -0.092 | +0.0021 (0.671) | 0.0104 (0.637) | 0.155 | 0.097 | 0.133 |
| PAXG | -0.075 | +0.0081 (0.404) | 0.0137 (0.552) | 0.174 | 0.060 | 0.157 |
| SPY | +0.004 | +0.0121 (0.308) | 0.0121 (0.592) | 0.166 | 0.058 | 0.331 |
| QQQ | -0.042 | +0.0100 (0.354) | 0.0117 (0.602) | 0.170 | 0.116 | 0.466 |
| US10Y | +0.101 | +0.0283 (0.115) | 0.0385 (0.185) | 0.270 | 0.095 | 0.013 |
| VIX | +0.173 | 0.0004 (0.847) | 0.0305 (0.264) | 0.189 | 0.077 | 0.723 |

NOTHING survives multiple-testing on daily data (n≈90). Crude trig (p=0.026)
and US10Y Granger (p=0.013) are suggestive at best — with 12 entities × 6
tests, expect ~4 false positives at p<0.05. The honest read: CRV's daily
moves are NOT explained by metals, equities, rates, or the dollar in this
90-day window. The earlier "VIX r=-0.333, SPY trig R²=0.129" numbers were an
ALIGNMENT BUG (400d CRV vs 90d macro) — corrected, they vanish.

### 1.6 Vol-vol coupling is the strongest cross-asset signal
Top-20 1h: vol-vol r=0.53-0.73 with SOL/DOT/FIL/ZEN — CRV's VOLATILITY is
more coupled to the market than its PRICE. Matches the quadratic + quantile
findings: the coupling lives in the second moment.

## 2. METHOD NOTES (honesty)
- 5m sweep: 526/719 symbols had data; Bonferroni on 526 tests.
- 1h top-20: full battery v1 (quad/cubic/trig/lag/roll/vol-vol) + v2
  (dCor/MIC/MI/xi/poly-sweep/piecewise/spline/FFT/coherence/Granger/partial/
  HMM/tail/copula/quantile/asymmetric/KS/MLP/kernel/cointegration/OU).
- Macro: daily, tail-aligned (90d window), n≈90 — LOW POWER. The 400d CRV
  file was NOT used for cross-asset (different window = fake correlations).
- B4 degree-5 R² values are IN-SAMPLE overfits — the honest number is
  ΔR²-vs-linear (0.008-0.019 on 1h, real but small).
- TE (transfer entropy) = 0.000 for ALL pairs — implementation broken, NOT
  a finding. Do not cite.
- Copula fit is crude (finite-difference density, clipped theta) — the
  Gumbel-19/20 result is suggestive, not confirmed.

## 3. WHAT THIS MEANS FOR THE STRATEGY
1. The Williams %R(14) 1h edge is NOT a correlation artifact — CRV's
   relationship to the market is contemporaneous, unstable, and
   volatility-concentrated. No coin leads CRV predictably.
2. The nonlinear coupling (tails 0.75+) means: on big market days, CRV will
   move with the market — the funding gate + WR extremes already handle
   this implicitly (extreme WR = big move = market-wide move).
3. No pairs-trade exists (no cointegration). Don't build one.
4. VIX cointegration is the ONE macro lead worth re-testing with 400d of
   daily data (n≈400 would give the test real power).

## 4. NEXT
- [ ] Re-test VIX cointegration with 400d daily (n≈400)
- [ ] Fix transfer entropy (broken — returns 0)
- [ ] Run v2 battery on ALL 526 coins (not just top-20) — ~4h background
- [ ] Wavelet coherence, CCM, symbolic regression, GARCH-DCC (masterlist
      tranche 3)
- [ ] Split correlations by regime (the 90d window is one downtrend)
