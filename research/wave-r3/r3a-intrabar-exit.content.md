# Intra-Bar Exit Policy for Flat-at-Close Crypto Systems

## Executive Summary

This report treats the figures in the prompt as **Project Source P0**: private, user-verified measurements from the CRVUSDT repository. No public paper can verify P0's **0.06% round-trip cost**, **0.345% net-per-bar oracle field**, **64.4% winnable-bar share**, or **0.849% average 15-minute range**. I therefore quote those figures exactly and label them as project inputs rather than attaching a misleading external citation. All claims about outside evidence carry sentence-level citations to papers, exchange documentation, or dated practitioner documentation.

- **The executable target is 0.08%-0.11% gross, not 0.02%-0.05% gross**: P0's modeled cost is `2 x (0.02% taker + 0.01% slippage) = 0.06%`. Therefore, a desired **+0.02% net** needs `0.02% + 0.06% = 0.08% gross`, while **+0.05% net** needs `0.05% + 0.06% = 0.11% gross`. On **$100 notional**, those are **$0.08-$0.11 gross** and **$0.02-$0.05 net**. A simulator that calls a 0.02%-0.05% gross move the target family is testing losses after costs, not the stated objective.

- **P0 contains an arithmetic mismatch that must be repaired before promotion**: a continuous crypto market has `24 x 60 / 15 = 96` 15-minute bars per day. Simple allocation of **+49.6%/day** over 96 bars is `49.6 / 96 = 0.5167% per bar`, not **0.345%**. Geometric equivalence is `(1.496^(1/96) - 1) x 100 = 0.4209% per bar`. Conversely, compounding **0.345%** over 96 bars gives `(1.00345^96 - 1) x 100 = 39.18%/day`. Preserve **0.345%** as the repository's explicit oracle field and preserve the **approximately 0.3% bug guard**, but do not claim that 49.6% and 0.345% are arithmetically equivalent until the denominator, play count, or aggregation convention is identified.

- **A static fixed TP is the correct control and the best first live form**: with entry at the 15-minute open, a fixed target active for the entire bar, and no competing intrabar stop, any 1-minute high above a long TP or low below a short TP proves that the price barrier was touched. High-before-low ordering does not alter that conclusion. By contrast, trailing, time-decayed, VWAP-cross, and order-flow exits depend on state changes inside the minute. TradingView says its Bar Magnifier uses lower-interval price changes for more precise fills, while its default emulator assumes an intrabar path; MultiCharts likewise emulates either Open -> High -> Low -> Close or Open -> Low -> High -> Close according to a rule rather than observation [30][28]. Static fixed TP is therefore the one form for which P0's 1-minute path reconstruction is strongest.

- **A touched price is not a maker fill**: a live Binance BTC perpetual experiment submitted **232,897** maker orders from February 12-19, 2024, of which **127,051 filled**, and another **172,800** orders from August 21-31, of which **95,998 filled** [13]. Its markouts worsened materially with queue position: in one queue state, the one-second markout was **-0.058 bp** at the front versus **-0.775 bp** at the back; in another, it was **-0.296 bp** versus **-1.157 bp** [13]. A separate Binance BTC/USDT study requires traded volume to consume queue-ahead and trade through the simulated price, expressly using a stricter rule than touch [16]. The CRV simulator needs separate `price_touched` and `order_filled` events.

- **Fill rate is not edge**: the 21-day BTC/USDT fill-model study found that fill-centric strategies lost money in every realized-volatility bucket. Ungated fill-centric trading lost **$827.7**; the best volatility gate lost **$300.6**; and the best cancellation rule still lost **$25.4** while averaging only **2.5 fills/day** [16]. Direct net-outcome prediction made **$8.0**, and a longer-context single-level version made **$21.8** with annualized Sharpe around **1.03**, but the authors explicitly did not present this as production PnL [16]. That evidence directly supports P0's insistence that `green-rate = play-rate x hit-rate`: optimize net outcome, not the prettiest conditional fill or hit statistic.

- **The early-fill reversal question has a precise answer**: if the TP is actually fully filled, the position is flat immediately. A later reversal cannot take back the booked gain, and the bar-close force order should do nothing. If the simulator merely infers a fill from a touched high or low, however, the live position can remain open until the close. The residual notional is `(1 - filled_fraction) x $100`, and the residual directional return is `(1 - filled_fraction) x direction x (close_price - TP_price) / entry_price`, less close-out cost. The risk is not "stale" after a confirmed full fill; it is stale only after an unconfirmed or partial fill.

- **The P0 range numbers do not imply a 64% profitable-bar rate**: `96 x 64.4% = 61.824` bars/day have a range of at least 0.6%, but range says neither direction nor ordering nor fillability nor net profit. Selecting **5 sure bars/day** gives `5 / 96 = 5.2083%` play-rate. Even at 100% conditional hit-rate, green-rate under P0's own product definition is only `5.2083% x 100% = 5.2083%`, not 64.4%. The 64.4% figure is a range-eligibility ceiling, not a strategy green-rate.

- **Do not import equity closing-auction conclusions into a 24/7 crypto bar boundary**: equity evidence finds lower price impact in closing auctions than continuous trading for most stocks, with Nasdaq micro-caps as an exception [14]. That mechanism depends on a real auction. Bitcoin trades 24 hours and lacks a natural opening and closing period [29]. A CRV 15-minute timestamp is a data bucket boundary, not an exchange call auction. The correct close assumption is ordinary continuous-book execution unless CRV-specific tape proves a boundary effect.

- **Evidence for a time-decayed TP is insufficient**: the search found useful evidence for time-aware exits, but no credible apples-to-apples 5-30 minute crypto-perpetual study that starts with a high TP and mechanically lowers it inside a single 15-minute bar. One intraday Market Profile study reports that a stack of trailing stops, break-even tightening, and no-progress timeouts outperformed a price-based baseline in **11 of 13 months**, with sign-test **p = 0.02** [33]. That supports testing time awareness; it does not validate the particular decay schedules proposed below.

- **Live recommendation**: run an ordinary reduce-only fixed-price TP, not a simulator-only GTX-at-touch fiction. For the pre-registered pilot, use **0.10% gross from entry**, which is **+0.04% modeled net** after P0's 0.06% cost. Permit the order to rest if nonmarketable and to execute as taker if already marketable; charge the full P0 taker-plus-slippage cost either way. At a deadline calibrated from measured API and order-update latency, cancel the TP and send a reduce-only market order for the confirmed residual quantity. Select a different level only after the full grid clears P0's **10/11 positive folds**, **t > 2.228**, **neighbor plateau**, **PBO-style <=5%**, and trial-ledger requirements.

- **Two pre-rejections**: reject **raw 15-minute OFI-triggered exits**, because P0 already measures raw OFI forecast `R2 approximately 0` and the external Nikkei evidence finds that imbalance can predict short-horizon returns without producing superior net trading profits after Reality Check and SPA controls [19]. Reject **GTX-only limit-at-close without a market fallback**, because nonexecution can violate the defining must-be-flat constraint, and both theory and empirical work treat underfill as a cost rather than a free option [5].

**Executive decision:** adopt fixed TP plus guaranteed residual market close; retain no-TP as the required benchmark; test ATR-scaled, trailing, and three pre-registered decay schedules; keep VWAP-cross exploratory; reject raw OFI and maker-only terminal close. Confidence is **high** on execution architecture, **medium** on fixed TP as the best first form, and **low** on the winning numerical TP level until the CRV walk-forward and live queue audit are complete.

## The 0.06% Cost Floor Defines the Feasible TP Band

### 1. The project constraints, without abstraction

P0 defines a very specific contract. The instrument is **CRVUSDT perpetual**, the decision lane is one **15-minute bar**, entry occurs at the **bar open**, and the position exits either through an intrabar TP or a mandatory close. It never survives into the next bar. Current paper size is **$100 notional per played bar**. Demo fills behave like taker fills, even when the user interface presents a limit or GTX-like order.

That last sentence determines the accounting. P0's conservative cost is:

1. Entry taker fee: **0.02%**.
2. Entry slippage: **0.01%**.
3. Exit taker fee: **0.02%**.
4. Exit slippage: **0.01%**.
5. Total: `0.02 + 0.01 + 0.02 + 0.01 = 0.06%`.

Equivalently:

`2 x (0.02% + 0.01%) = 2 x 0.03% = 0.06%`.

On $100 notional:

`$100 x 0.0006 = $0.06`.

That $0.06 is paid for every played bar under the modeled worst case, whether the gross price move is favorable, flat, or adverse. Demo commissions observed between **0.011% and 0.02% per side** do not justify lowering the model because the fill semantics and fee display are inconsistent. Binance's public documentation and studies also show why maker labels alone are inadequate: actual passive execution depends on queue consumption, and ordinary market orders face spread and slippage [16][23].

The target conversion is therefore:

| Desired net return | Modeled round-trip cost | Required gross capture | Dollars gross on $100 | Dollars net on $100 |
|---:|---:|---:|---:|---:|
| 0.00% | 0.06% | 0.06% | $0.06 | $0.00 |
| +0.01% | 0.06% | 0.07% | $0.07 | $0.01 |
| +0.02% | 0.06% | **0.08%** | **$0.08** | **$0.02** |
| +0.03% | 0.06% | **0.09%** | **$0.09** | **$0.03** |
| +0.04% | 0.06% | **0.10%** | **$0.10** | **$0.04** |
| +0.05% | 0.06% | **0.11%** | **$0.11** | **$0.05** |
| +0.06% | 0.06% | 0.12% | $0.12 | $0.06 |

The actionable implication is simple: **0.08%-0.11% gross is the central fixed-TP band**. Levels below 0.06% are structurally negative after the modeled cost even if every TP fills. The 0.06% and 0.07% levels still belong in the research grid as break-even and one-basis-point diagnostics, but they are not credible production targets unless realized costs fall and remain lower in audited live fills.

### 2. Range capacity is not directional capture

P0 reports an average 15-minute high-low range of **0.849%** and median of **0.765%**. Relative to those ranges, the honest gross target band occupies:

For the average range:

- Lower target: `0.08 / 0.849 x 100 = 9.423%` of average range.
- Upper target: `0.11 / 0.849 x 100 = 12.956%` of average range.

For the median range:

- Lower target: `0.08 / 0.765 x 100 = 10.458%` of median range.
- Upper target: `0.11 / 0.765 x 100 = 14.379%` of median range.

