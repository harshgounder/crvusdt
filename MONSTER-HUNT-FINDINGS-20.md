# MONSTER-HUNT-FINDINGS-20.md : Tranche 16 (indicators 2401-2800, options/IV block)

> Status: COMPLETE (2026-08-13). Pipeline: tranche16-signals.py (76
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV
> 5m 90d + 1h 400d. Sweep: results/sweep-t16/tranche16-sweep.csv.
> Research: RESEARCH-NOTES-T16-19.md (374 options-only entries).

## THE VERDICT

**NO MONSTERS in 2401-2800.** 76 cells swept (the 25 kline-computable
entries x 2 tfs + derived), 2 positive cells, both artifact-adjacent
sign flips on dead families, both thin, both within the noise band.
ZERO cells survive naive-baseline + thickness. Clean kill.

## THE EVIDENCE

- 76 cells: finite-difference IV proxy, risk-neutral moments
  (skew/kurt), IV skew proxy, conversion/conversion-reversal proxies,
  VIX-style proxy (percentile, z-score, regime, mean reversion,
  persistence), vol swap price/strike/realized/PnL, forward vol,
  variance risk premium, vol-of-vol skew.
- Positive cells:
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | 1h iv_convrev_low | 252 | -0.167% | 43.7% | +0.067% |
  | 1h vix_persist_high | 168 | +0.119% | 45.8% | +0.019% |
- Naive-baseline (family sweeps, re-derived fresh):
  - iv_convrev_low: convrev z < -1.0 nets -0.094% (n=1443), z < -1.5
    nets -0.061% (n=651), only z < -2.0 flips to +0.067%.
    Sign-flip-on-dead-family artifact, same signature as every
    previous positive.
  - vix_persist_high: ac z > 1.0 nets -0.083% (n=2269), z > 1.5 nets
    -0.088% (n=755), only z > 2.0 flips to +0.019%. Same artifact.
- Documented skip: 374 options-only entries (IV models, greeks,
  VIX family, swaps, vol-of-vol surface). RESEARCH: no CRV options
  market exists (Deribit/OKX/Binance options do not list CRV).
  The 25 kline-computable entries were swept as kline proxies.

## THE HONEST READ

1. **The options/IV block is a documented desert for CRV.** 374 of
   400 entries need options prices that do not exist for CRV. The
   kline proxies of options concepts (IV, VIX, vol swap, risk
   premium) are the same volatility family swept dead in t12-t15.
2. **Both positives are the same artifact.** Sign flip on a dead
   family at the strictest threshold. iv_convrev_low at +0.067% is
   the strongest artifact yet but still noise-band (n=252, acc
   43.7%: worse than coin flip on the long side, the net comes
   from the short side of a dead family).
3. **The skip protocol worked.** 400 entries documented in one
   research file, 25 computable cells swept, 374 skipped with
   evidence, not silently.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 16 DONE: 0 monsters. Cumulative: 1308 cells swept (t1-t16),
  0 monsters, 12 thin artifact-adjacent positives (all killed).
- The arc continues: the next kline-heavy block is 2801-3300 (445
  kline entries). That is where the next full tranches go.
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche16-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T16-19.md : deep research + skip protocol
- results/sweep-t16/tranche16-sweep.csv : 76 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as tranches 1-15.
- Hostile verification (2026-08-13): fresh re-run byte-identical
  (76/76), both positives re-derived independently to the digit
  (iv_convrev_low n=252/+0.067%, vix_persist_high n=168/+0.019%),
  family sweeps confirm the artifact signature, 0 em dashes, 0
  banned words.
- vix_persist_high autocorr definition: normalized autocovariance
  (sum(d[lag:]*d[:-lag]) / sum(d^2)), per the brief. A corrcoef
  variant gives different counts (n=379) but the same verdict:
  dead family, sign flip.
