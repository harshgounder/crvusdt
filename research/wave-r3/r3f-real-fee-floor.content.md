# The Real Fee Floor for a 15-Minute Perp Scalper

## Executive Summary

- **Baseline Correction**: Binance's current regular-user USDT-M schedule is **0.0200% maker and 0.0500% taker per fill**, or **0.0180% maker and 0.0450% taker** when the documented 10% BNB fee discount applies [3][5]. Therefore, your equation `2 x (0.02% taker + 0.01% slip) = 0.06%` mislabels the 0.02% component: it is the VIP0 **maker** rate, not the taker rate. A strict enter-now, force-exit-now lane is **0.12% round trip without BNB** or **0.11% with BNB**, including your 0.01% slippage allowance on each leg -> adopt 0.12% as the production-safe Binance baseline, retain 0.06% only as a maker-maker scenario.

- **Churn Arithmetic**: At **$100 per played bar and 96 completed bars per day**, one-sided decision notional is **$9,600**, fee-bearing two-leg turnover is approximately **$19,200**, and your 0.06% round-trip assumption costs **$5.76 per day**. That is **0.1152% of a $5,000 bankroll per day**, not 5.76% of the bankroll. The expression `0.06% x 96 = 5.76%` is 5.76% of one bar's $100 notional, while the cost remains 0.06% of $9,600 one-sided daily notional and 0.03% of $19,200 two-leg turnover -> report all three denominators so the fee burden is not accidentally overstated or understated.

- **Maker Qualification**: Real Binance Post Only orders are rejected when they cannot execute as maker, and Binance says the rejected order is not recorded in order history [47]. This is incompatible with treating your DEMO observation, "GTX fills at touch," as proof of production semantics. Post Only can guarantee non-taking, but it cannot guarantee execution, bar-open timing, or bar-close flattening -> adopt GTX for controlled passive experiments, reject it as a guaranteed-completion mechanism.

- **Fill Selection**: A one-week live Binance BTC perpetual experiment submitted **232,897 minimum-sized maker orders**, filled **127,051**, and canceled **105,846**, an observed fill share of about **54.55%** in that specific experiment [16]. The same research found fill probabilities ranging from roughly **30% to above 90%** across queue states [16], while adverse price moves mechanically force fills and favorable moves leave orders behind [16]. Your $100 size helps once the order reaches the front; it does not buy queue priority -> keep actual CRV fill fraction and maker markout as UNKNOWN until measured on production.

- **Conditional Exit Reality**: Binance documents trigger logic for `TAKE_PROFIT`, `TAKE_PROFIT_MARKET`, `workingType`, `priceProtect`, and `closePosition`, but does not promise maker treatment for a triggered order [11]. A `TAKE_PROFIT_MARKET` close is completion-oriented and therefore taker-like; a post-only limit can preserve maker status but may cancel or remain unfilled -> a hard "never hold across bars" constraint makes the close leg taker by default unless a resting TP has already filled.

- **Alternative Venue Ranking**: At base retail tiers and with your 0.01% per-leg execution allowance, Hyperliquid with the documented 4% referral discount implies about **0.1064% taker-taker**, **0.0776% maker-taker**, and **0.0488% maker-maker** [6][7]. Bybit implies about **0.13%**, **0.095%**, and **0.06%** using its current 0.055% taker and 0.020% maker rates [4]. dYdX's unstaked tier-one fees imply **0.12%**, **0.08%**, and **0.04%** [14], but its current CRV API snapshot showed only **2,352.938 of 24-hour volume and 113 trades**, making its nominal fee win commercially unconvincing for this lane [41] -> shadow-port to Hyperliquid first if CRV availability and depth are verified, not to dYdX merely because its maker fee is lowest.

- **No Universal 15-Minute Survival Fee**: The literature does not establish a transferable round-trip threshold at which "any" CRV 15-minute open-to-close strategy survives. A recent hourly Binance BTC study found that naive positive-gross strategies collapsed under a 10 bp turnover charge, while a cost-aware filter reduced one strategy from **10,619 trades to 251** and changed annualized return from **-64.00% to +65.40%** [18]. A separate 15-minute RSI example lost **16.88%** despite a **66.30% win rate**, held positions for one to six hours, and did not report transaction costs [34] -> mark the literature answer UNKNOWN and let your own walk-forward net expectancy settle it.

- **Oracle Tension**: Your **0.345% net-per-bar oracle** equals **34.5 bp**. Your "real systems land at 2% of oracle" prior gives `34.5 bp x 0.02 = 0.69 bp = 0.0069%` net per bar. That is below your honest **2 to 5 bp** target by factors of about **2.90 to 7.25**. At a 6 bp cost, the target requires **8 to 11 bp gross**; at the production-safe 12 bp Binance taker-taker cost, it requires **14 to 17 bp gross** -> do not use the 64.4% range-qualified share as evidence that the directional, executable edge exists.

- **Funding Is Conditional Zero**: Binance's default funding times are 00:00, 08:00, and 16:00 UTC; only positions open at the specified time are liable, but Binance also reports a **15-second deviation in actual funding transaction time** and can change intervals [29]. Bybit separately warns that activity within five seconds of funding does not guarantee inclusion or exclusion [27]. Your no-overnight, no-cross-bar design makes expected funding zero only if the ledger proves you were flat before each eligibility point -> adopt zero as a modeled expected charge, but reject "structurally zero regardless of execution races."

- **Promotion Decision**: Preserve your exact promotion gates: **at least 10 of 11 positive walk-forward folds, t > 2.228 with 10 df, plateau within 20%, PBO <= 5%, and a birth-time trial ledger so DSR is computable**. Run these gates after replaying actual maker/taker classifications, rejects, partial fills, and force-close costs. Fee discounts do not excuse a failed statistical gate -> no live promotion until the strategy passes at 0.12% Binance cost and under a measured latency/slippage stress case.

The short answer is intentionally stricter than the premise: **0.06% is not an honest all-taker Binance fee floor.** It is a maker-maker execution case with a 1 bp adverse-execution allowance on each side. For a home-laptop REST system whose contract says "enter at the bar open" and "force-exit at the bar close," the fee model must assume taking on both legs until production fills demonstrate otherwise. The recommended core backtest cost is therefore **0.12% round trip without a verified BNB discount, or 0.11% with BNB enabled and reconciled on every fill**.

## Scope, Units, and the Contract Being Evaluated

This report evaluates the system exactly as supplied, not an abstract high-frequency market maker. The instrument is **CRVUSDT perpetual**, the decision lane is **15 minutes**, and one opportunity means an entry associated with a bar, an intrabar take-profit if reached, and a mandatory close by the bar boundary. No position may survive into the next bar. The current paper size is **$100 notional per played bar** on Binance DEMO Futures. The host is a home CachyOS Linux laptop on a residential CGNAT connection, with REST-only polling, no co-located server, no websocket, and no continuous stream. The current cron cadence is every ten minutes; the planned cadence is quarter-hour alignment with a **+12 second settle delay**.

Those details define the fee question. A strategy that must transact now is economically different from a strategy that may leave a passive order for an hour. A strategy that must be flat by a deadline is different from a market-making paper that can maintain inventory. Binance defines a taker transaction as one that immediately executes, in whole or part, against existing global-book orders, and says market orders are always taker trades [5]. It defines a maker transaction as an order that adds liquidity by resting until another order matches it [5]. The labels arise from the actual fill, not from the strategy author's intention.

Three notional units must remain separate:

1. **Per-bar position notional** is $100 in the base case.
2. **One-sided daily decision notional** is `$100 x 96 = $9,600` if all 96 quarter-hour bars are played.
3. **Fee-bearing fill turnover** is approximately `$100 entry + $100 exit = $200 per bar`, hence `$200 x 96 = $19,200 per day`, ignoring small PnL-driven differences in exit notional.

Binance states the basic relation as `Trading Fee = Position Value x trading fee` [5]. Its own USDS-M example charges a 0.05% taker fee on entry value and a 0.02% maker fee on exit value [5]. Fees therefore scale with filled notional on both legs. They do not scale down merely because leverage reduces posted margin, and they are not measured as a percentage of the bankroll unless we deliberately choose the bankroll as an analytical denominator.

I use "bp" to mean one basis point, or 0.01 percentage point. Thus:

- 0.02% = 2 bp.
- 0.05% = 5 bp.
- 0.06% = 6 bp.
- 0.10% = 10 bp.
- 0.12% = 12 bp.
- Your 0.345% oracle = 34.5 bp.
- Your 0.849% average range = 84.9 bp.

I also distinguish a **posted fee floor** from an **honest execution floor**. Posted fees are deterministic conditional on venue, tier, maker/taker status, and discount. Honest execution cost includes bid-ask crossing, adverse markout, partial fills, rejects, deadline replacement, latency, and any fee-adjacent funding. Your 1 bp per-leg slippage term is a useful first stress allowance, but it cannot be assumed to cover every one of those effects.

**Decision-ready insight:** the object being optimized is not "fee percentage per order." It is net expectancy per **completed, deadline-respecting played bar**, including the cost and selection bias of bars that fail to enter, enter late, partially fill, or need a market close.

## Exact Economics of Your 96-Bar Day

### Reconstructing the 0.06% Model

Your stated model is:

```text
entry commission       = 0.02%
entry slippage          = 0.01%
exit commission        = 0.02%
exit slippage           = 0.01%
round-trip cost         = 0.02% + 0.01% + 0.02% + 0.01%
                        = 0.06%
                        = 6 bp
```

At $100:

```text
cost per played bar     = $100 x 0.0006
                        = $0.06
cost for 96 bars        = $0.06 x 96
                        = $5.76 per day
```

That arithmetic is correct. The classification is not. On the current regular-user Binance table, 0.02% is maker and 0.05% is taker [3][5]. Your equation therefore describes two maker fills plus two 1 bp execution allowances. If both fills take liquidity, the no-BNB calculation is:

```text
entry taker fee         = 0.05%
entry slip              = 0.01%
exit taker fee          = 0.05%
exit slip               = 0.01%
production-safe RT      = 0.12% = 12 bp
```

