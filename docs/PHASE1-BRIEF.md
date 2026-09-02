# PAPER-PHASE-1: signal engine for CRVUSDT 1h registry monsters

## GOAL
Build a self-contained Python script `scripts/paper-signal-engine.py` in
/home/liebert511/crvusdt that, on every run, fetches fresh CRVUSDT 1h
klines from the PUBLIC Binance fapi endpoint (no API keys needed),
computes the 4 validated registry signals, evaluates stop-loss variants,
and appends every entry/exit decision to a JSONL paper book. LOG-ONLY:
no orders, no network POSTs, no keys. Phase 2 (testnet connector) is a
separate later task.

## SIGNAL SPECS (frozen, from MONSTER-REGISTRY.md M-01..M-04, CRV 1h)

1. candle3: 3 consecutive red closes (close[i] < close[i-1] for 3 bars
   ending at bar i) -> LONG at next bar open. 3 consecutive green closes
   -> SHORT. Exit: close crosses SMA20 (long exits when close > SMA20,
   short exits when close < SMA20).
2. rsi_fade: RSI(7) < 25 -> LONG; RSI(7) > 75 -> SHORT. Exit: RSI(7)
   crosses 50 (long exits RSI >= 50, short exits RSI <= 50).
3. zscore: z(50) = (close - SMA50) / std50 < -2 -> LONG; > +2 -> SHORT.
   Exit: z crosses 0 (long exits z >= 0, short exits z <= 0).
4. wr14: Williams %R(14) < -80 -> LONG; > -20 -> SHORT. Exit: %R crosses
   -50 (long exits %R >= -50, short exits %R <= -50).
5. FUNDING GATE (wr14 only): veto new entries when |last 8h funding
   rate| > 0.02%. Funding from fapi premiumIndex endpoint (lastFundingRate).

## STOP VARIANTS (run side-by-side with base, tag every trade)

For each of the 4 signals, evaluate 3 variants alongside the base:
- BASE: signal exit only (registry definition)
- HARD-STOP: exit at 1.0% adverse move from entry price (intrabar check
  on bar high/low, exit at stop price, not bar close)
- TIME-STOP: exit after 24 bars (24h) if still open
- ATR-STOP: exit at 2.0 x ATR(14) adverse move from entry
Each simulated trade tagged with variant name. The paper book must let
us compare BASE vs stops on identical signals.

## EVALUATION RULES (non-negotiable)

- Signal computed at bar close using data up to that bar inclusive.
  Entry simulated at NEXT bar open. NO lookahead. Implement via explicit
  index shifting and assert it in a unit test.
- One position per strategy at a time (4 independent books, one per
  strategy; each strategy holds max 1 position).
- Fees: 0.05% per side (0.1% round trip), applied on notional at entry
  and exit. Size: 100 USDT notional per trade (paper).
- PnL: long = (exit - entry)/entry; short = (entry - exit)/entry, minus
  fees. Log unrealized mark-to-market per run for open positions.
- Timezone: ALL timestamps UTC. Funding settles 00/08/16 UTC. Do not
  touch local time anywhere.
- Idempotent: re-running on the same data must not duplicate trades.
  Keep a state file (last processed bar open-time per strategy) in
  data/paper/state.json. The book appends only NEW closed trades +
  current open-position marks.

## DATA

- Klines: GET https://fapi.binance.com/fapi/v1/klines?symbol=CRVUSDT&interval=1h&limit=500
  (public, keyless). Handle missing/zero rows defensively.
- Funding: GET https://fapi.binance.com/fapi/v1/premiumIndex?symbol=CRVUSDT
  (public, keyless), field lastFundingRate.
- Retries: 3 attempts, 2s backoff, on failure exit non-zero with clear
  stderr (never write partial state).

## OUTPUT

- data/paper/paper-book.jsonl: one JSON per line:
  {"ts": <bar open ms>, "strategy": "candle3|rsi_fade|zscore|wr14",
   "variant": "BASE|HARD-STOP|TIME-STOP|ATR-STOP", "event": "ENTRY|EXIT",
   "side": "LONG|SHORT", "price": float, "fees": float,
   "pnl_pct": float|null (on EXIT), "reason": "<exit rule that fired>",
   "run_id": "<UTC iso of this run>"}
- data/paper/state.json: last processed bar + open positions per
  strategy x variant.
- stdout: one-line summary per run: new bars processed, signals fired,
  trades closed, open positions with unrealized PnL.

## CONVENTIONS

- Python 3.14, stdlib + numpy only (repo venv has numpy; use
  .venv/bin/python). No new deps.
- No em dashes anywhere in code or comments. No AI-tell words.
- Unit tests REQUIRED in scripts/test-paper-signal-engine.py (pytest
  style, plain asserts fine): (a) no-lookahead assertion on synthetic
  klines, (b) candle3 fires on a crafted 3-red sequence at the right
  bar, (c) hard-stop triggers intrabar, (d) state idempotency (two runs
  = no duplicates), (e) fee math exact.
- The script must run cleanly via:
  cd /home/liebert511/crvusdt && .venv/bin/python scripts/paper-signal-engine.py
- Repo rules: fish shell (no &&), do not commit, leave the tree dirty
  only with your new files; the reviewer commits.

## ACCEPTANCE

1. Unit tests pass fresh.
2. First real run processes 500 bars, produces a book with plausible
   trades for the last ~20 days (each strategy ~5-15 closed trades in
   500 bars based on zoo trade rates ~2/day).
3. Two consecutive runs: second run adds zero duplicate entries.
4. Reviewer (Hermes) will independently recompute at least one candle3
   trade from raw klines to the digit: your entry/exit prices must match.