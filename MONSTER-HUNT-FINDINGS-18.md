# MONSTER-HUNT-FINDINGS-18.md : Tranche 14 (indicators 2201-2300)

> Status: COMPLETE (2026-08-13). Pipeline: tranche14-signals.py (59
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t14/tranche14-sweep.csv.
> Research: RESEARCH-NOTES-T14.md (17 needs-other-data entries).

## THE VERDICT

**NO MONSTERS in 2201-2300.** 59 cells swept (5m + 1h), 1 positive
cell (1h wave_low, net +0.004%), which is pure noise: the thinnest
positive in the whole hunt, a sign flip on a dead family at the
strictest threshold. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 59 cells: activation transforms of vol (16), DFA (2), Lyapunov
  proxy (2), wavelet proxy (2), EMD proxy (2), HMM proxy (6),
  seasonality (4), plus regime/state/phase/cycle cells.
- Positive cell:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h wave_low | 188 | -0.103% | 42.0% | +0.004% |
- Naive-baseline (family sweep, re-derived fresh):
  - wave_low: high-freq energy share z < -1.0 nets -0.057% (n=2183),
    z < -1.5 nets -0.070% (n=755), only z < -2.0 flips to +0.004%.
    Sign-flip-on-dead-family artifact, same signature as every
    previous positive. And +0.004% is 4 basis points: pure noise.
- Documented skips: 66 options-only entries (greeks, IV, spreads,
  term structure, surface, smile, skew, etc.): no CRV options market
  exists (Deribit/OKX/Binance options do not list CRV). Meta
  entries (market/venue/instrument) and duplicates of t12/t13 cells
  (Kalman, entropy, complexity, fractal, Hurst) skipped honestly.
- Seasonality cells (hour-of-day, day-of-week): dead. No
  time-of-day edge on CRV 1h.

## THE HONEST READ

1. **The "Volatility Running X" block is naming spam with a few
   real primitives.** 66 of 100 entries are options-only (not
   computable for CRV), 8 are activation transforms of the dead vol
   family, 8 are duplicates of t12/t13 cells. The genuinely new
   primitives (DFA, Lyapunov, wavelet, EMD proxy, HMM proxy,
   seasonality) are all dead.
2. **wave_low at +0.004% is the weakest positive in the hunt.** It
   is the artifact signature at its purest: dead family, sign flip
   at the strictest threshold, net below any meaningful edge.
3. **opencode workflow proven again.** 59 cells, 0 errors, self-
   cleaned placeholder code, hostile verification passed (9/9,
   fresh re-run byte-identical, wave_low re-derived to the digit).

## WHAT THIS MEANS FOR THE HUNT

- Tranche 14 DONE: 0 monsters. Cumulative: 1071 cells swept (t1-t14),
  0 monsters, 9 thin artifact-adjacent positives (all killed).
- The arc continues: 2001-11312 in tranches of 100. Next: 2301-2400.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche14-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T14.md : deep research on the 17 needs-other-data
- results/sweep-t14/tranche14-sweep.csv : 59 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-13.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (59/59), wave_low re-derived independently to the digit (n=188,
  +0.004%), family sweep confirms the artifact signature, 0 em
  dashes, 0 banned words.
- wave_energy definition: full FFT (128 bins, top half = 64 bins),
  per the brief. An rfft variant (65 bins) gives different counts
  (n=538 at z<-2) but the same verdict: dead family, sign flip.