Those ratios make the gross barrier look small relative to full-bar range, but that observation is not a profitability proof. A long can experience its low first, finish below the open, or touch the target without filling the resting sell order. A short has the symmetric problem. A full high-low range is an ex-post two-sided envelope, while the strategy needs one-sided excursion from the entry after costs. Maximum adverse excursion research emphasizes that excursion is measured from the entry and that the exit rule defines the time horizon over which the path is meaningful [34]. It also reports that winners often have smaller MAE than losers, but each trading method has its own excursion pattern [34]. P0 should therefore compute MFE and MAE by direction, entry regime, and exit policy rather than treating 0.849% as available capture.

The **64.4%** range-eligibility statistic requires the same discipline. There are 96 bars/day, so:

`96 x 0.644 = 61.824` bars/day with range at least 0.6% on average.

This does not say 61.824 bars are predictable. It does not say the favorable excursion from the open is 0.6%. It does not say the target fills. It only says the ex-post high-low envelope passed 0.6%.

If the classifier plays 5 "sure" bars/day:

`play-rate = 5 / 96 = 0.0520833 = 5.2083%`.

At a perfect 100% conditional hit-rate:

`green-rate = play-rate x hit-rate`

`= 5.2083% x 100%`

`= 5.2083%`.

At 80% conditional hit-rate:

`green-rate = 5.2083% x 80% = 4.1667%`.

This is precisely why P0's decomposition is valuable. A dashboard that displays "100% winners" on five trades but suppresses the 5.2083% participation rate is optimizing a marketing statistic. The report should always display `played bars / eligible bars / total bars`, conditional hit-rate, green-rate over all bars, mean net per played bar, mean net per calendar bar, and dollars per day at the fixed $100 notional.

### 3. The oracle field and the aggregation mismatch

P0 supplies both **+49.6%/day** and **approximately +0.345% net per bar** as a fee- and funding-corrected perfect-hindsight oracle. The arithmetic does not reconcile under one trade per 15-minute bar.

Simple arithmetic:

`bars/day = 24 hours x 4 bars/hour = 96`.

`49.6% / 96 = 0.5166667% per bar`.

Geometric arithmetic:

`r = 1.496^(1/96) - 1`.

`r = 0.004209 approximately`.

`r x 100 = 0.4209% per bar`.

Reverse check on 0.345%:

`(1 + 0.00345)^96 - 1 = 0.3918 approximately`.

So 0.345% compounded for 96 bars corresponds to roughly **39.18%/day**, not 49.6%.

Possible explanations include an oracle denominator based only on played sides, more than one oracle action per bar, averaging before summing, a non-$100 capital denominator, or mixing simple and compounded returns. None should be guessed. The build should preserve both raw fields, add an explicit `oracle_aggregation_method`, and fail unit tests if displayed daily and per-bar figures do not reproduce one another.

P0's "real systems land around 2% of oracle" prior also has two numerical interpretations:

- Per-bar interpretation: `0.345% x 0.02 = 0.0069%`, or **0.69 bp net per bar**.
- Daily interpretation: `49.6% x 0.02 = 0.992% net per day`.

Those are not necessarily inconsistent if the system is selective, but they show why the denominator matters. The desired **+0.02%-0.05% net per played bar** is **2.90x to 7.25x** the 0.0069% all-bar two-percent-oracle prior:

`0.02 / 0.0069 = 2.8986`.

`0.05 / 0.0069 = 7.2464`.

That can be plausible only if favorable-structure selection concentrates edge while reducing play-rate. It cannot be sold as a 96-bars/day expectation.

### 4. Data-count checks

P0's bar counts are internally consistent:

- `400 days x 24 hours/day x 4 bars/hour = 38,400` 15-minute bars.
- `400 days x 24 hours/day x 60 minutes/hour = 576,000` 1-minute bars.

Binance's kline documentation identifies candles by their open time, which supports P0's openTime-anchored join convention [24]. It does not encode whether the high occurred before the low, nor does it contain queue position or a maker fill event. That distinction is central to Sections 4 and 5.

### Skeptic check: three ways this section could be wrong

1. **P0's 0.06% cost may be too high or too low for real CRVUSDT.** At $100, market impact may be negligible, but spread, fee tier, and volatile-bar slippage can exceed or undercut the fixed one-basis-point assumption. The remedy is not to choose a friendlier number; it is to publish realized entry and exit shortfall distributions by exit form.
2. **The $100 denominator may not be the capital denominator used by the 49.6% oracle.** That could explain part of the daily/per-bar mismatch. The report flags the mismatch rather than declaring either field false.
3. **Range fractions may shift by regime.** The supplied 0.849% average and 0.765% median cover the available tape, but CRV volatility, tick size, and liquidity can change. ATR scaling is included partly to test this failure mode.

**Section decision:** lock the cost conversion and denominator checks before any exit comparison. A policy that cannot beat 0.06% with auditable fills is not an edge, regardless of green-rate.

## Seven Exit Forms: Hit Rate Versus Expectancy

### Evidence boundary before the census

There is no single published experiment that holds entry, asset, sample, fee model, and 15-minute horizon constant while comparing every requested exit. The relevant literature is fragmented. The strongest short-horizon equity item is a **5-minute ORB** study of more than **7,000 US stocks from 2016-2023**; its top-20 "Stocks in Play" portfolio reports over **1,600% total net performance**, Sharpe **2.81**, and annualized alpha **36%**, versus **198%** for passive S&P 500 exposure [17]. Those headline figures support the value of conditioning on active names, but the available source does not report the exact TP comparison needed here.

A longer crude-oil ORB study uses March 30, 1983 through January 26, 2011. Its full sample finds strong ORB results, but splitting it into three subperiods shows that the result is not stable and is largely driven by the most recent, most volatile period [18]. That is a direct warning against choosing a CRV exit from one aggregate result.

On the negative side, a Nikkei 225 intraday study uses order-book and transaction data from September 1, 2006 through August 31, 2007 [19]. Order-flow and order-book imbalances predict short-horizon returns for more than half the stocks, but no tested strategy beats buy-and-hold after the study applies White's Reality Check and Hansen's SPA test; the authors identify nonexecution and picking-off as too costly for the limit-order rules [19]. Predictability, hit-rate, and realizable expectancy are different objects.

The census below therefore separates three columns: mechanical tradeoff expected in P0's architecture, what the outside evidence actually supports, and what remains unknown on CRV.

### Exit-form comparison matrix

| Exit form | Exact P0 implementation | Expected hit-rate shape | Expected mean-net shape | Path/fill burden | Evidence status | Recommendation |
|---|---|---|---|---|---|---|
| Fixed gross TP | Barrier from entry, active whole bar; force-close residual | Highest at low barriers; declines as target rises | Hump-shaped: low levels lose to costs, middle can optimize, high levels preserve tails but rarely hit | Static touch is reconstructable from 1m OHLC; maker fill still uncertain | Strong execution logic, indirect performance evidence | **Primary control and first live form** |
| Fixed ATR fraction | `max(cost floor, k x lagged ATR%)` | More stable across volatility regimes than fixed bps if ATR is predictive | Can improve regime robustness; can also widen targets exactly when reversals increase | Static within bar if ATR is lagged | Conceptually supported, CRV result unknown | **Primary research family** |
| Trailing exit | Activate after MFE threshold, then exit on giveback | Usually below tiny fixed-TP hit-rate; can guarantee green only if activation minus trail exceeds cost | Better chance of retaining large trends; vulnerable to wick-outs and path ambiguity | Requires high-before-low order inside minute and realistic stop execution | General exit evidence, weak direct 15m comparison | **Secondary, tick-replay only** |
| Time-decayed TP | High target minutes 0-5, lower 5-10, lowest 10-15 | Designed to raise late hit-rate | Sacrifices late payoff to avoid no-progress close; cancellation/crossing costs can erase benefit | Target changes make within-minute timing material | No direct 5-30m crypto-perp validation found | **Exploratory only** |
| VWAP-cross | Exit on adverse cross of cumulative in-bar VWAP, subject to profit floor | State-dependent, not monotonic in target | Can help chop/reversion, can truncate trends | Needs causal cumulative volume and crossing order | VWAP evidence is execution-benchmark literature, not exit alpha | **Exploratory negative-control family** |
| Order-flow-triggered | Exit on adverse flow or book imbalance | Can appear high in-sample because it reacts frequently | Often loses after costs, nonexecution, and selection | Needs trades/L2, not 1m klines | P0 raw OFI dead; Nikkei net evidence negative | **Pre-reject raw 15m OFI** |
| None, open-to-close | Always exit at close | Hit-rate equals probability close return exceeds cost | Preserves all favorable close tails and all adverse tails; lowest execution complexity | No intrabar ambiguity; close slippage remains | Essential benchmark | **Mandatory benchmark, viable fallback** |

The table's expected shapes are hypotheses for P0, not imported return forecasts. Each must be tested on the same entries and folds.

### 1. Fixed gross TP: maximize transparent hit-rate, then pay for the cap

For a long entered at price `P0`, a fixed gross target `g` is:

`TP_long = P0 x (1 + g)`.

For a short:

`TP_short = P0 x (1 - g)`.

With cost `c = 0.0006`, a filled target has modeled net return:

`r_net = g - c`.

At `g = 0.0010`:

`r_net = 0.0010 - 0.0006 = 0.0004 = 0.04%`.

This is the cleanest mapping between hit-rate and payout. Lowering `g` weakly increases the number of price touches, because every path that touches a higher barrier must have crossed every lower barrier first. That monotonicity applies to price touch, not necessarily maker fill: queue position and traded volume can cause a lower posted limit to remain unfilled or partially filled.

Mean net per played bar is not monotonic. At very small `g`, hits rise but the 0.06% cost consumes the prize. At very large `g`, each hit pays more but most bars reach the forced close instead. Between them is an empirical optimum that depends on the joint distribution of MFE and close returns, not on average range alone.

Fixed TP also caps the right tail. If a long target fills at +0.10% and the bar later closes +0.60%, the policy earns the modeled +0.04% net rather than roughly +0.54% net. That is not execution loss; it is the insurance premium paid for a higher hit-rate and lower exposure duration. Conversely, if the bar later reverses to -0.40%, the confirmed TP fill preserves +0.04% net. The exit census must therefore report both the count of reversals saved and the continuation upside surrendered.

