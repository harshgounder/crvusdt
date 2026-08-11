# CONTINUATION-20260811.md — next-window handoff

> Read this file first. It loads the full state of the last window.

## ONE-LINER
"Read /home/liebert511/crvusdt/CONTINUATION-20260811.md and get started."

## WHERE WE ARE

CRVUSDT is the selected coin. The both-sides Williams %R(14) 1h + funding-gate
strategy is VALIDATED (walk-forward: +168.55% out-of-sample over 330 days, 729
trades, 67.4% wr — effectively the UNGATED strategy; the funding gate's only
real evidence is the 90d window, +80.50% vs +75.86%, 2 skipped trades). The
complete spec is in STRATEGY-SPEC.md v1.1 — the user is verifying it
externally RIGHT NOW. A deep audit pass (2026-08-11) fixed 9 issues: funding
gate never fired in the walk-forward (klines had no timestamps — re-pulled
with openTime), pattern-miner labels corrected (hour-18 UTC down-bias found),
recorder @aggTrade→@trade fix (trades now flowing), spec claims corrected.
Full list in SESSION-LOG §5a.

## WHAT THE USER WANTS NEXT

1. User is verifying STRATEGY-SPEC.md externally (in progress — check in)
2. User said: "then we do a different strat" — the NEXT strategy is the user's
   call. Ask what it is before building anything.
3. After the new strat: sizing simulation (0.5% risk on the fold sequence),
   then paper-trade on Binance testnet (needs the testnet key from user).
4. CORRELATION STUDY (2026-08-11, committed 42e868f): v1+v2 batteries done —
   CRV vs 526 coins (5m) + top-20 (1h) + 12 macro (daily). Findings in
   CORRELATION-FINDINGS.md. KEY: 39 coins quad-only dependence (ASTR/WOO/ETH/
   BTC), tail corr 0.75+ vs center 0.2, downside beta > upside, NO
   cointegration anywhere, macro all weak. NEXT: VIX coint re-test with 400d,
   fix broken TE, run v2 on all 526 coins (~4h bg), wavelet/CCM/symbolic
   regression tranche, regime-split correlations.

## STATE SNAPSHOT

- Repos: crvusdt (private, clean, pushed), crypto-quant-lab (private, clean)
- Recorder: proc_02caf0450aba RUNNING (L2/trades/liqs/OI/funding → data/live/)
  — check with process(action='poll', session_id='proc_02caf0450aba')
  — NOTE: old handle proc_68849a691289 is DEAD (restarted 10:17, then again
    after the @trade fix ~10:50). trades/ now flowing; liqs/ appears on first
    liquidation event (CRV liqs are rare — absence is normal).
- Keys: 25 TASK_ALIVE (lines 72-86), launcher KEY_LINES = 72-86
- Data owned: 400d klines (1m/5m/15m/1h), funding 500, OI/taker/LS ratios,
  top-30 holders, multi-exchange (binance/bybit full 400d), live recorder
- Research: 6 CRV factor reports landed (research/ in crvusdt repo)
- Results: factor-combo-full.csv (432), both-sides-gate-combos.csv (144),
  pattern-miner.csv (54), walk-forward.csv (11 folds), full-universe-90d.csv

## KEY FILES

- STRATEGY-SPEC.md — the validated strategy v1.1 (user is verifying; audit-fixed 2026-08-11)
- CRV-DATA-MAP.md — data coverage audit + priority pull order
- SESSION-LOG-2026-08-11.md — full session record
- scripts/walk-forward-validate.py — the validation harness (now uses klines-1h-400d-ts.csv.gz with real openTime)
- scripts/fetch-klines-1h-ts.py — re-pull 1h klines WITH timestamps (the old file silently disabled the funding gate)
- scripts/both-sides-gate-combos.py — gate sweep
- scripts/pattern-miner.py — pattern mining
- scripts/l2-recorder.py — live data capture (running)
- scripts/ccxt-multi-exchange-crv.py — multi-venue puller

## PITFALLS LEARNED THIS SESSION

- pattern-miner mislabeled step=12 as "5m" (it's 1h) — ALWAYS verify resample
  step ↔ timeframe labels (step=144 is 12h, NOT 1h; hour-of-day needs step=12)
- TRUE 5m both-sides = -57% (fee killer) — the edge lives on 1h ONLY
- F7 trend filter = disaster (-73%) — mean-reversion needs counter-trend entries
- /fapi/v1/openInterestHist 404s — the data lives at /futures/data/...
- @aggTrade stream delivers NOTHING on fstream (verified vs BTCUSDT control) —
  use @trade. A "working" recorder can silently write zero trade lines for hours.
- klines files MUST keep openTime — dropping timestamps silently disables any
  time-aligned gate (funding veto never fired; +165.45% was ungated all along)
- walk-forward reads the OPEN column, 90d sweep reads CLOSE — state the fill
  basis per window or the numbers aren't comparable
- watcher.py snapshots runs at startup — new runs need fetch-hermes-batch.py
  (now auto-discovers run_id files)
- verification cleanup: capture EXIT before rm; trailing ls on deleted file
  masks the exit code
- uv run --with <pkg> for one-off deps (pip broken, PEP 668)