At $100 and 96 bars, that is `$100 x 0.0012 x 96 = $11.52`, exactly twice your $5.76 assumption. With BNB, it is `2 x (0.045% + 0.01%) = 0.11%`, or `$10.56` per $100-by-96 day.

### The Five Requested Position Sizes

The following table holds your requested **0.06% round-trip assumption** fixed for all five sizes. "Daily one-side" follows your convention of 96 x bar notional. "Two-leg turnover" counts both entry and exit. "5.76% of N" shows the identity `0.06% x 96 = 5.76%` relative to one bar's notional N. "Bankroll drag" divides daily dollars by the requested $5,000 account.

| Notional per bar | Daily one-side notional, 96 x N | Approx. two-leg turnover, 192 x N | Cost per bar at 0.06% | Daily cost, 96 bars | Daily cost / $5,000 | Daily cost / one-side notional | Daily cost / two-leg turnover |
|---:|---:|---:|---:|---:|---:|---:|---:|
| $100 | $9,600 | $19,200 | $0.06 | **$5.76** | **0.1152%** | 0.06% | 0.03% |
| $250 | $24,000 | $48,000 | $0.15 | **$14.40** | **0.2880%** | 0.06% | 0.03% |
| $500 | $48,000 | $96,000 | $0.30 | **$28.80** | **0.5760%** | 0.06% | 0.03% |
| $1,000 | $96,000 | $192,000 | $0.60 | **$57.60** | **1.1520%** | 0.06% | 0.03% |
| $2,000 | $192,000 | $384,000 | $1.20 | **$115.20** | **2.3040%** | 0.06% | 0.03% |

The $500 line requested explicitly is:

```text
$500 x 0.0006            = $0.30 per completed bar
$0.30 x 96               = $28.80 per day
$28.80 / $5,000          = 0.00576
                           = 0.576% of bankroll per day
```

The $100 line is:

```text
0.06% x 96               = 5.76% of one $100 bar notional
$5.76 / $9,600           = 0.06% of daily one-sided notional
$5.76 / $19,200          = 0.03% of entry-plus-exit turnover
$5.76 / $5,000           = 0.1152% of bankroll
```

This denominator correction matters. Saying "5.76% per day" without naming the denominator sounds like a 5.76% daily account loss. It is not. It is the sum of 96 six-basis-point round trips expressed against one unit of bar notional. The actual account drag is 0.1152% per day at $100 and a $5,000 account, before trading PnL.

### Fee Outcome by Execution State

For Binance regular-user rates, the cost of one played bar is state-dependent:

| Actual entry / exit | Commissions, no BNB | Plus 1 bp slip per leg | $100 cost per bar | $100 x 96 daily | $500 x 96 daily |
|---|---:|---:|---:|---:|---:|
| Maker / maker | 4.0 bp | **6.0 bp** | $0.060 | $5.76 | $28.80 |
| Maker / taker | 7.0 bp | **9.0 bp** | $0.090 | $8.64 | $43.20 |
| Taker / taker | 10.0 bp | **12.0 bp** | $0.120 | $11.52 | $57.60 |
| Maker / maker, BNB | 3.6 bp | **5.6 bp** | $0.056 | $5.376 | $26.88 |
| Maker / taker, BNB | 6.3 bp | **8.3 bp** | $0.083 | $7.968 | $39.84 |
| Taker / taker, BNB | 9.0 bp | **11.0 bp** | $0.110 | $10.56 | $52.80 |

The mixed row is especially important. A resting take-profit may be maker while a forced close is taker, or a passive entry may be maker while the deadline close is taker. A single average "fee floor" hides this mixture. The correct backtest should charge the fee that corresponds to each simulated execution state and should charge a taker replacement when a passive order fails but the strategy insists on completion.

The table also shows why size is not the primary issue at $100. Percentage economics do not improve merely because the order is small. Small size may reduce depth impact, but the rate schedule and spread remain. At $2,000 per bar, the same six-basis-point assumption consumes $115.20 daily, or 2.304% of a $5,000 bankroll, even though each individual order might still look small relative to a centralized venue's market.

**Decision-ready insight:** retain the five-size table as a capacity and bankroll-risk dashboard, but drive the model from actual maker/taker state. For production approval, the bar family must survive the taker-taker row, not just the maker-maker row.

## Binance VIP0 in 2025-2026: Posted Fees Versus the Honest Floor

### The Current Regular-User Schedule

The official USDS-M fee page lists a regular user below the volume threshold at **0.0200% maker / 0.0500% taker**, and its BNB-fee column lists **0.0180% / 0.0450%** [3]. Binance's fee FAQ independently states that a regular user's maker rate is 0.02% and taker rate is 0.05% [5]. These are the rates that matter to a new retail $100-per-bar account unless the account page shows a different jurisdictional, VIP, or promotional rate.

The BNB reduction is not automatic merely because the trader owns BNB elsewhere. Binance says users receive a 10% discount on standard USD-M Futures fees when they use BNB to pay fees, and the instructions require moving BNB into the USD-M wallet; insufficient BNB means the fee is taken in the settlement asset without the discount [5]. The production ledger must therefore store both the expected rate and actual commission asset/amount. "BNB enabled" is verified only when real fills reconcile to 0.018% maker or 0.045% taker.

At your $100 scale, the no-BNB commission-only daily bill is:

```text
maker-maker fees         = $100 x 96 x 0.0004 = $3.84
maker-taker fees         = $100 x 96 x 0.0007 = $6.72
taker-taker fees         = $100 x 96 x 0.0010 = $9.60
```

With BNB:

```text
maker-maker fees         = $100 x 96 x 0.00036 = $3.456
maker-taker fees         = $100 x 96 x 0.00063 = $6.048
taker-taker fees         = $100 x 96 x 0.00090 = $8.64
```

Adding your $1.92 daily slippage allowance, which is `$100 x 96 x 0.0002`, yields the earlier $5.76, $8.64, and $11.52 no-BNB totals, or $5.376, $7.968, and $10.56 with BNB.

### Promotions: What Can and Cannot Enter the Floor

The official fee table says fees are subject to change and advance notice [3]. That makes a dated promotion evidence, not a permanent parameter. The relevant Binance new-contract promotion ran from **2025-07-25 through 2026-01-16** [10]. It offered all users zero maker fees during each eligible new contract's first ten days, while taker fees stayed at the standard VIP rate [10]. The enhanced -0.006% maker rate applied to qualified liquidity providers, not an ordinary $100 retail lane [10]. The promotion required separate listing announcements for eligible new contracts [10]. It has expired relative to this report's 2026-09-05 research cutoff and cannot support a CRVUSDT floor.

The current official fee page also mentions a zero-maker and taker-discount promotion for **TradFi Perps** [3]. CRVUSDT is a crypto perpetual, not a TradFi perpetual. Encoding that promotion into CRV would be a category error. I found no verified current CRVUSDT-specific production promotion in the reviewed official material. That is not a claim that Binance can never launch one; it is a rule to model the regular schedule until the logged account rate proves otherwise.

### DEMO Commission Is Not the Production Schedule

Your observed DEMO commissions of **0.011% to 0.02% per side** are valuable test-environment observations. They do not establish a live schedule. Variation can arise from maker/taker classification, testnet configuration, fee simulation, rounding, or implementation behavior. The official production definitions attach maker status to resting liquidity and taker status to immediate matching [5]. Production account-trade responses expose a `maker` boolean and actual commission fields [11]. Those fields, not DEMO labels or order intent, should feed the ledger.

A production reconciliation for every fill should compute:

```text
observed fee rate = abs(commission in quote-equivalent) / filled quote notional
```

Then compare observed fee rate with 0.020%, 0.050%, 0.018%, or 0.045%. If the asset used to pay commission is BNB, convert at the contemporaneous fee debit valuation recorded by the venue rather than using a later market price. If partial fills receive different maker states, preserve them as separate executions.

### The Honest Binance Number

For an unconstrained passive strategy, 0.06% may be a plausible maker-maker execution budget. Your lane is constrained twice: entry is tied to the bar start, and exit is tied to the bar end. At +12 seconds, a post-only entry that waits another 30 seconds is no longer the tested bar-open trade. At the close, a post-only exit that rejects or remains in queue violates "never hold across bars." Completion pressure therefore creates taker exposure on both legs.

The honest production hierarchy is:

1. **0.12% RT**: adopt as default without BNB, representing two 5 bp taker fees plus two 1 bp execution allowances.
2. **0.11% RT**: adopt only after BNB payment is enabled and fill-level reconciliation confirms two 4.5 bp taker fees.
3. **0.09% or 0.083% RT**: use as maker-taker scenario, not as guaranteed cost.
4. **0.06% or 0.056% RT**: use as maker-maker scenario and experimental target, not as the production-safe floor.
5. **Higher stress case**: include at least one spread/latency shock above 0.12%, because 1 bp per leg is an assumption, not a bound.

**Decision-ready insight:** the principal fee error is not a tiny rounding issue. Correcting "0.02% taker" to the actual 0.05% taker rate doubles the no-BNB execution-inclusive baseline from 6 bp to 12 bp.

## Maker Qualification: GTX Prevents Taking, Not Missing the Trade

### Production Post Only Semantics Versus DEMO

Binance's production support material states that Post Only placement can fail when the order cannot be executed as maker. It gives the message, "Due to the order not being executed as a maker, the Post Only order will be rejected," and says the order will not appear in order history [47]. A second official explanation says a Post Only limit is intended not to execute immediately, and a marketable order is automatically canceled at placement [45]. This is the production behavior to model.

For the API, `GTX` is the relevant time-in-force enumeration for a post-only limit [11]. When an existing limit order is modified, Binance says it is reordered in the matching queue [8], and a GTX amendment that would become immediately executable is canceled [8]. Modification therefore does not preserve priority. A strategy that repeatedly chases the touch with amendments is repeatedly donating its queue age.

