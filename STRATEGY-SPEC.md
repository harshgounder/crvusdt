# CRVUSDT BOTH-SIDES WILLIAMS %R STRATEGY — FULL SPEC v1.1

> Status: VALIDATED (walk-forward, out-of-sample) — 2026-08-11
> Asset: CRVUSDT perpetual (Binance USDⓈ-M futures)
> Timeframe: 1h bars
> This file is the complete, self-contained strategy spec for external verification.
> v1.1 (2026-08-11): corrected the funding-gate claims, fill-price basis, and
> pattern-miner labels after a full audit re-run. See §7 for the changelog.

---

## 1. THE STRATEGY IN ONE PARAGRAPH

Trade BOTH directions on 1h bars using Williams %R(14) mean-reversion:
- LONG when Williams %R(14) < -80 (oversold), exit when it crosses back above -50
- SHORT when Williams %R(14) > -20 (overbought), exit when it crosses back below -50
- VETO any entry if the 8h funding rate in the prior 8 hours had |funding| > 0.02%
- One position at a time. No leverage assumed in the backtest (1x notional).
- Fee model: 0.05% per side (0.1% round trip) — Binance futures taker rate.

**Honest framing of the two numbers:** the +168.55% walk-forward result is
effectively the UNGATED strategy — the funding gate fired 11 vetoes in exactly
one fold (fold 7) and made that fold slightly WORSE (-8.84% vs -8.45%
ungated); the grid then learned to pick thresholds that never fire. The
funding gate's only positive evidence is the 90-day window (+80.50% vs
+75.86%, 2 skipped trades — see §3.2). Do not read the spec as "the gate made
+168%".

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

### The FUNDING GATE (90d-window evidence only — see §3.2)
- Before ANY entry, check the most recent funding settlement within the prior 8h
- If |funding rate| > 0.02% (0.0002), SKIP the entry
- Rationale (measured, 90d window): extreme funding = crowded positioning = the
  fade is dangerous. The gate improved net from +75.86% to +80.50% on the 90d
  window by skipping 2 trades (both losers).
- CAVEAT: this is n=2 evidence. The gate did NOT contribute to the walk-forward
  number (see §3.1). Treat it as a cheap insurance filter, not a proven edge.

### Position management
- ONE position at a time (long OR short, never both)
- No pyramiding, no averaging
- Re-enter freely after exit (the next signal)

---

## 3. THE MEASURED RESULTS (all out-of-sample)

### 3.1 Walk-forward validation (400d of 1h data, 11 folds) — THE headline
- Train: 60 days (grid-search WR period 7/14/21 × funding threshold 0.01/0.02/0.03%)
- Test: next 30 days (untouched)
- Roll: 30 days
- AGGREGATE out-of-sample: **+168.55%** over 330 test days, 729 trades, 67.4% winrate
- 9 of 11 folds positive; worst fold -27.3% (30 days), best +43.9%
- Per-trade edge (geometric): +0.136% after fees
- Trades/day: ~2.2
- Annualized (if edge holds): ~+198%
- Fills: OPEN price of the signal bar (conservative — you can actually get this)
- **Funding gate honesty:** funding history only covers 2026-02-25 → 2026-08-11.
  The first 7 test windows have NO funding data, so the gate could not fire
  (0 vetoes). In the 4 windows with data, the gate fired 11 vetoes in exactly
  one fold (fold 7) and made that fold slightly WORSE (-8.84% vs -8.45%
  ungated). The grid then learned to pick thresholds that never fire. Net:
  **the +168.55% is effectively the ungated strategy.** The gate is not
  validated by the walk-forward; it is validated (weakly) by the 90d window only.

### 3.2 90-day window (2026-05-12 → 2026-08-09, 1h bars, 0.05% fee/side)
| Version | Net | Trades | Winrate |
|---|---|---|---|
| Long-only, no gate | +21.53% | 106 | 68.9% |
| Both-sides, no gate | +75.86% | 198 | 73.7% |
| Both-sides + funding gate | +80.50% | 196 | 74.5% |

- Fills: CLOSE price of the signal bar (optimistic — assumes you get the close)
- The gate's +4.64pp = skipping exactly 2 trades (both losers). n=2. Not robust.
- The 90d and walk-forward numbers are NOT directly comparable: different fill
  basis (close vs open) and different parameter selection (fixed WR(14) vs
  per-fold grid).

### 3.3 What was tested and REJECTED (honest negative results)
- 5m timeframe: NEGATIVE (fee drag kills it — 0.1% round trip on 5m moves)
- Trend filter (SMA20 slope): DISASTER (-73%) — the edge NEEDS counter-trend entries
- ATR regime gate: HURTS (-12%) — vetoing high-ATR entries kills the best trades
- RSI gate: neutral (never actually fired — identical trade count to base)
- OI/taker/long-short gates: untestable (only 42h of history — recorder now building it)
- Hour-of-day: mostly noise, EXCEPT hour 18 UTC (see §3.4)
- Anti-market pattern (neg funding + price up → next falls): REAL at 57.1% (p=0.022)
  on 1h bars, but not yet integrated into the strategy

