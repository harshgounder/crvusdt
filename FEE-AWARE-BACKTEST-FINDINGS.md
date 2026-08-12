# FEE-AWARE-BACKTEST-FINDINGS.md — does the validated edge survive fees?

> Status: COMPLETE (2026-08-12). Step 1 of the quantum-lane next-steps
> (README). Question: the OOS battery validated ALL-DOWN (54.6%) and
> ALL-DOWN+UP-VOL (55.3%) predicting the next 5m candle is UP. Win rate
> alone doesn't make money — the 0.1% taker round trip can eat a 55% edge
> if the average move is smaller than the fee. This test measures it.
> Script: scripts/fee-aware-backtest.py

## THE SETUP (honest design)

- Pattern completes at close of 5m bar T (its 5 x 1m components).
- Trade: LONG at open of bar T+1, exit at close of bar T+1. No SL/TP —
  the pattern's claim is directional, so hold-the-bar is the cleanest test.
- Fees: Binance taker 0.05%/side (0.10% round trip) vs MEXC 0/0 vs
  Binance + 0.01%/side slippage.
- Universe: CRV + BICO + HOME + BEAT (the OOS-validated set), 90d,
  per-coin AND pooled (pooled = per-coin net returns combined — masks are
  per-coin index arrays, concatenating them against concatenated prices
  would index wrong data; fixed mid-run).
- Baseline: ALL-BARS (every 5m bar long-hold) at each fee level.

## THE RESULTS (pooled, 90d)

| pattern | venue | n | win | mean/tr | cum |
|---|---|---|---|---|---|
| ALL-DOWN | Binance | 1547 | 47.3% | **-0.027%** | -41.8% |
| ALL-DOWN | MEXC 0/0 | 1547 | 54.4% | **+0.073%** | +112.9% |
| ALL-DOWN | Binance+slip | 1547 | 45.3% | -0.047% | -72.8% |
| ALL-DOWN+UP-VOL | Binance | 690 | 51.3% | **-0.014%** | -9.8% |
| ALL-DOWN+UP-VOL | MEXC 0/0 | 690 | 55.5% | **+0.086%** | +59.2% |
| ALL-DOWN+UP-VOL | Binance+slip | 690 | 50.0% | -0.034% | -23.6% |
| ALL-BARS baseline | Binance | 103674 | 35.8% | -0.097% | -10021% |
| ALL-BARS baseline | MEXC 0/0 | 103674 | 46.3% | +0.003% | +346% |

## THE VERDICT

1. **On Binance (0.1% round trip): NOT TRADEABLE.** The 54.6%/55.3% win
   rates collapse to 47.3%/51.3% after fees, mean per trade is NEGATIVE.
   Only ~47-51% of trades even move more than the 0.1% round trip
   (gross>0.1% column). This is the fee-trap mechanism the
   LIMITS-FUNCTION-FINDINGS predicted for 1m — now measured at 5m: the
   median 5m CRV move is ~0.1%, the fee eats the edge exactly.
2. **On MEXC (0/0 fees): TRADEABLE but thin.** ALL-DOWN +0.073%/tr
   (+112.9% cumulative over 90d, n=1547), ALL-DOWN+UP-VOL +0.086%/tr
   (+59.2%). Both beat the ALL-BARS MEXC baseline (+0.003%/tr) by ~20-25x
   — the edge is real, the venue is the difference.
3. **BEAT is the star coin.** Per-coin MEXC: BEAT ALL-DOWN +0.167%/tr
   (58.5% win, +100.4% cum, n=600); BEAT ALL-DOWN+UP-VOL +0.249%/tr
   (59.4% win, +69.9% cum, n=281). HOME positive (+18.3%), CRV marginal
   (+4.8% ALL-DOWN / +4.2% UP-VOL), BICO NEGATIVE even on MEXC (-10.6% /
   -15.5%) — BICO's fee-free edge is still not there, it's the weakest
   coin in the OOS set.
4. **Slippage 0.01%/side doesn't change the verdict.** MEXC stays
   positive, Binance stays negative. Real execution at MEXC maker 0%
   could only improve the entry.
5. **Scale of the opportunity (honest):** ~0.07-0.09%/trade at full
   notional, ~2-4 signals/day/coin across the set. That's ~+0.3-0.6%/day
   at full notional on MEXC. Positive EV, still NOT 10%/day — the goal
   needs ~15-30x more edge. But it's the FIRST quantified
   post-fee-positive micro pattern in the whole lab.

## NEXT (from here)

- Paper-trade BEAT ALL-DOWN+UP-VOL on MEXC (the cleanest candidate:
  +0.249%/tr, 59.4% win) — 2-4 weeks of live fills before any capital.
- Step 2: per-session Hawkes fits (03:00/16:00/17:00 UTC orbits) to test
  whether intensity conditioning can push 55.5% higher.
- Step 3: intensity-as-feature on this backtest — high-local-intensity
  ALL-DOWN+UP-VOL vs low — the quantum-to-candle bridge.
- MEXC API integration is the enabling work if this goes live.

## FILES

- scripts/fee-aware-backtest.py — the engine (per-coin + pooled, 3 fee
  regimes, hold-the-bar)
- Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d{-SYM}.csv.gz
