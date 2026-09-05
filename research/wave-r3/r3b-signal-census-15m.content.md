# CRVUSDT 15m Signals That Can Clear Six Basis Points

## Executive Summary

- **The Honest Answer**: No published signal in this census is already proven to earn **more than 6 bps per 15-minute CRVUSDT taker round trip** under your exact bar-open entry, intra-bar TP, bar-close force-exit protocol. The closest quantified result is an older BTC hourly timing study whose best reported average is **+0.09% gross**; subtracting your 0.06% floor leaves **+0.03%**, while a 0.10% stress cost leaves **-0.01%**. That is the middle of your desired +0.02% to +0.05% net range only at the lower cost, but the study is hourly BTC, uses 2013 to 2020 data, and does not charge costs [16]. -> Treat every family as a hypothesis, not as imported alpha.

- **Oracle Reconciliation Is Build-Blocking**: Your quoted **+49.6% per day**, **approximately +0.345% net per bar**, and warning that anything above **approximately 0.3% per bar** is a simulator bug do not reconcile under 96 fifteen-minute bars per day. Simple division gives 49.6% / 96 = **0.5167% per bar**; compounding 49.6% over 96 bars gives **0.4205% per bar**; compounding 0.345% for 96 bars gives **39.18% per day**; and 49.6 / 0.345 implies **143.77 bars per day**. -> Freeze promotion until the oracle denominator, compounding convention, play count, and capital convention are documented in one equation.

- **Cost Dominates the Small Edge**: Your floor is 2 x (0.02% taker + 0.01% slippage) = **0.06%**, or **$0.06 on a $100 round trip**. To net +0.02% to +0.05%, a played bar must produce **+0.08% to +0.11% gross** at the 6 bps floor and **+0.12% to +0.15% gross** at a 10 bps stress cost. Binance defines immediately executed orders as taker trades and market orders as always taker trades, so treating demo execution as taker reality is directionally conservative [11]. -> Optimize realized net outcome, not direction accuracy or gross MFE.

- **Range Is Capacity, Not Edge**: Your tape says **64.4%** of CRV 15-minute bars have range >=0.6%, with **0.849% average** and **0.765% median** range. Those figures establish movement capacity, but a trader entering at the open cannot capture the full high-low range with hindsight. A perfect selector that plays only five certain bars has play-rate 5 / 96 = **5.208%**; even with 100% hit-rate, your own identity gives green-rate = 5.208% x 100% = **5.208%**, not 64.4%. -> Keep winnable-bar prevalence, play-rate, hit-rate, green-rate, and net expectancy as five separate outputs.

- **Best Build Candidate**: The single best candidate for your existing free data is a **net-outcome-ranked, volatility-and-session-conditioned P5 range-breakout**, with a lagged BTC relative-move feature and funding/OI/taker-flow variables used as vetoes or interaction terms rather than standalone directions. Published crypto work finds that filter and channel-breakout rules can outperform other technical classes, but its selected Bitcoin rules fail in the first six months of 2018 out of sample [22]. -> Build this candidate because its mechanism matches your large intrabar range and exact TP objective, but label confidence **medium-low** until CRV walk-forward results clear costs.

- **BTC Lead-Lag Is Too Fast for Completed One-Minute Bars**: A BTC-to-Cardano study estimates leads of **16 to 118 seconds**, averaging about **57 seconds**, and finds that the lead declines over time [6]. Waiting for a complete one-minute BTC bar consumes 60 seconds, so mean remaining lead is 57 - 60 = **-3 seconds**, before computation and order latency. Cross-exchange BTC work finds 10 to 15 second lags and says fees turn gross profits into extreme losses [19]. -> Reject completed-1m-bar BTC lead-lag as a standalone entry; retain event-time BTC shocks as a future live-stream conditioner.

- **Funding And OI Are State, Not Proven Direction**: The retrieved funding literature explains price anchoring and basis, but reports no empirical 15-minute directional coefficient or costed return [40]. A broad perpetual-futures study likewise has no explicit 5 to 30 minute directional test and no reported OI regression [39]. -> Record funding, premium, OI change, taker ratio, and price jointly; do not trade funding sign or OI sign alone.

- **Raw OFI Stays Dead At Your Horizon**: Your tape already gives raw 15-minute-plus OFI forecast R2 approximately zero. The wider literature supports a price-impact mechanism at much shorter horizons: order-flow imbalance and price changes have a roughly linear relation whose slope is inversely related to depth [35], while high-resolution crypto studies focus on top-of-book or 100 ms data rather than 15-minute aggregate direction [17][37]. -> Do not resell raw OFI. A materially new L2 experiment must be event-time, incremental to price/volume, and judged on net PnL.

- **Liquidation Feeds Are Censored And Non-Universal**: Binance's liquidation stream provides only the latest liquidation order for each symbol within a 1,000 ms period, so it is not a complete liquidation tape [9]. Across seven BTC cascades from 2022 to 2025, no variable is invariant; taker-flow variance compression appears in six available events but two overlap the placebo null [4]. -> Use liquidation shocks to classify continuation versus exhaustion regimes, never as a universal alarm.

- **Validation Is A Strength If The Ledger Starts Now**: DSR corrects for selection under multiple testing and non-Normal returns [27]; PBO uses combinatorially symmetric cross-validation to estimate overfitting [30]; Hansen's SPA test is designed to compare many predictive alternatives using a studentized statistic and sample-dependent null [31]. -> Keep your >=10/11 folds, paired t > 2.228, neighbor plateau, PBO-style <=5%, and birth ledger, but quarantine the un-ledgered 14,408-look 1h lineage.

**Executive decision:** adopt one P5-centered conditional model and strong controls; reject every naked indicator rule; keep funding/OI, liquidation, UTC hour, and microstructure as unproven conditioners; and do not promote anything until the oracle inconsistency is fixed.

## Evidence Convention And Scope

Your CRVUSDT figures are private, user-supplied measurements: **$100 per played bar; 0.06% modeled round-trip cost; +49.6% daily oracle; approximately +0.345% oracle net per bar; 64.4% winnable bars; 0.849% average range; 0.765% median range; +0.02% to +0.05% target net per played bar; raw 15m+ OFI R2 approximately zero; wr14 at 1h equal to -14.64%; and failed 5m patterns at 0.1% round-trip cost**. No paper or exchange page can honestly verify private repository results. I therefore identify them as **YOUR VERIFIED INPUT** instead of attaching an unrelated external citation. Laundering a private measurement through a public paper would violate the requested skeptic discipline.

Every claim about external research, exchange mechanics, sample dates, effect sizes, or statistical methods carries a sentence-level citation to a real source. The census includes signal families that can plausibly act over 5 to 30 minutes using prices, trades, public derivatives statistics, liquidation events, or L2 books. It excludes on-chain settlement flows, private exchange queue data, options order books, social-media sentiment, and proprietary cross-venue latency because they do not match the free Binance FAPI build you described.

A second scope distinction is essential. A study can establish one of four different things:

1. **Contemporaneous explanation**: a variable moves with price now.
2. **Forecast power**: a variable measured before the trade predicts a later outcome.
3. **Economic value**: the forecast survives fees, spread, slippage, and forced exits.
4. **Transportability**: the effect survives movement from the study's asset, venue, era, horizon, and execution protocol to CRVUSDT 15m.

Order-flow work often establishes the first or second item, while your build needs all four. A reported classifier AUC, coefficient, hit-rate, profit factor, or high-low range does not establish costed expectancy. The live Binance maker experiment makes the distinction concrete: it submitted hundreds of thousands of minimum-sized top-of-book orders and found a dilemma in which likely fills tend to have negative short-term returns while profitable-looking orders tend not to fill [17]. Another BTC market-making study concludes that fill probability and profitability are different objectives and that the useful deployment role at public-data speed is selective execution, not naive standalone market making [37].

The final statuses therefore mean:

- **Adopt**: worth implementing in the first controlled simulator wave.
- **Conditional**: test only as an interaction, veto, or regime gate.
- **Reject**: contradicted by your own honest test or killed by costs/horizon.
- **Unknown**: plausible mechanism, but no comparable costed 15-minute effect exists.

## 1. The Exact Economics Of Your Lane

The lane has 24 x 60 / 15 = **96 bars per day**. A played bar opens at the official bar open, may hit a TP within the bar, otherwise exits at the same bar's close, and never carries inventory across bars. This makes every observation a short, bounded bet and prevents overnight funding accumulation, but it also means the strategy cannot wait for a trigger halfway through a bar unless that trigger defines entry into the next bar.

Your modeled cost is:

```text
Entry taker fee       = 0.02%
Entry slippage        = 0.01%
Exit taker fee        = 0.02%
Exit slippage         = 0.01%
Round-trip floor      = 0.02 + 0.01 + 0.02 + 0.01
                      = 0.06%
Dollar cost at $100   = $100 x 0.0006
                      = $0.06 per played bar
```

A market order removes liquidity and is therefore a taker trade [11]. More generally, Binance defines a taker trade as an order that executes immediately against the existing book, while a maker order rests and adds liquidity [11]. That supports your decision to model demo fills as taker reality. It does not externally validate your observed 0.011% to 0.02% demo commission range, which remains an internal observation.

Your target net outcome produces the following hurdle:

```text
Low target net        = +0.02%
Cost floor            =  0.06%
Required gross        =  0.02 + 0.06
                      = +0.08%

High target net       = +0.05%
Cost floor            =  0.06%
Required gross        =  0.05 + 0.06
                      = +0.11%
```

At a 10 bps stress cost:

```text
Low required gross    = 0.02% + 0.10% = 0.12%
High required gross   = 0.05% + 0.10% = 0.15%
```

At $100, +0.02% to +0.05% net is only **$0.02 to $0.05 per play**. Five plays per day produce $0.10 to $0.25 expected net on $500 of daily played notional. Their gross target is $0.40 to $0.55, from which $0.30 of modeled costs is removed. If all 96 bars were played, the cost alone would be 96 x $0.06 = **$5.76 per day** on $9,600 of daily round-trip notional.

This arithmetic explains why effect-size translation matters more than predictive accuracy. The BTC hourly timing paper reports average returns ranging from -0.02% to +0.09% among selected pairs [16]. Its best case translates as:

```text
Best published gross  = +0.09%
Less your 6 bps cost  = -0.06%
Candidate net          = +0.03%

Best published gross  = +0.09%
Less 10 bps stress    = -0.10%
Candidate net          = -0.01%
```

