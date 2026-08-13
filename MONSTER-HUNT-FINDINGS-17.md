# MONSTER-HUNT-FINDINGS-17.md : Tranche 13 (indicators 2101-2200)

> Status: COMPLETE (2026-08-13). Pipeline: tranche13-signals.py (115
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t13/tranche13-sweep.csv.
> Research: RESEARCH-NOTES-T13.md (9 needs-other-data entries).

## THE VERDICT

**NO MONSTERS in 2101-2200.** 115 cells swept (5m + 1h), 2 positive
cells, both artifact-adjacent sign flips on dead families, both thin,
both within the multiple-testing noise band. ZERO cells survive
naive-baseline + thickness. Clean kill.

## THE EVIDENCE

- 115 cells: Donchian derived (5), Chaikin Vol (2), HV/RV (6),
  volatility stats (persistence, half-life, MR speed, autocorr, long
  memory, entropy, complexity, SNR, noise, innovation, surprise,
  jump, break, reversal, continuation, exhaustion, derivatives,
  integral, running stats), Hurst/fractal (4), spectral clustering
  (2).
- Positive cells:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h vol_ac_high | 103 | +0.257% | 52.4% | +0.157% |
  | 1h vol_deriv_high | 392 | -0.126% | 44.1% | +0.026% |
- Naive-baseline (family sweep, re-derived fresh):
  - vol_ac_high: ac1>0.3 nets -0.081% (n=957), ac1>0.4 nets -0.086%
    (n=407), only the strictest threshold (ac1>0.5) flips to +0.157%.
    Classic sign-flip-on-dead-family artifact signature, same as
    oi_z_low/taker_low/tls_high in wave 2. The +0.157% is a
    selection artifact on the tail of a dead family.
  - vol_deriv_high: short side (cond mean -0.126%), n=392, +0.026%
    net. 27% overlap with dead hv_z_high (-0.073%), 19% with dead
    vol_regime_high (-0.094%). Thin, noise-band.
- Hurst/fractal cells: dead (hurst_high/low, fractal_high/low all
  negative). CRV's range behavior does not produce a persistent
  (H > 0.6) regime edge.
- IV (2114): documented skip, no CRV options market exists (Deribit/
  OKX/Binance options do not list CRV). Realized vol proxy already
  covered by HV/RV cells.

## THE HONEST READ

1. **Volatility family dead on CRV, now at 339 cells (t12 + t13).**
   ATR variants, Bollinger, Keltner, Donchian, HV, RV, vol stats,
   vol derivatives, running stats, Hurst, entropy, spectral: zero
   net edge after fees. The two positives are the same sign-flip
   artifact seen in every tranche.
2. **The genuinely new primitives (Hurst, entropy, spectral) are
   dead too.** CRV is a range coin; the mean-revert regime (hurst_low)
   does not carry a standalone edge either.
3. **opencode self-fixed a real bug.** vol_lm had a negative-index
   bug (loop started at 50, window needed 60); opencode caught it,
   fixed it, re-ran clean (115 rows, 0 errors). The delegation
   workflow is working: opencode codes, I verify hostile-style.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 13 DONE: 0 monsters. Cumulative: 1012 cells swept (t1-t13),
  0 monsters, 8 thin artifact-adjacent positives (all killed).
- The arc continues: 2001-11312 in tranches of 100. Next: 2201-2300.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche13-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T13.md : deep research on the 9 needs-other-data
- results/sweep-t13/tranche13-sweep.csv : 115 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-12.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (115/115), both positives re-derived independently to the digit
  (vol_ac_high n=103/+0.157%, vol_deriv_high n=392/+0.026%), family
  sweeps confirm the artifact signature, 0 em dashes, 0 banned words.
- opencode's vol_lm negative-index bug: caught, fixed, re-verified.
