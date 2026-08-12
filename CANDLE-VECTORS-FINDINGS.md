# CANDLE-VECTORS-FINDINGS.md — the candle-as-vector decomposition

> Status: COMPLETE (2026-08-11) + OOS-validated (2026-08-12, see OOS-VALIDATION-FINDINGS.md). User's idea: each 1m candle is a vector; the
> 5m candle is the sum of 5 vectors. If we know the components, we know where
> the higher candle started, its range envelope, and where it ended. Tested
> on CRV: 1m→5m (25,919 bars), 5m→15m (8,639), 15m→1h (2,159, 90d overlap).
> ⚠️ OOS UPDATE: the in-sample table below is superseded for TRADEABILITY —
> see OOS-VALIDATION-FINDINGS.md. Verdict: ALL-DOWN VALIDATED (3/3 coins,
> 54.6% vs 47.0% base, n=1349); ALL-DOWN+UP-VOL BEST (55.3%, n=608); V-SHAPE
> DEAD (0.99x OOS); ALL-UP FLAT (1.01x). The identities (§1) stand — they're
> kline-level arithmetic, not affected by OOS.

## 1. THE IDENTITIES — YOUR MATH IS EXACT

| identity | 1m→5m | 5m→15m | 15m→1h |
|---|---|---|---|
| displacement: max \|sum(d_lo) − d_hi\| | 5e-04 | 3e-04 | 3.5e-03 |
| envelope: range_hi ≤ sum(range_lo) | 100.0% | 100.0% | 100.0% |
| path_ratio (sum range_lo / range_hi) | 2.10x | 1.72x | 2.05x |

- **The vector-sum identity HOLDS exactly** (max error ~0.0005 = float
  rounding). The 5m displacement IS the sum of the 5 1m displacements.
- **The envelope identity HOLDS**: the 5m high/low are the max/min of the
  1m highs/lows, always.
- **path_ratio ~2x**: the path inside a candle is ~2x longer than the
  candle's own range. The market walks 2 units to move 1.

## 2. THE LOSS — what the projection destroys

A 5m candle is 4 numbers (O,H,L,C); its 5 1m components are 20 numbers.
The path inside is NOT recoverable: 80% (1m→5m), 67% (5m→15m), 75%
(15m→1h) of the path information is lost in the projection. Many different
1m paths produce the same 5m candle.

**BUT the unit-vector refinement works**: we don't need the magnitudes —
the DIRECTION sequence (+ + − + −) is the recoverable skeleton, and it
carries signal (section 5).

## 3. BASE RATES — a finding on its own

| next candle | up-rate |
|---|---|
| 5m | 43.7% |
| 15m | 45.9% |
| 1h | 47.0% |

**Next-candle up-rate is BELOW 50% at every scale** (down-drift window).
Any signal that pushes next-up above ~47% is beating a negative base rate.

## 4. FEATURES — mostly flat, two exceptions

- **close_pos (CLV) at 1h scale**: close near the LOW → next 1h up 51.0%
  (n=719); close near the HIGH → next 1h up 43.1% (n=712). An 8pp spread —
  the strongest continuous feature. Fade the close.
- **dir_changes at 1h scale**: high flip-count → next 1h up 56.5% (n=216).
  Choppy 1h candles precede up-moves.
- Everything else (path_ratio, high_pos, low_pos, position weights): flat.
  No single 1m position predicts the next 5m (|r| < 0.05 everywhere).

## 5. UNIT-VECTOR PATTERNS — the real signal

| pattern | 1m→5m next-up | lift | n |
|---|---|---|---|
| **ALL-DOWN (5 red 1m)** | **53.5%** | **1.22x** | 198 |
| V-SHAPE (− − + + +) | 49.8% | 1.14x | 239 |
| INV-V (+ + − − −) | 48.5% | 1.11x | 231 |
| ALL-UP (5 green 1m) | 46.2% | 1.06x | 210 |
| MIXED | 43.6% | 1.00x | 25,510 |

- **ALL-DOWN is the strongest pattern in the whole study**: five straight
  red 1m minutes → next 5m up 53.5% (1.22x lift). Fade the panic.
- 5m→15m: ALL-DOWN 1.09x, INV-V 1.10x (n=795) — same direction, weaker.
- 15m→1h: +−+− 1.13x (n=126); V-SHAPE flips to 0.79x (n=97) — at the 1h
  scale a V-shape predicts DOWN. The pattern semantics change with scale.

## 6. BOUNDARY MOMENTUM — consistent weak fade

| last component | 1m→5m | 5m→15m | 15m→1h |
|---|---|---|---|
| last UP → next up | 42.2% (0.97x) | 43.9% (0.96x) | 45.5% (0.97x) |
| last DOWN → next up | 46.5% (1.06x) | 48.0% (1.05x) | 48.5% (1.03x) |

The last component DOWN → next candle UP at all three scales. The boundary
fades. Weak (1.03-1.06x) but consistent — the same mean-reversion force
the validated 1h strategies exploit, visible at the micro scale.

## 7. WHAT THIS MEANS

1. **The vector decomposition is mathematically exact** — the user's
   framework is sound. The 5m candle IS the sum of its 1m vectors.
2. **The unit-vector skeleton carries signal**: ALL-DOWN 1m → next 5m up
   53.5% (1.22x) is the strongest micro pattern found all session. It's
   the same fade-the-panic family as the validated 1h strategies.
3. **The cross-scale equation is a FADE, not a continuation** — consistent
   with the regime study: lower-scale patterns predict the opposite at
   higher scales.
4. **Caveats**: the pattern table above is in-sample, 90d window, n=198
   for the headline pattern. OOS validation is DONE (2026-08-12) — see
   OOS-VALIDATION-FINDINGS.md: ALL-DOWN validated 3/3 coins (54.6% vs
   47.0% base, n=1349), V-SHAPE/ALL-UP dead. The 1.22x lift at 43.7%
   base = 53.5% next-up — a real but modest edge.

## FILES

- scripts/candle-vectors.py — the engine (decompose → features → patterns)
- (results CSVs: none — all output is console; add if this becomes a strategy)