Even before the BTC-to-CRV and 1h-to-15m transport haircut, that effect survives only your base cost, not the stress case.

**Top three ways this economic conclusion could be wrong:** first, your true executable fee may remain below 0.02% per side; second, realized slippage may be materially below 1 bp per side at $100; third, a sufficiently selective model may harvest larger conditional moves than the unconditional literature. All three are measurable, so none justifies relaxing the conservative floor before live evidence.

## 2. The Oracle Bound Has A Denominator Problem

YOUR VERIFIED INPUT states that perfect hindsight, after fees and funding, earns **+49.6% per day**, approximately **+0.345% net per bar**, and that claims above approximately **0.3% per bar** indicate a simulator bug. Those three statements cannot all use the same 96-bar denominator and return convention.

### Simple-return interpretation

```text
15m bars per day       = 24 x 4
                       = 96
Daily oracle           = 49.6%
Simple oracle per bar  = 49.6% / 96
                       = 0.516666...%
                       = 0.5167%
```

### Compounded interpretation

Solve `(1 + r)^96 = 1.496`:

```text
r                      = 1.496^(1/96) - 1
                       = 0.0042045946
                       = 0.4205% per bar
```

### Starting from the stated 0.345%

```text
Daily compounded       = (1 + 0.00345)^96 - 1
                       = 0.3918447
                       = 39.18%

Implied simple count   = 49.6 / 0.345
                       = 143.768 bars
```

A day cannot contain 143.768 non-overlapping 15-minute bars. The most likely explanations are that +49.6% is summed across multiple sides or opportunities, +0.345% uses played bars rather than all bars, the daily number compounds a changing base, or one figure comes from a different lane. Any of those may be legitimate, but the repository must name it explicitly.

The stated warning also has a boundary conflict: **0.345% is itself above approximately 0.3%**. If 0.3% is only a rounded sanity threshold, say so. If it is a hard maximum, the 0.345% figure fails the check.

Your other realism statement says real systems achieve roughly **2% of oracle**. Using the operational 0.345% number:

```text
Real-system prior      = 0.345% x 0.02
                       = 0.0069% net per played bar

Low honest target / prior
                       = 0.02 / 0.0069
                       = 2.90 times

High honest target / prior
                       = 0.05 / 0.0069
                       = 7.25 times
```

Thus the +0.02% to +0.05% target is **2.90 to 7.25 times** the generic 2%-of-oracle prior. Selectivity can reconcile this if the oracle and target use different play denominators: a strategy can earn more per played bar by playing fewer bars. But that is exactly why play-rate must accompany expectancy.

**Build recommendation:** add a machine-checked oracle identity to every run: number of calendar bars, candidate sides, played oracle opportunities, simple sum, compounded equity return, mean per calendar bar, mean per played bar, and capital reused. Confidence that a reconciliation is required is **very high** because it follows directly from the supplied arithmetic.

**Top three ways this section could be wrong:** the word "day" may mean a rolling test block with more than 96 decisions; the oracle may permit both long and short opportunities per bar; or 0.345% may be a median rather than the daily arithmetic mean. The present input does not specify any of these.

## 3. Range, Winnability, Play-Rate, Hit-Rate, And Green-Rate

YOUR VERIFIED INPUT gives **64.4% of bars with range >=0.6%**, **0.849% average range**, and **0.765% median range**. At 96 bars per day, the unconditional count of range-qualified bars is:

```text
Expected range-qualified bars/day
                       = 96 x 0.644
                       = 61.824 bars/day
```

The full high-low range is much larger than costs:

```text
Average range minus cost
                       = 0.849% - 0.060%
                       = 0.789%

Median range minus cost
                       = 0.765% - 0.060%
                       = 0.705%
```

Those are not expected returns. They assume impossible hindsight about the high and low, ignore whether the favorable extreme occurs before the adverse extreme, and ignore the distance from the open to each extreme. They answer "did the bar move?" rather than "could a causal long or short entered at the open hit TP before an adverse path or close loss?"

Your enforced identity is:

```text
green-rate = play-rate x hit-rate
```

If the classifier selects five certain bars per day:

```text
play-rate              = 5 / 96
                       = 0.0520833
                       = 5.2083%
hit-rate               = 100%
green-rate             = 5.2083% x 100%
                       = 5.2083%
```

Therefore 64.4% cannot simultaneously describe green-rate under five plays per day. It can describe the all-bar prevalence of a range condition. Under your decomposition, a 64.4% green-rate would require playing every bar with 64.4% hit-rate, or another play/hit product equal to 0.644. This distinction should be repaired in dashboard labels.

A more useful per-side label begins at the open:

```text
Long MFE  = high/open - 1
Long MAE  = low/open - 1
Short MFE = 1 - low/open
Short MAE = 1 - high/open
```

The label should then run the actual 1-minute path, subtract both execution costs, apply the pessimistic tie-break when TP and an adverse outcome are inside the same minute, and force-close at minute 15. A "winnable" label should be TP-specific and side-specific. A 0.6% high-low range is not enough if, for example, the long MFE from the open is only 0.05% and all remaining movement is downward.

The literature reinforces this objective distinction. Fill probability matters, but it is not the quantity the trading system ultimately cares about [37]. What matters is the result after fees, slippage, adverse selection, inventory, and liquidation costs. Your lane has no overnight inventory, but fees, slippage, adverse path, and close liquidation remain.

**Top three ways this conclusion could be wrong:** your internal "range" may already be open-relative and direction-specific; "green-rate" may be calculated only among plays despite the supplied identity; or five bars may be an illustration rather than an operating target. Resolve these definitions in the run schema.

## 4. Full Signal Census And Cost Gate

The table reports the strongest exact effect retrieved, not the most promotional one. "Unknown" means subtraction cannot honestly be performed because the study gives no comparable per-trade gross return.

| Signal family | Mechanism | Best published number retrieved | 6 bps arithmetic | 10 bps arithmetic | Replication and regime status | P mapping | Verdict |
|---|---|---:|---:|---:|---|---|---|
| Intraday timing momentum/reversal | Earlier BTC return predicts a later hourly return, with sign determining continuation or reversal | Selected timing returns **-0.02% to +0.09% gross**; coefficients **-0.16 to +0.13** [16] | Best: 0.09 - 0.06 = **+0.03%** | Best: 0.09 - 0.10 = **-0.01%** | 2013 to 2020 BTC; conditional on jumps, liquidity, FOMC, and COVID; no cost test [16] | P1/P2 | Test only as baseline interaction |
| Short price momentum | Continuation after directional shock when information diffusion dominates | No comparable 15m CRV effect; technical literature has positive gross rules but daily or mixed frequency [21] | Unknown | Unknown | Mixed; horizon-sensitive | P1/P4/P5 | Conditional |
| Short reversal | Overreaction, liquidity shock, or exhaustion reverses | Same hourly study contains more negative than positive half-hour pairs: 21 negative versus 12 positive [16] | No per-pair 15m cost result | Unknown | Changes with jumps, liquidity, and COVID [16] | P2/P3/P6 | Conditional |
| SMA/filter carry | Smooths noise and follows persistent trend | Filter/channel rules reach **16.45% annualized** for Ripple in daily data [22] | Cannot convert without trades/turnover | Cannot convert | Selected Bitcoin rules are negative OOS in early 2018 [22] | P4 | Reject naked; retain feature |
| Range/channel breakout | Trades expansion beyond recent support/resistance or channel | Filter and channel classes lead daily technical rules; no exact 15m bps/trade [22] | Unknown | Unknown | Multiple-testing survival exists in old daily sample, but BTC OOS fails [22] | P5 | Best simulator candidate, not proven |
| RSI/Williams oscillator fade | Extreme normalized price is assumed to revert | No credible costed 15m effect retrieved; daily oscillator is one of 14,919 tested families [22] | Unknown; your wr14 is **-14.64%** at honest next-open fills | Dead internally | Your direct result dominates generic literature | P3 | Reject |
| VWAP deviation | Price displacement relative to traded-volume center may revert or continue | No comparable 15m costed effect retrieved | Unknown | Unknown | Mechanism can flip by toxicity/regime | P6/P2/P1 | Feature only |
| BTC-to-alt lead-lag | BTC incorporates information before a slower alt | BTC leads ADA **16 to 118 sec**, mean about **57 sec** [6] | No published return to subtract | Unknown | Lead declines over 2019 to 2021 [6] | P1/P5 conditioner | Reject completed-1m standalone |
| Cross-exchange lead-lag | One venue moves 10 to 15 sec before another | Gross profits became extreme losses after fees [19] | Economically failed in cited test | Failed | 2018 to early 2019; midquote and limited period [19] | P1 | Reject for this lane |
| Funding sign | Crowded long/short positioning and basis anchoring | No empirical 15m future-return coefficient [40] | Unknown | Unknown | Pricing mechanism, not validated direction | P1/P2 conditioner | Conditional only |
| OI change x price | Distinguishes position opening from closing and leverage build from flush | No retrieved 5 to 30m directional coefficient; no explicit OI regression in broad study [39] | Unknown | Unknown | Post-2024 CRV stability unknown | P1/P2/P5/P6 conditioner | Worth interaction test |
| Premium/basis | Perp displacement from spot/index may reflect pressure or arbitrage | Broad study reports liquidity/spread effects, not 15m direction [39] | Unknown | Unknown | Mechanically anchored by funding | P6/P2 | Conditional |
| Taker buy/sell imbalance | Aggressive signed volume may continue price impact or mark exhaustion | No comparable 15m net bps; Binance supplies 5m-plus public ratios with 30-day retention [8] | Unknown | Unknown | Must be recorded prospectively | P1/P2 | Worth test |
| Raw OFI | Net best-quote additions, cancellations, and executions proxy pressure | General linear price-impact relation, inverse to depth [35] | Your 15m forecast R2 approximately **0**, so no gross edge | Dead | Literature effect lives at shorter horizons | P1/P2 | Reject at 15m |
| Static L2 imbalance/microprice | Relative displayed bid/ask depth predicts the next book move | No comparable 15m net return; high-resolution work uses top-level or 100ms data [17][37] | Unknown | Unknown | Spoofing, queue, latency, and rapid decay | P1/P2 conditioner | New live data required |
| VPIN/Roll/Kyle/Amihud | Liquidity and toxicity states predict price-dynamic regimes | Aggregate accuracy/AUC about **0.538**; RV accuracy **0.56 to 0.58** [18] | Not a trading return | Not a trading return | Binance 1m, 2021 to July 2023, roughly one-day target [18] | All directional families as gate | Regime feature only |
| Liquidation flow | Forced trades can create continuation cascades or exhaustion rebounds | Taker-flow variance tau **-0.13 to -0.44** across six available events; not directional return [4] | Unknown | Unknown | Seven events; no invariant alarm [4] | P1/P2/P5/P6 | Event conditioner |
| UTC/session | TradFi operating hours concentrate volume and volatility | Native crypto RV high around **12:00 to 16:00 UTC**; no net bps effect [23] | Unknown | Unknown | 45 Bitstamp assets, first half 2022; no CRV MFE/MAE | All as gate | Test conditioner |
| Volatility/range regime | Persistent volatility raises chance that TP is reachable | RV classifiers report **0.56 to 0.58** accuracy for longer price-dynamic targets [18] | Not direction or PnL | Not direction or PnL | Useful state, not edge | P5/P1/P2 | Adopt as conditioner |
| Trailing stop | Converts favorable excursion into protected exit after drawdown | No comparable 15m crypto net effect retrieved; trailing-stop theory optimizes stopping under assumed processes [36] | Unknown | Unknown | Highly path- and cost-dependent | Exit layer, not P1-P8 signal | Research only |
| Candlestick pattern | Discrete OHLC geometry is assumed to encode continuation/reversal | Reversed Kicker reports **74.36% profitable trades**, but no bps/trade, cost threshold, bar frequency, or independent OOS replication [25] | Cannot calculate | Cannot calculate | Weak transport; your 5m patterns already fail at 10 bps | P1/P2/P3/P5 | Reject standalone |
| Random | Measures selection and simulator bias | Expected edge should be zero before costs | 0 - 0.06 = **-0.06%** | 0 - 0.10 = **-0.10%** | Must run every fold | P7 | Adopt as negative control |
| Flat | Measures whether trading adds value versus no exposure | Gross and net are **0%** | **0%** | **0%** | Immune to trading cost | P8 | Adopt as benchmark |

