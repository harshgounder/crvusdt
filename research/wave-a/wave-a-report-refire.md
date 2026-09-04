# Wave A Refire — Crypto Trading Bots + Strategies (CRVUSDT Research)

> Source: Parallel.ai task run `trun_5eaca51a81754e7f82302e0ebaa7d3e2` (processor: pro, created 2026-09-03T04:05:32Z, completed 2026-09-03T04:20:59Z).
> Retrieved from GET /v1/tasks/runs/trun_5eaca51a81754e7f82302e0ebaa7d3e2/result — structured JSON output assembled into this markdown.

## Executive Summary

- **Open Source Beats Black Boxes**: Freqtrade, Hummingbot, Jesse, NautilusTrader, and OctoBot expose materially more of the execution or research stack than SaaS marketplaces, but none of the reviewed sources proves a durable live edge. Freqtrade explicitly says backtests can be inaccurate and should be followed by dry-run testing [executive_summary[0]] [2]. -> Use an open engine for the CRVUSDT experiment and retain every input, fill, fee, and rejected order.
- **The Measured-versus-Marketed Gap**: Cryptohopper lists DCA, arbitrage, copy trading, paper trading, and backtesting, yet its pricing page provides no return, win-rate, or benchmark evidence [executive_summary[1]] [29]. Coinrule advertises backtests with costs, slippage, delays, Sharpe, drawdown, and profit factor, but publishes no numerical strategy result on the reviewed page [executive_summary[2]] [26]. -> Treat product capability as verified, performance as unverified unless a reproducible trade log or independent audit exists.
- **Fee Drag Is a First-Order Variable**: 3Commas reports that a $1.50 average trade profit with a $0.40 fee loses nearly 27% of gross profit [executive_summary[3]] [28]. Freqtrade includes fees and applies a supplied fee twice, but fills orders at requested prices without slippage inside the candle range [executive_summary[4]] [3]. -> Reject a 1h CRV strategy unless net expectancy remains positive under fee, spread, and adverse-slippage stress.
- **The Most Reusable Strategy Families Are Simple**: The evidence supports directional indicator systems, market making, grid, DCA, arbitrage, TWAP, TradingView signal execution, and copy execution as implementation families. Hummingbot explicitly exposes Position, Grid, DCA, Arbitrage, XEMM, and TWAP executors [executive_summary[5]] [6]. -> Port families, not vendor presets, and measure each family on identical CRVUSDT data.
- **Walk-Forward Evidence Is Rare**: The public Freqtrade strategy repositories contain strategy code, while a separate Freqtrade fork documents walk-forward analysis as testing parameters on unseen sequential windows [executive_summary[6]] [4][executive_summary[7]] [52]. The reviewed sources do not provide an independently audited, reproducible CRVUSDT 1h walk-forward result. -> Build the walk-forward harness before optimizing indicators.
- **Backtests Differ in Execution Realism**: 3Commas uses 1-minute candles and simulates a condition-triggered order at the next candle close [executive_summary[3]] [28]. NautilusTrader can replay historical quote, trade, bar, order-book, and custom data and uses a matching engine with fill models [executive_summary[8]] [17][executive_summary[9]] [16]. -> Use candle engines for screening and order-book or explicit impact models for promotion.
- **Signal Transport Is Not Strategy Validation**: TradingView can trigger alerts through alertcondition() or alert(), and webhook receivers sit outside the Pine strategy [executive_summary[10]] [31][executive_summary[11]] [30]. 3Commas documents wrong URLs, wrong exchange or pair, blank parameters, unsupported JSON, minimum order rules, and rounding as failure modes [executive_summary[12]] [27]. -> Log alert creation time, receipt time, accepted order, exchange fill, and duplicate key.
- **Grid and DCA Are Regime-Dependent**: Grid bots ladder orders across a range and seek volatility capture [executive_summary[13]] [44], while DCA bots add averaging orders and exit at a predefined profit target [executive_summary[3]] [28]. Neither mechanism removes directional or liquidation risk. -> Run grid only with an explicit range-break exit and cap DCA inventory before testing.
- **Leaderboards Are Selection Interfaces, Not Audits**: BingX presents real-time trader statistics and automatic trade mirroring [executive_summary[14]] [39], while OKX permits lead-trader profit sharing up to 30% [executive_summary[15]] [53]. These facts establish platform mechanics, not persistence, risk-adjusted skill, or net follower returns. -> Require duration, drawdown, leverage, turnover, and net-of-fee history before copying anyone.
- **New Entrants Improve Tooling More Than Proof**: Gainium advertises DCA, grid, combo backtesting, paper trading, and exchange-fee modeling [executive_summary[16]] [54][executive_summary[13]] [44]. A 2025 FreqAI repository explicitly says it is work in progress and not for live money [executive_summary[17]] [46]. -> Prioritize transparent testability over novelty or AI branding.

## Measurement Standard: What Counts as Evidence

A crypto bot is not one thing. It is an execution engine, a strategy definition, a data source, a sizing policy, and a validation protocol. A platform can expose all five, expose only the engine, or sell access to a signal whose logic is opaque. The central distinction in this report is therefore capability versus evidence: a page proving that a bot can run a grid is not evidence that the grid makes money, and a backtest result is not evidence of live profitability.

The minimum evidence record for CRVUSDT should contain: exchange and market type; candle and trade data provenance; time zone; pair-list rule; entry and exit timestamps; order type; fee tier; spread or slippage model; funding if perpetuals are used; position size; stop and liquidation logic; number of trials; in-sample and out-of-sample periods; and a complete trade ledger. A result without these fields is a claim or demonstration, not a measured edge.

The strongest validation ladder is chronological development, untouched out-of-sample evaluation, rolling walk-forward evaluation, paper execution, then small controlled deployment. Bailey and coauthors describe backtest overfitting as a source of false positives in investment research [measurement_standard_what_counts_as_evidence[0]] [55]. The practical guidance reviewed here similarly recommends chronological splits, parameter plateaus, walk-forward windows, and inclusion of fees, slippage, and liquidity inside the optimization loop [measurement_standard_what_counts_as_evidence[1]] [48].

For this project, a claimed win-rate must never be silently repeated. A number shown by a vendor is [CLAIMED] unless the underlying trades, period, fees, and benchmark are available. A number calculated from a reproducible run is [MEASURED, source]. The reviewed public sources contain many capability claims and very few independently auditable live results. That negative finding is itself decision-relevant: the default should be skepticism, not a presumption that missing evidence means a hidden edge.

## 1. Freqtrade: Large Strategy Supply, Strong Diagnostics, No Automatic Survivorship

Freqtrade is an open-source Python bot with exchange connectivity, Telegram or web control, backtesting, dry-run, plotting, money management, and optional machine-learning optimization [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[0]] [56]. Its native strategy is a Python class operating on a dataframe: indicators are populated, entry conditions generate signals, exit conditions close positions, and max_open_trades limits concurrent slots [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[1]] [2]. This is a real strategy interface, not a fixed proprietary strategy.

