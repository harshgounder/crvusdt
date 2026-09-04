# RESEARCH-DEBT-20260905.md: what was assumed complete, skipped, or left incomplete

> Written 2026-09-05 ~01:30 IST after wave-r1 (6 runs, method-level) + wave-r2
> (5 drills with our numbers injected, 80-106K chars each) landed. This doc is
> the honest ledger of what the repo CLAIMED was done vs what actually exists,
> plus the research verdicts that now govern every open decision.

## Category 1: research that was assumed complete but is INCOMPLETE

1. TRIAL LEDGER DOES NOT EXIST. The registry's 4 strategies came out of a
   14,408-cell visible search (11,312 catalog + 2,874 monster hunt + 222
   screen) plus uncounted zoo parameter grids. wave-r2 pr7-fold-analysis:
   DSR and SPA are UNCOMPUTABLE from four winner totals; the per-strategy
   return paths of tried alternatives were never saved. This is now a MERGE
   PREREQUISITE for any EVO class-A candidate, not hygiene.
2. PER-FOLD DATA FOR MUTATIONS NEVER REQUESTED. EVO-0002/0003 were judged
   on aggregates (+14.26%, +11.40%) with no fold vectors, no aligned
   candidate-minus-baseline return series. Kiki must ship aligned paths
   before any merge talk (wave-r2: hold + request).
3. FUNDING HISTORY IS A 500-ROW WINDOW. The gate math uses a |funding|
   veto from an 8h-history pull that covers only the recent subperiod;
   the full 2025-2026 funding distribution was never pulled. A-FRESH
   refresh + funding-history backfill queued.
4. PAPER-BOOK LEDGER DOES NOT RECONCILE. 110 exits vs income census of
   24 commissions + 1 funding + 2 realized: wave-r2 maker report calls
   the ledger "not transparently reconciled" (95% confidence) and makes
   fill-level reconciliation a Phase 0 requirement for ALL next steps.
5. ORDER-BOOK DEPTH IS ONE-SNAPSHOT EVIDENCE. The venue comparison used
   point-in-time depth; queue turnover and markout were never measured.
   The 14-day diagnostic (below) fixes this.
6. REGIME CLASSIFIER NEVER FROZEN. "95-98% range" was measured once on a
   90d window and cited everywhere since; no frozen classifier exists to
   condition the live-book autopsy on regime state.

## Category 2: research SKIPPED entirely (promised, never started)