The table's central result is not that every signal is useless. It is that published predictability usually fails to provide the exact unit your build needs: **net percent per played CRVUSDT 15-minute bar under taker execution**. That missing unit is itself decision-relevant.

## 5. Momentum Versus Reversal Is A Conditional Split, Not A Horse Race

The best directly relevant time-scale paper constructs 24 hourly BTC returns from 5-minute prices and asks whether an earlier return predicts a later same-day return [16]. A positive slope indicates momentum; a negative slope indicates reversal. Its selected coefficients include **-0.16, -0.14, -0.11, -0.10, +0.09, and +0.13**, showing that both mechanisms coexist at different hour pairs [16]. In a half-hour robustness exercise, it finds **33 efficient pairs**, with **12 positive and 21 negative** [16].

This is useful for model design but not a plug-in CRV rule. First, the holding period is an hour or half-hour, not your exact 15 minutes. Second, the timing strategy chooses a later clock hour from an earlier return rather than entering every next bar. Third, it reports no trading-cost deduction. Fourth, predictability weakens around large jumps, is stronger under low liquidity, differs on FOMC versus non-FOMC days, and changes during COVID [16].

### Case study: the +0.09% gross hourly cell

The most favorable reported average is +0.09%. At your base floor:

```text
Gross                  = +9 bps
Fees and slippage      = -6 bps
Net                    = +3 bps
```

That clears your +2 bps low target but misses your +5 bps high target. Under the 10 bps stress:

```text
Gross                  = +9 bps
Fees and slippage      = -10 bps
Net                    = -1 bp
```

This is a fragile pass. It has only 3 bps of room for asset transport, parameter decay, execution error, and selection bias. Because the reported strategy is hourly BTC, applying it to CRV 15m would likely add rather than remove uncertainty.

### What to build

Do not choose P1 momentum or P2 reversal globally. Build a common signed-shock representation from lagged CRV return, BTC return, CRV-minus-beta-BTC residual, prior-bar close location, volume shock, taker imbalance, OI change, and realized-volatility percentile. Allow the model to choose continuation, reversal, or flat conditional on state. The action set should be {long, short, flat}, and the training target should be realized net outcome for each direction, not next-close sign.

For P1, require evidence that a directional shock persists when volume and OI rise without a liquidation flush. For P2, require evidence that an extreme move is accompanied by OI contraction, liquidation flow, or a taker-flow reversal. These are hypotheses to test, not established facts.

**Top three ways this section could be wrong:** the hourly BTC effect may strengthen at 15 minutes in CRV; the selected hour-pair structure may be calendar-specific rather than mechanism-specific; or your TP payoff may monetize MFE even when close-to-close return predictability is weak. Only your event-path simulator can settle those possibilities.

## 6. P3 RSI Fade, P4 SMA Carry, And P6 VWAP Deviation

### P3: RSI and Williams-%R fade

YOUR VERIFIED INPUT already settles the direct question: **wr14 at 1h becomes -14.64% under honest next-open fills**. This is stronger evidence for your repository than a favorable generic technical-analysis paper because it uses your implementation and removes same-close lookahead. The 5m pattern families also die under a 0.1% round trip. A reparameterized oscillator would consume new trials while preserving essentially the same mean-reversion premise.

Published evidence does not rescue it. A large technical-rule study tests **14,919 rules** across moving average, filter, support-resistance, oscillator, and channel-breakout classes [22]. It finds many significant historical rules after multiple-testing adjustments, but selected Bitcoin rules produce negative annualized returns and negative Sharpe and Sortino ratios in the first six months of 2018 out of sample [22]. The right verdict is **reject P3 as a standalone family**. RSI may remain a bounded feature inside a broader state model, but it gets no independent parameter sweep.

### P4: SMA carry

SMA carry can encode persistence with lower variance than a one-bar sign. The strongest retrieved daily evidence says filter and channel-breakout classes perform best, reaching annualized returns as high as **16.45% for Ripple** [22]. That figure cannot be converted to bps per trade because turnover and trade count for the selected rule are not given in the cited result. It also does not establish a 15-minute effect.

Therefore P4 should be represented by a small fixed basis, such as price minus causal SMA divided by lagged volatility, slope of the SMA, and distance to the prior range. Do not run hundreds of lengths. A family of 5, 10, 20, 40, 80, and 160 bars already creates multiple correlated looks; the plateau rule should require neighboring lengths to preserve at least 80% of the selected effect.

### P6: VWAP deviation

VWAP deviation has two opposite mechanisms. In a liquid, non-toxic state, displacement from volume-weighted price may revert. During informed flow or a liquidation cascade, the same deviation may continue. This sign ambiguity makes naked "above VWAP short, below VWAP long" rules unsafe.

Use a rolling, fully causal VWAP ending before the entry bar. Session VWAP is problematic in a 24/7 market because the session boundary is arbitrary; UTC 00:00, an 8-hour funding window, and a rolling 24-hour VWAP are distinct hypotheses. Limit the first wave to one rolling horizon and one funding-window horizon. Interact deviation with taker imbalance, OI change, BTC residual, and volatility state.

**Cost verdict:** no retrieved study provides a 15-minute gross bps number for RSI, SMA, or VWAP that can honestly be reduced by 6 to 10 bps. P3 is rejected by your direct loss. P4 and P6 survive only as low-dimensional features.

**Top three ways this section could be wrong:** wr14 failure may not generalize to RSI; a specific CRV funding-window VWAP may have a structural anchor; or a narrow SMA plateau may survive despite the early-2018 Bitcoin failure. Those possibilities justify features, not standalone product families.

## 7. P5 Range Breakout Is The Best Price-Only Candidate

P5 aligns most closely with your payoff. Your lane does not need a 15-minute close forecast if a directional breakout can hit TP early. It needs a causal condition at the open that raises the probability of sufficient one-sided MFE before force-close. That is different from predicting the full high-low range.

The technical literature gives qualified support. A study of 14,919 daily rules reports that filter and channel-breakout rules are among the best classes and that some rules remain statistically significant after Bonferroni, Holm, Benjamini-Hochberg, and Benjamini-Yekutieli corrections [22]. Yet selected Bitcoin rules fail in the early-2018 out-of-sample period [22]. A second study applies 69 moving-average and breakout rules to five cryptocurrencies using both daily and 1-minute prices and reports that some retain positive adjusted returns after costs, but the accessible result does not provide an exact 15-minute effect, exact 1-minute rule count after cost, or multiple-testing correction [21].

### Proposed P5 definition

At bar t open, compute only from t-1 and earlier:

- Prior 15m range percentile over a fixed trailing window.
- Prior close location within its range.
- Distance from t open to the previous N-bar high and low.
- Lagged 1m realized volatility and downside/upside semivariance.
- BTC 1m and 15m shock, plus CRV residual from a fixed rolling beta.
- CRV taker buy/sell ratio, OI change, premium, and liquidation count from completed intervals.
- UTC quarter-hour and weekday/weekend state.

The candidate should output separate `E[net_long]` and `E[net_short]`. Play only if the better side exceeds a prespecified threshold and the gap between directions is material. This directly implements the market-making paper's lesson that the economically correct objective is realized net outcome rather than fill probability [37].

### Required enrichment arithmetic

Let `W` be the event that the selected side reaches the TP net of path rules. Your unconditional range proxy is 0.644, but the build needs a directional, TP-specific base rate `p0`. For any gate G:

```text
pG        = count(W and G) / count(G)
lift      = pG / p0 - 1
play-rate = count(G) / total bars
green-rate= play-rate x hit-rate
```

Do not ask only whether `pG > 0.644`. That compares a side-specific TP label to a two-sided range label. Recompute the baseline under the exact same target.

### Failure case

Suppose a gate selects 5 bars/day with 80% hit-rate and +3 bps average net per play:

```text
play-rate      = 5 / 96 = 5.208%
hit-rate       = 80%
green-rate     = 5.208% x 80% = 4.167%
net/day at $100= 5 x $0.03 = $0.15
```

The 80% hit-rate sounds excellent, but economic output is small and four out of five calendar bars remain unused. That is not fake if reported honestly; it becomes fake only when hit-rate is presented as green-rate or scalability.

**Top three ways this section could be wrong:** CRV range may be mostly non-directional noise; prior range expansion may predict exhaustion instead of continuation; or TP selection may overfit the 0.6% range threshold. Confidence that P5 deserves simulator time is **medium**; confidence that it will pass is **low**.