Your DEMO finding that GTX can fill "at touch" does not necessarily contradict Post Only. "At touch" can mean an order was accepted at the best bid or ask, rested briefly, and was then hit by an incoming taker. That is a maker fill. The contradiction exists only if the DEMO order crossed existing opposite-side liquidity and still received maker classification. The production test must distinguish these cases using exchange timestamps, limit price, contemporaneous best bid/ask, order status, and the trade response's `maker` field.

The practical state machine is:

```text
submit GTX limit
    -> rejected/canceled because marketable: no fill, no maker fee, missed entry
    -> accepted and rests: maker-qualified but still unfilled
    -> partially filled while resting: maker on filled quantity, residual risk remains
    -> fully filled while resting: maker completion
    -> canceled at deadline, replaced by market: mixed maker/taker or all taker
```

Only the fourth path is a clean maker entry. A backtest that converts every submitted GTX order into the fourth path has assumed away the central economic problem.

### Conditional Orders Do Not Manufacture Maker Status

Binance supports `TAKE_PROFIT`, `TAKE_PROFIT_MARKET`, `STOP_MARKET`, `workingType`, `priceProtect`, and `closePosition`. The documentation defines the trigger conditions using contract price or mark price and explains that `closePosition=true` can close the current position for `STOP_MARKET` or `TAKE_PROFIT_MARKET` [11]. It does not say that triggering creates a maker fill.

This yields three exit designs:

1. **Resting reduce-only limit TP**: submitted after entry, placed away from the market, and capable of being maker if another order reaches it. It can fill partially. It may also be selected precisely when the market is about to continue through the price.
2. **Triggered limit TP**: activates only after the trigger. Depending on trigger, limit price, and market movement, it may rest, execute as taker, or fail. A generic conditional label is not a maker guarantee.
3. **Triggered market TP or deadline market close**: prioritizes completion and should be costed as taker. This is the safest way to satisfy no carry across bars, but the most expensive posted-fee path.

Binance caps USD-M conditional orders at ten per symbol and total open orders at 200 per symbol [47]. Those limits are not binding for one CRV lane if stale orders are canceled correctly. The operational danger is state divergence: the laptop thinks the TP exists while the exchange canceled it, partially filled it, or rejected it.

### Queue Priority at $100

A $100 order is small in quantity, but queue priority is not purchased by being small. At a fixed price, a newly accepted order normally joins behind existing displayed quantity. Small size helps after all older quantity has traded or canceled: the remaining $100 can complete quickly once reached. It does not move the order to the front.

The one-week Binance experiment in "The Market Maker's Dilemma" is the strongest concrete warning. Researchers used the highly liquid BTC-USDT perpetual, submitted **232,897 minimum-sized maker orders**, obtained **127,051 fills**, and canceled **105,846** [16]. The arithmetic is:

```text
observed fill share      = 127,051 / 232,897
                        = 0.5455 approximately
                        = 54.55%
observed canceled share  = 105,846 / 232,897
                        = 45.45% approximately
```

This is not a forecast that CRV will fill 54.55%. It is evidence that even minimum size, live automation, a very liquid contract, and top-of-book posting do not imply 100% fills. CRV, a home connection, bar deadlines, and no live L2 state are materially different.

The experiment found that fill probability could be as low as about 30% when the near-side queue was large and the opposite queue small, and above 90% in the reverse configuration [16]. It also found that front-of-queue and back-of-queue fills had different markout distributions [16]. This is the mechanism behind the phrase "the unfilled ones are the ones that would have won": if price moves away favorably, a passive order often remains untouched; if price moves through adversely, the order fills automatically. The paper describes that adverse move as a probability-one fill for a top-of-book maker order [16].

### Case Study: A Rebate Did Not Rescue Naive Market Making

The same BTC experiment estimated an unconditional expected return around **-0.8 bp**, improving only to approximately **-0.3 bp after a 0.5 bp maker rebate** [16]. The naive live strategy lost almost 60% over approximately three days and seven hours, with a reported Sharpe of -109 [16]. Those numbers are not directly portable to your CRV lane, but the causal lesson is portable: a cheaper fee does not repair adverse selection.

The researchers' selective reversal model improved average realized round-trip PnL from a naive **-0.44 bp** to **+0.71 bp** with a threshold rule [16]. That improvement came from declining bad passive opportunities, not from pretending every maker order fills. Your equivalent question is not "Can GTX receive a maker flag?" It is "Can the bar classifier identify states where passive fill probability and conditional post-fill return jointly produce positive net expectancy?"

A separate fill-probability study using LMAX EURUSD shows why queue state is essential. At one illustrated best-quote state, empirical fill probabilities varied from **2.0% to 13.4%** as opposing depth changed; moving deeper reduced fill probability sharply [15]. Its horizon and venue differ from CRV, so the percentages are not inputs to your model. They are evidence that a single constant maker fill rate is structurally weak.

Simulation research provides the complementary failure case. A benchmark that put limit orders at the front of the queue and excluded adverse fills materially overstated market-making performance; a more realistic environment with adverse fills and probabilistic non-adverse fills performed much worse [13]. Your free klines and aggregate trades cannot recover canceled orders, queue ahead, or your precise priority. They can estimate touch opportunity, not live maker completion.

### What Is Achievable and What Remains Unknown

**Maker classification at $100 is achievable.** A valid, nonmarketable GTX order that rests and later trades can be a maker fill. Hyperliquid's equivalent ALO order is also canceled instead of immediately matching [43], and Bybit says PostOnly is canceled if it would fill immediately [48]. The order type exists and the notional is not inherently too small, subject to symbol minimums and quantity steps.

**Reliable maker completion at both deadlines is not established.** Entry at the exact bar open and passive waiting are competing constraints. Force-exit at the exact close and passive waiting are competing constraints. A maker-maker result is possible on some bars, but cannot be the assumed outcome for all played bars.

The production experiment must report at least:

- Post-only acceptance rate.
- Any-fill rate.
- Full-fill rate.
- Full-fill-by-entry-deadline rate.
- Maker fraction of filled quantity, not merely orders.
- Median and tail time to first and full fill.
- Cancellation and replacement rate.
- One-second, five-second, and bar-close markout after maker fills.
- Counterfactual return of skipped bars using a clearly noncausal research label.
- Partial-position PnL and force-close cost.
- TP maker share and deadline taker share separately.

**Decision-ready insight:** adopt GTX as a qualification tool, reject "GTX equals filled maker," and keep the CRV fill fraction UNKNOWN until a live, fill-level, signal-conditioned trial measures it.

## Four Alternative Venues: Fee Advantage Versus Porting Friction

### Comparable Retail Fee Matrix

The table applies your 1 bp execution allowance to each leg and assumes the lowest ordinary retail tier unless stated. It is a scenario comparison, not a promise about a personalized account page.

| Venue and retail condition | Maker fee / leg | Taker fee / leg | Maker-maker RT incl. 2 bp execution | Maker-taker RT incl. 2 bp | Taker-taker RT incl. 2 bp | CRV and data observation | Initial call |
|---|---:|---:|---:|---:|---:|---|---|
| Binance VIP0, no BNB | 2.0 bp | 5.0 bp | **6.0 bp** | **9.0 bp** | **12.0 bp** | Target venue; production Post Only documented | Baseline venue, taker-safe model |
| Binance VIP0, BNB | 1.8 bp | 4.5 bp | **5.6 bp** | **8.3 bp** | **11.0 bp** | Discount must reconcile on fills | Adopt if operationally verified |
| Hyperliquid base | 1.5 bp | 4.5 bp | **5.0 bp** | **8.0 bp** | **11.0 bp** | ALO documented; historical archive can be delayed or missing | Strong shadow candidate |
| Hyperliquid, 4% referral | 1.44 bp | 4.32 bp | **4.88 bp** | **7.76 bp** | **10.64 bp** | Discount applies through first $25M [7] | Best schedule-led port candidate, conditional on CRV |
| Bybit non-VIP | 2.0 bp | 5.5 bp | **6.0 bp** | **9.5 bp** | **13.0 bp** | Current CRV ticker showed $13.519M quote turnover [44] | Reject fee-led taker port |
| OKX regular, provisional | 2.0 bp | 5.0 bp | **6.0 bp** | **9.0 bp** | **12.0 bp** | CRV-USDT-SWAP is live [40] | Data-shadow only until account fee verified |
| dYdX tier 1, unstaked | 1.0 bp | 5.0 bp | **4.0 bp** | **8.0 bp** | **12.0 bp** | CRV-USD active but snapshot activity very low [41] | Reject live CRV port now |

The OKX regular rate is provisional because its official fee page is account- and product-context driven. Two current 2026 secondary references converge on 0.02% maker and 0.05% taker for futures/perpetuals [51][52], while the public instrument API independently confirms that `CRV-USDT-SWAP` is live with a 0.0001 tick and unit lot [40]. The right production implementation must query or visually reconcile the authenticated account's actual fee tier before assigning the rate.

### Hyperliquid: Best Schedule, Conditional Instrument Fit

Hyperliquid's base perpetual tier is **0.045% taker and 0.015% maker**. The 14-day volume table drops to 0.040%/0.012% above $5M and continues downward at much larger tiers [6]. Fees are assessed from rolling 14-day volume, with subaccount volume aggregated to the master [6]. At your $100 full-play rate, even counting both legs, the 14-day total is:

```text
$100 x 96 bars x 2 legs x 14 days = $268,800
```

That is far below $5M, so the base volume tier is the honest assumption. At $2,000 per bar the same calculation is `$5,376,000`, just above the first threshold, but that size also produces $384,000 of daily two-leg turnover and cannot be justified merely to save a fraction of a basis point.

The referral discount is 4% for the first $25M of volume [7]. Applied independently to base rates:

```text
maker = 0.015% x 0.96 = 0.0144%
taker = 0.045% x 0.96 = 0.0432%
MM RT with execution = 2 x 0.0144% + 0.02% = 0.0488%
MT RT with execution = 0.0144% + 0.0432% + 0.02% = 0.0776%
TT RT with execution = 2 x 0.0432% + 0.02% = 0.1064%
```

