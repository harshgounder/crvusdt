# AUDIT r3e-exec-feasibility-rest-laptop (muse, 2026-09-05/06): PASS+NOTE

> Source: muse-spark-1.3-contributor via opencode, session proc_f0c73d772521.
> Content file research/wave-r3/r3e-exec-feasibility-rest-laptop.content.md
> (1,437 lines) read in full. Live-box checks used read-only commands only
> (man pages, systemctl show, journalctl, /sys/power listing). No edits,
> no commits, no scratch files by the auditor.
> Provenance note: an earlier draft of this audit file was written from
> reasoning summaries before the run log was pulled, then deleted
> unverified. This version is rebuilt from the captured run output only.

## Verdict: PASS+NOTE

Core feasibility framing is sound and our numbers are engaged. NOTE covers:
cid-query path is WRONG on demo-fapi, two refs are sloppy, latency class
numbers are not importable, and three blind spots need G3 additions.

## E1 - OUR-NUMBERS: engaged, two substitutions flagged

Engages ours directly. Cadence and contract quoted:
- one CRVUSDT perpetual-futures 15-minute lane, about $100 notional (L29)
- 96 quarter-hour boundaries per UTC day (L242)
- cost floor entry plus exit 2 x 0.03% = 0.06% = 6 bps, $100 x 0.0006 (L69-70)
- force-close contract as hard constraint, exit limit POST at close-30s,
  never hold across bars (L553-556)
- gross hurdles 6 bps cost + 2 bps net = 8 bps, 6 + 5 = 11 bps (L79-80)

S1 (declared proxy, acceptable): BTC/ETH one-minute sigmas stand in for
CRV, sigma_1m 0.1168193% BTC and 0.1221597% ETH (L315) to 8.07/8.44 bps
table (L335-341). Doc hedges that CRV is not BTC and the useful result is
scale (L343). G3 must label these proxy, not CRV-measured.

S2 (gap, matters for E4): doc never engages our halt-with-human-gate
design. Its safety states are its own invention (WAIT_BOUNDARY, SAFE_HALT,
L736, transitions to reconciliation or flattening L736) with no mention of
fix9-n operator-clear, tick-log, or flock. E4 mappings below are therefore
the auditor's, not the doc's.

## E2 - CITATION REALITY: 15 sampled, systemd verified on this box

Box: CachyOS kernel 7.2.0-1-cachyos, systemd present, crontab and chronyc
absent (cron itself is not installed here, scheduler is Hermes cron).

Verified in man systemd.timer on this box:
- AccuracySec defaults to one minute (L650-651 claim, man matches)
- if the target service is already active, a timer does not start a
  second instance (L651 claim, man matches)
- calendar events missed during sleep are processed after resume,
  WakeSystem=true defaults false, Persistent=true catches up (L666-667;
  Persistent part verified in man: triggered immediately if it would have
  been triggered at least once while inactive)
- OnCalendar defines real-time wall-clock events (L650, man section exists)

Binance load-bearing claims: live fetch of developers.binance.com and
freedesktop html returned empty/418 from the sandbox, so not
independently fetched; assessed against known docs plus our venue file:
- kline schema and weight, identified by open time, weight 1 for limits
  below 100 (L192, L490-494, ref 82): consistent with real fapi docs
- API system is asynchronous and some response delay is normal (L200,
  ref 10): real caveat
- doc refuses to invent numbers: No such defensible distribution was
  found (L194-200); defensible answer is UNKNOWN (L455). That refusal is
  the citation highlight, no fabricated fapi p95
- timeout and UNKNOWN handling, rate-limit headers, recvWindow default
  5000 ms (L505, L478, L529, ref 61): standard, aligns with our V6

Sloppy refs flagged, do not quote as authority:
- ref 30 titles as Checking you are not a bot (L1381, freedesktop URL):
  junk mirror entry beside the real ref 81
- two-second futures WebSocket kline cadence (L200, ref 37) cites REST
  Open API v1.0.0 via binance.th (L1441): wrong endpoint family (TH spot
  REST for a USD-M WS claim). Claims minor, cites unusable.

## E3 - ARITHMETIC: all recomputed, zero errors

Re-ran every number in python on this box:
- range shares 6/84.9 = 7.07% (L96), 8/84.9 = 9.42%, 11/84.9 = 12.96%
  (L100-101)
