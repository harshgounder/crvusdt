# CRVUSDT Maker Execution: Diagnostic GO, Registry NO-GO

## Executive Summary

- **Production Decision**: The current maker-executed CRVUSDT registry is a **NO-GO for production, 95% confidence**. The fee advantage from replacing the backtest's taker-taker assumption with maker-maker is only **6 bp per completed round trip**, while the supplied demo results are **-18.3 to -75.9 bp per exit**, with a supplied registry mean of **-43 bp per exit**. Moreover, the loop producing those losses is already post-only maker. Fee optimization cannot explain, much less repair, a deficit that is roughly 3 to 13 times the maximum fee saving.

- **Research Decision**: A tightly instrumented **two-week maker diagnostic is a GO, 95% confidence**, but it is an execution experiment, not a continuation of the present un-reconciled paper book. Every signal must receive an immutable ID; queue-ahead, BBO, depth, partial fills, cancellations, fees, funding, and signed markouts must be captured; the six orphan positions must be excluded and preferably closed before the experiment.

- **Backtest Survivors**: On the supplied folds 1-8 next-open test, candle3 remains **+10.54% over 438 trades**, rsi_fade remains **+9.02% over 382**, and zscore remains **+11.07% over 93**. WR14 changes from **+5.26% same-close to -14.64% next-open over the same 381 trades**. This timing flip is too large to call an execution detail: WR14 is a **NO-GO, 90% confidence**, unless a separate passive-entry experiment establishes realized improvement rather than hypothetical fee savings.

- **Fee Reconstruction**: Under a linear per-trade attribution of the supplied aggregate returns, next-open candle3 is **+2.4064 bp/trade taker-taker**, **+5.4064 bp maker-entry/taker-exit**, and **+8.4064 bp maker-maker**. RSI_fade is **+2.3613**, **+5.3613**, and **+8.3613 bp/trade**; zscore is **+11.9032**, **+14.9032**, and **+17.9032 bp/trade**. WR14 is **-3.8425**, **-0.8425**, and only **+2.1575 bp/trade**, respectively. Thus only candle3, rsi_fade, and zscore remain positive in every modeled fee cell.

- **Fill-Rate Reality**: No defensible single CRV fill percentage can be inferred from daily volume alone. Fill probability is conditional on price distance, time horizon, queue ahead, order size, cancellations, competing market-order flow, and the contemporaneous book state [2]. Under an explicitly labeled competing-risk planning model with a **$2,500 queue ahead**, **10% of one-side hourly turnover reaching the selected level**, and a **one-per-hour away hazard**, the user's $0.5M-$2M daily-volume range implies only about **14.93%-46.03% useful fills within 30 minutes**. Changing queue ahead from $500 to $5,000 expands that modeled range to roughly **7.82%-88.45%**. This is a scenario envelope, not an empirical estimate.

- **Touch Is Not Fill**: A best-bid or best-ask touch does not establish a fill. Conservative queue simulation requires traded volume to consume queue ahead and cross through the order; a BTC/USDT study used precisely that crossed-through convention [5]. Binance level-2 data cannot identify exact FIFO position by itself, and latency and partial fills add further uncertainty [5]. Any demo report that counts a touch as a fill will materially overstate executable performance.

- **Adverse Selection Is the Missing Ledger**: The requested continuation rates for filled 3-red-closes, RSI(7)<25, z<-1.5, and WR14<-80 longs were not included in the verified lab facts. Therefore, their empirical loser-side markout distributions cannot be truthfully reconstructed. This is not a small omission: passive fills occur when opposing flow reaches the quote, so fill selection and subsequent markout must be measured jointly. A live BTC perpetual study found fill rates varying from the low 30% range to above 90% by queue state and one-second queue-bin markouts from about **-0.058 to -1.157 bp** [11], but those BTC figures are benchmarks, not CRV parameters.

- **Fee Budget For Adverse Selection**: The next-open maker-maker edge budgets before any unmodeled maker markout are just **8.4064 bp candle3**, **8.3613 bp rsi_fade**, **17.9032 bp zscore**, and **2.1575 bp WR14** per completed trade. If combined entry and exit adverse markout is more negative than those values, each modeled edge disappears. WR14 has almost no room for queue toxicity, cancellation asymmetry, or forced taker exits.

- **Venue Decision**: CRV perpetuals were observable on Binance, OKX, Bybit, Bitget, and Gate in the researched snapshots. Binance showed about **$50,486.59** total displayed notional within 10 bp and **$968,286.19** within 100 bp [6]; OKX showed about **$29,801.76** and **$992,622.78** [28]; Bybit about **$24,297.20** and **$726,695.21** [29]; Bitget about **$51,801.94** and **$898,471.29** [30]. These one-instant snapshots do not establish typical depth, queue turnover, latency, or fill quality. Venue migration is a **NO-GO pending at least seven days of synchronized depth and markout observations, 80% confidence**.

- **Mutation Decisions**: EVO-0002 adds 145 trades for only **+0.16 percentage point next-open total return** relative to baseline candle3, or **+0.1103 bp per added trade** under linear attribution. It is a **NO-GO for promotion, 85% confidence**. EVO-0003 at threshold 1.5 adds 37 trades but changes next-open total return from **+11.07% to +10.11%**, a marginal **-2.5946 bp per added trade**; keep 2.0 and reject 1.5, **90% confidence**. EVO-0004 remains rejected at **-2.06%**, **99% confidence**.

- **Success Standard**: The next two weeks pass only if the ledger reconciles **100%** to exchange orders, trades, commissions, funding, and realized P&L; the 30-minute useful-fill point estimate is at least **30%** with a 90% Wilson lower bound at least **20%**; 30-minute signed entry markout averages at least **-3 bp**; paired all-signal net uplift versus next-open taker-taker is positive with a nonnegative one-sided 90% dependence-aware bootstrap lower bound; and no strategy is worse than **-10 bp per completed trade** after at least 10 fills. Failure of reconciliation is an automatic fail, not an inconclusive result.

The central answer is therefore precise: **maker execution is plausible as a research mechanism on CRVUSDT, but it has not rescued this registry and cannot rescue the observed paper losses through fee savings alone.**

## 1. Evidence Boundary: What Can and Cannot Be Claimed

### 1.1 The lab record is the primary evidence for this decision

All strategy results in this report are calculations from the execution-verified inputs supplied in the query: **9,601 one-hour CRVUSDT bars from 2025-07-07 through 2026-08-11**, an 11-fold walk-forward with 60-day training, 30-day testing, and 30-day rolling steps, plus the supplied Binance demo ledger. Those values are treated as the experiment record, not as facts recovered from an external website. External citations support market-microstructure claims, model structure, exchange mechanics, and venue observations; they do not independently validate the private lab outputs.

That distinction matters because it prevents two common errors. First, a public BTC study cannot certify a CRV strategy result. Second, a fee schedule cannot prove that the demo's post-only orders actually earned maker treatment on every fill. The only way to prove the latter is reconciliation at the order, trade, and income-event levels. Binance documents an income-history endpoint covering income types including realized P&L, funding fees, and commissions [26]. The new-order interface also supports `GTX`, the post-only time-in-force used to keep a limit order from taking liquidity [25].

The supplied census is internally insufficient for trade-level attribution: there are **110 registry exits**, but only **24 commission records**, **one funding event**, and **two realized-P&L records totaling +6.70 USDT demo**. That does not necessarily prove an exchange error. It may reflect endpoint windows, aggregation, account mode, incomplete pagination, symbol filters, event types, or an application-ledger bug. It does prove that the current summary cannot establish fee treatment and realized return for every registry exit.

### 1.2 The requested adverse-selection numbers are not present

The query asks for the historical continuation rates of the loser side after 3 red closes, RSI(7)<25, z<-1.5, and WR14<-80. The supplied facts contain aggregate strategy return, trade count, timing variants, and two sets of fold totals. They do not contain, for each signal and filled passive order:

1. Whether the quote was touched.
2. Whether queue ahead was depleted.
3. Partial versus complete filled quantity.
4. Midprice at 1 second, 5 seconds, 1 minute, 5 minutes, 30 minutes, and 1 hour.
5. Maximum adverse and favorable excursion after fill.
6. Whether the underlying signal continued before reversal.
7. Exit order type and exit-side markout.

Accordingly, any statement such as "62% of filled RSI fades continue lower" would be invented. The correct output is an identifiable formula, break-even continuation rates under explicit stress assumptions, and an experiment that measures the missing variables.

### 1.3 Decision-ready insight

The report can make a high-confidence production decision despite the missing continuation ledger because the existing maker loop is already losing far more than the maximum fee delta. It cannot make a high-confidence causal decomposition among signal decay, adverse selection, regime shift, exit logic, accounting defects, and implementation mismatch. The next experiment must identify those causes rather than generate another undifferentiated total-return number.

## 2. The Supplied Walk-Forward Record: Three Timing Survivors and One Flip

### 2.1 Exact folds 1-8 results

| Strategy | Same-close honest, folds 1-8 | Trades | Next-open | Trades | Timing classification |
|---|---:|---:|---:|---:|---|
| wr14 | **+5.26%** | **381** | **-14.64%** | **381** | Flips sign |
| candle3 | **+12.70%** | **438** | **+10.54%** | **438** | Survives |
| rsi_fade | **+10.58%** | **382** | **+9.02%** | **382** | Survives |
| zscore | **+11.40%** | **93** | **+11.07%** | **93** | Survives |

Source: verified lab facts supplied in the query.

The decisive contrast is not the rank ordering. It is the magnitude of degradation when the fill is moved from an unavailable same-close assumption to next-open execution. WR14 loses **19.90 percentage points**, while candle3 loses **2.16**, rsi_fade **1.56**, and zscore only **0.33 percentage point**.

Step by step, the linear timing penalty per trade is:

- WR14: `(-14.64 - 5.26) x 100 / 381 = -5.2231 bp/trade`.
- Candle3: `(10.54 - 12.70) x 100 / 438 = -0.4932 bp/trade`.
- RSI_fade: `(9.02 - 10.58) x 100 / 382 = -0.4084 bp/trade`.
- Zscore: `(11.07 - 11.40) x 100 / 93 = -0.3548 bp/trade`.

WR14's timing penalty is more than 10 times the other three. Since its trade count is unchanged, this is not a frequency effect. It is a price-path and execution-time effect. Passive entry might recover some of that difference if orders fill at favorable retracements, but that creates selection: signals that retrace fill, while signals that immediately reverse upward may leave the bid unfilled. An all-signal comparison must assign zero realized P&L to nonfills rather than reporting only profitable completed orders. A queue-aware BTC execution study likewise evaluates unified net outcomes rather than treating fill prediction alone as profitability [5].

### 2.2 Full 11-fold totals do not reverse the timing diagnosis

| Strategy | Full-window total return, 11 folds |
|---|---:|
| candle3 | **+14.91%** |
| wr14 | **+12.14%** |
| rsi_fade | **+10.90%** |
| zscore | **+10.54%** |

Source: verified lab facts supplied in the query.

WR14's **+12.14%** full-window same-close result should not supersede its **-14.64%** next-open result. The former answers whether the signal and same-close convention co-occurred profitably over 11 folds. The latter answers whether the first eight honest folds survived a simple executable delay. For execution selection, the latter is more relevant.

The last three WR14 fold returns, **+13.8%, +43.5%, and +51.8%**, also explain why its 11-fold aggregate appears attractive despite earlier instability. That concentration may reflect a real regime, but it also means that a single pooled total hides temporal dependence. A maker overlay cannot be assumed to preserve a payoff concentrated in a few late folds.