At $100 x 96, those daily costs are **$4.6848**, **$7.4496**, and **$10.2144**. The all-taker advantage versus BNB Binance is only `$10.56 - $10.2144 = $0.3456 per day` at $100. The maker-maker advantage is `$5.376 - $4.6848 = $0.6912 per day`. These are real differences, but too small to dominate a modest change in spread, fill selection, outage risk, or markout.

Hyperliquid also publishes staking discounts: greater than 10 HYPE gives 5%, 100 gives 10%, 1,000 gives 15%, 10,000 gives 20%, 100,000 gives 30%, and 500,000 gives 40% [6]. Applied to the base schedule, the scenario table is:

| HYPE staked threshold | Discount | Taker / maker | Taker-taker RT with 2 bp execution | Maker-maker RT with 2 bp execution |
|---:|---:|---:|---:|---:|
| None | 0% | 4.50 / 1.50 bp | 11.00 bp | 5.00 bp |
| >10 | 5% | 4.275 / 1.425 bp | 10.55 bp | 4.85 bp |
| >100 | 10% | 4.05 / 1.35 bp | 10.10 bp | 4.70 bp |
| >1,000 | 15% | 3.825 / 1.275 bp | 9.65 bp | 4.55 bp |
| >10,000 | 20% | 3.60 / 1.20 bp | 9.20 bp | 4.40 bp |
| >100,000 | 30% | 3.15 / 1.05 bp | 8.30 bp | 4.10 bp |
| >500,000 | 40% | 2.70 / 0.90 bp | 7.40 bp | 3.80 bp |

This table excludes token acquisition cost, price risk, custody, and opportunity cost. It also does not assume referral and staking discounts stack unless the authenticated fee view proves the combined rate. Buying a volatile staking asset to save less than one dollar per day at $100 notional is a separate investment decision, not a free fee reduction.

Operationally, Hyperliquid ALO gives the needed post-only cancel protection [43]. Its IP limit is generous at 1,200 REST weight per minute, but address-based capacity starts with a 10,000-request buffer and then relates requests to cumulative USDC traded [50]. More important for research, its archive is uploaded approximately monthly, may be untimely or missing, contains L2 snapshots, and does not provide archived S3 candles [36]. A serious port therefore needs its own recorder and venue-native feature reconstruction.

Current CRV availability on Hyperliquid was not proven by the accessible official universe pages in this run. Because you identify Hyperliquid as your documented fallback, treat availability as a one-line preflight check against the live `metaAndAssetCtxs` response before engineering. If there is no CRV perp, a port to another asset is a new strategy and cannot inherit CRV validation.

### Bybit: Tradable CRV, Worse Taker Economics

Bybit's page updated 2026-09-02 lists non-VIP perpetual/futures fees of **0.055% taker and 0.020% maker** [4]. It warns that actual rates depend on the account, region, and logged-in fee page [4]. On the published base rates, a strict taker-taker bar costs:

```text
2 x 0.055% + 2 x 0.01% = 0.13%
```

That is 1 bp worse than Binance without BNB and 2 bp worse than Binance with BNB. Maker-maker remains the same 0.06% as your model. Therefore Bybit has no fee-only case for a taker-completion lane.

It does have concrete CRV activity. The API snapshot showed `CRVUSDT`, last 0.3528, bid 0.3527, ask 0.3528, 24-hour quote turnover **13,519,421.0635**, base volume **37,055,942**, and open interest **69,910,725.9** [44]. The one-tick spread was 0.0001. Relative to the 0.35275 midpoint:

```text
full displayed spread = 0.0001 / 0.35275
                      = 0.0002835 approximately
                      = 0.02835%
                      = 2.835 bp
```

A taker round trip that crosses the same one-tick spread pays about 2.835 bp of spread before price movement, slightly more than your 2 bp total slippage allowance. This is one snapshot, not a stable average, but it proves that a 1 bp-per-leg assumption should be measured rather than treated as conservative.

Bybit's PostOnly order cancels if it would immediately fill [48]. Its REST capacity is not a problem for a 15-minute lane: the documented default is 600 IP requests per five seconds, with order create/amend/cancel commonly limited to 10 per second per UID in the table [49]. The constraint is execution quality and state consistency, not request quota.

**Call:** reject a Bybit port motivated by lower fees. Consider it only as a diversification or execution-quality experiment, and require measured spread, fill, and markout improvements of more than the 1 to 2 bp posted-fee disadvantage.

### OKX: Live CRV, Fee Parity Rather Than a Fee Breakthrough

The OKX public instrument endpoint returned `CRV-USDT-SWAP`, status live, linear swap, tick 0.0001, and lot size 1 [40]. A ticker snapshot showed 0.3528 bid, 0.3529 ask, and identical one-tick spread geometry to the Bybit snapshot [46]. The public volume fields were both 48,107,265 but were not labeled clearly enough in the extracted record to turn into quote-dollar depth without an additional definition; I do not use them as a dollar claim.

Using the provisional regular 0.02% maker / 0.05% taker schedule, OKX exactly matches no-BNB Binance in the simple cost table: 6 bp maker-maker, 9 bp mixed, and 12 bp taker-taker after your execution allowance [51][52]. That is not a fee advantage. It may still offer better CRV depth or fill behavior, but those are empirical questions requiring an OKX-native order book and trial ledger.

**Call:** unknown as an execution-quality port, reject as a fee-only port. Verify the authenticated account fee, post-only cancel semantics, CRV minimums, and historical-data access before spending engineering time.

### dYdX: Nominal Maker Winner, Liquidity Failure Case

The dYdX tier-one schedule below $1M of 30-day volume is **5.0 bp taker and 1.0 bp maker** [14]. At $100 x 96 with both legs, 30-day volume is roughly:

```text
$100 x 96 x 2 x 30 = $576,000
```

So tier one is the appropriate volume assumption. Unstaked maker-maker cost with your execution allowance is `1 + 1 + 1 + 1 = 4 bp`, the lowest headline maker floor in the unlevered table. Taker-taker remains 12 bp because the 5 bp taker rate matches Binance.

dYdX adds staking discounts for positive fees. At tier one, 3,000 staked DYDX gives 25% and 20,000 gives 50% [14]. If those holdings were already economically justified, the fee-only scenarios would be:

```text
25% discount:
maker 0.010% x 0.75 = 0.0075%
taker 0.050% x 0.75 = 0.0375%
MM incl. execution = 0.035%
TT incl. execution = 0.095%

50% discount:
maker 0.010% x 0.50 = 0.0050%
taker 0.050% x 0.50 = 0.0250%
MM incl. execution = 0.030%
TT incl. execution = 0.070%
```

Those calculations do not include token risk, validator risk, unbonding, or capital cost. The documentation says only bonded tokens count and discounts apply only to net positive fees [14].

The decisive counterevidence is venue-specific activity. The current API record returned active `CRV-USD`, tick size 0.0001, step size 10, open interest 127,410, **24-hour volume 2,352.938**, and **113 trades** [41]. Even without asserting the volume field's currency semantics, that activity is visibly sparse relative to 96 planned entry-exit cycles. Low fees on a book that cannot absorb repeated deadline orders are not a low honest floor.

**Call:** reject dYdX for the live CRV greens lane under the observed activity. Keep it as a monitor. Reconsider only if sustained volume, spread, and top-of-book depth improve by orders of magnitude and a live maker trial supports completion.

**Decision-ready insight:** Hyperliquid has the most attractive schedule for the first shadow port, but only conditionally. dYdX wins the nominal maker column and loses the executable-CRV test. Bybit has active CRV and loses the taker-fee comparison. OKX has active CRV and fee parity, so execution quality would need to justify it.

## The 0.02% Problem: Gross Edge Required at Each Cost

### Break-Even and Target Hurdles

Let `G` be expected gross return per played bar and `C` be all-in round-trip cost. Then:

```text
net edge E = G - C
break-even requires G = C
honest target requires G = C + 0.02% to C + 0.05%
```

The requested schedules give:

| All-in RT cost C | Break-even gross G | Gross for +0.02% net | Gross for +0.05% net | $100 break-even/bar | $100 x 96 daily cost |
|---:|---:|---:|---:|---:|---:|
| 0.04% = 4 bp | **0.04%** | **0.06%** | **0.09%** | $0.04 | $3.84 |
| 0.06% = 6 bp | **0.06%** | **0.08%** | **0.11%** | $0.06 | $5.76 |
| 0.10% = 10 bp | **0.10%** | **0.12%** | **0.15%** | $0.10 | $9.60 |
| 0.11% Binance BNB TT | **0.11%** | **0.13%** | **0.16%** | $0.11 | $10.56 |
| 0.12% Binance TT | **0.12%** | **0.14%** | **0.17%** | $0.12 | $11.52 |
| 0.13% Bybit TT | **0.13%** | **0.15%** | **0.18%** | $0.13 | $12.48 |

At $500, multiply the dollar columns by five. For example, the no-BNB Binance taker-taker baseline is `$500 x 0.0012 = $0.60 per bar` and `$0.60 x 96 = $57.60 per day`.

### Hurdles Relative to Your Range and Oracle

Your average CRV 15-minute high-low range is **0.849% = 84.9 bp**. Your range-qualified threshold is **0.6% = 60 bp**, reached by **64.4%** of bars. At 96 bars per day:

```text
range-qualified count   = 96 x 0.644
                        = 61.824 bars per day on average
```

This means the raw high-low envelope is often wider than the fee. It does not mean 61.824 bars are tradable winners. High-low range is observed after the bar, can extend both above and below the open, ignores order sequence unless reconstructed from trades, and gives the oracle a choice unavailable at entry.

The cost burden as a fraction of average range is:

```text
4 bp / 84.9 bp          = 4.711%
6 bp / 84.9 bp          = 7.067%
10 bp / 84.9 bp         = 11.779%
12 bp / 84.9 bp         = 14.134%
```

At your 6 bp model, the gross return needed for the 2 to 5 bp net target is 8 to 11 bp, equal to **9.423% to 12.956%** of average range. At the 12 bp taker-safe Binance model, the needed 14 to 17 bp is **16.490% to 20.024%** of average range. Capturing that fraction in the correct direction, after a +12 second entry delay and before a forced close, is the actual forecasting task.

