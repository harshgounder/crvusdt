# PNL-DASHBOARD.md — exhaustive PnL dashboard (daily / weekly / monthly / total)

> Status: COMPLETE (2026-08-11). All numbers MEASURED from trade logs with
> timestamps, sliced into daily/weekly/monthly buckets. Both strategies are
> CRVUSDT 1h, validated out-of-sample over the SAME window:
> **2025-09-05 → 2026-08-01 (330 days, 11 walk-forward folds × 30d test)**.
> Fees 0.05% taker/side (0.1% round trip). No leverage. One position at a time.

## STRATEGY 1 — WR14 both-sides + funding gate

**Rules**: LONG when Williams %R(14) < -80, exit when WR > -50.
SHORT when WR > -20, exit when WR < -50. Veto entries when |8h funding| >
0.02%. Per-fold grid on train window (WR period 7/14/21 × threshold
0.01/0.02/0.03%), applied to untouched 30d test. Entries at bar OPEN.

| Horizon | Return | Mean | Median | Std | Best | Worst | Positive |
|---|---|---|---|---|---|---|---|
| DAILY (308 days) | +168.55% cum | +0.402% | +0.848% | 3.93% | +11.54% | -27.90% | 58% |
| WEEKLY (48 weeks) | +168.55% cum | +2.658% | +2.972% | 10.30% | +20.87% | -39.53% | 67% |
| MONTHLY (12 months) | +168.55% cum | +10.630% | +7.803% | 21.53% | +55.07% | -34.44% | 83% |
| TOTAL (330d OOS) | **+168.55%** | — | — | — | — | — | — |
| Annualized (365d) | **+198.2%** | — | — | — | — | — | — |

Worst 5 days: 2025-10-11 -27.90% | 10-12 -15.44% | 2026-02-06 -13.09% |
2026-06-12 -12.82% | 2025-10-14 -12.29%
Best 5 days: 2025-12-07 +11.54% | 12-02 +9.22% | 2026-02-04 +9.16% |
2026-01-21 +7.96% | 2026-02-03 +7.86%

Months: 2025-09 +7.60% | 10 **-34.43%** | 11 +55.07% | 12 +18.43% |
2026-01 +26.45% | 02 +2.80% | 03 -6.44% | 04 +15.60% | 05 +8.01% |
06 +7.38% | 07 +26.99% | 08 +0.09% (1t)
10 of 12 months positive (83%). The -34% month is the Oct 2025 crash.

Per-trade: 729 trades, 2.21/day, wr 66.9%, avg win +1.332%, avg loss
-2.186%, payoff 0.61, profit factor 1.23, best +5.89%, worst -28.70%,
avg hold 8.2h, median hold 5.0h.
Max drawdown (equity): **-47.1%**, peak→trough ~288 days (6909h).

## STRATEGY 2 — candle3 (3green→short / 3red→long, SMA20 exit)

**Rules**: SHORT after 3 consecutive green 1h closes; LONG after 3 red.
Exit when close crosses back over SMA(20). Frozen params (no per-fold
refit — the zoo hypothesis). Entries/exits at bar CLOSE. +10% TP cap,
-100% liquidation floor (realistic exchange behavior).

| Horizon | Return | Mean | Median | Std | Best | Worst | Positive |
|---|---|---|---|---|---|---|---|
| DAILY (297 days) | +245.58% cum | +0.508% | +0.871% | 4.16% | +12.93% | -26.57% | 61% |
| WEEKLY (48 weeks) | +245.58% cum | +3.049% | +2.828% | 9.49% | +27.35% | -18.97% | 67% |
| MONTHLY (12 months) | +245.58% cum | +12.238% | +6.462% | 18.42% | +49.39% | -18.27% | 75% |
| TOTAL (330d OOS) | **+245.58%** | — | — | — | — | — | — |
| Annualized (365d) | **+294.1%** | — | — | — | — | — | — |

Worst 5 days: 2025-10-11 -26.57% | 2026-06-12 -18.18% | 2026-02-06
-14.23% | 2026-05-18 -13.36% | 2025-09-22 -11.98%
Best 5 days: 2026-06-03 +12.93% | 2026-01-04 +11.82% | 2025-10-21
+10.93% | 2026-07-13 +9.85% | 2025-12-07 +9.43%