### 2.3 Geometric sensitivity does not alter the ranking

If each strategy's aggregate total return is interpreted as compounded rather than linearly additive, the implied constant per-trade return is

`r = 10,000 x ((1 + R)^(1/N) - 1)`.

Using the supplied folds 1-8 totals:

| Strategy | Same-close geometric bp/trade | Next-open geometric bp/trade |
|---|---:|---:|
| wr14 | **+1.3456** | **-4.1538** |
| candle3 | **+2.7300** | **+2.2881** |
| rsi_fade | **+2.6330** | **+2.2610** |
| zscore | **+11.6150** | **+11.2957** |

The report uses linear attribution for the fee table because a fixed round-trip fee is naturally expressed as a fixed basis-point adjustment per completed trade. The geometric table is a sensitivity check. It leads to the same conclusion: three strategies remain positive next-open; WR14 does not.

### 2.4 Decision-ready insight

Candle3, rsi_fade, and zscore deserve execution research because they survive a basic timing perturbation. WR14 does not earn that presumption. Its passive-entry branch must be treated as a new strategy with selection-aware accounting, not a cheaper implementation of the old one.

## 3. Fold Dispersion: Why Aggregate Return Is Not Reliability

### 3.1 Exact fold paths

| Fold | WR14 net | Candle3 net |
|---:|---:|---:|
| 1 | **-6.6%** | **-20.13%** |
| 2 | **-22.8%** | **+6.49%** |
| 3 | **+20.3%** | **+27.74%** |
| 4 | **+5.6%** | **+14.22%** |
| 5 | **+34.4%** | **+20.71%** |
| 6 | **-9.6%** | **+29.39%** |
| 7 | **-15.1%** | **-7.25%** |
| 8 | **+11.3%** | **+20.30%** |
| 9 | **+13.8%** | **+5.16%** |
| 10 | **+43.5%** | **+2.65%** |
| 11 | **+51.8%** | **+48.05%** |

Source: verified lab facts supplied in the query.

For WR14:

1. Sum of fold returns = **126.6 percentage points**.
2. Mean = `126.6 / 11 = 11.5091%`.
3. Sample standard deviation = **24.3864 percentage points**.
4. Standard error under an independence approximation = `24.3864 / sqrt(11) = 7.3528`.
5. Descriptive t-statistic = `11.5091 / 7.3528 = 1.5653`.
6. Positive folds = **7**; negative folds = **4**.
7. Range = **-22.8% to +51.8%**.

For candle3:

1. Sum = **147.33 percentage points**.
2. Mean = `147.33 / 11 = 13.3936%`.
3. Sample standard deviation = **18.8296 percentage points**.
4. Standard error = `18.8296 / sqrt(11) = 5.6776`.
5. Descriptive t-statistic = `13.3936 / 5.6776 = 2.3591`.
6. Positive folds = **9**; negative folds = **2**.
7. Range = **-20.13% to +48.05%**.

These are descriptive statistics, not valid post-selection significance tests. The folds are generated by rolling windows and therefore need not be independent. The strategies were selected after a very large search. Fold returns can also have different trade counts and exposure, making an unweighted fold mean different from a capital-weighted performance measure.

### 3.2 Failure scenarios hidden by the totals

Candle3 has the better fold breadth, but its **-20.13%** first fold and **-7.25%** seventh fold show that "survives next-open" does not mean low drawdown. If passive fills become concentrated in precisely those continuation regimes, maker execution could worsen its conditional outcome even as it saves fees.

WR14's best two folds, **+43.5%** and **+51.8%**, arrive at the end. A model selected after seeing those outcomes can appear stable in the full-window total while depending heavily on a late market state. The live paper period may not reproduce that state. A two-week demo cannot adjudicate long-horizon regime persistence, but it can determine whether the current order logic is economically and mechanically coherent.

### 3.3 Per-trade t-stat sensitivity

The full return distribution was not supplied, so an exact trade-level t-statistic cannot be computed. We can calculate the maximum IID per-trade standard deviation consistent with a nominal `t >= 1.96`:

`SD_max = mean_bp x sqrt(N) / 1.96`.

Using next-open linear means:

| Strategy | Mean bp/trade | Trades | SD required for nominal t >= 1.96 |
|---|---:|---:|---:|
| candle3 | **2.4064** | **438** | **<=25.6949 bp** |
| rsi_fade | **2.3613** | **382** | **<=23.5461 bp** |
| zscore | **11.9032** | **93** | **<=58.5666 bp** |
| wr14 | **-3.8425** | **381** | Not relevant for a positive-edge test; absolute threshold **38.2668 bp** |

This table does not claim significance. It shows what missing volatility input controls the answer. Hourly-to-daily crypto trade returns can easily be much more variable than 24 to 59 bp, and overlapping positions can make effective sample size smaller than trade count. The correct next step is to export each trade return and timestamp, not infer certainty from total return divided by trade count.

### 3.4 Decision-ready insight

Candle3 has stronger cross-fold breadth than WR14, while zscore has fewer but larger average next-open gains. This creates different execution risks: candle3 needs scalable fill throughput; zscore needs enough observations to distinguish edge from a sparse-sample accident. A single maker rule should not be promoted across both without strategy-specific fill and markout reporting.

## 4. Fee Arithmetic: The Maximum Rescue Available From Maker Status

### 4.1 Reconstruction method

The supplied backtests charge **0.05% taker per side**, so taker-taker round-trip cost is:

`0.05% + 0.05% = 0.10% = 10 bp`.

The supplied VIP0 maker rate is **0.02% per side**, so:

- Maker-maker: `0.02% + 0.02% = 0.04% = 4 bp`.
- Maker-entry/taker-exit: `0.02% + 0.05% = 0.07% = 7 bp`.
- Taker-taker: `0.05% + 0.05% = 0.10% = 10 bp`.

Therefore, relative to the reported taker-taker backtest:

- Maker-maker adds **6 bp/trade**.
- Maker-entry/taker-exit adds **3 bp/trade**.
- Taker-taker adds **0**.

Post-only instructions add liquidity and are rejected or canceled if they would immediately cross, which is why an order intended as maker cannot simply be priced through the opposite quote [14]. That exchange behavior becomes important for the proposed prior-close repair.

### 4.2 Same-close scenario table

Linear reported net per trade is `total percent x 100 / number of trades`. Gross before the modeled 10 bp round-trip fee is `reported net + 10 bp`.

| Strategy | Reported same-close TT net | Implied gross | Maker entry + maker exit | Maker entry + taker exit | Taker + taker | Positive in all cells? |
|---|---:|---:|---:|---:|---:|---|
| wr14 | **+1.3806 bp** | **+11.3806 bp** | **+7.3806 bp** | **+4.3806 bp** | **+1.3806 bp** | Yes, same-close only |
| candle3 | **+2.8995 bp** | **+12.8995 bp** | **+8.8995 bp** | **+5.8995 bp** | **+2.8995 bp** | Yes |
| rsi_fade | **+2.7696 bp** | **+12.7696 bp** | **+8.7696 bp** | **+5.7696 bp** | **+2.7696 bp** | Yes |
| zscore | **+12.2581 bp** | **+22.2581 bp** | **+18.2581 bp** | **+15.2581 bp** | **+12.2581 bp** | Yes |

Example for candle3:

1. Reported return per trade = `12.70 x 100 / 438 = 2.8995 bp`.
2. Implied pre-fee gross = `2.8995 + 10 = 12.8995 bp`.
3. Maker-maker net = `12.8995 - 4 = 8.8995 bp`.
4. Maker-taker net = `12.8995 - 7 = 5.8995 bp`.
5. Taker-taker net = `12.8995 - 10 = 2.8995 bp`.

### 4.3 Next-open scenario table

| Strategy | Reported next-open TT net | Implied gross | Maker entry + maker exit | Maker entry + taker exit | Taker + taker | Positive in all cells? |
|---|---:|---:|---:|---:|---:|---|
| wr14 | **-3.8425 bp** | **+6.1575 bp** | **+2.1575 bp** | **-0.8425 bp** | **-3.8425 bp** | **No** |
| candle3 | **+2.4064 bp** | **+12.4064 bp** | **+8.4064 bp** | **+5.4064 bp** | **+2.4064 bp** | **Yes** |
| rsi_fade | **+2.3613 bp** | **+12.3613 bp** | **+8.3613 bp** | **+5.3613 bp** | **+2.3613 bp** | **Yes** |
| zscore | **+11.9032 bp** | **+21.9032 bp** | **+17.9032 bp** | **+14.9032 bp** | **+11.9032 bp** | **Yes** |

WR14 illustrates why maker status cannot be analyzed independently of fill timing:

1. Next-open net = `-14.64 x 100 / 381 = -3.8425 bp/trade`.
2. Gross before assumed fees = `-3.8425 + 10 = 6.1575 bp`.
3. Maker-maker = `6.1575 - 4 = 2.1575 bp`.
4. Maker-entry/taker-exit = `6.1575 - 7 = -0.8425 bp`.
5. Taker-taker remains `-3.8425 bp`.

Only perfect maker treatment on both legs makes this linear model positive, and it leaves just **2.1575 bp** for all queue-related markout, missed fills, partial fills, forced liquidation, funding, and implementation error. A single unfavorable one-tick move can consume a small edge on a low-priced contract, depending on tick size and price.

### 4.4 What the fee table does not include

The fee reconstruction is intentionally mechanical. It does not assume:

- Every GTX order fills.
- Every exit can wait passively.
- A maker fill occurs at the same underlying price as a taker fill.
- Unfilled signals have zero opportunity cost in a fill-only average.
- Partial fills receive the same exit treatment.
- Funding is negligible.
- Repricing preserves maker status or queue priority.

The maximum fee rescue is still exactly **6 bp per fully completed maker-maker round trip** under the supplied rates. Anything larger must come from price improvement or a changed selection of trades, not fees.

### 4.5 Decision-ready insight

Candle3, rsi_fade, and zscore pass the narrow fee-robustness test. WR14 fails it because two of three executable fee paths remain negative next-open. More importantly, fee robustness is not live robustness: the paper loop is already post-only maker and is deeply negative.

## 5. Live Paper Loop: Fee Savings Are Already in the Room

### 5.1 Exact supplied paper results

| Registry strategy | Demo net per exit | Basis points per exit | Implied gross before 4 bp maker-maker fee | Hypothetical maker-entry/taker-exit | Hypothetical taker-taker |
|---|---:|---:|---:|---:|---:|
| candle3 | **-0.498%** | **-49.8 bp** | **-45.8 bp** | **-52.8 bp** | **-55.8 bp** |
| wr14 | **-0.485%** | **-48.5 bp** | **-44.5 bp** | **-51.5 bp** | **-54.5 bp** |
| zscore | **-0.759%** | **-75.9 bp** | **-71.9 bp** | **-78.9 bp** | **-81.9 bp** |
| rsi_fade | **-0.183%** | **-18.3 bp** | **-14.3 bp** | **-21.3 bp** | **-24.3 bp** |
| Supplied registry mean | **-0.43%** | **-43.0 bp** | **-39.0 bp** | **-46.0 bp** | **-49.0 bp** |

Source: verified lab facts supplied in the query. The counterfactual columns assume the observed figures include two 2 bp maker fees and hold all prices constant; they are accounting scenarios, not claims about actual alternate fills.

