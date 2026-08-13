# CONTINUATION-20260813.md — resume point for the crvusdt research program

> Read this first, then get started. Repo: /home/liebert511/crvusdt (private,
> github.com/harshgounder/crvusdt). HEAD: 63decaf, clean, local == origin.

## WHERE WE ARE (2026-08-13, ~02:30 IST)

The topology arc (ideas #18-19) is COMPLETE. The quantum lane (ideas #24-26)
is FULLY MEASURED and CLOSED. Phase 3 OFI is the only in-progress phase —
pipeline built, verdict time-gated on tape accumulation.

## THE VALIDATED EDGE (what survived every gate)

1. **ALL-DOWN+UP-VOL 55.3% OOS** (n=608, 3/3 fresh coins BICO/HOME/BEAT,
   never touched in discovery) — the lab's ONLY 5m pattern that survived
   true OOS. Baseline was 50.0% (coin flip). +10.6% relative edge at 1:1.
2. **Venue-selected**: Lighter 0/0 +0.086%/tr (55.5%), USDC-M maker-taker
   +0.046% (54.5%), HL maker-taker +0.026% (53.5%). USDT-M taker DEAD
   (−0.014%). MEXC OUT (no-KYC rule).
3. **Sub-second (CRV-only, tape is CRV-only)**: queue imbalance top-1
   1.08-1.18x next-trade (CI99 excludes base, monotone; L2-driven 1.18x,
   trade-driven 1.08x), TROUGH×QI interaction 1.09x when imb>med.
   NOT tradeable at 5m — execution-timing features.

## THE HONEST KILLS (evidence-backed, do not revisit without new evidence)

- X1 composite (ALL-DOWN×LOW-H1): 1.16x in-sample → DEAD OOS (JST −3.8pp)
- Phase 2 feature batch: 12/12 KILLED (walk-forward is the killer gate)
- Knot + 4-strand braid: dead twice (math reason: invariant of closure)
- Quantum phase M6: FALSIFIED (classical softmax beats it, dLL −0.060)
- Power-law 1.21: REJECTED (Weibull wins, Clauset GOF p=0.000)
- Crest=sell: FALSIFIED (crest→buy 1.05x)
- Trough=buy cross-coin: DEAD (0/3 with embargo — lookahead contamination)
- V-SHAPE, ALL-UP, overshoot law, burst-end→5m: all dead
- Multivariate Hawkes 2x2: DEGENERATE (bounds hit, do not use)
- Univariate Hawkes: CONFIRMED (branching 0.478/0.455, sub-second
  excitation, half-life ~14ms) — mechanism, not signal

## PHASE 3 OFI — IN PROGRESS (the only active phase)

- Recorder upgraded: u/U seq ids + 60s full-book snaps + on_open anchor
  per reconnect. EXACT OFI computable on fresh tape only.
- APPROX mode structurally invalid on unanchored tape (measured +0.18
  artifact, NOT shipped). Stale-csv bug fixed (lie by inheritance).
- Pre-registered ALL_DOWN*zOFI60 interaction spec FROZEN (60s accum,
  1d z-hist, 6bp cost, 5m embargo, 4-fold gate). Harness:
  scripts/ofi-interaction.py — fires at 20h anchored tape.
- Research: DEEP (98.2, 244 cites) — CKS R²=65% is 10s price-impact,
  NOT 5m forecast. Trade imbalance alone = 32% cousin.
- Tape state (last check 08-13 08:06): 485 snaps, 8.3h anchored span.
  20h harness threshold: ~11.7h to go. 2wk verdict: ~328h to go.
- Nightly cron `ofi-nightly-extract` 02:00 IST → telegram DM
  (extract + report honestly; fires interaction harness when tape matures).

## PARALLEL SESSION NOTE

Session 20260810_102506 ran the full quantum ranked suite autonomously
(extrema W-sweep × folds × regime × burst × embargo, queue imbalance,
M5-vs-M6, power-law, directional-change, hawkes) + 4 ultra8x research
reports (queue-imb, DC, mv-Hawkes, quantum). Committed eba9c94/a4ad692/
63decaf. Its synthesis: results/quantum-suite/QUANTUM-SUITE-SYNTHESIS.md.
Frontier per its ranking: Trough(W=16)×QI composite, Hawkes intensity
as burst-timing, DC as event ledger. NOTE: a duplicate
quantum-suite-hawkes.py run was found stuck (7h, 99% CPU) and killed
2026-08-13 08:10 — the script is deterministic and its verdict was
already committed; do not re-run it.

## NEXT ACTIONS (ranked)

1. **Wait on p3** — tape accumulates; cron pings nightly. When the 20h
   harness fires: ALL_DOWN*zOFI60 interaction = first real EXACT OFI
   numbers. 2wk verdict = the gate.
2. **User's call**: paper-trade the 55.3% baseline on Lighter/USDC-M
   (S3 shelved item) while OFI cooks. Needs user decision.
3. **p4 roughness** (madogram/Higuchi, Takens classifier): DEPRIORITIZED
   — lower prior than the batch that died. Skip unless OFI changes
   the picture.
4. **p6 shelved**: S1/S2 Hawkes steps 2-3 (multivariate now DEGENERATE —
   dead), S5 DL on order flow (needs weeks of tape).
5. **Generality test** (when OFI verdict lands): replicate the recorder
   on BICO/HOME/BEAT to test if the sub-second signals are CRV-only.

## CONVENTIONS (non-negotiable)

- USER-IDEAS-LOG.md: every user idea VERBATIM + action + result, append-only.
- One findings doc per phase; SESSION-LOG per day; commit + push per phase.
- Verification culture: ad-hoc /tmp/hermes-verify-*.py, run FRESH in-turn,
  independently recompute claims from raw data, then delete. Hash-pin
  assertions. Background for ripser-heavy (8 coin-builds = 10-12 min).
- Honest verdicts: overclaims = lies, unlabeled estimates = lies,
  summary-without-table = lies. Kill criteria trigger without sunk cost.
- No AI-smell: no em dashes, no AI-tell words (delve, leverage, robust...).
- Fish shell: no &&, use ;. pip broken — use .venv/bin/python.
- Repo must end clean: git status empty, local == origin.
- mnemosyne_remember (importance 0.8, global, source=fact, veracity=tool)
  after each phase.

## FILES MAP

- TOPOLOGY-NEXT-PLAN.md — the sequential plan (Phases 0-6)
- FEATURE-BATCH-FINDINGS.md — Phase 2 (12/12 killed, rechecked)
- OFI-EXTRACTOR-FINDINGS.md — Phase 3 pipeline
- OFI-RESEARCH-SYNTHESIS.md — DEEP report + pre-registered spec
- SCHRODINGER-TRADE-FINDINGS.md — ideas #24-26 (3 self-review catches)
- TWO-STATE-SOFTMAX-FINDINGS.md — the honest baseline
- QUANTUM-TRADE-RESEARCH-SYNTHESIS.md — MINED report verdict
- BRAID-4STRAND-FINDINGS.md — Phase 5 (3/3 killed)
- results/quantum-suite/QUANTUM-SUITE-SYNTHESIS.md — parallel session's
  full suite verdicts
- scripts/: ofi-extractor.py, ofi-interaction.py, two-state-softmax.py,
  schrodinger-trade.py, braid-4strand.py, feature-batch.py, fee-engine-
  venues.py, oos-validate-x1.py, topology-syllabus-sweep.py, l2-recorder.py
- data/live/: trades/, l2/, snaps/, ofi/ (gitignored tape, growing)
