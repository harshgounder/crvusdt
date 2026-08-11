# INDEX.md — crvusdt repo map

> Everything in this repo, where it lives, what it is.

## TOP-LEVEL FILES

| File | What it is |
|---|---|
| STRATEGY-SPEC.md | THE validated strategy (both-sides WR(14) 1h + funding gate) — complete spec for external verification |
| CRV-DATA-MAP.md | Every data source for CRVUSDT + coverage audit (✅/🟡/⬜/🔒) |
| SESSION-LOG-2026-08-11.md | Full session record (coin selection → data → factors → strategy) |
| CONTINUATION-20260811.md | Next-window handoff (read this first) |
| README.md | Repo overview |

## data/

| Path | What it is |
|---|---|
| data/crv-top30-holders.json | Top-30 CRV holders (Ethplorer, 69.1% cumulative) |
| data/multi-exchange/ | CCXT pulls: binance spot+perp, bybit spot+perp (full 400d), partials (kucoin/htx/coinex/phemex/whitebit/gate/mexc/okx-perp) + coverage.json |
| data/live/ | LIVE recorder output (L2/trades/liqs/OI/funding) — GITIGNORED, streaming |

## scripts/

| Script | What it does |
|---|---|
| walk-forward-validate.py | 11-fold walk-forward validation (train 60d/test 30d/roll 30d) → results/walk-forward.csv — uses klines-1h-400d-ts.csv.gz (real openTime) |
| fetch-klines-1h-ts.py | Re-pull 1h klines WITH openTime (the old file dropped timestamps, which silently disabled the funding gate) |
| both-sides-gate-combos.py | 144 gate combos on both-sides strategy → results/both-sides-gate-combos.csv |
| pattern-miner.py | 54-pattern mining (anti-market, candle prediction, streaks, hours, regimes) → results/pattern-miner.csv |
| l2-recorder.py | LIVE capture: L2 depth 100ms + trades (@trade — @aggTrade delivers nothing on fstream) + liquidations + OI/taker/funding snapshots |
| ccxt-multi-exchange-crv.py | Multi-venue candle puller (14 venues, cls-based instantiation) |
| factor-combo-benchmark.py | 432-combo factor gate sweep (superseded by both-sides-gate-combos) |

## results/

| File | What it is |
|---|---|
| walk-forward.csv | 11 folds, aggregate +168.55% out-of-sample (v1.1 re-run with real timestamps + fixed slice-index bug; effectively ungated) |
| both-sides-gate-combos.csv | 144 combos — F1 funding gate best (+80.50%) |
| pattern-miner.csv | 54 patterns — 6 real (p<0.05): 5 on 1h + hour-18 UTC down-bias (labels corrected 2026-08-11) |
| factor-combo-full.csv | 432 combos (long-only era) |
| full-universe-90d.csv | 722-symbol sweep (in cql repo: results/) |

## research/

| File | What it is |
|---|---|
| crv-origin-story.content.md | Egorov, 2020 launch, premine, investors |
| crv-holder-analysis.content.md | Top-100 wallet map, concentration, institutions |
| crv-influence-tree.content.md | 120+ factors, BTC 35% R², funding×OI×liq |
| crv-cross-holdings.content.md | Oil theory REJECTED, Egorov $140M liquidation, DWF case |
| crv-factor-math.content.md | Modeling playbook (returns not levels, GAM gate) |
| paywalled-data-via-parallel.content.md | Free stack = 80% of value, escalation path |

## SIBLING REPOS

- crypto-quant-lab (~/crypto-quant-lab): sweep data (data/90d/), COIN-SELECTION.md,
  SESSION-LOG-2026-08-11.md, research/landed/ (all reports)
- parallel-ai-stack (~/parallel-ai-stack): run ledger, test-results, watcher,
  fetch scripts, report-supervisor
- parallel-key-tracker (~/parallel-key-tracker): key probe + status
