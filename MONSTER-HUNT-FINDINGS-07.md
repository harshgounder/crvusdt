# MONSTER-HUNT-FINDINGS-07.md : Tranche 6 verdict (indicators 501-600)

> Status: COMPLETE (2026-08-13). Pipeline: tranche6-signals.py
> (34 signals x 5m/1h, no-lookahead shift enforced once in evaluate(),
> 0.1% RT fee, min 30 triggers). Data: CRV 5m 90d + 1h 400d.
> Sweep: results/sweep-t6/tranche6-sweep.csv (54 cells).

## THE VERDICT

**NO MONSTERS in indicators 501-600.** 54 cells swept. 51 of 54
net-negative after 0.1% RT fees. Three positive cells, all CDL
patterns, all thin, two exposed as selection artifacts:

| cell | n | lift | acc | net |
|------|---|------|-----|-----|
| cdl_xsidegap3 1h (short) | 50 | -0.206% | 38.0% | +0.107% |
| cdl_tristar 1h (long) | 33 | +0.198% | 48.5% | +0.098% |
| cdl_tasuki_gap 1h (long) | 345 | +0.133% | 46.4% | +0.033% |

## THE ARTIFACT EXPOSURE (naive-baseline checks, per FINDINGS-06 rule)

1. **cdl_xsidegap3**: naive "3 consecutive white bars" is DEAD
   (n=721, net -0.029%). Pattern overlaps 28/50 with the naive
   family. The pattern's edge is the strict filter selecting 50 bars
   with a more negative mean, traded short. Selection artifact.
2. **cdl_tristar**: IDENTICAL to naive "3 consecutive dojis"
   (33/33 overlap, same numbers to 4 decimals). The naive family
   itself is positive here: 3 dojis = extreme compression, next bar
   mean +0.198%. This is a real family signal, but the thinnest
   sample of the whole hunt: 33 trades in 400d of 1h bars (1 per
   ~12 days), acc 48.5% (coin flip), net +0.098% driven by mean on
   33 bars. Best of 54 cells at 5% FP expects ~3 spurious.
3. **cdl_tasuki_gap**: naive "gap up then red bar" is DEAD (n=1207,
   net -0.062%). Pattern overlaps 185/345. Marginal +0.033% on a
   subset of a dead family. Selection artifact.

## THE EVIDENCE

- 5m: all 27 cells net -0.06% to -0.10% (fee floor, as established)
- 1h: 24 cells net -0.024% to -0.10%; the three cells above
- Next best 1h: chaikin_z_low -0.024% (n=494), cdl_sticksandwich
  -0.057% (n=52), cdl_separating -0.059% (n=404)
- Chaikin family (CMF, Chaikin Oscillator): all dead, best
  chaikin_z_low -0.024%
- Chandelier, channels, realized vol, cosine MA, conditional mean:
  all dead
- Families swept: 15 new CDL patterns, CMF (4 thresholds), Chaikin
  Oscillator (4), chandelier (2), channels (3), realized vol (2),
  cosine MA (2), conditional mean (2)
- Skipped honestly: IV/GARCH/vol-surface families (521-525, 554-556,
  578-598 subset) need options data, not kline-computable

## THE HONEST READ

1. **Tranche 6 = same verdict as tranches 1-5: nothing real.**
   The 501-600 bucket is the CDL tail, Chaikin families, and
   structure signals. None carry a net edge on CRV after fees.
2. **The compression signal (3 dojis) is the only non-artifact
   positive family so far.** It is a thin candidate: n=33, acc 48.5%,
   mean +0.198%. It joins vol_runz_low 1h and apen_low 1h on the
   candidate list. All three are regime/compression signals, all
   thin, all 1h. None is a monster.
3. **The artifact check caught 2 of 3 positives.** The rule from
   FINDINGS-06 (naive-baseline comparison for any positive cell whose
   family is dead) is working as designed.
4. **The pipeline is proven a sixth time.** 34 new primitives mapped,
   no-lookahead enforced, fees applied, honest kill delivered.
5. **The zoo's validated edges remain the only real edges** (CRV 1h
   candle3/rsi_fade/zscore/WR14 per ZOO-WALK-FORWARD-FINDINGS.md).

## WHAT THIS MEANS FOR THE HUNT

- Tranches 1-6 (indicators 1-600): 0 monsters, 3 thin candidates
  (vol_runz_low 1h long, apen_low 1h long, 3-doji compression 1h
  long), 3 artifacts exposed (cdl_3black, cdl_xsidegap3,
  cdl_tasuki_gap).
- Tranche 7 (601-700) continues into the C/D/E oscillator families
  and the first correlation/entropy families.
- The 1-year arc stands: most tranches find nothing, a few find
  candidates, only OOS survivors become monsters.

## FILES

- scripts/tranche6-signals.py : 34 new primitives + signals
- results/sweep-t6/tranche6-sweep.csv : 54 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), same as the proven tranche-1/2/3/4/5 path.
- prev() dtype-preserving (from tranche 5) reused.