The strategy landscape has at least three layers. The official framework repository supplies the engine [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[0]] [56]. The freqtrade/freqtrade-strategies repository supplies free buy and sell strategies intended for Freqtrade [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[2]] [57]. Additional collections such as Freqtrade-Strategies and davidzr/freqtrade-strategies expand the public dump landscape [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[3]] [4][1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[0]] [56]. A collected repository may include configurations, dry-run records, and backtests, but a code dump does not establish that a strategy survived an independent audit [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[4]] [58].

The strongest native measurement tools are diagnostic rather than predictive. Freqtrade includes lookahead analysis that creates a baseline, reruns entries and exits separately, compares dataframes, and reports bias [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[5]] [5]. It warns that lookahead can make results appear profitable because the strategy is using information unavailable in dry or live trading [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[5]] [5]. It also warns that signals not triggered are not verified, so a clean result is not proof that every path is unbiased [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[5]] [5].

Its fee handling is useful but incomplete. Profit calculations include fees, and a custom fee ratio is applied to entry and exit [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[6]] [3]. Yet the default candle backtest can fill at the requested price without slippage when price lies within the candle high-low range [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[6]] [3]. Freqtrade itself says backtesting lacks detailed intra-candle information and never replaces dry-run [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[6]] [3]. Therefore, Freqtrade is a high-priority CRVUSDT research engine, but only when paired with conservative fill assumptions, lower-timeframe detail, and paper execution.

**Community audit result:** the reviewed live Strat Ninja URL is parked and expired, so it cannot be used as current monthly audit evidence [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[7]] [1]. A Freqtrade fork does document a walk-forward procedure over sequential unseen windows [1_freqtrade_large_strategy_supply_strong_diagnostics_no_automatic_survivorship[8]] [52], but the reviewed material does not establish an independently audited result for any particular public strategy. The survivor set is therefore "strategies that pass our own tests," not a vendor-certified winner list.

## 2. Hummingbot: Modular Market Making and Execution Components

Hummingbot is an open-source framework for centralized and decentralized venues, including CLOB CEX, CLOB DEX, AMM DEX, routers, and concentrated-liquidity markets [2_hummingbot_modular_market_making_and_execution_components[0]] [8]. Its V2 architecture separates long-running scripts and controllers from discrete executors. Controllers are reusable production-oriented sub-strategies, while executors manage a finite order workflow [2_hummingbot_modular_market_making_and_execution_components[0]] [8]. This separation is valuable when a CRV experiment needs to test signal generation independently from order lifecycle.

The documented executor catalog is unusually explicit: Position Executor, Grid Executor, DCA Executor, Arbitrage Executor, XEMM Executor, and TWAP Executor are listed in the strategy navigation [2_hummingbot_modular_market_making_and_execution_components[1]] [6]. Hummingbot examples state that a controller orchestrates candle data and executors [2_hummingbot_modular_market_making_and_execution_components[2]] [7]. Gateway examples add AMM data feeds, AMM trades, liquidity-position management, arbitrage, and cross-exchange market making [2_hummingbot_modular_market_making_and_execution_components[3]] [59]. These are actual implementation families, not merely names in a marketing comparison.

V2 controllers can be loaded together so multiple independent strategies run within one bot instance [2_hummingbot_modular_market_making_and_execution_components[0]] [8]. Executors have their own lifecycle, and the orchestrator can store executor data and produce performance reports [2_hummingbot_modular_market_making_and_execution_components[1]] [6]. This makes Hummingbot particularly suitable for a controlled family comparison: one controller for trend, one for mean reversion, one for grid, and one for execution benchmarking, all using the same CRVUSDT ledger.

Backtesting is more measurable than a feature badge when a configured run is saved. The dashboard allows historical data, interval, and trade cost percentage to be specified [2_hummingbot_modular_market_making_and_execution_components[4]] [10]. The controller backtest is presented as a way to evaluate strategy performance on historical market data [2_hummingbot_modular_market_making_and_execution_components[4]] [10], while a V2 backtesting description says the engine replays historical data through the same strategy logic used live [2_hummingbot_modular_market_making_and_execution_components[5]] [60]. However, the reviewed public pages do not provide a universal, independent performance number for a named controller. Treat every result generated by a local run as [MEASURED, source] only after saving configuration and data provenance.

For 1h CRV, Hummingbot is a needs-work rather than immediate plug-in choice. Its modularity helps build a position executor with explicit stops and fees, but its strongest historical identity is market making and exchange connectivity. A 1h directional CRV system should begin with a controller and Position Executor, not assume that a PMM template transfers to a volatile altcoin.

## 3. Jesse: Strategy Simplicity, Rich Metrics, Reproducibility Burden

Jesse is a Python crypto trading framework whose public organization includes the core engine and a separate example-strategies repository [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[0]] [61][3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[1]] [62]. The examples repository says submissions should be documented and identify symbols and timeframes on which they work or were tested [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[1]] [62]. That is useful metadata, but it is not the same as out-of-sample evidence.

The framework supports strategy code, indicators, multi-symbol and multi-timeframe analysis, spot and futures, partial fills, and risk-management tools [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[2]] [12]. The official backtest page says Jesse simulates each candle in the selected range and reports net profit, win rate, maximum drawdown, Sharpe, Calmar, Sortino, annual return, and other metrics [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[3]] [13]. Its documentation claims that fees and order types are simulated [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[3]] [13]. The result table defines metrics such as absolute dollar gain after fees [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[4]] [11].

This is stronger measurement plumbing than a simple profit curve. A CRVUSDT run should retain net profit, trade count, average trade, win rate, profit factor, drawdown, duration, exposure, and fee total. Win rate alone is not sufficient: a system can win frequently while losing on a small number of large trades, or show high returns only through leverage and compounding.

The evidence boundary matters. The reviewed Jesse documentation explains how to calculate and interpret metrics, but it does not establish a named public strategy with independently verified live persistence. The Jesse marketing page says users can turn ideas into code, backtest them, and launch them live [3_jesse_strategy_simplicity_rich_metrics_reproducibility_burden[5]] [15], which is a workflow claim, not a measured performance claim. Jesse is therefore a high-value candidate for strategy prototyping and metric extraction, but the CRV promotion gate must be an external walk-forward and paper test.

## 4. NautilusTrader: Highest Execution-Model Potential in the Reviewed Set

NautilusTrader is an open-source algorithmic platform with a Rust-native core, Python strategy API, deterministic backtesting, and live deployment [4_nautilustrader_highest_execution_model_potential_in_the_reviewed_set[0]] [63]. Its repository describes simultaneous backtesting across venues and instruments using quote ticks, trade ticks, bars, order books, and custom data, while retaining identical strategy implementations between research and live [4_nautilustrader_highest_execution_model_potential_in_the_reviewed_set[1]] [17]. That research-to-live symmetry directly addresses a common failure mode in retail bots: strategy code that changes between the backtest and deployment.

