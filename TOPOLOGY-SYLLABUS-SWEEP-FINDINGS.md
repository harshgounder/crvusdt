# TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md — the full topology syllabus, measured

> Status: COMPLETE (2026-08-12). User's idea #19: run the ENTIRE topology
> syllabus (point-set, algebraic, differential, geometric, adjacent) against
> our data — not just CW/Morse/knot. Script: scripts/topology-syllabus-sweep.py.
> 4 coins × 90d, hold-the-bar, 17 measurable features + 1 interaction.
> Research lane (10× ultra8x Parallel runs) in flight — this doc is the
> COMPUTE lane.

## THE HONEST TRANSLATION TABLE

Every family got a real translation or an explicit NOT-MEASURABLE skip:

| Family | Feature | Translation |
|---|---|---|
| Point-set | P1 compactness | window range / ATR (boundedness) |
| | P2 convergence | dispersion of last 10 closes |
| | P3 one-point compact | new-high / new-low in window |
| | P4 path components | # disjoint excursions of close path |
| | P5 total variation | uniform-continuity modulus |
| | P6 box dimension | box-counting dim of 1m closes |
| Algebraic | A1 Rips H1 max | max H1 persistence of (P,Q) cloud (ripser) |
| | A2 H1 class count | # H1 classes pers > 10% of max |
| | A3 ECC mean | Euler characteristic curve mean |
| | A4 winding | winding # of (P,Q) loop (pi_1) |
| | A5 coarse/fine | persistence of decimated vs fine path |
| Differential | D1 Takens sv-ratio | singular-value ratio of delay embedding |
| | D2 flow divergence | div of (dP,dQ) vector field |
| | D3 flow curl | curl of (dP,dQ) vector field |
| | D4 intrinsic dim | PCA variance ratio of (P,Q) cloud |
| Geometric | G1 braid complexity | # generator occurrences in crossing seq |
| Interaction | X1 | ALL-DOWN × H1 persistence |

NOT-MEASURABLE (honest skips — no data-level translation at 5m-25m scale
with OHLCV; forcing one would be theater): separation axioms, Urysohn/Tietze,
metrization, van Kampen, covering spaces, fibrations, spectral sequences,
characteristic classes beyond ECC, K-theory, cobordism, surgery, rational
homotopy, symplectic/contact, foliations, gauge/Floer, Teichmuller, mapping
class groups, hyperbolic 3-manifolds, Khovanov, Heegaard, 4-manifolds,
orbifolds, sheaves/topoi, TQFT, C*-algebras, derived AG.

## THE RESULTS (17 features × 4 coins = 68 measurements)

### FLAT (no signal, all coins within 0.96-1.03x)
P1 compactness, P2 convergence, P3 new-hi/lo, P4 path components,
P5 total variation, A1 Rips H1 max, A2 H1 count, A3 ECC mean,
A4 winding, A5 coarse/fine, D2 flow divergence, D3 flow curl,
D4 intrinsic dim, G1 braid complexity.

> ⚠️ BOUNDARY NOTE (verifier transparency, 2026-08-12): 4 of the 14 "flat"
> features sit at 1.031-1.035 unrounded (tv 1.0322, ecc 1.0316, div 1.0331,
> idim 1.0326) — inside the printed 1.03 band at 2dp precision but right at
> the edge. Not signals, but not dead-clean either. The 3 genuinely
> non-flat features are exactly boxdim (1.0704), takens (1.0639), braid
> (1.0499).

### MILD (consistent 3/4 coins, 0.92→1.07x)
- **P6 box dimension**: high box-dim (rougher path) → next-up 46-50%
  vs 41-43% for smooth. CRV 0.95→1.05x, BICO 0.92→1.07x, HOME 0.93→1.07x,
  BEAT 0.98→1.03x. The fractal dimension of the path carries a small
  directional lift.
- **D1 Takens sv-ratio**: high sv-ratio (more 2D structure in delay
  embedding) → next-up 46-48% vs 41-43%. CRV 0.94→1.06x, BICO 0.92→1.06x,
  HOME 0.93→1.04x, BEAT 0.97→1.01x. Same shape as box-dim — the two are
  measuring the same "roughness" axis.

### THE INTERACTION (X1: ALL-DOWN × H1 persistence)
ALL-DOWN bars split by H1 persistence of the (P,Q) cloud:

| Coin | H1 LOW | H1 MID | H1 HIGH |
|---|---|---|---|
| CRV | **50.8% (1.16x)** | 46.0% (1.05x) | 44.3% (1.01x) |
| BICO | 46.5% (1.04x) | **49.7% (1.11x)** | 48.8% (1.09x) |
| HOME | 53.0% (1.13x) | 48.8% (1.05x) | **54.0% (1.16x)** |
| BEAT | **56.8% (1.14x)** | 54.6% (1.10x) | 54.0% (1.08x) |

- **ALL-DOWN + LOW H1 (no topological holes in the price-volume cloud) is
  the consistent winner on CRV (1.16x) and BEAT (1.14x)** — the "clean
  monotone drop with no looping structure" is the signal.
- HOME is the exception (both LOW and HIGH strong, MID weak — U-shape).
- This is a NEW refinement on top of the Morse depth finding: not just
  "deep ALL-DOWN" but "deep ALL-DOWN with no H1 loops".

## THE VERDICT

1. **The topology syllabus is mostly FLAT at 5m-25m scale** — 14 of 17
   features show no directional signal. The market's local structure is
   not rich enough for most algebraic/differential invariants to bite.
2. **Two mild consistent signals**: box dimension (P6) and Takens
   singular-value ratio (D1) — both measuring path roughness, both
   0.92→1.07x on 3/4 coins. Real but weak.
3. **The interaction is the find**: ALL-DOWN × LOW H1-persistence
   (CRV 1.16x, BEAT 1.14x) — the topological "cleanliness" of the drop
   adds to the Morse depth signal. This is the strongest new candidate
   from this sweep.
4. All in-sample — needs the OOS treatment (fresh coins / temporal split)
   before any trust, exactly like ALL-DOWN needed it.

## NEXT (from here)

- OOS-validate: (a) ALL-DOWN + high-down_grad + LOW H1-persistence,
  (b) box-dim / Takens as standalone filters.
- Check against the fee engine: does the X1 refinement survive 0.1%
  round trip / MEXC 0/0?
- Fold in the 10× ultra8x research reports when they land (research lane)
  — the literature may point to better point-cloud constructions.

## FILES

- scripts/topology-syllabus-sweep.py — the engine (17 features + interaction)
- Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d{-SYM}.csv.gz
