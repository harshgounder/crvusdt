# MONSTER-HUNT-PLAN.md — the 1-year indicator x candle limits program

> Status: PLAN (2026-08-13). User's ask: apply every indicator in every
> combination to every candle of every timeframe, find the monsters that
> work only in specific time/pattern/condition cells, like the zoo but
> orders of magnitude bigger. First the candle limits matrix, then the
> indicators. 1-year arc, start with 1 day / 1 week pilot.

## THE USER'S SPEC (verbatim decisions, 2026-08-13)

1. Mean definition: BOTH (H+L)/2 AND (O+H+L+C)/4. Both computed.
2. Universe: CRV only first, expand to other coins later.
3. Indicator scope: kline-computable subset first (count measured in
   pilot), catalog (11,312 entries) as the naming registry.
4. Evaluation rule: signal at open of candle N (from data up to N-1),
   outcome = candle N's limits. No lookahead. CONFIRMED.
5. Tranche structure: prune to top 1000 indicators (triple-checked),
   then run the best 100 through the full pipeline (phases 1-5), then
   the next 100, and so on until all 1000 are done.

## THE MATH WALL (why the funnel, not brute force)

- Catalog: 11,312 entries. All pairs = 64M. All triples = 241 TRILLION.
- Even at 1 microsecond per cell, all triples = 7+ years single-core.
- The zoo already showed the wall in miniature: 1,280 cells -> 9 positive
  in-sample -> 4 survived OOS (all CRV 1h). Brute force at catalog scale
  drowns in false monsters (multiple testing).
- The funnel kills 90-99% of candidates at each stage, so the search
  stays tractable AND survivors are trustworthy.

## DATA (verified on disk)

- crypto-quant-lab/data/crv/klines-{1m,5m,15m}-90d.csv.gz (clean, 129,601
  1m bars, zero gaps, verified 2026-08-11)
- crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz (clean)
- 4h and 1d: fetch fresh via scripts/fetch-klines-any.py (Binance fapi)
- crvusdt data/live/ tape (trades/l2/snaps) for later sub-second work
- WARNING: crvusdt root klines-*-400d.csv.gz sub-1h files are GARBAGE
  (documented in STRATEGY-ZOO-FINDINGS.md) — never use them.

## PHASE 0: PILOT (1-2 days)

Goal: prove the whole pipeline on 1 day, then 1 week, of CRV data.

- Build the limits matrix on 1 day of CRV 1m/5m/15m/1h.
- Measure the kline-computable indicator subset count (parse catalog,
  classify each entry: computable on OHLCV / needs other data / not a
  signal). This number decides the real scope.
- Run 20-30 representative indicators through the screen on 1 day.
- Show the user the numbers, then scale.

## PHASE 1: THE LIMITS MATRIX (3-5 days)

Per candle, per timeframe (1m/5m/15m/1h/4h/1d), per coin (CRV first),
vectorized numpy, no loops over bars:

- open->high (max win longing at open)
- open->low (max loss longing at open)
- open->close (long from open to end)
- open->close short (short from open to end)
- mean1->high, mean1->low, mean1->close (mean1 = (H+L)/2)
- mean2->high, mean2->low, mean2->close (mean2 = (O+H+L+C)/4)
- high->close (fade the high), low->close (fade the low)
- close->next-open (overnight/gap)
- range, body, upper wick ratio, lower wick ratio
- time-of-extreme: where in the candle does the high/low occur
  (first-third/middle/last-third)
- tradeable fraction net of 0.1% round-trip fees (extends
  LIMITS-FUNCTION-FINDINGS from 4 TFs to 6, CRV to all coins later)

Output: results/limits-matrix/limits-{tf}.csv + a findings doc.
Extends LIMITS-FUNCTION-FINDINGS.md (already done for CRV 1m/5m/15m/1h:
1m is a fee trap, 19.8% tradeable; envelope not sum; extreme inside the
candle 66-72%; 1h tail unbounded).

## PHASE 2: SINGLE-INDICATOR SCREEN (1-2 weeks per 100-tranche)

- Input: the top-1000 pruned indicator list (triple-checked, see below).
- For each indicator x timeframe x coin: compute signal from data up to
  candle N-1, evaluate at open of N, outcome = candle N's limits.
- No lookahead, no refit, frozen params (zoo convention).
- 100 indicators x 6 TFs = 600 cells per tranche. Vectorized numpy,
  minutes of compute, not days.
- Output: the edge table per tranche. Which indicators, on which TF,
  shift the candle outcome distribution (vs the base limits matrix).

## PHASE 3: THE COMBINATION FUNNEL (2-4 weeks per tranche)

