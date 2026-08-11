# CONTINUATION-20260811.md — next-window handoff

> Read this file first. It loads the full state of the last window.

## ONE-LINER
"Read /home/liebert511/crvusdt/CONTINUATION-20260811.md and get started."

## WHERE WE ARE

CRVUSDT is the selected coin. The both-sides Williams %R(14) 1h + funding-gate
strategy is VALIDATED (walk-forward: +165.45% out-of-sample over 330 days, 730
trades, 67.3% wr). The complete spec is in STRATEGY-SPEC.md — the user is
verifying it externally RIGHT NOW.

## WHAT THE USER WANTS NEXT

1. User is verifying STRATEGY-SPEC.md externally (in progress — check in)
2. User said: "then we do a different strat" — the NEXT strategy is the user's
   call. Ask what it is before building anything.
3. After the new strat: sizing simulation (0.5% risk on the fold sequence),
   then paper-trade on Binance testnet (needs the testnet key from user).

## STATE SNAPSHOT

- Repos: crvusdt (private, clean, pushed), crypto-quant-lab (private, clean)
- Recorder: proc_68849a691289 RUNNING (L2/trades/liqs/OI/funding → data/live/)
  — check with process(action='poll', session_id='proc_68849a691289')
- Keys: 25 TASK_ALIVE (lines 72-86), launcher KEY_LINES = 72-86
- Data owned: 400d klines (1m/5m/15m/1h), funding 500, OI/taker/LS ratios,
  top-30 holders, multi-exchange (binance/bybit full 400d), live recorder
- Research: 6 CRV factor reports landed (research/ in crvusdt repo)
- Results: factor-combo-full.csv (432), both-sides-gate-combos.csv (144),
  pattern-miner.csv (54), walk-forward.csv (11 folds), full-universe-90d.csv

## KEY FILES

- STRATEGY-SPEC.md — the validated strategy (user is verifying)
- CRV-DATA-MAP.md — data coverage audit + priority pull order
- SESSION-LOG-2026-08-11.md — full session record
- scripts/walk-forward-validate.py — the validation harness
- scripts/both-sides-gate-combos.py — gate sweep
- scripts/pattern-miner.py — pattern mining
- scripts/l2-recorder.py — live data capture (running)
- scripts/ccxt-multi-exchange-crv.py — multi-venue puller

## PITFALLS LEARNED THIS SESSION

- pattern-miner mislabeled step=12 as "5m" (it's 1h) — ALWAYS verify resample
  step ↔ timeframe labels
- TRUE 5m both-sides = -57% (fee killer) — the edge lives on 1h ONLY
- F7 trend filter = disaster (-73%) — mean-reversion needs counter-trend entries
- /fapi/v1/openInterestHist 404s — the data lives at /futures/data/...
- watcher.py snapshots runs at startup — new runs need fetch-hermes-batch.py
  (now auto-discovers run_id files)
- verification cleanup: capture EXIT before rm; trailing ls on deleted file
  masks the exit code
- uv run --with <pkg> for one-off deps (pip broken, PEP 668)
