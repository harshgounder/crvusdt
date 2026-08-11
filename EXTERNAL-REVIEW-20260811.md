# EXTERNAL-REVIEW-20260811.md — independent critique of STRATEGY-SPEC v1.1

> Source: external reviewer (user's verification pass), received 2026-08-11.
> Status: SAVED FOR LATER ANALYSIS — not yet actioned. This is the review of
> the strategy as it stood at v1.1 (post-audit-fix, +168.55% walk-forward).
> The reviewer's headline: "the +165.45% is very likely overstated by 40–70%
> once you price in costs you already flagged but didn't model."

## TL;DR (reviewer's own summary)

1. The headline is likely overstated 40–70% once real costs are modeled.
2. The "REAL" pattern finding doesn't survive basic multiple-testing correction.
3. The entire 400-day window looks like ONE brutal downtrend, not balanced chop.
4. Zero stop-loss on a mean-reversion setup where our own ablations prove the
   edge specifically needs the trades that would blow through a stop.

---

## 1. NO STOP-LOSS = THE ACTUAL TAIL RISK

- "Stop: none in the base version" — deliberate, stated twice.
- Our own ablations prove the best trades ARE the ones a risk manager would
  filter: trend filter (blocks counter-trend) = -73% "DISASTER"; ATR gate
  (blocks high-vol) = -12%. Together: the edge NEEDS high-vol, counter-trend
  entries — exactly where WR(14) can pin at -95 for 15+ bars while price keeps
  falling (oscillator has no obligation to cross back to -50 on any timeline).
- "Worst fold -27.7%" is a 30-day aggregate — doesn't show the single worst
  OPEN trade or intra-fold drawdown depth. That's the number needed before
  sizing real money.
- Zero mention of margin/liquidation mechanics. "1x notional" is honest for the
  backtest, but t31-rule sizing implies leverage is coming — need to know how
  close a -27.7%-type move gets to liquidation.

## 2. VALIDATION PROCESS HAS A P-HACKING LOOPHOLE

- Pattern mining: 54 patterns, one clears p=0.022 → called "REAL". At α=0.05
  across 54 tests, ~2.7 false positives expected from noise alone. Bonferroni
  bar = p < 0.00093 — our result misses it by 24x. Evidence is consistent with
  "this is what noise looks like," not "this is real."
- Gate-combo sweep: 144 combos, only one surfaced (funding gate +75.86% →
  +80.50%). Was it the literal best of 144? If so, selection bias the
  walk-forward never re-tests (it only re-validates the WR-period × funding-
  threshold grid WITHIN the funding-gate family, never whether that family was
  right to pick).
- Fold count small + not independent: Wilson 95% CI on 9/11 = [52.3%, 94.9%].
  11 folds share one continuous 400-day series with overlapping 60-day train
  windows — weaker than "11 independent experiments."
- Unstated selection metric: what did each fold's grid search optimize — net
  return, Sharpe? Raw net return rewards a couple of lucky outsized trades in
  a short training window.

## 3. P&L DOESN'T INCLUDE COSTS WE FLAGGED AS REAL

- Caveat #4 says slippage/spread ~3.8bps — but +165.45% / +0.134%-per-trade
  are fees-only, nothing subtracted for slippage.

| Scenario | Per-trade edge | Compounded / 730 trades | vs reported |
|---|---|---|---|
| As reported (fees only) | +0.134% | +165.8% | — |
| 3.8bps per side (7.6bps RT) | +0.058% | +52.7% | −68% |
| 3.8bps already round-trip | +0.096% | +101.5% | −39% |

- Either reading costs a third to two-thirds of the headline. Doc doesn't
  clarify which meaning 3.8bps has — 2x swing in the correction.
- Stack with caveat #1's sizing discount (10% → ~16.5%): realistic cost +
  realistic sizing ≈ low-double-digits over 330 days, not 165%.
- Slippage gets WORSE on the high-vol bars this strategy targets (thin book
  when WR hits -85 and everyone exits together).
- Funding carry ≠ funding filter: gate vetoes entries, but does the backtest
  book actual funding paid/received while a position sits across an 8h
  settlement? Only one of the two mechanics is described.
- Fee tier: 0.05%/side assumes standard taker, no VIP/BNB discount — verify
  against the live account.

## 4. SINGLE-REGIME BACKTEST WEARING A "BOTH-SIDES" COSTUME

- Reviewer's external price check (prediction-aggregator sources, NOT our
  klines — verify against our CSV): CRV ~$0.94–1.15 summer 2025 → ~$0.37 Dec
  2025 → ~$0.18 early 2026 → ~$0.25 June 2026. That's a ~75–80% grinding
  decline across almost the entire 400-day window — NOT chop.
