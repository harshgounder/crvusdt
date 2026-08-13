# MONSTER-HUNT-FINDINGS-15.md : Wave-2 tranche 11 (indicators 1001-2000) + needs-data bucket

> Status: COMPLETE (2026-08-13). Pipeline: tranche11-signals.py (185 cells)
> + needs-data-signals.py (12 cells). No-lookahead shift enforced once in
> evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV 5m 90d + 1h 400d
> (klines), OI/taker/ratios 1h 20.8d + 5m 41.6h (endpoint availability,
> not the requested 30d) + 400d funding (needs-data).
> Sweeps: results/sweep-t11/tranche11-sweep.csv, results/sweep-nd/needs-data-sweep.csv.

## THE VERDICT

**NO MONSTERS in indicators 1001-2000, and NO MONSTERS in the needs-data
bucket.** 185 + 12 = 197 cells swept. 6 positive cells, all thin, all
within the multiple-testing noise band. ALL 6 show the sign-flip-on-
dead-family artifact signature (family nets are negative or fee-floor
dead, the stricter cells flip to positive). ZERO cells survive
naive-baseline + thickness. Clean kills in both buckets.

## THE EVIDENCE

### Tranche 11 (1001-2000, kline-computable subset)

| best cell | n | lift | acc | net |
|-----------|---|------|-----|-----|
| rsi50_low 1h | 138 | +0.135% | 47.8% | +0.035% |
| adxr_low 1h | 151 | +0.125% | 47.7% | +0.025% |
| rsi50_high 1h | 81 | -0.121% | 43.2% | +0.021% |

- 185 cells swept (5m + 1h), 3 positive, all thin (n=81-151)
- Naive-baseline checks (family net, not lift):
  - rsi50_low: 51% overlap with dead rsi14<30 (net -0.096%), sign flip
    to +0.035%. 49% of triggers are outside the dead family (slow drift
    vs sharp drop), so not a pure subset, but the flip pattern is the
    same artifact signature seen in oi_z_low. Thin, noise-band.
  - adxr_low: 77% overlap with adx<15 which nets -0.080% (lift +0.02%,
    net dead). Stricter filter with sign flip on a dead family =
    ARTIFACT-ADJACENT by the same standard as oi_z_low.
  - rsi50_high: short-side, 70% overlap with dead rsi14>70 (short net
    -0.058%), sign flip to +0.021%. ARTIFACT-ADJACENT.
- Families swept: power/Lehmer/Heronian/Identric/contraharmonic means,
  trimmed/winsorized means, T3/ZLEMA/LSMA/QEMA, median/quantile MA,
  RSI period sweep (2,3,5,21,50,100), Laguerre RSI, StochRSI,
  RSI-of-RSI, RSI z-score/slope, slow/double-smoothed stochastic,
  stochastic z-score, stochastic of RSI, MACD histogram slope/z-score/
  zero-cross count, CCI z-score, CCI of RSI, Awesome Oscillator, CMO,
  PVO, Fisher Transform, Connors RSI, TTM momentum, QQE, SuperTrend/
  PSAR flip counts, ADXR, ADX slope, Aroon, trend persistence/lag/
  momentum/acceleration
- SKIPPED honestly: MA-cross filter meta-entries (1301-1500, ~200
  entries: validation/ML/risk filters on MA crosses, same class as t8's
  80 meta-entries, base already swept dead), "Running MeanX" naming
  spam (1204-1300, variants of sma/ema already swept), "X of
  everything" meta-entries (1639-1640, 1692-1693, 1715-1716, 1806,
  1817, 1839)

### Needs-data bucket (funding, OI, taker, long/short ratios)

| best cell | n | lift | acc | net |
|-----------|---|------|-----|-----|
| 5m oi_z_low | 31 | -0.134% | 38.7% | +0.034% |
| 1h taker_low | 69 | +0.118% | 49.3% | +0.018% |
| 1h tls_high | 156 | +0.110% | 51.3% | +0.010% |

