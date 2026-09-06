# GREENS-15M-PLAN.md: trade every 15-minute candle (user directive 2026-09-05, hardened v3)

> Directive (verbatim intent): "trade at the start of each 15 min
> candle and close before or forcefully when the candle closes,
> see what went right or wrong and why, optimize over thousands..
> hundreds of thousands of iterations". PART 9 idea, now PRIMARY
> mode. Period stays a parameter (15m chosen today).
> v1 draft had 6 real holes; v2 stress-tested them (section 6).
> v3 (09-06) folds the FULL r3 research wave: audits r3a-r3g all
> closed (r3a-f PASS+NOTE, r3g REFIRE on cost premise only).
> Section 10 is the v3 delta: cost reality re-pinned, fetcher
> acceptance criteria, sleep-safety rules, ML protocol lock.

## 0. HONESTY GATE (non-negotiable math, unchanged)

- Oracle bound (ORACLE-BOUND-FINDINGS.md): perfect-hindsight 15m
  = +49.6%/DAY. ERRATUM (r3b audit, 09-05): the ~0.345%/bar I
  quoted divided by 144 (the 10-min example); 15m has 96 bars/day.
  Correct: 0.5167% simple, 0.4205% geometric per bar WITH
  CLAIRVOYANCE. The 0.3% tripwire stays (conservative: below the
  true ceiling, fires early). Real strategies land ~2% of oracle.
  "Every bar green" is an ASYMPTOTE, not this week's promise.
  What IS promised: every
  bar gets a decision + result + logged reason + a measured
  green-rate the optimizer climbs.
- Winnable share: 64.4% of 15m bars range >= 0.6%.
- Cost floor per played bar (V3 RE-PIN, r3f audit): the v2 line
  "2 x (0.02% taker + 0.01%) = 0.06%" MISLABELED the Binance VIP0
  MAKER rate as taker. Real floors: TAKER-LEG round trip =
  0.05+0.01+0.05+0.01 = 0.12% per completed played bar (0.11%
  iff BNB discount operationally verified per-fill); 0.06%
  survives ONLY as the labeled maker-maker scenario (and maker
  fills carry the adverse-selection tax, r3a/r3f: never promote
  on maker math measured on luck). Sensitivity cube: 4/6/8/10/
  12 bps. Consequence: honest net band 0.02-0.05% now needs
  14-17 bps GROSS per bar = 33-40% of the oracle ceiling:
  maker-heavy execution or low-play selectivity must carry the
  load; taker-only at 0.12% is likely dead (G1 verdict will say).
- Demo fills cannot certify maker behavior: simulator reports
  BOTH lenses always (taker-now vs maker-if-enforced).

## 1. TIMING ARCHITECTURE (the hole #1 fix: bar-aligned ticks)

Draft said "1m tick + 60s entry window". Wrong on demo reality:
10x error exposure, retry storms, shifted-bar semantics. v2:
- cron stays EVERY-MINUTE ('* * * * *') but paper-tick.sh gains
  a schedule guard: at minutes 0,15,30,45 sleep ~12s (bar settle)
  then run FULL tick (engine + connector); all other minutes exit
  silently with ZERO api calls. So: no private-call storm, no
  extra error class, existing consec-error/halt semantics
  untouched (only quarter ticks can error).
- Quarter tick sequence (e.g. 00:15:12):
  1. fetch last 3 x 15m klines (public): closed bar N (true OHLC),
     live bar N+1 (its open = the TRUE bar-open price)
  2. engine writes greens ENTRY row at bar N+1's true open with
     the decided side (no modeled next-open guess: the open IS
     known, we are 12s into the bar)
  3. connector same process: net changed -> BUY immediately:
     actual fill ~00:15:13 vs booked open 00:15:00 = seconds,
     logged as slip
  4. next quarter (00:30:12): EXIT row at bar N+1's TRUE close;
     connector SELLs: hold = 00:15:13 -> 00:30:13 ~= exactly one
     bar. THE BOOK IS THE BAR. No 5-min-shift lie.
- Entry POST failure (rc!=0 / no fill by TTL): entry dies with
  the bar (bar-scoped TTL, section 2), engine next tick sees the
  cell open-with-no-fill state and writes 'MISSED' (section 4):
  NO entry retries. A late entry is a different trade than the
  bar's open: refused by policy.
