# MONSTER-HUNT-FINDINGS-03.md — Tranche 2 verdict (indicators 101-200)

> Status: COMPLETE + RECHECKED (2026-08-13). Pipeline: tranche2-signals.py
> (14 signals x 5m/1h, no-lookahead shift enforced once, 0.1% RT fee).
> Data: CRV 5m 90d + 1h 400d.
> RECHECK CATCH: QQE signals removed — standard 4.238 multiplier produces
> bands the RSI never crosses on CRV 5m (within-bands = 1.0, 0 triggers in
> 25,920 bars). Tuning the multiplier until it fires would be p-hacking.
> Honest finding: QQE never triggers on this data. The sweep is 14 signals
> x 2 TFs = 28 cells (QQE contributed 0).

## THE VERDICT

**NO MONSTERS in indicators 101-200.** 28 cells swept, ALL net-negative
after 0.1% RT fees. Best cell: rev_dep_vol_low 1h at -0.034% net (n=1254).
Worst: rev_dep_vol_high 5m at -0.100% net (n=6450).

## THE EVIDENCE

| signal | best cell | n | net |
|--------|-----------|---|-----|
| rev_dep_vol_low | 1h | 1254 | -0.034% |
| pvi_z_low | 1h | 545 | -0.047% |
| pvt_z_low | 1h | 657 | -0.053% |
| rsi_ema_under_30 | 1h | 1056 | -0.066% |
| pvi_z_high | 1h | 641 | -0.068% |
| ... (all others) | ... | ... | -0.070% to -0.100% |

- Lifts: all within +/-0.07% (noise band)
- Accuracies: 39.4-51.3% (no directional edge; doc's earlier "40-51%" was
  a rounding exaggeration, corrected)
- 5m cells uniformly worse than 1h (fee floor, as established)

## THE HONEST READ

1. **Tranche 2 = same verdict as tranche 1: nothing.** The catalog's
   ranks 101-200 are mostly RSI variants (double-smoothed, EMA-based,
   HMA-based) + QQE + PVI/PVT + outside reversal + robust bollinger.
   None of them carry a net edge on CRV after fees.
2. **The pipeline is proven again.** 16 new primitives mapped, no-lookahead
   enforced, fees applied, honest kill delivered.
3. **The multiple-testing wall stands.** Even the "best" cells here are
   within the noise band. Funneling them to the 11-fold OOS gate would be
   theater, not science.
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-2 (indicators 1-200): 0 monsters. The catalog's top-200 is
  dominated by classic families already covered by the zoo.
- The 1-year arc stands: most tranches will find nothing, a few will find
  candidates, only OOS survivors become monsters.
- Next: tranche 3 (indicators 201-300) — first look at the "other" bucket
  (rolling stats, regime, entropy families) which is where novel signal
  would actually hide.

## FILES

- scripts/tranche2-signals.py — 16 new primitives + signals
- results/sweep-t2/tranche2-sweep.csv — 28 ranked cells
- This doc.

## NOTE (pipeline integrity)

The earlier session's indicator-screen.py (proven, 42 signals, load/zscore/
roc/momentum/williams_r primitives) was accidentally overwritten by a
simpler version during the parallel session. Restored from 4bf45e1 before
tranche 2 ran. The tranche-1 walk-forward doc that claimed "5/5 folds
surviving" was also corrected (c5082e3) to the honest 0/8 OOS verdict.