The central arithmetic is direct:

- Maximum maker-maker fee advantage over taker-taker = **6 bp**.
- Best live strategy, rsi_fade = **-18.3 bp/trade**.
- `18.3 / 6 = 3.05`: even the least negative strategy loses more than three times the maximum fee saving.
- Worst live strategy, zscore = **-75.9 bp/trade**.
- `75.9 / 6 = 12.65`: its loss is nearly 13 times the maximum saving.
- Supplied mean = **-43 bp/trade**.
- `43 / 6 = 7.17`: the mean deficit is more than seven times the fee delta.

Thus the proposition "maker fees rescue the paper registry" is already contradicted by the supplied live implementation, assuming the stated post-only behavior is accurate.

### 5.2 Backtest-to-live gaps

Compare each next-open maker-maker model with its observed demo mean:

| Strategy | Modeled next-open MM | Observed demo | Demo minus model |
|---|---:|---:|---:|
| candle3 | **+8.4064 bp** | **-49.8 bp** | **-58.2064 bp** |
| wr14 | **+2.1575 bp** | **-48.5 bp** | **-50.6575 bp** |
| zscore | **+17.9032 bp** | **-75.9 bp** | **-93.8032 bp** |
| rsi_fade | **+8.3613 bp** | **-18.3 bp** | **-26.6613 bp** |

These gaps are not pure adverse selection. They combine every difference between historical simulation and paper execution: sample regime, actual signal timestamps, order placement, incomplete fills, exit behavior, stop variants, funding, accounting, position overlap, and possible code divergence. Calling the entire gap "maker toxicity" would be as unjustified as calling it "regime change."

### 5.3 The supplied mean needs reconciliation

The simple equal-weight average of the four displayed strategy means is:

`(-49.8 - 48.5 - 75.9 - 18.3) / 4 = -48.125 bp`.

The supplied overall mean is **-43 bp**. Both can be correct if **-43 bp** is weighted by unequal strategy exit counts, quantities, or capital. Those counts were not supplied. The new ledger must report:

- Exit count by strategy.
- Filled entry and exit quantity.
- Notional-weighted and equal-trade return.
- Gross return, commission, funding, and slippage separately.
- Strategy totals that sum exactly to registry totals.

Until then, the difference between **-48.125 bp** and **-43 bp** is an unresolved aggregation question.

### 5.4 The six orphan positions cannot offset registry results

The six open stop-variant positions show **+24% to +55% unrealized**, but they are explicitly not registry entries. They cannot be added to registry realized P&L without changing the population and introducing open-position selection. Their large unrealized values are operationally important because they may consume margin and contaminate account-level funding or liquidation risk, but they are analytically separate.

A failure scenario is particularly dangerous: profitable orphans remain open and visible while losing registry trades are closed and counted. Combining them would create an apples-to-oranges mixture of unrealized survivors and realized exits. The experiment should begin with a clean account or a strict strategy/subaccount partition.

### 5.5 Live mean uncertainty sensitivity

The 110 exits are not supplied individually, so the standard deviation is unknown. A sensitivity calculation shows how much that omission matters. With mean `-43 bp` and `n=110`:

| Assumed per-trade SD | SE = SD/sqrt(110) | t = -43/SE | Approximate 95% interval |
|---:|---:|---:|---:|
| 100 bp | **9.535 bp** | **-4.510** | **[-61.69, -24.31] bp** |
| 200 bp | **19.069 bp** | **-2.255** | **[-80.38, -5.62] bp** |
| 300 bp | **28.604 bp** | **-1.503** | **[-99.06, +13.06] bp** |

This is not a substitute for the real sample distribution, and IID normal intervals are doubtful for clustered strategy trades. It demonstrates that the sign confidence depends on dispersion and dependence. The economic conclusion is stronger than the statistical one: regardless of whether the true short-run mean is precisely identified, the observed point estimate is far outside the 6 bp fee-rescue range.

### 5.6 Decision-ready insight

Do not run more of the same loop and hope maker fees emerge later. Stop, reconcile, and instrument. The current book fails as a production candidate, while the data pipeline fails as a causal diagnostic.

## 6. Fill Probability: A CRV-Specific Scenario Model, Not a Fabricated Point Estimate

### 6.1 What a fill model must condition on

A limit-order fill probability is defined over a price, queue state, and horizon; it varies with the chosen level, queue ahead, and current market state [2]. Queue models represent bids and asks as waiting lines in which limit orders join, market orders consume liquidity, and cancellations remove queued quantity [20]. A standard stochastic formulation assigns intensities to limit arrivals, market orders, and cancellations [20], and calculates the chance of fill before an adverse price move [20].

A richer queue-reactive model lets event intensities depend on the current order-book state [16]. That is conceptually appropriate for CRV because a fixed daily-volume number cannot describe whether a particular bar-close bid has $200 or $20,000 ahead of it, whether the spread is one tick or several, or whether a liquidation wave is consuming the book.

The requested useful window must also be fixed. A BTC/USDT empirical study evaluated passive placements at multiple distances, **0.1 to 30 bp**, and horizons of **60, 300, and 600 seconds** [5]. Your signals are hourly and hold for hours to a day, but that does not imply an order can wait for an hour. A late fill after the reversal is complete may have no signal edge, while a fill during continuation may be toxic. The experiment therefore needs at least 15-minute and 30-minute useful-fill measures, followed by a one-hour shadow measure.

### 6.2 Transparent competing-risk proxy

Because no CRV queue history was supplied, this report uses a planning model whose assumptions are deliberately visible.

Let:

- `V` = daily quote turnover in dollars.
- Half of turnover is assigned to the relevant side.
- `phi = 10%` of one-side hourly turnover reaches and depletes the selected queue level.
- `Q` = dollars ahead of our order plus our own order.
- `lambda_f = (V / 24 x 0.5 x phi) / Q` = hourly fill hazard.
- `lambda_a = 1 per hour` = hazard that price leaves the useful zone or the signal invalidates.
- `T` = timeout in hours.

Under competing exponential hazards:

`P(fill before away by T) = lambda_f / (lambda_f + lambda_a) x [1 - exp(-(lambda_f + lambda_a)T)]`.

This is not a calibrated crypto law. It is a scenario calculator. Real order flow is clustered, state-dependent, and exhibits strategic behavior that simple independent-arrival models omit [20]. The inputs must be replaced by measured CRV queue depletion and away rates.

### 6.3 Base calculation with $2,500 queue ahead

For `Q = $2,500`:

At `V = $500,000/day`:

1. Relevant hourly depletion = `500,000 / 24 x 0.5 x 0.10 = $1,041.67/hour`.
2. Fill hazard = `1,041.67 / 2,500 = 0.4167/hour`.
3. Fifteen-minute useful fill = `0.4167/1.4167 x (1 - exp(-1.4167 x 0.25)) = 8.77%`.
4. Thirty-minute useful fill = `0.4167/1.4167 x (1 - exp(-1.4167 x 0.5)) = 14.93%`.
5. Sixty-minute useful fill = `0.4167/1.4167 x (1 - exp(-1.4167)) = 22.28%`.

At `V = $1,000,000/day`:

1. Depletion = `$2,083.33/hour`.
2. Fill hazard = `0.8333/hour`.
3. Fifteen-minute fill = **16.71%**.
4. Thirty-minute fill = **27.28%**.
5. Sixty-minute fill = **38.19%**.

At `V = $2,000,000/day`:

1. Depletion = `$4,166.67/hour`.
2. Fill hazard = `1.6667/hour`.
3. Fifteen-minute fill = **30.41%**.
4. Thirty-minute fill = **46.03%**.
5. Sixty-minute fill = **58.16%**.

| Assumed daily turnover | Modeled 15-minute fill | Modeled 30-minute fill | Modeled 60-minute fill |
|---:|---:|---:|---:|
| **$0.5M** | **8.77%** | **14.93%** | **22.28%** |
| **$1.0M** | **16.71%** | **27.28%** | **38.19%** |
| **$2.0M** | **30.41%** | **46.03%** | **58.16%** |

Under these assumptions, the practical planning answer is **about 15%-46% within 30 minutes**, with **27%** at the $1M midpoint. The word "modeled" is essential.

### 6.4 Queue-ahead sensitivity dominates the answer

Thirty-minute modeled fill probability:

| Daily turnover | Q=$500 | Q=$1,000 | Q=$2,500 | Q=$5,000 |
|---:|---:|---:|---:|---:|
| **$0.5M** | **53.11%** | **32.64%** | **14.93%** | **7.82%** |
| **$1.0M** | **74.55%** | **53.11%** | **27.28%** | **14.93%** |
| **$2.0M** | **88.45%** | **74.55%** | **46.03%** | **27.28%** |

This table answers why daily turnover cannot produce a unique fill fraction. At the same $1M daily turnover, changing queue ahead from $500 to $5,000 changes the model from **74.55% to 14.93%**. The order's notional may be only $25, but queue ahead, not own size, controls the initial waiting time.

A BTC perpetual live study reinforces the queue dependence. It recorded **232,897 continuous orders and 127,051 fills, 54.55%**, while a periodic implementation recorded **172,800 orders and 95,998 fills, 55.55%** [11]. Within the same study, fill probability ranged from the low 30% area to above 90% across queue states [11]. Those observations validate the importance of queue state, not the transfer of a 55% rate to CRV.

### 6.5 Why BTC cannot calibrate CRV directly

The live BTC study describes a market where one tick was about **0.03 bp** and the spread was usually one tick [11]. CRV around $0.35 has a materially different tick-to-price ratio, participant mix, book replenishment, and liquidation sensitivity. The BTC/USDT modeling study used 100 ms level-2 and trade data over 21 days, with 15 development days and six true out-of-sample days [5]. It fitted an exponential distance model `P = A exp(-k d)` [5], but the published excerpts do not give CRV-specific `A` or `k`, and no such coefficients can be recovered from daily turnover.

The appropriate adaptation is structural:

- Use the same concept of distance in basis points.
- Use queue-depletion rather than touch-only fills.
- Estimate fill probability separately by queue-ahead bin, spread, imbalance, recent signed flow, volatility, and time since bar close.
- Re-estimate for CRV and for each venue.

The empirical BTC study found high classifier fit metrics, including AUC up to **0.87** and exponential-curve fit above **0.999 R-squared** in reported components [5]. Yet its fill-only strategy lost **$827.7**, a gated version lost **$300.6**, and a cancellation-enhanced version lost **$25.4**, while unified net models ranged from positive to negative depending on architecture [5]. Its conclusion is directly relevant: predicting fill does not by itself establish deployable profitability [5].

### 6.6 Decision-ready insight

Use **15%-46% within 30 minutes** only as a pre-experiment CRV planning envelope under the stated $2,500 queue assumption. Do not put it in a production forecast. The first deliverable of the next experiment is the empirical conditional fill surface, not P&L.

## 7. Queue Mechanics and the Touch-to-Fill Gap

### 7.1 A conservative executable-fill definition

For a passive long at price `p`, define:

- `Q0` = displayed bid quantity ahead at `p` when the order is acknowledged.
- `E` = our displayed quantity.
- `S(t)` = sell market-order volume executed at `p` or below after acknowledgement.
- `C_ahead(t)` = estimated cancellations ahead, not total cancellations at the level.

A conservative full-fill condition before timeout is:

`S(t) + C_ahead(t) >= Q0 + E`.

