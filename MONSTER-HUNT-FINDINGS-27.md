# MONSTER-HUNT-FINDINGS-27.md : Tranche 23 (indicators 3401-3500)

> Status: COMPLETE (2026-08-13). Pipeline: tranche23-signals.py (117
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t23/tranche23-sweep.csv.
> Research: RESEARCH-NOTES-T23.md.

## THE VERDICT

**NO MONSTERS in 3401-3500.** 117 cells swept, 2 positive cells
(mfi_band_high, mfi_z_high, the same series), artifact-adjacent
sign flip on a dead family, thin, within the noise band. ZERO
cells survive naive-baseline + thickness. Clean kill.

## THE EVIDENCE

- 117 cells: VWAP family (roll, pct, z, acc, breakout, support,
  resistance, reversion), MFI family (div, obos, band, pct, z,
  slope, acc, breakout, breakdown, support, resistance, reversion,
  ride, touch), CMF family (div, pct, z, acc, breakout, breakdown,
  support, resistance).
- Positive cells:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h mfi_band_high | 550 | -0.108% | 40.7% | +0.009% |
  | 1h mfi_z_high | 550 | -0.108% | 40.7% | +0.009% |
- Naive-baseline (family sweep, re-derived fresh):
  - mfi_z_high: MFI z > 1.0 nets -0.070% (n=2497), z > 1.5 nets
    -0.058% (n=1363), only z > 2.0 flips to +0.009%.
    Sign-flip-on-dead-family artifact. acc 40.7% is worse than
    coin flip on the long side; the net comes from the short side.
  - mfi_band_high is the same series (band = z), same artifact.
- Documented skip: 18 options greeks (no CRV options market,
  verified in t16). 39 needs-other-data swept as kline-computable
  proxies.

## THE HONEST READ

1. **The VWAP/MFI/CMF block is dead on CRV.** The flow families
   carry no edge after fees. VWAP reversion (the classic
   institutional signal) nets -0.069% at its best threshold.
2. **The one positive is the same artifact.** Sign flip on a dead
   family at the strictest threshold, +0.009% is pure noise.
3. **The kline-proxy protocol worked again.** 39 needs-other-data
   entries swept as OHLCV proxies with documented definitions.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 23 DONE: 0 monsters. Cumulative: 1918 cells swept
  (t1-t23), 0 monsters, 20 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3501-3600 (49 kline entries) is next.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche23-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T23.md : deep research + skip protocol
- results/sweep-t23/tranche23-sweep.csv : 117 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-22.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (117/117), the positive re-derived independently to the digit
  (mfi_z_high n=550/+0.009% with the exact double-z chain),
  family sweep confirms the artifact signature, 0 em dashes, 0
  banned words.
- mfi_z wiring note: _mfi_z returns a rolling z, then _thr_high
  z-scores again (double z). A single-z variant gives n=530 and
  the same verdict: dead family, sign flip.
