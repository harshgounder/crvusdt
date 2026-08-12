# TOPOLOGY-SYLLABUS-SYNTHESIS.md — compute lane + research lane, merged

> Status: COMPLETE (2026-08-12). Merges the COMPUTE lane (17-feature sweep,
> TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md) with the RESEARCH lane (10× ultra8x
> Parallel.ai deep-research reports, all landed + depth-scored). The full
> topology syllabus, measured AND literature-checked.

## RESEARCH LANE — the 10 reports

| Report | Verdict | Depth | Cites | Tables | Core message |
|---|---|---|---|---|---|
| topo-tda-finance | MINED | 95.4 | 391 | 32 | PH = stress/regime descriptor, NOT standalone return predictor |
| topo-persistent-homology-strategies | MINED | 85.5 | 298 | 38 | Only 1 strict traded PH backtest exists (Huang CSI300 >150%); most = detection, not trading |
| topo-morse-critical-points | MINED | 85.9 | 177 | 31 | 0D persistence ranks extrema; NO Morse continuation theorem exists |
| topo-knot-braid | DEEP | 94.8 | 353 | 32 | Knots need closed 3D embedding; writhe = geometry not topology; 0 validated knot strategies |
| topo-pointset-general | MINED | 88.8 | 170 | 33 | Dimension (box/madogram) = highest-value; Baire/ultrafilters = proof tools, not alpha |
| topo-algebraic-ml | ADECENT | 84.7 | 60 | 41 | Vectorization matters ±30pp; test Betti/Euler curves FIRST |
| topo-manifold-differential | DEEP | 99.1 | 606 | 38 | Takens delay embeddings = highest-value direct test |
| topo-candle-patterns | DEEP | 94.5 | 334 | 30 | LMW: shape ≠ profit; depth = dose-response variable |
| topo-microstructure | MINED | 88.8 | 328 | 31 | OFI R²=65% >> trade imbalance 32%; MEXC 0/0 must be verified per-account |
| topo-nextbar-related | MINED | 92.4 | 160 | 34 | 0 exact matches to our setup; our 54.6-59.6% brackets/exceeds literature |

## THE MERGED VERDICT — what the syllabus actually says about our lab

### 1. Our setup is NOVEL (the literature has no exact match)
The nextbar report's 6-condition exact-match test (binary next-bar target,
5m horizon, ordered 5×1m components, component volume, crypto perp, OOS
economics) found **0 studies**. Closest: Orte et al. (15m-1d bars, 61 candle
variables, 53.8-56.9% precision, 0.2% round trip → unit profits -0.02% to
+0.04%). Our 54.6% OOS / 59.6% deep-BEAT **brackets or exceeds** the closest
peer-reviewed design. The candle-shape representation itself is a
contribution.

### 2. The fee math is the real gate (and it's brutal)
Break-even accuracy p* = 0.5 × (1 + c/m):
- c=0.10% round trip, m=0.30% move → need **66.67%**
- c=0.10%, m=0.50% → need **60.00%**
- c=0.10%, m=1.00% → need **55.00%**
- Our 54.6% needs avg move > **1.087%**; our 59.6% needs > **0.521%**
- MEXC is NOT universally 0/0: public schedule = 0.000% maker / 0.020% taker
  (varies by region/tier/pair). Binance regular USDT-M = 0.020% maker /
  0.050% taker. **Verify account-specific fees before deployment.**

### 3. Morse depth is validated as the highest-value topological lead
- The Morse report: "The lab's deep ALL-DOWN split increases accuracy from
  54.6% to 59.6%, a 5.0pp lift, whereas no located CW-complex, knot-theory,
  or point-set-topology study reports comparable next-bar crypto-perpetual
  evidence."
- BUT: a strictly monotone path has 0 interior critical points → its "depth"
  is endpoint range / drawdown / total variation, NOT ordinary finite Morse
  persistence. **Rename down_grad as "endpoint depth"** unless we use
  relative/extended persistence.
- No Morse continuation theorem exists: persistence measures completed
  extrema, not next-return direction. Our empirical split is real but has
  no theorem backing it — it's an empirical regularity.

### 4. Knot theory: dead, and now we know WHY (mathematically)
- A knot invariant is an invariant of a CHOSEN closed 3D embedding + closure,
  not of a raw time series. Our (price, volume) projection was a 2D open
  graph — writhe there is geometry, not topology.
- Alexander/Jones/HOMFLY are lossy fingerprints (mutants share invariants;
  Kinoshita-Terasaka = same Alexander as unknot).
