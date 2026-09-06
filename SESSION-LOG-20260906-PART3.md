# SESSION-LOG-20260906-PART3.md: recheck, F21 fix, r3f/r3g audits, plan v3

> Continues SESSION-LOG-20260905-PART2.md. Covers 09-06 08:00 to
> ~16:00 IST: the deep recheck, the key-store diagnosis, B1 (F21
> fix) + B2/B3 (r3f, r3g audits) + B4 (plan v3) + B5 (this log).

## 1. The recheck (user: "marked done but actually incomplete")

Found + fixed, all with disk evidence in the 08:43 report:
- F21 REAL: fill-log double-booked the repair SELL (10 rows =
  11,200 vs venue 5,600; TTL-archive path 753-800 had zero
  dedup vs the trade-scan camera rows). Row-10 proof:
  commission-sum equality to 8dp. Money/position/income all
  correct; ledger consumers poisoned.
- plan was behind by exactly 2 folds (r3d, r3e unfolded then).
- suite baseline 143/21 was stale: halt consumed -> 163/1
  (FIX3-C known-red) is the truth, verified twice A/B.
- my "9 rows decimal-exact" claim was point-in-time-true (07:40
  UTC) and stale by 08:11 UTC: lesson timestamped in
  ADDENDUM-F21-LEDGER.md.
- 5 of 7 r3 audits were actually done (r3a-d + r3e rebuilt from
  the proc log after deleting an unverified draft: that
  fabrication-avoidance sequence is itself logged in the r3e
  audit header note).

## 2. The key-store split (why muse died mid-B1 and I said "billing")

opencode CLI reads its OWN baked key in ~/.config/opencode/
opencode.json; it does NOT read ~/.hermes/.env. User updated
hermes .env (new key, hash c253db21); CLI still had the dead
ea0dd0ba one; opencode reported "Insufficient balance" (that
error string also covers bad keys on this route, so my first
diagnosis was wrong twice: billing -> then the store split).
Fix: swapped opencode-go's key in opencode.json from .env
(backup opencode.json.bak-20260906, chmod 600, values never
printed). muse-ok confirmed via CLI round-trip. My direct
urllib 403/1010 was cloudflare on my sandbox, not the key.
PITFALL SAVED: the two stores drift on every key rotation; any
future "muse dead + hermes fine" = check opencode.json first.

## 3. B1 F21 FIX (muse built, commander gated): commit 826ba28

Mechanism (FIX21-SPEC.md 307f127): TTL-archive aggregate booking
needed residual logic vs already-booked fills. Muse TDD'd it:
- Phase E RED first: E-full (5600/5600 pre-booked -> 0 new rows)
  and E-partial60 (3360 pre-booked -> exactly 2240 residual)
  both FAILING on pre-fix code, GREEN after; 9-fail RED on the
  new unit file vs pre-fix via stash.
- Fix scope: process_ttl_orders only. Sum booked (cid OR
  order_id match) from read_fill_log; residual<=0 skip (+fills
  credited); 0<residual<total: one row at vwap pro-rata
  commission; dust<step: skip+log; full-unknown byte-identical.
  Both camera prints path-tagged [ttl-archive]/[trade-scan] +
  trade ids.
- Gates (all my own runs): Phase E green; all 5 harness modes
  green; unit tests 17/17 x2; connector 163/1 x2; engine ALL
  PASS; dry tick rc 0; soak SOAK OK zero new POSTs; em-dash 0.
- Ledger addendum 8e97f3a: row 10 kept as evidence with the
  consumer exclusion rule (ts=1788595815098) + the
  timestamp-guard lesson.

## 4. B2 r3f audit (fee floor): PASS+NOTE. 8dcab7e + title sweep a36a7d4

THE biggest number change of the wave, adopted into plan v3:
our 0.06% "cost floor" mislabeled VIP0 MAKER (0.02%) as TAKER.
Real taker-leg round trip at $100 retail tier: 0.12% (0.11%
iff BNB verified per-fill). Live curls confirmed HL 0.045/
0.015 + 4% first-$25M referral, Bybit 0.055/0.020 (CRV live
$12M), OKX CRV live, dYdX CRV ACTIVE-but-sparse. Binance
0.02/0.05 confirmed-by-prior-fetch (JS-gated today). Venue
verdict: stay Binance, HL-shadow behind 4 preflights, the
$0.35/day saving never justifies a port, MEXC never covered
(no verdict). Auditor also caught the 96-bars-vs-48-round-trips
denominator ambiguity + fenced the 54.55% fill-share number.

## 5. B3 r3g audit (ML classifier): REFIRE-NEEDED on cost premise. 4471cfa

Doc built entirely on the superseded 6bp floor: at 12bp its
required gross flips 8-11bp -> 14-17bp, break-even hit-rates
+5pp across the board, and its E55@0.849% turns NEGATIVE
(+0.0249% -> -0.0351%). Oracle re-pinned 0.345 -> 0.4205.
BUT its protocol sections are the strongest of the wave and
adopted (section 10d): logistic one-lag baseline mandatory +
one shallow GBDT meta-label only, fold geometry 184d+11x[1d
gap+15d]+40d untouched holdout, triple-barrier net-of-cost
labels w/ first-touch +12s, FLAT scored (pW-(1-p)L-C>0),
paired-delta promotion H0:mean<=0 >=0.02%/bar, 4 CUSUMs,
feature discipline (conditioners primary, OI/funding/BTC-lags
ablation-only), [30] Jaquart paywalled-UNVERIFIED do-not-cite,
every-tweak-is-a-trial. Disposition: NO new parallel run (the
audit itself re-derived all 12bp values); the 6bp tables are
simply ineligible.

## 6. B4 plan v3: 8c9e770

Header v3 + section 0 cost re-pin + line-219 cost-cube conflict
fixed + new section 10 (10a fetcher acceptance 9 items, 10b
sleep-safety incl the FLATTEN EXEMPTION that kills the r3e-B2
halt-deadlock, 10c execution policy, 10d ML protocol). Plan is
now the single source: no audit verdict lives only in an audit
file anymore.

## 7. State at log time (09-06 ~16:45 IST)

Loop LIVE flat 5037.68, book net 0, zero POSTs since repair,
soak OK. Commits this session-part: 307f127 spec, 826ba28 fix,
8e97f3a ledger, 8dcab7e + a36a7d4 r3f, 4471cfa r3g, 8c9e770 v3.
Backlog: B5 this log (done on write), B6 G1 sim brief (muse,
next on GO), then G2, USER LETTER, G3, G4. PR7 held (user).
OFI cron red (side lane). E-track separate GO.

## 8. What the next window must do

1. Read GREENS-15M-PLAN.md (v3, section 10 = new requirements).
2. If G1 not yet fired: brief muse per plan section 3 + 10d
   (families P5-primary, cost cube 4/6/8/10/12, dual books,
   tie-break invariance test, Phase E-style replay harness
   pattern for the sim itself). Gate with the usual 5.
3. If G1 landed: G2 walk-forward + greens-trials.jsonl from
   birth; GREENS-FINDINGS.md or honest zero; then the user
   family letter.
4. Re-verify all claims here against disk before acting
   (git log, research/wave-r3/, soak-watch) - the source-first
   rule that saved F21 twice this week.