The empirical maker literature makes this continuation cost concrete. On Binance BTC perpetual, orders with negative subsequent five-second returns were much more likely to fill, while positive-return orders were less likely; average expected return was around **-0.8 bp**, or **-0.3 bp after maker rebate** [13]. For a take-profit seller, a negative post-fill price move is beneficial markout, while a positive post-fill move is foregone upside. The sign of "adverse selection" depends on whether the resting order opens inventory or closes it, so P0 should report markout from the exit's perspective rather than importing market-maker labels mechanically.

**Tradeoff verdict:** among executable exits, fixed TP should produce the most interpretable rise in conditional hit-rate as the target falls. It does not necessarily maximize expectancy, because it both caps winners and invites cost-floor optimization.

### 2. ATR-fraction TP: normalize opportunity, but never let volatility erase the fee floor

Define lagged ATR in percentage terms using only completed 15-minute bars:

`ATRpct_t = ATR_t / close_(t-1)`.

Then:

`g_t = max(g_min, k x ATRpct_t)`.

The target must be frozen at entry. Recomputing ATR or the target during the bar turns a static barrier into a path-dependent decay or expansion rule and reintroduces sequence ambiguity.

The attraction is regime normalization. A fixed +0.10% gross target consumes a larger share of a quiet bar's opportunity than a volatile bar's. An ATR fraction can hold the target at a more comparable position in each conditional excursion distribution. The danger is procyclicality: after a volatility burst, lagged ATR widens the TP, potentially reducing hits just as liquidity worsens; after a quiet period, it can place the target too close to the 0.06% cost floor.

P0 must therefore impose a gross floor. For example, with `g_min = 0.08%`, a 10% ATR fraction cannot produce a target below the +0.02% honest net boundary. A separate diagnostic floor of 0.06% can measure whether lower-cost live fills would matter, but it should not be promoted under the current accounting.

Maximum adverse excursion work says every method has a unique pattern of adverse moves and that MAE is recorded together with net profit or loss [34]. That supports policy-specific normalization but does not prove ATR is optimal. The correct test is whether ATR scaling creates a walk-forward plateau across adjacent `k`, not whether one coefficient peaks in-sample.

**Tradeoff verdict:** relative to fixed bps, ATR TP may sacrifice some hit-rate in volatile bars and gain it in quiet bars. Its intended benefit is stable expectancy across regimes, not a universally higher headline win rate.

### 3. Trailing exit: exchange some hit-rate for uncapped favorable excursion

A trailing exit needs at least two parameters:

- Activation `a`: favorable excursion required before trailing begins.
- Giveback `d`: distance behind the best price after activation.

Ignoring gap and extra stop slippage, the minimum gross locked return after activation is `a - d`. The minimum modeled net is:

`r_min_net = a - d - 0.06%`.

Examples:

| Activation | Giveback | Gross floor after activation | Modeled net floor |
|---:|---:|---:|---:|
| 0.10% | 0.02% | 0.08% | +0.02% |
| 0.12% | 0.04% | 0.08% | +0.02% |
| 0.14% | 0.04% | 0.10% | +0.04% |
| 0.16% | 0.06% | 0.10% | +0.04% |
| 0.20% | 0.08% | 0.12% | +0.06% |

These are pre-slippage floors, not guarantees. A market stop can fill below its trigger, and a stop-limit can fail. Nonetheless, the arithmetic prevents a common design error: calling a trade "protected green" when activation minus giveback does not clear 0.06%.

Trailing preserves some trends that fixed TP truncates. Its cost is that a path must first reach activation and then reverse enough to trigger. A bar that reaches +0.09% and closes +0.07% would hit a fixed 0.08% target but never activate a 0.10% trail. Thus a tight fixed TP normally wins the conditional hit-rate contest. A trail can win mean net if the extra captured tail offsets missed small wins and stop slippage.

The external evidence is suggestive but not directly portable. A 2026 study replays more than **900 historical crypto-agent trades** under alternative stop-loss and take-profit policies [26]. Its premise is that exit rules are often inherited or chosen heuristically, and poor choices can cause delayed loss cutting or premature profit erosion [26]. That supports the replay design, not any CRV parameter. A 2024 NASDAQ dynamic-stop study uses daily OHLCV rather than 15-minute perp data, so its result cannot resolve intraminute trailing behavior [2].

**Tradeoff verdict:** trailing is the most plausible form for higher mean winner and lower fixed-cap regret, but it is not the likely hit-rate maximizer. It belongs behind event-order validation, not in the first 1-minute-only promotion wave.

### 4. Time-decayed TP: deliberately buy late hit-rate with lower late payout

A decayed target starts high to capture early momentum, then lowers as the force-close deadline approaches. A three-stage schedule might be:

`g(m) = 0.18% for minutes 0-5`

`g(m) = 0.14% for minutes 5-10`

`g(m) = 0.09% for minutes 10-14`

`force market close at deadline`.

Mechanically, every downward target revision makes additional paths eligible to hit. Conditional hit-rate should therefore rise relative to keeping the original 0.18% barrier. Mean payout on those late fills falls. The policy is economically sensible only when the conditional expected close improvement after the revision is smaller than the benefit of locking the reduced target, net of cancel-replace cost and selection.

Three execution edge cases matter:

1. **Target revision through the market.** If a long sell target drops below the current best bid, it becomes marketable. An ordinary limit can execute as taker; a true post-only order should reject or cancel rather than take. A backtest that books a maker fill at the revised target is internally contradictory.
2. **Cancel-replace gap.** The old order may fill while cancellation is in flight, or the new order may arrive after the price has moved. Order IDs, cumulative filled quantity, and exchange timestamps must resolve the race.
3. **Minute-boundary ambiguity.** If the 1-minute high exceeds the old target but only after the scheduled target change, OHLC alone cannot tell whether the old or new target was active at touch. A pessimistic tie-break should assign the less favorable executable outcome, but the ambiguity count must be reported.

The closest outside evidence is a time-aware exit stack that combines trailing stops, break-even tightening, and no-progress timeouts. It outperforms its price-based baseline in 11 of 13 months, with sign-test p = 0.02 [33]. That is meaningful evidence that elapsed time can contain exit information. It is not evidence that a monotone target ladder is optimal, nor that the exact CRV schedules below will survive cost.

**Tradeoff verdict:** this form is expressly designed to increase late hit-rate while reducing mean payoff per late hit. Because direct 5-30 minute crypto-perp validation was not found, treat it as a tightly limited experimental family, not as a literature-backed default.

### 5. VWAP-cross: a state exit, not a conventional TP

Causal in-bar VWAP at event or minute `j` is:

`VWAP_j = sum(price_i x volume_i, i <= j) / sum(volume_i, i <= j)`.

A long adverse-cross rule exits when price crosses from above to below cumulative VWAP; a short does the reverse. It must use only volume and price observed by that moment. Full-bar VWAP is look-ahead if used before the bar ends.

The strongest primary VWAP source found studies optimal execution relative to a VWAP benchmark from the perspective of a risk-averse broker. Its objective is mean-variance minimization of slippage with quadratic transaction costs [15]. That is not evidence that crossing VWAP predicts a profitable 15-minute exit. Using VWAP as a benchmark and using it as alpha are different claims.

For P0, an unrestricted VWAP cross could exit at a gross loss and therefore is not a TP. To keep it in the requested TP census, gate it:

- Do not arm before minute 5.
- Require MFE to have exceeded a threshold.
- Require current executable gross return to exceed at least 0.08% for the honest +0.02% net floor.
- Exit on the first adverse causal VWAP cross after those conditions.

This behaves like a structure-sensitive trail. In choppy mean-reverting bars, it may convert favorable excursion into a small win. In trend bars, frequent crossings near the average can exit too early. It can raise hit-rate only by converting some eventual losers or low closes; it can lower mean by surrendering trend continuation.

**Tradeoff verdict:** VWAP-cross is not supported as a standalone alpha exit by the VWAP execution literature. Include it as an exploratory structural exit and require it to beat both fixed TP and no-TP on identical entries.

### 6. Order-flow-triggered exit: predictive does not mean profitable

P0 already has decisive local evidence: raw OFI at 15 minutes and above has forecast `R2 approximately 0`. That is enough to reject repackaging the same feature as a new exit. P0 also reports that 5-minute pattern families failed under **0.1% round-trip fees** and that 1-hour `wr14` Williams %R became **-14.64%** under honest next-open fills. Those failures should remain in the trial ledger because deleting them would understate strategy selection.

Outside evidence reinforces the distinction. The Nikkei study finds that order-flow and order-book imbalances can predict short-horizon returns for more than half the stocks [19]. Yet price-based and imbalance-based strategies underperform buy-and-hold, and limit-order versions are hurt by nonexecution and picking-off [19]. The study explicitly uses White's Reality Check and Hansen's SPA to address data snooping [19].

A richer event-level model can still differ from P0's dead raw OFI. The live Binance experiment's profitable reversal model uses **173 observable features** and a fill-probability threshold above **80%**; reversals are only about **15%** of orders [13]. At a 0.24 decision threshold, its balanced-inventory logistic model averages **+0.71 bp** with Sharpe **+11.97**, versus **-0.44 bp** and Sharpe **-109.00** for naive market making [13]. That does not revive raw 15-minute OFI. It shows that a future event-level queue-and-markout model would be a different research lane with different data.

**Tradeoff verdict:** a reactive flow exit may manufacture a high hit-rate by exiting frequently, but P0 and the external literature offer no basis for positive 15-minute net expectancy. Pre-reject the raw form.

### 7. No TP: the indispensable baseline

The pure open-to-close policy is:

`exit_price = executable market price at the force-close deadline`.

Its hit-rate is the share of played bars whose signed open-to-close move exceeds 0.06%. It does not lock intrabar reversals, but it does preserve every favorable close tail. It has no intrabar target-selection trials, no target queue, no cancel-replace race, and no high-before-low ambiguity. That simplicity is valuable because it tells the team whether an exit adds value or merely reshapes outcomes.

The ORB evidence is particularly relevant. The crude-oil study finds strong full-sample intraday trending but unstable subperiod results [18]. On trend-dominant regimes, no-TP may beat small fixed targets by retaining continuation. On reversal regimes, fixed TP can dominate by monetizing MFE. The result must be regime-conditional and walk-forward.

**Tradeoff verdict:** no-TP is unlikely to maximize green-rate, but it may maximize expectancy in persistent bars and will minimize model risk. It must never be omitted from the final paired comparison.

### Skeptic check: three ways this section could be wrong

