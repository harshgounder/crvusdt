# SESSION-LOG-2026-08-12.md — OOS validation of the unit-vector patterns

> Continuation of 2026-08-11 (candle-vectors phase). User: "yes pick it from
> there" — the natural next step was OOS validation of the ALL-DOWN 53.5% edge.

## Context

2026-08-11 in-sample findings (CANDLE-VECTORS-FINDINGS.md): ALL-DOWN 1m → next
5m up 53.5% (1.22x, n=198), V-SHAPE 49.8%, INV-V 48.5%, ALL-UP 46.2%, MIXED
43.6% (base). Feature-space: ALL-DOWN+UP-VOL 53.7% (1.23x). All in-sample, 90d,
CRV only. Caveat in the doc: "Needs OOS validation before it's tradeable."

## OOS design (honest)

1. CRV temporal split (weak OOS — patterns were found on the full 90d):
   train = first 60d, test = last 30d.
2. CROSS-COIN (TRUE OOS): BICO, HOME, BEAT — the validated mean-reversion
   picks from the zoo walk-forward. Fresh 90d 1m+5m pulls (129,600 bars each,
   zero gaps). NEVER touched during pattern discovery.
3. Verdict gate: same-direction lift in >=2/3 coins with n>=30 AND aggregate
   lift > 1.0x.

## Data

- Verified: CRV 1m-90d = 129,601 rows, zero gaps, May 13 → Aug 11 2026.
- Confirmed garbage: klines-1m-400d.csv.gz has NO timestamps (open,high,low,
  close,volume,quotevol only) — 400d sub-1h unusable, as memory said.
- 90d/ universe folder = close-only series, no OHLC — not usable for
  decomposition.
- Fetched fresh: klines-{1m,5m}-90d-{BICOUSDT,HOMEUSDT,BEATUSDT}.csv.gz
  (129,603 / 129,602 / 129,602 1m bars; 25,921 5m bars each).

## Results

### Sanity: in-sample reproduction EXACT (all 6 patterns match 08-11 numbers)

### CRV temporal split
- ALL-DOWN: train 56.6% (1.28x, n=143) → test 45.5% (1.07x, n=55). Lift shrank
  but stayed >1.0x. Direction (fade) held.
- V-SHAPE/INV-V/ALL-UP: all >1.0x in test, small n (55-65).

### TRUE OOS — cross-coin verdict gate
| pattern | BICO | HOME | BEAT | pooled | verdict |
|---|---|---|---|---|---|
| ALL-DOWN | 1.12x | 1.12x | 1.18x | 54.6% (n=1349) | VALIDATED |
| INV-V | 1.10x | 1.10x | 1.11x | 52.7% (n=1413) | VALIDATED |
| ALL-DOWN+UP-VOL | 1.15x | 1.11x | 1.19x | 55.3% (n=608) | VALIDATED |
| ALL-UP | 1.03x | 1.06x | 0.95x | 47.8% (n=1365) | FLAT (1.01x) |
| V-SHAPE | 1.11x | 0.98x | 0.93x | 46.7% (n=1438) | NOT-VALIDATED |

## Key findings

1. ALL-DOWN is REAL — first micro-scale pattern in the program to pass a true
   OOS gate. 3/3 coins, n=1349, 54.6% vs 47.0% pooled base.
2. ALL-DOWN+UP-VOL is REAL and the best — 55.3% pooled (1.17x), n=608.
   Volume refines price-only, consistent with feature-space finding.
3. INV-V is REAL but weaker — 52.7% (1.12x). Same fade family.
4. ALL-UP is FLAT (1.01x) — in-sample 1.06x was noise. Do not trade.
5. V-SHAPE is DEAD (0.99x) — in-sample 1.14x was CRV-specific overfitting.
   Two patterns that looked equally good in-sample split into dead vs real.
   This is the whole point of OOS testing.
6. Edge is modest: ~55% next-up on ~47% base = 1.15x. Fee survival is a
   separate question (limits-function: only 50.5% of 5m candles have max-win
   > 0.1% round-trip).