Its backtesting engine uses the same core components used in live trading, including the cache, message bus, portfolio, actors, strategies, execution algorithms, and user-defined modules [4_nautilustrader_highest_execution_model_potential_in_the_reviewed_set[2]] [19]. The matching engine treats recorded order-book and trade data as immutable [4_nautilustrader_highest_execution_model_potential_in_the_reviewed_set[3]] [18]. Fill models can request a synthetic order book and fill against its levels [4_nautilustrader_highest_execution_model_potential_in_the_reviewed_set[4]] [16]. The official quickstart uses an EMA crossover as a simple strategy example [4_nautilustrader_highest_execution_model_potential_in_the_reviewed_set[5]] [20].

This architecture makes NautilusTrader especially suitable for testing whether a 1h CRV edge survives realistic execution. A candle-only backtest can screen many ideas cheaply; Nautilus can then replay quote or trade data, model partial fills and order-book interaction, and compare the same strategy in paper mode. The reviewed sources do not provide a public CRV result, so the advantage is measurement capability, not evidence of profitability.

The trade-off is engineering effort. NautilusTrader is more demanding than a click-to-run SaaS bot, and the user must specify venue, instrument, data, commission, fill, and slippage assumptions. That burden is a feature for this mission: unknown assumptions are a primary reason marketed backtests look better than live results. Use Nautilus for the promotion gate, not necessarily for the first idea-generation notebook.

## 5. OctoBot: Broad Retail Coverage, Limited Public Result Proof

OctoBot is an open-source Python project that supports AI, grid, DCA, and TradingView strategies across many exchanges [5_octobot_broad_retail_coverage_limited_public_result_proof[0]] [21]. Its repository describes paper trading and a built-in backtesting engine using historical exchange data and a simulated portfolio [5_octobot_broad_retail_coverage_limited_public_result_proof[0]] [21]. The OctoBot trading-mode documentation names DCA, grid, AI, and TradingView as major modes [5_octobot_broad_retail_coverage_limited_public_result_proof[1]] [22].

OctoBot Script lets users create and backtest strategies in a Pine Script-like language [5_octobot_broad_retail_coverage_limited_public_result_proof[2]] [24]. The repository includes a dip-analyser strategy evaluator, which demonstrates that the system contains concrete strategy code rather than only generic automation [5_octobot_broad_retail_coverage_limited_public_result_proof[3]] [64]. Its separate OctoBot-Backtesting repository was archived in February 2026 [5_octobot_broad_retail_coverage_limited_public_result_proof[4]] [25]. That archival status does not mean the main bot cannot backtest, but it is a maintenance signal that should be recorded before relying on a component.

The platform's breadth is its main edge. A retail user can move from DCA or grid to TradingView or AI without changing the overall exchange-connection concept. The weakness is evidence concentration: the reviewed official material establishes modes and tooling, but not an independently audited public performance history for a named OctoBot strategy. Public claims of automation must remain [CLAIMED].

For CRVUSDT, use OctoBot as a connector and strategy-translation candidate. First reproduce one simple rule in OctoBot Script, then export trades and fees and compare them with Freqtrade or Jesse. Do not compare headline ROI across products until the same candle data, fee tier, compounding rule, and fill convention are used.

## 6. 3Commas-Class SaaS: Convenience, Subscription Cost, and Claim Hygiene

SaaS bots turn strategy construction into a product surface. Cryptohopper lists Manual, Copy, Trading, Market Making, Exchange Arbitrage, and Triangular Arbitrage bot types [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[0]] [29]. Its plans list DCA, paper trading, backtesting, Strategy Designer, and multi-exchange operation, with Explorer at $29 monthly, Adventurer at $69, and Hero at $129 [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[0]] [29]. These are verified subscription prices from the reviewed page, not trading performance.

Cryptohopper's page says copy bots let users select an experienced trader [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[0]] [29]. It also markets AI strategies and marketplace functionality [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[1]] [65][6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[2]] [66]. Yet the reviewed pricing page provides no return, win-rate, drawdown, or independent benchmark [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[0]] [29]. Any marketplace win-rate should therefore be labeled [CLAIMED] unless the provider publishes a complete net-of-fee history and methodology.

Coinrule is a no-code rules engine. Its strategy builder uses indicators, price triggers, time conditions, and AND/OR logic [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[3]] [26]. It says its backtester accounts for trading costs, slippage, and execution delays and compares Sharpe, maximum drawdown, and profit factor with buy-and-hold [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[3]] [26]. These are platform claims about a feature. The reviewed page gives no numerical strategy result, so it cannot support a claim that a Coinrule rule wins.

3Commas DCA uses a base order, averaging orders, order-size and step scaling, and a take-profit target [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[4]] [28]. Its backtest uses 1-minute candles, enters at the next 1-minute close, and reports PnL, ROI, win rate, trade count, duration, floating drawdown, maximum drawdown, and fees [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[4]] [28]. It specifically warns that a single pair and period is limited and that maximum averaging orders can be a warning sign [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[4]] [28].

Bitsgap offers grid and other bot types, with a backtest that recalculates historical performance for selected parameters and includes trading fees [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[5]] [33]. Its reviewed help page limits the standard evaluation period to 30 previous days or 90 for Pro users [6_3commas_class_saas_convenience_subscription_cost_and_claim_hygiene[5]] [33]. That short window is useful for parameter sensitivity but weak evidence of regime robustness.

The SaaS decision is therefore operational rather than ideological. Use SaaS when a connector or signal pipeline saves more engineering time than its subscription and builder fees cost. Do not buy a subscription because a landing page implies a win-rate; require exportable trades, fee totals, benchmark, drawdown, and an out-of-sample period.

## 7. TradingView-Signal Bots: Pine Logic Is Only the First Link

TradingView supplies alert triggers from indicator or strategy scripts through alertcondition() and alert() [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[0]] [31]. A webhook notifies an external application when an alert fires [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[1]] [30]. A typical pipeline is Pine calculation, alert trigger, HTTPS delivery, receiver authentication, deduplication, translation to exchange order, exchange validation, fill, and ledger reconciliation. Each stage can alter the final trade.

3Commas distinguishes Custom Signal from TradingView Strategy alerts [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[2]] [27]. Its Signal bot receives order-size and position-size data from TradingView, supports multiple position steps and take-profit targets, and applies exchange-specific limits [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[2]] [27]. It documents failures from wrong URLs, pair mismatches, spot/futures mismatches, blank parameters, unsupported JSON, minimum order sizes, quantity steps, and rounding [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[2]] [27].

The compounding trap is explicit. If a TradingView strategy expresses order size as a percentage of equity, later orders are calculated from the current balance, so capital compounds through the backtest [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[2]] [27]. The source gives an example beginning at $100, growing to $110 after a 10% trade, then using 95% of $110 as the next base [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[2]] [27]. The page says a consistently profitable long-tested strategy can grow 10x or more [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[2]] [27], but that is a [CLAIMED] scenario, not measured evidence.

