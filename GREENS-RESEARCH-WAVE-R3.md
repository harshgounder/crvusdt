# GREENS-RESEARCH-WAVE-R3.md: briefs for the plan-hardening + policy-discovery wave

> STATUS UPDATE 2026-09-05 ~16:50 IST: FIRED + ALL 7 LANDED,
> committed (37cf2a9; fetcher scripts/fetch_wave_r3.py). The
> "401-dead" report below was a WRONG-ENDPOINT probe artifact
> (I tested /apps/search/v1beta; our launcher uses
> https://api.parallel.ai/v1/tasks/runs with x-api-key): 5/5
> newest keys alive on the correct endpoint. RETRACTED on record.
> Audits: r3a PASS+NOTE, r3b PASS+NOTE (audit-r3a.md /
> audit-r3b.md; verdicts folded into plan v2.1; r3b audit also
> caught the 144-vs-96 oracle erratum in MY injected numbers);
> r3c in flight, r3d-r3g queued one-at-a-time. Original text:
> scripts/launch_wave.py pattern from /tmp/launch_crv_wave_r{1,2}.py
> (copy into repo when firing; probe-lite gate + newest-first
> rotation + session tags).
> Minimum length 12,000 words each, 40+ citations, results saved
> verbatim to research/wave-r3/<name>.content.md.

## Run r3a: intrabar-exit policies under realistic fills
GOAL: for a strategy that MUST be flat by bar close (15m), what is
the optimal intra-bar exit policy: fixed TP fraction of ATR,
trailing, time-decayed TP, VWAP-cross, order-flow-implied, or none
(force close)? Demand: empirical results (crypto perp AND equity
intraday literature: ORB, MOC imbalance, day-of-week intrabar
seasonality), fill-realism discussion (maker vs taker at TP:
limit-at-TP adverse-selection, queue priority, what happens to
green-rate when TP is a resting maker order that misses), and
closed-form bounds where possible. We already know: oracle
15m = 0.345%/bar; fee floor 0.06%/bar.
ALSO: the TP-hit-path problem: reconstructing whether a TP level
was touched using 1m sub-bars (our design) vs what residual
within-minute ambiguity costs at 0.02-0.05% targets (how often is
the decision actually unknowable even with 1m?).

## Run r3b: 15m-horizon predictive signals, cross-venue evidence
GOAL: exhaustive census of every published/replicated signal with
holding horizons of 5-30 minutes on crypto perps or liquid
equities: momentum/ reversal splits by horizon, funding/OI
interactions, cross-lead (BTC->alts at intrabar lag: our
crv-structural drill said migration experiments BTC-first; demand
the actual half-life of lead), order-flow imbalance (we measured
OFI-forecast R2 ~0 at 15m on CRV: ask whether ANY venue finds
non-contemporaneous OFI predictive power at 15m+ and what tape
quality they used), time-of-day/session effects, liquidation-feed
signals, maker-taker regime effects. For each: reported effect
size AT OUR COST FLOOR (net of 6-10bps RT), replication status,
regime stability. We are hunting the honest set: policies that
beat 0.06% RT at 15m horizons in at least one credible venue.

## Run r3c: the all-green-grid idea as an optimization problem
GOAL: treat 'maximize per-bar green rate subject to cost floor'
as what it formally is: a classification problem with asymmetric
payoffs (TP-hit distribution vs bar-close distribution). Demand:
the literature on win-rate-maximizing trade selection (limit-order
fill-probability models, 'picking off' adverse selection where
HIGH green-rate trades are exactly the ones the market gives you
because they're about to reverse: the TOXICITY FLOOR on
maker-fill green-rate selection), overfitting bounds for
per-bar decision policies (effective sample size: 38,400 bars =
how many parameter combinations before walk-forward certification
is impossible at 10/11 folds + t>2.228; combinatorial search-debt
math: our trial-ledger DSR route), and regime-shift early-warning
metrics that tell us WHEN a certified policy should be retired
(CUSUM on green-rate, rolling PBO). Also: is there any published
crypto system reporting a per-bar green grid (any bar size, any
asset), and what were its real economics (spot vs perp, maker vs
taker, pre/post 2024 fee changes)? Skepticism REQUIRED: name the
failure modes of green-rate maximization (fat left tail per bar:
99 green + 1 minus-2% = positive anyway but the grid died; report
the variance of the green-rate metric itself: at 64% winnable
bars, what IS the maximum theoretically achievable green-rate
even with a perfect winnable-bar classifier? 64%! demand the
exact decomposition: green-rate = play-rate x hit-rate; a 100%
green-rate means playing only sure bars = play-rate collapse =
PnL collapse. tie this to our play-rate honesty dial).

## Run r3d (cheap, optional): 15m data quality + openTime anchoring
LESSON-CHECK brief: verify publicly documented Binance fapi kline
semantics: openTime vs closeTime conventions per interval, known
off-by-one reports, resample gotchas, rate-limit reality at 1m
scale for historical bulk pulls, and the documented 400d history
window for CRVUSDT specifically (when was it listed on futures:
is 400d even available? if not, what is, and does the walk-forward
fold plan survive?). Output: a short DATA-CONTRACT page we can
pin greens-fetch.py against.

## After the wave lands (commander-side, not in the briefs)
- r3a -> decide exit policy grid for G1/G2 (fixed vs trailing).
- r3b -> add/remove policy families P1-P8 list.
- r3c -> the play-rate/honesty math in G2 promotion criteria +
  toxicity note in the plan; possibly a pre-registration template.
- r3d -> greens-fetch gate adjustments before the FULL 400d pull.