7. Cross-scale equation (idea #4, the repo's biggest stated idea):
   rank-1 hierarchy finding (1m path matrix = straight line) was never
   converted to a test. ORACLE-BOUND Phase D promised it. Still missing.
   Now cheap: 400d sub-1h klines proven sound on 09-04 (E2 retraction).
8. DC event ledger (directional-change events): promised in OFI synthesis
   NEXT items. No script, no results. wave-r2 OFI design folds it into
   the phase plan as optional.
9. Maker-fee truth probe (0.02% vs 0.05%): queued in the 09-03 audit as
   B1, never run. wave-r2 computed the stakes arithmetically: maker
   advantage ceiling is +6bp/trade vs a 43-76bp live deficit, so the
   probe is NO LONGER the interesting question (edge/execution is), but
   the fee-basis number still re-quotes every headline.
10. Trough replication by coin (rank-1 quantum-lane item): needs more
    tape; never scheduled. Recorder captures CRV only.
11. Two-state softmax baseline (quantum synthesis item): can run on
    existing data, never built.
12. VIX cointegration re-test with 400d daily data (correlation lane's
    one honest lead): never scheduled.

## Category 3: research DELIVERED but with holes the audits then widened

13. wr14 (+168.55% headline): three independent demolitions now agree.
    fee bug (+86.5% not +117%), opens-only %R, and fill-model flip
    (+5.26% -> -14.64% next-open, 19.90pp reversal). wave-r2 calls it
    FAIL/NO-GO at 97-99% confidence across all five reports. DISPOSITION:
    stop, keep in trial ledger, rebuild timestamp semantics only after
    core ledger work.
14. EVO-0002 (RSI-exit mutation): 89.74% of its same-close increment
    (+1.56pp) evaporates at next-open (+0.16pp survives), 145 added
    trades = +0.11bp/trade marginal. HOLD per three reports (85-92%).
    Merge only as preregistered ablation AFTER per-fold data arrives.
15. EVO-0003 (z 2.0->1.5): +37 trades, zero same-close gain, -0.96pp
    next-open vs 2.0 baseline. REJECT (90-97% confidence, all reports).
16. Registry BASE book: every strategy negative live (-0.18 to -0.76%/tr)
    while backtests survive next-open at +9 to +11%. This gap is now THE
    research question (Category 4).
17. OFI lane: 65% CKS R-squared is contemporaneous, not forecastable.
    CRV-only confirmatory test is UNDERPOWERED (50-80 ALL_DOWN events
    can only detect 11-16.3% partial R-squared at 80% power, not 1.5%).
    Verdict: NO-GO on CRV-only compute, CONDITIONAL GO on a pre-registered
    15-22-symbol pooled panel after 80%-power simulation, GO on data
    repair + blinded feature build. Full 8-phase runbook + 9-condition
    success gate delivered in wave-r2.
18. Orphan stop-variants (+24..55% unrealized): NOT evidence the registry
    works. Quarantined (99% confidence): unrealized, variant, not BASE,
    open-winner selection bias. Separate forward ledger if ever closed.

## Category 4: THE decision the research converged on

ALL FIVE wave-r2 reports independently converge on the same two calls:

A. NO-GO on capital. NO-GO on promotion. NO-GO on wr14, EVO-0002,
   EVO-0003. Confidence 85-99% everywhere. The registry as it stands
   is a research artifact, not a trading system.

B. GO on ONE experiment: the 14-day instrumented diagnostic on the demo
   loop (97% and 95% GO confidence). Two convergent designs:
   - live-gap-autopsy: paired marketable-shadow logger: for every signal
     record (C0 same-close benchmark, C1 first-detection marketable
     shadow, filled-subset C1, A actual fills) = separates alpha-failure
     (42% prior), post-only selection (30%), staleness (18%), plumbing
     (7%), funding (3%).
   - maker-execution-feasibility: randomized $25 GTX A/B (touch vs
     10bp-zone), never reprice, 30-min timeout, maker exit 5min then
     taker, markouts at 8 horizons, pass gates: 100% reconciliation,
     >=60 signals, >=20 fills, fill >=30% (Wilson LB >=20%), entry
     markout >=-3bp, combined >=-6bp, positive paired uplift.
   These are compatible: shadow logging is passive (no orders), the
   A/B arm runs on the existing loop.

C. Vehicle: BTC primary + CRV alt-testbed (82% vs 74% for CRV-primary).
   Port order on BTC: zscore 2.0 (0.33pp timing loss, cleanest) ->
   candle3 (9/11 positive folds) -> rsi_fade. wr14 excluded until
   rebuilt. Same 2025-07-07..2026-08-11 grid, next-open primary,
   zero retuning. Phase 0 = ledger reconciliation BEFORE any BTC run.

## Category 5: infra debts surfaced by this session (fixed or queued)

fixed 09-04: A0 landmine, halt-expiry (fix9-e), fill dedup (9a),
restart race (9b), income key + backfill guard (9c/9j), dup-cid
(9i), flat-side correction (9f), cron visibility (9g), trades/day
(9h), native fill lens (9d). suites 163+18 pass.
still queued: klines-refresh pipeline (A-FRESH), OFI clock decision
(reset 14d vs kill: wave-r2 says the 23-night repair is GO anyway),
registry re-test cron (due ~09-13, now runs both lenses natively),
root derivatives JSON refresh (24d stale), pr-branch archive state.

## Sources

raw landings: research/wave-r1/*.content.md (6 files) +
research/wave-r2/*.content.md (5 files), citation ledgers in
*.basis.json. This synthesis quotes only execution-verified lab
numbers cross-checked against results CSVs on 09-04.
