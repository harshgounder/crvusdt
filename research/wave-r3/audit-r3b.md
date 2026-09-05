# AUDIT r3b-signal-census-15m (muse, 2026-09-05): PASS+NOTE

> Audit of research/wave-r3/r3b-signal-census-15m.content.md (1,110
> lines, read full). Checklist B1-B6; 3 load-bearing citations
> fetched and verified at source level; every arithmetic block
> recomputed independently. L refs = content file.

## Verdict table
| Item | Verdict |
|---|---|
| Overall | PASS+NOTE (adopt as research plan; NO literature cell is CRV alpha) |
| B1 our-numbers | PASS (private/public separation honored: figures labelled 'YOUR VERIFIED INPUT', not laundered through fake citations) |
| B2 citations | PASS+NOTE: 15 sampled, zero fabrications. Source-fetched + CONFIRMED: [6] Anderson lead-lag 16-118s mean ~57s; [22] ~15,000 tech rules out-of-sample death; [25] PF 3.54 $38,349; [35] OFI linear-vs-depth; [11] Binance 0.02%/0.05% regular; [19] Bitfinex->Kraken 15s/70% accuracy. Cell-level NOTEs on [16][4][17][18][23]. FIX: L251 trailing-stop mis-cites [36] (should be [34]); ~14 uncited padding refs |
| B3 arithmetic | PASS zero errors; flags OUR input inconsistency (see erratum below) |
| B4 completeness | PASS: P1-P8 all verdicted; 14 new conditioner families surfaced |
| B5 verdict | PASS: specific build, honestly hedged ('best literature-consistent candidate, NOT proven edge', low-to-medium confidence) |
| B6 contradictions | PASS: dead stay dead (OFI VERY HIGH reject, wr14 kept dead, no sub-0.1% fee smuggling; our 0.02%/side correctly labelled 'internal model' vs real 0.05% taker) |

## ERRATUM the audit caught in OUR injected data (commander error, on record)
Our waves' oracle figure '15m ~0.345% net/bar' came from
49.6%/DAY / 144 BARS: but 15m has 96 bars/day (144 was the 10-minute
example). Correct: 49.6/96 = 0.5167% arithmetic; geometric
(1.496^(1/96)-1) = 0.4205%/bar. The audit's build order #1: 'Stop
and reconcile the oracle.' CONSEQUENCE: the 'any per-bar claim
>0.3% = simulator bug' guard needs re-pinning: the TRUE oracle
ceiling is ~0.42%/bar geometric; 0.3% guard stays CONSERVATIVE
(below true ceiling) so it remains valid as a tripwire, but the
stated ceiling number in plan + future briefs is 0.42, not 0.345.
Nothing conclusions-changing: our 0.02-0.05% targets are ~10x below
either value.

## TOP 5 decisions folded into plan
1. Build spec (L1048): P5 prior-range/channel-breakout core,
   gated by lagged 1m realized vol + UTC session + one lagged
   BTC-relative shock; OI-change, premium/funding, taker imbalance
   as INTERACTION/VETO features; train on realized NET outcome at
   6 bps; require survival at 10 bps; permit FLAT when predicted
   net below threshold.
2. Kill list (pre-reject, do not relitigate without new tape):
   raw 15m OFI; standalone oscillator sweeps (P3 REJECT
   standalone: fade is conditional); naked candlestick
   classifiers (P5 caveat); completed-1m BTC-lead entries
   (killing arithmetic L1024: 57s mean lead - 60s bar = -3s);
   naked funding-sign/OI-sign/UTC-hour/liquidation-alarm rules;
   ANY TP <6 bps gross (L1030: +1bp live taker example = -5bp
   net at our floor); any per-bar >~0.3% without reconciled
   oracle.
3. P-family dispositions: P5 PRIMARY (medium conf), P1/P2
   conditional, P3 fade-only-as-conditioner, P4 feature-not-naked,
   P6 feature-only, P7/P8 MANDATORY controls (very high conf).
4. Cost lock: run sims at THREE cost points 6/8/10 bps RT and
   define every denominator (per played bar vs per bar; simple vs
   compounded) before anyone quotes a number.
5. Ledger: birth trial-ledger + QUARANTINE the old 14,408 looks
   (they never touch greens DSR).

~1,150 words, all claims located. Audit positives: private-input
separation done right; source-fetch on load-bearing cites;
independently recomputed OUR injected oracle and caught the
commander's 144/96 division error.