WunderTrading markets TradingView automation across 15 or more exchanges [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[3]] [32]. Its pricing page says a builder fee of 0.035% per trade is charged on execution [7_tradingview_signal_bots_pine_logic_is_only_the_first_link[4]] [67]. That fee must be added to exchange fees and spread in any CRV ledger. The correct test is not whether the Pine equity curve rises; it is whether the receiver timestamp, exchange fill, duplicate handling, and net realized PnL survive live paper execution.

## 8. DCA and Grid: The Fee Math and Regime Boundary

A grid bot places buy and sell orders at levels across a predefined range [8_dca_and_grid_the_fee_math_and_regime_boundary[0]] [68][8_dca_and_grid_the_fee_math_and_regime_boundary[1]] [36]. Its edge is conditional: it monetizes oscillation inside the range, not an unbounded trend. A DCA bot adds capital as price moves against an initial position and seeks an exit after the average price improves [8_dca_and_grid_the_fee_math_and_regime_boundary[2]] [28]. Both families convert volatility into turnover and inventory risk.

A simple grid feasibility test is: grid step percentage must exceed round-trip exchange fees plus expected spread, adverse slippage, and any platform execution fee. If the round trip costs 0.20% and the intended gross grid capture is 0.15%, every completed cycle has negative expected contribution before inventory risk. This is arithmetic, not a vendor claim. The exact fee must come from the venue and account tier; Binance states maker and taker fees vary by product and VIP level [8_dca_and_grid_the_fee_math_and_regime_boundary[3]] [37], and Bybit likewise says rates vary by product, VIP level, and region [8_dca_and_grid_the_fee_math_and_regime_boundary[4]] [35].

3Commas provides a concrete fee-drag illustration: $0.40 of fee on $1.50 average profit consumes nearly 27% of profit [8_dca_and_grid_the_fee_math_and_regime_boundary[2]] [28]. Bitsgap says its backtest includes trading fees and retrieves current fee information [8_dca_and_grid_the_fee_math_and_regime_boundary[5]] [33]. Gainium advertises exchange-fee-aware backtesting for DCA, grid, and combo strategies [8_dca_and_grid_the_fee_math_and_regime_boundary[6]] [54]. These sources support the measurement requirement, not the conclusion that any particular grid is profitable.

The grid-versus-hold comparison must be marked to market. A grid may show realized profits while holding depreciating base inventory after a range break. Compare total equity in quote currency, inventory-adjusted value, maximum drawdown, time underwater, fees, and a buy-and-hold baseline over the same period. One community example reports an ETH/BTC grid made 0.125 more BTC than rebalancing and performed 30% better than holding [8_dca_and_grid_the_fee_math_and_regime_boundary[7]] [69]; this is a single user backtest and should be labeled [CLAIMED, community example], not generalized.

For 1h CRV, a narrow grid is fragile because a sharp move can traverse the range before enough completed cycles pay fees. A DCA system is more dangerous if its maximum inventory is undefined. The promotion gate should require a range-break stop, maximum notional, maximum averaging count, and a stress run with doubled fees and slippage.

## 9. Copy Trading: What the Leaderboard Does and Does Not Prove

Copy trading changes the research object from a strategy to a leader-selection and replication system. BingX describes automatic mirroring across spot and futures, real-time trader statistics, and risk-management tools [9_copy_trading_what_the_leaderboard_does_and_does_not_prove[0]] [39]. Its rules document position-ratio and fixed-amount order behavior and notes that only supported pairs are available in some perpetual-futures copy products because of liquidity factors [9_copy_trading_what_the_leaderboard_does_and_does_not_prove[1]] [42][9_copy_trading_what_the_leaderboard_does_and_does_not_prove[2]] [70].

OKX provides copy-trading documentation and lead-trader rules. Its lead-trader FAQ says profit sharing can reach 30% depending on trader level [9_copy_trading_what_the_leaderboard_does_and_does_not_prove[3]] [40]. The OKX fee schedule separately describes spot and perpetual fee calculations [9_copy_trading_what_the_leaderboard_does_and_does_not_prove[4]] [71]. A follower's net result can therefore differ from the displayed leader result through exchange fees, profit share, timing, size, slippage, and pair availability.

Bybit uses ranking categories and eligibility requirements for master traders [9_copy_trading_what_the_leaderboard_does_and_does_not_prove[5]] [41]. Ranking is a discovery mechanism, not a proof of skill persistence. A leaderboard can select for recent return, leverage, or risk-taking; without a sufficiently long history and drawdown distribution, the visible winner may be the survivor of a large implicit trial set. This is an inference from the selection design and should not be presented as a measured platform failure.

Bitget was requested as a primary coverage target, but the search did not surface a reliable Bitget help-center rules page. The available results were third-party reviews and an unrelated Binance-hosted page [9_copy_trading_what_the_leaderboard_does_and_does_not_prove[6]] [72][9_copy_trading_what_the_leaderboard_does_and_does_not_prove[7]] [73]. Therefore Bitget mechanics and any Bitget win-rate remain unverified here. Do not fill that gap with a review's number.

For CRVUSDT, copy trading is low priority. The platform may not expose a leader trading the same pair, and a follower's execution can diverge materially from the leader. If tested, record leader equity, follower equity, order timestamps, pair, leverage, fee, profit share, slippage, and missed or partial fills. A leaderboard screenshot is never sufficient evidence.

## 10. 2025-2026 Entrants and Publicly Measured Results

The recent entrant set is rich in interfaces but poor in independently audited performance. Gainium markets grid-bot backtesting and paper trading [10_2025_2026_entrants_and_publicly_measured_results[0]] [44] and says its backtester factors in exchange fees [10_2025_2026_entrants_and_publicly_measured_results[1]] [54]. Veles describes a platform for creating and using automated crypto bots [10_2025_2026_entrants_and_publicly_measured_results[2]] [45]. These establish current tooling, not a proven edge.

The 2025 FreqAI-Strategy repository is a concrete new code entrant. It contains model and strategy files, including PyTorch regressors and LSTM models, and was created on March 15, 2025 [10_2025_2026_entrants_and_publicly_measured_results[3]] [46]. Its own search result says it is a work in progress and not intended for live trading with real money [10_2025_2026_entrants_and_publicly_measured_results[3]] [46]. It should be treated as research code, not a measured product.

Freqst presents detailed backtesting results for individual Freqtrade strategies [10_2025_2026_entrants_and_publicly_measured_results[4]] [43]. The reviewed source does not provide enough independently verified methodology to call those results audited OOS evidence. A Reddit example reports a 30% improvement over holding in one ETH/BTC grid comparison [10_2025_2026_entrants_and_publicly_measured_results[5]] [69], but it is not a controlled multi-regime audit. The responsible conclusion is that no reviewed 2025-2026 entrant supplies a sufficiently complete, independently audited CRVUSDT 1h result for promotion.

