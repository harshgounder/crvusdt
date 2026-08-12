# FEATURE-SPACE-FINDINGS.md — the coin pair in its basic dimensions

> Status: COMPLETE (2026-08-11). User's idea: vectors live in a space; a
> candle's axes aren't just price. Take every basic element a coin pair can
> be represented by, make them the dimensions, and do the vector
> decomposition in THAT space.

## THE DIMENSIONS (what a perp state IS)

| Group | Dimensions | Data (90d backtest) |
|---|---|---|
| LEVELS | price, funding rate, OI, spread | price ✅ funding ✅ OI 🔒 spread 🔒 |
| FLOWS | return, volume, range, taker imbalance | return ✅ volume ✅ range ✅ taker 🔒 |
| SHAPE | close position, high/low position, path ratio | ✅ (from candle-vectors) |
| CONTEXT | hour, weekday, regime, BTC state | hour ✅ weekday ✅ regime ✅ BTC 🔒 |

🔒 = live recorder only (34 snapshots) — NOT backtestable yet. OI/taker/L2
are the missing dimensions; they need the recorder running for ~90d before
they can enter the space.

## 1. IDENTITIES in the full space (5m vector vs sum of 5 1m vectors)

- return: max |sum(1m) − 5m| = 1.00e-04 — EXACT
- volume: max |sum(1m) − 5m| = 9.31e-10 — EXACT (volume is additive)
- range: envelope holds in 25,907/25,919 bars (100%)
- funding: only 3,240/25,919 5m bars covered by an hourly funding — the
  funding dimension is SPARSE at 5m scale (1h cadence). Flagged: funding
  joins the space at 1h, not 5m.

## 2. PER-DIMENSION POWER (sign → next 5m direction, base 43.8%)

- funding +: 44.8% (1.02x) | funding −: 44.2% (1.01x) — weak alone
- hour-of-day: 16:00 UTC 46.8% (1.07x), 23:00 46.6% (1.06x), 12:00 46.0%
  (1.05x), 22:00 40.8% (0.93x), 10:00 41.2% (0.94x) — mild, consistent
  with the hour-18 1h pattern (down-bias in the afternoon UTC)

## 3. JOINT PATTERNS — THE DISCOVERY (ret + volume signs of the 5 1m components)

ret-count (up 1m bars in the 5m):
  0/5 up → 46.8% (1.07x, n=1944)   ← fade the all-down
  5/5 up → 40.8% (0.93x, n=147)    ← fade the all-up
  monotone: the more up-bars, the lower the next-up rate

vol-count (high-vol 1m bars in the 5m):
  0/5 high-vol → 42.1% (0.96x)     ← quiet bars, continuation down
  5/5 high-vol → 48.4% (1.10x, n=4426) ← loud bars, reversal up

THE JOINT (the volume dimension DISCRIMINATES):
  ALL-DOWN ret (price-only):        46.8% (1.07x, n=1944)
  ALL-DOWN ret + ALL-UP vol:        53.7% (1.23x, n=246)   ← +6.9pp over price-only
  ALL-DOWN ret + ALL-DOWN vol:      42.2% (0.96x, n=365)   ← −4.6pp

  → "5 down 1m bars on HIGH volume" = capitulation → next 5m up 53.7%.
  → "5 down 1m bars on LOW volume" = drift → next 5m up only 42.2%.
  The volume axis splits the price pattern into two OPPOSITE predictions.
  This is the first multi-dimension signal that beats the price-only
  unit-vector pattern (53.5% ALL-DOWN from candle-vectors).

## 4. CONTEXT

- funding terciles: 1.00x / 1.02x — no edge alone at 5m
- hour-of-day: mild (1.05-1.07x at 12/16/23 UTC)

## WHAT THIS MEANS

1. The vector decomposition generalizes: return and volume are EXACT sums
   across scales; range is an envelope. The "5m = sum of 5 1m" identity
   holds in the full space, not just price.

2. The volume dimension is the first NEW element found this session that
   adds predictive power on top of price patterns. The joint
   ALL-DOWN+ALL-UP-vol (53.7%, 1.23x) is the strongest micro pattern
   measured so far — stronger than the price-only 53.5%.

3. The missing dimensions (OI, taker, L2) are the next frontier — they
   need the live recorder to accumulate data. The recorder has been
   running since 10:50 today (44K+ trades, 59K L2 lines); ~90d of
   accumulation makes them backtestable.

## NEXT

- Walk-forward the joint pattern (ALL-DOWN ret + ALL-UP vol → long next 5m)
  through the 11-fold harness — does 53.7% survive out-of-sample?
- ✅ OOS UPDATE (2026-08-12): ANSWERED — see OOS-VALIDATION-FINDINGS.md.
  ALL-DOWN+UP-VOL VALIDATED 3/3 coins, pooled 55.3% vs 47.0% base (n=608),
  the BEST pattern in the OOS battery. Price-only ALL-DOWN 54.6% (n=1349).
- Add weekday + regime context to the joint pattern
- Let the recorder accumulate OI/taker/L2 for the full space
