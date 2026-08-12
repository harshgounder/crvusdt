# QUANTUM-TRADE-RESEARCH-SYNTHESIS.md — what the MINED report says about ideas #24-26

> Source: Parallel ultra8x run `quantum-trade-research` (MINED 87.8,
> 183 cites, 39 tables, 62,912 chars). Landed 2026-08-13. Full text:
> /home/liebert511/parallel-ai-stack/test-results/quantum-trade-research.content.md

## THE HONEST VERDICT ON IDEAS #24-26

**"The trade is both buy and sell" is an ACCOUNTING IDENTITY, not
quantum superposition.** Every fill joins 1 buyer + 1 seller. The
predictive label is the AGGRESSOR side — uncertain before the event,
observed after. The literature match for "buy/sell until fill":

| Candidate | Superposed object | Direct match |
|---|---|---|
| Busemeyer-Wang (quantum cognition) | Human answer state | 2/5 |
| Yukalov-Sornette QDT | Choice prospect | 2/5 |
| Piotrowski-Sladkowski | Demand/supply strategy | 3/5 |
| Schaden quantum finance | Market state | 2/5 |
| Ivancevic NLS | Option-price density | 1/5 |
| **Queue-reactive microstructure** | **Conditional event intensities** | **4/5** |

The closest operational precedent is CLASSICAL point-process
microstructure (queue-reactive models), not quantum physics.

## THE TWO-STATE MODEL (Table 13) — and the honest test

|ψ_t⟩ = α_t|B⟩ + β_t|S⟩, |α|²+|β|²=1, relative phase φ_t.

**A complex amplitude earns its extra phase parameter ONLY if
phase-dependent interactions beat a real-valued 2-state softmax OOS.**
Without that ablation, |ψ|² is just a complicated way to write a
probability. The superposition framing is a PROBABILITY ENCODING.

## THE 6 COLLAPSE TESTS THAT CAN FAIL (Table 15)

1. Calibration: P(B) matches frequency (Brier + reliability slope)
2. Phase ablation: φ=0 → delta log loss, 95% CI includes 0 = no gain
3. Order sensitivity: feature order commutes (QQ-style residual)
4. State reset: fill changes latent state (pre/post transition contrast)
5. Cross-coin transfer: same operator on 4 coins (leave-one-coin-out)
6. Economic value: net bps per trade after costs

"A model that cannot lose against logit, Hawkes, or a real-valued
recurrent network is metaphor-only."

## THE PRE-FILL STATE FEATURES (Table 14) — our trough flag is #1

| Feature | Example | Hypothesis |
|---|---|---|
| **Extrema** | **TROUGH/CREST flag** | **Trough rotates state toward buy** |
| Queue | (bidQty-askQty)/(bidQty+askQty) | Positive imbalance raises buy amplitude |
| Flow | Signed trade imbalance 1/5/30s | Recent buys self-excite buys |
| Duration | Time since last trade | Long silence changes hazard |
| Burst | Event count + burst age | Early vs late burst differ |
| Hawkes | Buy/sell intensities | Excitation controls baseline |
| Candle | ALL-DOWN 1m/5m | Shape supplies slower context |
| Volatility | Realized range + spread | High uncertainty increases entropy |

The research INDEPENDENTLY proposes the trough flag as the top
pre-fill state feature — matching our measured 1.09x next-1.

## THE RANKED NEXT TESTS (Table 32)

| Rank | Test | EV /10 | Go criterion |
|---|---|---|---|
| 1 | TROUGH replication by coin and regime | 9.5 | Positive lift in >=3/4 coins |
| 2 | Queue imbalance + TROUGH interaction | 9.2 | >=1% relative Brier improvement |
| 3 | Buy/sell multivariate Hawkes | 9.0 | Beats Poisson in every fold |
| 4 | Burst-phase model | 8.6 | Monotone effect across burst quartiles |
| 5 | Real two-state softmax baseline | 8.4 | OOS log loss baseline before complex phase |

## WHAT THIS MEANS FOR THE LAB

- Ideas #24-26 as PHYSICS: dead (accounting identity, not superposition).
- Ideas #24-26 as PROBABILITY ENCODING: alive, but must beat logit/
  Hawkes OOS to earn its keep. The 6 collapse tests are the gate.
- The trough signal (1.09x next-1) is the #1 ranked feature — the
  research independently validates it as the top pre-fill state feature.
- The honest build order: (1) real two-state softmax baseline (rank 5,
  cheap), (2) TROUGH replication by coin (rank 1, needs more tape for
  >=3/4 coins), (3) queue imbalance + TROUGH interaction (rank 2,
  needs anchored tape), (4) buy/sell multivariate Hawkes (rank 3).
- ALL of these need MORE TAPE (the 2-week accumulation) except the
  softmax baseline, which can run on the current 37.4h.

## STATUS

- Quantum research: MINED (87.8) — substantive but not DEEP; the
  framing conclusions (accounting identity, softmax ablation, 6
  collapse tests) are solid regardless of depth score.
- Next build when tape matures: the two-state softmax baseline +
  TROUGH feature (rank 5 then rank 1).
