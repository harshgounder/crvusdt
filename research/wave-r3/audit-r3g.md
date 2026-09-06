# AUDIT r3g-ml-bar-classifier (muse, 2026-09-06): REFIRE-NEEDED (narrow: 6bp economics superseded; protocol sections STRONGEST of wave)

> Full read: 1,241 lines / 94.8K of r3g-ml-bar-classifier.content.md.
> Every number recomputed in-sandbox (inline python). Disposition
> below replaces the raw refire flag: the audit itself re-derived
> all 12bp values, so no new parallel run is needed; the 6bp
> tables are simply NOT eligible for plan v3.

## Verdict: REFIRE-NEEDED on the doc's cost premise; ADOPTABLE as:
protocol/leakage/label/CUSUM + fold geometry + minimum-model design
(verified clean) + the AUDIT's 12bp recomputed economics (below).
Pre-reject: production ML now; any 6bp-calibrated threshold table.

## G1 our-constraints: size HONEST, cost STALE
- Size honesty PASS: "38,400 nominal rows is adequate for low-depth
  trees but small for deep sequence models after dependence and
  folds are considered" (L719); "REJECT deep sequence and
  foundation models until..." (L744). Per-fold math verified:
  96x400=38,400; fold-1 train 184d=17,664; fold-11 33,024;
  test/fold 1,440 (20% play = 288 trades; 5% = 72, "too few for
  stable tail estimates" L784). 10/11 prob 0.58594% exact;
  t>2.228 -> mean/sd>0.67177 exact.
- Cost premise FAIL (the refire reason): doc built entirely on
  "the supplied 6 bp cost floor" (L29/L84/L346) = the PRE-r3f
  number. At the corrected 0.12% taker-leg floor (audit-r3f),
  recomputed HERE: required gross for 2-5bp net = 14-17bp (doc's
  8-11bp is dead); break-even hit rates m=30bp: 60%->70%,
  m=60bp: 55%->60%, m=85bp: 53.53%->57.07%; E55 at range bar
  0.849% flips +0.0249% -> -0.0351%. Labels: green = net-after-
  cost ONLY (doc stated the rule right, L592, parameterized it
  wrong).
- Oracle stale: doc 0.345% -> re-base 0.4205% geometric: targets
  0.02-0.05% = 4.76-11.89% of ceiling; 2%-capture hurdle
  ~0.0084%/bar.
- Overlap handling PASS (non-overlapping labels by design; purge
  last training event + 1-day/96-bar gap, L332-334).

## G2 citations: PASS+NOTE
15 sampled, no fakes. Fetched: [22] triple-barrier/meta-labeling
CONFIRMED at source (mlfinpy docs); [21] 183-pair AUC 0.531 /
1.3bp gross vs 5bp cost CONFIRMED at arXiv (Aug-2026 preprint:
supplied prior, not replicated). [30] Jaquart GBDT/GRU/LSTM
53.7%/53.6%/53.2% NEGATIVE-AT-30bp claim: UNVERIFIED, paywalled,
HTTP 400 on fetch: internally consistent but DO NOT cite in G1/G2
without independent pull. Binance endpoint claims (OI 1-month,
aggTrades 1h, kline 1500) correct in character.

## G3 protocol: STRONGEST of wave (adopt nearly as-is)
Leakage: decision-time vs official-open separation (+12s fill,
L309/L616), availability-timestamp truncated reconstruction
(L313), centered-preprocessing ban, honest rejection of borrowed
"5-15 points" constants (L17/L1173). Multiple testing: every
threshold/family/geometry = a trial (L21), DSR L883, PBO
C(16,8)=12,870 L877, ledger+monthly cadence L899-917: matches our
8-centers budget and 14,408 lesson. FLAT as decision variable:
score=pW-(1-p)L-C else abstain (L530), play-rate dials: r3c
pi>=0.10 floor satisfied in effect (72-trade warning). Regime:
four CUSUMs (hit/calendar/play/payoff L931-936), Bernoulli LLR,
action ladder; honest "weeks to distinguish drift at 10% play".

## G5 when-NOT: honest, 3 mismatches vs our verdicts
Kill table (L1162-1178): production ML now REJECT 87%, deep models
REJECT 95%, raw-direction label REJECT 99%, "55% is enough"
REJECT 99%, "beat all rules in 6 months" UNKNOWN. Mismatches
(folded into plan v3): taker-share/signed-vol must be demoted to
veto-only per our OFI-dead null; oscillator-standalone and
candlestick-as-signal verdicts never engaged; BTC-lags stay
ablation-only against r3b conditioner set.

## G6 minimum that survives a laptop (quote-lock)
"one shallow GBDT plus regularized logistic regression as the
mandatory baseline" (L13); depth 2-4, locked tiny grid, 30-60
timestamped features (L654/L726); first-touch labels with
forced-close payoff + costs (L594); rules+sweep NOW, GBDT meta-
label in shadow, promote only on 10/11 + t>2.228 + plateau 20% +
PBO<=5% + DSR + cost-stress + untouched 40d holdout (L823/L1182);
Delta_b paired test H0: mean<=0, require >=0.02%/incremental bar
(L815/L1112-1116). Deep/transformer/foundation: rejected at this
N. Research-max items all shadow-only.

## TOP 5 pins into plan v3 (G1/G2 sections)
1. ALL cost math at 12bp taker-leg floor + sensitivity cube
   4/6/8/10/12bp; green label = net-after-cost only.
2. Oracle re-pinned 0.4205% geometric; 2%-capture ~0.0084%/bar.
3. Model lock: logistic one-lag reversal baseline + ONE shallow
   GBDT meta-label/veto. Standalone-GBDT exploratory. No deep.
4. Fold geometry adopted verbatim (184d + 11x[1d gap + 15d test]
   + 40d untouched holdout; 17,664->33,024 train) w/ pi>=0.10 +
   paired-delta promotion.
5. Feature discipline: r3b conditioner set PRIMARY (lagged 1m vol,
   UTC session, one lagged BTC shock); OI/premium/funding/imbalance
   = veto/interaction ablations only, pre-registered; [30] numbers
   unverified, do not cite.
