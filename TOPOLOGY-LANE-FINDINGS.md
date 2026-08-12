# TOPOLOGY-LANE-FINDINGS.md — CW complexes, Morse theory, knot theory on the candles

> Status: COMPLETE (2026-08-12). User's idea #18: the planes we've been
> plotting aren't planar — what if the right structure is advanced
> topology: CW complexes, Morse theory, knot theory? Script:
> scripts/topology-lane.py. Tested on CRV + BICO + HOME + BEAT, 90d,
> same hold-the-bar design as the fee-aware backtest.

## THE HONEST TRANSLATION (what each theory MEANS here)

- **CW complexes**: a 5m candle built from 5x1m cells IS a 1D cell
  complex — the candle-vectors identity (5m = sum of 5 1m) is the chain
  complex. The NEW layer: PERSISTENCE — which cells survive filtration,
  which annihilate. Tested as 1D sublevel-set persistence (Morse pairing,
  elder rule) over trailing 25x1m windows — exact, numpy, no gudhi needed.
- **Morse theory**: the pattern zoo IS critical-point classification.
  ALL-DOWN = monotone (no interior critical points), V-SHAPE = one local
  min, INV-V = one local max, MIXED = many. The NEW layer: the DEPTH of
  the critical points (Morse cancellation / persistence). Tested per-bar:
  down_grad (normalized monotone-down depth), valley_pers, peak_pers.
- **Knot theory**: needs a closed loop in 3D. We have (time, price,
  volume) — close the trailing loop, project to (price, volume), compute
  projected WRITHE (signed self-crossings). Low prior: knot invariants
  are perturbation-unstable on noisy data. Measured anyway.
- **6D branch** (user's extension): the S(t) = (P,Q,C,A,B) state — of
  which 90d klines give us (P, Q). Q-path persistence = the volume
  dimension as a second topological axis, plus a P+Q JOINT high-persistence
  cell (the 2D-state "mountain"). C/A/B are live-recorder-only (still
  accumulating) — noted as future work.

## THE RESULTS

### A. MORSE — critical-point depth DOES split (the headline)

| pattern split | CRV | BICO | HOME | BEAT |
|---|---|---|---|---|
| ALL-DOWN down_grad LOW | 44.7% (1.02x) | 46.8% (1.04x) | 48.7% (1.04x) | 53.6% (1.08x) |
| ALL-DOWN down_grad MID | 45.3% (1.04x) | 50.4% (1.12x) | **55.2% (1.18x)** | 52.2% (1.05x) |
| ALL-DOWN down_grad HIGH | **51.1% (1.17x)** | 47.8% (1.07x) | 51.8% (1.11x) | **59.6% (1.20x)** |
| V-type valley_pers | 0.93-1.02x flat | 0.91-1.01x | 0.93-1.02x | 0.94-0.98x |
| INV-V peak_pers | 0.98-1.10x | 0.90-1.12x | 0.96-1.06x | 1.02-1.05x |

- **DEEP monotone-down (high down_grad) is a real splitter on CRV (1.17x)
  and BEAT (1.20x, 59.6% next-up)**. The depth of the ALL-DOWN move
  matters — shallow ALL-DOWN is weak, deep ALL-DOWN is strong. This is
  the Morse cancellation depth, quantitatively: how deep the valley
  before it annihilates.
- BICO/HOME peak at MID (inverted-U) — depth matters but not monotonically.
- V-type valley depth: NOT a signal. INV-V peak depth: mild on BICO only.

### B. CW/HOMOLOGY — window persistence, mild

win_pers tertiles: 0.95x → 1.00x → 1.05x (CRV), 0.93 → 1.01 → 1.06
(BICO), 0.97 → 0.97 → 1.06 (HOME), 0.99 → 1.00 → 1.01 (BEAT). Consistent
mild monotone on 3/4 coins — the deepest multi-bar valleys in the last
25 minutes carry a small (2-6%) directional lift. Real but weak.

### C. KNOT — writhe is DEAD

|writhe| tertiles: 0.99-1.01x on ALL coins. The projection to (price,
volume) washes out the topology — as predicted, knot invariants don't
survive market noise at this scale. Knot theory: no direct application
found here. (The honest answer to "could knots apply" is: not at 5m-25m
scale with 2D projections; possibly at trade-cloud level in 3D with the
real L2 book — future work, low priority.)

### D. 6D STATE — Q-path persistence + JOINT cell

- Q-peak_pers (volume path): 0.95-1.05x — weak.
- **JOINT P+Q high-persistence: 1.08x on CRV (47.1%), BICO (48.2%), HOME
  (50.2%)** — the 2D-state "mountain" (deep price valley AND deep volume
  peak both high) is the second-strongest consistent signal in this study.
  BEAT 1.01x (flat — BEAT's base is already 49.8%).

## THE VERDICT

1. **Morse depth is the winner**: ALL-DOWN + high down_grad = BEAT 59.6%
   (1.20x, n=455), CRV 51.1% (1.17x). The "how deep" axis of the pattern
   zoo carries real next-bar directional information — the pattern's
   SHAPE alone wasn't enough, its DEPTH (Morse persistence) is.
2. **JOINT P+Q persistence is a consistent mild edge** (1.08x, 3/4 coins).
3. **Knot theory: dead at this scale.** CW persistence: mild.
4. All in-sample on the same 90d — needs the OOS treatment (fresh coins /
   temporal split) before any trust, exactly like ALL-DOWN needed it.

## NEXT (from here)

- OOS-validate the two candidates: (a) ALL-DOWN+high-down_grad, (b)
  ALL-DOWN + JOINT P+Q-high — same 3-coin gate as idea #12.
- Check the deep-ALL-DOWN variant against the fee engine: does 59.6%
  (BEAT) survive 0.1% round trip / MEXC 0/0? It's 4pp higher than
  ALL-DOWN+UP-VOL's 55.5% — if it stacks with the volume filter, the
  composite could be the strongest post-fee micro pattern yet.
- 6D full state (C/A/B dimensions) once the recorder accumulates weeks:
  persistence on the real S(t) path, not the (P,Q) projection.

## FILES

- scripts/topology-lane.py — the engine (Morse per-bar features, 1D
  sublevel persistence, projected writhe, Q-path + joint cell)
- Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d{-SYM}.csv.gz