A new entrant earns priority by publishing the full experiment: data range, untouched test range, fees, slippage, fills, leverage, drawdown, trade list, benchmark, parameter-search count, and a live or paper ledger. New branding, AI labels, or a recent creation date do not substitute for those fields.

## Public Walk-Forward, OOS, and Fee-Aware Evidence Register

The named public walk-forward implementation found in the search is freqtrade-ultimate's WFA document, which says it tests hyperopt parameters on data the optimizer did not see across sequential windows [public_walk_forward_oos_and_fee_aware_evidence_register[0]] [52]. General walk-forward guidance describes repeated training on past data and testing on unseen future data [public_walk_forward_oos_and_fee_aware_evidence_register[1]] [74]. The reviewed material does not provide a reproducible public performance table proving a particular strategy survived that process.

The most explicit fee-aware official implementations are Freqtrade's fee parameter and fee-inclusive calculations [public_walk_forward_oos_and_fee_aware_evidence_register[2]] [3], Jesse's backtest simulation of fees and order types [public_walk_forward_oos_and_fee_aware_evidence_register[3]] [13], Hummingbot's trade-cost percentage field [public_walk_forward_oos_and_fee_aware_evidence_register[4]] [10], Bitsgap's fee-inclusive backtest [public_walk_forward_oos_and_fee_aware_evidence_register[5]] [33], and Coinrule's claimed modeling of trading costs, slippage, and execution delays [public_walk_forward_oos_and_fee_aware_evidence_register[6]] [26]. NautilusTrader provides the deepest fill-model and order-book infrastructure [public_walk_forward_oos_and_fee_aware_evidence_register[7]] [16][public_walk_forward_oos_and_fee_aware_evidence_register[8]] [18].

The evidence hierarchy is consequently: fee-aware and reproducible local run; fee-aware but simplified fill model; platform statement that fees are included; gross backtest; landing-page claim. Only the first category should be used as a promotion result. A result can be fee-aware and still fail because it omits market impact, partial fills, funding, latency, or selection bias.

## Failure Modes That Kill Retail Bots

**Overtrading and fee drag.** More trades are not automatically better. 3Commas shows how a modest absolute fee can consume a large fraction of small gross profits [failure_modes_that_kill_retail_bots[0]] [28]. Count trades per day, average gross edge, average fee, spread, slippage, and net edge separately.

**No slippage or unrealistic fills.** Freqtrade can fill at a requested price within candle bounds without slippage [failure_modes_that_kill_retail_bots[1]] [3]. 3Commas uses next-candle-close simulation [failure_modes_that_kill_retail_bots[0]] [28]. NautilusTrader's fill models show why order-book or synthetic-book assumptions matter [failure_modes_that_kill_retail_bots[2]] [16]. Stress the strategy with adverse fills and compare paper fills to backtest fills.

**Lookahead and data leakage.** Freqtrade says all timestamps and indicators may be loaded together during backtesting [failure_modes_that_kill_retail_bots[3]] [5], and lookahead can make a strategy appear profitable by using future information [failure_modes_that_kill_retail_bots[3]] [5]. Run lookahead analysis, recursive analysis, and a code review of every indicator and dataframe shift.

**Overfit parameters.** Bailey's probability-of-backtest-overfitting work frames false positives as a central research risk [failure_modes_that_kill_retail_bots[4]] [55]. The practical remedy is a chronological split, limited trials, parameter plateaus, walk-forward windows, and an untouched final test [failure_modes_that_kill_retail_bots[5]] [48]. Do not select the best result from a large grid and call it evidence without correcting for selection.

**Compounding and inventory illusion.** TradingView percentage-of-equity sizing compounds by construction [failure_modes_that_kill_retail_bots[6]] [27]. DCA can show realized exits while accumulating a large losing inventory [failure_modes_that_kill_retail_bots[0]] [28]. Report both fixed-notional and compounding results, plus maximum floating drawdown and capital committed.

**Transport and exchange failure.** Webhook signals can be malformed, duplicated, late, rejected, rounded, or mapped to the wrong market [failure_modes_that_kill_retail_bots[6]] [27]. A profitable Pine chart does not prove that the exchange accepted the intended order. Build idempotency, acknowledgements, and reconciliation before any live test.

## Comparative Decision Table

| System | Actual strategy scope | Cost evidence | Fill realism | Public performance evidence | CRVUSDT 1h decision |
|---|---|---|---|---|---|
| Freqtrade | Python dataframe strategies, FreqAI, multi-exchange execution | Fees included; custom fee twice | Candle assumptions; no default slippage | Public code and diagnostics, no verified winner found | Highest priority for first benchmark |
| Hummingbot | Controllers, position, grid, DCA, arbitrage, XEMM, TWAP, market making | Dashboard trade-cost input | Modular executor; V2 historical replay | No universal public result found | High if connector and controller are configured |
| Jesse | Python strategies, multi-timeframe, spot/futures | Documentation says fees and order types simulated | Candle-by-candle model, partial-fill support | Rich metrics, no verified public winner found | High for rapid strategy prototyping |
| NautilusTrader | Event-driven strategies, execution algorithms, multi-venue | User-configured commission and fill models | Quote, trade, book, synthetic fills | Infrastructure evidence, not CRV results | Highest for promotion gate |
| OctoBot | DCA, grid, AI, TradingView, scripts | Backtest and paper tools; details vary by mode | Depends on mode and engine | No independent public result found | Connector and translation candidate |
| 3Commas | DCA, signal, grid, averaging, TradingView | Metrics include total fees | 1m candles and next-close assumption | Product claims, no verified return | Use only as pipeline comparison |
| Cryptohopper | Trading, copy, DCA, arbitrage, market making | Subscription public; performance absent | Product-specific, not established here | No numerical result on reviewed official page | Low for evidence generation |
| Coinrule | No-code indicator, price, time rules | Claims cost, slippage, delays modeled | Method not fully exposed | No numerical result on reviewed page | Useful rule prototype, not proof |
| Bitsgap | Grid, DCA and related bots | Backtest includes current trading fees | Short evaluation window in reviewed help | No independent winner found | Grid sensitivity only |
| TradingView plus webhook | Pine indicators or strategies plus external execution | Must add exchange and builder fees | Alert and receiver latency must be measured | Pine curve is not execution evidence | Use as signal leg with full ledger |
| Copy platforms | Leader replication and position sizing | Fees plus profit share and slippage | Follower can diverge from leader | Leaderboards are not audits | Lowest priority for CRV research |
| Gainium and new entrants | Grid, DCA, combo, AI or model strategies | Claims fee-aware backtesting | Product-specific | No independently audited CRV result found | Watchlist, not promotion |

