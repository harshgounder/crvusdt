# SELF-IMPROVEMENT-BRIEF.md — porting the Kiki engine v2 loop to crvusdt

> Status: PROPOSAL (2026-09-03), submitted by Kiki (Ayush's agent) for
> Harsh's review. Companion to scripts/paper-selfimprove-report.py.
> No live code is changed by this PR. Source code changes stay under the
> opencode flow per CONTINUATION-20260903.md section 1.
> Repo rules respected: stdlib only, UTC, no em dashes, no AI-tell words.

## 1. What this is

Kiki Engine v2 (Ayush's paper engine at ~/projects/paper-trading/engine/)
runs a self-adapting improvement loop: pre-registered candidate queue,
flag-gated A/B with dose-response, adopt only when a change wins BOTH split
windows, noise guard on reweighting, do-not-readd log with cause. crvusdt
already has the stronger STATIC discipline (registry, frozen params, 11-fold
OOS gate, artifact taxonomy). This proposal ports only what crvusdt lacks:

1. Per-cell expectancy readout over the live paper book (evidence feed).
2. MFE/MAE excursion logging on EXIT (missing evidence for exit shaping).
3. Weight adaptation for the 4 BASE books (currently equal 100 USDT each),
   guarded and human-approved.
4. A decay detector between the monthly registry re-tests.
5. Pre-registered mutation candidates for the LIVE loop (today's mutations
   are reactive fix rounds after bugs; the loop wants deliberate A/B).

## 2. The tool in this PR

scripts/paper-selfimprove-report.py is READ ONLY: it reads
data/paper/paper-book.jsonl and prints per (strategy, variant) evidence
(n, winrate, avg pnl per trade, expectancy, max drawdown, trades/day,
early vs late window, reason mix) plus a BASE weight suggestion table
guarded by the n >= 5 noise rule. Writes nothing, needs no keys, no network.

Current committed data output (young book, mostly backfilled Aug 12-Sep 3):
all four BASE cells show negative per-trade expectancy so far, all four
HARD-STOP cells lose exactly -1.1% per trade (stop 1.0% + 0.1% fees, they
never take a signal exit by construction), ATR-STOP and TIME-STOP cells are
negative, wr14|TIME-STOP shows a late-window flip. Verdict: the book is
still warming up and every suggestion today is provisional; the tool's job
is to make this readout cheap forever, not to act on it now.

## 3. Proposed phases (each independent)

- Phase 0 (this PR): report tool + this brief. Zero risk.
- Phase 1: MFE/MAE logging patch in paper-signal-engine.py (add mfe and mae
  fields on EXIT, computed from held-bar highs/lows). Small additive schema
  change; requires opencode + hostile verification under the normal flow.
- Phase 2: run monthly (with the registry re-test): report + zoo-edge-gate
  + adopt/reject decision logged in MONSTER-REGISTRY.md.
- Phase 3 (after >= 20 settled rows per affected book): weight-adapt A/B
  (flag-gated, compare equal vs adapted over two windows) and first
  stop-variant promotion candidates through the full 11-fold OOS gate.

## 4. Non-negotiable boundary

Registry params stay FROZEN. No per-fold refit, no threshold tuning on the
live curve, no hot-patching strategy definitions. Adaptation is limited to
(a) portfolio weights (human-approved, n >= 5 noise guard) and (b) registry
membership through the existing OOS gate. New evidence means a new registry
version with fresh OOS; the old entry moves to the watchlist with cause.

## 5. Open questions for Harsh

1. Pick one engine as truth for wr14 (spec walk-forward +168.55% vs zoo
   walk-forward vs registry tw_net +12.1%). The three were never reconciled
   and any cross-engine adaptation math depends on the answer.
2. Approve Phase 1 (MFE/MAE logging) so the evidence feed can see
   excursions?
3. Scope for the demo loop: weight adaptation in scope now, or BASE-only
   promotions until 20 settled rows? Default in this proposal: promotions
   only until then.
4. Report cadence: on demand, or monthly glued to the registry re-test
   (~09-13 first one)?
