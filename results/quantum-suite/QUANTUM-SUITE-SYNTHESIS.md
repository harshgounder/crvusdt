# QUANTUM-SUITE-SYNTHESIS.md — every variation tested, honest verdicts

> Status: LIVE (2026-08-13) — 6 test suites + 4 research runs. All results below are
> measured on 591K trades / 433K L2 samples (CRVUSDT, 2026-08-11/12) unless cited.

## THE EMPIRICAL VERDICTS (measured, not vibes)

### 1. TROUGH=BUY — CONFIRMED, and STRONGER at wide windows (mid-price)
| Window W | next-1 buy | lift | CI99 |
|---|---|---|---|
| W=1 | 52.4% | 1.066 | [0.521,0.528] |
| W=2 | 52.7% | 1.072 | [0.524,0.531] |
| W=4 | 53.5% | 1.088 | [0.531,0.540] |
| W=8 | 55.4% | 1.126 | [0.549,0.559] |
| **W=16** | **59.4%** | **1.206** | **[0.587,0.599]** |

- Monotonic: wider window = stronger signal. W=16 is the cleanest.
- CREST=SELL remains FALSIFIED (crest→buy 51.8-52.2%, 1.05x).
- Trough>crest asymmetry holds at every horizon (decay curve: 1.09x→1.01x by k=100).

### 2. REGIME + BURST PHASE CONDITIONING
- High-vol regime: trough 1.118x (vs low-vol 1.023x) — signal concentrates where vol is high.
- Mid-burst phase: 1.167x (vs early 1.100x, late 1.075x) — strongest mid-burst.

### 3. CROSS-COIN — FALSIFIED (lookahead caught)
- Raw: BEAT 1.95x / HOME 1.87x / BICO 1.69x — looked amazing.
- **Embargo test (trough confirmed at i+W, predict i+W+1): ALL COLLAPSE to 0.91-1.02x.**
- Flat-close artifact: 18.7% of BICO bars have close==open — inflated "up" rates.
- **The cross-coin signal was pure lookahead leakage. Honest: dead.**

### 4. QUEUE IMBALANCE — REAL, and interacts with trough
- top-1 imb high decile: 58.2% next-buy, **1.182x** CI99 [0.576,0.588].
- top-1 beats top-5 (1.182 vs 1.108). Delta-imb d10 high: 1.096x.
- **Trough × imb interaction: imb>med 1.087x vs imb<=med 0.996x** — trough signal is CONDITIONAL on queue state.

### 5. M5 vs M6 (quantum phase) — FALSIFIED
- M6 (complex-amplitude) loses on EVERY fold: dLL=-0.060, Brier +0.022 worse.
- CI99 on dLL [-0.063,-0.058] — quantum phase does NOT earn its keep.
- Ablation: rec_buy is the dominant feature (drop → ll 0.694 vs 0.520). Trough/crest/imb add little to the logit.

### 6. POWER-LAW — FORMALLY REJECTED
- Clauset GOF bootstrap: p=0.000. NOT a power law.
- **Weibull wins decisively** (LL -83,850 vs -109,620).
- The lab's "exponent 1.21" was a log-log line artifact. Dead.

### 7. DIRECTIONAL CHANGE — DC > fixed-window, overshoot law FAILS on CRV
- DC trough 1.058x vs FW 1.041x (same horizon) — DC slightly better.
- Overshoot scaling: 47866x threshold vs Glattfelder's ~1x — **law does not transfer to CRV** (near-zero mid values explode the ratio).

### 8. HAWKES — univariate CONFIRMED, multivariate DEGENERATE
- Univariate (bounded L-BFGS-B, 53K events): BUY mu=0.125/s alpha=0.478 beta=50/s (bound) branching=0.478; SELL mu=0.129/s alpha=0.455 branching=0.455.
- beta at 50/s bound = sub-second excitation (half-life ~14ms). Branching 0.46-0.48 > old 0.276 — method-dependent (kernel/window), consistent with literature warning.
- **Multivariate 2x2: DEGENERATE** — optimizer hit all bounds (alpha=0.99, mu=1e-4, spectral radius 1.98). 10 params unidentifiable from 53K events with exp kernel. OOS MAE 247K vs Poisson 165 = garbage-in-garbage-out. **Do not use.**
- Literature benchmark: Hewlett mu=.0033, alpha_same=.0169, beta=.0286, cross=0, rho=.591 (EUR/PLN, 2,308 trades — different market, not transferable).

## LITERATURE CROSS-CHECK (4 ultra8x reports, all read to EOF)

### Queue imbalance (80 cites)
- Cont OFI explains 65% of 10s price changes (vs 32% trade imbalance) — compute OFI separately.
- Gould-Bonart: QI AUC .70-.80 large-tick, .58-.64 small-tick — CRV is small-tick → expect weaker.
- Maker economics: naive maker loses ~-0.8bp; taker +1bp pre-fee erased by 1.5bp fee.
- Spoofing: 98-99.8% cancellation rates — raw imbalance needs lifetime filtering.

### Directional change (56 refs)
- DC = event geometry, NOT alpha. "Use as labeling/state layer, not buy/sell rule."
- 12 scaling laws are FX-specific (13 pairs, 2002-07) — must replicate per coin.
- NCA nowcasting: 66.63% precision EUR/USD — test with our burst decidedness.
- Ranked plan: DC event ledger → causality re-test → overshoot replication → DC-vs-FW → execution baseline.

### Multivariate Hawkes (64 refs)
- Hewlett exact matrix: same-side .591, cross 0, cluster 2.44.
- SumExp kernel best (NIFTY SPA p=.743 vs single-exp .002).
- Residual gates: time-rescaling Exp(1), KS, Ljung-Box — likelihood winner that fails residuals is not deployable.
- **Highest EV: 2D SumExp + trough + burst state. 8D queue-reactive = second stage.**

## WHAT SURVIVES (the frontier)
1. **Trough (W=16, mid-price) × queue imbalance** — the only combination with CI99-excluding-base evidence.
2. **Hawkes intensity imbalance as burst-timing feature** (pending refit).
3. **DC as event ledger** (geometry, not alpha).

## WHAT'S DEAD (honest)
- Cross-coin trough (lookahead), quantum phase M6, power-law arrival, crest=sell, burst-end→5m, overshoot law on CRV.

## NEXT (ranked)
1. Hawkes refit (bounded) → 2D matrix + rho(G) + residual gates.
2. Trough×imb×Hawkes composite vs trough-only (incremental log loss).
3. DC event ledger (multi-theta) → causality re-test at confirmation time.
4. Execution-aware: fees/spread/slippage on the surviving composite.
