# INDEX.md: crvusdt repo map

> Everything in this repo, where it lives, what it is.

## TOP-LEVEL FILES

| File | What it is |
|---|---|
| RESEARCH-DEBT-20260905.md | **READ SECOND (after REDACT)**: honest ledger of assumed-complete/skipped/incomplete research (18 items: no trial ledger = DSR/SPA uncomputable, per-fold mutation data never requested, ledger non-reconciled, funding 500-row window, DC ledger + cross-scale equation + maker probe + softmax + VIX re-test never started) + wave-r1/r2 research verdicts: ALL NO-GO on capital/promotions (wr14 FAIL 97%, EVO-0002 HOLD, EVO-0003 REJECT), GO = 14-day instrumented diagnostic, vehicle = BTC primary + CRV testbed (port order zscore/candle3/rsi_fade) |
| SESSION-LOG-20260904-05.md | **READ THIRD (or first for a new window)**: the complete session record: audit arc (20 findings + 4 errata), PR adjudications (1-6 merged, 7 held), fix9 10/10 with gates, live incidents (A0 landmine, BUY 560 entry, 9i/9j births), research waves r1/r2 (11 ultra8x landings), the 5/5 NO-GO convergence + 14-day diagnostic design + BTC+CRV vehicle, the decision map (A-I, user ranks), and the 15m per-bar idea registered pre-research (PART 9) |
| ADDENDUM-20260904-A.md | worker cross-exam corrections: my F3/t11/phantom-screen claims retracted (2874 = 222+2640+12 exact), fix8-D double-append traced, restart race, R1 interim +136.52% |
| EXTERNAL-REVIEW-20260903.md | Kiki's third-party review of 5150e48 (PR1, merged 09-04): fee once-per-RT, opens-only %R, connector gate refs; 400d-corrupt claim inside it was wrong (column misread) |
| ADDENDUM-20260904-B.md | **final worker-wave findings F10-F20**: halt expiry never checked (P1: halt.json = forever), income same-ms dedup loss, cron blind to corrections, flat-side correction hole, TP/SL -72% MAE realism, trades_per_day 60x inflation, M-04 locked-rule margin +2.74% not +12.1%, fold t=1.90 not significant, feature-batch "never built" false, root JSONs 24d stale |
| AUDIT-20260904-REDACT.md | **READ FIRST (supersedes the two 09-03 audits where they conflict)**: hostile red-team pass: errata E1-E4 (+117% fee-math error retracted to +86.5%; PART2 "400d positionally broken" retracted by exact-value vote, constant-offset alignment 99.9%+; zero-vol rows 90 not 3; 09-03 tranche accusations t22/t21/t23 all wrong, books reconcile 28/28), NEW: fresh-klines pipeline frozen Aug 12 (OFI root-cause candidate, cron ERROR Sep 4), zoo same-bar-close optimism quantified (candle3 +626 vs +459 next-bar), M-01 registry evidence drifts from CSV, PR4 251-vs-253 exits, wave-A dead citation, PR threads empty, A0 landmine still live, errata + PR-comms + A-FRESH/A-VISIBILITY queue |
| AUDIT-20260903-DEEP.md | full-lab audit: loop P0 fix8 state + uncommitted risk, P1 last_confirmed_qty landmine, both PRs (Kiki) adjudicated, promised-ledger failures (external review 08-11 10-item checklist 0/10, topology plan 40% rot, quantum results unconsumed, wave-A usage maps unactioned, monster-hunt ledger drift), fix queue A0-A6, new-window verify procedure. CAVEAT 09-04: sec 3.1 +117% math error, sec 4.5 tranche examples wrong: see AUDIT-20260904-REDACT.md |
| AUDIT-20260903-PART2.md | **READ WITH PART 1**: data-provenance recheck: the "400d sub-1h GARBAGE" flag is a COLUMN MISREAD (files value-clean; Kiki/INDEX measured volume); idea-vs-execution audit all 30 USER-IDEAS (3 FULL, biggest gap: cross-scale equation #4 never built, rank-1 finding unconsumed); recompute list R1-R5, game plan A-DATA/B1-B4. CAVEAT 09-04: "positionally broken / rescue impossible" RETRACTED by exact-value vote (constant offset, 99.9%+): see AUDIT-20260904-REDACT.md E2; zero-vol rows 90 not 3 |
| STRATEGY-SPEC.md | THE validated strategy (both-sides WR(14) 1h + funding gate): complete spec for external verification: CAVEAT: headline +168.55% overstated (fee once-per-RT + opens-only %R; see AUDIT-20260903-DEEP.md sec 3 PR1, all claims verified) |
| CORRELATION-FINDINGS.md | CRV vs 526 coins + 12 macro entities: full battery results (linear/quad/trig/lag/tail/copula/coint) |
| CORRELATION-METHODS-MASTERLIST.md | The full universe of dependence tests (v1/v2 running, v3 pending) |
| EXTERNAL-REVIEW-20260811.md | Independent critique of STRATEGY-SPEC v1.1 (received, analysis pending) |
| CRV-DATA-MAP.md | Every data source for CRVUSDT + coverage audit (✅/🟡/⬜/🔒) |
| SESSION-LOG-2026-08-11.md | Full session record (coin selection → data → factors → strategy → correlation study) |
| SESSION-LOG-2026-08-12.md | OOS validation, quantum hierarchy, electron cloud, Hawkes fit + audit revisions |
| CONTINUATION-20260811.md | Next-window handoff (older era) |
| CONTINUATION-20260903.md | **READ THIS FIRST**: full paper-trading loop state, P0 bug (section 6), fix8 spec, wave A/B/C state, demo-fapi quirks, procedures |
| docs/SELF-IMPROVEMENT-BRIEF.md | Kiki engine v2 proposal (PR2, merged 09-04): evidence feed + guarded weight adaptation, registry params frozen, phases 0-3; per-cell readout via scripts/paper-selfimprove-report.py |
| docs/EVOLUTION-ENGINE.md | EVO-CRV design brief (PR4, merged 09-04): LLM mutator + frozen evaluator + human gates + ten-evolution wall; open governance questions in sec 5 |
| docs/EVOLUTION-ENGINE-SPEC.md | full EVO-CRV spec beside the brief (PR4, merged 09-04) |
| WAVE-A-BRIEF.md | Research contract for the bots/strats wave (extraction + usage map mandatory) |
| README.md | Repo overview |

## data/

| Path | What it is |
|---|---|
| data/crv-top30-holders.json | Top-30 CRV holders (Ethplorer, 69.1% cumulative) |
| data/multi-exchange/ | CCXT pulls: binance spot+perp, bybit spot+perp (full 400d), partials (kucoin/htx/coinex/phemex/whitebit/gate/mexc/okx-perp) + coverage.json |
| data/live/ | LIVE recorder output (L2/trades/liqs/OI/funding): GITIGNORED, streaming |
| data/paper/ | PAPER LOOP runtime: paper-book.jsonl (engine events), state.json, connector-state.json, fill-log.jsonl, income.jsonl |
| research/wave-a/ | Wave A landing: task-id.txt + wave-a-report.md (64.5K chars, extraction + usage map, PARTIAL contract pass) |

## scripts/

| Script | What it does |
|---|---|
| paper-signal-engine.py | PAPER LOOP phase 1: 4 registry strategies x 4 stop variants on CRV 1h, funding-HISTORY gate, closed-bars-only, writes data/paper/ |
| testnet-connector.py | PAPER LOOP phase 2: mirrors BASE portfolio net onto Binance demo-fapi (post-only GTX, TTL, kill switches, fill-log) |
| paper-selfimprove-report.py | READ-ONLY paper-book evidence readout (PR2, merged 09-04): per (strategy, variant) n/winrate/expectancy/maxDD/early-vs-late flip, guarded BASE weight suggestion; no writes/network |
| paper-tick.sh | cron wrapper: engine + connector --live, silent unless events (cron e936f7f4294f, every 10 min) |
| parallel-wave-a.py | parallel.ai wave launcher (CORRECTED API shape: x-api-key header, processor base/pro, /v1beta create + /v1 poll) |
| walk-forward-validate.py | 11-fold walk-forward validation (train 60d/test 30d/roll 30d) → results/walk-forward.csv: uses klines-1h-400d-ts.csv.gz (real openTime) |
| fetch-klines-1h-ts.py | Re-pull 1h klines WITH openTime (the old file dropped timestamps, which silently disabled the funding gate) |
| both-sides-gate-combos.py | 144 gate combos on both-sides strategy → results/both-sides-gate-combos.csv |
| pattern-miner.py | 54-pattern mining (anti-market, candle prediction, streaks, hours, regimes) → results/pattern-miner.csv |
| l2-recorder.py | LIVE capture: L2 depth 100ms + trades (@trade: @aggTrade delivers nothing on fstream) + liquidations + OI/taker/funding snapshots |
| ccxt-multi-exchange-crv.py | Multi-venue candle puller (14 venues, cls-based instantiation) |
| factor-combo-benchmark.py | 432-combo factor gate sweep (superseded by both-sides-gate-combos) |
| correlation/fetch-macro-data.py | Pull metals/macro/equity (Yahoo) + PAXG/BTC (Binance): keyless |
| correlation/correlation-battery.py | v1 battery: linear/spearman/kendall/quad/trig/lag/rolling/vol-vol on 526 coins + top-20 1h + macro |
| correlation/correlation-battery-v2.py | v2 battery: dCor/MIC/MI/xi/poly/piecewise/spline/FFT/coherence/Granger/HMM/copula/quantile/asymmetry/coint/OU |

## results/

| File | What it is |
|---|---|
| walk-forward.csv | 11 folds, aggregate +168.55% out-of-sample (v1.1 re-run with real timestamps + fixed slice-index bug; effectively ungated) |
| both-sides-gate-combos.csv | 144 combos: F1 funding gate best (+80.50%) |
| pattern-miner.csv | 54 patterns: 6 real (p<0.05): 5 on 1h + hour-18 UTC down-bias (labels corrected 2026-08-11) |
| factor-combo-full.csv | 432 combos (long-only era) |
| full-universe-90d.csv | 722-symbol sweep (in cql repo: results/) |
| correlation/coins-5m.csv | 526 coins × 5m: linear/quad/trig/lag/rolling (bonf-corrected) |
| correlation/coins-top20-1h.csv | Top-20 coins × 1h: v1 full battery |
| correlation/coins-top20-1h-v2.csv | Top-20 coins × 1h: v2 full battery (dCor/MIC/copula/coint/OU) |
| correlation/macro-daily.csv | 12 macro/metal/equity × daily: v1 battery |
| correlation/macro-daily-v2.csv | 12 macro × daily: v2 battery |

## research/

| File | What it is |
|---|---|
| crv-origin-story.content.md | Egorov, 2020 launch, premine, investors |
| crv-holder-analysis.content.md | Top-100 wallet map, concentration, institutions |
| crv-influence-tree.content.md | 120+ factors, BTC 35% R², funding×OI×liq |
| crv-cross-holdings.content.md | Oil theory REJECTED, Egorov $140M liquidation, DWF case |
| crv-factor-math.content.md | Modeling playbook (returns not levels, GAM gate) |
| paywalled-data-via-parallel.content.md | Free stack = 80% of value, escalation path |
| paper-book-exit-audit.py | EVO-0001 class-D readout (PR3, merged 09-04): EXIT rows by (strategy, variant, reason), n/win%/avg%/sum%; latent None-pnl guard owed (ADDENDUM-B) |

## SIBLING REPOS

- crypto-quant-lab (~/crypto-quant-lab): sweep data (data/90d/), COIN-SELECTION.md,
  SESSION-LOG-2026-08-11.md, research/landed/ (all reports)
- parallel-ai-stack (~/parallel-ai-stack): run ledger, test-results, watcher,
  fetch scripts, report-supervisor
- parallel-key-tracker (~/parallel-key-tracker): key probe + status


## ZOO & DASHBOARD FILES (2026-08-11 afternoon)

| File | What it is |
|---|---|
| STRATEGY-ZOO-FINDINGS.md | The 1280-cell strategy×timeframe×coin map (13 families × 4 TFs × 21 coins): 9 positive in-sample, all mean-reversion |
| ZOO-WALK-FORWARD-FINDINGS.md | ALL 9 positive cells OOS-tested (frozen-param 11-fold): 4 survive (all CRV 1h), 5 die |
| PNL-DASHBOARD.md | Exhaustive daily/weekly/monthly/total PnL for the 2 validated strategies |
| GOAL-10PCT-DAY.md | 10%/day feasibility: lever map, sizing sim, verdict (27x gap) |
| scripts/aggressive-paths.py | 10%/day engine: sizing sim (11 folds), aggressive param grid, multi-coin generalization |
| results/zoo/zoo-results.csv | All 1280 cells (coin, timeframe, strategy, params, net, trades, wr) |
| results/pnl-dashboard.csv | Daily/weekly/monthly bucket table for both strategies |
| scripts/strategy-zoo.py | The zoo engine (importable: __main__ guard) |
| scripts/zoo-walk-forward.py | Frozen-param 11-fold OOS gate (9 cells) |
| scripts/pnl-dashboard.py | PnL slicing engine (trade logs → buckets) |
| scripts/fetch-klines-any.py | Generic Binance klines puller WITH openTime |

## DATA INTEGRITY FLAG (important)

data/crv/klines-1m/5m/15m-400d.csv.gz are GARBAGE (median close 36,313 for
a 0.27 coin: corrupted at fetch time). Any prior sub-1h analysis on the
400d files is INVALID. Clean replacements: klines-{1m,5m,15m}-90d.csv.gz.
The 1h-400d-ts file is clean (re-pulled with timestamps).


## MULTISCALE PROGRAM FILES (2026-08-11 evening)

| File | What it is |
|---|---|
| ORACLE-BOUND-FINDINGS.md | Perfect candle execution = 36-69%/day net per TF; our strats capture 1.4-2.1% of the ceiling |
| REGIME-FINDINGS.md | CRV 95-98% range at every scale; regime filter multiplies edge 5-63x; choppy-day × range-hour = money cell |
| CANDLE-VECTORS-FINDINGS.md | 1m vectors sum to 5m EXACTLY; 80% path info lost in projection; ALL-DOWN 1m → next 5m up 53.5% |
| FEATURE-SPACE-FINDINGS.md | Coin pair in basic dimensions; volume discriminates (ALL-DOWN+UP-vol 53.7% vs 46.8% price-only) |
| MARKET-BASE-QUANTITIES.md | The SI units of a market: 6 base quantities, everything else derived |
| LIMITS-FUNCTION-FINDINGS.md | Both-sides limits: 1m fee trap (19.8% tradeable), envelope not sum, 1h tail +69.68% |
| USER-IDEAS-LOG.md | EVERY user idea verbatim + action + result (append-only) |
| scripts/oracle-bound.py | Oracle ceiling + scale structure (Hurst, autocorr) |
| scripts/regime-map.py | Regime decomposition + per-regime strategy map + cross-scale lifts |
| scripts/candle-vectors.py | Candle-as-vector decomposition + unit-vector patterns |
| scripts/feature-space.py | Feature-basis identities + joint ret×vol patterns |
| scripts/limits-function.py | Both-sides limits per TF + aggregation chain |
| results/oracle-bound.csv, regime-map.csv, cross-scale.csv, limits-function.csv | Measured results |

## QUANTUM LANE FILES (2026-08-12: ideas #13-16)

| File | What it is |
|---|---|
| OOS-VALIDATION-FINDINGS.md | Unit-vector patterns tested TRUE OOS (BICO/HOME/BEAT): ALL-DOWN VALIDATED 54.6% n=1349, ALL-DOWN+UP-VOL best 55.3% n=608, V-SHAPE DEAD |
| FEE-AWARE-BACKTEST-FINDINGS.md | Post-fee verdict: dead on Binance (0.1% RT), alive on MEXC 0/0 (ALL-DOWN +0.073%/tr, ALL-DOWN+UP-VOL +0.086%/tr, BEAT +0.249%/tr) |
| TOPOLOGY-LANE-FINDINGS.md | CW/Morse/knot + 6D state: Morse depth splits ALL-DOWN (BEAT 59.6% 1.20x), JOINT P+Q 1.08x 3/4 coins, knot DEAD |
| QUANTUM-HIERARCHY-FINDINGS.md | Candles are RESULTS not representation: identity downward 96.6% exact, 1m path matrix rank ~1, chain trade→1m→5m→15m→1h verified |
| ELECTRON-CLOUD-FINDINGS.md | Atom/time-plane model: price shells + time orbits real, quanta NOT random (CV=78, power-law 1.21), equation R² OOS 0.087, direction not predictable |
| HAWKES-FIT-FINDINGS.md | The proper self-excitation equation: REVISED after same-ms aggregation: branching 0.276, arrival beats Poisson, count does NOT |
| INCREMENTAL-HAWKES-FINDINGS.md | Little-at-a-time fit: 79.2% of fills were order-splitting, EM branching 0.004, SGD DRIFTS, surface is a flat ridge |
| COMPUTE-AUDIT-FINDINGS.md | Kaggle GPU verdict: changes nothing; real limits = one day of data + the two hawkes-fit bugs (now fixed) |
| scripts/oos-validate-candle-vectors.py | OOS engine for the unit-vector patterns (CRV split + 3-coin cross) |
| scripts/quantum-hierarchy.py | Trade-level decomposition: identity, matrix SVD, polynomial, chain |
| scripts/electron-cloud.py | Cloud density, arrival structure, linear equation, Simpson 3/8 + RK4, location |
| scripts/hawkes-fit.py | Hawkes MLE → OOS count → arrival → direction (same-ms aggregation + wider bounds since 2026-08-12) |
| scripts/incremental-hawkes.py | O(n) truncated intensity, EM closed-form, online SGD trajectory, text-grid surface |
| TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md | Full topology syllabus measured: 14/17 flat, box-dim + Takens mild, ALL-DOWN×LOW-H1 = CRV 1.16x BEAT 1.14x |
| scripts/topology-syllabus-sweep.py | 17-feature topology sweep engine (ripser H0/H1, ECC, winding, Takens, box-dim, braid) |
| OFI-EXTRACTOR-FINDINGS.md | Phase 3 OFI pipeline built: recorder upgraded (u/U + snaps + on_open anchor), EXACT/APPROX extractor; APPROX structurally invalid on unanchored tape (NOT shipped); EXACT verdict pending on anchored tape (2wk) |
| scripts/ofi-extractor.py | OFI extractor: EXACT (book reconstruction, span-acceptance) + APPROX (old tape, artifact-only); labels from fresh 5m klines |
| data/live/trades/*.jsonl | The quantum data (live recorder, growing, gitignored) |

## MONSTER-HUNT SWEEP FILES (2026-08-13 → ongoing)

The 11,312-indicator catalog sweep. Ground truth at t30: 2874 cells, 0
monsters, 74 artifact positives killed (all sign flips on dead families).

| File | What it is |
|---|---|
| MONSTER-HUNT-FINDINGS-01..15.md | Wave-1 (t1-10, 673 cells, funnel+OOS gate, 0 survivors) + wave-2 (t11 185 + needs-data 12 = 197 cells, 6 artifact positives) |
| MONSTER-HUNT-FINDINGS-16..34.md | Tranches 12-30 verdicts (2004 cells, 68 artifact positives, per-tranche evidence + honest read) |
| RESEARCH-NOTES-T12..T30.md | Deep research per data class (options/IV, L2 order book, volume profile, order flow, candle patterns) + skip protocols |
| CONTINUATION-20260814.md | Next-window handoff (read this first) |
| results/sweep-t12..t30/ | Per-tranche sweep CSVs (row counts byte-verified) |
| scripts/tranche12..30-signals.py | The sweep scripts (opencode-authored, hostile-verified) |
| results/monster-hunt/catalog-classified.csv | The 11,312-entry classification (kline/needs-other-data/not-a-signal) |

Key verdicts: options/IV (2401-2800) = no CRV options market, 374 skipped;
L2 order book (3901-4000) = no L2 stream, 13 skipped; naming spam (~200
entries) = zero new primitives, skipped; everything else = dead after
0.1% RT fees.