1. **Entry and exit interact.** A fixed TP that is best for one entry classifier may be poor for another. Holding entries constant identifies exit value for the current lane, not a universal exit ranking.
2. **Published analogues are not CRVUSDT.** The ORB papers cover equities and crude oil; the stop study covers monthly crypto portfolios; VWAP research concerns execution. The report uses them to identify mechanisms and failure modes, not to import returns.
3. **Hit-rate ordering can reverse after fill realism.** A close target has more touches, but if it sits behind a deep queue or is repeatedly post-only rejected, its confirmed fill-rate can be lower than a more marketable policy.

**Section decision:** fixed and no-TP are the primary pair. ATR is the main robustness family. Trailing and decay are secondary. VWAP is exploratory. Raw OFI is rejected.

## A Resting TP Is a Queue Claim, Not a Touch

### 1. Price barrier, executable order, and accounting event

The simulator should distinguish four events:

1. `barrier_touched`: market data reach or pass the TP price.
2. `order_marketable`: the limit would cross the opposite best quote.
3. `order_filled`: the venue confirms executed quantity.
4. `position_flat`: cumulative confirmed exit quantity equals the position.

A kline can establish the first for a static target. It cannot establish the third. A resting sell TP at 1.0010 times entry can be touched by last trade while the strategy remains behind other sellers at that price. It can fill partially. The observed high can come from a tiny trade that does not consume queue-ahead. It can also fill at a better price if marketable, but then it is not a passive maker outcome.

Moallemi and Yuan's queue model uses NASDAQ ITCH market-by-order data, reconstructing postings, trades, cancellations, and individual queue positions under price-time priority [12]. In its BAC calibration, regular tail-of-queue orders have model fill probability **0.62** and simulated fill probability **0.60**, while measured adverse selection is **0.57 ticks** in both model and simulation [12]. Across nine liquid US symbols or ETFs, regular-order values range from **-0.03 to +0.14 ticks**, while front-of-queue touch-order values range from **+0.03 to +0.36 ticks** [12]. The exact numbers are equity-specific, but the lesson is venue-generic: queue position has economic value and touch is not fill.

The live Binance perp experiment is even closer. Continuous quoting from February 12-19, 2024 submits 232,897 minimum-size maker orders and fills 127,051 [13]. Periodic quoting from August 21-31 submits one bid and one ask every 10 seconds, totaling 172,800 orders with 95,998 fills [13]. With a one-tick spread and balanced queues, its no-cancellation orders fill about **50%**, while inferred orders from other participants fill below **2%** [13]. The difference illustrates how placement, cancellation policy, and sample definition can dominate a naive price-touch rate.

### 2. Adverse selection and the TP-specific sign

The Glosten framework models the spread partly as compensation for informed order flow. A Kraken Bitcoin study estimates a Glosten electronic-book model using **92,804,000 trades** and **18,943,200 limit orders** collected in early August 2020 [3]. Its alpha estimate, representing information content, ranges from **0.325 to 0.782** across samples and averages **0.53683**; the study concludes that trade informativeness is a major driver of Bitcoin liquidity [3]. These are not CRV TP markouts, but they reject the premise that crypto limit fills are random, costless events.

For a conventional maker opening a long with a resting bid, adverse selection means the bid fills when selling pressure continues and the price moves lower. For a long position's sell TP, the economic sign differs:

- If the sell TP fills and price continues higher, the exit suffers negative opportunity-cost markout. The trade is green, but the policy capped a larger winner.
- If the sell TP fills and price reverses lower, the exit enjoys favorable markout. The fixed TP did exactly what it was designed to do.
- If price touches but the sell TP does not fill, then reverses lower, the strategy retains the position and may force-close at a loss. This is the most dangerous touch-fill error.
- If price touches but does not fill and continues higher, the strategy may later fill or close better; the initial nonfill is not necessarily harmful.

The live Binance results quantify the queue component. For a large near-side and small opposite-side queue, the average one-second markout is -0.058 bp at the front and -0.775 bp at the back. For large queues on both sides, it is -0.296 bp at the front and -1.157 bp at the back [13]. Orders with negative subsequent five-second returns are much more likely to fill than orders with positive returns [13]. Thus `P(fill | future path)` is not constant.

For P0, the required empirical object is not generic maker toxicity. It is:

`TP markout_h = direction_exit x (mid_(fill+h) - fill_price) / entry_price`.

For a long's sell exit, define positive exit markout as `fill_price - future_mid`; for a short's buy exit, define it as `future_mid - fill_price`. Report at 1 second, 5 seconds, 60 seconds, and bar close. That convention makes a post-fill reversal favorable and continuation unfavorable, which matches the exit's purpose.

### 3. If the TP fills early and the bar reverses, is the green bar stale?

**Confirmed full fill:** no. Suppose a $100 long enters at 1.0000, the ordinary limit TP fills fully at 1.0010, and modeled round-trip cost is 0.06%. Gross return is 0.10%, modeled net is:

`0.10% - 0.06% = +0.04%`.

Dollar net is:

`$100 x 0.0004 = $0.04`.

If price closes at 0.9960, the position has already been zero since the fill. The force-close should query or track confirmed position and submit zero residual. The +$0.04 is not stale.

**Touch without fill:** yes, the simulator's green label is stale. If the live order fills zero and price closes at 0.9960, approximate gross open-to-close return is -0.40%; after 0.06% modeled round-trip cost, net is -0.46%, or -$0.46 on $100. The touch-fill simulator reports +$0.04, creating a **$0.50 per-trade discrepancy** in this example.

**Partial fill:** residual exposure is linear in unfilled quantity before nonlinear impact. Let `f` be filled fraction. Then:

`filled_notional = f x $100`.

`residual_notional = (1 - f) x $100`.

If `f = 0.40`:

`filled_notional = $40`.

`residual_notional = $60`.

The filled $40 books the target outcome. The remaining $60 follows the market until force-close. Total PnL is:

`PnL_total = f x PnL_TP_full_size + (1 - f) x PnL_force_close_full_size - extra_order_costs`.

The build must never mark `bar_green = true` from `price_touched` alone. It should mark green only from aggregate confirmed PnL after the residual close.

### 4. Fill-centric optimization is a known failure mode

The April 2026 BTC/USDT study uses 21 Binance spot trading days with 100 ms L2 updates and tick trades. It evaluates synthetic orders at one-second decision times over 60, 300, and 600 seconds [16]. Exponential fill curves achieve `R2 > 0.999`, and feature classifiers reach out-of-sample AUC around **0.87** [16]. Those impressive prediction metrics do not produce a profitable strategy.

Fill-centric strategies lose in every realized-volatility bucket. Ungated loss is $827.7; best gated loss is $300.6; best cancellation loss is $25.4 at only 2.5 fills/day [16]. The direct net-outcome model improves to +$8.0, while the longer-context single-level model reaches +$21.8 and Sharpe around 1.03. A multi-level version loses $86.2 [16]. Two of three volatility-regime conclusions reverse over six out-of-sample days [16].

The implication for P0 is exact: do not optimize TP fill-rate, touch-rate, or green-rate independently. The objective should be net PnL after entry cost, exit cost, partial fills, adverse selection, and forced residual liquidation. Report fill statistics as diagnostics.

### 5. The maker/taker accounting matrix

| TP state | Real execution | Fee/slippage treatment under P0 | Position after event | Simulator action |
|---|---|---|---|---|
| Limit rests, never touched | No fill | No TP exit cost yet | Full residual | Force-close full size |
| Price touches, queue not consumed | No fill | No TP exit cost yet | Full residual | Do not book TP; force-close |
| Partial passive fill | Maker or venue-specific | P0 conservative taker cost unless audited otherwise | Partial residual | Carry residual; close only remainder |
| Full passive fill | Maker or venue-specific | P0 conservative taker cost in primary results | Flat | Cancel force-close |
| Limit is marketable | Taker execution or post-only rejection | Taker cost if executed | Filled or residual after partial | Trust venue update, not label |
| GTX rejects because it would cross | No fill | No exit cost | Full residual | Replace according to policy |
| Cancel and fill race | Possibly fill during cancel | Charge actual confirmed executions | Quantity uncertain until update | Reconcile cumulative filled quantity before close |

The primary backtest should keep the 0.06% cost on all completed trades so that maker rebates cannot manufacture edge. A secondary attribution report can show actual maker/taker fees from live fills. Promotion must depend on the conservative column until enough CRV venue data support a revised cost floor.

### Skeptic check: three ways this section could be wrong

1. **BTC maker evidence may overstate or understate CRV toxicity.** BTC's one-tick spread, deep queues, and institutional competition differ from CRV. The evidence proves the mechanism, not the CRV coefficient.
2. **A TP queue may behave better than a market-making entry queue.** Closing inventory reverses the economic sign of post-fill markout. That is why the report asks for exit-perspective markouts rather than directly importing -0.8 bp.
3. **At $100, queue-ahead may matter more than size but less than latency.** Minimum order size and price-time priority can make a tiny order easy to fill once its turn arrives, yet poor connectivity can repeatedly lose queue rank. Only order-level logs settle this.

**Section decision:** a price touch is a signal, not an execution. Build and promote on confirmed or queue-modeled fills, with full residual exposure carried to close.

## One-Minute Reconstruction Is Exact Only for Static Barriers

### 1. What 1-minute klines preserve and destroy

A 1-minute OHLCV record preserves open, high, low, close, and aggregate volume. It destroys the sequence of trades, quote states, high-before-low ordering, queue consumption, and the exact timestamp of a barrier crossing inside the minute. TradingView's documentation illustrates the consequence: without Bar Magnifier, its emulator assumes open -> low -> high -> close in the example; with lower-timeframe inspection, entry and exit can occur in the same chart bar [30]. MultiCharts chooses Open -> High -> Low -> Close if the open is closer to the high and the opposite order if closer to the low [28]. These are deterministic conventions, not observed paths.

P0 improves substantially on a 15-minute-only backtest by using 15 constituent 1-minute bars. It narrows uncertainty from a full 15-minute interval to individual minutes. The remaining question is which exit forms require more than a one-minute envelope.

### 2. Static fixed TP needs no high-low tie-break when it is the only intrabar exit

For a long entered at the 15-minute open with fixed target `T` active immediately and continuously:

`TP_touched = any(one_minute_high >= T)`.

For a short:

`TP_touched = any(one_minute_low <= T)`.

If there is no competing stop, no delayed activation, and no target change, it does not matter whether the minute traveled open -> low -> high -> close or open -> high -> low -> close. Both paths cross the fixed one-sided barrier. The final minute is no exception: a recorded high above the long target occurred at or before the one-minute close.

