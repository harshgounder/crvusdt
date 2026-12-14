# CRVUSDT: trading research repo

CRVUSDT deep-dive: data, factor research, strategy development, and validation.

## SUMMARY

- **Indicator sweep falsification**: 2,874 cells swept across 30 tranches of
  the 11,312-entry catalog, 0 survivors (74 artifact-adjacent positives killed).
- **Hawkes self-excitation revision**: 79.2% of fills identified as same-ms
  order-splitting (revised branching ratio 0.276; EM closed-form 0.004).
- **Exact L2 OFI vs artifact rejection**: APPROX OFI rejected after isolating a
  +0.18 stream-refresh asymmetry artifact; EXACT mode built with u/U sequence
  IDs and 60s full-book snapshots.
- **Live tape & self-audit findings**: filtered 3,734 Binance @trade phantom
  prints (p=0, q=0), hardened the recorder with a systemd watchdog against
  silent-websocket wedges, and disclosed the opens-only %R overstatement in
  AUDIT-20260903-DEEP.md.

## Tests

```bash
python3 scripts/test-connector-lock.py
python3 scripts/test-f21-residual.py
python3 scripts/test-greens-fetch.py
python3 scripts/test-halt-resume.py
python3 scripts/test-paper-signal-engine.py
python3 scripts/test-replay-hourly-delta.py
python3 scripts/test-tick-log.py
```

## THE MULTISCALE PROGRAM (2026-08-11)

Divide data into cycles → moods → micro cycles,
find what works where, and build the cross-scale equation (what makes a 1m
pattern become a 5m one). Phases so far:

- **A. Oracle bound**: perfect candle execution = 36-69%/day net per TF;
  our strategies capture only 1.4-2.1% of the ceiling (ORACLE-BOUND-FINDINGS.md)
- **B. Regime map**: CRV is 95-98% range at every scale; regime filter
  multiplies edge 5-63x; choppy-day × range-hour = money cell (REGIME-FINDINGS.md)
- **C. Candle vectors**: 1m vectors sum to 5m EXACTLY; 80% of path info
  lost in projection; ALL-DOWN 1m → next 5m up 53.5% (CANDLE-VECTORS-FINDINGS.md)
- **D. Feature space**: the coin pair in basic dimensions; volume
  discriminates: ALL-DOWN ret + ALL-UP vol → 53.7% (FEATURE-SPACE-FINDINGS.md)
- **E. Base quantities**: the SI units of a market: 6 base quantities,
  everything else derived (MARKET-BASE-QUANTITIES.md)
- **Limits function**: both-sides max loss/win per candle; 1m is a fee
  trap (19.8% tradeable); aggregation limit is an envelope not a sum
  (LIMITS-FUNCTION-FINDINGS.md)
- **F. OOS validation (2026-08-12)**: unit-vector patterns tested TRUE
  OOS on BICO/HOME/BEAT: ALL-DOWN VALIDATED (54.6%, n=1349),
  ALL-DOWN+UP-VOL best (55.3%, n=608), V-SHAPE DEAD (OOS-VALIDATION-FINDINGS.md)
- **G. Quantum hierarchy (2026-08-12)**: candles are RESULTS not
  representation; trades are the photons. Identity downward 96.6% exact;
  1m path matrix rank ~1 (STRAIGHT LINE); chain trade→1m→5m→15m→1h
  verified (QUANTUM-HIERARCHY-FINDINGS.md)
- **H. Electron cloud (2026-08-12)**: atom/time-plane model: price
  shells + time orbits real; quanta NOT random (CV=78, power-law 1.21);
  equation R² OOS 0.087; direction not predictable (ELECTRON-CLOUD-FINDINGS.md)
- **I. Hawkes fit (2026-08-12)**: the proper self-excitation equation;
  REVISED after same-ms aggregation: branching 0.276, arrival-time beats
  Poisson, count prediction does NOT (HAWKES-FIT-FINDINGS.md)
- **J. Incremental Hawkes (2026-08-12)**: little-at-a-time fit: 79.2%
  of fills were order-splitting; EM closed-form branching 0.004; SGD
  trajectory DRIFTS (no single alpha/beta); surface is a flat ridge
  (INCREMENTAL-HAWKES-FINDINGS.md)
- **K. Compute audit (2026-08-12)**: Kaggle GPU changes nothing (tiny
  data, sequential algorithms); real limits = one day of trade data +
  the two hawkes-fit bugs now fixed (COMPUTE-AUDIT-FINDINGS.md)

Every user idea is logged verbatim in USER-IDEAS-LOG.md (append-only).

## THE STRATEGIES (validated, both CRVUSDT 1h)

