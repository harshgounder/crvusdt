# MONSTER-HUNT-FINDINGS-28.md : Tranche 24 (indicators 3501-3600)

> Status: COMPLETE (2026-08-13). Pipeline: tranche24-signals.py (134
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t24/tranche24-sweep.csv.
> Research: RESEARCH-NOTES-T24.md.

## THE VERDICT

**NO MONSTERS in 3501-3600.** 134 cells swept, 5 positive cells, all
artifact-adjacent sign flips on dead families, all thin, all within
the noise band. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 134 cells: Chaikin Oscillator family (16), A/D line family (8),
  NVI/PVI family (6), EOM family (7), x2 timeframes.
- Positive cells:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h chaikin_support_high | 294 | +0.106% | 46.3% | +0.006% |
  | 1h chaikin_resistance_low | 294 | +0.106% | 46.3% | +0.006% |
  | 1h eom_div_high | 353 | +0.126% | 48.2% | +0.026% |
  | 1h eom_pct_low | 70 | +0.116% | 45.7% | +0.016% |
  | 1h eom_z_low | 284 | -0.158% | 42.6% | +0.058% |
- Naive-baseline (family sweeps, re-derived fresh):
  - chaikin_support_high: 100% subset of dead chaikin>0 (net
    -0.092%, n=4769). Sign flip on a dead family.
  - eom_z_low: EOM z < -1.0 nets -0.087% (n=1479), z < -1.5 nets
    -0.053% (n=703), only z < -2.0 flips to +0.058%.
    Sign-flip-on-dead-family artifact.
  - eom_div_high: thin (+0.026%, n=353), noise-band.
  - eom_pct_low: thin (+0.016%, n=70), noise-band.
- Documented skip: 2 not-a-signal (NVI/PVI base indices, variants
  are the signals). 49 needs-other-data swept as kline-computable
  proxies.

## THE HONEST READ

1. **The flow-oscillator block is dead on CRV.** Chaikin, A/D,
   NVI, PVI, EOM carry no edge after fees.
2. **All 5 positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold, or 100% subset of a dead
   family. The strongest (eom_z_low +0.058%) is still noise-band.
3. **The kline-proxy protocol worked again.** 49 needs-other-data
   entries swept as OHLCV proxies with documented definitions.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 24 DONE: 0 monsters. Cumulative: 1855 cells swept
  (t1-t24), 0 monsters, 25 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3601-3700 (46 kline entries) is next.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche24-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T24.md : deep research + skip protocol
- results/sweep-t24/tranche24-sweep.csv : 134 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-23.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (134/134), all 5 positives re-derived independently to the
  digit (chaikin_support_high n=294/+0.006%, eom_div_high
  n=353/+0.026%, eom_pct_low n=70/+0.016%, eom_z_low
  n=284/+0.058%), family sweeps confirm the artifact signature,
  0 em dashes, 0 banned words.
- eom_pct note: the percentile uses <= (rank of current value
  within window), which matches the committed CSV. A strict <
  variant gives n=55 and the same verdict: dead family, noise.