Your oracle is **0.345% net per bar = 34.5 bp**. The requested cost levels as fractions of the oracle are:

```text
4 / 34.5                 = 11.594%
6 / 34.5                 = 17.391%
10 / 34.5                = 28.986%
12 / 34.5                = 34.783%
```

If the oracle is already fee- and funding-corrected under a particular cost model, do not subtract the same fee again. The safe comparison is to preserve the exact oracle construction and rerun it at every fee schedule. If the 34.5 bp oracle used 6 bp costs, moving to 12 bp should reduce its otherwise identical net bound by approximately 6 bp, but only if all oracle trades and notional definitions are unchanged.

### The 2% Realization Prior Conflicts With the Target

Applying your "real systems land around 2% of oracle" statement literally:

```text
oracle                    = 0.345% = 34.5 bp
realization fraction      = 2% = 0.02
expected realized net     = 0.345% x 0.02
                          = 0.0069%
                          = 0.69 bp per played bar
```

Dollar consequences at $100 are:

```text
$100 x 0.000069           = $0.0069 per played bar
$0.0069 x 96              = $0.6624 per full-play day
$0.6624 / $5,000          = 0.013248% of bankroll per day
```

Your low target is 2 bp, or `$0.02 per $100 bar`; the high target is 5 bp, or `$0.05`. Ratios are:

```text
2 bp / 0.69 bp            = 2.8986
5 bp / 0.69 bp            = 7.2464
```

Thus the target asks for approximately 2.90 to 7.25 times the net edge implied by the 2%-of-oracle prior. One of three things must be true: the 2% prior is deliberately pessimistic, the target is aspirational rather than an expectation, or the oracle/realization units are being mixed. This tension should be resolved in the research notebook before promotion.

### Green Rate Is Not Expectancy

You correctly define:

```text
green-rate = play-rate x hit-rate
```

For example, a 25% play rate and 60% hit rate produce `0.25 x 0.60 = 0.15`, or 15% green bars. A 10% play rate and 70% hit rate produce only 7% green bars. Neither tells us profitability without average net win and average net loss:

```text
expectancy per opportunity
 = play-rate x [hit-rate x average net win
                - (1 - hit-rate) x average net loss]
```

Maker nonfills require another layer. If good predicted bars are less likely to fill, the hit rate among filled trades can differ materially from the signal's unconditional hit rate. Report play rate, signal hit rate, fill rate, filled-trade hit rate, and green rate separately.

### What the Literature Actually Supports

There is no credible published number saying that a CRVUSDT 15-minute enter-at-open, exit-by-close family universally survives below 4, 6, or 10 bp. The closest evidence points in three directions.

**Case study 1: cost destroys naive turnover.** An hourly Binance BTC futures study charged `c = 0.001`, or 10 bp per unit of position turnover [18]. Strategies with positive gross equity curves deteriorated persistently when the cost was applied [18]. In one cost-aware configuration, trade count fell from **10,619 to 251** and annualized return changed from **-64.00% to +65.40%** [18]. The model required forecast magnitudes above 0.20% for an entry/exit and 0.40% for a reversal under its chosen lambda [18]. The lesson is selection, not a transferable per-bar edge: survival at high cost came from trading much less.

That paper used hourly BTC data, not 15-minute CRV; it did not simulate order-book depth, partial fills, maker/taker routing, or time-varying spreads [18]. Only 16 of 27 folds were profitable and 14 had positive Sharpe, with several folds having few trades [18]. It therefore does not clear your stricter 10-of-11 fold condition by analogy.

**Case study 2: a high win rate can lose.** A published 15-minute BTC/USDT RSI test used 92 trades over six months, held positions one to six hours, and reported **-16.88% total return, 66.30% win rate, and 30.60% maximum drawdown** [34]. It did not report transaction costs or per-bar gross edge. It is not your lane, but it concretely rejects the idea that a large hit rate or 15-minute chart is enough.

**Case study 3: microstructure papers often omit the fee needed here.** A Hawkes-based crypto LOB simulation used $10,000 directional trades over short validation scenarios but explicitly included no transaction costs, and its final balance excluded fees [17]. Such a study can support predictability research, not a live fee floor. Broader daily order-flow work reports break-even transaction costs around 1.07% for a long portfolio and 0.50% for a long-short portfolio [22], but its daily cross-sectional design is too remote to calibrate a 15-minute single-perp lane.

The literature-wise answer is therefore **UNKNOWN**. The correct survival threshold is the maximum cost at which your own fully specified family maintains positive out-of-sample expectancy and passes your multiplicity controls. Test at least 4, 6, 8.3, 9, 10, 10.64, 11, 12, 13, and a stress level such as 15 bp. Do not interpolate a universal truth from one published horizon.

**Decision-ready insight:** your August result, "5-minute patterns die at 0.1% RT and are marginal at 0.05%," is directionally consistent with the turnover literature. For the 15-minute lane, no published substitute removes the need to demonstrate survival at 0.12% under your own folds.

## Funding: Zero Expected Charge, Nonzero Timing and Opportunity Cost

### Why the Intended Lane Usually Pays No Funding

Binance says perpetual funding occurs at contract-specified intervals, defaulting to **00:00, 08:00, and 16:00 UTC**, and only positions open at the prespecified funding times are liable [29]. Closing before the funding time means neither paying nor receiving. Under a perfectly executed 15-minute design that is flat before each relevant timestamp, direct funding is zero.

The word "perfectly" matters. Binance reports a **15-second deviation in actual funding fee transaction time** and reserves the right to change the default interval under extreme conditions [29]. Bybit's current guide says funding applies at the exact settlement timestamp but warns that opening or closing within five seconds before or after does not guarantee inclusion or exclusion [27]. These sources make a close exactly at 00:00:00 a race, not a proof of zero.

Your planned +12 second entry is helpful only if the previous position was already confirmed flat. Consider the funding-boundary sequence:

```text
23:44:... prior bar opens
23:59:... force-close should complete
00:00:00 funding eligibility point
00:00:12 new bar-lane entry attempt
00:15:... force-close
```

If the prior force-close request leaves the laptop at 00:00:00, residential latency, clock drift, exchange processing, or a partial fill may leave exposure at eligibility. If the close is confirmed before the boundary, the new +12 second entry occurs after it. The ledger should record exchange timestamps and funding debits, not infer flatness from cron invocation time.

The cost model should therefore set expected funding to zero but add operational rules:

- Query the symbol's current funding interval rather than hard-code eight hours.
- On funding-boundary bars, require confirmed flat status before the boundary.
- Use a pre-boundary safety window calibrated from p99 cancel/close latency; do not invent it from average latency.
- Skip the new entry if prior position or order state is uncertain.
- Reconcile the income/funding ledger daily and treat any nonzero debit or credit as an incident.
- Include funding-boundary misses in promotion and reliability statistics.

### The Carry Edge Forgone

Avoiding funding removes both a cost and a potential return. A 2025 comparative study used Binance, BitMEX, ApolloX, and Drift data through February 2024 [37]. Its six-month BTC funding-arbitrage PnL was **2.17% on Binance, 1.98% on BitMEX, 5.59% on ApolloX, and 7.61% on Drift** [37]. XRP results were higher, from 4.08% on Binance to 18.37% on Drift [37]. The study also reported spectacular leveraged cases, but those are not free carry: it identified liquidation, collateral management, rebalancing, fees, and slippage as risks, and its backtest assumed ideal execution without slippage [37]. Excessive leverage even changed one BitMEX configuration from +9.43% to -2.28% [37].

That case study is not evidence that CRV funding carry should be added to your scalper. A delta-neutral funding strategy requires spot or another hedge, holds across settlement, accepts basis and venue risk, and has a much longer capital cycle. Your lane intentionally gives it up in exchange for bounded 15-minute inventory. Keep the strategies in separate ledgers. If funding carry is later tested, benchmark it as a distinct family with distinct trials, not as a hidden offset to trading fees.

**Decision-ready insight:** adopt **0 expected funding** for bars that prove flat before settlement; reject the unconditional phrase "funding is structurally zero" because your exact close time, +12 second restart, and home REST architecture create a measurable boundary race. The forgone carry is real but belongs to another strategy.

## The Home REST Stack: Fee Model Meets Execution Reality

### A 12-Second Settle Is Not the Bar Open

A 15-minute bar is 900 seconds. Entering at +12 seconds means:

```text
12 / 900 = 0.013333...
         = 1.3333% of the bar has elapsed
```

That delay may be intentional to avoid an incomplete candle, but the backtest must reproduce it. A model that buys the official bar-open print while production decides and submits at +12 seconds has look-ahead and timing mismatch. Use the first executable quote or trade after the same decision timestamp, then apply latency and order logic.

The current ten-minute cron is not synchronized with 15-minute boundaries and can create irregular five- or ten-minute offsets. Moving to quarter-hour-aligned invocation is necessary, but cron alone is not execution control. Record monotonic local schedule time, NTP offset, request-send time, exchange acknowledgment time, first fill, final fill, and exchange event timestamps. Restart behavior after laptop sleep, network change, or process failure must be deterministic.

### REST Capacity Is Sufficient; State Freshness Is the Problem

This lane does not need high request throughput. Bybit allows 600 IP requests per five seconds and its ordinary order endpoints commonly allow ten calls per second per UID [49]. Hyperliquid allows 1,200 aggregate REST weight per minute at the IP layer [50]. A once-per-bar strategy is nowhere near those limits.

But no websocket means no push notification of partial fills, rejects, trigger activation, cancellation, or sudden position changes. Polling every ten minutes is plainly incompatible with intrabar TP management. Even polling every few seconds introduces blind intervals and unnecessary requests. The robust REST-only pattern is to place venue-resident protective and TP orders immediately after confirmed entry, then poll order and position state for reconciliation. The venue, not the laptop, should watch the price trigger.

That still leaves races:

