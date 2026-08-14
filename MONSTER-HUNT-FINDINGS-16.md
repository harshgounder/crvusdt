# MONSTER-HUNT-FINDINGS-16.md : Tranche 12 (indicators 2001-2100)

> Status: COMPLETE (2026-08-13). Pipeline: tranche12-signals.py (224
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t12/tranche12-sweep.csv.
> Research: RESEARCH-NOTES-T12.md (8 needs-other-data entries).

## THE VERDICT

**NO MONSTERS in 2001-2100.** 224 cells swept (5m + 1h), ZERO positive
cells. Every cell nets negative after the 0.1% fee. Clean kill, the
cleanest tranche yet: not even a thin noise-band positive to chase.

## THE EVIDENCE

- 224 cells: ATR smoothing variants (24 smoothers x z-high/low),
  ATR derived (NATR, RATR, ATRP, percentile, z-score, ratio, slope,
  acceleration), Bollinger family (18 cells), Keltner (5), Donchian
  (3), needs-other-data proxies (8: bootstrap ATR, Chandelier,
  Kalman Bollinger).
- Top cells (all negative):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h atr_vidya_z_high | 573 | -0.063% | 45.9% | -0.037% |
  | 1h atr_zlema_z_high | 742 | -0.061% | 43.4% | -0.038% |
  | 1h donch_pos_low | 511 | -0.058% | 42.9% | -0.042% |
  | 1h atr_ema_z_high | 751 | -0.054% | 44.5% | -0.045% |
  | 1h atr_hma_z_low | 175 | +0.055% | 45.1% | -0.045% |
- Best net is -0.037%, all below the fee floor. The ATR/Bollinger/
  Keltner/Donchian families are dead on CRV after fees, same verdict
  as the volatility cells in t1/t3/t7/t11.

## THE HONEST READ

1. **Volatility family = dead on CRV, confirmed at scale.** 24 ATR
   smoothing variants, 6 ATR derived stats, 18 Bollinger cells, 5
   Keltner, 3 Donchian: zero net edge after fees. CRV is a range coin
   (94-97.6% range bars at every TF), volatility regime cells carry
   no standalone edge.
2. **The 8 needs-other-data proxies are dead too.** Bootstrap ATR,
   Chandelier break, Kalman Bollinger: all negative. The deep
   research (RESEARCH-NOTES-T12.md) predicted this: trend-break and
   volatility-regime signals on a range coin. The sweep ran them
   anyway: exhaustive, not vibes-based.
3. **opencode authored the script, hostile verification passed.**
   First opencode-coded tranche. Verification: syntax clean, 0 em
   dashes, 0 banned words, evaluate() shift-once confirmed, fresh
   re-run byte-identical (224/224), 0 positive cells, independent
   re-derivation of atr_vidya_z_high and donch_pos_low matches to
   the digit (n=573/-0.037%, n=511/-0.042%).

## WHAT THIS MEANS FOR THE HUNT

- Tranche 12 DONE: 0 monsters. Cumulative: 1094 cells swept (t1-t12),
  0 monsters, 6 thin artifact-adjacent positives (all killed).
- The arc continues: 2001-11312 in tranches of 100, priority order
  (kline-computable first, needs-other-data deep-researched per data
  class). Next: 2101-2200.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche12-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T12.md : deep research on the 8 needs-other-data
- results/sweep-t12/tranche12-sweep.csv : 224 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-11.
- Hostile verification (2026-08-13): fresh re-run byte-identical,
  independent re-derivation of 2 top cells exact, 0 em dashes, 0
  banned words, 0 positive cells.
- The 3 initial verify FAILs were verify-script bugs (literal FEE/
  MIN_TRIG string check vs constants; vidya CMO window definition),
  not pipeline bugs. Both resolved: constants confirmed, vidya
  matches the brief's window-local CMO definition to the digit.
