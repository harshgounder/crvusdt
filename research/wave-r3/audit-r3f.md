# AUDIT r3f-real-fee-floor (muse, 2026-09-06): PASS+NOTE — adopt the 0.12% correction, do not port on fees

> Full read: 962 lines of r3f-real-fee-floor.content.md. Every
> arithmetic block recomputed in scripts/replay-sandbox (stdout
> only). Live curls 09-06: Hyperliquid docs, Bybit fee page +
> api.bybit.com ticker, OKX instrument/ticker, dYdX indexer.
> Binance official pages JS-gated via curl (handled: cross-
> confirmed against the r3b audit's source-fetch).

## Verdict: PASS+NOTE (no refire: fixes are one-line plan pins)

THE CENTRAL CORRECTION (load-bearing, adopted): our plan's cost
floor "2 x (0.02% taker + 0.01% slip) = 0.06%" MISLABELS the VIP0
MAKER rate as taker. Binance VIP0 real: 0.02% maker / 0.05% taker
(L147). A taker-in taker-out bar costs 0.05+0.01+0.05+0.01 = 0.12%
round trip (L199, L832), NOT 0.06%. 0.06% survives only as the
labeled MAKER-MAKER scenario (L852-856), and maker fills carry the
adverse-selection tax r3a/r3f both quantify, so the scenario cube
must not drift into "floor" language.

## Checklist results
- F1 our-numbers: PASS. $100 tier engaged explicitly (L74-L139),
  fee-token/staking conditions made explicit not smuggled (BNB
  "verified only when real fills reconcile to 0.018/0.045" L149;
  staking token-risk exclusion L338/L403; no stacking without
  proof L338). Denominator catch: "0.06% x 96 = 5.76%" mixes
  per-bar notional vs daily turnover (L7); pin played_bars vs
  fills in v3.
- F2 citations: PASS+NOTE. 15 sampled zero fabrications.
  LIVE-CONFIRMED today: HL 0.045/0.015 tier-0 + staking tiers +
  4% first-$25M referral; Bybit 0.055/0.020 + CRV market live
  and liquid (~$12M turnover); OKX CRV-SWAP live tick 0.0001;
  dYdX CRV-USD ACTIVE but SPARSE (vol ~$8.8K/day, 110 trades:
  same conclusion as doc's snapshot, strengthened). Binance
  0.02/0.05 = CONFIRMED-BY-PRIOR-FETCH (JS-gated today).
  NOTE: MEXC never covered despite brief: plan cannot cite r3f
  for MEXC.
- F3 arithmetic: PASS zero errors. All round-trip states, daily
  bills, break-even grid, discounts, spread 2.835bp/tick, fill
  ratio 54.55% recomputed exact.
- F4 actionability: PASS. Ranking = HL-shadow > Binance-baseline
  > OKX-unknown > Bybit-reject-fee > dYdX-reject-sparse, always
  executability-conditioned. Ours: demo reachable but cannot
  certify maker (V4), mainnet needs KYC, HL needs-new-integration
  + CRV-depth preflight; connector is fapi-hardwired (5 endpoint
  sites), every port = new auth + V-series re-derivation (doc
  prices it honestly: "port needs its own recorder", "do not
  reuse Binance fills").
- F5 maker question: 9/10. Adverse selection as mechanism with
  evidence (L252 + [16] + LMAX + sim-exclusion overstated-
  performance [13]), measurable definition (full ledger fields
  L700-711, three denominators L720-722, "unfilled vs filled
  counterfactual = adverse selection directly visible" L735),
  promotion requires INTENT-to-trade basis not filled-only
  (L754). Dual-book discipline honored (CRV fill fraction
  UNKNOWN until measured L11/L284). 54.55% fenced, carry the
  fence with the number.
- F6 contradictions: one NOTE: doc reasons from our stale 0.345
  oracle (L19 etc): re-pinned to 0.5167/0.4205 per r3b erratum;
  effect: "2.90-7.25x" tension overstates, true 2.4-6.0x,
  conclusion (do not use 64.4% as evidence) stands. No conflict
  with V4 or r3b 6bp kill (doc promotes at 11-12bp = STRICTER).

## TOP 5 pins for plan v3
1. TAKER-LEG FLOOR = 0.12% round trip per completed played bar
   (0.11% iff BNB operationally verified per-fill). 0.06% kept
   ONLY as labeled maker-maker scenario.
2. Promotion gate: must pass at 0.12% cost, gates 10/11 +
   t>2.228 + plateau 20% + PBO<=5%, after replaying actual
   maker/taker classification, rejects, partials, force-close
   costs.
3. GTX: experiments yes, guaranteed-completion NO. Deadline
   close = taker by default unless resting TP already filled.
   Model mixed 8.3-9bp, promote at 11-12bp.
4. Venue: stay Binance (demo->mainnet path). HL shadow ONLY if
   CRV perp depth verified + wallet/region + native recorder +
   ALO intent-trial at 10.64bp taker / 4.88-7.76bp maker
   scenarios. The ~$0.35/day taker saving NEVER justifies a
   port. No coin-swap-and-call-it-a-port.
5. Denominator pin: played_bar = one round trip (96/day); if a
   fill count is ever quoted per-side, halve the daily cost
   claims accordingly.

## Consequence the user must hear (biggest single number change)
Honest net band was 0.02-0.05% PER BAR above a 0.06% floor = 0.08-
0.11% gross capture needed. At the corrected 0.12% taker floor:
0.14-0.17% gross per bar = 33-40% of the 0.42% geometric oracle
ceiling (was ~5-12%). Either maker-heavy execution (with its
adverse-selection tax measured honestly) or lower play-rate
selectivity carries a far bigger share of the load than the v2
plan assumed. This re-pins G1's cost lock from 6/8/10 bps to
6/12 bps scenarios at minimum.
