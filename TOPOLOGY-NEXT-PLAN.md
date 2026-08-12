# TOPOLOGY-NEXT-PLAN.md — sequential execution plan (idea #19 follow-up)

> Status: PLAN (2026-08-12, not executed). Decision tree with gates,
> confidence per node, effort estimates. The user's 11-item menu is NOT
> the execution order — this doc re-orders it by de-risk-first,
> money-first, gate-driven logic.

## THE ORDERING LOGIC

1. **De-risk first, cheapest first**: #9 (MEXC fees) is 10 minutes and
   de-risks every fee verdict downstream. The literature flagged our 0/0
   as an ASSUMPTION (public schedule: 0.000 maker / 0.020 taker, varies
   by region/tier/pair). Moves from #9 → Phase 0.
2. **Money question before feature zoo**: #1-2 (X1 composite) is the
   strongest candidate. The Phase-2 batch baseline DEPENDS on whether
   X1 survives OOS — test it first.
3. **Gate-driven, kill early**: every phase has a kill criterion. If X1
   dies OOS, skip its fee check; baseline reverts to ALL-DOWN+UP-VOL.
   No sunk cost.
4. **Same-harness batching**: #3-6 = ONE script, ONE run, FOUR families
   (Morse report budget weights 24/18/14/12%). Four separate cycles
   would waste 3 rebuilds of the same harness.
5. **Infrastructure vs compute**: #7 OFI needs new infra (live-tape
   processing) + tape maturity. Build the extractor NOW, validate at
   2 weeks of tape. 2 days of tape = meaningless OOS.
6. **Refinements after the batch**: #10-11 upgrade the two mild signals
   — the batch may supersede them.
7. **Shelved items re-enter at gates**: S1/S2 after the batch, S3 after
   Phase 1, S5 time-gated.

## THE TREE

```
PHASE 0 — DE-RISK (today, ~1h)
├─ 0a  #9 MEXC fee verification — 10 min, USER-ASSISTED (MEXC account:
│       read-only API key or app check) → real maker/taker for CRVUSDT
│       perp on YOUR tier → feeds Phase 1 fee engine
│       CONFIDENCE 0/0 holds: 40%
└─ 0b  #1 OOS-validate X1 — 45 min, agent-executable
        ALL-DOWN + high down_grad + LOW H1-persistence
        GATE: 3 FRESH coins (all 4 current coins were used in discovery
        — honest gate needs NEW pulls from the 722-perp universe) +
        CRV temporal split (60d train / 30d test)
        PASS = composite ≥ base + 3pp on ≥2/3 fresh AND CRV split ≥ +2pp
        KILL = flat or negative on fresh coins → X1 dead, skip Phase 1
        CONFIDENCE X1 survives OOS: 45%
        │
        ├── PASS ──► PHASE 1 — THE MONEY QUESTION (30 min)
        │            1a  #2 fee-engine on X1 survivor (Binance 0.1% RT
        │                vs MEXC REAL schedule from 0a)
        │                GATE: +EV on MEXC + avg-move check (59.6% needs
        │                >0.521%)
        │                CONFIDENCE post-fee positive: 55%
        │                ├── PASS → X1 = new headline → S3 candidate
        │                └── FAIL → X1 Binance-dead, MEXC-only
        └── FAIL ──► baseline reverts to ALL-DOWN+UP-VOL (55.3%)

PHASE 2 — FEATURE BATCH (2-3h, one script, per-feature kill)
  #3 causal 0D persistence + merge-tree stats (24% budget)
  #4 directional-change overshoot (18%)
  #5 recovery fraction (14%)
  #6 Betti/Euler curves (12%)
  GATE per feature: +0.5pp OOS or post-fee EV, monotone 3/4, stable sign
  CONFIDENCE ≥1 feature adds +0.5pp: 35%

PHASE 3 — OFI (start NOW, validate LATER)
  3a build ofi-extractor.py on live tape (signed trade-flow imbalance,
     event-level) — first look on 2 days of tape
  3b honest OOS at tape-age ≥2 weeks (re-run; S5's pipeline pre-built)
  CONFIDENCE OFI adds signal: 50% (R²=65% is quote-level; trade-tape
  only is the 32% cousin)

PHASE 4 — ROUGHNESS UPGRADES (1-2h)
  #10 madogram + Higuchi (replaces/augments box-dim)
  #11 Takens delay-state classifier (FNN + MI for m, NN + logistic)
  GATE: upgrade beats plain box-dim/Takens on same folds
  CONFIDENCE: 40%

PHASE 5 — BRAID (30 min, measure-it-anyway)
  #8 4-strand braid features (crossing rate, reduced length, generator
     imbalance) on the 4 synchronized coins
  CONFIDENCE: 10%

PHASE 6 — SHELVED RE-ENTRY (gated)
  S1/S2 per-session Hawkes fits + intensity-as-feature → AFTER the batch
  S3    MEXC paper-trade → after Phase 1 verdict + greenlight
  S4    VPS/old-phone → user's call, anytime
  S5    DL on order flow → time-gated (weeks of tape, after Phase 3)
```

