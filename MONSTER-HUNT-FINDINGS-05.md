# MONSTER-HUNT-FINDINGS-05.md — Tranche 4 verdict (indicators 301-400)

> Status: COMPLETE (2026-08-13). Pipeline: tranche4-signals.py
> (30 signals x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t4/tranche4-sweep.csv (59 cells).
> NaN-fix recheck: 28 cells (alma/arch/atr z-scores) were silently dead
> (NaN warmup poisoned by cumsum in sma()); sma() made NaN-aware in
> indicator-screen.py, all 59 cells now live. Recovered cells are dead
> too, verdict unchanged.

## THE VERDICT

**NO MONSTERS in indicators 301-400.** 59 cells swept. 58 of 59
net-negative after 0.1% RT fees. One positive cell:

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| apen_low 1h (long) | 45 | +0.348% | 55.6% | **+0.248%** |

apen_low = Approximate Entropy of close < 0.1 (highly structured,
low-complexity regime), traded long. n=45 = 45 trades in 90d of 1h
bars, about 1 per 2 days. Second thin positive cell in a row
(vol_runz_low 1h short was the tranche-3 one).

## THE EVIDENCE

- 5m: all 30 cells net -0.08% to -0.10% (fee floor, as established)
- 1h: 28 cells net -0.026% to -0.10%; the apen_low cell above
- Best 1h cells after apen_low: atr_med_high -0.004%, atr_rob_low
  -0.026%, candle_marubozu_up -0.032%, atr_log_low -0.039%
- Lifts: all within +/-0.35% (noise band except the one cell)
- Accuracies: 34.4-55.6%, no consistent directional edge
- Families swept: A/D line (z, slope), ALMA (z), Approximate Entropy,
  ARCH(1) vol, 5 representative ATR variants (EMA/median/HMA/log/
  robust), harmonic retracement (swing-based), candlestick shapes
  (doji, marubozu, hammer, shooting star, gaps)

## THE HONEST READ

1. **Tranche 4 = same verdict as tranches 1-3: nothing real.**
   The 301-400 bucket is A/D variants, harmonic approximations,
   candlestick shapes, and 43 ATR variants (collapsed to 5
   representative implementations). None carry a net edge on CRV
   after fees, except the one thin apen_low cell.
2. **apen_low 1h is a funnel candidate, not a monster.** n=45 is
   barely above the 30-trigger floor. It is a regime signal (low
   complexity = quiet, structured market), and the tranche-1 funnel
   already showed regime matters on CRV 1h. It joins vol_runz_low 1h
   on the candidate list for a combined regime pass, with the
   multiple-testing caveat printed: 59 cells at 5% FP expects ~3
   spurious, and this is the single best of 59.
3. **The pipeline is proven a fourth time.** 30 new primitives mapped
   (A/D, ALMA, ApEn, ARCH, 5 ATR variants, swing retracement, candle
   shapes), no-lookahead enforced, fees applied, honest kill
   delivered. The NaN-warmup bug was caught, proven, and fixed
   without changing any NaN-free result (verified identical).
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-4 (indicators 1-400): 0 monsters, 2 thin candidates
  (vol_runz_low 1h short, apen_low 1h long).
- Tranche 5 (401-500) continues into the ATR-variant tail, moving
  averages (ALMA variants, Andrew's), and the first pattern-based
  families. The ATR tail collapses to the same 5 representatives.
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche4-signals.py — 30 new primitives + signals
- results/sweep-t4/tranche4-sweep.csv — 59 ranked cells
- This doc.

## NOTE (pipeline integrity)

- sma() in indicator-screen.py made NaN-aware (2026-08-13): windows
  containing NaN return NaN instead of cumsum-propagating NaN through
  the whole series. Verified: NaN-free inputs produce byte-identical
  output (tranche 1-2 numbers unchanged); NaN-warmup inputs now
  produce valid z-scores. This recovered 28 tranche-4 cells and 4
  tranche-3 cells (stoch_z) that were silently dead.
- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3 path.
