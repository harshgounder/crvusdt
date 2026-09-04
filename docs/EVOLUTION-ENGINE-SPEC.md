# EVO-CRV: self-evolving CRVUSDT algo engine (design)

> Status: DRAFT v0.1 for Ayush, 2026-09-04.
> Context: companion to the crvusdt analysis project (01-09). The repo under
> evolution is the local mirror at ~/projects/crvusdt-analysis/repo of
> github.com/harshgounder/crvusdt (Harsh's private CRVUSDT quant lab).
> Read 09-self-improvement-merge.md first: EVO-CRV is the stronger version of
> that proposal (full code mutation, not just weight adaptation).

## 1. What this is, and the three truths you must accept first

EVO-CRV is a closed loop:

```
  LLM agent (fixed model) writes and modifies strategy/engine CODE
        |
        v
  Frozen deterministic GATE judges the mutation (backtest + tests)
        |
        v
  Append-only LEDGER records: what changed, what benefit was claimed
  BEFORE the run, what actually happened, verdict, cause
        |
        v
  Adopted mutations commit to the lineage; rejected ones enter the
  do-not-readd watchlist with a cause
```

The user constraint ("it can't change the LLM model") is the easy part. The
design stands on three harder truths:

1. **The evaluator must be OUTSIDE the mutation boundary.** If the agent can
   edit zoo-edge-gate.py, the fee model, the data loader, or the registry's
   frozen rows, it will learn to make the test pass instead of finding edge.
   That is not a risk, it is a certainty. The gate and the data are
   hash-pinned and the agent never gets write access to them. This is the ONE
   line that does not move, or the whole thing becomes self-deception with
   extra steps.

2. **The base rate is hostile.** The monster hunt swept 2,874 indicator cells
   through a hostile funnel and adopted ZERO monsters (74 artifacts killed
   honestly). An LLM proposing code mutations is a far bigger search space
   than 2,874 fixed cells, so almost every mutation MUST be rejected. A
   correctly working EVO-CRV is mostly a high-bar rejection machine. The
   success metric is "zero artifacts adopted and every rejection logged with a
   cause", NOT "it found an edge this week". If you judge it by discoveries,
   you will tune it into an overfit machine within a month.

3. **crvusdt is Harsh's repo and his live loop runs on his host.** EVO-CRV
   runs against OUR mirror (the writable copy), and anything that deserves to
   reach the live paper loop ships as a PR through the repo's normal rules
   (registry criteria, frozen params, human merge). We cannot and should not
   hot-wire autonomous mutation into his box. Full autonomy lives in the
   research/backtest layer of the mirror; promotion to live stays gated.

## 2. Why the earlier attempts are not this

- PR #1 (review-kiki-20260903): a static audit. Findings, no loop.
- PR #2 (self-improvement-merge): read-only thermometer
  (paper-selfimprove-report.py) + a proposal. Changes nothing by itself.
- Kiki Engine v2 (our paper-trading engine): HAS the loop discipline
  (candidates.md, flag-gated A/B, split windows, do-not-readd, shadow lab),
  but mutations are human-written and param/flag level, and the ledger lives
  in markdown notes.
- Sep 3 delegation fan-out: 20 subagents, 19 dead on infra (deepseek quota
  block + slow glm upstream). Lesson: the orchestrator must degrade to solo
  and must not depend on one model being healthy.

EVO-CRV's delta: the MUTATOR is the LLM writing real diffs to strategy and
engine code, the GATE is automated and frozen, the LEDGER is machine-readable
and pre-registered, and the whole cycle is repeatable on demand or on a
budgeted cron.

## 3. Architecture

```
                        +---------------------+
                        |   ORCHESTRATOR      |  picks next brief from gap list,
                        |   (Hermes session   |  enforces budget, kill switch
                        |    or script)       |
                        +----------+----------+
                                   |
              propose (write brief) v
   +---------------------+   +---------------------+
   |  BRIEF              |   |  GENOME             |  mutable: scripts/**, docs/
   |  hypothesis +       |-->|  git lineage branch |  new modules, registry
   |  expected benefit   |   |  at repo mirror     |  candidate proposals
   |  BEFORE run         |   +---------------------+
   +---------------------+             ^
              |                        | diff
              v                        |
   +---------------------+   +---------------------+
   |  MUTATOR (LLM)      |   |  GATE (frozen)      |  boundary check, smoke,
   |  writes code diff   |-->|  hash-pinned        |  lint/no-em-dash, A/B OOS
   |  in sandbox branch  |   |  evaluator + data   |  both windows, hostile pass
   +---------------------+   +---------------------+
              |                        |
              |  gate result           | verdict ADOPT / REJECT / ARTIFACT
              v                        v
   +---------------------+   +---------------------+
   |  LEDGER (append-    |<--|  commit to lineage  |  adopted only
   |  only, machine-     |   |  branch + evidence  |
   |  readable)          |   +---------------------+
   +---------------------+
```

Components:

- GENOME: the code under evolution. Version = git commit. A mutation is a
  diff against the current lineage HEAD. Genome scope is explicit per
  mutation class (section 5). Never: evaluator scripts, data/, registry
  frozen rows, live order execution paths without human PR.
- FITNESS: the frozen gate. Deterministic, hash-pinned, runs on committed
  data snapshots with the SAME engine the registry trusts (zoo simulate(),
  11-fold walk-forward, 0.05%/side fee, trade-weighted aggregation).
- MUTATOR: the LLM in a limited role. Reads the brief, reads allowed files,
  writes the diff. It is not asked to judge its own work, ever.
- GATE: a deterministic pipeline (section 6). Binary pass/fail plus an
  evidence bundle saved with the ledger row.
- LEDGER: append-only JSONL + per-mutation notes (section 7).
- ORCHESTRATOR: chooses what to mutate next (from the gap list), runs the
  cycle, enforces budgets and the kill switch, writes the ledger, commits.

## 4. Mutation lifecycle (state machine)

One mutation is one cycle:

```
DRAFT      brief written: class, hypothesis, expected benefit, files in scope,
           gate commands, kill condition. Timestamped. NOT yet run.
  |
  v
DIFFING    mutator writes the code change on an evolution branch. Sandbox
           only. No writes to data, gate, or ledger during this state.
  |
  v
GATING     deterministic pipeline runs (section 6). Anything fails -> REJECT
           with the failing stage recorded. No human in the loop here.
  |
  v
VERDICT    ADOPT   : A/B won in both windows (or class rule met) + hostile
                     pass clean -> commit to lineage with evidence bundle.
           REJECT  : failed a gate stage. Cause recorded.
           ARTIFACT: passed gates but hostile pass shows the gain is a
                     measurement bug (lookahead, fee undercount, stale data,
                     mislabeled bars). Cause recorded. This is the taxonomy
                     from the monster hunt; reuse it verbatim.
           SHELVED : valid idea, evidence too thin (n too small). Watchlist.
  |
  v
LEDGER     row appended (JSONL). Notes dir written. Commit.
  |
  v
NEXT       orchestrator picks next brief or stops (budget exhausted).
```

Rules on the loop itself:
- Budget: max N mutations per cycle (default 3), max M cycles per day
  (default 2). Kill switch: any cycle that produces 3 consecutive ARTIFACTs
  stops and asks a human. No infinite retry.
- One mutation at a time against lineage HEAD. No parallel mutations of the
  same genome (serialize), because parallel edits of one codebase invalidate
  each other's A/B baselines.
- Pre-registration is mandatory: the ledger row's hypothesis and expected
  benefit fields are written BEFORE the gate runs. Post-hoc rationalization
  is not allowed to enter those fields.
- If the infra model is unhealthy (quota block, slow upstream), the
  orchestrator degrades: fewer mutations, or solo mode, or it stops and says
  so. It never fakes a run (see Sep 3 fan-out lesson).
- HUMAN REVIEW TIER: any mutation whose class is A, B, or C (new strategy,
  engine logic behind a flag, bug fix) is BIG. A BIG mutation that passes the
  gate is NOT committed until a human approves it in reviews.jsonl. Only
  class D (throwaway research) and E (docs) may auto-commit on gate pass.
  Anything touching the live connector, the registry frozen rows, or the
  evaluator is never mutated at all (frozen set), so it needs no rule here.
- TEN-EVOLUTION CHECKPOINT: after every 10 evolutions (ledger rows reaching a
  verdict), the orchestrator HARD-STOPS. Evolution 11 does not start until a
  human has reviewed every one of the 10 (an APPROVE or CONFIRM entry per id
  in reviews.jsonl). The checkpoint is enforced by tools/checkpoint.py, which
  exits BLOCK until the batch is fully reviewed. This is a wall, not a
  suggestion: the orchestrator refuses to propose mutation 11 while
  checkpoint.py reports BLOCK.

## 5. Mutation classes (what may be touched and how it is judged)

| Class | What the diff may change | Gate to pass | Promotion path |
|---|---|---|---|
| A: new strategy module | A new additive module exposing zoo-style masks (entry/exit on o/h/l/c/v arrays). No edits to existing strategy code. | smoke + zoo OOS (11-fold, folds 1-8 tw_net > 0, >= 20 trades) + hostile pass | Registry entry proposal -> PR |
| B: engine logic change behind flag | paper-signal-engine.py logic gated by a NEW flag, default off. Existing behavior unchanged when flag off. | smoke (9 tests) + A/B both split windows + dose-response where a knob exists | Flag on in mirror book -> PR after evidence |
| C: bug fix (engine/connector) | Reproduction test written FIRST (fails), then minimal fix. No unrelated behavior change. | full test suite (9 engine + 26 connector) + repro test green + no regressions | PR with repro test |
| D: research/exploration code | New throwaway analysis scripts under research/. Never touches live path or data/ | style + no data mutation + no em dashes | none (may feed class A briefs) |
| E: docs / ledger hygiene | Docs, notes, briefs, README | lint (no em dashes) | commit |

NEVER (frozen, hash-pinned, outside all classes):
- scripts/zoo-edge-gate.py, scripts/zoo-walk-forward.py, fee model, any
  evaluator or gate script
- data/** (committed snapshots are evidence; new data only via the fetch
  pipeline with its own verification)
- MONSTER-REGISTRY.md frozen rows (params, evidence, cadence). New evidence =
  new candidate entry proposal, never an in-place edit of a frozen row.
- .git history, the ledger, this design doc's boundary section
- Live order execution paths (testnet-connector.py risk code) without a human
  PR through Harsh's flow

## 6. The gate pipeline (deterministic, in order)

```
G1 BOUNDARY   diff touches only files allowed for its class. Fail = instant
              REJECT (no compute wasted).
G2 SMOKE      class-relevant test suite runs green on the mutated branch.
G3 STYLE      no em dashes, no AI-tell filler words (full word list lives
              in tools/g3_style.py), imports stdlib-or-declared.
G4 A/B OOS    baseline (lineage HEAD) vs mutant, same engine, same data:
              - walk-forward 11 folds, folds 1-8 trade-weighted net > 0 and
                >= 20 trades for class A (registry criteria)
              - FILL REALISM (red-team requirement 09-04): every zoo/registry
                number inherits same-bar-close fill optimism
                (strategy-zoo.py:153-177 via zoo-walk-forward.py:80-82 and
                zoo-edge-gate.py:96-102). Before ANY class-A candidate is
                judged "beats registry", the gate MUST also run next-bar-open
                fills as a second lens, or the loop optimizes into the same
                optimism the paper loop falsified (BASE -0.43%/trade live
                vs glowing backtests). A candidate that wins only on
                same-bar-close fills is REJECTED with cause=fill-optimism.
              - both split windows for class B (early + hostile tail, Kiki
                v2 rule: a single-window winner is a loser in costume)
              - dose-response when the mutation exposes a knob: monotone
                improvement across knob values, not one magic point
G5 HOSTILE    adversarial second pass, run by a different role than the
              mutator: re-check fee handling (0.05%/side, not per round
              trip), timestamp alignment, bar labeling (the 5m-vs-1h bug),
              lookahead (closed bars only), data staleness. Any hit =
              ARTIFACT verdict, not ADOPT.
G6 EVIDENCE   bundle saved: commands, stdout tail, result CSVs, diff stat,
              gate hashes. Attached to the ledger row.
```

Gate hash-pinning: on every run, the gate scripts and the data files are
hashed and the hashes are compared against pinned values in
evolution/gate-hashes.json. Mismatch = the gate refuses to run and the
orchestrator alerts a human. This is the enforcement of truth #1, and it is
mechanical, not a promise.

## 7. Ledger schema

Append-only JSONL at evolution/ledger.jsonl in the analysis project (NOT in
the repo mirror, so the ledger can never be confused with repo docs). One row
per mutation, one notes file per mutation at evolution/mutations/NNN-slug.md.

Row fields (all required):

```
{
  "id": "EVO-0001",
  "ts": "2026-09-04T12:00:00+05:30",
  "class": "A",
  "slug": "wr14-ema-regime-filter",
  "hypothesis": "one sentence, the mechanism being tested",
  "expected_benefit": "quantified claim written BEFORE the run, e.g. folds
      1-8 tw_net +12.1% -> +14% or higher with the filter",
  "files": ["scripts/evo_wr14_ema.py"],
  "diff_stat": {"insertions": 87, "deletions": 0},
  "parent_commit": "296ae80",
  "gate": {"g1": "PASS", "g2": "PASS", "g3": "PASS",
           "g4": {"folds1_8_tw_net": 11.2, "trades": 218, "windows": "W"},
           "g5": "CLEAN"},
  "verdict": "ADOPT" | "REJECT" | "ARTIFACT" | "SHELVED",
  "cause": "required for non-ADOPT; short, specific, reusable",
  "evidence_bundle": "evolution/mutations/0001/evidence.md",
  "commit": "abc1234 (ADOPT only)",
  "reopened_from": null
}
```

The notes file (evolution/mutations/NNN-slug.md) is the human-readable
version: what changed, why, the claimed benefit, the measured truth, the
verdict, and (for ARTIFACT) which taxonomy bucket it fell into. This IS the
"takes notes of what it changed and how it will benefit" requirement, with the
benefit claim locked in before the measurement so the notes cannot lie by
hindsight.

## 8. Reuse map (do not rebuild what exists)

| Need | Existing asset | Use |
|---|---|---|
| OOS gate | zoo-edge-gate.py + MONSTER-REGISTRY entry rules | the fitness function for class A |
| Strategy engine | strategy-zoo.py simulate(), masks per edge | the A/B harness for class B |
| Fee model | 0.05%/side, fee-aware backtests | frozen, part of gate hash |
| Artifact taxonomy | MONSTER-HUNT-PLAN.md funnel stages, hostile verification | verdict causes (G5) |
| Do-not-readd | MONSTER-REGISTRY watchlist + Kiki v2 rejected log | REJECT/ARTIFACT cause list, reopen only with new evidence |
| Split-window rule | Kiki engine v2 (both windows + dose-response) | G4 for class B |
| Test suite | test-paper-signal-engine.py (9), test-testnet-connector.py (26) | G2 |
| Engine/book | paper-signal-engine.py + data/paper/*.jsonl | live evidence feed (read-only) |

Gaps that must be BUILT (do not exist):
- evolution/ ledger + gate-hash pinning + boundary checker (G1)
- sandbox branch workflow on the mirror
- local data bridge: several gate scripts hardcode
  /home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz which
  does not exist on this box. The mirror has klines-1h-400d.csv.gz WITHOUT
  the openTime column. Building G4 locally therefore needs a fetched 400d 1h
  klines file with openTime (Binance public data-api.binance.vision, same
  source the Kiki engine uses) OR a port of the gate to the mirror data.
  This is Phase 2 work, not a blocker for Phase 0/1.
- hostile-pass role (G5) as a distinct prompt/role from the mutator

## 9. File layout

```
~/projects/crvusdt-analysis/
  evolution/                  <- EVO-CRV lives here (analysis project side)
    ledger.jsonl              <- append-only
    reviews.jsonl             <- append-only human review log (BIG + batches)
    gate-hashes.json          <- pinned hashes of evaluator + data
    briefs/                   <- next-candidate briefs (pre-registered)
    mutations/NNN-slug.md     <- per-mutation notes + evidence bundles
    gap-list.md               <- what to try next (decay, bugs, MFE/MAE feed)
    orchestrator.sh           <- thin cycle driver (script-only for cron)
    README.md
  repo/                       <- the mirror (genome, unchanged)
```

The mirror repo stays a clean mirror of Harsh's repo plus evolution branches
(named evolution/EVO-NNN-slug). Nothing EVO-CRV writes ever touches origin/main
directly. Promotion = PR, exactly like PR #1 and #2.

## 10. Phased build plan

Phase 0 (foundation, no LLM mutation yet):
- Create evolution/ layout, ledger.jsonl with schema, gate-hashes.json
  (hash zoo-edge-gate.py, strategy-zoo.py, the klines data files present).
- Write boundary checker (G1): parse a git diff, allow/deny by class rules.
- Write style checker (G3): no em dashes, no AI-tell words.
- Verify: run G1+G3 against PR #1 and PR #2 diffs as fixtures (expected:
  allowed classes only, one em-dash violation caught in older docs if any).

Phase 1 (first real mutation class, D + E only):
- Wire the orchestrator to run a class D brief: mutator writes a throwaway
  analysis script, gate runs style + boundary + no-data-mutation, ledger row
  written, commit to an evolution branch.
- Verify: one full cycle end to end produces a ledger row and a commit; a
  deliberately bad mutation (touches data/) is REJECTED at G1.
- Implement reviews.jsonl + tools/checkpoint.py (ten-evolution wall) and the
  BIG-class human-approval flow: simulate 10 class D/E rows, show
  checkpoint.py BLOCKs mutation 11 until the batch is reviewed, then
  unblocks after the human CONFIRMs each id.

Phase 2 (the real gate, class A):
- Local data bridge: fetch 400d 1h klines WITH openTime via Binance public
  data API, verify against committed mirror data (bar count, first/last ts),
  pin hash.
- Port or point zoo-edge-gate.py at the local file (a thin wrapper, never an
  edit to the original evaluator).
- Run the registry's four monsters through the local gate: expected results
  must reproduce M-01..M-04 evidence (+8.9/+10.9/+10.5/+12.1 tw_net) before
  any mutation is trusted. This is the calibration step: if the local gate
  cannot reproduce the registry numbers, it is not fit to judge anything.
- Verify: calibration table matches registry within noise.

Phase 3 (full autonomy on the mirror):
- Class A briefs from gap-list.md (e.g. regime filter variants of the four
  edges, additive exit ideas that MFE/MAE logging suggests once the book has
  40+ rows).
- Orchestrator runs cycle DRAFT -> DIFFING -> GATING -> VERDICT -> LEDGER
  on demand; budget 3 mutations per cycle.
- BIG classes (A/B/C) stop at PENDING-HUMAN after the gate: no commit until
  an APPROVE lands in reviews.jsonl. Class D/E auto-commit.
- The ten-evolution wall applies to ALL classes: every 10 ledger rows the
  orchestrator stops and checkpoint.py BLOCKs until the batch is CONFIRMed.
- ADOPTs accumulate on evolution branches; every ~5 ADOPTs, bundle them into
  one PR for Harsh with the evidence bundle attached.
- Verify: 10-cycle dry run on a frozen lineage produces expected
  reject/artifact mix, ZERO changes to gate/data/registry, checkpoint BLOCKs
  at 10 until human review, and a BIG-class ADOPT without an APPROVE is never
  committed.

Phase 4 (cadence + supervision):
- Optional cron (agent-mode, with the no_agent lesson from kiki-lab-tick in
  mind: agent-mode crons on this gateway can hang on slow upstreams, so the
  cron must be script-only and the script must fail loudly instead of
  waiting; real mutation cycles stay on-demand supervised runs).
- Monthly: reconcile EVO-CRV ledger against MONSTER-REGISTRY re-test cadence.
- Optional: same engine pointed at Kiki Engine v2 (the design is engine
  agnostic; crvusdt is the first target).

## 11. Risks and honest expectations

1. Overfitting remains the #1 risk even with the gate. The gate raises the
   bar; it does not remove selection pressure. Every ADOPTED mutation must
   also survive the live paper book (2-4 weeks per promotion) before it means
   anything.
2. The likely early output is mostly REJECTs and ARTIFACTs. That is the
   system working. Do not tune the gate down because it is boring.
3. Gate scripts hardcode /home/liebert511 paths. Phase 2 calibration is the
   moment this bites; budget for it.
4. The 400d window is ONE coin in ONE mostly-downtrend regime (the external
   review's core critique). EVO-CRV can find micro-edges in that window that
   do not generalize. The registry's frozen-param rule and the live-book
   confirmation are the only antidotes; there is no statistical substitute.
5. Harsh owns the repo and the live loop. EVO-CRV proposals are PRs. If he
   says no to the whole idea, the engine still has value as a local research
   tool on the mirror, but it will not touch the live book.
6. Self-modification of the GATE is the one forbidden move. If a future
   version of this document ever lets the agent edit its own evaluator, burn
   the document. (See truth #1.)

## 12. Open questions

For Ayush:
1. Target repo confirmed as crvusdt mirror? Or also Kiki Engine v2 once the
   engine proves out?
2. Autonomy ceiling: full mutation autonomy on the mirror with PR promotion
   to Harsh (recommended), or human approve before every gate run?
3. Budget: how many mutations per week are you willing to supervise?

For Harsh (whenever PRs start flowing):
1. Will he accept LLM-authored strategy modules as registry candidates, or
   does opencode authorship stay mandatory for source?
2. Is the demo paper loop the final judge for promotions, or does he want a
   second shadow book first (like Kiki v2's engine-lab)?