- A both-sides strategy tested entirely inside one downtrend = tested in the
  one regime that's great for short-biased mean reversion and rough for
  long-biased.
- Missing: long vs short split (90d table shows long-only +21.53% vs
  both-sides +75.86% — shorts clearly doing the lifting; walk-forward never
  breaks this down). Bet: short side has meaningfully higher per-trade edge →
  "both-sides" is really "short-biased mean reversion that also takes some
  longs" — different risk profile once CRV stops trending down.
- No benchmark: correlation between our equity curve and just being short CRV
  outright — if high, a chunk of "the edge" is beta, not the oscillator.
- Zero cross-asset test (self-flagged): freeze WR(14) + funding 0.02% +
  -80/-20/-50 thresholds, no re-optimization, run on 5-8 similar-cap alt
  perps. Stronger generalization test than time-based walk-forward on one
  asset.
- Explains trend-filter/ATR-gate results: if mostly short-fading a downtrend,
  any filter blocking counter-trend/high-vol entries disproportionately blocks
  the best trades (shorts). Re-run those two ablations SPLIT BY SIDE before
  concluding trend/ATR filters are universally bad.

## 5. SMALLER IMPLEMENTATION GAPS

- Bar-close vs intrabar exit: is "WR crosses back above -50" checked only at
  candle close (up to 1h delay) or intrabar? If live checks more frequently
  than the backtest, they diverge.
- UTC vs IST: funding settles at fixed UTC times. If any pipeline part touches
  local time, "funding in the prior 8h" can silently shift by hours. Needs an
  explicit test, not an assumption.
- No kill-switch: nothing about pausing after N consecutive losses or a
  drawdown threshold.
- No live re-optimization protocol: WR(14)/0.02% frozen forever or re-swept?
  Frozen = exposed to regime shift with no adaptation; re-swept = needs a
  stated cadence.
- Data-gap handling: no mention of missing bars / API hiccups in backtester
  or recorder.

## 6. "VALIDATED" IS DOING MORE WORK THAN THE EVIDENCE SUPPORTS

- Suggested relabel: "PROMISING, pending cost-adjusted re-test + cross-asset
  validation" — the label affects conviction when sizing real capital.

## REVIEWER'S PRIORITY RANKING (fix before ANY real money)

1. Add a bound on the trade — hard price stop, time-stop, or both. The single
   change that turns "edge with a fat left tail" into "edge with a controlled
   one."
2. Re-run P&L with realistic slippage (actual paper-trade fills, not a flat bps
   guess) and proper funding carry, not just the entry filter.
3. Split every result by long vs short; check performance on any non-downtrend
   stretch in the 400 days.
4. Don't act on the anti-market pattern yet — not statistically there until
   corrected or replicated on fresh data.
5. Paper-trade the stop-adjusted, cost-adjusted version on testnet — not the
   headline version.

---

## OUR RESPONSE STATUS (to be filled when actioned)

- [ ] Verify CRV price path claim against our own klines (2-line pandas check)
- [ ] Long/short split of walk-forward results
- [ ] Slippage sensitivity: re-run with 3.8bps per side and round-trip
- [ ] Funding carry booking in backtest
- [ ] Stop-loss variants: hard stop / time stop / ATR stop — re-walk-forward
- [ ] Bonferroni-corrected pattern table
- [ ] Gate-family selection bias: re-test funding-gate family vs others
- [ ] Cross-asset frozen-param test (5-8 alt perps)
- [ ] Benchmark: equity curve vs short-CRV outright
- [ ] Kill-switch + re-optimization cadence + UTC audit + data-gap handling