## 8. BTC To CRV Lead-Lag Under One-Minute Latency

A tick-level study using HitBTC estimates that Bitcoin leads Cardano by **16 to 118 seconds**, with an average around **57 seconds** and monthly mean **56.5 seconds** [6]. It uses data from January 2019 to May 2021 for the lead estimates and finds a statistically significant downward trend in lead duration: Pearson correlation -0.4747 with p = 0.0093 and Spearman rho -0.4601 with p = 0.0120 [6]. It does not report transaction-cost profitability [6].

### Latency arithmetic

If your feature waits for a completed one-minute bar:

```text
Mean published lead    = 57 seconds
Bar completion delay   = 60 seconds
Remaining mean lead    = 57 - 60
                       = -3 seconds
```

At the upper observed lead:

```text
Maximum observed lead  = 118 seconds
Bar completion delay   = 60 seconds
Remaining upper-tail   = 58 seconds
```

That 58 seconds is before feed delivery, feature computation, decision, order transmission, and exchange matching. The mean opportunity is already gone. A 15-minute force-close does not restore the lead; holding longer cannot recover information already incorporated into CRV.

A cross-exchange BTC study is even more cautionary. It estimates Bitfinex leading Kraken by 12 seconds and Bitstamp leading Kraken by 11 seconds; its general lag estimates are 10 to 15 seconds [19]. A simple strategy shows gross profits in selected venue pairs, but including fees creates extreme losses; the backtest also uses midquotes and lacks full order books [19].

### What remains worth testing

Completed-1m BTC direction should not be marketed as lead-lag alpha. It can still be a **market-state feature**. A large BTC shock in the prior minute may distinguish high-information from ordinary CRV bars, and relative underreaction may persist in less liquid alts. But the hypothesis must be labeled "conditional diffusion after a completed shock," not "capturing the published 57-second lead."

For a true lead-lag build, ingest BTC aggregate trades or book ticker in event time and make a decision within a few seconds. That would be a different execution lane, not the present bar-open-only lane. If bar-open entry remains hard, the only causal use is the completed history available immediately before the open.

### Cost verdict

No retrieved BTC-to-alt paper supplies gross bps per trade. Therefore no honest 6 or 10 bps subtraction exists. Cross-exchange evidence shows that even visible gross lead-lag profit can disappear after fees [19]. Status: **reject as standalone; retain one fixed BTC-residual conditioner**.

**Top three ways this conclusion could be wrong:** CRV may lag BTC longer than Cardano did; Binance perp cross-asset propagation may differ from HitBTC spot; or the top tail of 118-second leads may be frequent enough to monetize. A live event-time study is needed for all three. Confidence in rejecting completed-1m standalone lead-lag is **high**.

## 9. Funding, Premium, Basis, And Open Interest

Funding is mechanically designed to keep perpetual futures near a target price through transfers between longs and shorts [40]. In practice, the cited design discussion notes that funding calculations can average information over the past eight hours rather than use only the current spot value [40]. This makes funding a slow positioning and basis variable, not naturally a fresh 15-minute shock.

The broad perpetual-futures study retrieved for this report covers multiple venues through December 2023. It defines basis as futures price minus spot price, examines liquidity and stress, but provides no explicit OI regression and no 5 to 30 minute directional-return test [39]. Its exact results concern spreads and liquidity, including an estimated -4.49 bps perpetual-futures coefficient for effective spreads, not alpha [39]. Subtracting your trading cost from that liquidity coefficient would be category error.

### Why interactions remain plausible

The useful hypothesis is joint state, not a one-variable rule. Define four descriptive cells from lagged price and OI changes:

| Price change | OI change | Hypothesis to test, not assumed fact | Candidate mapping |
|---|---|---|---|
| Up | Up | New leveraged demand may support continuation or create crowded-long reversal risk | P1/P5 versus P2 |
| Down | Up | New short positioning may support continuation or create squeeze risk | P1/P5 versus P2 |
| Up | Down | Position closing or short covering may be less persistent | P2/P6 |
| Down | Down | Long liquidation or general deleveraging may produce continuation then exhaustion | P1/P5 then P2/P6 |

Funding sign, premium, taker ratio, and liquidation flow should decide which mechanism is more credible. The signs themselves must not be hard-coded as labels.

### Data feasibility

Binance's USD-M open-interest-history endpoint supplies periods of 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, and 1d, with only the latest 30 days available through the endpoint [13]. The taker buy/sell endpoint similarly offers fixed periods and limited recent history [8]. This means a 400-day kline archive does not imply a 400-day OI/taker archive. You must either have already captured history from another source or begin a prospective dataset now.

Funding itself matters little as a direct cash flow for most 15-minute positions because a bar pays funding only if it crosses the venue's settlement timestamp. It can matter as a predictor or state even when no payment occurs. Keep actual funding cash flow in the simulator only on the relevant timestamp; keep funding level and change as causal features on every bar.

### Cost verdict

No retrieved paper reports a gross 15-minute funding/OI directional effect. Arithmetic is therefore **unknown**, not zero:

```text
Published comparable gross = unavailable
Comparable net at 6 bps     = unavailable
Comparable net at 10 bps    = unavailable
```

Status: **test OI x price x taker-flow interactions; reject funding sign and OI sign as standalone rules**.

**Top three ways this conclusion could be wrong:** a newer proprietary study may show a strong 15-minute effect; CRV's lower liquidity may preserve positioning information longer than BTC; or funding-window behavior may create a clock-specific edge. Confidence in the "state, not standalone" recommendation is **high**; confidence in any directional sign is **low**.

## 10. Trade Imbalance, OFI, And Book Imbalance Are Different Signals

The terms are often conflated, but your census should keep them separate.

1. **Taker trade imbalance** uses buyer-initiated versus seller-initiated executed volume.
2. **Order-flow imbalance** uses changes in best bid and ask prices and displayed sizes, including additions, cancellations, and executions.
3. **Static book imbalance** compares displayed bid and ask depth at a moment.
4. **Microprice** converts top-level prices and opposite-side sizes into a pressure-adjusted fair price.
5. **Multi-level depth imbalance** repeats the calculation over several levels or price bands.
6. **Liquidity/toxicity measures** such as Roll, Kyle, Amihud, and VPIN summarize state rather than a single directional event.

The classic order-book result finds a linear relation between order-flow imbalance and price changes, with a slope inversely proportional to market depth [35]. That establishes a mechanism: the same net flow moves price more in a thin book. It does not guarantee forecast power after aggregation to 15 minutes, because much of the measured relation can be contemporaneous impact.

YOUR VERIFIED INPUT gives the decisive repository result: **raw OFI at 15m+ has forecast R2 approximately zero**. Do not reopen the same feature under a new name. A new experiment is legitimate only if it changes at least one material dimension: event-time rather than bar aggregation, L2 rather than trades, residualized future outcome rather than contemporaneous return, or use as an entry veto rather than direction.

### Case study: taker strategy killed by fees

The live Binance market-maker study reports that its taker strategy earns about **+1 bp per round trip before fees**, but taker fees eliminate profitability. Under your floor:

```text
Published pre-fee edge = +1 bp
Your base cost          = -6 bps
Net                     = -5 bps

10 bps stress cost      = -10 bps
Net                     = -9 bps
```

That is a clean dead-on-arrival result for any claim that a generic microstructure classifier can be crossed aggressively without a much larger conditional edge. The same study notes that its slight maker profitability assumes the best possible 0.5 bp rebate and minimum-sized orders, with poor scalability [17]. Your taker lane cannot borrow that maker economics.

### What to test with your trades tape

Build lagged signed-volume features over 15 seconds, 30 seconds, 1 minute, 3 minutes, 5 minutes, and the completed 15-minute bar, but constrain them to a small prespecified set. Normalize by total volume and lagged volatility. Test whether flow predicts:

- Same-side TP before close.
- Opposite-side TP after an extreme, indicating exhaustion.
- Net outcome incremental to lagged return, range, and BTC state.
- Play/no-play value rather than direction.

If flow adds no incremental walk-forward net outcome after price and volume, stop. Statistical significance in a return regression is insufficient.

**Top three ways this section could be wrong:** your existing OFI may actually be trade imbalance rather than book OFI; CRV's event-time signal may be strong inside the bar even though 15m aggregate R2 is zero; or nonlinear thresholds may work despite linear R2 failure. Those possibilities justify one bounded incremental test, not a broad resurrection. Confidence that raw 15m OFI stays rejected is **very high**.

## 11. L2 Depth: What Tape Quality Is Needed

High-resolution evidence uses data much richer than klines. One BTC/USDT dataset contains **100 ms L2 updates and tick-by-tick trades**, but L2 still lacks individual order identities [37]. A live-maker study focuses on maker orders posted at the top bid or ask because a large fraction of volume executes at the touch [17]. This is a seconds-to-fill environment, not a 15-minute OHLC environment.

Binance's USD-M diff-depth stream can update at **100 ms, 250 ms, or 500 ms**, and correct reconstruction requires processing sequence IDs against a REST snapshot rather than simply appending messages [10]. Missing or out-of-order updates can manufacture imbalance. A robust collector must:

1. Buffer WebSocket updates.
2. Obtain the depth snapshot.
3. Discard events older than the snapshot.
4. Find the first event whose sequence range bridges the snapshot ID.
5. Apply bids and asks in order.
6. Reinitialize whenever continuity breaks.
7. Timestamp exchange event time, local receive time, and processing time.

Your current 400-day 15m and 1m klines plus trades cannot reconstruct historical cancellations or queue changes. That means the correct L2 study starts prospectively. It also means a positive result over a short new interval faces regime and sample-size risk.

### Which depth might retain forecast power?

The literature supports top-of-book relevance for immediate fills and next moves, while deeper levels may describe liquidity walls. But deeper displayed liquidity is easier to cancel and may not represent firm intent. Do not search hundreds of levels. Prespecify L1, L5, and a fixed basis-point band. Compute:

- Static bid/ask depth imbalance.
- OFI from changes at L1 and L5.
- Microprice minus midprice.
- Spread and depth-adjusted pressure.
- Cancellation-to-addition ratios.
- Time since last book reset or spread change.

Evaluate 1-second, 5-second, 30-second, 1-minute, 5-minute, and 15-minute targets. This explicitly tests decay. If predictive power exists at 5 seconds but vanishes by 1 minute, it is irrelevant to a bar-open 15m lane unless it can be sampled at the exact open and acted on immediately.