If exact queue messages are unavailable, set `C_ahead = 0` for the conservative simulator and require traded volume to pass through the displayed queue. The BTC/USDT study used a conservative crossed-through treatment rather than assuming that every touch fills [5].

Partial fills should be recorded in units, not converted to binary success. If 20% fills and then price reverses, the strategy has both an opportunity-cost component and a realized-price component. Reporting it as a full fill exaggerates exposure; reporting it as no fill discards real P&L.

### 7.2 Order-book data limitations

Market-by-price level-2 snapshots generally do not disclose each participant's exact FIFO identity. The BTC/USDT study explicitly notes uncertainty around exact FIFO position, latency, and partial fills [5]. A demo exchange can add another difference: matching behavior, displayed depth, latency, and fee accounting may not exactly mirror production.

For every order, the instrumentation should retain:

1. Client order ID and exchange order ID.
2. Signal timestamp and exchange acknowledgement timestamp.
3. Requested price and quantity.
4. BBO and spread at signal and acknowledgement.
5. Displayed quantity ahead at price.
6. Every partial fill timestamp, price, and quantity.
7. Cancel request and cancel acknowledgement.
8. Whether a late fill raced with cancellation.
9. Exit-side order path.

Without acknowledgement timestamps, queue-ahead estimates can use stale snapshots and understate latency. Without partial-fill history, a registry can appear to execute one trade when it actually executed several differently priced fragments.

### 7.3 Repricing can silently destroy queue priority

A common maker bot cancels and replaces whenever BBO changes. That increases apparent closeness to the market but repeatedly moves the order to the back of the queue. A chase strategy can therefore produce many order events, few fills, and fills concentrated in fast adverse moves. The proposed test forbids repricing during the 30-minute entry window. That isolates the economics of one placement rule.

A later experiment may compare static versus queue-aware cancel/replace, but only after the base queue estimator is validated. The BTC study's cancellation-enhanced model materially reduced losses relative to fill-only execution but did not automatically become highly profitable [5]. Cancellation is a policy variable, not a universal cure.

### 7.4 Failure scenarios

- **False fill inflation**: Backtester counts low <= bid as full execution even though displayed queue ahead was never traded.
- **Cancellation race**: Signal invalidates, cancel is sent, and order fills before cancellation acknowledgement.
- **Partial toxic fill**: Small quantity fills at the start of a downward sweep; the remainder cancels, leaving only the most adverse fragment.
- **Maker-to-taker conversion**: A replacement crosses and loses post-only status unless GTX rejects it.
- **Exit queue trap**: Entry earns maker status, but exit cannot fill before risk limits force a taker close.
- **Demo-production mismatch**: Demo queue and matching priority are not representative of live funds.

### 7.5 Decision-ready insight

The key execution variable is not whether CRV trades at your price. It is whether enough opposing volume reaches your queue before the signal's useful horizon, and what price does immediately after that selected event. That is why fill and markout must be modeled together.

## 8. The Adverse-Selection Ledger for Four Fade Families

### 8.1 Common markout definition

Let `s = +1` for a long fill and `s = -1` for a short fill. For fill price `P_fill` and future midprice `M_h` at horizon `h`, define signed markout:

`m_h = s x 10,000 x (M_h / P_fill - 1)`.

Positive markout favors the trade; negative markout means the market moved against it. A live BTC maker study similarly defines markout from execution price to a later midprice and excludes rebates from the price markout itself [11]. Keeping fees separate avoids calling a rebate good price selection.

For each strategy `j` and horizon `h`, define:

- Continuation rate `c_j,h = Pr(m_h < 0 | passive fill, strategy j)`.
- Mean loser magnitude `L_j,h = -E[m_h | m_h < 0]`.
- Mean winner markout `G_j,h = E[m_h | m_h >= 0]`.

Then:

`E[m_j,h] = (1 - c_j,h)G_j,h - c_j,h L_j,h`.

The required distribution should report `p10, p25, p50, p75, p90`, mean, standard deviation, and conditional expected shortfall below p10. A single continuation percentage is not enough because a 55% loser rate with 5 bp losses can be better than a 40% loser rate with 40 bp losses.

### 8.2 Candle3: three red closes long

The 3-red-closes long signal explicitly selects negative recent path momentum. Passive placement below or at the final close has two competing outcomes:

1. A shallow continuation trades into the bid and then mean-reverts, producing a favorable entry.
2. A persistent sell program or liquidation wave consumes the queue and keeps moving, creating adverse selection.

The maker fill is therefore not a random subset of signals. Immediate reversals can leave a passive long unfilled, while continuations make fills more likely. The correct all-signal outcome is:

`Y_i = filled_fraction_i x realized_net_return_i`,

with zero filled fraction for an unfilled signal. A fill-conditioned average answers "how did fills perform?" It does not answer "did this order policy improve the strategy?"

Candle3 has a modeled next-open maker-maker edge budget of **8.4064 bp/trade**. Its combined entry and exit markout, plus any funding and implementation delta, must be better than **-8.4064 bp** merely to remain positive under the linear historical model.

### 8.3 RSI_fade: RSI(7)<25 long

RSI_fade is also conditioned on recent weakness, but its trigger is oscillator magnitude rather than a fixed number of red closes. It may fire during gradual drift, abrupt shocks, or repeated oversold persistence. Those subtypes can have different queue and markout behavior.

The experiment should tag at least:

- Return over the previous 1, 3, and 7 hours.
- Realized volatility over 6 and 24 hours.
- Spread and top-level imbalance.
- Distance from 24-hour low.
- Whether candle3 also fired.

Overlap matters. If RSI_fade and candle3 fire on the same hour, treating their orders as independent doubles exposure and creates correlated observations. The supplied live rsi_fade mean, **-18.3 bp**, is least negative, but it remains **26.6613 bp** below its next-open maker-maker model.

Its historical next-open maker-maker budget is **8.3613 bp/trade**, essentially the same as candle3. A difference in live outcome is therefore more likely to come from signal selection, holding/exit behavior, overlap, or implementation than from fee structure.

### 8.4 Zscore: z<-1.5 or z<-2.0 long

Zscore has the strongest next-open per-trade result but the fewest observations. At threshold 2.0 it records **+11.07% over 93 trades** next-open, implying **+11.9032 bp/trade** after taker-taker fees and **+17.9032 bp** in the maker-maker fee scenario.

A more extreme statistical deviation can coincide with greater short-term continuation risk. Passive fills may occur in precisely the tail events where a rolling mean and variance estimate is least stable. The execution ledger should record the raw z-value, rolling mean, rolling scale, and whether the scale expanded after the shock. A z-score computed using a stale low-volatility window can label a regime break as an unusually cheap price.

The live mean is **-75.9 bp**, the worst of the registry, leaving a **-93.8032 bp** gap versus the simple historical maker-maker model. Sparse historical count plus poor live point estimate means zscore remains a research candidate, not the lead production candidate.

### 8.5 WR14: WR14<-80 long

WR14 has the weakest execution case. Its next-open historical result is **-14.64% over 381 trades**, and perfect maker-maker fee substitution only raises the linear estimate to **+2.1575 bp/trade**. A passive fill that is negatively selected by more than 2.1575 bp eliminates the edge.

The same-close to next-open penalty of **-5.2231 bp/trade** suggests that the signal decays rapidly or is exposed to unfavorable intervening movement. A prior-close limit may change the sample of executed trades enough to recover performance, but then its result must include nonfills and cancellation outcomes. It cannot inherit the original WR14 backtest's trade count or statistical identity.

### 8.6 What BTC markouts can and cannot tell us

The live BTC maker study reports one-second markouts across queue bins from approximately **-0.058 to -1.157 bp** [11]. It also reports an unconditional five-second markout around **-0.8 bp gross**, improving to approximately **-0.3 bp after a 0.5 bp rebate** [11]. Its assumed economics included a favorable maker rebate and a 1.5 bp taker fee [11], unlike the supplied CRV fee schedule where maker execution still costs 2 bp per side.

These results establish three useful principles:

- Markout varies with queue state.
- Maker economics must include adverse selection, not just the fee line.
- A favorable BTC rebate can mask some negative price markout.

They do not give CRV's continuation rates or hour-scale fade outcomes.

### 8.7 Decision-ready insight

The adverse-selection question remains empirically unanswered, but its break-even limits are calculable. WR14 has only **2.1575 bp** of modeled MM protection; candle3 and RSI about **8.4 bp**; zscore **17.9 bp**. Measure markouts before making any fill-rate target a success metric by itself.

## 9. Break-Even Continuation Rates Under an Explicit Stress Ledger

### 9.1 Illustrative stress assumptions

To translate edge budgets into a continuation-rate threshold, assume only for stress testing:

- A non-continuing filled trade has average favorable markout `G = +5 bp`.
- A continuing loser has average adverse markout `L = 25 bp`.

These are not estimates of CRV. They are deliberately round scenario inputs. With edge budget `B`, break-even satisfies:

`B + (1-c)G - cL = 0`.

Solving:

`c* = (B + G) / (L + G)`.

Since `L + G = 30 bp`, each additional 3 bp of edge raises the tolerable continuation rate by 10 percentage points.

### 9.2 Maker-maker break-even thresholds

| Strategy | Next-open MM edge B | Arithmetic | Break-even continuation rate c* |
|---|---:|---|---:|
| candle3 | **8.4064 bp** | `(8.4064+5)/30` | **44.69%** |
| rsi_fade | **8.3613 bp** | `(8.3613+5)/30` | **44.54%** |
| zscore | **17.9032 bp** | `(17.9032+5)/30` | **76.34%** |
| wr14 | **2.1575 bp** | `(2.1575+5)/30` | **23.86%** |

Under this scenario, WR14 fails if more than about **24%** of its passive fills are 25 bp continuations balanced by 5 bp favorable non-continuations. Candle3 and RSI tolerate about **45%**; zscore about **76%**, reflecting its larger historical edge budget.

### 9.3 Maker-entry/taker-exit thresholds

| Strategy | Next-open MT edge B | Break-even c* under G=5, L=25 |
|---|---:|---:|
| candle3 | **5.4064 bp** | **34.69%** |
| rsi_fade | **5.3613 bp** | **34.54%** |
| zscore | **14.9032 bp** | **66.34%** |
| wr14 | **-0.8425 bp** | **13.86%** |

WR14 begins negative before markout in the hybrid fee path. The calculated **13.86%** threshold only means sufficiently favorable fills could offset that negative base under the arbitrary scenario. It is not evidence that such fills exist.

### 9.4 Distribution beats a binary continuation label

Suppose two policies both have a 40% negative-markout rate:

- Policy A: winners +5 bp, losers -10 bp. Expected markout = `0.6x5 - 0.4x10 = -1 bp`.
- Policy B: winners +5 bp, losers -40 bp. Expected markout = `0.6x5 - 0.4x40 = -13 bp`.

The same continuation rate produces radically different economics. The requested ledger should therefore publish both rate and magnitude, plus tail quantiles. For each strategy and order arm, the minimum table is:

| Field | 1s | 5s | 1m | 5m | 30m | 1h |
|---|---:|---:|---:|---:|---:|---:|
| Fill count |  |  |  |  |  |  |
| Negative-markout rate |  |  |  |  |  |  |
| Mean markout |  |  |  |  |  |  |
| Median markout |  |  |  |  |  |  |
| p10 / p90 |  |  |  |  |  |  |
| Mean of worst 10% |  |  |  |  |  |  |

### 9.5 Failure scenarios