1. Entry partially fills; TP quantity is wrong.
2. TP is placed before the final entry fill and leaves residual position.
3. TP triggers while a cancel or replacement is in flight.
4. Close order and TP both execute, reversing the position unless reduce-only rules prevent it.
5. REST times out after the venue accepted an order, leading to a duplicate submission.
6. CGNAT or ISP outage spans the bar close.
7. Local time is correct but exchange time or scheduled job drifts.

Use unique client order IDs, idempotent reconciliation, reduce-only exits, cancel-all plus position query, and a final market flatten only after state is known. A timeout means "outcome unknown," not "order failed."

### Your Available Data Can Test Signals, Not Queue Priority

The free dataset is useful:

- 1-minute and 15-minute futures klines over about 400 days can establish bar-level features, volatility regimes, and coarse TP feasibility.
- Aggregate trades can reconstruct within-minute trade paths and signed trade pressure more precisely than OHLC.
- Funding history supports boundary labeling and a zero-funding audit.
- Open-interest history adds a state variable.

It cannot recreate historical queue position. Consolidated best-quote changes include limit additions, cancellations, and executions, whereas trades alone reveal only executed flow. Order-flow imbalance research explicitly uses changes in best bid and ask queues, not merely traded volume [53]. Your old 22-day trade tape with holes can prototype parsers and rough flow features, but holes invalidate exact event ordering and selection estimates.

Hyperliquid's historical archive illustrates the opportunity and limitation: L2 snapshots are available, but uploads are approximately monthly, may be missing, and do not include archived candles in S3 [36]. Venue-native live capture is still needed to evaluate ALO queue behavior. For Binance CRV, start a production-grade L2/trade recorder before claiming a maker edge. A 22-day incomplete tape cannot support the 11-fold promotion standard.

### One-Tick Spread Already Tests the 1 bp Assumption

Both current Bybit and OKX CRV snapshots showed a 0.0001 bid-ask gap around 0.3528-0.3529 [44][46]. That is about 2.83 bp full spread. A pure market round trip starts around one full spread before drift if both snapshots remain one tick. Your modeled 2 bp total slippage is therefore not obviously conservative. Binance may differ, and the spread changes over time, so this is a prompt for measurement, not a cross-venue substitution.

Store decision-time mid, bid, ask, depth, execution price, and mark price. Attribute implementation shortfall into:

```text
entry side:
  half-spread + market movement during latency + depth impact
exit side:
  half-spread + market movement during latency + depth impact
maker side:
  price improvement - adverse post-fill markout + missed-opportunity selection
```

Calling all three "slippage" hides the mechanism and prevents improvement.

**Decision-ready insight:** REST limits do not block this system. The hard infrastructure risks are stale state, deadline races, and missing L2 evidence. Venue-resident exits and a reconciled state machine are mandatory before live promotion.

## Live Experiment and Promotion Protocol

### Stage 0: Rebuild the Backtest Around Executable Timestamps

The historical simulator should create an opportunity at every official 15-minute boundary but delay the decision and executable entry to +12 seconds, matching production. For each candidate bar, preserve:

- Signal availability timestamp.
- First trade and best quote after +12 seconds.
- Intended side and target.
- Whether a passive price would have been marketable at submission.
- TP touch sequence from aggregate trades, not merely bar high/low.
- Forced close price at the production-equivalent deadline.
- Funding boundary flag.
- Data-gap and stale-input flag.

A 15-minute candle saying both TP and stop prices occurred does not reveal which occurred first. Aggregate trades can often resolve sequence, but only if coverage is complete. Any ambiguous bar should use a pessimistic ordering or be labeled unknown, not optimistically won.

Run the cost grid on exactly the same gross trades:

| Scenario | All-in RT assumption | Purpose |
|---|---:|---|
| dYdX-like maker low | 0.04% | Lower bound, not current CRV recommendation |
| Hyper referral maker | 0.0488% | Best conditional maker port case |
| Binance BNB maker | 0.056% | Verified-discount maker case |
| Your present model | 0.06% | Maker-maker no-BNB case |
| Hyper referral mixed | 0.0776% | Passive one leg, taker other |
| Binance BNB mixed | 0.083% | Mixed production case |
| Binance mixed | 0.09% | Mixed without BNB |
| Hyper referral taker | 0.1064% | Fallback completion case |
| Binance BNB taker | 0.11% | Discounted safe baseline |
| Binance taker | 0.12% | Primary safe baseline |
| Bybit taker | 0.13% | Alternative adverse fee case |
| Stress | 0.15% or measured p95 | Tail execution case |

Do not select the strategy at 4 bp and merely report its 12 bp result. Model selection itself must use the fee regime intended for production, or selection will favor turnover that cannot survive.

### Stage 1: Production-Semantics Micro Trial

Before risking the research strategy, run a tiny production-semantic trial at the venue's permissible minimum. Its objective is not profit. It is to answer:

1. Does a marketable `GTX` receive the documented reject/cancel outcome?
2. Does a nonmarketable GTX that later fills have `maker=true` and the 0.02% or 0.018% fee?
3. What exact rate and commission asset appear with BNB enabled?
4. Can the TP be placed reduce-only and reconciled after partial entry?
5. Does a force-close reliably leave zero position and zero open exit orders?
6. What are p50, p90, p95, and p99 submit-to-ack and submit-to-fill latencies?
7. What happens during a deliberately induced client timeout and restart?

The official production record is authoritative. Binance says Post Only rejection may not be recorded in order history [47], so the client must persist the synchronous API response. Otherwise rejected trials silently disappear and fill-rate estimates become biased upward.

### Stage 2: Four-Arm CRV Execution Trial

Randomize or interleave four execution arms over comparable signal states:

| Arm | Entry | TP / normal exit | Deadline exit | Question answered |
|---|---|---|---|---|
| A | Market | Market or venue market TP | Reduce-only market | True taker baseline and slippage |
| B | GTX | Market or venue market TP | Reduce-only market | Passive-entry fill and selection |
| C | Market | Resting reduce-only limit TP | Reduce-only market residual | TP maker share and partials |
| D | GTX | Resting reduce-only limit TP | Reduce-only market residual | Maximum maker path, full state complexity |

Keep signal generation fixed. Do not allow the arm with the best early result to receive more favorable bars. Record rejected and unfilled submissions as outcomes, not missing data.

For every intended $100 bar, the ledger needs:

```text
bar_id, venue, symbol, side, signal_version, trial_id
scheduled_open, decision_time, local_send_time, exchange_ack_time
client_order_id, exchange_order_id, type, TIF, reduce_only
intended_qty, accepted_qty, filled_qty, weighted_price
maker flag per fill, fee amount, fee asset, inferred fee rate
bid, ask, mid, spread and available depth at decision
cancel reason, reject response, partial-fill sequence
TP trigger, TP order state, force-close state
position before and after, open orders before and after
funding timestamp flag, funding debit/credit
1s, 5s, 30s, and bar-close markouts
network error, retry, duplicate-prevention result
```

This ledger turns maker status into a measured property. It also makes the Deflated Sharpe Ratio computable from birth by preserving every tried signal and execution variant.

### Stage 3: Estimate Maker Economics Without Selection Bias

Report three denominators:

1. **Intent-to-trade denominator**: all bars the strategy wanted to play.
2. **Accepted-order denominator**: submissions accepted by the venue.
3. **Filled-notional denominator**: actual completed quantity.

Then calculate:

```text
acceptance rate = accepted post-only orders / submitted post-only orders
any-fill rate = orders with any fill / accepted orders
full-fill rate = completely filled / accepted orders
on-time fill rate = completely filled before entry deadline / accepted orders
maker share = maker-filled notional / all filled notional
replacement rate = taker-replaced notional / intended notional
```

For PnL, use intent-to-trade expectancy as the business metric. A maker strategy that reports +5 bp on the 10% of orders that fill but ignores 90% missed opportunity is incomplete. Also compare the hypothetical bar return of unfilled orders. Label that comparison as research-only because it is not realizable PnL. If unfilled orders have much better counterfactual returns than filled orders, adverse selection is directly visible.

Minimum sample size should be driven by confidence intervals around fill and net expectancy, not a round number. With autocorrelated 15-minute states, 1,000 bars are not 1,000 independent observations. Block by day or volatility regime. Preserve the 11 walk-forward folds and avoid spreading one market episode across training and test through overlapping features.

### Stage 4: Apply Your Promotion Bar Exactly

Your required gate is already demanding and should remain unchanged:

- **At least 10 of 11 walk-forward folds positive.** Evaluate after all execution costs and include zero/negative results from missed or failed operational trades according to the predeclared policy.
- **t > 2.228 with 10 degrees of freedom.** Use fold-level net outcomes consistent with the threshold's intended test, not thousands of autocorrelated bars pretending to be independent.
- **Plateau within 20%.** Vary signal thresholds, TP, entry timing, and cost. A narrow optimum that disappears after a small perturbation fails.
- **PBO <= 5%.** Include fee schedule, maker routing, and venue variants among the tried configurations. Hiding execution variants understates overfitting.
- **Trial ledger from birth.** Every model, filter, symbol, cost, and venue branch counts toward DSR. Do not reset the trial count after selecting a winner.

Add four execution gates:

1. No unresolved position or order state at any bar boundary in the reliability trial.
2. Zero funding incidents under the intended flatness rule.
3. Measured p95 all-in cost below the scenario used for promotion, or re-run at the measured value.
4. Maker results remain positive on an intent-to-trade basis, not only filled trades.

### Stage 5: Capital Ramp

Do not jump from DEMO $100 to $2,000 merely because percentage fees are constant. Ramp `$100 -> $250 -> $500 -> $1,000 -> $2,000` only if each step preserves:

- Maker share.
- Fill-by-deadline rate.
- Spread and depth impact.
- Net edge per played bar.
- Reliability at close.
- Drawdown and bankroll fee burden.

The requested size table shows why. At $500, the 6 bp model costs $28.80 daily and the 12 bp taker model costs $57.60. At $2,000, those become $115.20 and $230.40. A tiny per-bar forecast error becomes a large fraction of the $5,000 account through repetition.