Therefore, P0's "pessimistic within-minute tie-break" has **zero price-touch effect for the pure fixed-TP-versus-bar-close policy**, except for implementation details such as whether the TP becomes active after the entry acknowledgment rather than exactly at the open, or whether another exit competes. This is an important simplification. Do not charge fixed TP an ambiguity penalty that belongs to more complex forms.

It still has execution uncertainty. A high above the target proves trading at or above some price representation, not that P0's queue was consumed. That belongs to the maker section, not the path section.

### 3. Which forms are genuinely ambiguous

**Trailing:** Suppose a long minute has high +0.20% and low +0.05% relative to entry. A trail activates at +0.14% and stops at 0.10%. If high occurs first, activation followed by the low can exit. If low occurs first and high occurs near minute end, no exit occurs during that minute. OHLC cannot decide.

**Time decay:** Suppose the target drops from 0.14% to 0.09% at second 300, and the containing one-minute high is 0.12%. The bar proves the lower target was reachable sometime, but not whether it occurred before or after the target revision.

**VWAP cross:** Minute OHLCV cannot reconstruct the trade-by-trade cumulative numerator `sum(price x volume)`. Approximating each minute with typical price can miss the order and timing of a cross.

**Order flow:** Aggregate minute volume does not identify buyer-initiated versus seller-initiated trades, much less queue changes. A kline-only OFI exit is not the same object as event-level OFI.

**Competing TP and stop:** If both barriers lie inside one minute, the first hit decides PnL. High-low order is indispensable.

**Entry latency:** If the market crosses the target inside the opening minute before the entry fill and TP acknowledgment, the theoretical touch is not executable. Tick-level order timestamps are needed.

### 4. Brownian bridge is a sensitivity model, not recovered truth

Barrier-option methods use a Brownian bridge to estimate whether a continuous path crossed a barrier between sampled endpoints. The cited lecture notes describe multiplying the payoff by the conditional probability that the continuous path did not hit the barrier between sampled prices [4]. This can correct discrete-monitoring bias under a diffusion model. It cannot reveal the actual high-low order of a historical minute.

For log prices with constant variance, the familiar bridge crossing probability depends on start, end, barrier distance, variance, and interval length. Its usefulness here is to generate a probabilistic sensitivity result for ambiguous minutes. Its weaknesses are material: crypto returns jump, volatility is time-varying, trades are discrete, bid-ask bounce matters at tiny levels, and conditioning on observed high and low differs from conditioning only on endpoints. The primary result should remain pessimistic and deterministic; bridge-weighted results can be a secondary sensitivity band.

### 5. What can and cannot be inferred about 1-minute range from P0's 0.849%

Without the actual 1-minute range distribution, the frequency of ambiguous minutes is **unknown**. It cannot be recovered from the average 15-minute range alone. Two rigorous inequalities and one heuristic are still useful.

For each 15-minute bar, the full range cannot exceed the sum of its 15 one-minute ranges. Therefore:

`mean 15m range <= 15 x mean 1m range`.

So:

`mean 1m range >= 0.849% / 15 = 0.0566%`.

Also, each constituent one-minute range cannot exceed its containing 15-minute range, giving only the loose upper relation:

`mean 1m range <= mean containing 15m range = 0.849%`.

Thus the average-based rigorous interval is **0.0566%-0.849%**, far too broad to estimate flip frequency.

A Brownian square-root-of-time heuristic gives:

`0.849% / sqrt(15) = 0.2192%`.

Using the median analog:

`0.765% / sqrt(15) = 0.1975%`.

Under that heuristic, the honest gross barriers are:

- `0.08 / 0.2192 = 36.50%` of the rough average 1-minute range.
- `0.11 / 0.2192 = 50.18%` of the rough average 1-minute range.

The supplied **net** objective of 0.02%-0.05% is only 9.12%-22.81% of 0.2192%, but comparing net return to raw range is the wrong execution comparison. The relevant barriers are gross **0.08%-0.11%**.

These calculations say ambiguity could be common for path-dependent rules. They do not estimate how often it occurs. The report should not invent a percentage.

### 6. Exact ambiguity-rate and PnL-bias estimators

Let:

- `N` = played bars.
- `B` = all candidate bars.
- `A` = bars containing at least one outcome-changing ambiguous minute.
- `F` = ambiguous bars where the favorable assumed ordering would green the trade but the pessimistic ordering would not.
- `pnl_fav_i` = net PnL under favorable ordering.
- `pnl_pess_i` = net PnL under pessimistic ordering.

Then:

`ambiguity rate among played bars = A / N`.

`maximum hit-rate spread caused by ordering = F / N`.

`maximum green-rate spread = F / B`.

`mean-net ambiguity wedge = sum(pnl_fav_i - pnl_pess_i) / N`.

The pessimistic estimate is a lower bound relative to any realized ordering represented within those two paths:

`mean_net_pess <= mean_net_actual <= mean_net_fav`,

provided execution price and fill rules are otherwise identical. This is not a confidence interval. It is a model-identification interval.

Example only, not a claim about P0: if `N = 10,000`, `A = 800`, and `F = 300`, then ambiguity affects 8% of played bars and can move hit-rate by at most 3 percentage points. If the aggregate favorable-minus-pessimistic PnL is 120 percentage points across all 10,000 trades, the mean wedge is `120% / 10,000 = 0.012% per played bar`. P0 must compute these values from the 576,000 one-minute rows rather than use the example.

### 7. Recommended path audit

For every policy and fold, persist:

- target and state at each minute open;
- whether target, trail, VWAP, or stop can change inside that minute;
- minute high and low;
- all simultaneously reachable barriers;
- favorable and pessimistic outcome;
- ambiguity reason code;
- PnL wedge;
- whether the bar would change hit, green, or fold sign;
- whether ambiguity disappears under available event data.

Also rerun fixed TP with the tie-break module disabled. The results should be identical. If they differ, the fixed-target implementation has hidden state, delayed activation, a competing barrier, or a bug.

### Skeptic check: three ways this section could be wrong

1. **The TP may not be active at the exact bar open.** Network and order-ack latency can make an opening-minute touch occur before the exit exists. That converts some "unambiguous" price touches into execution ambiguities.
2. **Binance kline highs may use trades that do not match the strategy's execution price convention.** Last trade, mark price, bid, and ask are different. The trigger series must match the actual order semantics.
3. **The Brownian heuristic can be badly wrong for CRV.** Jumps, volatility clustering, and microstructure invalidate square-root scaling. It is included only to show rough scale, never to set a promotion threshold.

**Section decision:** fixed static barriers are valid touch reconstructions at 1-minute resolution, but maker fill is not. Every adaptive form must publish an ambiguity rate and PnL wedge or remain unpromoted.

## Force Close: Certainty Beats Maker Theater

### 1. A crypto bar close is not an auction

Equity market-on-close research is useful as a contrast, not a direct execution model. A recent cross-market study finds that closing-auction price impact is lower than continuous-market impact for all examined stocks except Nasdaq micro-caps, while opening auctions are illiquid [14]. NYSE research explicitly studies immediate auction impact, post-auction drift, and transaction costs using auction imbalance data [10]. Those results arise because orders concentrate in a formal auction with published imbalance information.

Bitcoin, by contrast, trades 24 hours and has no clear opening or closing period [29]. Crypto intraday seasonality exists: a Bitstamp study finds common hourly patterns associated with NYSE, LSE, and Hang Seng operating times and volatility around the NYSE open [32]. But a 00, 15, 30, or 45 minute kline boundary is not automatically a liquidity event. No source found establishes a special low-slippage execution mechanism at every CRV 15-minute close.

Therefore, model the force close as an ordinary continuous-book trade at the actual deadline. Any measured boundary improvement should be a future CRV-specific result, not an assumption.

### 2. Market close versus TTL limit

**Market close:** highest certainty, uncertain price. At $100 notional, mechanical market impact may be small, but spread and fast-market slippage remain. Binance.US explains that market-order slippage is the difference between expected and executed price and is affected by available liquidity and volatility [23]. P0 already charges 0.01% slippage per side, so a market residual close is consistent with the conservative model.

**TTL limit close:** better price control, uncertain completion. A limit posted shortly before the deadline may fill, partially fill, or miss. If it misses and the system refuses to cross, the position survives the bar and violates the strategy definition.

**Post-only TTL:** even less suitable as the terminal guarantee. A true post-only order cannot take liquidity. If its price would cross, it may be rejected or canceled rather than filled. That property is useful for maker experiments and incompatible with an unconditional flatness deadline.

Optimal-order-placement theory explicitly treats underfill as costly. If limit fills do not meet target size, the trader must execute the shortfall with a market order and incur a penalty; overbooking and uncertain venue fills also enter the optimization [5]. P0 should apply the same principle within one venue and one deadline.

### 3. Robust close state machine

The production state machine should be:

1. **Entry confirmed:** derive actual position quantity from venue execution, not requested notional.
2. **TP submitted:** ordinary reduce-only limit at fixed target. Record whether it rested or immediately executed.
3. **Continuous reconciliation:** update cumulative TP fill and residual from user-data order events.
4. **Close-warning time:** stop creating new TP replacements. If using a price-improving close limit, submit it for residual quantity only.
5. **Hard cancel time:** cancel all open exit orders and wait for cancellation/fill reconciliation.
6. **Terminal action:** submit reduce-only market for confirmed residual.
7. **Verification:** query or stream position state until flat. If nonzero, retry according to a bounded emergency procedure.
8. **Next-bar interlock:** do not enter the next bar until prior flatness is confirmed.

Do not hard-code the warning and cancel offsets from generic advice. Measure REST/WebSocket round-trip latency, cancel acknowledgment, order-update delay, and market-fill acknowledgment. Set the first deadline from a high quantile, for example a pre-registered multiple of measured p99, and include a fixed safety reserve. The exact reserve remains unknown until the venue logs exist.

### 4. Ordinary limit is more robust than GTX for the TP

Because P0 already prices both sides as taker plus slippage, it gains little from forcing maker status in the primary build. An ordinary reduce-only GTC limit has desirable dual behavior:

- If nonmarketable, it can rest and potentially fill passively.
- If the market has already crossed it, it can execute immediately as taker rather than reject solely to preserve maker status.

The accounting remains conservative at 0.06% round trip. A secondary live report may attribute actual maker savings, but those savings do not enter promotion until stable.