- A high fill rate can be caused by toxic continuation rather than good placement.
- A positive mean can hide a large left tail that triggers stop-outs or liquidation.
- A positive entry markout can be surrendered by an unfillable passive exit.
- A 30-minute reversal can look good while one-second markout reveals queue toxicity and interim risk.
- Strategy overlap can make confidence intervals far too narrow if each fill is treated as independent.

### 9.6 Decision-ready insight

Do not set "fill rate above 50%" as the sole objective. A 30% fill policy with positive all-signal net value can dominate a 70% fill policy whose fills are selected by price continuation.

## 10. Mutation Review: More Trades Are Not More Edge

### 10.1 Exact mutation table

| Candidate | Same-close folds 1-8 | Next-open | Trades | Baseline comparison | Decision |
|---|---:|---:|---:|---|---|
| EVO-0002 candle3 + RSI(7)-cross-50 exit | **+14.26%** | **+10.70%** | **583** | Baseline candle3 **+12.70% / +10.54%, 438 trades** | Do not promote |
| EVO-0003 z threshold 1.5 | **+11.40%** | **+10.11%** | **130** | Threshold 2.0 **+11.40% / +11.07%, 93 trades** | Reject 1.5; retain 2.0 |
| EVO-0004 candle3 long-only | **-2.06% honest window** | Not submitted | Not supplied | Failed author gate | Keep rejected |

Source: verified lab facts supplied in the query.

### 10.2 EVO-0002 marginal-trade expectancy

The same-close mutation adds:

- Trades: `583 - 438 = 145`.
- Total return: `14.26% - 12.70% = 1.56 percentage points`.
- Marginal net per added trade: `1.56 x 100 / 145 = 1.0759 bp`.

Since the reported backtest assumes 10 bp taker-taker fees, a rough marginal gross figure is:

`1.0759 + 10 = 11.0759 bp`.

Fee scenarios for the added same-close trades are therefore approximately:

- MM: `11.0759 - 4 = 7.0759 bp`.
- MT: `11.0759 - 7 = 4.0759 bp`.
- TT: `1.0759 bp`.

But next-open, the mutation adds only:

- Total return: `10.70% - 10.54% = 0.16 percentage point`.
- Marginal next-open net: `0.16 x 100 / 145 = 0.1103 bp/trade`.

The execution-relevant marginal edge is therefore nearly zero. A **0.1103 bp** historical net cannot absorb maker adverse selection, additional funding exposure, or small accounting differences. The mutation also changes exit logic, so added trades may not be comparable to a simple entry-frequency expansion.

### 10.3 EVO-0003 dose response

Supplied same-close grid:

| Z threshold | Total return | Trades |
|---:|---:|---:|
| **1.5** | **+11.40%** | **130** |
| **2.0** | **+11.40%** | **93** |
| **2.5** | **+6.63%** | **65** |

Threshold 1.5 adds `130 - 93 = 37` trades while adding **0.00 percentage point** same-close return. Its same-close marginal net is therefore exactly:

`0.00 x 100 / 37 = 0.0000 bp per added trade`.

Next-open, it changes total return from **+11.07% to +10.11%**:

`(10.11 - 11.07) x 100 / 37 = -2.5946 bp per added trade`.

A three-point linear fit for same-close return versus threshold is:

`return_hat = 19.35 - 4.77 x threshold`.

The resulting `R-squared` is approximately **0.75**, but `n=3` makes the line unsuitable for inference. The trade-count relationship is much closer to linear:

`trades_hat = 226 - 65 x threshold`,

with `R-squared` about **0.9936**. That says loosening the threshold predictably creates more trades; it does not say those trades create more return.

### 10.4 Mutation failure modes

- Testing multiple exits after seeing baseline outcomes consumes additional search degrees of freedom.
- A higher trade count can reduce standard error while simultaneously diluting economic expectancy.
- Same-close improvements can vanish at next-open, as EVO-0002's marginal result demonstrates.
- A threshold grid can select a local winner caused by the same few market episodes.
- Execution optimization performed after strategy selection adds another adaptation layer.

### 10.5 Decision-ready insight

Keep the sparse zscore 2.0 baseline as the research candidate. Do not promote EVO-0002 or zscore 1.5 merely because they produce more observations. Their added trades have little or negative next-open marginal value.

## 11. Multiple Search, Deflated Performance, and What Is Still Missing

### 11.1 The enumerated search burden

The supplied search history contains:

- **11,312-row indicator catalog**.
- **2,874-cell monster hunt**.
- **222-cell screen**.

The minimum explicitly enumerated search count is:

`11,312 + 2,874 + 222 = 14,408 cells`.

That excludes the unspecified per-strategy parameter zoo and later mutations, so **14,408 is a floor**, not the total number of effective trials.

The monster hunt found **0 monsters** and killed **74 artifact positives**. The artifact-positive share within that hunt is:

`74 / 2,874 = 0.025748 = 2.5748%`.

That is evidence that implementation artifacts were common enough to matter. It does not reveal the false-discovery rate among the four retained strategies because the artifact labels, dependence structure, and full candidate outcomes are absent.

### 11.2 Expected-maximum hurdle sensitivity

A useful way to visualize selection is to express the expected maximum trial Sharpe as a multiple of the cross-trial Sharpe standard deviation. Under a standard extreme-value normal approximation, the multiplier increases with effective trial count:

| Assumed effective independent trials | Approximate expected-max multiplier |
|---:|---:|
| **4** | **1.0521 x cross-trial SR SD** |
| **20** | **1.9007 x** |
| **50** | **2.2763 x** |
| **100** | **2.5306 x** |
| **500** | **3.0525 x** |
| **14,408** | **3.9490 x** |

Using all 14,408 as independent would overstate the hurdle because related indicators and adjacent parameters are correlated. Using four would understate it because selection occurred before the final registry. The effective count must be estimated from trial dependence or evaluated through a resampling design.

### 11.3 Why an exact Deflated Sharpe Ratio cannot be produced

The supplied facts omit several inputs required for a numerical DSR-style calculation:

- Selected strategy Sharpe ratio under a fixed return frequency.
- Number of return observations used for that Sharpe.
- Skewness and excess kurtosis of the selected return series.
- Cross-trial variance of Sharpe ratios.
- Trial correlation or a justified effective number of independent trials.
- Whether overlapping positions alter the return frequency and sample size.

Total return and trade count do not determine Sharpe. Two strategies can have identical total return and trades but radically different variance, skew, and tail risk. Any exact DSR probability reported from the supplied summary would be fabricated.

Likewise, a Probability of Backtest Overfitting calculation needs the time-by-candidate return matrix so candidate rankings can be compared across complementary partitions. A superior-predictive-ability test needs candidate loss differentials and dependence-aware resampling. The summary totals cannot reconstruct either.

### 11.4 Minimum reproducibility export

For every tested candidate, preserve:

1. Immutable trial ID and parent mutation ID.
2. Full parameters and code commit.
3. Signal timestamps.
4. Position and return series on the same common timeline.
5. Train and test fold membership.
6. Gross P&L, fees, funding, and slippage.
7. Whether the result was viewed before further mutations.
8. Artifact-rejection reason.

Only then can the search family be treated as an empirical trial population rather than a narrative about the finalists.

### 11.5 Decision-ready insight

The huge trial ledger does not prove the four strategies are false. It lowers confidence in nominal in-sample or selected walk-forward performance and raises the evidentiary standard for execution changes. Promotion should depend on preregistered, untouched forward data, not another parameter sweep over the next two weeks.

## 12. Venue Alternatives: Listings Exist, but "Deeper" Is State-Dependent

### 12.1 Synchronized snapshot comparison

The researched order-book snapshots observed CRV perpetual markets on several venues. Displayed notional is summed across both sides within the stated distance of mid at one captured instant.

| Venue | BBO | Spread | Top displayed notional | Total within 5 bp | Within 10 bp | Within 25 bp | Within 50 bp | Within 100 bp |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Binance | **0.3527 / 0.3528** | **2.8346 bp** | **$1,039.76 bid / $3,007.62 ask** | **$12,576.95** | **$50,486.59** | **$138,224.90** | **$386,991.83** | **$968,286.19** |
| OKX | **0.3527 / 0.3528** | **2.8346 bp** | **$123.80 / $565.54** | **$7,477.27** | **$29,801.76** | **$122,753.98** | **$403,632.41** | **$992,622.78** |
| Bybit | **0.3527 / 0.3528** | **2.8346 bp** | **$392.10 / $145.46** | **$8,468.38** | **$24,297.20** | **$92,268.53** | **$271,371.41** | **$726,695.21** |
| Bitget | **0.3540 / 0.3541** | **2.8245 bp** | **$52.04 / $67.28** | **$13,406.91** | **$51,801.94** | **$145,306.64** | **$415,651.30** | **$898,471.29** |
| Gate | **0.3542 / 0.3544** | **5.6455 bp** | **$48.58 / $34.13**, multiplier adjusted | Not used | Not used | Not used | Not used | Not used |

Binance depth is supported by its captured full-depth response [6]. OKX showed the stated live swap BBO and depth totals [28], and its instrument metadata identifies an active CRV swap contract with a one-CRV contract value and one-contract lot [8]. Bybit's snapshot supports its BBO and depth totals [29], while its ticker showed approximately **13,519,421.0635 USDT** turnover at capture [9]. Bitget's depth response supports the displayed totals [30], and its ticker showed approximately **6,173,609.0739 USDT** quote volume [24]. Gate reported an active contract with a **0.1 CRV contract multiplier** [23], which is necessary for the top-level notional conversion from its BBO quantities [27].

### 12.2 What the snapshot says

At that instant:

- Binance and Bitget were similar within 10 bp, about **$50.5K-$51.8K**.
- Bitget was modestly larger within 25 and 50 bp.
- OKX slightly exceeded Binance within 100 bp, but not near touch.
- Bybit was lower across the reported distance bands.
- Gate had a wider captured spread and small multiplier-adjusted top levels.

This does not identify the best maker venue. A passive strategy cares about queue turnover, cancellation rates, matching latency, maker fees, funding, and adverse markout, not cumulative depth alone. A deep but slow queue can fill worse than a thinner queue with higher turnover. Conversely, thin top depth can create high fill rates only because toxic flow repeatedly sweeps it.

### 12.3 Conflict with the planning volume range

The user described CRV futures volume around **$0.5M-$2M/day**, while the captured Bybit and Bitget tickers were above that range [9][24]. This is not necessarily a contradiction: venues, measurement windows, base versus quote volume, and market states differ. It means the fill model should not hard-code $0.5M-$2M as a permanent fact.

If the toy fill model mechanically substitutes Bybit's **$13.519M** turnover with `Q=$2,500`, it produces a roughly **92%** 30-minute fill probability; using Bitget's **$6.174M** produces roughly **80%**. Those outputs are not credible venue forecasts because `phi=10%`, queue ahead, and the away hazard have not been calibrated there. They demonstrate model sensitivity to turnover and why contemporaneous state must be logged.

### 12.4 Seven-day venue study before migration

For Binance, OKX, Bybit, and Bitget, collect synchronized observations every second or on every book event for at least seven days:

- Spread and tick-normalized spread.
- Depth at 1, 2, 5, 10, 25, 50, and 100 bp.
- Top-level queue turnover and median queue lifetime.
- Signed market-order flow.
- Simulated conservative fill time for $25 and $100 orders behind observed queue.
- One-second through one-hour markouts after simulated fills.
- Maker and taker fees at the actual account tier.
- Funding and contract specifications.
- API acknowledgement and cancel latency.