The table's implication is straightforward: use Freqtrade, Jesse, or Hummingbot to create comparable candidates, NautilusTrader to challenge fills, and paper execution to challenge transport. Treat SaaS and copy products as execution alternatives, not evidence that a strategy works.

## CRVUSDT 1h Test Protocol

1. Define the instrument exactly: CRVUSDT spot or perpetual, venue, quote currency, leverage, and allowed side. Do not mix spot and futures results.
2. Acquire 1h OHLCV plus a lower detail timeframe. Freqtrade warns that candle backtesting cannot know intra-candle order [crvusdt_1h_test_protocol[0]] [3]. Use lower-timeframe detail for screening and order-book or trade data for promotion.
3. Establish a fixed fee schedule and a stress schedule. Include exchange fee, any SaaS or builder fee, spread, slippage, and funding where applicable. Binance and Bybit state that fees vary by tier/product/region [crvusdt_1h_test_protocol[1]] [37][crvusdt_1h_test_protocol[2]] [35].
4. Implement a baseline buy-and-hold benchmark and a no-trade control. Every bot must beat the benchmark net of costs, or explain why its objective is risk reduction rather than return.
5. Test one family at a time: trend, mean reversion, breakout, grid, DCA, and signal execution. Keep parameters deliberately small before any optimizer is used.
6. Split chronologically into development, validation, and untouched test. Then run rolling walk-forward windows. Record the number of trials and do not select only the best window.
7. Run Freqtrade lookahead and recursive checks, plus code review of all indicator shifts [crvusdt_1h_test_protocol[3]] [5].
8. Run fixed-notional and percentage-of-equity sizing separately. TradingView documents how percentage sizing compounds [crvusdt_1h_test_protocol[4]] [27].
9. Paper-trade for a predeclared number of signals and compare intended, received, submitted, accepted, partial, and filled orders. Do not replace missing fills with theoretical fills.
10. Promote only if net expectancy, drawdown, turnover, and execution gap remain acceptable under fee and slippage stress. Keep a kill switch for range breaks, abnormal spread, stale data, connector errors, and maximum inventory.

## EXTRACTION: STRATEGY FAMILIES

| family | source repo/bot (URL) | claimed edge | measured evidence (backtest numbers w/ fees? yes/no) | port-to-crvusdt fit (1h CRV: yes/no/needs-work) | priority |
|---|---|---|---|---|---|
| Directional indicator dataframe | https://github.com/freqtrade/freqtrade | Indicators create entry and exit signals [extraction_strategy_families[0]] [2] | No named public number; fees supported, slippage simplified | needs-work | 1 |
| Public Freqtrade strategy dumps | https://github.com/freqtrade/freqtrade-strategies | Reusable community buy/sell code [extraction_strategy_families[1]] [57] | Code exists; no verified survivor result | needs-work | 2 |
| Freqtrade AI/FreqAI | https://github.com/kowhi/Freqai-Strategy | Adaptive model signals [extraction_strategy_families[2]] [46] | No; repository says work in progress and not live-ready | needs-work | 8 |
| Hummingbot Position Executor | https://hummingbot.org/strategies/v2-strategies/executors | Discrete position lifecycle [extraction_strategy_families[3]] [6] | Trade-cost field available; no public CRV number | yes, after connector test | 3 |
| Hummingbot Grid/DCA | https://hummingbot.org/strategies/v2-strategies/executors | Automated ladder or averaging workflow [extraction_strategy_families[3]] [6] | No public result; costs configurable | needs-work | 6 |
| Hummingbot arbitrage/XEMM | http://hummingbot.org/gateway/strategies | Cross-market price or liquidity discrepancy [extraction_strategy_families[4]] [59] | No public CRV number | no, unless venues and latency support it | 9 |
| Jesse multi-timeframe strategy | https://github.com/jesse-ai/example-strategies | Documented example implementations [extraction_strategy_families[5]] [62] | Metrics and fees available; no verified public winner | yes, after OOS | 2 |
| Nautilus event-driven strategy | https://github.com/nautechsystems/nautilus_trader | Same research/live strategy with deterministic replay [extraction_strategy_families[6]] [17] | Yes infrastructure supports detailed fills; no public CRV number | yes, needs engineering | 1 |
| OctoBot Script | https://www.octobot.cloud/en/guides/octobot-script-docs/strategies | Pine-like scripting and backtesting [extraction_strategy_families[7]] [24] | No independent result | needs-work | 5 |
| TradingView Pine plus webhook | https://www.tradingview.com/pine-script-docs/faq/alerts | External execution of indicator/strategy alerts [extraction_strategy_families[8]] [31] | Pine numbers not execution evidence | needs-work | 7 |
| 3Commas DCA | https://help.3commas.io/en/articles/11477934-dca-bot-backtesting-guide | Averaging and predefined profit target [extraction_strategy_families[9]] [28] | Yes, fee metric; 1m next-close assumptions; no CRV number | needs-work | 6 |
| Grid | https://bitsgap.com/crypto-trading-bot/grid-bot | Capture oscillation inside a range [extraction_strategy_families[10]] [36] | Fees included in Bitsgap backtest; no independent result | needs-work | 6 |
| Copy execution | https://www.okx.com/en-eu/help/lead-traders-faq | Follow lead trades with profit sharing [extraction_strategy_families[11]] [40] | Leaderboard not audit; no CRV number | no | 10 |
| Fee-aware DCA/grid research | https://gainium.io/crypto-backtesting | Backtest DCA, grid, combo with exchange fees [extraction_strategy_families[12]] [54] | Platform claim; no independent result | needs-work | 5 |

## EXTRACTION: RISK + FEE HANDLING PATTERNS

| pattern | how it sizes/stops/accounts fees | who uses it (URL) | evidence it works |
|---|---|---|---|
| Explicit fee twice per round trip | Freqtrade applies the fee on entry and exit and includes fees in calculations [extraction_risk_fee_handling_patterns[0]] [3] | https://www.freqtrade.io/en/stable/backtesting | Fee handling is documented; profitability still requires local measurement |
| Trade-cost input | User supplies trade cost percentage for historical strategy evaluation | https://hummingbot.org/dashboard/backtest | Cost is configurable; no universal public result |
| Fee and order-type simulation | Jesse claims its engine simulates fees and order types | https://docs.jesse.trade/docs/backtest | Rich net metrics; no named independently audited winner |
| Order-book/fill model | Matching engine fills against recorded or synthetic book levels | https://nautilustrader.io/docs/latest/concepts/backtesting/fill-models | Mechanism directly targets fill realism; edge remains strategy-dependent |
| DCA averaging cap | Base order, averaging orders, scaling, take profit; maximum averaging is a warning signal | https://help.3commas.io/en/articles/11477934-dca-bot-backtesting-guide | Source supplies a fee-drag example, not durable strategy proof |
| Grid step threshold | Grid spacing must exceed exchange fees, spread, slippage, and platform charge | https://bitsgap.com/helpdesk/article/10023850035612-Backtest-bot-efficiency-analysis | Backtest includes fees; no independent live proof |
| Percentage-of-equity sizing | Position size compounds from current balance | https://help.3commas.io/en/articles/8637909-signal-bot-faq | Mechanism is documented; it can magnify both gains and losses |
| Fixed-size signal sizing | Use fixed USD order size to suppress compounding | https://help.3commas.io/en/articles/8637909-signal-bot-faq | Control is documented; test must compare it with compounding |
| Position and executor lifecycle | Position executor manages discrete entry, management, and close workflow | https://hummingbot.org/strategies/v2-strategies/executors | Operational control is documented; no public CRV result |
| Leader profit share | Copy trader can receive up to 30% according to OKX level | https://www.okx.com/en-us/help/lead-traders-trader-profit-sharing-rules | Cost is documented; follower outperformance is not established |
| Paper/live reconciliation | Compare intended alerts with real-time paper fills and exchange behavior | https://docs.freqtrade.io/en/latest/strategy-101 | Freqtrade says forward testing is more reliable than backtest; it is a validation step, not proof of profit |

