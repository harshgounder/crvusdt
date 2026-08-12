# QUANTUM-SUITE-SYNTHESIS.md — every variation tested, honest verdicts

> Status: LIVE (2026-08-13) — results streaming in from 6 test suites + 4 research runs.
> Data: 591K trades, 433K L2 samples, 37.9h tape, 90d klines (CRV/BICO/HOME/BEAT).
> Method: every ranked test from quantum-trade-research report, all variations, purged folds, CI99.

---

## THE VERDICTS (so far)

### 1. TROUGH = BUY — CONFIRMED, and STRONGER at wide windows (mid-price)
| W | k=1 rate | lift | CI99 |
|---|---------|------|------|
| 1 | 52.4% | 1.066 | [0.521, 0.528] |
| 2 | 52.7% | 1.072 | [0.524, 0.531] |
| 4 | 53.5% | 1.088 | [0.531, 0.540] |
| 8 | 55.4% | 1.126 | [0.549, 0.559] |
| 16 | **59.4%** | **1.206** | [0.587, 0.599] |

- Monotonic: wider window = stronger signal. W=16 nearly doubles the original W=5 finding (1.10x → 1.21x).
- Decays with horizon: k=1 1.206 → k=10 1.162 (W=16). Still significant at k=10.
- CREST = SELL remains FALSIFIED: crest → 51.8-52.2% BUY (1.05x), never a sell signal.

### 2. REGIME: signal concentrates in HIGH volatility
| regime | TROUGH lift | CREST lift |
|--------|------------|------------|
| low | 1.023 | 0.980 |
| med | 1.096 | 1.046 |
| high | **1.118** | 1.087 |

- The trough edge is a HIGH-VOL phenomenon. Low-vol troughs are noise.

### 3. BURST PHASE: mid-burst is the sweet spot
| phase | TROUGH lift |
|-------|------------|
| early (1) | 1.100 |
| middle (2) | **1.167** |
| late (3) | 1.075 |

- Troughs in the MIDDLE of a burst are the strongest (1.167x). Consistent with Hawkes self-excitation peaking mid-burst.

### 4. QUEUE IMBALANCE — REAL, and interacts with trough
- top-1 QI high decile: **1.182x** (58.2% buy, CI99 [0.576, 0.588]) — imbalance alone is a strong predictor
- top-1 beats top-5 (1.182 vs 1.108)
- delta-imbalance d10 high: 1.096x — imbalance momentum matters
- **TROUGH × QI interaction: 1.087x when imb>med vs 0.996x when imb<=med** — the trough signal is CONDITIONAL on queue state. This is the novel interaction the literature has never tested.

### 5. QUANTUM PHASE (M6) — FALSIFIED
- M6 (complex amplitude + phase) loses to M5 (classical softmax) on EVERY fold:
  - dLL = -0.060 (CI99 [-0.063, -0.058]) — M6 significantly WORSE
  - Brier +0.022 worse
- **The quantum phase channel does NOT earn its keep.** Production gate failed.
- Feature ablation: rec_buy is the dominant feature (drop → ll 0.694 vs 0.520 full). Trough/crest/imb/dur each add ~0.0025.

### 6. POWER LAW — FORMALLY REJECTED
- GOF bootstrap p=0.000 — interarrivals are NOT power law
- **Weibull wins decisively** (LL -83,850 vs -109,620 power law)
- The lab's "exponent 1.21" was a log-log line artifact. Dead.
- Stability: alpha drifts 2.7-3.1 across 6h windows — not even stable.

### 7. DIRECTIONAL CHANGE — beats fixed-window, overshoot law FAILS
- DC trough (th=0.001): 1.058x vs FW trough: 1.041x — DC is better at detecting
- DC crest: 1.066x vs FW crest: 1.061x
- Overshoot scaling: 4,813-47,866x threshold (Glattfelder says ~1x) — **the scaling law does NOT hold on CRV mid-price**. The DC events here are not the FX-style overshoot events.

### 8. CROSS-COIN — the 1.95x was LOOKAHEAD LEAKAGE
- Embargo test (trough confirmed at i+W, predict i+W+1): all lifts collapse to 0.91-1.02x
- The 93% "next-up after trough" on BEAT was the trough being confirmed AFTER the move.
- **No cross-coin candle-level signal survives the embargo.** The edge is sub-second, CRV-specific, mid-price-only.

---

## WHAT SURVIVES (the honest frontier)

1. **CRV mid-price trough (W=8-16) → next-trade buy: 1.13-1.21x, CI99 excludes base, monotonic in W, concentrates in high-vol + mid-burst.** Sub-second, execution-timing feature. NOT a 5m signal.
2. **top-1 queue imbalance → next-trade buy: 1.18x.** Independent, additive.
3. **TROUGH × QI interaction: 1.09x when imb>med.** The novel combination — literature has no direct test.
4. **Hawkes branching 0.276** (pending multivariate confirmation) — mechanism, not signal.

## WHAT'S DEAD (honest kills)

1. Quantum phase (M6) — classical softmax beats it. The "quantum" label adds nothing.
2. Power law 1.21 — Weibull wins, GOF rejects.
3. Crest = sell — falsified at every window/horizon.
4. Cross-coin candle trough — lookahead artifact.
5. Burst-end → 5m — flat (from SCHRODINGER-TRADE-FINDINGS).
6. Glattfelder overshoot law — fails on CRV mid-price.

## PENDING

- Multivariate Hawkes 2x2 (fitting)
- Directional-change + multivariate-hawkes research runs (ultra8x, cooking)
- M5 full model with OFI (Cont-style) — the queue report says OFI ≠ QI, we only tested QI

## NEXT (after pending lands)

1. Build M5+OFI (Cont event-based) — the queue report's #1 ranked action
2. Trough×QI×OFI three-way interaction (report's #3)
3. Fee-aware policy: maker/taker/abstain with actual Binance fees (report's #8)
4. Lockbox: freeze features, evaluate final 25% once