This design is robust to the demo venue's "fills at touch" behavior because it does not claim a maker rebate. It is also robust to real maker nonfills because the state machine carries the residual to market close. What it cannot make robust is the backtest's fill count; that requires the dual execution models described below.

### 5. Two execution books in simulation

Every price-policy result should be shown under:

**Book A - taker-at-touch upper execution case:** a touched target fills immediately, but pays P0's full taker/slippage cost. This matches demo behavior and measures the price policy absent queue delay.

**Book B - maker-realistic conservative case:** target fill requires a queue model or replay evidence. In the interim, use a strict proxy: traded volume at target must exceed estimated queue-ahead plus own size, partial fills allowed, and no fill merely from high/low touch. If required data are unavailable, report Book B as unknown rather than inventing precision.

The spread between A and B is the execution-model risk. Promotion to real money should require Book B or a live shadow sample, not Book A alone.

### Skeptic check: three ways this section could be wrong

1. **A market order can still fail or partially execute under exchange protections or extreme illiquidity.** The state machine therefore verifies flatness rather than assuming one request succeeds.
2. **Cancel-replace can create duplicate execution.** Reduce-only semantics limit position reversal, but stale order updates and race conditions still require cumulative-quantity reconciliation.
3. **Closing slightly before the bar boundary changes the research horizon.** A safety reserve sacrifices the final seconds. Backtest and live policy must use the same deadline, or the comparison is dishonest.

**Section decision:** use optional price improvement before the close, but finish with reduce-only market and flatness verification. Maker-only terminal close is rejected.

## The Exact Simulator Grid and Promotion Protocol

### 1. Principles for a finite, auditable grid

The grid must be large enough to reveal tradeoff shape but small enough for the trial ledger to represent the true search. Every combination, rerun, data revision, and discarded idea receives a trial ID at birth. P0's old 1-hour lane has **14,408 un-ledgered historical looks**, so it cannot provide a clean prior for significance. The new lane should never inherit that ambiguity.

All targets below are **gross price moves from actual entry**. Net values always subtract the same 0.06% primary cost. Long and short policies are symmetric unless separately pre-registered. ATR and VWAP use only lagged or causal information. Every family includes pure open-to-close.

### 2. Grid A: fixed gross TP

Sweep:

`G_fixed = {0.06%, 0.07%, 0.08%, 0.09%, 0.10%, 0.11%, 0.12%, 0.14%, 0.16%, 0.20%, 0.25%, 0.30%}`.

Net-at-fill under primary cost:

| Gross TP | Net after 0.06% | Purpose |
|---:|---:|---|
| 0.06% | 0.00% | Cost break-even diagnostic |
| 0.07% | +0.01% | One-bp diagnostic |
| 0.08% | +0.02% | Honest target lower bound |
| 0.09% | +0.03% | Central band |
| 0.10% | +0.04% | Pre-registered live pilot |
| 0.11% | +0.05% | Honest target upper bound |
| 0.12% | +0.06% | Just above target family |
| 0.14% | +0.08% | Tail-retention transition |
| 0.16% | +0.10% | Wider target |
| 0.20% | +0.14% | Trend-sensitive target |
| 0.25% | +0.19% | High target |
| 0.30% | +0.24% | Oracle-guard neighborhood diagnostic |

Do not sweep above 0.30% in the primary family. P0 already says per-bar claims above approximately 0.3% indicate a simulator bug, while its oracle field is 0.345%. Higher gross barriers can be used in path diagnostics, but not allowed to make an ordinary system result look oracle-like.

### 3. Grid B: ATR-scaled fixed barriers

Use lagged Wilder ATR percentage from completed 15-minute bars with lookbacks:

`L_ATR = {20, 48, 96}`.

These represent approximately 5 hours, 12 hours, and 24 hours of 15-minute bars:

- `20 x 15 minutes = 300 minutes = 5 hours`.
- `48 x 15 minutes = 720 minutes = 12 hours`.
- `96 x 15 minutes = 1,440 minutes = 24 hours`.

Use fractions:

`K_ATR = {0.10, 0.15, 0.20, 0.25, 0.35}`.

Primary target:

`g_t = clamp(k x ATRpct_(t-1), 0.08%, 0.30%)`.

Diagnostic target:

`g_t_diag = clamp(k x ATRpct_(t-1), 0.06%, 0.30%)`.

This creates `3 x 5 = 15` primary combinations and 15 diagnostics. The diagnostic set shares a family label rather than being treated as 15 invisible extra ideas.

Report how often the floor and cap bind. If a parameter spends most bars at 0.08%, it is effectively the fixed lower-bound policy and should not be credited as independent confirmation. If it spends most bars at 0.30%, the ATR fractions are mis-scaled.

### 4. Grid C: trailing schedules

Use the five economically interpretable pairs derived earlier:

`T_trail = {(0.10,0.02), (0.12,0.04), (0.14,0.04), (0.16,0.06), (0.20,0.08)}`,

where each tuple is `(activation %, giveback %)`.

All satisfy activation minus giveback at or above 0.08%, producing at least +0.02% modeled net before additional stop slippage. Add exactly one looser tail variant:

`(0.25%, 0.10%)`,

which locks 0.15% gross or 0.09% modeled net after activation.

Trailing exits must be evaluated three ways:

1. 1-minute pessimistic ordering.
2. 1-minute favorable ordering, solely to compute the ambiguity wedge.
3. Event-level replay or live shadow truth for promotion.

Do not choose a trailing policy from the favorable result.

### 5. Grid D: three time-decay schedules

Keep this family deliberately small because no direct validating study was found.

| Schedule | Minutes 0-5 | Minutes 5-10 | Minutes 10-14 | Modeled late net |
|---|---:|---:|---:|---:|
| D1 conservative | 0.14% | 0.11% | 0.08% | +0.02% |
| D2 central | 0.18% | 0.14% | 0.09% | +0.03% |
| D3 trend-first | 0.24% | 0.18% | 0.11% | +0.05% |

At minute 14, do not lower again. Transition to the force-close state machine. For each schedule, log whether a revision becomes marketable, would be GTX-rejected, fills as taker, or remains resting.

Evaluate target-change times as half-open intervals using exchange timestamps, for example `[bar_open, +5m)`, `[+5m, +10m)`, and `[+10m, close_deadline)`. This removes boundary coding ambiguity. It does not remove unknown event order within an aggregated minute.

### 6. Grid E: VWAP-cross variants

Use causal cumulative typical-price VWAP as the kline-compatible version, with two arming times and two profit floors:

`arm_minute = {5, 10}`.

`gross_profit_floor = {0.08%, 0.11%}`.

Exit a long on the first close or executable event price crossing from above to below causal VWAP after arming, but only if gross return meets the floor. Shorts are symmetric. That creates four combinations.

Because minute-close crossing can miss intraminute behavior, classify this as a close-sampled VWAP rule. Do not describe it as tick-level VWAP. A later trade-level implementation is a new family and new trial.

### 7. Grid F: mandatory controls and pre-rejections

Controls:

- `C0`: pure open-to-close market exit.
- `C1`: immediate entry then immediate exit, to verify cost bookkeeping near -0.06%.
- `C2`: randomized entry direction with the same play-rate distribution, to expose accidental look-ahead and selection leakage.
- `C3`: oracle barrier touch using known future path, clearly labeled nontradable, to enforce the ceiling.
- `C4`: fixed 0.10% TP with tie-break disabled versus enabled; results must match.

Pre-rejected from promotion:

- `R1`: raw 15-minute OFI-triggered exit.
- `R2`: GTX-only limit at close with no market fallback.

R1 can remain as a frozen negative control. R2 can be simulated only to quantify nonflat frequency, never as a valid lane policy.

### 8. Required per-policy output table

Every policy and fold must produce:

| Metric | Exact definition |
|---|---|
| Play-rate | played bars / all eligible bars |
| Conditional hit-rate | net-positive played bars / played bars |
| Green-rate | play-rate x conditional hit-rate |
| Mean net per played bar | sum net return / played bars |
| Mean net per calendar bar | sum net return / all bars |
| Daily dollars | sum PnL at fixed $100 notional by UTC day |
| Touch-rate | price-touched targets / target orders |
| Confirmed fill-rate | filled target orders / target orders |
| Partial-fill rate | partially filled targets / target orders |
| Force-close rate | bars with residual market close / played bars |
| Average residual | residual notional / original notional at close |
| MFE and MAE | direction-adjusted extrema from actual entry to exit |
| Time-to-fill | confirmed TP fill timestamp minus entry fill timestamp |
| Exit markout | 1s, 5s, 60s, and bar-close markout from exit perspective |
| Ambiguity rate | outcome-changing ambiguous bars / played bars |
| Ambiguity wedge | favorable minus pessimistic mean net |
| Cost share | fees plus slippage / gross favorable PnL |
| Nonflat violations | bars carrying any position past deadline |

Sweeney's MAE framework specifically records MAE alongside trade profit/loss and notes that commission and slippage can be added to PnL [34]. P0 should additionally record MFE, time, fill state, and residual because the requested exits are intrabar and execution-sensitive.

### 9. Promotion sequence

**Stage 0 - unit tests.** Verify long/short symmetry, openTime joins, cost arithmetic, fixed TP tie-break invariance, partial-fill accounting, and oracle aggregation.

**Stage 1 - paired walk-forward.** Run every policy on identical entry decisions in each of 11 folds. Compare policy-minus-C0 daily or bar-level net outcomes, not unpaired headline returns.

**Stage 2 - P0 statistical gate.** Require:

- at least **10 of 11 folds positive**;
- sign-test `p <= 0.05` under the repository convention;
- paired `t > 2.228` at 10 degrees of freedom;
- neighboring parameters within 20% of the selected result;
- PBO-style estimate `<= 5%`;
- complete trial ledger for DSR/SPA accounting.

The external Nikkei study's use of Reality Check and SPA demonstrates why data-snooping correction matters when many technical and imbalance rules are tested [19]. P0's stricter ledger is appropriate because the grid itself contains many correlated trials.

**Stage 3 - execution stress.** Reprice costs at 0.06%, 0.08%, 0.10%, and realized empirical percentiles. Apply one-minute pessimistic paths. Replace touch fills with partial or queue-aware fills. Delay TP activation by measured order latency.

**Stage 4 - shadow live.** Submit or simulate actual $100 orders without economic exposure if venue facilities permit; otherwise use minimum safe exposure. Collect at least enough fills to estimate target fill, residual close, and markout by queue bucket. Sweeney gives a rule of thumb of at least 30 winners and 30 losers for reasonable confidence in excursion patterns [34]. That is a minimum diagnostic count, not a production sufficiency claim.

