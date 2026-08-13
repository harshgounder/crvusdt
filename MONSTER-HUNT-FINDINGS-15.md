# MONSTER-HUNT-FINDINGS-15.md : Wave-2 tranche 11 (indicators 1001-2000) + needs-data bucket

> Status: COMPLETE (2026-08-13). Pipeline: tranche11-signals.py (185 cells)
> + needs-data-signals.py (12 cells). No-lookahead shift enforced once in
> evaluate(), 0.1% RT fee, min 30 triggers. Data: CRV 5m 90d + 1h 400d
> (klines), 30d OI/taker/ratios + 400d funding (needs-data).
> Sweeps: results/sweep-t11/tranche11-sweep.csv, results/sweep-nd/needs-data-sweep.csv.

## THE VERDICT

**NO MONSTERS in indicators 1001-2000, and NO MONSTERS in the needs-data
bucket.** 185 + 12 = 197 cells swept. 6 positive cells, all thin, all
within the multiple-testing noise band. 2 clean kills (tranche 11 and
needs-data both have zero cells that survive naive-baseline + thickness).

## THE EVIDENCE

### Tranche 11 (1001-2000, kline-computable subset)

| best cell | n | lift | acc | net |
|-----------|---|------|-----|-----|
| rsi50_low 1h | 138 | +0.135% | 47.8% | +0.035% |
| adxr_low 1h | 151 | +0.125% | 47.7% | +0.025% |
| rsi50_high 1h | 81 | -0.121% | 43.2% | +0.021% |

- 185 cells swept (5m + 1h), 3 positive, all thin (n=81-151)
- Naive-baseline checks:
  - rsi50_low: NOT a subset of dead family (51% overlap with dead
    rsi14<30, its own family is the signal). Real but thin.
  - adxr_low: stricter filter on weakly-positive family (77% overlap
    with adx<15 which is +0.02%, not dead). Real but thin.
  - rsi50_high: short-side signal, thin.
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
- Naive-baseline checks:
  - 5m oi_z_low: ARTIFACT-ADJACENT. 100% subset of dead oi<mean
    family (31/31 overlap, naive oi<mean net -0.049%). Sign flip on a
    dead family = selection artifact.
  - 1h taker_low: REAL family signal. Naive taker<1 is itself positive
    (+0.095% net, n=238), stricter filter (taker<0.67) better
    (+0.118%, n=69). Aggressor-ratio fade on a range coin. Thin.
  - 1h tls_high: REAL family signal. Naive tls>1 is itself positive
    (+0.051% net, n=441), stricter filter (tls>1.5) better
    (+0.110%, n=156). Top-trader positioning fade. Thin.
- Data: funding 400d (8h), OI/taker/gls/tls/tlp 30d (1h + 5m).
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
   fees on CRV. The two real-family signals (taker_low, tls_high) are
   thin (n=69, n=156) and within the noise band.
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
- Naive-baseline check applied to all 5 positive cells.
