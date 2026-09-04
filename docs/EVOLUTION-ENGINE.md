# EVO-CRV: self-evolving engine for crvusdt (design brief)

> Status: proposal brief from Ayush's side, 2026-09-04. Phase 0 (safety
> tooling) and Phase 1 (first supervised mutation cycle) are done on Ayush's
> host. This doc is the design plus the current state. The full spec lives
> beside it at docs/EVOLUTION-ENGINE-SPEC.md. Nothing in this PR
> changes live code or strategy params.

## 1. What this is

EVO-CRV is a closed loop that improves the quant code without weakening the
anti-overfit discipline this repo already has:

```
  LLM writes a code diff (the mutator, fixed model, limited role)
        |
        v
  Frozen deterministic gate judges it (backtests, tests, hostile pass)
        |
        v
  Append-only ledger records: hypothesis BEFORE the run, what changed,
  what was measured, verdict, cause
        |
        v
  Adopted work commits to an evolution branch; anything worth the live
  loop ships here as a normal PR for human merge
```

The model never grades its own homework. The gate is deterministic and
hash-pinned, and it lives outside what the mutator is allowed to touch.

## 2. Safety rails (the load-bearing part)

1. **Frozen evaluator.** The gate scripts (zoo-edge-gate, zoo walk-forward,
   strategy-zoo, indicator screen), the fee model, the data snapshots, and
   the registry's frozen rows are never mutated. Hashes are pinned and the
   gate refuses to run on mismatch.
2. **Human review for big changes.** New strategy modules (class A), engine
   logic changes (class B), and bug fixes (class C) stop at PENDING-HUMAN
   after passing the gate. Nothing commits until a human approves. Only
   throwaway research scripts (class D) and docs (class E) auto-commit.
3. **Ten-evolution wall.** Every 10 evolutions the loop hard-stops.
   Evolution 11 does not start until a human has reviewed all 10. This is
   enforced by a script, not by convention.
4. **PR promotion.** This repo and the live paper loop stay yours. Evolution
   work happens on Ayush's mirror; anything that deserves the live loop
   arrives as a PR through the normal flow (registry criteria, frozen
   params, human merge). No autonomous changes to live trading paths, ever.
5. **Rejections are the product.** The monster hunt swept 2,874 cells and
   adopted zero monsters. A healthy EVO-CRV mostly rejects with causes. The
   metric is zero artifacts adopted, not discoveries per week.

## 3. Mutation classes

| Class | May change | Gate | Commit rule |
|---|---|---|---|
| A: new strategy module | new additive module only | 11-fold OOS, folds 1-8 tw_net > 0, 20+ trades, hostile pass | human approve |
| B: engine logic behind flag | engine file + its tests, default-off flag | smoke + both split windows + dose-response | human approve |
| C: bug fix | engine/connector + tests, repro test first | full suites + repro green | human approve |
| D: research script | new files under research/ only | boundary + style, read-only | auto |
| E: docs | markdown only | style (no em dashes) | auto |

## 4. Current state

- Phase 0 tooling (boundary checker, style checker, hash pinning,
  append-only ledger, review log, ten-evolution checkpoint, cycle driver)
  is built and tested on Ayush's host, including negative tests (a
  simulated touch of `data/` fails the gate, a direct ADOPT of a big class
  is refused by the ledger schema).
- EVO-0001 (first real mutation, class D) is PR #3 on this repo:
  `research/paper-book-exit-audit.py`, a read-only readout that breaks the
  committed paper book's exits down by (strategy, variant, reason): 251
  exits at the 09-03 snapshot it ran on, 253 exits at the 09-04 snapshot
  (512 rows, 259 entries, 6 open implied).
  Finding: BASE exits win 71.8%, HARD/ATR stops read 0% by construction
  (they are stop outs; loss control is the right lens, not winrate),
  TIME-STOP is positive only on wr14 (n=17, +0.045). So exit shaping is
  evidence-backed only for wr14 TIME-STOP vs BASE, and only after 20+
  settled rows per cell.
- Open PRs from Ayush's side: #1 (external review findings), #2
  (self-improvement brief + read-only report tool), #3 (EVO-0001 script).

## 5. What this asks of you (Harsh)

1. Read this design and say whether the engine direction is welcome here.
2. Merge or close PRs #1-3 at your judgment; each stands alone.
3. Two questions for later, not now: (a) would you accept LLM-authored
   strategy modules as registry candidates if they pass the full OOS gate,
   or does opencode authorship stay mandatory for source? (b) is the demo
   paper loop the final judge for promotions, or do you want a second
   shadow book first?
4. The full ledger, gate tools, and per-mutation evidence bundles live on
   Ayush's host and can be shared on request. If you want them versioned
   here, say so and they will arrive as a follow-up docs PR.

## 6. Non-goals

- No changes to registry frozen params, the fee model, or live order
  execution paths in this proposal.
- No tuning on the live curve, no per-fold refit, no threshold searches.
- No claim that this finds edge on a schedule. It is a rejection machine
  with good notes until evidence says otherwise.