- oracle 0.345% x 0.02 = 0.0069% (L132-137); 2/0.69 = 2.90x,
  5/0.69 = 7.25x (L141-142); 0.02/0.345 = 5.80%, 0.05/0.345 = 14.49%
  (L146-147). Note: doc inherits our injected 0.345 here; math inside
  the doc is exact, the input itself was later corrected to 0.42
- 45s Brownian: sigma15m 0.849/1.59577 = 0.53203% (L288);
  sigma45s 0.11897% (L294); E|r| 0.09492% = 9.49 bps (L302);
  ratios 474.6%, 189.8%, 158.2% (L306-309)
- BTC/ETH 8.07/8.44 bps (L321-328), factor 0.69099 (L331)
- 30s sigma30s 9.71 bps, E|r| 7.75 bps (L371-373); BTC variant
  6.59 bps (L377); combined 75s 15.36 bps sigma, 12.25 bps E|r|
  (L392-396); 245% of 5bp and 612% of 2bp (L398)
- 0.2s moves 0.54/0.63 bp (L482-486); 825/900 = 91.67% (L387);
  500 plays at 10% to about 52d, at 25% to about 21d (L1097)

## E4 - ACTIONABILITY vs OUR STACK

- Replace cron-spawned trading with a continuously running systemd
  service using a persistent HTTP session, a monotonic deadline loop
  (L22), put boundary timing inside the resident process (L23):
  NEW-REQUIREMENT. We have cron 10-min plus planned quarter ticks,
  no resident loop. Biggest build item.
- Set entry Persistent=false, on every wake or process start enter
  reconciliation mode not trading mode (L669-674):
  NEW-REQUIREMENT. run_reconcile exists in connector
  (testnet-connector.py:1159) but no wake/boot-discontinuity
  detector, no Persistent=false policy (no paper-tick.timer unit
  on box, LoadState=not-found).
- Inhibit suspend while the bot is armed, require AC power
  (L669-672): NEW-REQUIREMENT. No inhibitor or caffeine wiring in
  scripts; electron-cloud 08-12 precedent (recorder alive, wrote
  nothing 7h) unaddressed.
- Generate deterministic clientOrderId, query by original client ID
  (L519-525): WRONG on demo-fapi. Venue contract V1: we send our
  20-hex cid, venue keeps its own base62 string. V2: userTrades
  returns clientOrderId None string on every row, so cid-keyed
  paths are blind. Doc's cid-query path is the blind path; our
  fix9-o orderId camera is the working join. Doc never mentions
  orderId-join.
- Make every exit reduce-only (L528), staged reduce-only close
  T-30s, T-10s, T-5s, T-3s, T-1s (L572-578): NEW-REQUIREMENT for
  the staged T-machine; the reduce-only primitive itself is
  ALREADY-HANDLED (V5, connector places reduce-only corrections,
  testnet-connector.py:1509).
- Never blindly retry an order whose execution status is unknown
  (L506-529): PARTIALLY-HANDLED, VERIFY. Direction matches our
  design, but connector signed_request carries RETRIES=3/BACKOFF=2.
  Confirm retries apply to safe reads only, never to order POSTs.
  Open check, not yet proven.
- Persist every transition, tick-log plus one process-level lock
  (L657, failure table L748-760): ALREADY-HANDLED (fix9-l tick-log
  in paper-tick.sh; fix9-m exclusive flock in run_live;
  fix9-n operator-clear gate).
- Conservative 0.06% cost floor, adopt (L175, L1322):
  ALREADY-HANDLED. Matches our modeled floor; doc correctly notes
  demo 0.011-0.02% prints (L84-90) must not replace it, consistent
  with V4 fee-inconsistency warning.
- Do not require a VPS yet, migrate when explicit tail or safety
  gates fail (L1220, L1328-1329): ALREADY-ALIGNED with laptop-first
  plus 14-day soak; section 10 gates (L1165-1172) adoptable as soak
  exit criteria.

## E5 - BLIND-SPOT TEST: three genuine gaps