Months: 2025-09 **-18.27%** | 10 -0.74% | 11 +25.53% | 12 +35.33% |
2026-01 +18.83% | 02 +8.07% | 03 +0.99% | 04 +20.08% | 05 +3.01% |
06 +4.85% | 07 **+49.39%** | 08 -0.20% (1t)
9 of 12 months positive (75%). Deeper Sep dip than WR14, no Oct crash
hole (candle3 was flat through it).

Per-trade: 631 trades, 1.91/day, wr 70.2%, avg win +1.372%, avg loss
-2.443%, payoff 0.56, profit factor 1.32, best +8.72%, worst -26.57%,
avg hold 9.7h, median hold 6.0h.
Max drawdown (equity): **-47.1%**, peak→trough ~290 days (6953h).

## HEAD-TO-HEAD

| Metric | WR14+gate | candle3 |
|---|---|---|
| Total OOS | +168.55% | **+245.58%** |
| Annualized | +198.2% | **+294.1%** |
| Trades | 729 (2.21/d) | 631 (1.91/d) |
| Winrate | 66.9% | **70.2%** |
| Profit factor | 1.23 | **1.32** |
| Avg win / avg loss | +1.33% / -2.19% | +1.37% / -2.44% |
| Worst month | -34.43% (Oct 25) | **-18.27%** (Sep 25) |
| Best month | +55.07% (Nov 25) | +49.39% (Jul 26) |
| Max DD | -47.1% | -47.1% |
| Avg hold | 8.2h | 9.7h |
| Complexity | grid-refit + funding gate | **frozen, no gate** |

## CONDITIONS (what produces these numbers — be honest)

1. **Coin**: CRVUSDT only. The zoo proved other coins' edges die
   out-of-sample; these two are the ONLY validated strategies.
2. **Timeframe**: 1h bars ONLY. 5m = fee killer (-57%), 15m dead,
   1m dead. The edge lives on 1h.
3. **Period**: 2025-09-05 → 2026-08-01. Includes the Oct 2025 market
   crash (CRV -24.8% in one hour on 10-10) — both strategies took
   their worst day/DD there. A different 330d window = different
   numbers. Do NOT extrapolate annualized numbers as guaranteed.
4. **Fees**: 0.05% taker per side assumed. Maker fills (0.02% or 0)
   would improve everything; slippage on CRV (thin book) could hurt.
5. **Position sizing**: 100% notional per trade (the "immortal"
   cap — cross margin, notional < wallet ⇒ liq > 100% away). Both
   strategies trade ONE position at a time.
6. **SL/TP**: THERE IS NO FIXED SL/TP RATIO. Exits are signal-based:
   WR14 exits at WR > -50 / < -50; candle3 exits at SMA20 cross. The
   TP cap (+10%) and liq floor (-100%) in candle3 are realism bounds,
   not active stops. Payoff ratio 0.56-0.61 means avg loss > avg win —
   the edge comes from winrate (67-70%), NOT from asymmetric payoffs.
7. **Risk**: max DD -47.1% on both. Expect a -30-50% drawdown month
   roughly once a year. Risk per trade ≈ -2.2 to -2.4% avg, worst
   single trade -26 to -29%.

## THE 10%/DAY CONTEXT

- Daily mean: +0.402% (WR14) / +0.508% (candle3) at full notional.
- Stacking both on CRV 1h (they CAN coexist — different signals, both
  single-position): ~4 trades/day, still ~+0.5-0.6%/day because they
  share the same underlying move. NOT additive to 1%/day.
- 10%/day = ~20-25x these numbers. The gap is the edge itself — no
  sizing/leverage/params change closes it (see GOAL-10PCT-DAY.md).

## FILES

- scripts/pnl-dashboard.py — the dashboard engine (mirrors both
  validated harnesses, logs every trade with timestamp, buckets)
- results/pnl-dashboard.csv — daily/weekly/monthly bucket table
- Full weekly table (48 weeks per strategy) in the script output and CSV.