### 3.4 Pattern mining (54 patterns, p<0.05 gate) — corrected labels
NOTE: the original run mislabeled 1h bars as "5m" and 12h bars as "1h". Fixed
2026-08-11 and re-run. Corrected results:
- REAL patterns (TRUE 1h bars): anti-market (negfund+up→down 57.1%, p=0.022),
  overbought fade (WR>-20→down 56.2%, p=0.004), 3green→down (55.7%, p=0.016),
  bigup→down (55.3%, p=0.008), highATR→down (44.3% up, p=0.018)
- NEW FINDING: hour 18 UTC → down bias (37.8% up, p=0.020, n=90) — the only
  hour with a real edge. NOT yet integrated (would need out-of-sample check).
- 12h bars: all noise. Hour-of-day on true 1h: 23 of 24 hours noise.

---

## 4. THE DATA (all keyless, all free, all reproducible)

- 1h klines: Binance fapi /fapi/v1/klines (400 days, 2025-07-07 → 2026-08-11,
  WITH openTime timestamps — klines-1h-400d-ts.csv.gz)
- Funding history: /fapi/v1/fundingRate (500 entries, 2026-02-25 → 2026-08-11)
- Fee assumption: 0.05% taker per side (Binance standard; verify YOUR actual rate)
- Data files: crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz + funding-history.json
- Live recorder: L2 depth 100ms + trades + liquidations + OI/taker/funding
  snapshots → crvusdt/data/live/ (running since 2026-08-11)

---

## 5. THE HONEST CAVEATS (read before trading)

1. The +168.55% assumes FULL wallet as notional on every trade. At 10% sizing
   it's ~+17% over 330 days; at 25% sizing ~+42%. Survival sizing (t31 rule:
   0.5% risk, $0.80/day cap) puts you at the 10-25% end.
2. The -27.3% worst fold is REAL. Expect a drawdown like that roughly 1 in 11
   months. Position sizing is the difference between surviving it and blowing up.
3. The edge was measured on 400 days of ONE coin (CRV). It has NOT been tested
   on other coins, other regimes (bull/bear), or live fills.
4. Backtest fills assume the OPEN price at the signal bar (walk-forward) or the
   CLOSE (90d window). Real fills will be worse (slippage, spread ~3.8bps on CRV).
5. The funding gate threshold (0.02%) was chosen on the 90d window, NOT the
   walk-forward (the walk-forward grid picked 0.01% in all folds — a tie-break
   artifact, since the gate never fired there). The gate's benefit rests on
   2 skipped trades. Treat it as insurance, not edge.
6. Paper-trade on the Binance testnet BEFORE any real money. The testnet key
   is free and the mechanics are identical.

---

## 6. REPRODUCTION

```bash
# data (already fetched, but reproducible):
#   python3 scripts/fetch-klines-1h-ts.py
#     -> crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz (openTime + OHLCV)
#   GET https://fapi.binance.com/fapi/v1/fundingRate?symbol=CRVUSDT&limit=1000

# backtest:
python3 /home/liebert511/crvusdt/scripts/walk-forward-validate.py
# -> results/walk-forward.csv (11 folds, aggregate +168.55%)

# gate-combo sweep (90d window):
python3 /home/liebert511/crvusdt/scripts/both-sides-gate-combos.py
# -> results/both-sides-gate-combos.csv (144 combos)

# pattern mining (corrected labels):
python3 /home/liebert511/crvusdt/scripts/pattern-miner.py
# -> results/pattern-miner.csv (54 patterns)
```

---

## 7. VERSION HISTORY

- v1.0 (2026-08-11): initial validated spec. Both-sides WR(14) 1h + funding gate.
  Walk-forward aggregate +165.45% out-of-sample (330d, 730 trades, 67.3% wr).
- v1.1 (2026-08-11): audit fixes.
  - Walk-forward re-run with REAL bar timestamps (the old file had no openTime,
    so the funding gate never fired — 0 vetoes across all folds) AND a fixed
    slice-index bug (test windows were reading timestamps from the wrong bars).
    Aggregate is now +168.55% (729 trades, 67.4% wr) — and it is effectively
    the UNGATED strategy: the gate fired 11 vetoes in exactly one fold (fold 7)
    and made it slightly worse (-8.84% vs -8.45%).
  - Funding gate claims corrected: 90d-window evidence only (+80.50% vs
    +75.86%, 2 skipped trades, n=2). It did NOT contribute to the walk-forward.
  - Fill basis stated per window: open (walk-forward) vs close (90d).
  - Pattern-miner labels corrected (1h was mislabeled "5m", 12h was "1h");
    hour-18 UTC down-bias found (p=0.020, n=90), flagged for future work.
  - Recorder fixed: @aggTrade stream delivers nothing on fstream (verified
    against BTCUSDT control); switched to @trade — trades now captured live.
