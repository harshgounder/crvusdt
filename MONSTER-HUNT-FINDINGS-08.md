# MONSTER-HUNT-FINDINGS-08.md : Tranche 7 verdict (indicators 601-700)

> Status: COMPLETE (2026-08-13). Pipeline: tranche7-signals.py
> (52 defined, 48 fired 5m / 47 fired 1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t7/tranche7-sweep.csv (95 cells).

## THE VERDICT

**NO MONSTERS in indicators 601-700.** 95 cells swept. 93 of 95
net-negative after 0.1% RT fees. The two positive cells are noise:

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| dolph_z_low 1h (short) | 319 | -0.113% | 42.3% | +0.014% |
| dolph_z_high 1h (short) | 301 | -0.106% | 39.2% | +0.006% |

Both are short-side flips (negative conditional mean) with net
+0.014% and +0.006%: inside the noise band, not candidates. No
naive-baseline check needed: there is no positive family signal to
check.

## THE EVIDENCE

- 5m: all 48 cells net -0.07% to -0.10% (fee floor, as established)
- 1h: 45 cells net -0.033% to -0.10%; the two dolph cells above
- Next best 1h: hema_z_high -0.033% (n=395), ent_adx_low -0.041%
  (n=1224), epanech_z_low -0.042% (n=446)
- Families swept: 11 adaptive/weighted MAs (DEMA, HEMA, HMA, KAMA,
  FRAMA, JMA approx, Gaussian, Hann, Kaiser, Epanechnikov,
  Dolph-Chebyshev), entropy-of-X (ADX, ATR, CMF, MACD, MFI, OBV,
  volume), return entropies (differential, increment, joint), Hurst
  (R/S, DFA), fractal dimension (Higuchi), robust means (Huber,
  Hodges-Lehmann)
- Skipped honestly: IV/vol-surface families (603-611, 613-619,
  624-628, 636-642, 656-657, 659-662, 691-692, 700) need options
  data or are non-kline signals; jackknife/James-Stein/empirical-
  Bayes means collapse to the sample mean (already swept as zscore
  in tranche 1)

## THE HONEST READ

1. **Tranche 7 = same verdict as tranches 1-6: nothing real.**
   The 601-700 bucket was the plan's predicted "novel signal"
   bucket: entropy, Hurst, fractal dimension, adaptive MAs. None
   carry a net edge on CRV after fees. The two dolph cells are
   noise (net +0.014%/+0.006%).
2. **The novel-signal hypothesis is now tested, and it failed on
   CRV.** Entropy of indicators, Hurst regime, fractal dimension,
   and adaptive smoothing all carry no directional information for
   the next bar after fees. This is a real finding: it closes the
   "novel signal hides in the other bucket" hypothesis from
   FINDINGS-03.
3. **The pipeline is proven a seventh time.** 52 new primitives
   mapped, no-lookahead enforced, fees applied, honest kill
   delivered.
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-7 (indicators 1-700): 0 monsters, 3 thin candidates
  (vol_runz_low 1h long, apen_low 1h long, 3-doji compression 1h
  long), 3 artifacts exposed (cdl_3black, cdl_xsidegap3,
  cdl_tasuki_gap), 1 hypothesis closed (novel-signal bucket).
- Tranche 8 (701-800) continues into the K/L/M families: Keltner,
  KST, linear regression, MACD variants, and the first mean-reversion
  families.
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche7-signals.py : 52 new primitives + signals
- results/sweep-t7/tranche7-sweep.csv : 95 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3/4/5/6 path.
- Hurst/fractal/entropy primitives are windowed (256-bar windows,
  stride 1) and slow; the sweep ran in ~2 min per TF.