- Pairs of the tranche's top survivors (top ~100 -> ~4,950 pairs).
- Triples of the best pairs (top ~50 pairs -> ~100-500 triples).
- Every combo conditioned on: time-of-day x regime (from REGIME-FINDINGS:
  choppy-day x range-hour = the money cell) x candle-shape (from the
  limits matrix: range/body/wick state).
- THIS is where the monsters live: the zoo proved CRV 1h, the regime map
  proved the money cell, the funnel hunts the next cells systematically.

## PHASE 4: THE OOS GATE (continuous, non-negotiable)

- Every survivor through the 11-fold walk-forward harness, frozen params
  (zoo-walk-forward.py pattern). The zoo killed 5 of 9 here. Only OOS
  survivors get called monsters.
- Gate: positive aggregate OOS on folds 1-8 (data the screen never saw)
  + survives 0.1% round-trip fees.

## PHASE 5: THE MONSTER REGISTRY + DATA GROWTH (the year-long tail)

- Every OOS survivor logged with its exact condition: coin, TF,
  time-of-day, regime, indicator combo, params, edge, trade count.
  Searchable registry (results/monster-registry.csv + MONSTER-REGISTRY.md).
- The recorder keeps accumulating CRV tape; re-pull fresh klines monthly;
  re-test the registry; add new monsters, retire dead ones.
- This is the 1-year arc: the funnel runs the whole year, the registry
  grows, the data grows. Tranches 2-10 (indicators 101-1000) run after
  tranche 1 completes phases 1-5.

## THE PRUNE (triple-checked, per user)

- Stage A: parse the catalog, classify kline-computable subset.
- Stage B: rank by (a) computable on OHLCV, (b) zoo/INDICATOR-STUDY
  priors (mean-reversion families > momentum at 5m-1h), (c) literature
  priors, (d) distinctness (no near-duplicates).
- Stage C: top 1000. TRIPLE CHECK: three independent passes (script
  re-run, manual spot-check of 100 random entries, cross-check vs
  catalog part files) — any entry failing a check gets replaced.
- Tranches: 1-100 first, then 101-200, ... 901-1000. Each tranche runs
  phases 1-5 fully before the next starts.

## TIME ESTIMATES (honest)

- Pilot: 1-2 days
- Limits matrix (CRV, 6 TFs): 3-5 days
- Tranche 1 (indicators 1-100): screen 1-2 weeks + combos 2-4 weeks +
  OOS 3-5 days = 4-8 weeks total
- Tranches 2-10 (101-1000): ~4-8 weeks each, running sequentially =
  9-18 months... TOO SLOW. See the parallelization note below.
- Realistic full-1000 arc with parallel tranches: 6-12 months.
- The 1-year frame is right: this is a research program, not a sprint.

## PARALLELIZATION (the honest fix for the timeline)

- Tranches are independent once the limits matrix + screen engine exist.
- Run 2-3 tranches in parallel (multi-core, the machine has 16+ cores;
  COMPUTE-AUDIT-FINDINGS proved these jobs are CPU-seconds, not GPU).
- The OOS gate is the serial bottleneck (each survivor needs 11 folds),
  but survivors are rare (zoo: 9/1280 in-sample, 4/9 OOS) so the gate
  stays cheap.
- Kaggle GPU: not needed for this (COMPUTE-AUDIT-FINDINGS: datasets are
  megabytes, algorithms are sequential). Hold it for the order-flow DL
  phase later.

## CONVENTIONS (repo rules, non-negotiable)

- USER-IDEAS-LOG.md: this idea logged verbatim + action + result.
- One findings doc per phase; SESSION-LOG per day; commit + push per phase.
- Verification culture: ad-hoc /tmp/hermes-verify-*.py, run FRESH in-turn,
  independently recompute claims from raw data, then delete.
- Honest verdicts: overclaims = lies, unlabeled estimates = lies,
  summary-without-table = lies. Kill criteria trigger without sunk cost.
- No AI-smell: no em dashes, no AI-tell words.
- Fish shell: no &&, use ;. pip broken, use .venv/bin/python.
- Repo must end clean: git status empty, local == origin.

## FILES MAP (planned)

- scripts/limits-matrix.py — phase 1 engine
- scripts/screen-tranche.py — phase 2 engine (tranche N)
- scripts/combo-funnel.py — phase 3 engine
- scripts/monster-oos.py — phase 4 harness (zoo-walk-forward pattern)
- scripts/monster-registry.py — phase 5 registry builder
- scripts/catalog-classify.py — the prune stage A (kline-computable set)
- results/limits-matrix/, results/screen/, results/combos/, results/oos/
- MONSTER-REGISTRY.md — the living registry
- MONSTER-HUNT-FINDINGS-*.md — per-phase findings docs

## NEXT ACTION

User greenlights the plan -> write the implementation plan (writing-plans
skill) -> build the pilot (phase 0) -> show numbers -> scale.