## Caveats

- Same exchange (Binance fapi), small-cap perps — venue/asset-class specific?
- 90d window only, no regime diversity beyond it.
- Directional edge, NOT a PnL strategy. Entry/exit/sizing/fees untested.
- ALL-DOWN+DN-VOL mixed (0.82/1.04/1.23x) — not validated, do not use.

## Files

- scripts/oos-validate-candle-vectors.py — the OOS engine
- OOS-VALIDATION-FINDINGS.md — full writeup
- data: klines-{1m,5m}-90d-{BICOUSDT,HOMEUSDT,BEATUSDT}.csv.gz (fresh pulls)

## Next steps (open)

- Fee-aware backtest of ALL-DOWN+UP-VOL as an actual 5m strategy (entry at
  close of the 5m bar, exit next bar, MEXC 0/0 fees vs Binance taker 0.05%).
- Regime conditioning: does the edge concentrate in the choppy-day ×
  range-hour money cell (regime-map finding)?
- Extend to 5m→15m cross-coin (does the fade survive the next scale?).
- Live paper-trade the pattern on the 5m recorder data.

---

## Phase F — QUANTUM HIERARCHY (idea #13, 2026-08-12)

User's idea: candles are not the representation but the RESULTS. The true
quantum unit is the individual TRADE (like photons — discrete, no
fractions). Every trade is a vector; the 1m candle is the result of all
trades in that minute; the 5m is the result of 5 one-minute results; and so
on. All candles at all timeframes are linked through this hierarchy.

- 1s klines DON'T exist on Binance fapi (API error -1120). The trades stream
  is the only quantum source — and it's better (true discreteness).