**Stage 5 - limited live.** Run one pre-registered policy. No online level switching. Re-enter research if cost, fill-rate, or residual exposure breaches its confidence band.

### 10. Plateau and family accounting

A winner at 0.10% fixed TP should have reasonably similar neighbors at 0.09% and 0.11%. P0's rule says neighbors must remain within 20%. Apply that in net expectancy, not just hit-rate. A level whose mean is supported only by one extreme fold or one volatility burst fails even if its t-statistic passes.

For ATR, neighbors include both adjacent `k` and adjacent lookback. For trailing, neighbors should vary activation and giveback without violating the green-lock inequality. For decay, the schedules are not a dense numeric surface, so require all three to have the same directional improvement or treat any isolated winner as fragile.

### Skeptic check: three ways this section could be wrong

1. **The grid may still be too large for 38,400 bars.** Many policies share trades and are highly correlated. PBO, DSR, SPA, and the ledger help but do not create independent information.
2. **The proposed parameter spacing may miss a narrow true optimum.** That is intentional: a narrow optimum is unlikely to survive live drift. The plateau requirement values robustness over peak fit.
3. **Eleven folds can hide seasonal dependence.** Fold definitions must respect chronology and should expose bull, bear, quiet, and high-volatility periods rather than randomly mix them.

**Section decision:** pre-register this finite grid, do not add levels after seeing results, and select on paired net expectancy plus execution robustness rather than green-rate alone.

## Synthesis: Mechanism, Scope, Tradeoffs, and Evidence

### Cross-strategy comparison

| Strategy | Mechanism | Scope of strongest evidence | Main advantage | Main tradeoff | 1m reconstruction status | Live execution status |
|---|---|---|---|---|---|---|
| Fixed TP | Monetize one-sided favorable excursion at a constant barrier | Queue studies plus indirect intraday strategy evidence | Transparent cost and hit-rate mapping | Caps continuation; maker nonfill | Price touch exact under stated conditions | Best first form with confirmed fills |
| ATR TP | Scale barrier with lagged volatility | General excursion logic; no direct CRV validation | Regime normalization | Procyclical widening and floor binding | Exact if frozen at entry | Same as fixed TP |
| Trailing | Preserve trend until a giveback | Broad stop literature, not direct 15m CRV | Retains larger winners | Wick-outs, extra slippage, sequence ambiguity | Not identified in ambiguous minutes | Needs event replay |
| Time-decay | Trade late payout for deadline hit-rate | One time-aware intraday study, no direct decay test | Explicit no-progress response | Cancel-replace and marketability races | Partly unidentified | Experimental |
| VWAP-cross | Exit when price loses a causal volume-weighted reference | VWAP execution theory, not exit alpha | Adapts to bar structure | Category error and trend truncation | Approximate with minute data | Exploratory |
| Order flow | React to signed flow or book imbalance | Predictive evidence but weak net strategy results | Potential fast response | Picking-off, costs, dead local R2 | Not available from klines | Raw version rejected |
| Open-to-close | Accept terminal bar return | Directly matches lane horizon | Minimal model risk, preserves tails | Gives back intrabar gains | Exact bar outcome | Mandatory baseline |

Three non-obvious tensions emerge.

First, **the price-policy winner and execution-policy winner need not be the same**. A 0.08% fixed barrier may maximize touched targets, while 0.11% may rest at a less congested tick or experience different queue dynamics. Binance evidence shows fill probability and post-fill return depend on queue sizes and queue position [13]. This is why the simulator needs both touch and execution books.

Second, **adverse selection is not synonymous with losing a green TP**. For an inventory-opening maker, a fill followed by continuation against the order is a direct loss. For a TP that closes inventory, a fill followed by reversal is valuable protection, while continuation creates opportunity cost. The common mechanism is conditional fill, but the economic sign must be measured from the exit objective.

Third, **pessimistic path reconstruction and conservative fill modeling solve different problems**. A pessimistic high-low ordering controls which stateful barrier wins inside a minute. It does not make a touched limit fill. Conversely, a queue model can estimate fill but cannot determine whether a trailing stop activated before an adverse excursion when the event order is absent. Both are necessary for adaptive maker exits.

The external evidence also divides by horizon. The 5-minute equity ORB paper shows that conditioning on active stocks can support strong net results over 2016-2023 [17]. The crude-oil ORB paper shows that apparent intraday success can be concentrated in one volatile subperiod [18]. The Nikkei study shows short-horizon predictability without superior net strategy returns [19]. The crypto stop-loss study spans 147 cryptocurrencies from January 2015 to June 2022 but uses a monthly 30% stop, improving average momentum from -8.024% to 9.13% and reducing volatility from 34.28% to 21.36% [31]. That is evidence that exits can reshape a return distribution, but its horizon and threshold are far removed from a 0.08%-0.11% 15-minute CRV target.

The synthesis is therefore not "the literature proves fixed TP." It is:

1. Static fixed barriers minimize path-identification error.
2. Real passive fills require queue evidence.
3. Small targets face a hard cost floor.
4. Adaptive exits offer plausible economic mechanisms but add state and execution uncertainty.
5. The only defensible winner is one that survives P0's paired, plateau, PBO, and ledger gates under realistic fill assumptions.

### What stays genuinely unknown

- The CRVUSDT maker fill curve by price level, queue-ahead, time of day, and volatility.
- The actual distribution of 1-minute ranges inside P0's 400-day sample.
- The count and PnL wedge of outcome-changing ambiguous minutes for trailing, decay, and VWAP.
- CRV-specific slippage at the chosen pre-close deadline.
- Whether 0.08%, 0.09%, 0.10%, or 0.11% maximizes walk-forward net expectancy.
- Whether an ATR fraction improves fixed-bps stability.
- Whether the 49.6% daily oracle and 0.345% per-bar oracle use different denominators.
- Whether a real maker fee benefit persists after nonfills, partial fills, and residual market closes.

These unknowns are not defects in the report. They are the variables the proposed build is designed to measure.

### Skeptic check: three ways the synthesis could be wrong

1. A strong entry model may make exit choice nearly irrelevant; any observed difference could be sampling noise.
2. CRV's microstructure may be so different from BTC and equities that queue analogies provide only qualitative guidance.
3. The mandatory close may dominate every intrabar optimization because 15 minutes is too short for stable state adaptation after 0.06% cost.

**Synthesis decision:** prefer the policy with the smallest combined price-path, fill, and statistical uncertainty, not the largest backtest hit-rate. Today that is fixed TP plus residual market close, benchmarked against no-TP.

## VERDICT

### Adopt now

#### 1. Adopt a dual-ledger fixed-TP architecture - **High confidence**

Maintain separate fields for `price_touched`, `venue_filled_qty`, `residual_qty`, `force_close_qty`, and final net PnL. One-minute OHLC can establish a static barrier touch, but live maker studies and queue models show that touch is not fill [12][16]. This change is foundational and should precede parameter testing.

#### 2. Adopt 0.10% gross as the pre-registered pilot, not as a claimed optimum - **Medium confidence**

Arithmetic:

`gross TP = 0.10%`.

`modeled cost = 0.06%`.

`modeled net if fully filled = 0.10% - 0.06% = +0.04%`.

`dollar net on $100 = $100 x 0.0004 = $0.04`.

This sits in the center of P0's honest +0.02%-0.05% net family. Run it in shadow or limited live to validate plumbing and fill behavior. Do not call it optimal until the grid clears all gates.

#### 3. Adopt an ordinary reduce-only limit TP plus residual reduce-only market close - **High confidence**

Do not require post-only status in the primary policy. If the limit rests, it may fill passively. If it is marketable, it may execute as taker, which is already covered by P0's cost. Before the close, cancel open exits, reconcile fills, market-close only confirmed residual, and verify flatness. This is robust to demo taker reality and real maker nonfill.

#### 4. Adopt no-TP open-to-close as the nonnegotiable benchmark - **High confidence**

No adaptive exit can be credited unless it adds paired net value over the same entries under C0. This benchmark also detects whether a small TP merely converts rare large winners into frequent tiny wins.

#### 5. Adopt the exact finite grid in Section 7 - **High confidence on process, low confidence on winner**

Sweep fixed gross levels `{0.06, 0.07, 0.08, 0.09, 0.10, 0.11, 0.12, 0.14, 0.16, 0.20, 0.25, 0.30}%`; ATR lookbacks `{20,48,96}` with fractions `{0.10,0.15,0.20,0.25,0.35}` and floor/cap; six trailing pairs; three decay schedules; four causal VWAP variants; and no-TP. Freeze the ledger before seeing results.

#### 6. Adopt P0's statistical promotion bar without relaxation - **High confidence**

Require at least 10/11 positive folds, paired `t > 2.228`, neighbor performance within 20%, PBO-style `<=5%`, and a complete trial ledger. The Nikkei evidence shows why apparently predictive technical families require Reality Check and SPA-style controls [19]. The old 14,408-look 1-hour lane must not be used as clean confirmatory evidence.

#### 7. Adopt explicit ambiguity accounting - **High confidence**

For each adaptive policy, publish `A/N`, `F/N`, and the favorable-minus-pessimistic mean-net wedge. For fixed TP, assert and unit-test that the tie-break changes nothing. Trading platform documentation confirms that assumed OHLC paths can change same-bar order outcomes [28][30].

### Reject now

#### Pre-rejection 1: raw 15-minute OFI-triggered exits - **High confidence**

P0 already measures raw OFI forecast `R2 approximately 0` at 15 minutes and above. External evidence finds that imbalance predicts some short-horizon returns yet fails to produce superior intraday strategy profits after data-snooping controls, with nonexecution and picking-off identified as key obstacles [19]. Do not resell the dead feature under an exit label.

A future event-level queue-and-markout model would be a different project. It would need L2 updates, trades, order IDs, causal features, latency, and its own birth-to-death trial ledger. It cannot inherit credibility from raw OFI.

#### Pre-rejection 2: GTX-only limit-at-close with no market fallback - **High confidence**

This policy can leave the position open after the bar, violating the defining contract. Queue and order-placement research treat underfill as an explicit cost requiring market completion [5]. A terminal post-only preference is subordinate to flatness. Reject it even if its filled subset has attractive fees or green-rate.

### Test, but do not adopt yet

#### ATR-scaled fixed TP - **Medium confidence as a research family**