**Decision-ready insight:** the production trial is not a ceremonial last step. It is the only valid source for the unknown CRV maker fill fraction, actual account fee, BNB application, spread, markout, and funding-boundary reliability.

## Synthesis: Fee, Fill, Data, and Statistical Risk

The major venues differ along more than the fee column. The following matrix integrates mechanism, scope, trade-off, evidence base, and time horizon.

| Dimension | Binance | Hyperliquid | Bybit | OKX | dYdX |
|---|---|---|---|---|---|
| Retail posted fee mechanism | VIP0 2/5 bp; BNB 1.8/4.5 bp [3] | 14-day volume, staking, referral [6][7] | Non-VIP 2/5.5 bp, account-specific caveat [4] | Provisional regular 2/5 bp; authenticate before use [51][52] | 30-day volume 1/5 bp plus staking [14] |
| Passive-order safeguard | GTX/Post Only rejects nonmaker placement [47] | ALO cancels rather than matches [43] | PostOnly cancels if immediate fill [48] | Must be production-verified for this implementation | Not established in this evidence pass |
| Hard-deadline compatibility | Taker close reliable; maker close uncertain | Same economic tension | Same economic tension | Same economic tension | Same, amplified by sparse CRV activity |
| Current CRV evidence | Target system already on DEMO | Current official listing not proven here | Active ticker, $13.519M quote turnover snapshot [44] | Live CRV-USDT-SWAP [40] | Active CRV-USD, only 2,352.938 volume and 113 trades snapshot [41] |
| Historical execution evidence | Your 400d bars/trades, no L2; strong official API semantics | Archive L2 exists but may be delayed/missing; no S3 candles [36] | Public API and active CRV; venue-native recorder still needed | Public instrument/ticker; native recorder needed | Current API transparent, but thin CRV sample |
| Best honest $100 taker RT with 1 bp/leg | 11 bp with BNB; 12 without | 10.64 bp with referral | 13 bp | approximately 12 bp provisional | 12 bp unstaked; lower with large staking commitment |
| Best honest maker scenario before measured markout | 5.6 bp with BNB | 4.88 bp referral | 6 bp | approximately 6 bp | 4 bp unstaked |
| Primary hidden cost | GTX nonfill and force-close taking | Instrument availability, archive gaps, on-chain/orderbook risks | Higher taker fee; spread/fill quality | No fee edge versus Binance; account rate uncertainty | Low CRV activity overwhelms nominal fee |
| Decision | Primary production benchmark | First conditional shadow port | Reject fee-led port | Unknown execution-quality port | Reject current live CRV port |

Three non-obvious tensions emerge.

First, **the cheapest maker rate and the cheapest completed trade are not the same thing**. dYdX posts the lowest unstaked maker fee, but its CRV snapshot is too sparse to infer 96 reliable round trips. Hyperliquid is cheaper than Binance by only fractions of a basis point at the comparable referral tier; a one-tick spread change can erase the advantage. Binance costs more as taker but provides the target dataset, known semantics, and existing integration.

Second, **maker protection makes timing worse by design**. GTX, ALO, and PostOnly protect against paying taker fees by refusing immediate execution. The stricter the venue is about that protection, the more often a bar-open order can be missed. This is not a software defect. It is the economic exchange between price and certainty. Your forced-close rule chooses certainty at the end of the bar, so the model should expect a taker close whenever TP has not already filled.

Third, **data richness and fee advantage point in different directions**. Binance offers your longest coherent CRV dataset but no historical L2. Hyperliquid publishes historical L2 snapshots but warns that uploads may be late or missing and omits S3 candles. dYdX exposes a current market record but current CRV activity is weak. A port cannot simply replay Binance candles and substitute another fee; basis, funding, spread, order flow, and fill process are venue-specific.

The right architecture is therefore two-tiered:

1. **Research truth**: run the signal on venue-native data at executable +12 second timestamps, with scenario costs and no assumed maker fills.
2. **Execution truth**: run a live shadow/micro ledger that records actual maker flags, fees, fills, markouts, and deadline replacements.

Only where both truths agree should the lane be promoted. A strategy that survives Binance bars at 6 bp but needs Hyperliquid's 4.88 bp maker case is not portable until Hyperliquid CRV data and fills independently reproduce it. A strategy that survives 12 bp on Binance has a larger portability margin and is much more credible.

**Decision-ready insight:** the venue decision follows an ordering: executable CRV market -> reliable deadline completion -> measured spread/fill selection -> personalized fee. Sorting by advertised maker fee reverses that ordering and selects the wrong venue.

## Final Verdict

### Explicit Adopt, Reject, and Unknown Calls

| Question | Call | Confidence | Exact operational meaning |
|---|---|---:|---|
| Use **0.06% RT** as Binance all-taker live floor | **REJECT** | **99%** | 0.02% is the regular maker fee, while taker is 0.05% [3][5]. Your 0.06% equation is maker-maker plus 1 bp per leg. |
| Use **0.12% RT** as no-BNB Binance production-safe baseline | **ADOPT** | **95%** | `2 x (0.05% taker + 0.01% execution) = 0.12%`. Re-estimate the 1 bp term from live fills and keep a higher tail stress. |
| Use **0.11% RT** after verified BNB activation | **ADOPT, CONDITIONAL** | **93%** | `2 x (0.045% + 0.01%) = 0.11%`; verify commission asset and observed rate on every fill [5]. |
| Keep **0.06% / 0.056%** scenarios | **ADOPT AS SCENARIOS** | **97%** | They represent no-BNB / BNB maker-maker outcomes, useful for measuring the value of passive routing, not guaranteed floors. |
| Can a $100 order qualify as maker? | **ADOPT: YES** | **92%** | Nonmarketable GTX can rest and later fill as maker; production Post Only rejects a placement that cannot be maker [47]. |
| Can a $100 order reliably fill maker on entry and exit? | **UNKNOWN** | **96% confidence in the unknown call** | No CRV production fill study exists in your ledger. Published minimum-size BTC orders filled only about 54.55% in one experiment [16]. |
| Treat DEMO GTX-at-touch as production proof | **REJECT** | **98%** | Production semantics and maker flags must be reconciled; "touch" does not reveal whether the order crossed or rested briefly. |
| Treat conditional TP as maker by definition | **REJECT** | **97%** | Binance specifies trigger behavior but no maker guarantee [11]. A market TP is completion-oriented; a limit TP may not fill. |
| Model funding as zero | **ADOPT, CONDITIONAL** | **94%** | Zero only when exchange records prove flat before each funding eligibility point [29]. |
| Claim funding is structurally impossible | **REJECT** | **92%** | Binance has a 15-second transaction-time deviation and intervals can change [29]; the close race is operational. |
| Port the greens lane to Hyperliquid for research | **ADOPT, CONDITIONAL** | **78%** | Best schedule-led candidate: 4.88 bp maker-maker or 10.64 bp taker-taker with referral. Verify current CRV instrument, depth, region, and build native data first. |
| Port live CRV to Bybit to save fees | **REJECT** | **95%** | Its published taker rate makes the modeled RT 13 bp, worse than Binance [4]. |
| Port live CRV to OKX to save fees | **REJECT FOR FEE REASON; EXECUTION UNKNOWN** | **82%** | Provisional fee parity offers no fee win; live CRV exists [40]. Test only if depth/fills appear better. |
| Port live CRV to dYdX for the 1 bp maker fee | **REJECT NOW** | **91%** | Nominal maker floor is lowest, but current API showed only 2,352.938 volume and 113 trades in 24 hours [41]. |
| Literature establishes a universal 15m survival threshold | **UNKNOWN / REJECT THE CLAIM** | **97%** | Comparable papers differ in asset, horizon, holding time, cost model, and execution; some omit fees entirely [17][18]. |
| Preserve the user's promotion gate | **ADOPT** | **99%** | Require 10/11 positive folds, t > 2.228, <=20% plateau drift, PBO <=5%, and birth-time trial ledger after actual execution costs. |

### The One Number to Put in the Model

If the model accepts one number for the initial live decision, enter:

```text
BINANCE LIVE BASE COST = 0.12% round trip per completed played bar
```

Use this decomposition:

```text
entry taker commission  0.05%
entry execution         0.01%
exit taker commission   0.05%
exit execution          0.01%
                        -----
total                    0.12%
```

If and only if BNB payment is operationally verified:

```text
BINANCE LIVE BNB COST  = 0.11%
```

Maintain 0.06% in the scenario cube under the label:

```text
BINANCE MAKER-MAKER, NO BNB, 1 BP ADVERSE-EXECUTION ALLOWANCE PER LEG
```

Do not label it taker. Do not use it as the sole promotion case.

### The Venue Most Worth Porting

**Hyperliquid is the most worthwhile first shadow port on schedule**, because its base maker fee is 1.5 bp, base taker fee 4.5 bp, referral discount is 4% through the first $25M, and ALO enforces post-only cancellation [6][7][43]. At your $100 full-play scale, however, its all-taker saving versus BNB Binance is only **0.36 bp per round trip**, or **$0.3456 per day**. That is not enough to justify a blind port.

The recommendation is therefore:

1. Verify CRV perp availability and exact contract identity from the current Hyperliquid universe.
2. Pull venue-native candles, trades, funding, and L2 snapshots; do not reuse Binance fills.
3. Run the lane in shadow mode at 10.64 bp taker and 4.88/7.76 bp maker scenarios.
4. Run ALO micro trials and calculate intent-to-trade net expectancy.
5. Promote only if venue-native folds and live fills pass the same gates.

If Hyperliquid does not list CRV or lacks adequate depth, **do not substitute a different coin and call it a port**. Among currently verified CRV alternatives, OKX is the more sensible execution-research candidate than dYdX, but it does not present a proven fee advantage. Bybit has credible current activity but a worse published taker rate.

### Bottom Line

Your current **0.06%** floor is a useful maker-case stress level, not the honest live fee floor for a deadline-constrained Binance lane. The system is in **taker world until its own fill ledger proves otherwise**. In present production terms, taker world means **0.12%, not 0.06%**, or **0.11% with verified BNB**.