Rank venues by expected all-signal net value, not depth alone:

`expected net = fill_fraction x filled-trade net - missed-opportunity cost - operational cost`.

### 12.5 Decision-ready insight

CRV perp listings and material displayed depth exist on multiple venues, so venue diversification is technically plausible. Migration is not yet evidence-based. Binance is not obviously dominated near touch by the one-time snapshots, and no venue should be selected from daily turnover alone.

## 13. Alternative Entry Rules: Touch, Discounted Zone, and Prior Close

### 13.1 Touch maker arm

At each hourly signal close:

- Long: place GTX limit at current best bid.
- Short: place GTX limit at current best ask.
- Fixed notional: **$25**.
- No repricing.
- Timeout: **30 minutes**.
- Cancel earlier only on explicit signal invalidation.

This arm maximizes proximity while preserving maker status. It also places the order behind displayed queue at the touch and may fill predominantly during continuation.

### 13.2 Discounted-zone arm

For a long:

`candidate = signal_close x (1 - 0.0010)`.

Place at:

`price = min(current_best_bid, candidate)`, rounded passively to tick.

For a short:

`candidate = signal_close x (1 + 0.0010)`.

Place at:

`price = max(current_best_ask, candidate)`.

This is a **10 bp** zone offset. It sacrifices fills for price improvement and may reduce the incidence of shallow adverse selection. It is not claimed optimal; it is a preregistered contrast with touch placement.

The 10 bp choice is economically interpretable against the fee budgets. It exceeds the 6 bp maker-maker fee advantage and is close to candle3/RSI historical MM expectancy. A fill 10 bp better can help, but only if the lower fill rate and conditional path do not erase that gain.

### 13.3 Prior-close rule needs a passive clamp

The WR14 repair path mentions mid-or-prior-close entries. After a red move, the prior close is often above the current market. A long limit at that higher prior close would cross the ask and become taker unless GTX rejects it. Post-only behavior prevents an immediately marketable limit from resting [14].

Therefore, "prior close" must be implemented as a zone reference, not blindly as the submitted limit:

- For long, use the prior close only if it is at or below best bid; otherwise clamp to best bid or the discounted-zone price.
- For short, use prior close only if it is at or above best ask; otherwise clamp to best ask or the premium-zone price.

A midpoint order has the opposite issue: if spread is one tick, there may be no valid tick between bid and ask. If a midpoint price rounds through the book, GTX rejects it. Record such events as ineligible midpoint placements, not failed fills.

### 13.4 Timeout selection

A 30-minute timeout balances the one-hour signal cadence with a meaningful chance of fill. The BTC/USDT study explicitly evaluated 60, 300, and 600-second horizons [5], but your lower-frequency strategy warrants longer observation. The experiment should report cumulative fill curves at:

- 1 minute.
- 5 minutes.
- 15 minutes.
- 30 minutes.
- 60 minutes as shadow only.

Do not automatically carry a 30-minute unfilled order into the next bar. Doing so changes the signal age and can overlap a new signal.

### 13.5 Exit isolation

To isolate entry policy:

1. At the strategy's original exit event, submit reduce-only GTX at touch.
2. Allow **5 minutes**.
3. If unfilled, cancel and complete with reduce-only taker market or IOC.
4. Record the maker-filled fraction and forced-taker fraction.

A pure maker exit with no timeout can turn an execution experiment into a new holding-period strategy. A pure taker exit removes that ambiguity but does not test maker-maker viability. The five-minute rule measures both.

### 13.6 Decision-ready insight

The correct next comparison is not market versus an endlessly repriced maker bot. It is two fixed passive placements, touch and 10 bp zone, under the same 30-minute timeout and the same exit rule. Prior close can be logged as a shadow candidate but must be clamped to remain passive.

## 14. Longer-Holding and Lower-Frequency Alternatives

### 14.1 What longer holding can improve

A longer holding period can make a fixed 4 to 10 bp round-trip fee smaller relative to the targeted move. It can also reduce order count, queue interactions, and operational complexity. It does not make each round-trip fee disappear, and it may increase funding, tail exposure, and regime risk.

The zscore threshold grid gives a concrete frequency lesson. Moving from 1.5 to 2.0 reduces trades from **130 to 93** without reducing same-close total return from **+11.40%**; next-open actually improves from **+10.11% to +11.07%**. Moving to 2.5 reduces trades further to **65** but total return falls to **+6.63%**. Thus 2.0 is the observed frequency-quality balance among these three points.

### 14.2 Holding-time variants must not reuse entries selectively

A valid longer-holding mutation should freeze:

- Entry trigger.
- Entry execution policy.
- Maximum holding period.
- Exit signal.
- Stop and risk cap.
- Funding treatment.

It should then run through untouched folds or forward data. Choosing longer holds only for trades that initially move against the position creates look-ahead selection. The six profitable orphan stop-variant positions illustrate why open survivors must not be mixed with completed baseline trades.

### 14.3 Fewer fills versus enough evidence

Zscore 2.0 has only **93 next-open trades** over folds 1-8. A two-week forward period may produce very few signals, making a strategy-specific decision impossible. The experiment can still test shared execution mechanics across all four signal families, but promotion must wait for adequate strategy-level counts.

A lower-frequency registry also creates concentration risk. If one zscore fill accounts for a large fraction of the two-week P&L, the mean all-signal return is not stable. Report leave-one-out sensitivity: recalculate total return after removing each largest winner and loser.

### 14.4 Failure scenarios

- Longer hold converts mean reversion into unbounded value averaging.
- Funding accumulates during crowded directional positions.
- Fewer trades make a promising mean statistically fragile.
- Wider targets increase markout but also increase stop-tail severity.
- Exit signals may overlap new entries, creating unintended pyramiding.

### 14.5 Decision-ready insight

The first lower-frequency candidate should be **zscore 2.0**, not 1.5, because the supplied grid shows no total-return loss from excluding 37 weaker same-close trades and a next-open improvement. Any holding extension remains a new mutation and should not contaminate the two-week execution test.

## 15. Exact Two-Week Demo Protocol

### 15.1 Pre-registration and account hygiene

Before the first signal:

1. Freeze strategy code and parameters.
2. Freeze the four baseline strategy definitions; do not add EVO candidates.
3. Close or segregate the six orphan stop-variant positions.
4. Reconcile the existing 110 registry exits to orders, fills, commissions, funding, and realized P&L.
5. Create an immutable experiment version and start/end timestamps.
6. Disable any unlogged cancel-and-replace behavior.

If historical reconciliation cannot be completed, begin in a clean demo subaccount. Binance's income-history interface identifies event types including commission, funding fee, and realized P&L, providing the exchange-side records needed for reconciliation [26].

### 15.2 Signal-level randomization

For every eligible hourly signal:

- Assign `signal_id` before looking at subsequent prices.
- If simultaneous strategies fire in the same direction, retain all labels but submit only one $25 economic order under a declared deduplication rule; attribute it to an overlap group.
- Randomize 1:1 between:
  - **Arm A, Touch GTX**: long at best bid, short at best ask.
  - **Arm B, 10 bp Zone GTX**: long 10 bp below signal close capped at best bid; short 10 bp above capped at best ask.
- Do not reprice.
- Cancel at 30 minutes or on preregistered invalidation.
- Retain and manage partial fills.

A deterministic alternation can replace randomization if the infrastructure lacks a randomizer, but allocation should be independent of strategy and market state.

### 15.3 Required signal snapshot

At signal and acknowledgement, log:

- Strategy and side.
- Indicator values.
- Signal close and prior close.
- BBO, spread, and tick size.
- Depth at 1, 2, 5, 10, 25, 50, and 100 bp.
- Queue ahead at submitted price.
- Recent traded volume and signed flow.
- One-hour and 24-hour quote turnover.
- Six-hour and 24-hour realized volatility.
- Funding rate and next funding time.
- Exchange timestamps and local timestamps.

Order flow is informative for Bitcoin price moves [3], and queue-reactive models explicitly condition event rates on book state [16]. These covariates are therefore not decorative; they are the inputs needed to explain fill and markout variation.

### 15.4 Order and fill ledger

For every order event:

- Submit timestamp.
- Acknowledgement timestamp.
- Order ID and client order ID.
- Price, quantity, and notional.
- GTX acceptance or rejection.
- Every partial fill.
- Maker/taker flag.
- Commission amount and asset.
- Cancel timestamp and acknowledgement.
- Remaining quantity.
- Late-fill-after-cancel flag.

For every completed position:

- Entry VWAP and exit VWAP.
- Maker-filled fraction on each leg.
- Gross return.
- Entry commission.
- Exit commission.
- Funding.
- Net return.
- Maximum favorable and adverse excursion.
- Holding time.

### 15.5 Markout schedule

For every fill, calculate signed midprice markout at:

- 1 second.
- 5 seconds.
- 1 minute.
- 5 minutes.
- 15 minutes.
- 30 minutes.
- 1 hour.
- Strategy exit.

Also calculate implementation improvement versus:

- Signal close.
- Next bar open.
- Contemporaneous taker price at order acknowledgement.

This decomposition distinguishes fee savings, spread capture, favorable placement, and subsequent adverse selection.

### 15.6 Counterfactual ledger

Every signal, including nonfills, receives shadow outcomes:

1. Next-open taker-taker baseline using the original backtest convention.
2. Immediate taker at acknowledgement.
3. Touch-maker arm simulator using conservative queue depletion.
4. Zone-maker arm simulator.
5. Actual assigned order outcome.

The primary actual outcome is:

`Y_i = realized net P&L from actual filled fraction`,

with `Y_i = 0` for no fill. This prevents the fill-only survivor bias that can make an execution policy look profitable simply by skipping difficult signals.

### 15.7 Exit protocol

At the original strategy exit:

- Submit reduce-only GTX at touch.
- Wait five minutes without repricing.
- Cancel remainder.
- Complete remainder with reduce-only taker.

Report:

- Percent of exit quantity maker filled.
- Exit fill time.
- Exit markout.
- Cost of the five-minute delay versus immediate taker.

### 15.8 No mid-test mutation

Do not change offset, timeout, notional, exit grace, strategy set, or deduplication during the two weeks. Observed problems should be logged for the next version. A mid-test "fix" converts the test into another adaptive search.

### 15.9 Decision-ready insight

The protocol is deliberately small-notional and diagnostic. Its purpose is to estimate the joint distribution of fill, markout, and all-signal net value under two fixed rules. It is not designed to maximize demo P&L.

## 16. Success Metrics and Statistical Gates

### 16.1 Gate 0: Accounting validity

**Pass requirement: 100% reconciliation.**

For every fill and cash-flow event, application totals must match exchange records within explicit rounding tolerance. Orders without fills, fills without orders, commissions without allocated fills, and P&L without position linkage must be zero.

A missing event is not a losing trade; it is an invalid experiment. The current **110 exits versus 24 commissions and two realized-P&L records** makes this the first gate.

### 16.2 Gate 1: Minimum sample

Two-week diagnostic minimum:

- At least **60 eligible signals** across the registry.
- At least **20 useful filled entries** across both arms.
- At least **10 fills** before making any strategy-specific mean decision.

If the sample is smaller, report mechanics and extend the test. Do not call a sparse positive mean a pass.

### 16.3 Gate 2: Useful fill

Primary fill metric:

`useful fill rate = number of signals with positive filled quantity within 30 minutes / eligible signals`.

Pass requirement:

