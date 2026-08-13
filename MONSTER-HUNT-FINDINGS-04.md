# MONSTER-HUNT-FINDINGS-04.md : Tranche 3 verdict (indicators 201-300)

> Status: COMPLETE + RECHECKED (2026-08-13). Pipeline: tranche3-signals.py
> (24 defined, 22 fired x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t3/tranche3-sweep.csv (44 cells).
> RECHECK 2 (NaN fix): stoch_z_high/low were silently dead (zscore of a
> NaN-warmup series = all-NaN via cumsum propagation in sma()). Fixed
> sma() to be NaN-aware in indicator-screen.py; recovered cells are
> dead too (net -0.077% to -0.100%), verdict unchanged.

## THE VERDICT

**NO MONSTERS in indicators 201-300.** 44 cells swept. 43 of 44
net-negative after 0.1% RT fees. One marginal short-side cell:

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| vol_runz_low 1h (long) | 36 | +0.180% | 41.7% | **+0.079%** |

vol_runz_low = volatility running z-score < -2 (range compressed vs its
own 20-bar history), traded LONG (conditional mean +0.180% positive, so the evaluate()
flip rule keeps the long side; an earlier draft labeled it short, that
was wrong). n=36 = 36 trades in 400d of 1h bars, about 1 per 11 days. Thin, but it is the first tranche-3 cell
with positive net.

## THE EVIDENCE

- 5m: all 22 cells net -0.085% to -0.100% (fee floor, as established)
- 1h: 21 cells net -0.034% to -0.100%; the vol_runz_low cell above
- Lifts: all within +/-0.18% (noise band except the one cell)
- Accuracies: 39.4-51.3%, no directional edge anywhere
- Families swept: SMI, stochastic-of-CCI/MACD/RSI, stochastic z-score,
  trend persistence, volatility running z, VPT z, volume-weighted
  Bollinger/RSI/Stoch, volume z-score

## THE HONEST READ

1. **Tranche 3 = same verdict as tranches 1-2: nothing real.**
   The 201-300 bucket is stochastic variants, volume-weighted
   variants, and vol-regime signals. None carry a net edge on CRV
   after fees, except the one thin vol_runz_low short cell.
2. **vol_runz_low 1h is a funnel candidate, not a monster.** n=36 is
   barely above the 30-trigger floor. It is a vol-regime signal, and
   the tranche-1 funnel already showed vol regime matters on CRV 1h
   (z_low+vol_exp pair&trend was the top funnel cell, +0.48% IS, then
   died at the OOS gate). This cell goes on the candidate list for a
   future combined vol-regime pass, with the multiple-testing caveat
   printed: 44 cells at 5% FP expects ~2.2 spurious, and this is the
   single best of 44.
3. **The pipeline is proven a third time.** 24 primitives defined, 22 fired,
   no-lookahead enforced, fees applied, honest kill delivered.
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-3 (indicators 1-300): 0 monsters, 1 thin candidate
  (vol_runz_low 1h long).
- Tranche 4 (301-400) is the first bucket with genuinely different
  content: A/D line family, harmonic patterns (AB=CD, bats, 5-0),
  candlestick patterns, ALMA, ARCH, Approximate Entropy, and a large
  ATR-variant family (43 entries, same signal, different smoothing).
  The ATR variants collapse to a few representative implementations.
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche3-signals.py : 24 primitives (22 fired)
- results/sweep-t3/tranche3-sweep.csv : 44 ranked cells
- This doc.

## NOTE (pipeline integrity)

- indicator-screen.py restored from 4bf45e1 (see FINDINGS-03 note)
  before tranche 3 ran; tranche3-signals.py imports it for the base
  primitives (load, sma, ema, rsi, macd, cci, stochastic, zscore).
- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2 path.
