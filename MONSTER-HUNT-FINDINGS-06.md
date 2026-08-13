# MONSTER-HUNT-FINDINGS-06.md : Tranche 5 verdict (indicators 401-500)

> Status: COMPLETE (2026-08-13). Pipeline: tranche5-signals.py
> (48 defined, 35 fired x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t5/tranche5-sweep.csv (70 cells).

## THE VERDICT

**NO MONSTERS in indicators 401-500.** 70 cells swept. 68 of 70
net-negative after 0.1% RT fees. One positive cell, EXPOSED as a
selection artifact:

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| cdl_3black 1h (long) | 36 | +0.316% | 63.9% | **+0.216%** |

## THE ARTIFACT EXPOSURE (honest check)

cdl_3black (Three Black Crows) looked like the best cell of all five
tranches: highest accuracy (63.9%) and positive net. Before calling it
a candidate, the pattern was compared against its naive baseline:

- naive "3 consecutive red bars": n=842, mean -0.031%, acc 49.6%,
  net -0.069% (DEAD)
- cdl_3black: n=36, mean +0.316%, acc 63.9%, net +0.216%
- overlap: 36/36 cdl_3black bars are ALSO naive 3-red bars (100%)
- cdl_3black-only bars (pattern minus naive): 0 triggers

The pattern is a strict subset of a dead family. Its edge is not the
pattern, it is the strict filter (open inside prior body, small
shadows, declining closes) selecting 36 specific bars out of 842.
That is a small-sample selection artifact, not a pattern edge. The
family (3 consecutive red bars) carries nothing on CRV 1h.

## THE EVIDENCE

- 5m: all 36 cells net -0.08% to -0.10% (fee floor, as established)
- 1h: 34 cells net -0.017% to -0.10%; the cdl_3black cell above
- Next best 1h: cdl_advance_block +0.018% (n=144), cdl_hanging_man
  -0.000% (n=290), cdl_2crows -0.017% (n=71), cdl_shooting_star
  -0.037% (n=300)
- CDL family overall: 19 patterns x 1h, all dead or artifact
- Families swept: ATR tail (percentile/ratio/slope), Bartlett/Blackman
  weighted MAs, flag/pennant consolidation, bowl turn, broadening,
  entropy-on-returns, 33 CDL candlestick patterns (TA-Lib definitions)
- Skipped honestly: GARCH/IV families (420-432, 454-461) need
  options/vol surface data, not kline-computable; rare CDL patterns
  (hikkake, mat hold, concealing baby, breakaway, ladder bottom,
  gap side-by-side, 3 line strike, kicking by length) not implemented

## THE HONEST READ

1. **Tranche 5 = same verdict as tranches 1-4: nothing real.**
   The 401-500 bucket is ATR variants, weighted MAs, structure
   patterns, and the CDL candlestick library. None carry a net edge
   on CRV after fees. The one positive cell is a selection artifact
   of a dead family, proven by the naive-baseline comparison.
2. **The artifact check is now part of the pipeline.** Any positive
   cell whose family baseline is dead gets the naive-baseline
   comparison before it can be called a candidate. cdl_3black is the
   first cell to fail it.
3. **The pipeline is proven a fifth time.** 48 new primitives mapped
   (33 CDL patterns + 15 structure/MA/ATR families), no-lookahead
   enforced, fees applied, honest kill delivered. One dtype bug
   fixed (prev() upcast bool to float via NaN fill, breaking `&`).
4. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-5 (indicators 1-500): 0 monsters, 2 thin candidates
  (vol_runz_low 1h long, apen_low 1h long), 1 artifact exposed
  (cdl_3black).
- Tranche 6 (501-600) continues into the CDL tail, moving-average
  variants, and the first oscillator families (C, D, E...).
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche5-signals.py : 48 new primitives + signals
- results/sweep-t5/tranche5-sweep.csv : 70 ranked cells
- This doc.

## NOTE (pipeline integrity)

- prev() fixed to preserve dtype (np.full with dtype=x.dtype) so
  bool arrays stay bool; NaN fill on float arrays is fine.
- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3/4 path.
- pandas_ta installed in venv but its CDL patterns need the TA-Lib
  C extension (only 2 of 39 work without it); patterns implemented
  manually with standard TA-Lib definitions instead.