Maker qualification at $100 is technically achievable on Binance, Hyperliquid, and Bybit through Post Only semantics. Maker **completion** at bar open and bar close is not guaranteed and is exactly the unknown that matters. The strict no-cross-bar rule almost forces a taker residual close. A realistic target architecture is passive-when-safe entry, resting reduce-only TP, and taker deadline flatten, which should initially be modeled around the **8.3 to 9 bp mixed Binance scenario**, with **11 to 12 bp** used for promotion safety.

The honest research answer to the 0.02% edge problem is that the literature cannot certify your lane. Your own numbers set a demanding test: a 6 bp cost needs 8 to 11 bp gross to deliver the target; a 12 bp cost needs 14 to 17 bp gross. Your 34.5 bp oracle leaves theoretical room, but the 2%-realization prior implies only 0.69 bp net and conflicts with the 2 to 5 bp target. The only defensible resolution is walk-forward evidence under actual execution.

## Top Three Ways These Conclusions Could Be Wrong

### 1. Your Actual Account Schedule or Trade Count Differs From the Modeled One

The strongest fee conclusion uses the official regular-user schedule, but exchanges change fees and personalize them by region, VIP status, BNB setting, referral, staking, product zone, or promotion. Binance explicitly says fees can change [3], and Bybit says the logged-in account page is authoritative [4]. A live CRV promotion or a different authenticated rate could lower the floor; a regional surcharge could raise it.

There is also a denominator ambiguity in "96 trades/day." I interpreted it as **96 played bars, each with an entry and exit**, because you state `$100 per bar` and `$9,600 notional/day`. If instead 96 means 96 individual fills, there are only about 48 round trips and all daily dollar costs in the 96-bar tables halve. Resolve this with explicit names: `played_bars`, `fills`, `one_side_notional`, and `gross_filled_turnover`.

**Confidence impact:** high confidence in the rate arithmetic, medium-high confidence in the daily dollar interpretation until your ledger confirms that 96 means completed bars.

### 2. CRV Execution Is Better or Worse Than the Proxy Evidence

The empirical maker case study is live Binance BTC, not CRV. Its 54.55% observed fill share, queue-conditioned 30%-to-90% range, and adverse markouts demonstrate mechanisms, not CRV parameters [16]. Your $100 order may fill more readily because it is small, or less readily because CRV trades less frequently. The +12 second delay may avoid unstable open prints, or it may miss nearly all alpha. The 1 bp per-leg allowance may be conservative in calm periods or too small when the spread widens.

One current Bybit/OKX spread snapshot is not a distribution. Likewise, dYdX's current low activity could improve. A venue's matching engine, maker queue rules, hidden liquidity, and outages may make the schedule ranking wrong in realized PnL. Only synchronized L2, orders, fills, and markouts can settle this.

**Confidence impact:** very high confidence that fill rate is not 100%; low confidence in any numeric CRV fill fraction before the proposed trial.

### 3. The Oracle and 2%-Realization Statements May Use Incompatible Definitions

I applied 2% directly to the user-verified 0.345% net oracle and obtained 0.0069%. If "real systems land at 2% of oracle" refers to total strategy PnL, gross captured range, Sharpe, or a different opportunity denominator, that multiplication may not be the intended forecasting prior. The oracle may also embed the 0.06% fee, a particular TP, perfect side selection, or only played bars. Changing its cost assumption could change both numerator and selected opportunity set.

Market structure can also drift. The 400-day CRV sample may overrepresent one volatility regime, and 64.4% range-qualified bars may fall after deployment. Your promotion controls reduce overfitting but cannot eliminate regime change, exchange policy change, or a structural loss of edge. The published studies are mostly BTC, hourly, daily, or order-book market-making research, not exact CRV open-to-close evidence.

**Confidence impact:** high confidence in the shown arithmetic conditional on definitions; only medium confidence that the 2%-oracle heuristic is the right prior for this lane.

## References

1. *Liquidations on dYdX Chain | dYdX Help Center*. https://help.dydx.trade/en/articles/166991-maker-taker-fees
2. *Bybit Trading Fees*. https://www.bybit.com/en/announcement-info/fee-rate
3. *USDⓈ-M Futures Trading Fee Rate | Binance*. https://www.binance.com/en/fee/futureFee
4. *Bybit Trading Fee Structure - Help Center*. https://www.bybit.com/en/help-center/article/Trading-Fee-Structure
5. *Binance Futures Fee Structure & Fee Calculations | Binance Futures,Binance Fee Structure,Binance Fee Calculations*. https://www.binance.com/en/support/faq/detail/360033544231
6. *Fees*. https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees
7. *Referrals*. https://hyperliquid.gitbook.io/hyperliquid-docs/referrals
8. *Modify Order | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/Modify-Order
9. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/trade
10. *Binance Futures Launches New Listings Fee Promotion: Enjoy 0 Maker Fee and Enhanced Maker Rebates | Binance Announcements ,Binance News,Binance Futures*. https://www.binance.com/en/support/announcement/detail/06f67008a3ea4caebecc0cb266c26401
11. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/New-Order
12. *Fee Tiers*. https://docs.dydx.community/dydx/modules/governance/governance-adjustable-parameters/fee-tiers
13. *Market Simulation under Adverse Selection*. https://arxiv.org/pdf/2409.12721
14. *Rewards, Fees and Parameters – dYdX Documentation*. https://docs.dydx.xyz/concepts/trading/rewards
15. *Fill Probabilities in a Limit Order Book with State-Dependent Stochastic Order Flows*. https://arxiv.org/pdf/2403.02572
16. *The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns Trade-Off*. https://arxiv.org/pdf/2502.18625
17. *Untitled*. https://arxiv.org/pdf/2312.16190
18. *Machine Learning-Based Bitcoin Trading Under Transaction Costs: Evidence From Walk-Forward Forecasting*. https://arxiv.org/html/2606.00060v1
19. *Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1062940822000833
20. *Mind the Gaps: Short-Term Crypto Price Prediction by Payton Martin, William Line Jr., Yuxin Feng, Yunfan Yang, Sharon Zheng, Susan Qi, Beiming Zhu :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4351947
21. *High frequency momentum trading with cryptocurrencies - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0275531919308062
22. *Order flow and cryptocurrency returns - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1386418126000029
23. *302 Found*. https://developers.binance.com/docs/derivatives/usds-margined-futures/error-code
24. *API*. https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api
25. *All Trading Pairs in All Crypto Spot -  on Bybit*. https://www.bybit.com/en/markets/overview
26. *Bybit Announcement | New listing: DATAUSDT Perpetual Contract, with up to 12.5x leverage*. https://announcements.bybit.com/en/article/new-listing-datausdt-perpetual-contract-with-up-to-12-5x-leverage--art34c5cee4fca8
27. *Bybit funding rate and fee: What they are and how they work*. https://www.bybit.com/en/learn/bybit-guide/what-bybit-funding-rate-fee
28. *Arbitrage in Perpetual Contracts by Min Dai, Linfeng Li, Chen Yang :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5262988
29. *Introduction to Binance Futures Funding Rates | Binance Futures,What is funding rate,Binance Futures Funding Rates*. https://www.binance.com/en/support/faq/detail/360033525031
30. *Error Codes | Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/error-code
31. *OKX Perpetual Futures Guide*. https://www.okx.com/help/i-perpetual-swaps
32. *Intraday Return Predictability in the Cryptocurrency Markets: Momentum, Reversal, or Both by Zhuzhu Wen, Elie Bouri, Yahua Xu, Yang Zhao :: SSRN*. https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4135239_code2537556.pdf?abstractid=4080253&mirid=1
33. *Perpetual/expiry futures | Product documentation | Help Center*. https://www.okx.com/help/section/product-documentation-perpetual-contracts
34. *Crypto Scalping Strategy Backtested: 6 Months of 15-Minute Data on BTC • Coinquant*. https://www.coinquant.ai/blog/crypto-scalping-strategy-backtested-6-months-of-15-minute-data-on-btc
35. *Perpetuals*. https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals
36. *Historical data*. https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data
37. *Exploring risk and return profiles of funding rate arbitrage on CEX and DEX - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S2096720925000818
38. *Introduction | Bybit API Documentation*. https://bybit-exchange.github.io/docs/v5/intro
39. *Bybit API Documentation | Bybit API Documentation*. https://bybit-exchange.github.io/docs
40. *okx.com*. https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId=CRV-USDT-SWAP
41. *indexer.dydx.trade*. https://indexer.dydx.trade/v4/perpetualMarkets?status=ACTIVE&ticker=CRV-USD
42. *Order | Bybit API Documentation*. https://bybit-exchange.github.io/docs/v5/websocket/private/order
43. *Exchange endpoint*. https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/exchange-endpoint
44. *api.bytick.com*. https://api.bytick.com/v5/market/tickers?category=linear&symbol=CRVUSDT
45. *What Are Maker (Post Only) Order, Time in Force Order, and Iceberg Order? | ,Binance iceberg order,Binance maker post only order,binance time in force order*. https://www.binance.com/en/support/faq/detail/5d3fa5e5709f47e0b5f186b350da1655
46. *okx.com*. https://www.okx.com/api/v5/market/ticker?instId=CRV-USDT-SWAP
47. *Summary of Failed Orders in Binance Futures | Binance Futures,How to use Binance Futures,Binance Futures order failure*. https://www.binance.com/en/support/faq/detail/360039707291
48. *Place Order | Bybit API Documentation*. https://bybit-exchange.github.io/docs/v5/order/create-order
49. *Rate Limit Rules | Bybit API Documentation*. https://bybit-exchange.github.io/docs/v5/rate-limit
50. *Rate limits and user limits*. https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/rate-limits-and-user-limits
51. *OKX Fees in 2026: Full Breakdown - BitDegree.org*. https://www.bitdegree.org/crypto/tutorials/okx-fees
52. *OKX Pricing & Fees 2026: Trading, Withdrawal & Deposit Costs*. https://comparedge.com/tools/okx/pricing
53. *http://arxiv.org/pdf/1011.6402*. http://arxiv.org/pdf/1011.6402