- 12 cells swept (5m + 1h), 3 positive, all thin
- Naive-baseline checks (family NET, re-derived fresh):
  - 5m oi_z_low: ARTIFACT. 100% subset of dead oi<rollmean20 family
    (31/31 overlap, naive net -0.051%). Sign flip on a dead family =
    selection artifact.
  - 1h taker_low: ARTIFACT-ADJACENT. 100% subset of taker<1, which
    nets -0.005% (dead at the fee floor; the earlier "+0.095%" was the
    LIFT, not the net). Stricter subset flips to +0.018% (n=69). Same
    sign-flip pattern. Thin, noise-band.
  - 1h tls_high: ARTIFACT-ADJACENT. LONG when tls>1.5 (follow, not
    fade: cond.mean > 0, evaluate() picks long). 100% subset of tls>1
    LONG which nets -0.049% (earlier "+0.051%" was the lift). Sign flip
    to +0.010% (n=156). Thin, noise-band.
- Data: funding 400d (8h), OI/taker/gls/tls/tlp 1h 20.8d + 5m 41.6h
  (endpoint availability; the requested 30d was not returned for CRV).
  The 5m needs-data sample is short (~1.7 days), so 5m cells are
  weakly informative.
  futures/data endpoints cap at 30 days of history, fundingRate allows
  400d. 5m klines refreshed (were stale by ~14h, zero overlap with
  fresh needs-data).
- Funding z-score cells: dead (n=10k+, net -0.10% fee floor). Funding
  is a step function, forward-filled; z-score of a step function is
  mostly noise.

## THE HONEST READ

1. **Tranche 11 = same verdict as tranches 1-10: nothing real.**
   The 1001-2000 bucket is means/MA/RSI/MACD variants. The genuinely
   new primitives (power means, T3, ZLEMA, LSMA, Fisher, Connors RSI,
   TTM, QQE, ADXR, Aroon) carry no net edge on CRV after fees.
2. **The needs-data bucket is the first NEW data class tested, and it
   is also dead.** OI, taker ratio, long/short ratios: no edge after
   fees on CRV. All three needs-data positives (oi_z_low, taker_low,
   tls_high) are artifact-adjacent: sign flips on dead families, thin
   (n=31-156), within the noise band.
3. **The catalog's 1001-2000 carries no standalone edge on CRV.**
   Same conclusion as the top-1000: the catalog is a naming registry,
   most entries are variants of the same families, and the zoo already
   swept the core families with specific params.
4. **The pipeline is proven an eleventh and twelfth time.** 2 new
   scripts, no-lookahead enforced, fees applied, honest kills
   delivered. The needs-data alignment (exact openTime match +
   forward-fill for step series) is a new capability.

## WHAT THIS MEANS FOR THE HUNT

- Wave-2 tranche 11 (1001-2000) is DONE: 0 monsters.
- Needs-data bucket is DONE: 0 monsters.
- The 1-year arc continues: the catalog beyond 2000 holds the same
  families; the next tranches would be diminishing returns. The
  higher-value next steps: (a) monthly re-test of the 4 registry
  entries, (b) universe expansion beyond CRV (regime-conditioned
  variants of the 4 edges on other coins), (c) OFI tape when it
  matures (20h+ recorded, ALL_DOWN x zOFI60 pre-registered).

## FILES

- scripts/tranche11-signals.py : 1001-2000 computable subset
- scripts/needs-data-signals.py : needs-data bucket signals
- scripts/fetch-needs-data.py : needs-data series fetcher
- data/needs-data/ : 11 series (funding 400d, OI/taker/ratios 30d)
- results/sweep-t11/tranche11-sweep.csv : 185 ranked cells
- results/sweep-nd/needs-data-sweep.csv : 12 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1..10 path.
- Needs-data alignment: exact openTime match, forward-fill for step
  series (funding/OI/ratios apply until the next observation).
- 5m klines refreshed (fetch-klines-any.py CRVUSDT 5m 90) because the
  old file was stale by ~14h and had zero overlap with fresh
  needs-data.
- Naive-baseline check applied to all 6 positive cells.
- Hostile audit (2026-08-13): tranche11-sweep.csv 5m rows regenerated
  on the refreshed klines (90/185 rows shifted; 1h rows and all 3
  positive cells unchanged); naive-baseline section corrected to use
  family NETS (earlier numbers were lifts); needs-data spans corrected
  (1h 20.8d, 5m 41.6h); tls_high direction corrected (LONG, follow).