## USAGE MAP FOR crvusdt

| rank | action | source (repo/URL) | effort | what it changes (engine/connector/sizing/catalog) |
|---:|---|---|---|---|
| 1 | Build a fee-inclusive Freqtrade 1h baseline with fixed notional, buy-and-hold, and no-trade controls | https://www.freqtrade.io/en/stable/backtesting | medium | engine, sizing, catalog |
| 2 | Run lookahead and recursive analysis before tuning any CRV rule | https://docs.freqtrade.io/en/2026.6/lookahead-analysis | low | engine |
| 3 | Implement the same trend and mean-reversion rules in Jesse and compare net metrics | https://docs.jesse.trade/docs/backtest/results | medium | engine, catalog |
| 4 | Add lower-timeframe detail and adverse slippage to challenge candle fills | https://docs.freqtrade.io/en/latest/strategy-101 | medium | engine |
| 5 | Paper-run accepted versus filled orders on the actual CRVUSDT venue | https://docs.freqtrade.io/en/latest/strategy-101 | medium | connector |
| 6 | Port the best simple rule into Hummingbot Position Executor with explicit trade cost | https://hummingbot.org/strategies/v2-strategies/executors | high | engine, connector |
| 7 | Use Nautilus order-book replay for the promotion candidate | https://nautilustrader.io/docs/latest/concepts/backtesting/fill-models | high | engine, connector |
| 8 | Test a bounded grid only after calculating round-trip fee and stress threshold | https://bitsgap.com/helpdesk/article/10023850035612-Backtest-bot-efficiency-analysis | medium | sizing, catalog |
| 9 | Test capped DCA with maximum inventory and a range-break stop, not unlimited averaging | https://help.3commas.io/en/articles/11477934-dca-bot-backtesting-guide | medium | sizing, risk |
| 10 | Add TradingView only after the internal bot works, with idempotent webhook reconciliation | https://www.tradingview.com/support/solutions/43000529348-how-to-configure-webhook-alerts | medium | connector |

## Synthesis

Across mechanism, scope, trade-offs, evidence, and time horizon, the systems divide into three groups. Freqtrade, Jesse, and Hummingbot are strategy research and deployment frameworks: they expose enough code or configuration to reproduce a local test, but they leave the edge to the user. NautilusTrader is an execution-research framework whose distinctive value is realistic event and fill modeling rather than a ready-made retail strategy. OctoBot and SaaS products compress implementation effort and broaden access, but their public pages generally establish features rather than independent performance. Copy platforms add a social selection layer and a profit-share cost rather than a new source of alpha.

The mechanism trade-off is equally important. Directional candle systems seek prediction; grids seek oscillation; DCA seeks a profitable exit after adverse movement; market makers seek spread and inventory control; arbitrage seeks relative mispricing; TradingView pipelines seek signal transport; and copy platforms seek leader replication. These mechanisms fail differently. A directional system fails through false signals and overfit indicators, a grid through range escape and fees, DCA through inventory concentration, market making through adverse selection, arbitrage through latency, TradingView through transport and fill mismatch, and copy trading through leader selection and follower divergence.

The evidence tension is the non-obvious conclusion. Products with the strongest marketing surfaces often expose the least independently verifiable performance, while products with the strongest measurement controls require more engineering. The right response is not to reject SaaS or to assume open source wins. It is to separate the research engine from the execution convenience layer: discover and validate the CRV edge in transparent code, then benchmark any SaaS, webhook, or copy route against the same ledger.

For the 1h CRVUSDT loop, the recommended sequence is Freqtrade or Jesse for fast candidate generation, Hummingbot for connector and executor testing, NautilusTrader for order-book promotion, and paper execution for the final reality check. Grid and DCA remain controlled side experiments. TradingView is a transport option, not an evidence standard. Copy trading is a low-priority benchmark because its leaderboard and follower economics make attribution difficult.

## CITATION REGISTER