B1 (first addition): FORCED-CLOSE-MISSED has no procedure. Our plan
logs MISSED bars; the doc failure table says only Suspend to
open-position response Reconcile and flatten policy (L750).
Flatten policy is never defined: market or reduce-only, deadline
after wake, behavior if network still down at wake. No
pre-positioning rule exists either: no entry within N min of a
scheduled suspend or idle timeout, entry only if proven resume
before close minus exit budget. Doc answer is effectively log plus
reconcile plus flatten sometime, which for an open to force-close
contract means the position is already past contract at wake with
open hold time. G3 needs: no-entry guard window before known
suspend risk; wake-with-position drill with a hard flatten deadline
and defined order type; MISSED-FORCE-CLOSE ledger class distinct
from MISSED-ENTRY (it carries PnL plus funding plus violation
duration; L984-986 fields exist but no policy fills them).

B2: operator-clear gate vs open position can deadlock. Doc assumes
the resident process self-recovers (first action is always cancel or
flatten under the emergency policy, L737-746). Our fix9-n refuses new
orders after an API-error halt until a human touches operator-clear,
while a stale position can sit open past its bar with the operator
asleep. Doc never considers a halt-gate that blocks the flattener.
G3 needs: emergency-flatten exemption from the gate (flatten-only
mode without operator clear) or an exchange-side safety order, else
the safety mechanism can guarantee the violation it prevents.

B3: Hyprland lid-close specifics plus external flattener absent. Doc
is generic-systemd (inhibit, WakeSystem) with no lid-switch or
idle-inhibitor wiring, no caffeine-state logging, and assumes the
laptop itself recovers. Given 08-12 (process alive, 7h silence) and
lid-close equals suspend, G3 needs: lid and idle inhibitor state in
the bar log, plus an off-laptop watchdog able to page, or better a
second host able to flatten, since a suspended laptop cannot
supervise itself. Doc's internal plus external watchdog (L730-734)
names systemd as external supervisor, which sleeps with the laptop.

## E6 - CONTRADICTIONS with established facts

VPS: none. Doc explicitly rejects immediate migration: Immediate VPS
requirement REJECT 85%, seconds of local and policy delay dominate
(L1328); a VPS is justified when measured host and network failures
consume material edge, not because serious bots use VPS
(L1159-1160). Aligned with laptop-first and 14-day soak.

Binance and demo behavior: one real contradiction (E4 row 4):
doc query by original client ID (L525), query-order should use the
persisted order or client ID (L845), vs venue contract V1+V2 (cid
rewritten, userTrades cio None string so cid paths blind).
Secondary: doc passive-limit fill-selection analysis (L601, section
4.5) assumes real queue semantics; V4 proves demo GTX accepted and
filled instantly so every order is effectively a marketable taker.
Demo shadow cannot measure passive fill selection, so doc Phase-B
Demo plan (L1087-1095) is weaker than stated on this venue. Doc own
section 12.2 Demo alone is insufficient 95% (L1298) partly covers this.

## FINAL

Verdict: PASS+NOTE. Arithmetic is flawless, our numbers are
genuinely engaged, the UNKNOWN refusals (kline-flush, fapi p95,
CGNAT tax, close predation) are honest, and the staged reduce-only
close plus resident-process plus ledger prescriptions are the right
build list. NOTE means not directly executable against demo-fapi
(cid-query WRONG, demo cannot measure passive fills) and missing
the three blind spots above. G3 must apply the venue-contract
deltas and add B1 to B3.

TOP 5 for the G3 live-lane brief (verbatim quotes with L refs):
1. Limit-Only Cannot Guarantee Never Across Bars (L19): a
   deterministic no-carry rule therefore requires a reconciliation
   state machine and a final reduce-only marketable or market
   action before the boundary, not merely a passive limit at T-30.
2. It is an approximately 13-minute-45-second actual
   holding-window system, not a full 15-minute system (L1334),
   with expected absolute endpoint mismatch around 10-12 bps
   combined, larger than the 2-5 bp net target (L1334).
3. Naked retry after timeout REJECT 99%: Binance explicitly warns
   execution status may be unknown, ref 61 (L1321).
4. Replace cron-spawned jobs with one resident, warm,
   systemd-supervised state machine that precomputes before the
   boundary and submits immediately after observed prior-bar
   finality (L1193).
5. Do not require a VPS yet for research. Require one when
   measured tails or safety violations cross explicit gates
   (L1220); gates at L1165-1172, notably missed entry or
   force-exit deadline rate above 0.1% over at least 2,000
   observed boundaries.

Blind-spot list for G3: B1 forced-close-missed procedure plus
pre-positioning rule (build first); B2 flatten-exempt from
operator-clear or exchange-side safety; B3 lid and idle inhibitor
logging plus off-laptop watchdog or flattener.
