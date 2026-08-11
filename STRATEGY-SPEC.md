# CRVUSDT BOTH-SIDES WILLIAMS %R STRATEGY — FULL SPEC v1.0

> Status: VALIDATED (walk-forward, out-of-sample) — 2026-08-11
> Asset: CRVUSDT perpetual (Binance USDⓈ-M futures)
> Timeframe: 1h bars
> This file is the complete, self-contained strategy spec for external verification.

---

## 1. THE STRATEGY IN ONE PARAGRAPH

Trade BOTH directions on 1h bars using Williams %R(14) mean-reversion:
- LONG when Williams %R(14) < -80 (oversold), exit when it crosses back above -50
- SHORT when Williams %R(14) > -20 (overbought), exit when it crosses back below -50
- VETO any entry if the 8h funding rate in the prior 8 hours had |funding| > 0.02%
- One position at a time. No leverage assumed in the backtest (1x notional).
- Fee model: 0.05% per side (0.1% round trip) — Binance futures taker rate.

---

## 2. EXACT ENTRY / EXIT RULES

### Williams %R(14) — the oscillator
```
HH = highest high of the last 14 bars
LL = lowest low of the last 14 bars
WR = -100 * (HH - close) / (HH - LL)
```
Range: -100 (price at the low of the window) to 0 (price at the high).

### LONG side
- ENTRY: WR < -80 (price is in the bottom 20% of the 14-bar range)
- EXIT: WR crosses back above -50 (price recovers to the middle of the range)
- Stop: none in the base version (exit is oscillator-driven)

### SHORT side
- ENTRY: WR > -20 (price is in the top 20% of the 14-bar range)
- EXIT: WR crosses back below -50
- Stop: none in the base version

### The FUNDING GATE (the only filter that helped)
- Before ANY entry, check the most recent funding settlement within the prior 8h
- If |funding rate| > 0.02% (0.0002), SKIP the entry
- Rationale (measured): extreme funding = crowded positioning = the fade is
  dangerous. The gate improved net from +75.86% to +80.50% on the 90d window.

### Position management
- ONE position at a time (long OR short, never both)
- No pyramiding, no averaging
- Re-enter freely after exit (the next signal)

---

## 3. THE MEASURED RESULTS (all out-of-sample)

### 90-day window (2026-05-12 → 2026-08-09, 1h bars, 0.05% fee/side)
| Version | Net | Trades | Winrate |
|---|---|---|---|
| Long-only, no gate | +21.53% | 106 | 68.9% |
| Both-sides, no gate | +75.86% | 198 | 73.7% |
| Both-sides + funding gate | +80.50% | 196 | 74.5% |

### Walk-forward validation (400 days of 1h data, 11 folds)
- Train: 60 days (grid-search WR period 7/14/21 × funding threshold 0.01/0.02/0.03%)
- Test: next 30 days (untouched)
- Roll: 30 days
- AGGREGATE out-of-sample: +165.45% over 330 test days, 730 trades, 67.3% winrate
- 9 of 11 folds positive; worst fold -27.7% (30 days), best +42.5%
- Per-trade edge (geometric): +0.134% after fees
- Trades/day: ~2.2
- Annualized (if edge holds): ~+194%

### What was tested and REJECTED (honest negative results)
- 5m timeframe: NEGATIVE (-57% both-sides, 2161 trades) — fee drag kills it
- Trend filter (SMA20 slope): DISASTER (-73%) — the edge NEEDS counter-trend entries
- ATR regime gate: HURTS (-12%) — vetoing high-ATR entries kills the best trades
- RSI gate: neutral
- OI/taker/long-short gates: untestable (only 42h of history — recorder now building it)
- Hour-of-day patterns: noise (n=7-8)
- Anti-market pattern (neg funding + price up → next falls): REAL at 57.1% (p=0.022)
  but not yet integrated into the strategy

---

## 4. THE DATA (all keyless, all free, all reproducible)

- 1h klines: Binance fapi /fapi/v1/klines (400 days fetched, 2025-07-07 → 2026-08-09)
- Funding history: /fapi/v1/fundingRate (500 entries)
- Fee assumption: 0.05% taker per side (Binance standard; verify YOUR actual rate)
- Data files: crypto-quant-lab/data/crv/klines-1h-400d.csv.gz + funding-history.json

---

## 5. THE HONEST CAVEATS (read before trading)

1. The +165% assumes FULL wallet as notional on every trade. At 10% sizing it's
   ~+16.5% over 330 days; at 25% sizing ~+41%. Survival sizing (t31 rule: 0.5%
   risk, $0.80/day cap) puts you at the 10-25% end.
2. The -27.7% worst fold is REAL. Expect a drawdown like that roughly 1 in 11
   months. Position sizing is the difference between surviving it and blowing up.
3. The edge was measured on 400 days of ONE coin (CRV). It has NOT been tested
   on other coins, other regimes (bull/bear), or live fills.
4. Backtest fills assume you get the close price at the signal bar. Real fills
   will be worse (slippage, spread ~3.8bps on CRV).
5. Funding gate threshold (0.02%) was chosen on train windows — it's the only
   parameter that survived walk-forward, but it's still a fitted parameter.
6. Paper-trade on the Binance testnet BEFORE any real money. The testnet key
   is free and the mechanics are identical.

---

## 6. REPRODUCTION

```bash
# data (already fetched, but reproducible):
#   GET https://fapi.binance.com/fapi/v1/klines?symbol=CRVUSDT&interval=1h&startTime=...&limit=1500
#   (paginate back 400 days)
#   GET https://fapi.binance.com/fapi/v1/fundingRate?symbol=CRVUSDT&limit=1000

# backtest:
python3 /home/liebert511/crvusdt/scripts/walk-forward-validate.py
# -> results/walk-forward.csv (11 folds, aggregate +165.45%)

# gate-combo sweep:
python3 /home/liebert511/crvusdt/scripts/both-sides-gate-combos.py
# -> results/both-sides-gate-combos.csv (144 combos)

# pattern mining:
python3 /home/liebert511/crvusdt/scripts/pattern-miner.py
# -> results/pattern-miner.csv (54 patterns)
```

---

## 7. VERSION HISTORY

- v1.0 (2026-08-11): initial validated spec. Both-sides WR(14) 1h + funding gate.
  Walk-forward aggregate +165.45% out-of-sample (330d, 730 trades, 67.3% wr).
