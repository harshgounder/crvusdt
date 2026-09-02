# FIX ROUND: paper-signal-engine.py, 3 bugs + 1 cleanup

Repo: /home/liebert511/crvusdt. Files: scripts/paper-signal-engine.py,
scripts/test-paper-signal-engine.py. Read both first. Change NOTHING
outside these two files. Do not git commit. No em dashes anywhere.

## BUG 1: funding gate uses today's funding for historical bars

Current: run() fetches premiumIndex once, passes funding to
signal_at() for EVERY bar including the 20-day backlog. wr14 entries
in history are gated by the wrong day's rate.

FIX:
- Fetch funding history keyless:
  GET https://fapi.binance.com/fapi/v1/fundingRate?symbol=CRVUSDT&limit=1000
  returns list of {"fundingTime": ms, "fundingRate": "str", ...}
  every 8h (00/08/16 UTC).
- Build a sorted list of (fundingTime, rate). For a signal bar i
  (bar open time ot[i], close time ot[i]+3600000), the gate uses the
  most recent funding with fundingTime <= ot[i]+3600000. Veto wr14
  entry when abs(rate) > 0.0002 (0.02%).
- Keep premiumIndex fetch only for the CURRENT-bar live decision.
  Backlog bars use history; the frontier bar uses the history entry
  covering it too (history updates at settlement, close enough for a
  1h bar; do NOT fetch premiumIndex per bar).
- Extend the state idempotency test unchanged; add one test: a wr14
  signal is vetoed when the mapped funding for that bar > 0.02%.

## BUG 2: TIME-STOP entry_idx breaks across runs

Current: positions dict stores entry_idx = array index of the entry
bar in the CURRENT 500-bar window. Windows roll every run; stored
indices are stale next run; i - entry_idx is garbage.

FIX: store entry_ot (bar open time ms) instead of entry_idx. bars-held
= (ot[i] - entry_ot) // 3600000. TIME_STOP fires when that >= 24.
Migrate: also keep computing it inside exit_check via the bar's open
time array. Update state.json shape accordingly (positions values now
carry entry_ot; bump a 'schema' field to 2 and migrate/drop any legacy
'entry_idx' key on load).

## BUG 3: incomplete current bar gets processed

Current: klines limit=500 includes the still-forming bar as the last
row. Its close/high/low change after processing; exits recorded
mid-bar can never be corrected, and last_ts advances past it.

FIX:
- Binance kline rows include close time at index 6. Parse it.
- A bar is CLOSED iff close_time < now_ms (UTC, time.time()*1000).
  Only closed bars may: generate signals, host exits, update last_ts.
- Compute indicators on closed bars only. The last (possibly
  incomplete) bar may be used ONLY for the open-position unrealized
  PnL display, clearly marked as provisional in stdout.
- Add a test: a synthetic window whose last bar has close_time in the
  future is ignored for signals/exits and does not advance last_ts;
  after its close_time passes (simulate by rewinding now via an
  injectable now_ms parameter), it IS processed.

## CLEANUP

- run() calls compute_indicators twice; compute once, pass through.
- Keep: line-level book dedup, atomic state save, retries, sanitize.

## TESTS

All 5 existing tests must still pass, plus the 2 new ones (funding
veto, incomplete-bar handling). Standalone runner only (no pytest).
Run the tests, then TWO real runs of the engine, then print: test
verdicts, run1 stats, run2 stats (expect run2 = 0 new bars beyond
closed-bar delta, no duplicates).