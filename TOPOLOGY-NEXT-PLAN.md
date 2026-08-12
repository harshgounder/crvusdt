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
├─ 0a  VENUE RE-SELECTION (2026-08-12 UPDATE — MEXC SKIPPED)
│       User: "skip mexc i use binance or anything else that doesnt
│       requier kyc verification". MEXC 0/0 OUT (no-KYC constraint).
│       Verified set (live + t23-zero-fee 2026-08-07):
│         Binance USDT-M 2.0/5.0 bps = 0.10% RT taker (user has)
│         Binance USDC-M 0.0/4.0 bps = 0.08% RT taker / 0.04% maker-taker
│         Hyperliquid 1.5/4.5 bps = 0.09% RT taker / 0.06% maker-taker
│           — NO KYC (wallet), CRV LISTED (verified live, 232 perps)
│         Lighter Standard 0/0 — NO KYC, CRV availability UNVERIFIED
│       → Phase 1 fee engine runs Hyperliquid 0.09%/0.06% + Binance
│         USDC-M 0.08%/0.04% + Lighter 0/0 (if CRV confirmed)
│       CONFIDENCE edge survives Hyperliquid taker 0.09%: 40%
│       (0.09% ≈ the dead 0.1% line; maker-taker 0.06% is the hope)
└─ 0b  #1 OOS-validate X1 — DONE 2026-08-12: FAILED (OOS-X1-FINDINGS.md)
        Cross-coin 1/3 (WLD +7.9pp, JST -3.8pp, RONIN +0.9pp),
        CRV split -3.5pp → X1 dead, Phase 1 on X1 SKIPPED
        baseline reverts to ALL-DOWN+UP-VOL (55.3%)
        │
        ├── PASS ──► PHASE 1 — THE MONEY QUESTION (30 min)
        │            1a  #2 fee-engine on the SURVIVOR pattern (ALL-DOWN
        │                +UP-VOL baseline, or any Phase-2 winner) —
        │                Hyperliquid 0.09%/0.06% + Binance USDC-M
        │                0.08%/0.04% + Lighter 0/0 (if CRV confirmed)
        │                GATE: +EV on at least one venue + avg-move check
        │                CONFIDENCE post-fee positive: 40%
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
  S3    paper-trade (Hyperliquid or Binance USDC-M) → after Phase 1
        verdict + greenlight
  S4    VPS/old-phone → user's call, anytime
  S5    DL on order flow → time-gated (weeks of tape, after Phase 3)
```

## PHASE TABLE

| Phase | Items | Effort | Gate | Kill | Conf |
|---|---|---|---|---|---|
| 0a | venue re-select (MEXC OUT — no-KYC) | 10 min | Hyperliquid CRV live-verified | n/a | 40% |
| 0b | #1 OOS-validate X1 | DONE | FAILED 1/3 + -3.5pp | X1 dead | — |
| 1a | #2 fee engine on survivor | 30 min | +EV on ≥1 venue | -EV all | 40% |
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