1. **Both-sides Williams %R(14) on 1h + funding gate**: full spec in
   [STRATEGY-SPEC.md](STRATEGY-SPEC.md).
   - LONG: WR < -80, exit WR > -50 · SHORT: WR > -20, exit WR < -50
   - VETO entries when |8h funding| > 0.02% (90d-window evidence only: see spec §3)
   - Walk-forward (11 folds, 400d): **+168.55% out-of-sample**, 729 trades, 66.9% wr
   - 1h ONLY: 5m is a fee killer (-57%)

2. **candle3 (3green→short / 3red→long, SMA20 exit)**: from the strategy
   zoo, OOS-validated. **+245.58% out-of-sample**, 631 trades, 70.2% wr.
   Simpler than WR14: no gate, no params.

3. **Zoo map (2026-08-11)**: 13 families × 4 timeframes × 21 coins = 1280
   cells. 9 positive in-sample, all mean-reversion. OOS: ALL 4 CRV 1h cells
   survive (candle3 +116%, rsi_fade +78%, zscore +84%, WR14 +5% on true OOS
   folds); ALL non-CRV cells die. **CRV 1h is the only validated venue.**

## MONSTER-HUNT CATALOG SWEEP (2026-08-13 → ongoing)

Sweeping the full 11,312-entry indicator catalog, 100 at a time, priority
order (kline-computable first, needs-other-data deep-researched per data
class), opencode-authored sweep scripts, hostile-verified every tranche.
Ground truth (audited 2026-08-14): **2874 cells swept (t1-t30), 0 monsters,
74 thin artifact-adjacent positives, all killed.** Every positive is a
sign flip on a dead family, a z-of-binary, or a 100% subset of a dead
family. CRV's only survivors are the zoo's 4 mean-reversion edges.

- Wave-1 (t1-10): 673 cells, funnel → OOS gate, 0 survivors (FINDINGS-01..14)
- Wave-2 (t11 + needs-data): 197 cells, 6 artifact positives (FINDINGS-15)
- Tranches 12-30: 2004 cells, 68 artifact positives (FINDINGS-16..34)
- Per-tranche: MONSTER-HUNT-FINDINGS-NN.md + RESEARCH-NOTES-TNN.md +
  results/sweep-tNN/trancheNN-sweep.csv
- Next: tranche 31 (4201-4300: CDL candle-pattern block, 31
  kline-computable + 69 needs-other-data). See CONTINUATION-20260814.md.

## REPO MAP

- [STRATEGY-SPEC.md](STRATEGY-SPEC.md): the validated strategy (external-verification ready)
- [STRATEGY-ZOO-FINDINGS.md](STRATEGY-ZOO-FINDINGS.md): the 1280-cell what-works-where map
- [ZOO-WALK-FORWARD-FINDINGS.md](ZOO-WALK-FORWARD-FINDINGS.md): all 9 cells OOS-tested (4 survive)
- [PNL-DASHBOARD.md](PNL-DASHBOARD.md): exhaustive daily/weekly/monthly/total PnL
- [GOAL-10PCT-DAY.md](GOAL-10PCT-DAY.md): 10%/day feasibility verdict
- [CORRELATION-FINDINGS.md](CORRELATION-FINDINGS.md): CRV vs 526 coins + 12 macro: full battery
- [CORRELATION-METHODS-MASTERLIST.md](CORRELATION-METHODS-MASTERLIST.md): all dependence tests
- [EXTERNAL-REVIEW-20260811.md](EXTERNAL-REVIEW-20260811.md): spec review (analysis pending)
- [CRV-DATA-MAP.md](CRV-DATA-MAP.md): data coverage audit
- [SESSION-LOG-2026-08-11.md](SESSION-LOG-2026-08-11.md): full session record
- [CONTINUATION-20260811.md](CONTINUATION-20260811.md): next-window handoff
- [INDEX.md](INDEX.md): everything, where it lives
- [data/](data/): klines, funding, OI, holders, multi-exchange, live recorder, correlation/
- [scripts/](scripts/): validation, gate sweeps, pattern mining, recorder, pullers, correlation/
- [results/](results/): all CSVs (walk-forward, gate combos, patterns, correlation/)
- [research/](research/): 6 factor-tree reports

## STATUS

