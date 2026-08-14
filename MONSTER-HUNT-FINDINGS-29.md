# MONSTER-HUNT-FINDINGS-29.md : Tranche 25 (indicators 3601-3700)

> Status: COMPLETE (2026-08-13). Pipeline: tranche25-signals.py (162
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t25/tranche25-sweep.csv.
> Research: RESEARCH-NOTES-T25.md.

## THE VERDICT

**NO MONSTERS in 3601-3700.** 162 cells swept, 8 positive cells, all
artifact-adjacent sign flips on dead families, all thin, all within
the noise band. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 162 cells: Force Index family (9), VPT family (8), PVT family (8),
  VWMACD family (18), VWRSI family (4), x2 timeframes.
- Positive cells (all 1h):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | force_pct_high | 51 | -0.120% | 43.1% | +0.021% |
  | force_pct_low | 88 | +0.187% | 52.3% | +0.087% |
  | vpt_breakout_high | 45 | -0.176% | 40.0% | +0.077% |
  | pvt_breakout_high | 45 | -0.176% | 40.0% | +0.077% |
  | vwmacd_breakout_high | 177 | +0.156% | 48.6% | +0.056% |
  | vwmacd_support_low | 186 | +0.143% | 45.7% | +0.042% |
  | vwmacd_resistance_high | 186 | +0.143% | 45.7% | +0.042% |
  | vwrsi_high | 373 | +0.154% | 49.3% | +0.053% |
- Naive-baseline (family sweeps, re-derived fresh):
  - force_pct_high/low: force>0 nets -0.095% (n=4193), force<0 nets
    -0.092% (n=4361). Sign flips on a dead family.
  - vpt_breakout_high: vpt>MA nets -0.084% (n=4761); breakout z>1.0
    nets -0.088% (n=261), only z>2.0 flips to +0.077%.
  - vwmacd_breakout_high: vwmacd>0 nets -0.082% (n=4012); breakout
    z>1.0 nets -0.096% (n=801), only z>2.0 flips to +0.056%.
  - vwmacd_support_low/resistance_high: 100% subset of dead
    vwmacd>0 family, sign flip.
  - vwrsi_high: 11% overlap with dead rsi14_z>2 (net -0.029%),
    +0.053% is noise-band (n=373).
- Documented skip: 2 not-a-signal (NVI/PVI base indices, variants
  are the signals). 35 needs-other-data swept as kline-computable
  proxies. 19 not-a-signal entries swept (misclassified, all
  kline-computable).

## THE HONEST READ

1. **The volume-flow block is dead on CRV.** Force, VPT, PVT,
   VWMACD, VWRSI carry no edge after fees.
2. **All 8 positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold, or 100% subset of a dead
   family. The strongest (force_pct_low +0.087%) is still
   noise-band (n=88).
3. **The kline-proxy protocol worked again.** 35 needs-other-data
   + 19 misclassified not-a-signal entries swept as OHLCV proxies.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 25 DONE: 0 monsters. Cumulative: 2214 cells swept
  (t1-t25), 0 monsters, 33 thin artifact-adjacent positives (all
  killed).
- The arc continues: 3701-3800 (77 kline entries) is next.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche25-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T25.md : deep research + skip protocol
- results/sweep-t25/tranche25-sweep.csv : 162 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-24.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (162/162), all 8 positives re-derived independently to the
  digit (with opencode's exact _ema seed at index 0), family
  sweeps confirm the artifact signature, 0 em dashes, 0 banned
  words.
- _ema seed note: opencode's _ema seeds at index 0 with x[0] (no
  warmup). A warmup-seeded variant gives different masks but the
  same verdict: dead families, sign flips.
