# MONSTER-HUNT-FINDINGS-33.md : Tranche 29 (indicators 4001-4100)

> Status: COMPLETE (2026-08-14). Pipeline: tranche29-signals.py (68
> cells, opencode-authored, hostile-verified). No-lookahead shift
> enforced once in evaluate() (imported from tranche28), 0.1% RT fee,
> min 30 triggers. Data: CRV 5m 90d + 1h 400d. Sweep:
> results/sweep-t29/tranche29-sweep.csv. Research:
> RESEARCH-NOTES-T29.md.

## THE VERDICT

**NO MONSTERS in 4001-4100.** 68 cells swept, 1 positive cell
(doji_star), artifact-adjacent, thin, noise-band. ZERO cells survive
naive-baseline + thickness. Clean kill.

## THE EVIDENCE

- 68 cells: doji family (6), marubozu family (4), hammer family
  (4), belt hold (2), spinning top/inside/outside (3), body/shadow
  geometry (14), gap/range/window (4), x2 timeframes.
- Positive cell (1h):
  | cell | n | lift | acc | net |
  |------|---|------|-----|-----|
  | doji_star | 57 | -0.136% | 38.6% | +0.036% |
- Naive-baseline (re-derived fresh):
  - doji_star: strict subset of dead doji family (doji alone nets
    -0.085%, n=1382). The large-prev-body condition alone nets
    -0.096% (n=4075). Both dead. doji_star is the intersection
    of two dead families, +0.036% on n=57 is noise-band.
- Documented skip: ~50 naming-spam entries (Tail/Nose/Head/
  Shoulder/Neck/Waist/Hip/Knee/Ankle/Toe/Heel/Sole/Instep/Arch/
  Bridge/Span/Truss/Girder/Beam/Column/Pillar/Post/Stake/Picket/
  Rail/Fence/Gate/Door/Panel/Screen/Wall/Roof/Floor/Ceiling/
  Foundation/Base/Pedestal/Plinth/Socle/Dado/Wainscot/Molding/
  Cornice/Frieze/Architrave Candle + Doji/Marubozu/Belt Hold
  (all variants)). Zero new primitives, same class as t8/t22
  naming spam.
- Real candle patterns (marubozu, hammer, belt hold, spinning
  top, inside/outside) swept as kline-computable proxies. The CDL
  family was already swept dead in t5/t6 (4 artifacts killed).

## THE HONEST READ

1. **The candle-pattern block is dead on CRV.** Single-candle
   shape patterns carry no edge after fees. CRV is a range coin
   (94-97.6% range bars at every TF), so body/shadow geometry is
   structurally dead.
2. **doji_star is the same artifact.** Intersection of two dead
   families, sign flip at the strictest condition, noise-band.
3. **The naming-spam protocol worked again.** ~50 entries
   documented skip, zero new primitives.

## WHAT THIS MEANS FOR THE HUNT

- Tranche 29 DONE: 0 monsters. Cumulative: 2641 cells swept
  (t1-t29), 0 monsters, 72 thin artifact-adjacent positives (all
  killed).
- The arc continues: 4101-4200 (next block).
- The 1-year arc items are unchanged: monthly re-test of the 4
  registry edges, OFI tape verdict, paper-trade decision pending.

## FILES

- scripts/tranche29-signals.py : the sweep (opencode-authored)
- RESEARCH-NOTES-T29.md : deep research + skip protocol
- results/sweep-t29/tranche29-sweep.csv : 68 ranked cells
- This doc.

## NOTE (pipeline integrity)

- evaluate() shift enforced once (np.roll(sig, 1), sig_prev[0] =
  False), imported from tranche28 (same function).
- Hostile verification (2026-08-14): fresh re-run byte-identical
  (68/68), doji_star re-derived independently to the digit (with
  opencode's exact pbody >= prng definition), naive-baseline
  confirms the artifact signature, 0 em dashes, 0 banned words.
- My first independent re-derivation used 0.5 * prng (my reading
  of the brief), opencode used prng (the brief's literal "2 *
  prev rng * 0.5"). opencode's matches the committed row.