1. https://github.com/freqtrade/freqtrade : Freqtrade open-source bot and capabilities
2. https://www.freqtrade.io/en/stable/backtesting : Freqtrade fees and candle-fill assumptions
3. http://docs.freqtrade.io/en/latest/strategy-101 : Freqtrade strategy and dry-run limits
4. https://docs.freqtrade.io/en/2026.6/lookahead-analysis : Freqtrade lookahead diagnostics
5. https://github.com/Freqtrade-Strategies : Public Freqtrade strategy organization
6. https://github.com/freqtrade/freqtrade-strategies : Community strategy dump
7. https://github.com/davidzr/freqtrade-strategies : Additional strategy collection
8. https://strat.ninja/ : Expired parked strategy audit domain
9. https://github.com/titouannwtt/freqtrade-ultimate/blob/main/docs/walk-forward-analysis.md : Public Freqtrade walk-forward procedure
10. https://hummingbot.org/strategies/v2-strategies : Hummingbot V2 architecture
11. https://hummingbot.org/strategies/v2-strategies/controllers : Hummingbot controllers
12. https://hummingbot.org/strategies/v2-strategies/executors : Hummingbot executor catalog
13. https://hummingbot.org/strategies/v2-strategies/examples : Hummingbot controller examples
14. https://hummingbot.org/dashboard/backtest : Hummingbot trade-cost backtesting
15. https://hummingbot.org/gateway/strategies : Hummingbot Gateway strategies
16. https://github.com/hummingbot/hummingbot : Hummingbot open-source framework
17. https://deepwiki.com/hummingbot/hummingbot/8-v2-backtesting : Hummingbot V2 replay description
18. https://docs.jesse.trade/ : Jesse documentation
19. https://docs.jesse.trade/docs/backtest : Jesse backtest workflow
20. https://docs.jesse.trade/docs/backtest/results : Jesse metrics
21. https://github.com/jesse-ai/jesse : Jesse core repository
22. https://github.com/jesse-ai/example-strategies : Jesse example strategies
23. https://jesse.trade/ : Jesse product workflow
24. https://nautilustrader.io/ : NautilusTrader platform
25. https://github.com/nautechsystems/nautilus_trader : Nautilus repository
26. https://nautilustrader.io/docs/latest/concepts/backtesting : Nautilus backtesting
27. https://nautilustrader.io/docs/nightly/concepts/backtesting : Nautilus shared live components
28. https://nautilustrader.io/docs/latest/concepts/backtesting/fill-models : Nautilus fill models
29. https://nautilustrader.io/docs/latest/concepts/backtesting/execution-flow : Nautilus execution flow
30. https://nautilustrader.io/docs/latest/getting_started/quickstart : Nautilus EMA example
31. https://nautilustrader.io/docs/latest/concepts/backtesting/fill-prices-and-matching : Nautilus fill prices
32. https://github.com/Drakkar-Software/OctoBot : OctoBot repository
33. https://www.octobot.cloud/en/guides/octobot-trading-modes/trading-modes : OctoBot modes
34. https://www.octobot.cloud/en/guides/octobot-script-docs/strategies : OctoBot Script
35. https://github.com/Drakkar-Software/OctoBot-Backtesting : Archived OctoBot backtesting repository
36. https://github.com/Drakkar-Software/OctoBot/blob/master/docs/content/octobot-script/strategies.md : OctoBot strategy documentation
37. https://github.com/Drakkar-Software/OctoBot/blob/master/packages/tentacles/Evaluator/Strategies/dip_analyser_strategy_evaluator/dip_analyser_strategy.py : OctoBot dip strategy code
38. https://www.cryptohopper.com/pricing : Cryptohopper plans and features
39. https://www.cryptohopper.com/ : Cryptohopper capability claims
40. https://www.cryptohopper.com/marketplace : Cryptohopper marketplace
41. https://coinrule.com/free-strategy-builder : Coinrule rules and claimed backtesting
42. https://coinrule.com/ : Coinrule platform
43. https://coinrule.com/crypto-grid-bot : Coinrule grid product
44. https://help.3commas.io/en/articles/11477934-dca-bot-backtesting-guide : 3Commas DCA backtesting
45. https://help.3commas.io/en/articles/8637909-signal-bot-faq : 3Commas signal pipeline
46. https://help.3commas.io/en/articles/4829733-dca-bot-introduction-to-backtesting : 3Commas backtest introduction
47. https://3commas.io/blog/ai-trading-bot-performance-analysis : 3Commas performance discussion
48. https://bitsgap.com/crypto-trading-bot/grid-bot : Bitsgap grid mechanism
49. https://bitsgap.com/helpdesk/article/10023850035612-Backtest-bot-efficiency-analysis : Bitsgap fee-aware backtest
50. https://bitsgap.com/crypto-trading-bot : Bitsgap bot capabilities
51. https://www.tradingview.com/pine-script-docs/faq/alerts : Pine alert mechanisms
52. https://www.tradingview.com/support/solutions/43000529348-how-to-configure-webhook-alerts : TradingView webhooks
53. https://wundertrading.com/en/tradingview-automated-trading : TradingView automation
54. https://wundertrading.com/en/pricing : WunderTrading builder fee
55. https://www.binance.com/en/support/faq/detail/360033544231 : Binance futures fee variation
56. https://www.bybit.com/en/help-center/article/Trading-Fee-Structure : Bybit fee variation
57. https://gainium.io/crypto-backtesting : Gainium fee-aware backtesting claim
58. https://gainium.io/grid-bot : Gainium grid and paper trading
59. https://gainium.io/help/backtesting-grid-bots : Gainium grid backtest
60. https://bingx.com/en/learn/guide/copy-trading : BingX copy mechanics
61. https://bingx.com/en/support/articles/12714265777807 : BingX copy rules
62. https://bingx.com/en/support/articles/7534512564377-traderslistofavailabletradingpairsforperpetualfuturescopytrading : BingX pair limits
63. https://www.okx.com/en-eu/help/lead-traders-faq : OKX lead trader rules
64. https://www.okx.com/en-us/help/lead-traders-trader-profit-sharing-rules : OKX profit sharing
65. https://www.okx.com/en-us/fees : OKX fee schedule
66. https://www.okx.com/help/section/product-documentation-copy-trading : OKX copy documentation
67. https://www.bybit.com/en/help-center/article/How-Can-Master-Traders-Rank-in-The-Different-Categories : Bybit ranking
68. https://www.bybit.com/en/help-center/article/Master-Trader-Agreement-Copy-Trading : Bybit agreement
69. https://www.okx.com/en-us/help/copy-trading-frequently-asked-questions : OKX copy FAQ
70. https://github.com/kowhi/Freqai-Strategy : 2025 FreqAI research repository
71. https://freqst.com/strategy/5a4ea90b84c97db71533077401e10d7d1f6205b59bba3efd92fc780ee252f0c67854de31936fa : Freqtrade strategy result page
72. https://www.reddit.com/r/CryptoCurrency/comments/wrvx8j/i_backtested_which_strategy_would_make_more_btc : Community grid comparison
73. https://github.com/jesse-ai : Jesse organization
74. https://www.tradingview.com/chart/BTCUSD/OdlsAsYZ-Backtesting-on-TradingView : TradingView backtest example
75. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf : Backtest overfitting paper
76. https://scholarworks.wmich.edu/math_pubs/43 : Backtest overfitting publication
77. https://tradingstrategy.ai/docs/learn/backtesting.html : Backtest methodology
78. https://forvest.io/blog/backtest-optimization-crypto : Chronological and walk-forward guidance
79. https://www.sentivue.net/research/slippage-modeling : Slippage impact discussion
80. https://algoevidence.com/paper-trading-vs-live-trading : Paper versus live execution
81. https://www.bsic.it/wp-content/uploads/2025/10/Backtesting-Series-Episode-5-Transaction-COst-Modelling.pdf : Transaction cost modeling
82. https://www.cryptohopper.com/about : Cryptohopper founding and company description
83. https://veles.finance/ : Veles bot platform
84. https://www.quantconnect.com/ : QuantConnect research platform
85. https://condor.hummingbot.org/bots/backtesting : Hummingbot backtest limitation
86. https://www.copytradeinsider.com/blog/okx-vs-bybit : Third-party copy comparison
87. https://uwuu.ai/blog/bitget-copy-trading : Third-party Bitget fee discussion
88. https://www.binance.com/en-IN/square/post/1283882747290 : Unverified Bitget search result host
89. https://help.3commas.io/en/articles/7000384-dca-bot-reinvestment-and-risk-reduction-features : 3Commas reinvestment feature
90. https://3commas.io/blog/dca-bot---trigger-safety-orders-with-signals : 3Commas signal DCA feature

SELF-CHECK: 90 unique URLs, 10 of 10 coverage items addressed