### Published realism warning

The BTC fill study says its simulator does not model latency competition, exact FIFO rank, competing market makers, or partial fills in full detail, and that public 100 ms data are inadequate for genuine HFT queue management [37]. Your strategy crosses as taker, so FIFO is less important, but latency, book depletion, and slippage remain.

**Cost verdict:** there is no retrieved costed 15-minute L2 effect for CRV. Status is **unknown**, with a high data-acquisition burden. Confidence that L2 can explain seconds-scale moves is **high**; confidence that it clears 6 bps over 15 minutes is **low**.

**Top three ways this section could be wrong:** L1 may be enough and deeper capture unnecessary; $100 size may make slippage almost negligible; or CRV's thinner book may lengthen signal decay. A short prospective shadow study can test all three before a production build.

## 12. Liquidation-Feed Signals: Continuation Versus Exhaustion

Liquidations are mechanically different from voluntary flow because risk controls force positions out. Yet the public feed is incomplete. Binance's liquidation-order snapshot stream pushes only the latest liquidation for each symbol within a 1,000 ms window [9]. During a cascade, multiple forced orders can occur inside that second, so summing public snapshots understates true volume and distorts event counts.

The strongest retrieved empirical counterexample studies seven BTC liquidation cascades from 2022 to 2025 [4]. It tests price, OI, top-trader long/short ratio, global account ratio, and taker buy/sell ratio using variance and lag-1 autocorrelation over multiple detrending and rolling windows [4]. No variable is event-invariant [4]. Price autocorrelation carries the warning in five of seven events but fails in two tariff-shock cases [4]. Rising variance is non-specific [4].

Taker-flow variance compression is the most interesting result: it falls before all six events with available data, with median Kendall tau between **-0.13 and -0.44** [4]. Four events lie below the fifth percentile of a 300-onset placebo distribution, but two of six overlap the placebo null [4]. This is a population-level precursor, not a trade trigger. The study reports no AUC, per-event lead time, or costed 15-minute direction.

### Two competing trade hypotheses

**Continuation hypothesis:** after a large same-side liquidation burst, price and taker flow remain aligned, OI continues to fall, and the next bar extends. This maps to P1/P5.

**Exhaustion hypothesis:** the liquidation burst removes weak positions, OI collapses, aggressive flow normalizes, and the next bar mean-reverts. This maps to P2/P6.

Both can be true at different cascade stages. Therefore define event age and state explicitly. At each bar open, use only liquidation snapshots completed before the open. Features may include prior 1m and 5m liquidation notional, side imbalance, count of non-empty snapshot seconds, OI drop, price move, taker ratio, and recovery from the extreme. Do not infer missing liquidation volume from the censored stream as if it were complete.

### Cost arithmetic

No published gross return is reported, so survival is unknown. Your test must estimate realized net directly. The family deserves simulator time only as a rare-event conditioner, which implies low play-rate and wide confidence intervals.

**Top three ways this section could be wrong:** public snapshots may correlate so strongly with total forced flow that censoring is harmless; CRV may behave more consistently than the seven BTC events; or the relevant continuation occurs inside the same bar and is unavailable at the next open. Confidence in rejecting a universal liquidation alarm is **high**; confidence in either continuation or reversal sign is **low**.

## 13. UTC Hour And Session Effects

Crypto trades continuously, but participation does not. A Bitcoin study using 1-minute Bitstamp observations from 2015 through 2018 finds noticeably higher volume and volatility during European and U.S. daytime hours, with both substantially higher on weekdays than weekends [33]. It does not report a costed directional strategy.

A broader study uses hourly Bitstamp data for 45 cryptocurrencies from January 1 to June 28, 2022, with UTC as the reference [23]. It reports that native coins and tokens tend to rise near **01:00**, **05:00**, and **20:00 UTC**, while native returns are mostly near zero or negative from **14:00 to 20:00** [23]. Native-coin volume commonly peaks during the LSE-NYSE overlap around **14:00 to 16:00**, and realized volatility is high around **12:00 to 16:00** [23]. The paper does not provide a universal bps-per-hour magnitude across the assets.

### What this means for your 15-minute lane

The defensible claim is that activity and volatility have clock structure. The indefensible claim is that buying CRV at 01:00 UTC or shorting it after 14:00 will clear 6 bps. Asset, venue, sample, daylight-saving treatment, and holding-period differences are too large.

Use UTC quarter-hour as a **stratification and interaction**, not 96 independent dummies. A parsimonious first wave could use:

- Asia opening block.
- Europe active block.
- Europe/U.S. overlap.
- U.S. late session.
- Weekend indicator.
- Funding-settlement proximity.

The exact block boundaries should be fixed before looking at CRV outcomes. Because NYSE and LSE local opens shift relative to UTC across daylight-saving changes, add a DST-regime flag rather than silently averaging incompatible clock periods.

### Measuring MFE/MAE asymmetry

For each UTC quarter-hour, report:

- Number of bars.
- Long and short median MFE.
- Long and short 75th-percentile MFE.
- Median MAE.
- Probability each TP is reached first.
- Force-close return conditional on no TP.
- Costed expectancy.
- Play-rate and green-rate.

Apply hierarchical shrinkage or combine adjacent hours. With approximately 400 days, each exact quarter-hour has only about 400 observations before train/test splitting. That is not enough for dozens of additional interactions without regularization.

**Answer to the user's direct question:** the literature supports systematic UTC activity and volatility, but it does **not** establish CRV 15m MFE/MAE asymmetry or survival above 6 bps. That remains unknown and must be measured on your tape.

**Top three ways this section could be wrong:** Bitstamp spot periodicity may not transport to Binance perps; CRV-specific token events may dominate global sessions; or DST and sample-era changes may erase the reported clock effects. Confidence in using session as a conditioner is **medium-high**; confidence in directional session alpha is **low**.

## 14. Volatility And Range Gates: How To Beat The 64.4% Baseline Honestly

Volatility is more forecastable than direction in much of the retrieved evidence. A Binance 1-minute microstructure study across BTC, ETH, XRP, SOL, and ADA reports realized-volatility prediction accuracy around **0.56 to 0.58**, while aggregate accuracy and AUC across several price-dynamic targets are about **0.53 to 0.54** [18]. Its look-ahead is approximately 1,500 one-minute bars, roughly one day, so it does not directly validate a 15-minute CRV gate [18]. Still, it supports the architectural separation of "will it move?" from "which way?"

The BTC fill study finds that high-volatility days have flatter fill curves at a given horizon, suggesting wider optimal quote distances [37]. That result concerns passive BTC spot quotes, but it illustrates why a fixed TP can behave differently across regimes.

### Candidate gates

Use only information completed before the entry open:

1. Prior 15m true range percentile.
2. Realized volatility from the last 5, 15, 30, and 60 completed 1m returns, reduced to a prespecified subset.
3. Bipower variation or jump proxy.
4. Upside and downside semivariance.
5. Volume percentile and trade-count percentile.
6. Spread/depth state if prospective L2 exists.
7. BTC volatility and CRV/BTC residual volatility.
8. UTC session and weekday/weekend.

The question "which gate raises winnable share above 64.4%?" cannot be answered from the external literature. More importantly, 64.4% is based on total high-low range >=0.6%, not your side-specific net TP label. Recompute the baseline under exact execution.

For each gate G:

```text
Base winnability       = winners / all eligible bars
Gated winnability      = winners within G / bars within G
Absolute lift          = gated - base
Relative lift          = gated / base - 1
Play-rate              = bars within G / all bars
Expected net/day       = plays/day x net/play x $100
```

Require lift in training and held-out folds. A gate that raises hit-rate from 55% to 70% but cuts play-rate from 50% to 5% may reduce total expected value. Conversely, low play-rate is acceptable if net per play rises enough and the result is reported honestly.

### Trailing stop as conditioner, not predictor

A trailing stop is an exit rule: it sells after a specified drawdown from the running maximum [34]. It cannot create directional information. Within a 15-minute forced-close lane, it may preserve early favorable movement, but it can also crystallize noise before a later TP. With only 1-minute reconstruction, the running high, running low, and trigger order inside each minute are unknown. Your pessimistic tie-break should therefore apply to trailing-stop paths as well.

Every additional trail distance and activation threshold is another trial. Start with no trail as the primary lane. If tested, use one volatility-scaled activation and one trail distance, both frozen before the final folds.

**Top three ways this section could be wrong:** 15-minute volatility may be less predictable than daily volatility; higher range may increase both MFE and MAE without improving expectancy; or a trailing stop may interact favorably with CRV jumps despite 1m ambiguity. Confidence in volatility as a play/no-play feature is **medium**; confidence in any specific gate raising 64.4% is **unknown**.

## 15. Candlestick Continuation And Reversal

The strongest promotional Bitcoin candlestick study reports **$38,349 net profit and a 3.54 profit factor** for classical Engulfing, plus **74.36% profitable trades and a 6.92 profit factor** for a reversed Kicker strategy [25]. Those numbers look impressive but cannot pass your cost filter because the accessible evidence does not state bar frequency, return per trade, transaction-cost threshold, or independent out-of-sample replication [25]. A dollar profit without starting capital and turnover is not a portable effect size.

The broader technical-rule literature is more sobering. The 14,919-rule study applies explicit multiple-testing corrections, yet its selected Bitcoin rules have negative out-of-sample annualized return, Sharpe, and Sortino in the first half of 2018 [22]. Another study of 69 parameterized rules uses 1-minute data and reports that some remain positive after costs, but the accessible findings provide neither a comparable 15-minute bps-per-trade estimate nor an out-of-sample multiple-testing result [21].

YOUR VERIFIED INPUT is more direct: the repository's 5m pattern families died under **0.1% round-trip fees** in August tests. Unless a new pattern uses materially different information, reopening names such as engulfing, hammer, doji, kicker, morning star, or three soldiers only expands the trial count.

### Why patterns fail as a family

OHLC patterns compress the same price path already represented by return, range, close location, wick ratios, and gap. In a continuous 24/7 perp market, many classical gap-based definitions lose their original market-open mechanism. Their thresholds are arbitrary, creating many hidden variants. The combination of small samples, publication selection, and transaction costs is therefore severe.

### Limited salvage

Do not build a pattern classifier. If desired, include three continuous geometric features in the P1/P2/P5 model:

