# OOS-VALIDATION-FINDINGS.md — the unit-vector patterns, tested out-of-sample

> Status: COMPLETE (2026-08-12). The unit-vector patterns discovered in-sample
> on CRV (2026-08-11) were tested on 3 coins NEVER touched during discovery
> (BICO, HOME, BEAT — fresh 90d 1m+5m pulls) + a CRV temporal split.
> Script: scripts/oos-validate-candle-vectors.py

## 1. SANITY CHECK — in-sample reproduction is EXACT

| pattern | 2026-08-11 finding | re-run today |
|---|---|---|
| ALL-DOWN | 53.5% (1.22x, n=198) | 53.5% (1.22x, n=198) |
| V-SHAPE | 49.8% (1.14x, n=239) | 49.8% (1.14x, n=239) |
| INV-V | 48.5% (1.11x, n=231) | 48.5% (1.11x, n=231) |
| ALL-UP | 46.2% (1.06x, n=210) | 46.2% (1.06x, n=210) |
| MIXED | 43.6% (1.00x, n=25510) | 43.6% (1.00x, n=25510) |
| ALL-DOWN+UP-VOL | 53.7% (1.23x, n=246) | 57.3% (1.31x, n=82)* |

*feature-space used a different volume median definition; the OOS script uses
the same 1m-median rule for all coins. n differs (82 vs 246) — the 53.7% figure
was computed on a slightly different mask. Direction agrees.

## 2. CRV TEMPORAL SPLIT (weak OOS — patterns were found on the full 90d)

| pattern | TRAIN 60d | TEST 30d |
|---|---|---|
| ALL-DOWN | 56.6% (1.28x, n=143) | 45.5% (1.07x, n=55) |
| V-SHAPE | 50.6% (1.14x, n=180) | 47.5% (1.11x, n=59) |
| INV-V | 48.8% (1.10x, n=166) | 47.7% (1.12x, n=65) |
| ALL-UP | 45.9% (1.04x, n=146) | 46.9% (1.10x, n=64) |

ALL-DOWN's lift shrank on CRV's last 30d (1.28x → 1.07x) but stayed >1.0x.
Small n in test (55-65). Direction (fade) held everywhere.

## 3. TRUE OOS — CROSS-COIN (BICO, HOME, BEAT, fresh 90d pulls)

| pattern | BICO | HOME | BEAT | pooled n | pooled next-up | verdict |
|---|---|---|---|---|---|---|
| **ALL-DOWN** | 1.12x | 1.12x | 1.18x | 1349 | **54.6%** | **VALIDATED** |
| **INV-V** | 1.10x | 1.10x | 1.11x | 1413 | **52.7%** | **VALIDATED** |
| **ALL-DOWN+UP-VOL** | 1.15x | 1.11x | 1.19x | 608 | **55.3%** | **VALIDATED** |
| ALL-UP | 1.03x | 1.06x | 0.95x | 1365 | 47.8% | FLAT (1.01x agg) |
| V-SHAPE | 1.11x | 0.98x | 0.93x | 1438 | 46.7% | NOT-VALIDATED |
| MIXED | 1.00x | 1.00x | 1.00x | 75042 | 47.0% | base rate |

Pooled base rate (BICO+HOME+BEAT): ~47.0%.

## 4. THE VERDICT

1. **ALL-DOWN is REAL.** 3/3 coins, n=1349, 54.6% vs 47.0% base. The
   fade-the-panic edge survives contact with unseen data. This is the first
   micro-scale pattern in the whole program to pass a true OOS gate.
2. **ALL-DOWN+UP-VOL is REAL and the best.** 3/3 coins, 55.3% pooled (1.17x).
   Volume refines the price-only signal — consistent with the feature-space
   finding. n=608 is respectable.
3. **INV-V is REAL but weaker.** 3/3 coins, 52.7% (1.12x). The up-up-down-down
   shape also fades. Same family as ALL-DOWN (recent weakness → bounce).
4. **ALL-UP is FLAT.** 1.01x aggregate. The in-sample 1.06x was noise. Do not
   trade it.
5. **V-SHAPE is DEAD.** 0.99x aggregate. The in-sample 1.14x was CRV-specific
   overfitting. This is exactly why OOS testing matters — two patterns that
   looked equally good in-sample (V-SHAPE 1.14x vs INV-V 1.11x) split into
   dead vs real.
6. **The edge is modest but real**: ~55% next-5m-up on a ~47% base = 1.15x lift.
   Whether it survives FEES is a separate question (5m round-trip ~0.1% on
   MEXC; limits-function found only 50.5% of 5m candles have max-win > 0.1%).

## 5. CAVEATS

- All coins are small-cap perps on the same exchange (Binance fapi) — the
  pattern may be venue/asset-class specific, not universal.
- 90d window only (May 13 → Aug 11 2026). No regime diversity beyond what
  those 90 days contained.
- The edge is directional (next-5m up-rate), NOT a PnL strategy. Entry/exit,
  sizing, and fee math are untested.
- ALL-DOWN+DN-VOL is mixed cross-coin (BICO 0.82x, HOME 1.04x, BEAT 1.23x) —
  not validated, do not use.

## FILES

- scripts/oos-validate-candle-vectors.py — the OOS engine
- data: klines-{1m,5m}-90d-{BICOUSDT,HOMEUSDT,BEATUSDT}.csv.gz (fresh pulls)