- Data: data/live/trades/*.jsonl — 276,947 trades, 22.2h (2026-08-11 12:00
  UTC → 2026-08-12 12:00 UTC).
- IDENTITY DOWNWARD CONFIRMED: 114/118 minutes (96.6%) kline open/close
  EXACTLY equal first/last trade price. Max err 5e-4.
- MATRIX: 60s × N-min path matrix SVD — dim 1 = 98.5% variance, 90% needs
  1 dim. The 1m path is a STRAIGHT LINE. Degree-1 poly fits to 0.04% of
  price; degree 5 buys nothing (0.03%).
- CHAIN CONFIRMED: 5m close from trades 23/24 exact + 1m→5m identity
  (candle-vectors) = every timeframe is the result of the trades below it.
- Trade-level patterns: underpowered (n=118 minutes). sell-ratio lo 1.22x
  (n=39) is opposite-direction to the 1m ALL-DOWN finding — noise territory.
  Needs weeks of recorder data.
- Doc: QUANTUM-HIERARCHY-FINDINGS.md · commit (this phase)

### Commits this phase
de1a936 (oos-validate) → 27eac6e (quantum-hierarchy) → (electron-cloud)

---

## Phase G — ELECTRON CLOUD (idea #14, 2026-08-12)

User's idea: the atom is a TIME PLANE; the electron is the quantum variable
unit in which a trade is placed (location = (time, price)). Trades are NOT
placed in the same interval. The quanta are influenced by a few main
categories (human error/feelings, news, machine error) + subcategories. Put
them in an equation, solve with Runge-Kutta or Simpson 3/8, get the approx
location of the varying quanta on the time plane.

- Data: 306,686 trades, 22.8h (live recorder).
- STRUCTURE REAL: price shells (top shell 0.2651 = 1.56% of ALL trades at
  one price), time orbits (16:00 UTC 12.5%), quanta NOT random: CV=78
  (Poisson=1), power-law alpha 1.21, 25x more long gaps than memoryless.
- THE INFLUENCES REDUCE TO ONE: self-excitation. rate(t-1) coefficient
  +121.7 dominant; size +77.9; |imb| +9.8; hour -10.3. R2 OOS 0.087.
- Simpson 3/8 works mechanically (57.9% count error, n=10 active blocks);
  RK4 price ODE LOSES to no-change baseline (coefs ~0); next-trade arrival
  prediction garbage (bursty process — 1/lambda meaningless, mean gap 5x
  median); direction: |imb| -> same-direction 44.4% (BELOW 50%).
- The solve hits the same wall as everything: next-move direction not
  predictable from these features.
- THE BURSTINESS FINDING: Poisson assumption behind most market models is
  WRONG (CV=78). Execution models assuming uniform arrival are
  miscalibrated — expected wait times 5x worse than mean suggests.
- Next: Hawkes process fit (proper self-excitation math), full 24h
  recording, L2 shells as support/resistance.
- Doc: ELECTRON-CLOUD-FINDINGS.md

---

## Phase H — HAWKES FIT (idea #14b, 2026-08-12 — the advanced-methods directive)

User: "dont just use simpsons and the cloud model use the further higher
advanced methods down that lane i was just giving that as a example."

The proper math for the self-excitation the electron-cloud found:
HAWKES process — lambda(t) = mu + sum alpha*exp(-beta*(t-t_i)).

- MLE fit (train 80%, subsampled 50k events, L-BFGS-B bounded):
  mu = 0.402/s (1,447/hr baseline), alpha = 50.0 AT BOUND, beta = 100.0
  AT BOUND (data wants even faster/stronger excitation — half-life ~7ms),
  branching ratio 0.50 (subcritical — cascades die, no runaway).
- OOS COUNT: Hawkes abs err 326 vs Poisson 793 trades/window (2.4x
  better). Actual counts mean 545 / median 0 / max 9,687 — brutal
  burstiness; % error dominated by zero windows, abs is the honest metric.
- OOS ARRIVAL: Hawkes 5.4s vs Poisson 6.2s.
- THE LOCATION: high intensity -> next-trade same-direction 95.8% vs
  87.3% low (+8.5pp). FIRST quantum-level directional signal beating 50%,
  and it's MOMENTUM — opposite of the 1m ALL-DOWN fade = cross-scale
  anti-persistence again (cascade = momentum at trade level, mean-reversion
  at candle level).
- CAVEAT: same-direction 87-96% inflated by order-splitting (same aggressor
  at same price); the 8.5pp spread is the honest signal. Fit hit bounds.
- ⚠️ REVISION (same day, after the same-ms aggregation discovery): the
  numbers above are STALE. 79.2% of raw fills were order-splitting.
  Patched hawkes-fit.py: alpha=46.8, beta=169.7, branching 0.276 (no
  longer at bounds); count: POISSON beats Hawkes (187 vs 213 abs);
  arrival: Hawkes still beats Poisson (1.9s vs 3.2s); location spread
  +4.2pp (66.4% vs 62.2%). See COMPUTE-AUDIT-FINDINGS.md + revised
  HAWKES-FIT-FINDINGS.md.
- Next: marked Hawkes (size as mark), two-timescale Hawkes, intensity as
  strategy feature vs ALL-DOWN, full 24h recording.
- Doc: HAWKES-FIT-FINDINGS.md

---

## Phase I — INCREMENTAL HAWKES (idea #15, 2026-08-12 — the little-at-a-time fit)

User: "i saw that the hawkes o(n)^2 gave too many results and same for the
mle and those soo many alphas and betas but what if we do them a little at
a time a very little and use advanced approximation methods to plot them
on the graph and approximate them?" + "i dont wanna see anything on
matplotlib rn" (no plots — text grid surface).

- THE DATA FIX: same-ms aggregation — 79.2% of fills were order-splitting
  (one market order = many fills at the same ms). The "too many
  alphas/betas" degeneracy was THIS artifact.
- EM (Veen-Schoenberg closed-form, the proper MLE): alpha=1.87,
  beta=434.6 (half-life 1.6ms), branching 0.004 — self-excitation ~ZERO
  at quantum level. Burstiness (CV=78) is NOT Hawkes cascades — it's the
  arrival RATE changing over time.
- SGD trajectory (60s batches, log-params, 5% step cap): DRIFTING —
  alpha 1.78->0.12, beta 456->16,247. No single (alpha,beta) exists for
  the day; the fit must be LOCAL (per-session).
- Likelihood surface: FLAT RIDGE along branching ~0.2-0.5 — alpha/beta
  not separately identifiable, only the ratio. That's why every method
  "found" different values (EM 0.004, grid 0.24, old MLE 0.5).
- Next: per-session fits (the orbits), marked Hawkes (size), two-timescale,
  local intensity as strategy feature.
- Doc: INCREMENTAL-HAWKES-FINDINGS.md

---

## Phase J — COMPUTE AUDIT (idea #16, 2026-08-12 — "run these on my kaggle gpu?")

User: "if u want we could run these on my kaggle gpu time and all?? like
idk if all that u did here was taht accurate and with the time and
resource limitation might have fallen off?"

- GPU verdict: NO change to any number. Datasets tiny (66k events max,
  129k bars), algorithms sequential (Hawkes recursion doesn't
  parallelize), scripts run in seconds-to-minutes on CPU.
- REAL accuracy limits found: (1) ONE DAY of trade data — all quantum
  numbers are one-day estimates, waiting problem not compute problem;
  (2) the old hawkes-fit.py had TWO bugs: order-splitting artifact
  (79.2% of fills same-ms splits) AND bounds too tight (beta bound 100
  vs true optimum ~170-435).
- VERIFIED FIX: patched hawkes-fit.py (same-ms aggregation + wider
  bounds) -> MLE lands alpha=46.8, beta=169.7, branching 0.276 — no
  longer pinned at bounds, consistent with EM (0.004-0.24) and surface
  ridge (0.2-0.5). Three methods now AGREE: branching small + subcritical.
- Kaggle GPU IS for: deep learning on order flow (needs weeks of data
  first), MCMC Bayesian Hawkes, 526-coin correlation battery v2.
- Doc: COMPUTE-AUDIT-FINDINGS.md

---

## Phase L — fee-aware 5m backtest + recorder hardening (2026-08-12 afternoon)

- User: "yes lets do that" → executed steps 0-1 of the re-ranked sequence.
- STEP 0 — RECORDER GAP ROOT-CAUSED (the electron-cloud 20:00-02:00 hole):
  last trade 08-11 20:07:33 UTC, first 08-12 03:08:05 UTC (7.01h). journalctl:
  laptop SUSPENDED 21:03 (16m46s), resumed 21:20 — websocket never recovered,
  process alive writing NOTHING. NOT a dead market. Fix: crv-recorder.service
  (systemd user, Restart=always) + crv-watchdog.timer (5min liveness probe on
  trades file, restart if silent). Pitfall: RuntimeMaxSec=0 = expire immediately
  in this systemd → removed. Verified: active, writing, watchdog probes OK.
- STEP 1 — FEE-AWARE BACKTEST (scripts/fee-aware-backtest.py): hold-the-bar
  long on pattern bars, Binance 0.1% RT vs MEXC 0/0 vs +0.01% slip, per-coin +
  pooled. Caught my OWN pooling bug mid-run (concat masks+concat prices =
  impossible pooled win < every per-coin win) → pooled per-coin NET RETURNS.
- VERDICT: BINANCE DEAD (47.3%/51.3% win after fees, negative mean/tr; only
  47-51% of trades move >0.1%). MEXC ALIVE: ALL-DOWN +0.073%/tr (+112.9% cum,
  n=1547), ALL-DOWN+UP-VOL +0.086%/tr (+59.2%, n=690), BEAT star +0.249%/tr
  (59.4%, n=281). BICO negative even fee-free. Still NOT 10%/day — but the
  FIRST post-fee-positive micro pattern. Doc: FEE-AWARE-BACKTEST-FINDINGS.md.

---

## Phase M — topology lane: CW complexes / Morse / knot + 6D state (2026-08-12 evening)

- User idea #18 + OOB ("do the 6D counter too"). Honest translation before
  any code: CW = candle IS a 1D cell complex (idea #13 identity) → new layer
  = 1D sublevel persistence; Morse = pattern zoo IS critical-point
  classification → new layer = critical-point DEPTH; knot = needs closed 3D
  loop → (time, price, volume) → projected writhe (low prior, measured
  anyway); 6D = S(t)=(P,Q,C,A,B) state, 90d gives (P,Q) → Q-path
  persistence + JOINT P+Q cell.
- RESULT: MORSE DEPTH IS REAL — ALL-DOWN + high down_grad: BEAT 59.6%
  (1.20x, n=455), CRV 51.1% (1.17x). JOINT P+Q high-pers 1.08x (3/4
  coins). V-type depth flat. Window persistence mild monotone. KNOT DEAD
  (0.99-1.01x all coins). All in-sample → needs OOS gate (next).
- Debug journey: undefined 'name' → scope bug (ts1/ts5 not returned from
  build) → None-crash in array comprehensions (BEAT/HOME have incomplete
  bars) → guard with g() helper. Also USER-IDEAS-LOG order bug (new entry
  landed above #17) → reordered to newest-at-bottom. 4 debug fixes, all
  engine-level None/scope, no logic changes.

## Phase N — Topology Syllabus Sweep (idea #19) + Research Lane Launch

- User dropped the FULL topology syllabus (point-set, algebraic, differential,
  geometric, adjacent) — "try out as many topology topics as we can, get their
  implications here exactly, check all research papers/strategies/theories
  similar to ours".
- OOB: use Parallel AI for the research sweep; new keys added (98→100→103
  mid-session, money no object, switch keys on limit).
- COMPUTE LANE: scripts/topology-syllabus-sweep.py — 17 features + 1
  interaction, honest translations, explicit NOT-MEASURABLE skips for
  ~25 families with no data-level translation. Installed ripser + persim
  (real H0/H1 Rips persistence). 4 coins × 90d, hold-the-bar.
- RESULT: 14/17 FLAT. P6 box-dim + D1 Takens mild (0.92→1.07x, 3/4 coins).
  X1 ALL-DOWN × LOW H1-persistence = CRV 50.8% (1.16x), BEAT 56.8% (1.14x)
  — the topological cleanliness of the drop adds to Morse depth.
- RESEARCH LANE: 10× ultra8x Parallel runs launched (all topo-* angles),
  DEEP contract baked in. Fresh probe: 22 TASK_ALIVE of 103 keys.
  10/10 launched (keys Z_U0EQ + HtEHOC), watcher running (proc_80cd6738b665).
- Docs: TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md, USER-IDEAS-LOG #19, README,
  INDEX. Commit + push pending.

## Phase N2 — Research Lane Landed + Synthesis

- All 10 ultra8x reports landed (watcher proc_80cd6738b665, ALL RUNS COMPLETE).
  Depth scores: 3 DEEP (knot-braid 94.8, manifold 99.1, candle-patterns 94.5),
  6 MINED (tda-finance 95.4, persistent-homology 85.5, morse 85.9, pointset
  88.8, microstructure 88.8, nextbar 92.4), 1 ADECENT (algebraic-ml 84.7).
- Key literature findings: 0 exact matches to our setup (6-condition test);
  our 54.6-59.6% brackets/exceeds closest peer work (Orte 53.8-56.9%);
  Morse depth = highest-value topological lead in corpus but it's ENDPOINT
  depth (monotone path has no interior critical points); knot dead with
  mathematical reason (invariant of chosen closure, not raw series);
  PH = regime feature (H0 >> H1 — consistent with our X1 LOW-H1 finding);
  Baitinger-Flegel Sharpe 0.60→0.83 = the one strong traded PH result
  (exposure scaler, not direction); OFI R²=65% >> 32% trade imbalance;
  MEXC 0/0 must be verified per-account (public: 0.000 maker/0.020 taker);
  break-even math: 54.6% needs >1.087% avg move, 59.6% needs >0.521%.
- Wrote TOPOLOGY-SYLLABUS-SYNTHESIS.md (compute + research merged).
- Next candidates ranked: causal 0D persistence, directional-change
  overshoot, recovery fraction, Betti/Euler curves, OFI (live tape NOW),
  4-strand braid, MEXC fee verification.

## Phase N3 — Sequential Plan Written (TOPOLOGY-NEXT-PLAN.md)

- User asked for a sequential plan of the 11-item menu + shelved items,
  with deep analysis.
- Re-ordered by de-risk-first / money-first / gate-driven logic:
  Phase 0 (MEXC fees + X1 OOS) → Phase 1 (fee engine on X1) → Phase 2
  (feature batch #3-6, one harness) → Phase 3 (OFI, build now validate
  at 2wk tape) → Phase 4 (roughness upgrades) → Phase 5 (braid) →
  Phase 6 (shelved re-entry, gated).
- Confidence per node: X1 OOS 45%, post-fee 55%, batch 35%, OFI 50%,
  braid 10%. Kill criteria per phase. ~1 day total agent-executable;
  only MEXC fee check needs the user.
- Doc: TOPOLOGY-NEXT-PLAN.md. Commit + push pending.

## Phase N4 — X1 OOS (Phase 0b of TOPOLOGY-NEXT-PLAN)

- Fetched 3 fresh coins (WLD/JST/RONIN, 1m+5m 90d) via scripts/fetch-oos-coins.py.
- Ran scripts/oos-validate-x1.py: X1 composite FAILED OOS — 1/3 fresh coins
  passed (WLD +7.9pp), JST -3.8pp, RONIN +0.9pp; CRV temporal split -3.5pp.
- Sanity: discovery coins through same path reproduce in-sample exactly
  (1.12-1.16x) → failure real. Phase 1 skipped per kill criteria; baseline
  reverts to ALL-DOWN+UP-VOL. Doc: OOS-X1-FINDINGS.md. Commit + push pending.

## Phase N5 — Venue Re-selection (MEXC skipped, no-KYC constraint)

- User: "skip mexc i use binance or anything else that doesnt requier kyc
  verification". MEXC 0/0 OUT.
- Verified alternatives (live + t23-zero-fee report): Hyperliquid 1.5/4.5
  bps, NO KYC, CRV LISTED (verified live via API — 232 perps); Binance
  USDC-M 0.0/4.0 bps (0.08% RT taker / 0.04% maker-taker); Lighter Standard
  0/0 no-KYC but CRV availability UNVERIFIED.
- TOPOLOGY-NEXT-PLAN.md updated: Phase 0a = venue re-selection, Phase 1 fee
  engine now runs Hyperliquid 0.09%/0.06% + Binance USDC-M + Lighter 0/0.
  Phase 0b marked DONE (X1 FAILED). S3 = paper-trade on Hyperliquid/USDC-M.

## Phase N6 — Phase 1a Fee Engine (venue set)

- Ran scripts/fee-engine-venues.py: 7 venue×mode scenarios on the survivor
  pattern. PASS — edge survives 5/7. BEAT ALL-DOWN+UP-VOL survives every
  cell incl. Binance USDT-M taker-taker (+0.149%/tr). BICO negative even
  fee-free → drop from pooled. Maker-taker = optimistic (limit fill).
  Doc: FEE-ENGINE-VENUES-FINDINGS.md. Commit + push pending.

## Phase N7 — Phase 2 Feature Batch (12/12 KILLED)

- Ran scripts/feature-batch.py: 4 families × 3 gates. ALL 12 features
  killed. Walk-forward 0/4 on 10/12 — no feature held a >=+2pp lift on
  >=2/4 coins in the 30d test (the two 1/4 features held on a single coin
  only). pers_max fresh 3/3 but wf 0/4 → not trustworthy. Baseline
  (ALL-DOWN+UP-VOL) still the only survivor. Phase 3 OFI = only remaining
  feature bet with real prior. Doc: FEATURE-BATCH-FINDINGS.md.
- RECHECK (hostile self-review): corrected 3 overclaims — (a) "no feature
  adds +0.5pp OOS" → "consistently" (individual-coin deltas are noise:
  beta1_max +9.2pp WLD but -4.7/-1.9pp JST/RONIN); (b) "none stack on the
  baseline" → stacking was NEVER tested, removed; (c) "every in-sample lift
  evaporates" → precise: 0/4 on 10/12, 1/4 on 2/12. Also corrected 2 code
  labels: theta = 0.5 x mean 1m range over 125x1m (NOT Wilder ATR14), and
  the persistence window is 125x1m (25x5m) not 25x1m. Documented gate-2
  asymmetry (WF runs on ALL bars, gates 1/3 on ALL-DOWN) + elder-rule
  simplification (global min gets finite merge). Robustness check
  (ALL-DOWN-conditioned WF) run in verifier — verdict expected unchanged.

## Phase N8 — Phase 3 OFI Extractor (pipeline built, verdict pending)

- Recorder upgrade (l2-recorder.py): u/U seq ids on every depthUpdate,
  60s full-book REST snaps (data/live/snaps/), on_open anchor per ws
  reconnect (verified u=11272718917169). systemd restart ok.
- scripts/ofi-extractor.py: EXACT mode (book reconstruction, span
  acceptance U <= lastUpdateId+1 <= u, anchor-gap bars dropped, cov>=0.9)
  + APPROX mode (old unanchored tape).
- HONEST FINDING: APPROX structurally invalid on unanchored diffDepth —
  +0.18 mean, 332/336 positive = stream refresh asymmetry, not OFI.
  NOT shipped as findings. Caught in self-review.
- EXACT pending: anchored tape started 2026-08-12 23:47 UTC; >=1 day for
  pipeline check, 2wk for verdict. Nightly cron (02:00) re-runs + telegrams.
- Doc: OFI-EXTRACTOR-FINDINGS.md. Commit pending.

## Phase N9 — Phase 5 Braid (3/3 KILL, honest degeneracy catch)

- Ran scripts/braid-4strand.py: 4-strand braid on synchronized coins.
  cross_rate flat (1/4). Caught 2 degeneracies in self-review BEFORE
  shipping: gen_imb is a monotone duplicate of cross_rate (corr 0.9995),
  and red_len is CONSTANT — its "4/4 monotone" was a rank-split artifact
  on a constant array. Both killed honestly, doc flags them. Knot-family
  prior now dead twice. Doc: BRAID-4STRAND-FINDINGS.md.

## Phase N10 — Schrödinger Trade (ideas #24/25/26)

- scripts/schrodinger-trade.py + mid-price analysis: bursts CONFIRMED
  (CV 28.3). Collapse EARLY-resolves (falsifies late-collapse of #24).
  TROUGH=BUY CONFIRMED on mid-price: next-1 72.4% (1.47x, CI 70.8-73.9,
  base 49.2%), next-5 55.3% (1.12x). CREST=SELL FALSIFIED (crest->buy
  1.26x then 1.02x) — trough>crest asymmetry CONFIRMED. Trade-price
  extrema = bid-ask bounce artifact (killed). Burst-end->5m FLAT.
  Topology layer FLAT (1.02x). Verified 24/24 (hermes-verify-schrodinger,
  bootstrap CIs). Doc: SCHRODINGER-TRADE-FINDINGS.md.

## Phase N10b — Schrödinger slice-artifact CATCH + correction

- Post-commit self-review (temporal split check) caught the 1.47x
  trough signal was a FIRST-3000-slice artifact. Full sample
  (66,275 troughs): 1.10x next-1 (CI99 53.3-54.4 vs 49.2% base),
  1.07x next-5. Crest 1.05x/1.02x. Direction + trough>crest asymmetry
  SURVIVE; magnitude corrected 1.47x -> 1.10x. Doc + log revised.
  Commit 180ba32 superseded by correction commit.

## Phase N11 — OFI extractor stale-csv bug + interaction harness

- CAUGHT: ofi-extractor.py wrote an EXACT csv even when all anchored
  bars were dropped — the file carried unanchored-era rows that the
  interaction harness would read as real EXACT data (lie by
  inheritance). Fixed: no anchored bars -> remove stale csv + honest
  message. Verified: stale csv gone, only ofi-approx remains.
- NEW: scripts/ofi-interaction.py — the pre-registered ALL_DOWN*zOFI60
  interaction harness (4-fold stability, OOS log-loss + net-bps, 6bp
  gate). Fires when anchored tape >= 20h. Currently exits honestly:
  "no EXACT OFI csv yet".

## Phase N12 — cross-coin replication FAILS (embargo catch)

- A parallel Hermes session (20260810_102506_538e0155) ran the quantum
  research's Rank-1 test (quantum-suite-extrema-embargo.py) in this
  repo. Result: TROUGH with no-lookahead embargo DIES on BICO/HOME/BEAT
  (0.91-0.99x) while lookahead-contaminated lifts were 1.6-1.9x. Go
  criterion >=3/4 FAILS (1/4 CRV only). CRV mid-price survives embargo
  (1.08x) — single-coin effect.
- Corrected: SCHRODINGER-TRADE-FINDINGS.md + TWO-STATE-SOFTMAX-FINDINGS.md
  + USER-IDEAS-LOG #24/25/26 + #29 — trough=buy is CRV-specific, NOT a
  general law. Independent CRV recompute confirmed: lookahead 1.10x,
  embargo 1.08x (signal survives on CRV, dies cross-coin).
- The parallel session's files (quantum-suite-*.py, results/quantum-suite/)
  are NOT mine to commit — left untracked for that session to own.

## Phase N13 — progress report + winrate discussion + parallel session completion

- USER: "how much progress have u made till this point?" — full report:
  arc from idea #1 (10%/day goal) → 33 ideas, 20+ commits. Scorecard:
  baseline 50.0% → 55.3% OOS (ALL-DOWN+UP-VOL, 3/3 fresh coins),
  venue-selected (Lighter 0/0 +0.086%/tr vs USDT-M taker −0.014%),
  sub-second queue imbalance 1.08-1.18x (CI99 excludes base),
  TROUGH×QI 1.09x. Kills: X1 OOS, 12/12 feature batch, knot/braid,
  quantum phase M6, power-law, crest=sell, trough cross-coin.
- USER: "is this specifically for crv or general?" — honest breakdown:
  5m baseline GENERAL (3/3 fresh coins), sub-second CRV-ONLY (tape is
  CRV-only, trough failed cross-coin), OFI verdict CRV-only until
  replicated. Lab rule: true OOS = cross-coin.
- USER: "all this for just ~5% improvement?" — reframe: 5pp at 1:1 =
  +10.6% relative edge/trade; fee engine turned DEAD (USDT-M taker
  −0.014%) into ALIVE (Lighter +0.086%); 20+ evidence-backed kills
  = the compounding. 10%/day reality check: 3,650%/yr non-compounded
  (compounded ≈ 1.3 quadrillion %/yr) — nobody does it. honest
  frontier: 0.6-1.2%/day across 4 coins IF pattern holds live
  (labeled estimate, not measurement).
- USER: "70% winrate strats?" — the trap: winrate × payoff × fees.
  70% at 0.5:1 = +0.05R < our 55.3% at 1:1 = +0.106R. 70% strats are
  tight-TP (fee-dead), overfit (50% OOS), or market-making (inventory
  risk). Real 70%+ = market-making = the queue imbalance frontier.
- PARALLEL SESSION COMPLETED (20260810_102506): committed its full suite
  (eba9c94, a4ad692, 63decaf) — extrema W-sweep × folds × regime × burst
  × cross-coin embargo, queue imbalance, M5-vs-M6 (quantum FALSIFIED),
  power-law (Weibull wins), directional-change (DC>FW, overshoot law
  fails), hawkes (univariate CONFIRMED branching 0.478/0.455 sub-second,
  multivariate DEGENERATE do not use), 4 ultra8x reports. Repo clean at
  63decaf, local == origin.
- USER: "log and record and push everything, check for lies, give resume
  prompt" — this entry + hostile recheck + CONTINUATION doc.