- Point estimate at least **30%**.
- 90% Wilson lower confidence bound at least **20%**.

The Wilson interval is preferred to a symmetric normal interval for binomial proportions, especially with modest samples [18]. Report 15-minute and strategy-specific rates as secondary metrics.

### 16.4 Gate 3: Adverse selection

Pass requirements:

- Mean signed entry markout at 30 minutes at least **-3 bp**.
- Mean combined entry and exit markout at completion at least **-6 bp**.
- No unexplained p10 tail worse than the strategy's risk budget.

Why -3 bp? Maker entry saves 3 bp relative to taker entry under the supplied 2 bp versus 5 bp fees. If maker entry loses more than 3 bp in conditional price selection, the fee saving is gone before considering missed fills. Why -6 bp combined? That is the full maker-maker fee advantage over taker-taker.

### 16.5 Gate 4: All-signal economic uplift

For each signal:

`uplift_i = actual assigned-policy net outcome_i - next-open TT shadow outcome_i`.

Primary requirement:

- Mean uplift > **0 bp per eligible signal**.
- One-sided 90% lower confidence bound >= **0**.

Because hourly signals and market regimes can be serially dependent, use a stationary or block bootstrap rather than resampling individual trades independently. The stationary bootstrap is designed to preserve dependence through random-length blocks [22]. Preselect the average block length before seeing the result, for example 24 hours and a sensitivity at 72 hours.

### 16.6 Gate 5: Strategy harm guardrail

For any strategy with at least 10 completed fills:

- Mean actual net must be better than **-10 bp/trade**.
- No strategy may contribute more than 60% of total left-tail loss without review.
- Report overlap groups separately.

This is lenient relative to current demo losses. It prevents an aggregate pass driven by one strategy while another remains operationally broken.

### 16.7 Gate 6: Operational quality

- GTX rejection rate below **1%**, excluding deliberately ineligible midpoint cases.
- Cancel acknowledgement captured for **100%** of cancellations.
- No position exceeds intended quantity because of overlap or late fills.
- No orphan positions.
- Maker/taker flag present for every fill.

### 16.8 Promotion gate beyond two weeks

Even if the diagnostic passes, production promotion requires:

- At least **100 fully reconciled completed fills** under the frozen rule.
- Positive aggregate all-signal uplift with a nonnegative dependence-aware lower bound.
- Strategy-specific evidence for any enabled strategy.
- A separate small-live canary, because demo matching may differ from production.

### 16.9 Decision-ready insight

The two-week test can reject a broken policy quickly, but it should not certify production with only 20 fills. Passing means "continue to a larger forward canary," not "deploy capital."

## 17. Case Study: Why Fill Prediction Alone Does Not Rescue a Strategy

A BTC/USDT queue-aware study provides the closest methodological case study. It used high-frequency Binance spot data, explicitly modeled fill probability over price-distance and horizon grids, and incorporated book and flow features [5]. Its conservative execution rule required queue consumption or crossing rather than a mere touch [5].

The surprising result is that strong fill modeling did not guarantee trading profitability. Reported fit metrics included AUC as high as **0.87** and exponential-curve fit above **0.999 R-squared** [5]. Yet the fill-only strategy lost **$827.7**; adding a fill gate still lost **$300.6**; cancellation logic reduced the loss to **$25.4**. A unified net model became positive in some configurations, including a reported **+$8** with Sharpe **0.39** and a longer-context version at **+$21.8** with Sharpe **1.03**, while another multilevel version lost **$86.2** with Sharpe **-0.76** [5].

The mechanism is directly relevant to CRV. A fill model optimizes the chance of execution, but a profitable maker policy must optimize:

`Pr(fill) x E(net value | fill)`,

not `Pr(fill)` alone. Queue states that predict high fill can also predict informed or urgent opposing flow. Cancellation may avoid some bad fills but can also remove good fills and restart queue priority.

The study used costs including a 1 bp maker fee and 0.5 bp slippage in parts of its evaluation, excluded opportunities below a 2 bp threshold, and separately accounted for liquidation assumptions [5]. Those values differ from the supplied CRV rates, so its dollar P&L cannot be transplanted. Its failure pattern is transferable: accurate fill prediction, without net-value modeling, is not a rescue.

**Case-study implication**: The CRV experiment must rank touch and zone rules by all-signal net uplift after fees and funding. A high-fill arm with negative markout fails even if its fill classifier is excellent.

## 18. Case Study: Queue Position Changes Both Fill and Markout

The live BTC perpetual study submitted a very large continuous set of maker orders and observed about **54.55%** fills; a periodic version observed about **55.55%** [11]. If only that headline were used, one might choose 55% as a generic passive fill rate.

The within-study breakdown rejects that shortcut. Fill probability ranged from the low 30% area to above 90% according to queue-related state, and a regression using queue information achieved reported `R-squared = 0.946` with materially different coefficient contributions [11]. One-second markouts also varied across queue bins, from approximately **-0.058 to -1.157 bp** [11].

The mechanism is two-sided. A favorable queue position fills with less opposing volume, which can reduce the degree of adverse flow needed to reach the order. A deep queue position requires more sell flow before a long bid fills; by the time it does, the market state may be more adverse. Cancellations ahead can improve position, but exact attribution of cancellations is difficult without order-level feeds.

The BTC market in that study usually had a one-tick spread and roughly **0.03 bp per tick** [11]. CRV's relative tick and spread are different, and the captured CRV books had spreads around 2.8 bp on four venues and 5.6 bp on Gate [6][28][29][30][27]. The CRV queue cannot be treated as scaled-down BTC.

**Case-study implication**: Report fill and markout by queue-ahead bins, not merely by strategy. A target such as "30% useful fills" is interpretable only alongside the queue distribution that produced it.

## 19. Counterarguments and Failure Analysis

### 19.1 "The backtest already includes taker fees, so maker must improve it"

Correct but incomplete. Maker-maker improves the modeled completed-trade return by **6 bp**, assuming identical prices and full fills. It cannot explain the observed **-43 bp** mean in a loop that is already post-only maker. Price selection and nonfills are the dominant unknowns.

### 19.2 "CRV holding periods are hours, so a 30-minute entry wait is harmless"

Not necessarily. Signal half-life and position holding time are different. WR14 loses **5.2231 bp/trade** when moving from same-close to next-open, while the other three lose less than 0.5 bp. At least one signal is highly timing-sensitive. A 30-minute delay must be evaluated against a contemporaneous shadow baseline.

### 19.3 "A passive fill below close is always better than next open"

Only conditional on fill. Immediate reversals can leave the limit behind, while continuations fill it. The average filled price can look superior even if all-signal P&L is worse. Zero-outcome accounting for nonfills and paired shadow returns corrects this selection.

### 19.4 "The six orphan positions prove stops improve the system"

No. They are open, unrealized, and outside the registry population. Their **+24% to +55%** unrealized returns may motivate a separately preregistered stop study, but they cannot offset 110 closed baseline exits. Open survivors also omit the eventual exit path.

### 19.5 "A deeper venue will solve fill rate"

Not by depth alone. More displayed quantity ahead can reduce fill probability for a passive order, even as it reduces price impact for a taker. What matters is depth turnover, position in queue, opposing flow, and markout. The venue snapshots show no stable winner across distance bands [6][28][29][30].

### 19.6 "Zscore is the obvious winner because it has the largest bp/trade"

Zscore has the strongest historical per-trade edge but only **93 trades** next-open and the worst supplied live mean, **-75.9 bp/trade**. It has capacity to absorb more adverse markout in the historical fee table, but it also has the largest unexplained implementation gap. It is a research candidate, not a production winner.

### 19.7 "RSI is the winner because it loses least live"

RSI_fade's **-18.3 bp** is least bad, not positive. Its historical next-open maker-maker estimate is **+8.3613 bp**, leaving a **-26.6613 bp** gap. It deserves priority in diagnosis but not promotion.

### 19.8 "More mutation trades will fix low sample size"

EVO-0002's 145 added trades contribute only **+0.1103 bp each** on a next-open marginal basis. EVO-0003 threshold 1.5 adds 37 trades with **-2.5946 bp** marginal next-open contribution. More low-edge observations can make an estimate look statistically tighter while reducing economic value.

### 19.9 "The current 110 exits are enough to decide"

They are enough for a strong economic warning, but not a clean causal decision, because strategy counts, dispersion, fill treatment, and exchange-event reconciliation are missing. The next experiment should not discard them; it should repair their ledger and use them as a pre-period diagnostic.

## 20. Synthesis: Mechanism, Scope, Trade-offs, and Evidence

### 20.1 Cross-strategy comparison

| Dimension | candle3 | rsi_fade | zscore 2.0 | wr14 |
|---|---|---|---|---|
| Trigger mechanism | Three negative closes, path-based fade | Short RSI oversold fade | Statistical deviation fade | Williams %R oversold fade |
| Next-open historical net | **+10.54% / 438** | **+9.02% / 382** | **+11.07% / 93** | **-14.64% / 381** |
| Next-open MM linear edge | **+8.4064 bp/trade** | **+8.3613 bp/trade** | **+17.9032 bp/trade** | **+2.1575 bp/trade** |
| Timing penalty | **-0.4932 bp/trade** | **-0.4084 bp/trade** | **-0.3548 bp/trade** | **-5.2231 bp/trade** |
| Demo mean | **-49.8 bp** | **-18.3 bp** | **-75.9 bp** | **-48.5 bp** |
| Main strength | Broadest trade count and next-open survival | Least negative demo result | Largest historical edge budget | Strong late same-close folds |
| Main weakness | Fill-selected continuation after red streak | Oscillator can remain oversold | Sparse sample and worst live gap | Timing flip and tiny maker budget |
| Research call | Conditional GO | Conditional GO, first diagnostic priority | Conditional GO, sparse arm | NO-GO except separate repair study |

The common mechanism is contrarian entry after weakness. That commonality creates correlated adverse-selection risk: all four may attempt to buy while informed or urgent selling is consuming bids. The differences concern how the weakness is encoded and how much historical edge remains after timing and fees.

Candle3 and RSI have nearly identical modeled MM budgets, around **8.4 bp**, but very different demo means. That divergence suggests the shared fee schedule is not the explanation. Signal state, overlap, holding/exit behavior, or code path must differ.

Zscore has more than twice their historical MM budget but performs worst live. This is the report's most important tension. A stronger backtest edge did not translate to stronger demo performance. Sparse-tail signals may be especially regime-sensitive, or the implementation may differ at precisely the largest deviations.

WR14 has strong late folds but fails the basic next-open test. Maker placement could create a profitable subset, yet that subset would be a new queue-conditioned strategy. The original registry identity should not shield it from rejection.

### 20.2 Cross-execution comparison

| Execution policy | Fee cost | Fill risk | Adverse-selection risk | Opportunity cost | Best use |
|---|---:|---|---|---|---|
| Taker-taker | **10 bp RT** | Near-certain immediate execution subject to market availability | Pays spread/impact but avoids passive selection | Low missed-signal risk | Benchmark and forced exit |
| Maker-entry/taker-exit | **7 bp RT** | Entry nonfill | Passive entry toxicity | Medium | Practical hybrid |
| Maker-maker | **4 bp RT** | Both legs may not fill | Both entry and exit selected | Highest | Only if measured markout and timeout pass |
| Touch GTX | Maker if filled | Queue-dependent | Higher continuation exposure | Moderate | Fill-rich diagnostic arm |
| 10 bp zone GTX | Maker if filled | Lower fill rate | Potentially lower shallow toxicity, but tail fills remain | High | Price-improvement diagnostic arm |
| Prior-close reference | Depends on passive clamp | State-dependent | Can be invalid or crossing after red move | State-dependent | Shadow feature, not blind order price |