## PHASE TABLE

| Phase | Items | Effort | Gate | Kill | Conf |
|---|---|---|---|---|---|
| 0a | #9 MEXC fees (user-assisted) | 10 min | real schedule | n/a | 40% |
| 0b | #1 OOS-validate X1 | 45 min | +3pp 2/3 fresh + +2pp CRV split | flat/neg | 45% |
| 1a | #2 fee engine on X1 | 30 min | +EV on MEXC | -EV both | 55% |
| 2 | #3+#4+#5+#6 batch | 2-3h | +0.5pp OOS | per-feature | 35% |
| 3a | #7 OFI extractor | 1-2h | first look | n/a (build) | 50% |
| 3b | #7 OFI OOS @ 2wk tape | 30 min | +EV post-fee | flat | 50% |
| 4 | #10+#11 upgrades | 1-2h | beats plain | per-feature | 40% |
| 5 | #8 braid | 30 min | monotone 3/4 | flat | 10% |
| 6 | S1/S2/S3/S5 re-entry | gated | per item | per item | — |

TOTAL agent-executable: ~1 day. Only 0a needs the user (MEXC access).

## PARALLEL OPPORTUNITIES

- 0a (user, 10 min) runs WHILE 0b (agent, 45 min) computes.
- Phase 2 batch runs WHILE Phase 3a OFI extractor builds (different
  data, different code, no shared state).

## CONFIDENCE CALIBRATION (why these numbers)

- X1 OOS 45%: in-sample splits of this strength typically halve OOS;
  the H1-low leg is 1 of 17 features tested (multiplicity).
- Post-fee 55%: the 0.521% avg-move bar is real; BEAT's moves often
  clear it, but the MEXC schedule may not be 0/0.
- Batch 35%: literature backs the families, NOT incremental value over
  our existing features — that's the actual bar.
- OFI 50%: strongest replicated result (R²=65%) but quote-level; our
  trade-tape-only version is the 32% cousin.
- Braid 10%: knot-family prior, measured anyway (cheap).

## REPO ARTIFACTS PER PHASE

- 0a → MEXC-FEES-VERIFIED.md
- 0b → scripts/oos-validate-x1.py + OOS-X1-FINDINGS.md
- 1a → extend FEE-AWARE-BACKTEST-FINDINGS.md (X1 section)
- 2 → scripts/topology-feature-batch.py + TOPOLOGY-FEATURE-BATCH-FINDINGS.md
- 3 → scripts/ofi-extractor.py + OFI-FINDINGS.md
- 4 → extend topology-syllabus-sweep.py (madogram/Higuchi/Takens-classifier)
- 5 → extend topology-syllabus-sweep.py (braid branch)
- Every phase: USER-IDEAS-LOG note, SESSION-LOG entry, commit + push,
  ad-hoc hermes-verify script (numeric, not regex), repo clean at end.