- Exit POST failure: exit IS retried (next minute's guarded
  tick re-POSTs: transition cid net->0 is stable, dup-guard
  passes only when pending empty): being flat is always safe,
  being late-but-eventually-flat beats staying long forever.
  Exit retry asymmetry is deliberate and documented.

## 2. CONNECTOR CHANGES (minimal, G3)

- per-order 'ttl_ms' field: greens transitions carry
  ttl = ms-to-bar-close (from live bar's next close ts); 1h
  lane keeps 3600s default. process_ttl reads per-order ttl.
  (The global 3600s TTL is exactly what armed the incident
  re-arm at hourly cadence; sub-bar TTL bounds the blast radius
  to ONE bar even if every other layer fails.)
- stable transition cid, account-truth sync, camera, flock,
  tick-log, operator-clear: UNCHANGED, they already hold. The
  exit retry rides the same guards.
- net combination: greens cell lives in state.json positions as
  'greens15m|BASE' -> existing compute_net includes it. 1h lane
  cells untouched. When both open: net = 2 = $200 combined
  target. Accepted: one wallet, one truth chain (two writers to
  positionRisk is the incident's original sin, never repeat).

## 3. DATA + SIMULATOR (G0 + G1)

G0 scripts/greens-fetch.py: pull BOTH 15m AND 1m klines, 400d,
openTime-anchored, integrity-gated (OHLC sane, ts%900000==0 for
15m, gap count 0, 1m->15m resample cross-check must be ~100%:
closes the A-DATA/F19 re-pull debt for these TFs). 1m is MANDATORY
(hole #2): TP-hit reconstruction at 1m resolution kills the
OHLC path-ambiguity lie (did TP hit before the reversal? high/
low cannot say; the 1m sequence can, with only within-minute
ambiguity, resolved PESSIMISTICALLY).
G1 scripts/greens-sim.py: policy decide(ctx)->side (+tp_frac
grid). Families P1-P8 (momentum, reversal, RSI-15 fade, SMA20
carry, range-breakout, vwap-dev, random control, flat control).
Per bar: entry open, TP if the 1m path crosses it (pessimistic
tie-break), force close at close, costs per section 0, funding
flagged on bars whose hold crosses an 8h boundary (~3 bars/480:
negligible, still modeled).
G1 FOLDED DECISIONS (r3a audit, research/wave-r3/audit-r3a.md):
 - TP grid = fixed gross levels {0.06..0.30%} (12 values, centre
   0.08-0.11 = our honest net band); NO sweep above 0.30% (>0.3
   per-bar claim = simulator bug guard); ATR-scaled g_t =
   clamp(k x ATRpct, 0.08, 0.30), L_ATR={20,48,96}, K={0.10..0.35}
 - trailing/decay forms = TICK-REPLAY RESEARCH ONLY (not live,
   not primary): 6 trail pairs + D1-D3 decay, documented as
   secondary (adverse-selection + path-dependence unresolved)
 - DUAL BOOKS in sim + bar-log: Book A taker-at-touch, Book B
   queue-aware maker with fields price_touched/venue_filled_qty/
   residual_qty/force_close_qty; Book B = 'unknown' when queue
   data absent (never invented)
 - tie-break INVARIANCE TEST for fixed TP (unit test: pessimistic
   vs optimistic must not move fixed-TP results; if it does, the
   path reconstruction is wrong)
 - PRE-REJECT: raw 15m OFI-triggered exits (R2~0 our tape);
   GTX-only limit-at-close without market fallback (can strand a
   position open across bars = violates the defining contract)
Metrics: green-rate (played-only), play-rate, mean net/played
bar, worst bar, longest red streak, PnL/day at $100, ALL vs the
0.06% fee floor. Vectorized: 38,400 bars in < 2 min.

## 4. PER-BAR RESULT LOG (what went right/wrong, AS DATA)

greens-bar-log.jsonl, one row per 15m bar (live G3 + sim G1
identical schema so live-vs-model is directly comparable):
{bar_ts, call, side|none, tp_frac, booked_open, booked_close,
entry_fill, exit_fill, exit_kind: TP|FORCE|MISSED|NO_TRADE|
FLAT_CALL, green (net>0 after costs), net_pct, fees_pct,
slip_bps, mfe_pct, mae_pct (from 1m path), reason_tag:
wrong-dir | right-no-move | tp-too-far | tp-too-close |
entry-missed | data-gap | no-signal}
Weekly aggregate (G4): green-rate trend + reason-mix shift =
the optimizer's feedback target. 'FLAT_CALL' bars are NOT
counted green or red: play-rate is the honesty dial (a lane can
fake a 90% green-rate by playing 5 bars/day).

## 5. OPTIMIZER + PROMOTION (G2), trial ledger at birth

- 11-fold expanding walk-forward on the 400d; next-open lens
  MANDATORY (the wr14 lesson: same-bar-close = LOOKAHEAD);
  per family x TP grid 0.1..1.0 ATR-frac.
- OBJECTIVE (r3c fold): maximize J = LCB_95(E[R_day]) -
  lambda_tail x UCB_95(ES_99(-R_day)), R_day = 96-bar sum.
  GREEN RATE = secondary diagnostic, NEVER the optimizer's
  target ('hit rate alone does not identify expectation').
- SEARCH BUDGET (r3c, DERIVED): max 8 pre-registered candidate
  CENTERS per promotion cycle (8 x p(10/11)=0.00586 -> FWER
  4.59% <= 5%); plateau neighbors count only if strictly
  diagnostic (neighbor replaceable = contestant = new trial).
  Rate-limit hypotheses, not CPU.
- PLAY-RATE FLOOR: main lane pi >= 0.10 (~9.6 plays/day).
  'Five sure bars/day' (G=5.208%, $0.10-0.25/day) = degenerate
  abstention: allowed only as separately-labeled SPARSE
  SATELLITE, never counted as the all-green win. CUSUM math:
  drift detect at 5 plays/day needs 43-172 days vs 2-9 at 96:
  sparseness blinds the regime-shift alarm.
- REGIME PROTOCOL (r3c stability table): drift inside plateau
  -> pre-specified refit only; jump/spike/all-deteriorate ->
  pause / reject / retire. Data growth honest: 2,880 bars/month
  = 7.5% of window.
- SIZING TRUTH: $50/day at $100/bar NOT tape-derived (96 plays
  x 0.02-0.05% = $1.92-4.80/day): $50 = capacity scenario only.
- PROMOTION BAR (r1 gate, unchanged): >=10/11 folds positive
  (sign), t > 2.228 (10 df), plateau (neighbors within 20%),
  PBO-style fold embarrassment <= 5%.
- TRIAL LEDGER (closes the 14,408-opportunities sin for this
  lane at birth): every param set ever tried ->
  research/greens-trials.jsonl {ts, family, params, fold,
  metrics-hash}; DSR/SPA become computable for greens results.
  Old 14,408 lane QUARANTINED (r3c): frozen; confirmatory
  claims need a NEW untouched forward sample, no retroactive
  DSR on winners-only records.
- Rejection is a VALID outcome: G2 may certify ZERO families;
  then G3 does not happen and the honest finding is 'no
  fee-beating 15m policy in these 400d' (still data, still
  logged).

## 6. WHAT v1 DRAFT GOT WRONG (audit trail of the plan itself)

H1 1m-tick storm: draft cadence multiplied error exposure and
  retry classes; replaced by quarter-aligned guarded ticks.
H2 TP path ambiguity: draft sim'd TP off bar high/low (a lie);
  fixed: 1m-reconstructed paths, pessimistic tie-break.
H3 Entry/exit retry asymmetry: draft's 'exit retries, entry
  skips' was implicit; now explicit policy (late entry = wrong
  trade, late exit = eventually right).
H4 Shifted-bar semantics: draft +5min cron would hold 00:20->
  00:35 (not the candle); fixed: in-script settle-sleep at
  quarter marks, hold = bar to the second.
H5 Global TTL: draft kept 3600s pending window; sub-bar TTL now
  per-order (blast radius = 1 bar even in total-guard-failure).
H6 Book pollution risk: draft said 'write to paper book'; greens
  rows go to state.json cell + own bar-log only; the 1h
  paper-book stats stay clean.

## 7. PHASES + GATES (execution order)

G0 fetch (blocking) -> integrity acceptance
G1 sim (uses G0) -> sanity vs known bounds (mean net/played bar
   must be < oracle ceiling 0.42%/bar geometric [0.3% tripwire
   kept as conservative early-fire]; any family at/above =
   simulator bug, investigate before believing)
G1 FOLDED DECISIONS (r3b census audit, audit-r3b.md): P5
   range/channel-breakout = PRIMARY core; P1/P2 conditional;
   P3/P4/P6 = conditioners/features only (P3 standalone REJECT);
   P7/P8 mandatory controls. Entry spec: gate on lagged 1m
   realized-vol + UTC session + one lagged BTC-relative shock;
   OI/premium/funding/taker-imbalance as interaction/veto;
   FLAT permitted when predicted net < threshold. Cost lock:
   ALL sims run the cost cube 6/8/10/12 bps RT (V3: 12 bps is
   the taker-leg floor; 6 = maker-maker labeled scenario only),
   denominators defined in report
   headers (per played bar vs per bar; simple vs compounded).
   Kill list (no relitigating without new tape): raw 15m OFI,
   standalone oscillator sweeps, candlestick-as-signal,
   completed-1m BTC-lead entries (57s lead - 60s bar = -3s),
   naked funding/OI/UTC/liquidation rules, TP < 6 bps gross.
   Old 14,408 looks QUARANTINED from greens DSR ledger.
G2 walk-forward + ledger -> GREENS-FINDINGS.md + certified pick
   (or documented zero)
    |
  USER LETTER GATE: family + tp setting + GO for live
    v
G3 cutover: engine live lane, bar-log, soak-greens auth source
   ($100 cell, quarter ticks)
G4 nightly re-sweep cron (versioned param updates, never
   silent), weekly reason-mix report.

## 8. TOGGLES + MANUAL ACTIONS

- flipped already (no permission needed): none new today.
- G0-G2 = pure research/code on this box, running TONIGHT on GO.
- G3 = family letter + explicit GO from you.
- YOURS (manual): keep the laptop awake + plugged tonight and
  each soak night (suspend = missed bars, logged MISSED, plus
  a live position held through sleep until the next tick exits
  it: awake is the whole point).
- Later, separate: E-track (real venue, KYC, maker-fee probe,
  trial-ledger rebuild for the OLD 1h lane).

## 9. RISK REGISTER (v2)

R1 overfit-400d: walk-forward + plateau + PBO + ledger; zero
   certification is an allowed answer.
R2 demo theater: both lenses always; live slip logged vs booked.
R3 rate limits: quarter ticks only, public klines per tick.
R4 churn: $100/bar x 96 worst-case-red-day ~= -$70/day on
   $5k demo (1.4%): bounded, paper, data-collection justified.
R5 re-arm class at new cadence: sub-bar TTL + 3 kill layers +
   replay-harness pattern (greens gets its OWN harness mode
   before cutover, same discipline that closed the incident).
R6 two-lane interference: combined net accepted (one wallet);
   the 1h lane's exits can coincide with greens bar exits:
   delta = net difference, mirror handles; soak authorization
   extended to match EITHER book source.

## 10. V3 FOLD (09-06): r3d/r3e/r3f/r3g verdicts -> requirements

10a. G-LIVE FETCHER ACCEPTANCE CRITERIA (r3d audit MUST-DO,
each was a real defect found against greens-fetch.py code lines):
  - empty page mid-window = HARD FAIL, never write partial as
    complete
  - duplicate/overlapping pages: fail on conflicting bytes, do
    not silently absorb
  - retry split by status: 429 -> honor Retry-After and pause;
    418 -> abort; 403 -> stop; 5xx -> backoff. NO blind retry
    on any exception (would re-hammer a banning endpoint)
  - send endTime bound; assert rows[0]==cursor + adjacency per
    page; persist used-weight/Retry-After headers + per-page
    SHA-256
  - store full 12-field rows OR formally waive trade-count
    recon (7-col CSV cannot support it)
  - fetch funding ledger (boundary-bar pessimistic charge);
    archive checksums + manifest; polling limit=2, history
    limit=499 default (1500 stayed fine for the G0 pull)
  - zero-volume filler rule stays canonical: open/close from
    first/last TRADED row (tape beat doc; 0 mismatches/38,400)

10b. G3 SLEEP-SAFETY RULES (r3e audit, the forced-close-missed
killer case: position open, laptop sleeps, bar closes, wake 3h
later at an arbitrary price):
  - PRE-OVERNIGHT POSITIONING: no greens ENTRY unless the next
    guaranteed-awake window covers entry + 15m + settle; last
    bar before a declared-sleep window force-closes early
    (market before the risk window, contract-preserving)
  - WAKE FLATTEN: on resume, ANY open greens bar-log row older
    than 20 min -> immediate reduce-only close, status
    LATE_FORCE_CLOSE, slip vs bar close logged
  - FLATTEN EXEMPTION for the operator-clear gate (r3e B2): a
    halt must NEVER strand an open position: reduce-only close
    runs even under require_operator_clear; only NEW entries
    stay gated (removes the deadlock the doc exposed)
  - tick-freshness watchdog: alert if no tick-log record within
    22 min during declared-awake hours (sleep vs death split)
  - server-time skew assert < 2s at entry (cheap add to the
    quarter-tick path; RECV_WINDOW exists, explicit check logs)
  - resident systemd unit replaces cron for the greens lane
    (AccuracySec + Persistent catch-up verified on this box);
    inhibit suspend while a position is open (AC + plugged)
  - cid-query of orders is WRONG on demo (V1/V2): flatten
    verification goes through orderId camera + positionRisk

10c. EXECUTION POLICY (r3f audit TOP-5 pins):
  - deadline close = TAKER by default unless a resting TP
    already filled; GTX for controlled experiments only, never
    guaranteed-completion (reject on real venue = missing
    transition, must route to account-truth/reconcile)
  - model mixed 8.3-9 bps, PROMOTE only at 11-12 bps scenarios
  - venue: stay Binance (demo -> mainnet path). Hyperliquid
    shadow ONLY after: CRV perp exists + depth verified
    (metaAndAssetCtxs), wallet/region clear, native recorder
    built, ALO intent-to-trade trial passes at 10.64bp taker /
    4.88-7.76bp maker scenarios. The ~$0.35/day taker saving
    NEVER justifies a port. No coin-swap-and-call-it-a-port.
    Bybit rejected on fees (0.13% RT), dYdX rejected on CRV
    depth (sparse), OKX unknown-tier pending account check.
    MEXC: NOT covered by r3f, no verdict exists, do not cite.
  - denominator pin: 1 played_bar = 1 round trip (96/day).

10d. ML PROTOCOL (r3g audit, adopted-with-12bp-repin):
  - model lock: regularized logistic one-lag reversal BASELINE
    (mandatory) + ONE shallow GBDT meta-label/veto (depth 2-4,
    locked tiny grid, 30-60 availability-timestamped features).
    Standalone GBDT exploratory. NO deep/transformer at 38K
    dependent rows.
  - fold geometry adopted verbatim: 184d + 11 x [1d gap + 15d
    test] + FINAL 40d UNTOUCHED holdout; 17,664 -> 33,024 train
  - labels: triple-barrier style with vertical = bar close,
    green = NET after cost at the scenario floor, first-touch
    from actual fill convention (+12s), forced-close payoff +
    costs attached
  - FLAT is a scored decision: play iff pW-(1-p)L-C > 0;
    pi >= 0.10 floor stays (72 trades at 5% = unstable)
  - promotion: paired-delta vs best rule (H0: mean <= 0,
    require >= 0.02%/incremental bar) + our full bar (10/11,
    t>2.228, plateau 20%, PBO<=5%, DSR, holdout, cost-stress
    at 12bp)
  - regime: 4 CUSUMs (hit/calendar/play/payoff) + action ladder
    maps onto the r3c stability table
  - feature discipline: r3b conditioner set PRIMARY; OI/
    premium/funding/taker-share/BTC-lags = pre-registered
    veto/interaction ablations only; [30] Jaquart numbers
    UNVERIFIED (paywalled): do not cite until independent pull
  - every threshold/family/geometry/post-result tweak counts as
    a trial in greens-trials.jsonl from the first commit.