- Coin: CRVUSDT (Curve DAO): selected 2026-08-11
- **PAPER LOOP LIVE (2026-09-03)**: signal engine + demo-fapi connector
  + 10-min cron tick. First trade: LONG 823.9 CRV @ 0.3549 (57 fills,
  post-only clamp saved ~2.5% vs stale signal price). FULL AUDIT
  2026-09-03 evening: see AUDIT-20260903-DEEP.md (read-first doc).
  fix8 (sync-advance P0) implemented in the WORKING TREE, uncommitted;
  P1 landmine: last_confirmed_qty stuck 823.9 vs flat account ->
  silent halt at next signal (fix = A0 in the audit). Both Kiki PRs
  (#1,#2) adjudicated in audit sec 3: PR1 fee+opens-only-%R findings
  VERIFIED (headline +168.55% overstated ~40-50% and describes an
  opens-only oscillator, not the spec %R). The 09-03 02:00 UTC
  sync-advance P0 (CONTINUATION-20260903.md section 6) is FIXED
  in-tree by fix8: account closed the 823.9 exit (realized +6.68
  USDT), position flat. Tree suite: engine 9 fns pass; connector
  124 pass / 2 fail (root causes + fix plan: audit sec 2.3).
- **Research wave A LANDED** (crypto bots + strats, pro tier,
  research/wave-a/wave-a-report.md): extraction + usage map for this
  repo delivered; contract PARTIAL pass (12/50 URLs), refire queued
  with hardened brief (50+ URLs + full coverage list mandatory).
- Correlation study: v1+v2 batteries DONE (526 coins + 12 macro): v3 pending
- Recorder: LIVE (L2/trades/OI/funding/taker -> data/live/, gitignored).
  LIQ lane: subscribed (crvusdt@forceOrder) but 0 events in 22 days of
  tape incl. dump days; live all-market-liq probes also silent. Lane
  UNVERIFIED, not proven broken. OI flat on dump days is consistent with
  genuinely quiet CRV liq activity. Needs a functional test on a
  high-liq symbol before trusting the lane. Known tape quirk: Binance
  @trade emits phantom prints (p=0, q=0, real timestamps, 3,734 rows =
  0.05% of tape over 23d); every tape consumer MUST filter p>0.
- Quantum lane (2026-08-12): ideas #13-18 done: hierarchy, electron
  cloud, Hawkes (revised), incremental fit, compute audit, fee-aware
  backtest, TOPOLOGY lane (CW/Morse/knot + 6D state). All pushed.
- TOPOLOGY VERDICT (2026-08-12): Morse depth IS a real splitter , 
  ALL-DOWN + high down_grad = BEAT 59.6% (1.20x, n=455), CRV 51.1%
  (1.17x). JOINT P+Q persistence 1.08x (3/4 coins). Knot/writhe DEAD
  at this scale. Needs OOS treatment.
- FEE VERDICT (2026-08-12): validated 5m patterns NOT tradeable on Binance
  (0.1% round trip eats the edge: negative mean/tr). TRADEABLE on MEXC
  0/0: ALL-DOWN +0.073%/tr (+112.9% cum, n=1547), ALL-DOWN+UP-VOL
  +0.086%/tr (+59.2%, n=690); BEAT is the star (+0.249%/tr, 59.4% win).
  First post-fee-positive micro pattern in the lab: but still NOT 10%/day.
- Recorder: systemd-hardened (crv-recorder.service + crv-watchdog.timer,
  restarts on silent-websocket wedge: root cause of the 7h data hole:
  laptop suspend killed the stream, process stayed alive writing nothing)
- Next: paper-trade ALL-DOWN+UP-VOL on a 0-fee venue (Lighter 0/0 or
  Binance USDC-M maker; MEXC OUT per no-KYC rule) → per-session Hawkes
  fits (03:00/16:00/17:00 UTC orbits) → intensity-as-feature on the
  backtest → deep learning on order flow (once recorder has weeks of data)
- **TOPOLOGY SYLLABUS SWEEP (idea #19, 2026-08-12)**: full topology
  syllabus measured: 17 features × 4 coins. 14/17 FLAT. 2 mild signals:
  box dimension + Takens sv-ratio (path roughness, 0.92→1.07x, 3/4 coins).
  THE FIND: ALL-DOWN × LOW H1-persistence (no holes in P,Q cloud) = CRV
  50.8% (1.16x), BEAT 56.8% (1.14x): topological cleanliness adds to
  Morse depth. Research lane: 10× ultra8x Parallel runs in flight.
  Doc: TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md
- **PHASE 3 OFI (2026-08-12)**: order-flow-imbalance pipeline built.
  Recorder upgraded: u/U seq ids + 60s full-book snaps + on_open anchor
  per reconnect. scripts/ofi-extractor.py: EXACT mode (book
  reconstruction, span-acceptance, anchor-gap bars dropped) + APPROX
  mode (old unanchored tape). HONEST: APPROX is structurally invalid on
  unanchored diffDepth (+0.18 artifact = stream refresh asymmetry, NOT
  OFI): numbers not shipped. EXACT verdict pending: needs >=1 day
  anchored tape for pipeline check, 2wk for OOS. Nightly cron (02:00)
  re-runs + telegrams. Doc: OFI-EXTRACTOR-FINDINGS.md