```text
body        = (close - open) / lagged volatility
upper wick  = (high - max(open, close)) / lagged volatility
lower wick  = (min(open, close) - low) / lagged volatility
```

These avoid dozens of named thresholds. They still must be lagged: the just-opening bar has no body or wick yet.

**Cost verdict:** published gross bps are unavailable, so survival cannot be calculated. Your direct 10 bps failure controls. Status: **reject standalone candlesticks with high confidence**.

**Top three ways this section could be wrong:** a single continuous geometry feature may interact with volume; CRV may exhibit stable wick behavior around liquidations; or the August test may cover only one regime. None supports a new named-pattern sweep.

## 16. Post-2024 Regime Stability And Maker-Taker Shifts

Most positive directional evidence predates the market structure you will trade. The hourly BTC momentum/reversal sample ends in May 2020 [16]. BTC-to-ADA lead estimates end in May 2021 and already decline over time [6]. The Binance microstructure sample runs from January 2021 to July 2023 [18]. The broad UTC study covers only the first half of 2022 [23]. The technical-rule samples are older still, and their Bitcoin out-of-sample result fails in early 2018 [22].

The liquidation study is the principal source spanning 2024 and 2025, and its conclusion is instability: no variable works across all seven cascades [4]. This is counterevidence to claims that post-2024 leverage events obey one reusable warning signal.

Fee tier and execution role also matter. Binance's illustrative regular-user schedule lists 0.02% maker and 0.05% taker fees [11]. The favorable live-maker paper assumes a top-tier **-0.5 bp maker rebate** and **1.5 bp taker fee** [17]. Your internal model instead uses 2 bps taker per side plus 1 bp slippage per side. These are three different economic environments. A maker paper cannot validate a taker strategy, and a demo commission cannot be assumed to persist in production.

There is no retrieved evidence that a discrete "post-2024 maker-taker shift" improves a specific CRV 15m signal. The correct regime-stability label for every standalone family is therefore **not established**. Your 400-day sample is valuable precisely because it is closer to deployment, but one year still may contain only a few volatility and liquidation regimes.

### Required regime slices

At minimum report:

- First versus second half of the 400-day sample.
- High, medium, and low lagged-volatility states.
- Weekday versus weekend.
- Positive, near-zero, and negative funding states.
- Rising versus falling OI.
- BTC shock versus ordinary bars.
- Liquidation-event versus normal bars.
- Fee stress at 6, 8, and 10 bps.

Do not select the slices after seeing results. Stability means the sign and practical magnitude remain acceptable, not that every subgroup is individually significant.

**Top three ways this section could be wrong:** the old mechanisms may be structural and persist despite sample dates; CRV may have stable idiosyncratic behavior; or the last 400 days may be less representative than a longer old sample. Confidence that post-2024 transport is unproven is **very high**.

## 17. Data You Have, Data You Need, And What Cannot Be Backfilled

### Existing data

YOUR VERIFIED INPUT states:

- Approximately **38,400** Binance FAPI 15m bars over 400 days.
- Approximately **576,000** 1m bars.
- Open-time anchoring.
- Trade tape.
- Funding and OI availability.
- 15m TP paths reconstructed from 1m bars.
- Pessimistic tie-breaking within ambiguous minutes.

The count check is coherent:

```text
400 days x 96 15m bars/day
= 38,400 15m bars

400 days x 1,440 1m bars/day
= 576,000 1m bars
```

This is enough for price, volume, range, session, BTC-relative, and possibly trade-imbalance research. It is not enough for historical book OFI because klines and trades omit cancellations and displayed depth.

### Source-specific requirements

| Family | Minimum causal tape | What you currently appear to have | Gap |
|---|---|---|---|
| P1/P2/P3/P4/P5 | CRV 1m/15m OHLCV and exact open timestamps | Yes | None for baseline |
| P6 VWAP | Trades with price, quantity, buyer-maker flag, event time | Trade tape stated | Audit completeness |
| BTC lead/residual | Synchronized BTC and CRV 1m; event trades for true lead | CRV stated; BTC not explicit | Pull BTC; event-time needed for sub-minute lead |
| Funding | Funding rate, premium/index, settlement timestamps | Funding stated | Verify full 400-day coverage |
| OI | OI level at 5m or finer and timestamp | OI stated | Public endpoint only exposes latest 30 days [13] |
| Taker ratio | Buyer/seller taker volumes at 5m or trades-derived | Trades may permit derivation | Reconcile with public ratio |
| Liquidation | Continuous snapshot stream with side, price, quantity, event time | Not explicit | Must capture; public stream is censored [9] |
| L2 imbalance/OFI | Sequenced 100ms/250ms diff-depth plus snapshots | No historical L2 stated | Prospective capture [10] |
| Cross-venue | Synchronized event data and fee schedules | No | Outside current build |

### Timestamp audit

For each record preserve exchange open/event time, close time, local receive time if live, and ingestion time. Features at bar t open may use only records whose exchange timestamp is strictly before or equal to that open and that would have been received in time. Funding, OI, and ratio endpoints can publish after the interval they describe; timestamp by availability, not merely observation period.

For trades, verify buyer-maker interpretation and duplicate handling. For klines, use only finalized bars. For BTC residuals, align by event time and never forward-fill a later observation backward. For OI, do not treat a 5m endpoint observation as known at the start of its own interval.

### Sample-size reality

A 400-day sample has 38,400 calendar bars, but only about 2,000 plays if play-rate is 5.2%. Split across 11 folds, that averages approximately 182 plays per fold before regime slicing. Rare liquidation events will have far fewer. Statistical power must therefore be based on played outcomes, not raw bars.

**Top three ways this section could be wrong:** the trade/OI archives may already be complete; the strategy may play far more than five bars/day; or exchange publication latency may be negligible. The data audit should establish each point rather than assume it.

## 18. Simulator Specification For Honest 15m Execution

The simulator should be treated as an event-processing system, not a vectorized formula over bar highs and lows.

### Entry

At open time `T`, freeze features built from data available by `T`. Execute long or short at:

```text
Long entry  = open x (1 + entry_slippage)
Short entry = open x (1 - entry_slippage)
```

Charge the entry fee on executed notional. Binance explains fees as position value times fee rate in its worked futures examples [11]. Use your internal 0.02% side rate in the base run and the observed range only in sensitivity tests.

### TP path

Walk minute bars in chronological order. For a long, test whether each minute's high reaches the TP; for a short, whether its low reaches it. If a stop or trailing rule is added and both favorable and adverse thresholds occur in the same minute, choose the worse admissible ordering. This matches your pessimistic tie-break.

A pure TP-with-force-close lane does not need to invent an intraminute stop ordering. It still needs to account for gap-like movement between minute closes and next opens, execution price limits, and whether TP orders are modeled as taker or maker. Your premise says demo venue fills are taker reality, so do not grant maker fees to a touched limit unless live evidence establishes it.

### Force close

If no TP occurs, execute at the bar close with adverse exit slippage and charge the exit fee. Funding is charged only if the position crosses the actual funding timestamp. Never carry to the next bar.

### Label set

For each bar and side save:

- Gross TP/force-close return.
- Entry fee, exit fee, slippage, and funding separately.
- Net return.
- MFE and MAE from executed entry.
- Time to TP or close.
- Same-minute ambiguity flag.
- UTC bucket, volatility state, funding state, OI state, and event flags.
- Whether the action was long, short, or flat.

The model should rank `net_long`, `net_short`, and `net_flat=0`. Direction accuracy is secondary. A classifier can be right on direction and still lose if movement is smaller than 6 bps; the maker/taker experiment's approximately +1 bp pre-fee taker result is the concrete warning.

### Invariants

Assert automatically:

1. No feature timestamp is later than entry.
2. No position lasts more than 15 minutes.
3. Every played bar has exactly two fee events unless exchange logic says otherwise.
4. Net equals gross minus explicit components.
5. Random signals lose approximately the cost floor over enough plays.
6. Flat earns exactly zero.
7. Increasing costs never improves a fixed trade list.
8. Pessimistic tie-break never beats optimistic tie-break.
9. No strategy exceeds the reconciled oracle.
10. Long and short mirror tests behave symmetrically on synthetic paths.

**Top three ways this section could be wrong:** TP limits may genuinely fill as maker; actual slippage may be asymmetric; or 1m reconstruction may still be too coarse for a close TP. These are reasons to run shadow live execution, not reasons to grant optimistic fills.

## 19. Statistical Promotion And Trial Accounting

YOUR VERIFIED INPUT requires >=10 of 11 walk-forward folds positive, paired t > 2.228 at 10 degrees of freedom, neighbors within 20%, PBO-style <=5%, and a DSR/SPA ledger. This is unusually disciplined, but the details matter.

### Sign test arithmetic

Under a null of 50% probability that a fold is positive:

```text
P(10 or 11 positive)
= [C(11,10) + C(11,11)] / 2^11
= (11 + 1) / 2048
= 12 / 2048
= 0.005859375 one-sided
```

The symmetric two-sided probability is:

```text
2 x 0.005859375
= 0.01171875
```

Thus 10/11 is indeed <=0.05 and is stricter than the statement suggests. Nine of eleven would have one-sided p about 0.0327 but two-sided p about 0.0654, which helps explain why 10 is the safer requirement.

### Paired t test

The paired observation should be each fold's candidate-minus-benchmark net result, not eleven collections of correlated bar returns treated as independent. The benchmark should include P8 flat and relevant price-only baseline. The 2.228 threshold is the conventional two-sided 5% critical value at 10 df, but fold independence is approximate because adjacent market periods can share regimes.

### Plateau

"Neighbors within 20%" should mean neighboring parameter cells retain at least 80% of the selected cell's net effect and do not reverse sign. Apply it to TP, lookback, threshold, and gate dimensions. A broad plateau reduces sensitivity but does not correct for trying many families.

### PBO, DSR, And SPA

PBO's CSCV framework estimates the probability that the in-sample winner underperforms out of sample; its authors explicitly warn that ordinary hold-out methods can be unreliable for investment backtests [30]. DSR adjusts Sharpe evidence for multiple testing and non-Normal returns [27]. SPA uses a studentized statistic and a sample-dependent null to compare many alternatives while reducing sensitivity to irrelevant models [31].

Your birth ledger should record every hypothesis before results: family, code hash, data range, feature set, hyperparameter grid, cost assumptions, target, fold scheme, and reason for the trial. Correlated variants are not independent, but recording all of them permits an effective-trial estimate.

