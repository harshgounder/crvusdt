# TWO-STATE-SOFTMAX-FINDINGS.md — the honest baseline for ideas #24-26

> Status: COMPLETE (2026-08-13). Rank 5 of the quantum research's
> ranked tests (EV 8.4): the real-valued 2-state softmax baseline
> BEFORE any complex-amplitude model. Script: scripts/two-state-softmax.py.

## THE TEST (per QUANTUM-TRADE-RESEARCH-SYNTHESIS.md)

The superposition framing |ψ⟩ = α|B⟩ + β|S⟩ earns its phase parameter
ONLY if it beats a real-valued 2-state softmax OOS. This script builds
that baseline: logistic regression on the pre-fill state features
(Table 14): trough flag, crest flag, queue imbalance, 5s flow, duration,
burst count. 587,537 samples, temporal 70/30 split.

## THE RESULTS (honest)

| Metric | Model | Base-rate | Verdict |
|---|---|---|---|
| Test log loss | 0.6524 | 0.6927 | BEATS |
| Test Brier | 0.2301 | 0.2498 | BEATS |
| Trough coef | +0.4519 | — | SIGNIFICANT (CI95 +0.43..+0.47) |
| Directional call win rate | 60.5% (n=84,312) | 49.2% | EDGE at next-trade |

Coefficients: bias −0.058, trough +0.452, crest −0.042, queue +0.122,
flow +0.663, dur +0.030, burst −0.001.

## THE HONEST READ (3 caveats)

1. **Sub-second horizon only.** The 60.5% win rate is the NEXT-TRADE
   call, not 5m. The decay curve (SCHRODINGER-TRADE-FINDINGS.md) shows
   the edge dies by next-50 trades. This is an execution-timing edge,
   not a strategy edge.

2. **Flow dominates.** The 5s signed trade imbalance (+0.663) is the
   biggest coefficient — "recent buys predict more buys" is Hawkes
   self-excitation, already measured (branching 0.276). The trough
   (+0.452) adds real, independent signal — but the model's power is
   mostly flow, not the wave structure.

3. **Dies at costs.** CRV's average 1-trade move is ~1 tick (~0.01%).
   At 6bp cost: 60.5% × 0.01% − 39.5% × 0.01% ≈ +0.0021% per trade —
   two orders of magnitude below the 6bp round trip. The edge does NOT
   survive costs at the trade horizon.

## VERDICT

- The superposition framing as a PROBABILITY ENCODING: **WORKS on CRV** —
  beats base-rate OOS, trough coefficient significant, crest correctly
  negative (falsifying crest=sell).
- **BUT the trough feature FAILS cross-coin replication** (quantum-suite
  embargo test: 0/3 other coins with no-lookahead). The model's CRV
  edge is a single-coin microstructure effect, not a general law.
- As a TRADEABLE edge: **DEAD at costs** — same verdict as the decay
  curve. The model is a good DESCRIPTION of next-trade direction on
  CRV, not a money-maker.
- The complex-amplitude upgrade (phase parameter) is NOT justified:
  the real-valued baseline already captures the signal; the phase
  ablation test (collapse test #2) would find no gain.
- Ideas #24-26 are now fully measured: bursts real, collapse
  early-resolves, trough=buy weakly confirmed on CRV only (1.09x,
  fails cross-coin), crest=sell falsified, superposition = probability
  encoding that beats base-rate but dies at costs. The quantum framing
  is a description, not an edge.

## FILES

- scripts/two-state-softmax.py — the baseline (IRLS logistic, temporal
  split, bootstrap CI, Brier/log-loss vs base-rate)