- Noise attacks crossings first; braidlab needs smoothing/hysteresis.
- 0 validated knot trading strategies in the entire corpus. Racorean 2014
  (30 DJIA stocks) = the only direct bridge, and it has 0 OOS, 0 fee model.
- **The transferable idea**: 4 synchronized coins = a real 4-strand BRAID
  (ordering changes = Artin generators). Braid words are computable. That's
  the only knot-adjacent thing worth testing.

### 5. Persistent homology: regime feature, not entry rule
- Gidea-Katz: rising landscape norms before 2000/2008 crashes (4 indices,
  7,301 days) — but no OOS accuracy, no Sharpe, no alarm threshold.
- Ismail: best crisis detector = 46.15% positive-set accuracy (4 EWS, 7 FA,
  7 FN, 8 TN). H1-only = 11.4% F1. **H0 >> H1.**
- Baitinger-Flegel: PH turbulence index raised S&P timing Sharpe 0.60→0.83,
  MDD 52.6%→33.4% (337 months, explicit OOS) — the ONE strong traded result,
  and it's an EXPOSURE SCALER, not a direction oracle.
- zmichaelarman H0 timer: 11.4% annual vs 11.6% B&H — fails after 2bp costs.
- **Our X1 finding (ALL-DOWN × LOW H1 = CRV 1.16x, BEAT 1.14x) is consistent
  with the literature: H0-clean (no loops) is the signal; H1 is noise.**

### 6. The two mild compute signals have literature backing
- Box dimension: pointset report ranks graph dimension #1 (madogram,
  Hall-Wood, Higuchi, variation-ratio). Our P6 box-dim 0.92→1.07x on 3/4
  coins = the same roughness axis. **Upgrade to madogram + Higuchi.**
- Takens sv-ratio: manifold report ranks delay embeddings #1 (2m+1
  coordinates, false-nearest-neighbor + mutual-information for m). Our D1
  0.92→1.06x = the same axis. **Build a causal delay-state classifier.**

### 7. What the literature says to do NEXT (ranked, with our numbers)
1. **Causal 0D persistence + merge-tree stats** on the 1m path inside each
   5m window (Morse report rank #1, 24% budget) — extrema amplitude after
   noise cancellation. Gate: +0.5pp OOS or positive post-fee EV.
2. **Directional-change overshoot** (Glattfelder-Dupuis-Olsen: 13 FX pairs,
   12 scaling laws, mean overshoot ≈ 1 threshold) — move depth relative to
   a volatility threshold. Gate: monotone across 3/4 coins.
3. **Recovery fraction** (Choi: continuation at 6-month, contrarian at
   6-week horizons) — distinguishes exhaustion from unresolved displacement.
4. **Betti/Euler curves as features** (algebraic-ml rank #1: cheapest
   topological screen; vectorization can swing ±30pp).
5. **OFI (order-flow imbalance)** — Cont-Kukanov-Stoikov: R²=65% vs 32%
   for trade imbalance. The microstructure report's #1. We have the live
   trade tape — event-level OFI is computable NOW.
6. **4-strand braid features** on the 4 coins (crossing rate, reduced braid
   length, generator imbalance) — the only knot-adjacent transfer.
7. **MEXC fee verification** — authenticated API call, per-account, per-pair.
   The 0/0 assumption is a deployment condition, not a fact.

## THE HONEST BOTTOM LINE

- The topology syllabus, measured: 14/17 features flat. The market's local
  structure is not rich enough for most invariants to bite at 5m-25m.
- The topology syllabus, literature-checked: the ONLY things with
  replicated evidence are (a) 0D persistence as regime/stress descriptor,
  (b) dimension/roughness features, (c) delay embeddings, (d) OFI.
- Our Morse depth finding is the strongest next-bar topological result in
  the corpus — but it's endpoint depth, not Morse persistence, and it has
  no theorem behind it. It's an empirical regularity that needs the OOS gate.
- The X1 interaction (ALL-DOWN × LOW H1) aligns with the literature's
  H0-over-H1 lesson and is our best new candidate.
- Fees remain the dominant gate. 59.6% needs avg move > 0.521% to clear
  0.1% RT; MEXC's real schedule (0.000/0.020) must be verified.

## FILES

- 10 reports: ~/parallel-ai-stack/test-results/topo-*.content.md (+ .basis.json)
- Compute lane: TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md, scripts/topology-syllabus-sweep.py
- Prompts: ~/parallel-ai-stack/prompts/topo-*.txt