The old 1h lane's **14,408 historical looks** are un-ledgered. Do not combine its p-values or Sharpe with the new lane. Treat any imported feature as prior exploratory knowledge and demand full independent confirmation on untouched 15m data.

**Top three ways this section could be wrong:** fold outcomes may not be independent enough for a sign test; PBO <=5% may be unstable with only 11 folds; or effective trials may be far below raw ledger count. Report all three limitations. Confidence in the ledger requirement is **very high**.

## 20. Recommended Experimental Sequence

### Wave 0: repair and controls

1. Reconcile the oracle numbers.
2. Freeze cost cases at 6, 8, and 10 bps.
3. Run P7 random and P8 flat.
4. Reproduce known dead wr14, raw 15m OFI, and 5m patterns as regression tests, not new optimization targets.
5. Verify that next-open and bar-open timestamps are causal.

### Wave 1: price-only causal baselines

Implement one fixed representative each:

- P1: prior-return continuation.
- P2: prior-return reversal.
- P3: frozen RSI/wr feature, no standalone promotion.
- P4: one short/long SMA slope and deviation basis.
- P5: prior-range/channel breakout.
- P6: rolling VWAP deviation.
- P7: random with matched play-rate.
- P8: flat.

All use identical TP and force-close logic. This identifies whether complexity beats simple price structure.

### Wave 2: conditioners

Add one block at a time:

1. Volatility/range and UTC session.
2. BTC lagged shock and CRV residual.
3. OI change, funding, premium, and taker imbalance.
4. Liquidation event state if sufficient history exists.

Measure incremental fold-level net outcome relative to the same P5 base. A conditioner that improves hit-rate but worsens expectancy is rejected.

### Wave 3: model objective

Train a small, interpretable model on realized `net_long`, `net_short`, and flat. Gradient boosting may capture interactions, but begin with regularized linear/logistic or shallow trees so the trial surface is controlled. Use probability calibration only if it improves net thresholding out of sample.

### Wave 4: prospective microstructure

Collect synchronized CRV and BTC event trades, book ticker, 100ms or 250ms diff-depth, liquidation snapshots, OI, premium, and funding. First test decay at 1s, 5s, 30s, 1m, 5m, and 15m. Do not integrate L2 into the 15m production candidate until it adds net value after price, volatility, and taker flow.

### Wave 5: shadow execution

Run the candidate without capital at the exact intended bar opens. Record intended price, acknowledged price, fill price, fee, slippage, latency, TP touch, and close exit. Compare simulator versus demo and, when permitted, minimum-size live fills. The maker-order literature shows that fill assumptions can reverse economic conclusions [17].

### Stop rules

Terminate a family when:

- Best gross edge is <=6 bps before model uncertainty.
- 10 bps stress is strongly negative and 6 bps depends on one fold.
- Incremental effect disappears after price/volatility controls.
- Parameter neighbors fall below 80% of the peak.
- PBO-style estimate exceeds 5%.
- Fewer than 10 of 11 folds are positive.
- Trial-adjusted evidence fails.

This sequence spends simulator time on hypotheses that can change a decision and avoids rebranding known failures.

## 21. P1 To P8 Build Matrix

| Family | Standalone implementation | Permitted interactions | Explicit rejection condition | Current decision | Confidence |
|---|---|---|---|---|---|
| P1 momentum | Prior CRV return and channel continuation | BTC shock, OI up/down, taker flow, volatility, UTC | <=6 bps gross or failure of 10/11 folds | Test | Medium-low |
| P2 reversal | Prior extreme and close-location reversal | OI flush, liquidation, VWAP deviation, taker reversal | Edge exists only after same-bar information | Test | Medium-low |
| P3 RSI-fade | No new standalone sweep | One frozen oscillator feature in P2 | Any attempt to ignore wr14 -14.64% | Reject standalone | High |
| P4 SMA carry | One short/long slope basis | Volatility and BTC residual | Narrow isolated lookback peak | Feature only | Medium-high |
| P5 range-breakout | Prior channel/range state predicts side-specific TP | Volatility, session, BTC, derivatives state | No held-out net lift after 6 bps | Primary candidate | Medium |
| P6 VWAP deviation | One causal rolling VWAP and one funding-window VWAP | Flow/toxicity determines fade versus continuation | Naked fade without state | Feature only | Medium-high |
| P7 random | Random side and matched random play mask | Match every candidate's play-rate | Random unexpectedly wins, indicating leakage or noise | Mandatory control | Very high |
| P8 flat | No trades | None | Never reject; it is the zero-return benchmark | Mandatory benchmark | Very high |

P7 must be matched on play-rate because a random strategy that plays 5% of bars pays far less total cost than one that plays 100%. P8 reveals whether the entire candidate is worth trading. The meaningful comparison is fold-level net return, net per play, and drawdown against both controls.

A model that mostly selects P8 flat can still be useful. The public-data BTC study concludes that selective execution may be more realistic than an aggressive standalone market maker [37]. In your lane, abstention is an action, not a failure.

## 22. Edge Cases And Failure Scenarios

### Both sides look winnable in hindsight

A bar can move far above and below the open. Without intraminute order, both long and short labels may appear successful. Your 1m pessimistic path should prevent granting both if their threshold ordering is ambiguous. For model training, save ambiguity and consider excluding those bars from the primary label while retaining them for worst-case stress.

### TP touch without executable depth

At $100, depth failure is unlikely in ordinary CRV conditions, but a single print can touch TP without sufficient executable quantity at that price. Trades and L2 shadow data should verify fill probability. Do not assume a touched high or low guarantees full execution during a jump.

### Fee discontinuity

Your observed demo commission varies from 0.011% to 0.02% per side. A strategy that passes only at 0.011% is not robust to the modeled worst case. Store actual fee by fill and maintain the 6 bps promotion floor.

### Funding boundary

A 15-minute position crossing funding may incur or receive a payment. A strategy can accidentally learn settlement-hour behavior while the simulator omits the cash flow. Apply actual funding at the exact timestamp and test settlement bars separately.

### Missing OI and ratio history

Binance public statistics expose limited recent history [13][8]. Joining 30 days of OI to 400 days of prices can create changing sample composition. Compare price-only models on the exact derivatives-data subset before attributing improvement to OI.

### Liquidation censoring

The 1-second snapshot drops additional liquidations per symbol within the window [9]. Do not interpret zero snapshots as zero liquidations or use count as exact event volume.

### Regime concentration

Five "sure" bars per day average 2,000 plays over 400 days, but they may cluster in a handful of crisis weeks. Report contribution by week and cap the percentage of total PnL attributable to the best day, week, and month.

### Long-short asymmetry

CRV can have different upside and downside jump behavior. Train and report long and short outcomes separately before pooling. A pooled model can hide that one side funds the other's losses.

### Target optimization

Trying many TPs can manufacture a smooth-looking winner. Prespecify a small TP grid derived from economic hurdles, and require neighbor stability. A TP smaller than 6 bps gross is arithmetically dead under your base cost.

### Bar-open slippage

The official kline open may be a trade, not the price available after your decision reaches the exchange. Shadow execution must estimate decision-to-fill slippage. The 1 bp assumption is a budget, not an observed guarantee.

## 23. Synthesis: Mechanism, Horizon, Evidence, And Trade-Offs

The credible families divide into three time scales.

### Event-to-seconds signals

BTC lead-lag, book imbalance, microprice, and OFI are strongest conceptually at event or seconds horizons. BTC leads ADA by about 57 seconds on average in the cited historical sample [6]; cross-exchange BTC lags are only 10 to 15 seconds [19]. A completed 1m feature arrives too late for the mean lead. L2 can update at 100ms [10], but your historical klines cannot reconstruct it. The trade-off is better immediate forecast power versus greater latency, data-quality, and execution sensitivity.

### Five-to-thirty-minute state interactions

Lagged return, range, volume, BTC residual, taker flow, OI, premium, liquidation aftermath, and UTC session can plausibly condition a full 15-minute bar. Yet only the older hourly timing paper gives a nearby gross return, and its +9 bps best case leaves +3 bps at your floor and -1 bp at 10 bps [16]. The trade-off is lower latency sensitivity but weaker published effect and stronger regime dependence.

### Slow state variables

Funding, longer realized volatility, SMA, and session structure evolve over hours or days. They can decide when not to trade, but they are unlikely to provide a fresh directional impulse at each 15-minute open. The trade-off is stability and ease of collection versus low standalone information.

These groups should not compete in one undifferentiated feature tournament. The P5 range-breakout supplies the action mechanism; volatility/session estimates whether enough movement is likely; BTC and taker flow estimate information direction; OI/funding/premium classify leverage state; liquidation marks exceptional forced-flow regimes; P8 permits abstention. This is one conditional decision system, not a bag of indicators.

The largest non-obvious tension is between your strong movement statistics and weak attainable alpha. A 0.849% average range is more than fourteen times the 0.06% cost, yet the realistic target is only 0.02% to 0.05% net. The missing value is lost to direction uncertainty, path order, entry location, force-close, costs, and selection error. More range does not solve those problems automatically.

The second tension is between prediction and economics. Microstructure classifiers can predict immediate moves, but the cited live taker strategy earns only about 1 bp gross and is killed by fees. Conversely, a coarse hourly timing cell earns 9 bps gross but is old, uncosted, and not 15m CRV. The build must require both statistical and economic relevance.

The third tension is between selectivity and reported success. Five perfect bars/day sounds like 100% hit-rate, but it is only 5.208% play-rate and 5.208% green-rate under your identity. Selectivity is economically valid when it raises expected net per unit of turnover; it becomes misleading only when denominator changes are hidden.

### Top three ways the report's synthesis could be wrong

1. **Transport failure in either direction**: BTC, ADA, Bitstamp spot, and old multi-asset samples may understate or overstate current CRVUSDT perp predictability. No source proves the transport.
2. **Internal accounting ambiguity**: the oracle inconsistency may reflect a legitimate but unstated denominator. If reconciled differently, the 2%-of-oracle prior and simulator bug threshold may change materially.
3. **Unobserved execution advantage**: your actual $100 fills might cost less than 6 bps, or a live event-time signal might act before the published lead decays. Conversely, demo fills may be too optimistic. Shadow execution is the only resolution.

## 24. Final VERDICT

### Adopt now

**1. Adopt P5 as the primary simulator family: confidence MEDIUM.**