Maker-maker offers the best fee schedule and the hardest execution problem. The historical fee table assumes both legs fill at unchanged gross prices. The live loop shows that this idealized fee benefit is not enough. The hybrid policy is operationally more credible because it limits exit drift, but WR14 remains negative in that cell.

### 20.3 Cross-venue comparison

Binance and Bitget had similar captured depth near 10 bp, while OKX was comparable or larger farther out and Bybit showed high captured turnover but less displayed cumulative depth in the measured bands [6][28][29][9][24][30]. This divergence illustrates why volume and depth measure different mechanisms. Volume measures completed turnover; displayed depth measures currently offered liquidity; fill requires queue turnover at the chosen price.

A maker may prefer a venue with less queue ahead but enough flow, while a taker may prefer more depth. Therefore "deeper venue" is not a universally correct maker recommendation. The best venue is the one with the highest measured all-signal net result after fees, funding, latency, fill selection, and exit completion.

### 20.4 Cross-evidence comparison

| Evidence layer | What it supports | What it cannot support |
|---|---|---|
| Historical walk-forward | Relative timing robustness and gross strategy promise | Current fill probability or live markout |
| Fee arithmetic | Maximum 3 or 6 bp fee improvement | Price improvement, nonfill cost, or queue toxicity |
| Existing demo | Strong warning that current implementation is negative | Clean causal attribution without reconciliation |
| BTC studies | Model structure and queue/adverse-selection mechanisms | CRV numerical parameters |
| One-time venue snapshots | Listing existence and captured depth state | Typical depth, fill rate, or best venue |
| Next two-week experiment | CRV-specific execution diagnostics | Long-regime production certainty with small sample |

The evidence converges on one conclusion and diverges on another. It converges that fee savings alone cannot rescue the observed registry. It diverges on whether a redesigned passive policy can generate positive all-signal value, because the CRV fill-markout joint distribution is not yet measured.

### 20.5 Holistic recommendation

Separate three questions that the current loop mixes:

1. **Signal validity**: Does the signal survive executable timing? Candle3, RSI, and zscore provisionally do; WR14 does not.
2. **Execution validity**: Does passive placement improve all-signal net value after nonfills and markout? Unknown until the A/B test.
3. **Accounting validity**: Can every position and cash flow be reconciled? Currently unresolved and mandatory to fix.

The next two weeks should answer questions 2 and 3 without mutating question 1. That is the shortest path from an ambiguous negative demo to a defensible go/no-go decision.

## 21. Final VERDICT

### 21.1 Registry-level calls

| Decision item | Call | Confidence | Exact reason |
|---|---|---:|---|
| Current CRVUSDT registry for production | **NO-GO / FAIL** | **95%** | Already post-only maker yet **-18.3 to -75.9 bp/trade**, mean supplied **-43 bp**, versus only **6 bp** maximum maker-maker fee advantage |
| Two-week instrumented demo diagnostic | **GO / PASS TO TEST** | **95%** | Bounded risk, directly measures fill, queue, markout, and reconciliation |
| Claim that maker fees alone rescue registry | **FAIL** | **99%** | Arithmetic ceiling is **+6 bp/trade**, far below observed deficit |
| Current ledger as causal evidence | **FAIL** | **95%** | **110 exits** do not reconcile transparently to **24 commissions, 1 funding event, 2 realized-P&L events** |
| Production after only a two-week pass | **NO-GO** | **90%** | Diagnostic sample is too small; require at least **100 reconciled completed fills** and a small-live canary |

Confidence values are judgmental decision confidence, not posterior probabilities or frequentist confidence levels.

### 21.2 Strategy calls

| Strategy | Call | Confidence | Exact evidence |
|---|---|---:|---|
| candle3 | **CONDITIONAL GO for execution experiment; NO-GO production** | **65% research viability** | Next-open **+10.54% / 438**, MM model **+8.4064 bp/trade**, but demo **-49.8 bp/trade** |
| rsi_fade | **CONDITIONAL GO, first diagnostic priority; NO-GO production** | **70% research viability** | Next-open **+9.02% / 382**, MM **+8.3613 bp**, least-negative demo at **-18.3 bp** |
| zscore 2.0 | **CONDITIONAL GO, sparse arm; NO-GO production** | **60% research viability** | Next-open **+11.07% / 93**, MM **+17.9032 bp**, but demo **-75.9 bp** and low count |
| wr14 | **NO-GO / FAIL** | **90%** | Same-close **+5.26%** flips to next-open **-14.64%**; MM only **+2.1575 bp**, demo **-48.5 bp** |

### 21.3 Mutation calls

| Mutation | Call | Confidence | Arithmetic |
|---|---|---:|---|
| EVO-0002 | **NO-GO for promotion** | **85%** | Adds 145 trades but only **+0.16 pp** next-open total, **+0.1103 bp per added trade** |
| EVO-0003 threshold 1.5 | **NO-GO; retain 2.0** | **90%** | Adds 37 trades, same-close total unchanged, next-open marginal **-2.5946 bp/additional trade** |
| EVO-0004 long-only | **FAIL remains rejected** | **99%** | **-2.06% honest window** and never submitted |

### 21.4 Venue and order-policy calls

| Item | Call | Confidence | Condition |
|---|---|---:|---|
| Immediate migration from Binance | **NO-GO** | **80%** | One-time depth snapshots do not establish queue turnover or markout |
| Touch GTX arm | **GO for A/B test** | **90%** | $25 fixed notional, no repricing, 30-minute timeout |
| 10 bp zone GTX arm | **GO for A/B test** | **85%** | Same timeout and exit logic; evaluate all-signal net value |
| Blind prior-close limit | **FAIL** | **95%** | Can cross after a red move; must be passively clamped |
| Indefinite maker exit | **FAIL** | **95%** | Changes holding strategy and can trap risk |
| Five-minute maker exit then taker | **GO for diagnostic** | **85%** | Isolates maker exit feasibility while bounding drift |

### 21.5 Exact next-two-week instruction

**Run this experiment and no other mutation:**

1. Reconcile or segregate the current account; remove orphan positions from experiment accounting.
2. Freeze candle3, rsi_fade, zscore 2.0, and WR14 signals. WR14 participates only as a diagnostic arm, not a promotion candidate.
3. At every one-hour close signal, assign an immutable ID and snapshot BBO, spread, queue ahead, multilevel depth, recent flow, volatility, turnover, and funding.
4. Randomize one **$25** GTX entry between:
   - Touch: long best bid or short best ask.
   - Zone: long 10 bp below signal close or short 10 bp above, passively capped.
5. Never reprice. Cancel after **30 minutes** or on preregistered invalidation. Keep and log partial fills.
6. At strategy exit, submit reduce-only GTX at touch for **5 minutes**, then cancel and taker-close the remainder.
7. Log signed markouts at 1s, 5s, 1m, 5m, 15m, 30m, 1h, and exit.
8. Give every nonfill zero actual P&L and compare every signal with a paired next-open taker-taker shadow.
9. Pass only with 100% reconciliation, at least 60 signals and 20 fills, 30-minute fill >=30% with 90% Wilson lower bound >=20%, entry markout >=-3 bp, combined markout >=-6 bp, and positive paired all-signal uplift with a nonnegative one-sided 90% block-bootstrap lower bound.
10. If sample counts are inadequate, extend unchanged. If reconciliation fails, stop. If markout or all-signal uplift fails, reject maker rescue on CRV for this registry.

**Final answer**: **A maker-executed registry is mechanically plausible on CRVUSDT, but the supplied evidence says the current registry has not been rescued and should not go live.** Maker fees can add at most **6 bp per completed trade** relative to the backtest assumption. The observed post-only demo deficit is **18.3 to 75.9 bp per trade**, and the adverse-selection ledger needed to explain that gap does not yet exist. Proceed only with the specified two-week diagnostic; do not promote any strategy or mutation until that experiment passes and a larger reconciled forward sample confirms it.

## References

1. *The Market Maker’s Dilemma:Navigating the Fill Probability vs ...*. https://arxiv.org/html/2502.18625v2
2. *Fill Probabilities in a Limit Order Book with State-Dependent ...*. https://arxiv.org/html/2403.02572v2
3. *Trade informativeness and liquidity in Bitcoin markets - PMC*. https://pmc.ncbi.nlm.nih.gov/articles/PMC8360696/
4. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS ...*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
5. *Fill Probability Is Not Enough: Empirical Fill Modeling and ...*. https://tfa-epfl.ch/research/papers/Fill-Probability.pdf
6. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/depth?symbol=CRVUSDT&limit=1000
7. *The Price Impact of Order Book Events*. https://arxiv.org/abs/1011.6402
8. *okx.com*. https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId=CRV-USDT-SWAP
9. *api.bytick.com*. https://api.bytick.com/v5/market/tickers?category=linear&symbol=CRVUSDT
10. *A Test for Superior Predictive Ability - GitHub Pages*. https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Hansen.pdf
11. *The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns Trade-Off*. https://arxiv.org/pdf/2502.18625
12. *0.3058 | CRVUSDT USDⓈ-Margined Perpetual Chart | Binance Futures*. https://www.binance.com/en/futures/CRVUSDT
13. *okx.com*. https://www.okx.com/api/v5/market/ticker?instId=CRV-USDT-SWAP
14. *Types of Order on Binance Futures | Binance,Types of Order Binance Futures,Binance Futures*. https://www.binance.com/en/support/faq/detail/360033779452
15. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/user-data-streams/Event-Order-Update
16. *Simulating and analyzing order book data: The queue-reactive model*. https://arxiv.org/pdf/1312.0563
17. *Binance Futures Fee Structure & Fee Calculations | Binance Futures,Binance Fee Structure,Binance Fee Calculations*. https://www.binance.com/en/support/faq/detail/360033544231
18. *7.2.4.1. Confidence intervals*. http://itl.nist.gov/div898/handbook/prc/section2/prc241.htm
19. *THE PROBABILITY OF BACKTEST OVERFITTING*. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
20. *orderbookOR.dvi*. https://www.columbia.edu/~ww2040/orderbook.pdf
21. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/account/rest-api/Account-Trade-List
22. *Politis and Romano: The Stationary Bootstrap*. https://www.ssc.wisc.edu/~bhansen/718/Politis%20Romano.pdf
23. *Crv Usdt*. https://api.gateio.ws/api/v4/futures/usdt/contracts/CRV_USDT
24. *api.bitget.com*. https://api.bitget.com/api/v2/mix/market/ticker?symbol=CRVUSDT&productType=USDT-FUTURES
25. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/New-Order
26. *Get Income History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/account/rest-api/Get-Income-History
27. *Order Book*. https://api.gateio.ws/api/v4/futures/usdt/order_book?contract=CRV_USDT&limit=100&with_id=true
28. *okx.com*. https://www.okx.com/api/v5/market/books?instId=CRV-USDT-SWAP&sz=400
29. *api.bytick.com*. https://api.bytick.com/v5/market/orderbook?category=linear&symbol=CRVUSDT&limit=200
30. *Merge Depth*. https://api.bitget.com/api/v2/mix/market/merge-depth?symbol=CRVUSDT&productType=USDT-FUTURES&precision=scale0&limit=150