It may stabilize target difficulty across P0's changing volatility. It may also widen targets after bursts and collapse to the floor in quiet regimes. Promote only if adjacent lookbacks and fractions form a plateau and improve paired net expectancy over fixed bps.

#### Trailing exits - **Medium-low confidence**

They offer the clearest mechanism for preserving continuation beyond a fixed cap. They also require event order, realistic stop slippage, and activation-minus-giveback arithmetic that clears 0.06%. Do not promote from 1-minute favorable paths.

#### Time-decayed TP - **Low confidence**

Test only D1-D3. The 11-of-13-month time-aware result supports the idea that elapsed time can matter [33], but no direct evidence found validates a descending 15-minute CRV target. Any isolated optimum is likely a search artifact.

#### VWAP-cross - **Low confidence**

Use it as a causal, profit-gated structural exit. The primary VWAP literature found here concerns benchmark execution and slippage minimization [15], not 15-minute alpha. Require clear incremental value over no-TP and fixed TP.

### Unknown until measured

1. **Winning TP level:** confidence **low**. Research cannot choose among 0.08%-0.11% for CRV.
2. **Maker savings:** confidence **low**. BTC evidence shows fill and markout are queue-dependent [13]; CRV coefficients are unknown.
3. **One-minute ambiguity frequency:** confidence **low** for adaptive exits. P0 has the data to calculate it but supplied no result.
4. **CRV close slippage:** confidence **low**. No credible evidence found for a special 15-minute boundary benefit.
5. **Oracle reconciliation:** confidence **high that a mismatch exists**, confidence **low about its cause**. Fix metadata before using the oracle in promotion.

### The exact live policy

Until the walk-forward winner is known, the live or shadow policy should be:

1. Enter CRVUSDT at the defined 15-minute bar-open execution event.
2. After confirmed entry, submit an **ordinary reduce-only limit TP at 0.10% gross from actual average entry**.
3. Charge **0.06% round-trip modeled cost** in the primary report regardless of displayed maker status.
4. Trust only confirmed cumulative filled quantity. Do not infer a live fill from kline touch.
5. Maintain the limit unchanged for the bar. No trailing, decay, VWAP, or OFI override in the pilot.
6. At the latency-calibrated warning time, cancel the TP and reconcile any in-flight fill.
7. Submit a reduce-only market order for confirmed residual before the research close deadline.
8. Verify position equals zero before allowing the next bar's entry.
9. Record 1-second, 5-second, 60-second, and bar-close exit markouts, plus queue proxy and partial fill.
10. Stop the pilot on any nonflat violation, accounting mismatch, duplicate exit, or unexplained divergence between venue fills and position state.

This is not the theoretically highest-expectancy exit. It is the policy that gives the cleanest joint test of price target, cost floor, order truth, and mandatory flatness.

### Top three ways the final verdict could be wrong

#### 1. Fixed TP may optimize measurement simplicity rather than economic value

The report favors fixed TP partly because 1-minute touch reconstruction is identified. A trailing or time-aware policy could have materially higher true expectancy once tick data are available. If so, the fixed-first recommendation is still a valid engineering sequence but not the final economic optimum. Confidence: **medium**.

#### 2. The conservative 0.06% cost could distort the ranking

If real ordinary-limit exits rest and fill with materially lower fee and slippage, close targets may become more attractive. If volatile CRV force closes slip more than 0.01%, no-TP and high targets may become less attractive. The ranking must be rerun with realized cost distributions while retaining 0.06% as the headline stress case. Confidence: **medium-high** that cost sensitivity matters, **low** on direction.

#### 3. The 400-day sample may not contain enough independent regimes

There are 38,400 bars, but adjacent bars share volatility, liquidity, and market state. Large nominal N does not guarantee independent evidence. The crude-oil ORB result's subperiod instability shows how a strong full-sample result can be driven by one volatile period [18]. Strict chronological folds, family-level multiple-testing controls, and live shadow confirmation remain necessary. Confidence: **high**.

### Final decision card

| Decision | Recommendation | Confidence |
|---|---|---:|
| Primary simulator control | Fixed gross TP plus forced residual close | High |
| Required benchmark | Pure open-to-close | High |
| Pilot TP | 0.10% gross, +0.04% modeled net | Medium |
| Core sweep | 0.06%-0.30% fixed grid, centered on 0.08%-0.11% | High on grid, low on winner |
| Volatility family | Lagged ATR fraction with 0.08% floor and 0.30% cap | Medium |
| Trailing | Tick/event-replay research only | Medium-low |
| Time decay | Three schedules only, experimental | Low |
| VWAP cross | Causal and profit-gated exploratory family | Low |
| Raw OFI exit | **Reject** | High |
| GTX-only terminal close | **Reject** | High |
| Maker touch fill | Never treat as confirmed execution | High |
| Force-close form | Reduce-only market for residual after cancel/reconcile | High |
| Promotion | P0's 10/11, t > 2.228, plateau, PBO <=5%, full ledger | High |
| Oracle metadata | Repair 49.6%/day versus 0.345%/bar mismatch | High |

**FINAL VERDICT:** build the lane around a **static fixed TP, dual touch/fill accounting, and guaranteed residual market close**. Run **0.10% gross** as the pre-registered plumbing pilot because it maps exactly to **+0.04% modeled net** on P0's **0.06%** cost. Sweep the finite grid before choosing production level. Keep no-TP as the baseline; test ATR next; defer trailing and decay until path ambiguity is quantified; keep VWAP exploratory. Pre-reject raw OFI and maker-only close. The most important unknown is not whether CRV's 15-minute range is large enough. P0 already shows **0.849% average** and **0.765% median** range. The unknown is whether a directional entry can convert roughly **0.08%-0.11% gross** into confirmed, cost-corrected exits often enough, across at least **10 of 11** walk-forward folds, without hiding low participation, queue nonfills, or forced-close losses.

## References

1. *Public Endpoints Info | Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/common-definition
2. *An Empirical Study of a Dynamic Stop Loss Strategy with Deep ...*. https://link.springer.com/content/pdf/10.1007/978-3-031-78465-1_15
3. *Trade informativeness and liquidity in Bitcoin markets - PMC*. https://pmc.ncbi.nlm.nih.gov/articles/PMC8360696/
4. *Brownian Bridge Approach to Pricing Barrier Options*. https://www.csie.ntu.edu.tw/~lyuu/finance1/2015/20150520.pdf
5. *Optimal order placement in limit order markets*. https://arxiv.org/pdf/1210.1625
6. *Price Impact of Order Book Events | Journal of Financial ...*. http://academic.oup.com/jfec/article-abstract/12/1/47/816163
7. *An Empirical Model of Market Impact in Cryptocurrency Trading*. https://www.talos.com/insights/an-empirical-model-of-market-impact-in-cryptocurrency-trading
8. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/trade
9. *Predicting US stock returns using closing auction imbalance data*. https://www.imperial.ac.uk/media/imperial-college/faculty-of-natural-sciences/department-of-mathematics/math-finance/MORAND_CLEA_01805978.pdf
10. *Closing Auction: Immediate market impact, price drift and ...*. https://www.nyse.com/data-insights/closing-auction-immediate-market-impact-price-drift-and-transaction-cost-of-trading
11. *Explainable Patterns in Cryptocurrency Microstructure*. https://arxiv.org/html/2602.00776v1
12. *A Model for Queue Position Valuation in a Limit Order Book*. https://moallemi.com/ciamac/papers/queue-value-2016.pdf
13. *The Market Maker’s Dilemma:Navigating the Fill Probability vs ...*. https://arxiv.org/html/2502.18625v2
14. *Price Impact in Closing Auctions, Opening Auctions, and ...*. https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0F72910A79C5B42CF6E85F55164CE846/S0022109026102592a.pdf/div-class-title-price-impact-in-closing-auctions-opening-auctions-and-continuous-markets-a-benchmark-for-cost-of-trading-on-anomalies-div.pdf
15. *Volume Weighted Average Price Optimal Execution*. http://web.stanford.edu/~boyd/papers/pdf/vwap_opt_exec.pdf
16. *Fill Probability Is Not Enough: Empirical Fill Modeling and ...*. https://tfa-epfl.ch/research/papers/Fill-Probability.pdf
17. *A Profitable Day Trading Strategy For The U.S. Equity Market by Carlo Zarattini, Andrea Barbon, Andrew Aziz :: SSRN*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284
18. *Assessing the profitability of intraday opening range breakout strategies - ScienceDirect*. http://sciencedirect.com/science/article/abs/pii/S1544612312000438
19. *Intraday technical analysis of individual stocks on the Tokyo Stock Exchange - ScienceDirect*. http://sciencedirect.com/science/article/abs/pii/S0378426612001756
20. *Empirical Study of Market Impact Conditional on Order-Flow Imbalance*. https://arxiv.org/pdf/2004.08290.pdf
21. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/New-Order
22. *Trade informativeness and liquidity in Bitcoin markets | PLOS One*. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0255515
23. *Understanding price impact and slippage | Binance.US 🇺🇸 Help Center*. https://support.binance.us/en/articles/9842903-understanding-price-impact-and-slippage
24. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
25. *Efficient generation of barrier crossing trajectories using approximate Brownian bridges*. https://link.aps.org/accepted/10.1103/PhysRevE.110.024131
26. *Optimal Stop-Loss and Take-Profit Parameterization for Autonomous Trading Agent Swarm*. https://arxiv.org/pdf/2604.27150
27. *New Order | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/trade/rest-api
28. *Intrabar Price Movement Emulation for MultiCharts Backtesting - Help MultiCharts*. https://www.multicharts.com/trading-software/index.php?title=Price_Movement_Emulation_within_the_Bar_at_Backtest_and_Optimization
29. *Bitcoin intraday time series momentum - Shen - 2022 - Financial Review - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/10.1111/fire.12290
30. *What is bar magnifier backtesting mode — TradingView*. https://www.tradingview.com/support/solutions/43000669285-what-is-bar-magnifier-backtesting-mode
31. *Stop-loss rules and momentum payoffs in cryptocurrencies - ScienceDirect*. https://www.sciencedirect.com/science/article/abs/pii/S2214635023000473
32. *Intraday and daily dynamics of cryptocurrency - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1059056024006506
33. *http://papers.ssrn.com/sol3/papers.cfm?abstract_id=6350238*. http://papers.ssrn.com/sol3/papers.cfm?abstract_id=6350238
34. *http://dokumen.pub/maximum-adverse-excursion.html*. http://dokumen.pub/maximum-adverse-excursion.html