Build a **net-outcome-ranked, volatility-and-session-conditioned range-breakout**. Use only lagged inputs at the bar open. Predict separate long and short realized net outcomes under the exact TP/force-close path. Published technical evidence gives filter/channel rules the strongest relative standing, although Bitcoin out-of-sample failure prevents a high-confidence claim [22].

**2. Adopt P7 random and P8 flat controls: confidence VERY HIGH.**

Random should lose approximately 6 bps per played bar before noise; flat earns zero. Match random play-rate to each candidate. If random wins or increasing costs improves results, suspect leakage or accounting error.

**3. Adopt volatility, UTC session, BTC residual, OI change, funding/premium, and taker flow as conditioners: confidence MEDIUM.**

Do not give any one variable a fixed direction. Their job is to raise side-specific TP probability or veto toxic bars. UTC studies support activity periodicity but not 6 bps direction [33][23]. Funding/OI research does not provide a costed 15m coefficient [39][40].

**4. Adopt realized net outcome as the optimization target: confidence VERY HIGH.**

The maker literature explicitly finds that fill probability and profitability differ and that net-outcome ranking is the economically relevant objective [37]. Your own cost arithmetic makes direction accuracy insufficient.

**5. Adopt the birth trial ledger and quarantine old looks: confidence VERY HIGH.**

Record every trial from inception. Use PBO-style, DSR, and SPA alongside walk-forward folds [31][27][30]. Do not claim clean trial-adjusted evidence from the old 14,408-look 1h lane.

### Reject now

**1. Reject raw OFI at 15m+: confidence VERY HIGH.**

The killing number is YOUR VERIFIED INPUT: forecast R2 approximately **0**. Seconds-scale literature does not overturn your horizon-specific result.

**2. Reject wr14/standalone oscillator fade: confidence VERY HIGH.**

The killing number is YOUR VERIFIED INPUT: **-14.64%** under honest next-open fills. Keep at most one frozen oscillator feature inside P2.

**3. Reject standalone 5m candlestick/pattern families: confidence HIGH.**

The killing result is YOUR VERIFIED INPUT: failure under **0.1% round-trip fees**. Promotional candlestick work lacks comparable bps/trade, costs, frequency, and independent OOS evidence [25].

**4. Reject completed-1m BTC lead-lag as standalone: confidence HIGH.**

The killing arithmetic is **57-second mean lead - 60-second completed bar = -3 seconds**, before execution [6]. Use event-time BTC only in a different future lane.

**5. Reject naked funding-sign, OI-sign, UTC-hour, and liquidation-sign rules: confidence HIGH.**

No retrieved source provides a costed 15-minute directional effect. The seven-event liquidation study explicitly finds no invariant predictor [4].

**6. Reject any gross claim <=6 bps: confidence VERY HIGH.**

At your base floor, <=6 bps becomes <=0 before model error. The live taker example's +1 bp gross becomes **-5 bps net** at your floor.

### What remains unknown

- Whether any volatility gate raises your exact side-specific winnable rate above its properly recomputed baseline.
- Whether CRV has systematic 15m MFE/MAE asymmetry by UTC quarter-hour.
- Whether OI x price x taker-flow interactions produce >8 to 11 bps gross per selected bar.
- Whether post-liquidation continuation or exhaustion dominates at the next CRV bar open.
- Whether prospective L2 adds incremental 15m net value beyond trades and price.
- Whether the true production round trip is closer to 4.2, 6, 8, or 10 bps.
- Whether the oracle's +49.6%, +0.345%, and approximately 0.3% cap use different denominators.

### Single best signal to build

**Build this first:**

> At each CRVUSDT 15-minute open, score long, short, and flat using a P5 prior-range/channel-breakout core; gate it with lagged 1m realized volatility and UTC session; add one lagged BTC-relative shock; and use OI change, premium/funding, and taker buy/sell imbalance as interaction/veto features. Train directly on realized net outcome under 6 bps, require survival at 10 bps, and permit flat whenever predicted net is below threshold.

This is the best literature-consistent candidate, not a literature-proven edge. It combines the strongest relevant price-only family, the fact that volatility is more predictable than direction, the short half-life of BTC information, the absence of standalone funding/OI evidence, and the economic lesson that net outcome must replace raw hit probability [6][18][22][37]. Confidence that it is the **right first experiment** is **medium-high**. Confidence that it will pass your promotion bar is **low-to-medium**.

### Final build order

1. **Stop and reconcile the oracle.**
2. **Lock 6/8/10 bps costs and all denominator definitions.**
3. **Run P1-P8 causal baselines with random and flat controls.**
4. **Promote P5 as the core only if it has positive costed fold expectancy.**
5. **Add volatility/session, then BTC, then derivatives-state blocks one at a time.**
6. **Do not add L2 until prospective decay tests show value at 1m to 15m.**
7. **Shadow trade at $100 notional and replace assumed slippage with observed distributions.**
8. **Promote only at >=10/11 positive folds, paired t >2.228, neighbor plateau, PBO-style <=5%, and trial-adjusted DSR/SPA evidence.**

The honest conclusion is narrow: **there is no imported 15-minute CRV alpha here, but there is one defensible research build.** Everything else is either a conditioner, a control, a different latency lane, or already dead by your own numbers.

## References

1. *Seasonality, Trend-following, and Mean reversion in Bitcoin*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4081000
2. *Forecasting Bitcoin price movements using multivariate Hawkes ...*. https://link.springer.com/article/10.1007/s10203-026-00570-z
3. *Time-Series and Cross-Sectional Momentum in the ...*. https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf
4. *Where does the criticality live?Early-warning signals are ...*. https://arxiv.org/html/2607.27070v1
5. *Intraday return predictability in the cryptocurrency markets ...*. https://www.sciencedirect.com/science/article/pii/S1062940822000833
6. *Pdf - Business Perspectives*. https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/17735/IMFI_2023_01_Anderson.pdf
7. *Explainable Patterns in Cryptocurrency Microstructure*. https://arxiv.org/html/2602.00776v1
8. *Taker Buysell Volume | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Taker-BuySell-Volume
9. *Liquidation Order Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Liquidation-Order-Streams
10. *Diff Book Depth Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Diff-Book-Depth-Streams
11. *Binance Futures Fee Structure & Fee Calculations | Binance Futures,Binance Fee Structure,Binance Fee Calculations*. https://www.binance.com/en/support/faq/detail/360033544231
12. *Measuring the engine of a liquidation cascade: subcritical branching inside a first-order transition*. https://arxiv.org/abs/2608.03616
13. *Open Interest Statistics | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics
14. *High-Frequency Forecasting of Bitcoin Volatility: Evaluating HAR Models with Realised Semivariance and Jump Components Raheleh Sarrafshirazi A Thesis In The*. https://spectrum.library.concordia.ca/id/eprint/995904/1/Sarrafshirazi_MSc_F2025.pdf
15. *mpra.ub.uni-muenchen.de*. https://mpra.ub.uni-muenchen.de/122529/1/MPRA_paper_122529.pdf
16. *Intraday return predictability in the cryptocurrency markets: momentum, reversal, or both*. https://www.cuats.co.uk/wp-content/uploads/2026/02/ssrn-4080253.pdf
17. *The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns Trade-Off*. https://arxiv.org/pdf/2502.18625
18. *stoye.economics.cornell.edu*. https://stoye.economics.cornell.edu/docs/Easley_ssrn-4814346.pdf
19. *HIGH FREQUENCY LEAD-LAG RELATIONSHIPS IN THE BITCOIN MARKET*. https://research-api.cbs.dk/ws/portalfiles/portal/59795067/612646_High_Frequency_Lead_Lag_Relationships_in_The_Bitcoin_Market.pdf
20. *Fundamentals of Perpetual Futures*. https://arxiv.org/pdf/2212.06888
21. *Technical analysis in cryptocurrency markets: Do transaction ...*. https://www.sciencedirect.com/science/article/pii/S1042443122000816
22. *Technical trading and cryptocurrencies | Annals of Operations ...*. https://link.springer.com/article/10.1007/s10479-019-03357-1
23. *Intraday and daily dynamics of cryptocurrency - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1059056024006506
24. *Machine Learning-Based Bitcoin Trading Under Transaction ...*. https://arxiv.org/pdf/2606.00060
25. *Optimizing candlesticks patterns for Bitcoin's trading ...*. https://link.springer.com/article/10.1007/s11156-021-00973-6
26. *The Probability of Backtest Overfitting by David H. Bailey, Jonathan Borwein, Marcos Lopez de Prado, Qiji Jim Zhu :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253
27. *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality by David H. Bailey, Marcos Lopez de Prado :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
28. *Order-Flow Imbalance and Short-Horizon Return Predictability in Cryptocurrency Markets by Rem Vafin :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6938742
29. [<div>
 Perpetual Futures and Basis Risk: <span>Evidence from Cryptocurrency</span>
</div> by Will Gornall, Martin Rinaldi, Yizhou Xiao :: SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5036933)
30. *The Probability of Backtest Overfitting by David H. Bailey, Jonathan Borwein, Marcos Lopez de Prado, Qiji Jim Zhu :: SSRN*. https://papers.ssrn.com/sol3/Papers.cfm?abstract_id=2326253
31. *A Test for Superior Predictive Ability by Peter Reinhard Hansen :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=264569
32. *A Test for Superior Predictive Ability | JSTOR*. https://www.jstor.org/stable/27638834
33. *Time-of-day periodicities of trading volume and volatility in Bitcoin exchange: Does the stock market matter? - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1544612319301904
34. *Optimal Trading with a Trailing Stop*. https://arxiv.org/abs/1701.03960
35. *The Price Impact of Order Book Events*. https://arxiv.org/abs/1011.6402
36. *Perpetual Futures Pricing - Ackerer - 2026 - Mathematical Finance - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/full/10.1111/mafi.70018
37. *Fill Probability Is Not Enough: Empirical Fill Modeling and Net-Outcome Prediction for BTC/USDT Market Making*. https://tfa-epfl.ch/research/papers/Fill-Probability.pdf
38. [<div>
 Order Flow Imbalance and the Decay of Price <span>Impact in CME Ether Future</span>
</div> by Tony Li :: SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6772279)
39. *Perpetual Futures and Basis Risk: Evidence from Cryptocurrency*. https://www.aeaweb.org/conference/2026/program/paper/ByyFEfr4
40. *Designing funding rates for perpetual futures in cryptocurrency markets*. https://arxiv.org/html/2506.08573v1
