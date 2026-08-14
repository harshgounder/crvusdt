# MONSTER-HUNT-FINDINGS-32.md : Tranche 28 (indicators 3901-4000)

> Status: COMPLETE (2026-08-14). Pipeline: tranche28-signals.py (107
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate() (imported from tranche27), 0.1% RT fee,
> min 30 triggers. Data: CRV 5m 90d + 1h 400d + taker ratio 1h.
> Sweep: results/sweep-t28/tranche28-sweep.csv. Research:
> RESEARCH-NOTES-T28.md.

## THE VERDICT

**NO MONSTERS in 3901-4000.** 107 cells swept, 7 positive cells, all
artifact-adjacent sign flips on dead families, all thin, all within
the noise band. ZERO cells survive naive-baseline + thickness.
Clean kill.

## THE EVIDENCE

- 107 cells: Twiggs/Accumulation/Distribution (5), Up/Down/Delta/
  CVD (12), OFI (22), VPIN (2), Trade Imbalance proxy (1),
  Aggressor/Passive/Maker/Taker Flow (4), x2 timeframes.
- Positive cells (all 1h, 7 total):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | ofi_z_high | 34 | -0.243% | 29.4% | +0.143% |
  | ofi_std_high | 34 | -0.243% | 29.4% | +0.143% |
  | ofi_reversion_low | 34 | -0.243% | 29.4% | +0.143% |
  | ofi_pct_low | 43 | +0.162% | 46.5% | +0.062% |
  | ofi_rank_low | 43 | +0.162% | 46.5% | +0.062% |
  | delta_vol_high | 236 | +0.141% | 46.6% | +0.040% |
  | ofi_ma_high | 551 | +0.102% | 47.2% | +0.001% |
- Naive-baseline (family sweeps, re-derived fresh):
  - delta_vol_high: dead at z>1.0 (net -0.089%, n=1530) and
    z>1.5 (net -0.062%, n=627), flips at z>2.0. delta>0 and
    delta<0 naive families both dead (nets -0.100%/-0.098%).
  - ofi_z_high/ofi_std_high/ofi_reversion_low: dead at z>1.0
    (net -0.096%, n=2159) and z>1.5 (net -0.040%, n=127), flips
    at z>2.0. ofi>0 and ofi<0 naive families both dead (nets
    -0.100%/-0.098%).
  - ofi_pct_low/ofi_rank_low: z-of-percentile, thin (n=43),
    noise-band.
  - ofi_ma_high: +0.001% net, pure noise (n=551).
  - All 7 positives: same artifact signature as t12-t27.
- Documented skip: 13 needs-other-data (L2 order-book class:
  Large Order Detection, Iceberg Detection, TWAP/VWAP Execution
  Metrics, Implementation Shortfall, Participation Rate, Arrival
  Price, Microprice, Fair Value, Order Book Imbalance/Depth/
  Slope, Market Depth Ratio). No L2 snapshot stream for CRV. The
  OFI recorder collects trade tape, not L2. Note: if the user
  wants these, the OFI recorder needs an L2 snapshot stream
  added.
- 41 needs-other-data swept as kline-computable proxies (Twiggs,
  Accumulation/Distribution, Tick/Delta/CVD, OFI variants, Trade
  Imbalance via taker ratio, Aggressor/Passive/Maker/Taker Flow,
  VPIN/PIN/Adjusted PIN proxies).

## THE HONEST READ

1. **The order-flow block is dead on CRV klines.** CVD, OFI, VPIN,
   flow metrics carry no edge after fees. The kline-based OFI
   proxy is a weak stand-in for real order flow; the OFI recorder
   (trade tape) is the real test, and its 2-week verdict is
   still pending.
2. **All 7 positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold, or z-of-percentile, or
   noise-band.
3. **The kline-proxy protocol worked again.** 41 needs-other-data
   swept as OHLCV + taker-ratio proxies.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 28 DONE: 0 monsters. Cumulative: 2770 cells swept
  (t1-t28), 0 monsters, 71 thin artifact-adjacent positives (all
  killed).
- The arc continues: 4001-4100 (next block).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche28-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T28.md : deep research + skip protocol
- results/sweep-t28/tranche28-sweep.csv : 107 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), imported from tranche27 (same function).
- Hostile verification (2026-08-14): fresh re-run byte-identical
  (107/107), all 7 positives re-derived independently to the
  digit (with opencode's exact _roll_mean/_roll_z definitions and
  the double-z registry wiring), family sweeps confirm the
  artifact signature, 0 em dashes, 0 banned words.
- taker_imb signal: fires only on 1h (taker ratio data exists
  only for 1h, 20.8d window). It produced no positive cell.
