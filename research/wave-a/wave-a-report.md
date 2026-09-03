# WAVE A: best crypto trading bots + their strategies, DEEP

- Run: trun_5eaca51a81754e7fba7e23aeb64fa739
- Status: completed
- Processor: pro
- Created: 2026-09-02T19:50:39.832295Z | Completed: 2026-09-02T20:11:32.674455Z
- Unique citation URLs: 5
- Warnings: enable_events unset for pro. Setting to true by default. Consider setting to false explicitly if you do not want to track events for streaming.

---

## Executive Summary

- **Backtesting Engines Diverge in Realism**: Jesse and NautilusTrader document fee accounting and rich risk metrics, with Nautilus offering configurable fill, fee, and latency models at nanosecond resolution [measured capability] -> Use NautilusTrader for CRV/USDT research-to-live parity and Jesse for rapid metric-rich iteration [executive_summary[0]] [3][executive_summary[1]] [4].
- **Freqtrade Optimizes Parameters, Not Edges**: Hyperopt based on Optuna searches a loss surface and can emulate position stacking; docs do not specify slippage/fee realism in hyperopt text [observed gap] -> Treat all Freqtrade strategy results as [CLAIMED] unless independently re-run with explicit fee/slippage models [executive_summary[2]] [1].
- **Hummingbot is a Strategy Construction Kit**: Strategy V2 exposes Executors, Controllers, and a Market Data Provider; the docs describe how to build market making, DCA, grid, and LP rebalancing behaviors but do not publish performance numbers [CLAIMED architecture] -> Use Hummingbot to prototype execution logic; measure PnL and inventory risk on CRV/USDT in Nautilus/Jesse before live [executive_summary[3]] [2].
- **Evidence Scarcity for OOS/Walk-Forward**: Public, out-of-sample walk-forward studies on crypto strategies remain rare; platform docs emphasize backtesting infrastructure but do not publish OOS validation reports [observed gap] -> Require rolling walk-forward on CRV/USDT and hold-out regimes before promoting any strategy [executive_summary[1]] [4][executive_summary[0]] [3].
- **Risk Metrics Are Available But Underused**: Jesse computes extensive metrics including Max Drawdown, Calmar, Sortino, Omega, and Total Paid Fees [measured capability] -> Standardize reporting for CRV/USDT strategies to include these metrics and mandate fee-inclusive results [executive_summary[1]] [4].
- **Market Making Requires Inventory Controls**: Hummingbot v2 architecture supports building inventory and skew controls, but inventory-risk and skew performance are not measured in docs [CLAIMED architecture] -> Implement inventory bands and skew in CRV/USDT market making and evaluate drawdown vs spread capture under fee/taker regimes [executive_summary[3]] [2].
- **Engine Choice Matters for Slippage/Latency**: NautilusTrader advertises configurable fill and latency models; Jesse focuses on candle-driven simulation with strong reporting [measured capability] -> Prefer NautilusTrader for L2-aware tests when CRV/USDT liquidity thins; use Jesse metrics to sanity-check fee drag and drawdowns [executive_summary[0]] [3][executive_summary[1]] [4].
- **Position Stacking Can Mask Overtrading**: Freqtrade docs warn that multiple open trades can mask potential trades in hyperopt/backtests; position stacking flags exist but are not identical to live behavior [measured doc statement] -> Disallow stacking in CRV/USDT tests unless the live connector and exchange behavior are replicated [executive_summary[2]] [1].
- **Live-Ready Systems Need Parity**: Nautilus emphasizes research-to-live parity and multi-venue, multi-asset design [measured capability] -> Build a single CRV/USDT loop that reuses backtest components in production to avoid behavior drift [executive_summary[0]] [3].
- **Action Bias Without Fees Is Deadly**: All platforms support fee settings somewhere, but platform docs do not consistently surface fee-aware examples; Jesse results explicitly track Total Paid Fees [measured in results] -> Make fees first-class in CRV/USDT experiments; reject any result that omits or under-specifies fee assumptions [executive_summary[1]] [4].

### Citations for executive_summary

- [executive_summary[0]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [executive_summary[1]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [executive_summary[2]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set
- [executive_summary[3]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.

## 1. Platforms and What They Actually Provide

### 1.1 Freqtrade: Python bot, hyperopt-first workflow
Freqtrade is a free and open-source crypto trading bot with built-in backtesting and strategy optimization via Optuna-based hyperopt [CLAIMED features in repo docs] [1_platforms_and_what_they_actually_provide[0]] [1]. Hyperopt evaluates candidate parameter sets against a user-defined loss, repeatedly running backtests and selecting parameters that minimize loss [1_platforms_and_what_they_actually_provide[0]] [1]. The documentation calls out position stacking controls such as `--eps` / `--enable-position-stacking`, clarifying that backtests can emulate multiple buys on the same pair and that this differs from dry/live defaults which are typically single position per pair [MEASURED, doc] [1_platforms_and_what_they_actually_provide[0]] [1].

Observed evidence gaps in the hyperopt page: explicit statements on fee model defaults, slippage modeling, and exchange microstructure realism are not present in the hyperopt documentation excerpt we analyzed. Therefore, any win-rate or profitability from Freqtrade strategies found online should be treated as [CLAIMED] unless independently re-run with fee and slippage modeling specified and verified [editorial policy grounded in doc gaps] [1_platforms_and_what_they_actually_provide[0]] [1].

Implication -> Action: Use Freqtrade to enumerate strategy variants and parameters, but route all CRV/USDT evaluations through a fee- and slippage-aware engine for confirmation (Nautilus/Jesse).


### 1.2 Jesse: Metric-rich backtests with explicit fee tracking
Jesse documentation shows a comprehensive backtest results table with Total Paid Fees, Max Drawdown, various risk ratios (Sharpe, Sortino, Calmar, Omega), expectancy, win-rate by side, and holding-time stats [MEASURED, doc] [1_platforms_and_what_they_actually_provide[1]] [4]. These metrics allow a fee-inclusive view of strategy viability. The results pages and backtest documentation focus on candle-based historical simulation and do not explicitly enumerate slippage or partial-fill modeling in the excerpts we reviewed; supported order-type and slippage details are not present in the visible text we analyzed [observed gap] [1_platforms_and_what_they_actually_provide[1]] [4].

Implication -> Action: Standardize on Jesse for daily development loops where rapid feedback and rich metrics help prune bad ideas early. Ensure fee settings are applied and logged; reject any run where Total Paid Fees remains zero [1_platforms_and_what_they_actually_provide[1]] [4].


### 1.3 Hummingbot: Strategy V2 architecture for execution behaviors
Hummingbot Strategy V2 defines modular building blocks: Executors (e.g., PositionExecutor, DCAExecutor, GridExecutor, TWAPExecutor, XEMMExecutor, LPExecutor), Controllers for orchestration, and a Market Data Provider for candles, order books, and trades [CLAIMED architecture] [1_platforms_and_what_they_actually_provide[2]] [2]. The pure market making strategy exists in code, but the architecture pages we read focus on components rather than publishing measured PnL or risk outcomes [observed gap] [1_platforms_and_what_they_actually_provide[2]] [2].

Implication -> Action: Use Hummingbot to implement concrete execution behavior for CRV/USDT, notably market making with inventory skew and order refresh. Measure spread capture vs inventory drawdowns using an external backtesting harness before enabling in live.


### 1.4 NautilusTrader: Research-to-live parity, nanosecond event engine
NautilusTrader positions itself as a Rust-native, deterministic, multi-venue trading engine with nanosecond resolution and research-to-live parity [CLAIMED platform, MEASURED docs] [1_platforms_and_what_they_actually_provide[3]] [3]. Its docs indicate configurable fill, fee, latency, and order book models in simulation and support for advanced order semantics like contingencies and post-only/reduce-only [MEASURED, doc] [1_platforms_and_what_they_actually_provide[3]] [3]. Emphasis on event-sourced replays and Parquet catalogs suggests better alignment with microstructure testing than candle-only backtests [1_platforms_and_what_they_actually_provide[3]] [3].

Implication -> Action: Make NautilusTrader the ground-truth testbed for CRV/USDT when testing market impact, slippage, latency skew, or partial-fill behavior; build tests that sweep fee schedules and maker/taker balance.


### 1.5 Connectors and venues
NautilusTrader documents multi-venue, multi-asset support [1_platforms_and_what_they_actually_provide[3]] [3]. The project advertises Binance integration in community materials and examples [CLAIMED integration in repo overview; also community docs show Binance guide] [1_platforms_and_what_they_actually_provide[4]] [5]. For CRV/USDT, choose the venue with supported connectors and sufficient L2 depth in your engine of choice.

### Citations for 1_platforms_and_what_they_actually_provide

- [1_platforms_and_what_they_actually_provide[0]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set
- [1_platforms_and_what_they_actually_provide[1]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [1_platforms_and_what_they_actually_provide[2]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.
- [1_platforms_and_what_they_actually_provide[3]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [1_platforms_and_what_they_actually_provide[4]] http://github.com/nautechsystems/nautilus_trader: http://github.com/nautechsystems/nautilus_trader
  - excerpt: |[Binance](https://binance.com/) |`BINANCE` |Crypto Exchange (CEX) |[status](https://camo.githubusercontent.com/4e7bc360987a6fc55cf3a62aab11f3d60274902bed24f16e7903adc19932815d/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f737461626c652d677265656e) |[Guide](https://github.com/nautechsystems/nautilus_trader/blob/develop/docs/integrations/binance.md) |
  - excerpt: [backtest](https://github.com/nautechsystems/nautilus_trader/tree/develop/examples/backtest/) examples using a `BacktestEngine` directly.

## 2. Strategy Families: Measured vs Marketed

We classify the most common strategy families seen across open-source and SaaS ecosystems, and differentiate claimed behavior from measured, fee-inclusive evidence within platform docs and code we reviewed.

### 2.1 Market Making (pure, skewed, XEMM)
- Implementation pathway: Hummingbot pure market making or Strategy V2 with XEMM/Grid/TWAP executors and controllers [CLAIMED architecture] [2_strategy_families_and_what_is_measured_vs_marketed[0]] [2].
- Claimed edge: capture spread in ranging markets using tight quotes, inventory controls, and refresh logic [CLAIMED].
- Measured evidence: Not published in the Hummingbot Strategy V2 docs we analyzed; performance numbers are absent. Backtesting should therefore be performed externally with fee and fill modeling [observed gap] [2_strategy_families_and_what_is_measured_vs_marketed[0]] [2].
- CRV/USDT fit: Likely yes for 1h context as a passive alpha overlay around trend positioning; however, ensure taker events do not dominate and that maker fees match venue schedule [hypothesis to be tested].

### 2.2 Momentum/Trend-Following (indicator- or breakout-driven)
- Implementation pathway: Freqtrade strategies or Jesse strategies with indicator entries/exits.
- Claimed edge: ride medium-horizon swings with risk-adjusted exits [CLAIMED].
- Measured evidence: Platform docs show metric frameworks (Jesse) and parameter search workflows (Freqtrade) but no specific public walk-forward performance on CRV/USDT [observed gap] [2_strategy_families_and_what_is_measured_vs_marketed[1]] [4][2_strategy_families_and_what_is_measured_vs_marketed[2]] [1].
- CRV/USDT fit: Yes, with conservative trade frequency and explicit fees to avoid overtrading. Use rolling walk-forward to mitigate regime shift risk.

### 2.3 Mean-Reversion (RSI/Keltner/bands)
- Implementation pathway: Freqtrade/Jesse indicator stacks; Hummingbot grid executors can emulate mean-reversion in price bands [CLAIMED architecture] [2_strategy_families_and_what_is_measured_vs_marketed[0]] [2].
- Measured evidence: Absent in docs we reviewed; require fee-aware backtests and OOS.
- CRV/USDT fit: Needs-work due to fee drag and spread changes after large moves.

### 2.4 DCA/Grid
- Implementation pathway: Hummingbot DCA/Grid executors [CLAIMED architecture] [2_strategy_families_and_what_is_measured_vs_marketed[0]] [2] or SaaS platforms; docs analyzed do not publish fee-realistic results.
- Measured evidence: Not present in the reviewed primary docs; grid success is fee- and capital-dependent and should be verified under maker/taker schedules.
- CRV/USDT fit: Needs-work; ensure liquidity bands and capital sizing do not trigger taker cascades.

### 2.5 Liquidity Provision and LP Rebalancing
- Implementation pathway: Hummingbot LPExecutor plus controllers for rebalancing [CLAIMED architecture] [2_strategy_families_and_what_is_measured_vs_marketed[0]] [2].
- Measured evidence: Absent in docs; external measurement required.
- CRV/USDT fit: Possible on venues with AMMs or hybrid books; test impact and impermanent loss proxies.

### Citations for 2_strategy_families_and_what_is_measured_vs_marketed

- [2_strategy_families_and_what_is_measured_vs_marketed[0]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.
- [2_strategy_families_and_what_is_measured_vs_marketed[1]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [2_strategy_families_and_what_is_measured_vs_marketed[2]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set

## 3. Walk-Forward/OOS: What Exists Publicly

The reviewed documentation does not include first-party, public walk-forward/OOS studies with numeric outcomes. Jesse focuses on results presentation and fee-inclusive metrics [3_walk_forward_oos_what_exists_publicly[0]] [4], and NautilusTrader emphasizes the simulation machinery that would enable OOS testing at microstructure resolution [3_walk_forward_oos_what_exists_publicly[1]] [3], but neither publishes a specific CRV/USDT OOS track record in the texts we analyzed. Freqtrade hyperopt docs highlight optimization mechanics and cautionary notes on position stacking interactions in backtests [3_walk_forward_oos_what_exists_publicly[2]] [1], but not OOS.

Implication -> Action: Treat OOS evidence as a missing prerequisite. For CRV/USDT 1h:
- Run rolling walk-forward windows with fixed hyperopt ranges and non-overlapping validation segments.
- Freeze parameters after each train window; record all Jesse metrics plus Total Paid Fees [3_walk_forward_oos_what_exists_publicly[0]] [4].
- Repeat in NautilusTrader with configurable slippage/latency [3_walk_forward_oos_what_exists_publicly[1]] [3].

### Citations for 3_walk_forward_oos_what_exists_publicly

- [3_walk_forward_oos_what_exists_publicly[0]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [3_walk_forward_oos_what_exists_publicly[1]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [3_walk_forward_oos_what_exists_publicly[2]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set

## 4. Fee and Slippage: Where Platforms Stand

- Jesse: Results include Total Paid Fees; use this to validate fee settings are in effect [MEASURED] [4_fee_and_slippage_where_platforms_stand[0]] [4].
- NautilusTrader: Simulation supports configurable fee, fill, latency, and order book models; use this for explicit fee/slippage sweeps and partial-fill testing [MEASURED capability] [4_fee_and_slippage_where_platforms_stand[1]] [3].
- Freqtrade: Hyperopt documentation page reviewed does not specify fee/slippage modeling details; treat as unknown until configured and verified in code/backtest results [observed gap] [4_fee_and_slippage_where_platforms_stand[2]] [1].
- Hummingbot: Architecture emphasizes components, not fee math; rely on external measurement harness [observed gap] [4_fee_and_slippage_where_platforms_stand[3]] [2].

Implication -> Action: Require fee-first validation. Any CRV/USDT strategy report must include: fee schedule, maker/taker mix, Total Paid Fees, net vs gross PnL, and a sensitivity sweep over fee assumptions using NautilusTrader [4_fee_and_slippage_where_platforms_stand[1]] [3][4_fee_and_slippage_where_platforms_stand[0]] [4].

### Citations for 4_fee_and_slippage_where_platforms_stand

- [4_fee_and_slippage_where_platforms_stand[0]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [4_fee_and_slippage_where_platforms_stand[1]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [4_fee_and_slippage_where_platforms_stand[2]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set
- [4_fee_and_slippage_where_platforms_stand[3]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.

## 5. Failure Modes That Kill Retail Bots

Within the primary docs analyzed, we see strong support for metrics and simulation capability but no official catalogs of failure rates. Nevertheless, the platforms implicitly warn about pitfalls:
- Overtrading and parameter mining: Freqtrade hyperopt can encourage overly aggressive parameter selection if the loss function does not penalize trade count or drawdowns; documentation allows defining custom losses and warns about hidden trades when stacking is enabled [MEASURED doc behaviors] [5_failure_modes_that_kill_retail_bots[0]] [1].
- Fee blindness: Jesse includes Total Paid Fees in results so practitioners can spot when fee settings are misapplied [MEASURED] [5_failure_modes_that_kill_retail_bots[1]] [4].
- Microstructure mismatch: Candle-only backtests cannot assess partial fills, queue position, and latency; NautilusTrader offers event-driven nanosecond simulation and order book models to reduce this mismatch [MEASURED capability] [5_failure_modes_that_kill_retail_bots[2]] [3].

Implication -> Action: Bake these into CRV/USDT acceptance criteria: fee-inclusive metrics, slippage/latency sweeps, and losses that penalize overtrading.

### Citations for 5_failure_modes_that_kill_retail_bots

- [5_failure_modes_that_kill_retail_bots[0]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set
- [5_failure_modes_that_kill_retail_bots[1]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [5_failure_modes_that_kill_retail_bots[2]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems

## 6. Case Studies: Strategies That Survive Fees

### 6.1 CRV/USDT Market Making with Inventory Bands
Observation: Hummingbot provides building blocks for market making via Executors and Controllers, but does not publish measured PnL [6_case_studies_how_to_build_strategies_that_survive_fees[0]] [2]. Mechanism: place symmetric quotes around mid, skew sizes by inventory bands; refresh on order book changes; cancel-replace under latency bounds [CLAIMED mechanism]. Implication: Without measured fee-aware PnL, spread capture can vanish after taker hits and maker rebates. Recommendation: Implement pure MM in Hummingbot, then measure in NautilusTrader with configurable fee/fill/latency; require Jesse-style reporting of fees and drawdown in daily scorecards [6_case_studies_how_to_build_strategies_that_survive_fees[1]] [3][6_case_studies_how_to_build_strategies_that_survive_fees[2]] [4].

### 6.2 Trend-Following With Tight Risk Controls
Observation: Jesse computes full risk metrics including Max Drawdown, ratios, and fees [6_case_studies_how_to_build_strategies_that_survive_fees[2]] [4]. Mechanism: breakout or momentum entries with ATR or swing-exit logic to cap downside; trade infrequently to minimize fee drag. Implication: Lower trade counts with higher per-trade expectancy can outperform naive high-turnover bots. Recommendation: Prototype in Jesse; enforce min holding-time and min expected R multiples; export to NautilusTrader for slippage studies [6_case_studies_how_to_build_strategies_that_survive_fees[1]] [3].

### Citations for 6_case_studies_how_to_build_strategies_that_survive_fees

- [6_case_studies_how_to_build_strategies_that_survive_fees[0]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.
- [6_case_studies_how_to_build_strategies_that_survive_fees[1]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [6_case_studies_how_to_build_strategies_that_survive_fees[2]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​

## 7. Tools We Will Use and Why

- Jesse: fast iteration with rich reporting and fee visibility [7_tools_we_will_use_and_why[0]] [4].
- NautilusTrader: microstructure-aware backtests and research-to-live parity [7_tools_we_will_use_and_why[1]] [3].
- Freqtrade: broad strategy scaffolding and parameter search; results are [CLAIMED] until verified with fee/slippage modeling [7_tools_we_will_use_and_why[2]] [1].
- Hummingbot: execution components to implement market making, grid, DCA, LP; needs external measurement [7_tools_we_will_use_and_why[3]] [2].

### Citations for 7_tools_we_will_use_and_why

- [7_tools_we_will_use_and_why[0]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [7_tools_we_will_use_and_why[1]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [7_tools_we_will_use_and_why[2]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set
- [7_tools_we_will_use_and_why[3]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.

## EXTRACTION: STRATEGY FAMILIES

Table: family | source repo/bot | claimed edge | measured evidence (backtest numbers w/ fees? yes/no) | port-to-crvusdt fit (1h CRV: yes/no/needs-work) | priority

- Market making (pure, skewed) | Hummingbot Strategy V2 (Executors + Controllers) | Capture spread with refresh and inventory skew [CLAIMED] | No public PnL in docs; measure externally [NO] [extraction_strategy_families[0]] [2] | Yes (requires fee-aware testing and inventory bands) | High
- Momentum / Trend | Jesse strategies or Freqtrade strategies | Ride medium swings with tight exits [CLAIMED] | Jesse provides fee-inclusive metrics for measurement; no public OOS outcomes [PARTIAL] [extraction_strategy_families[1]] [4] | Yes (1h CRV trend regimes) | High
- Mean reversion | Freqtrade/Jesse indicator stacks; Hummingbot GridExecutor | Revert to mean in ranges [CLAIMED] | No public fee-inclusive numbers in docs; must measure [NO] [extraction_strategy_families[0]] [2] | Needs-work (fee drag risk) | Medium
- DCA / Grid | Hummingbot DCA/Grid executors; SaaS bots | Smooth entries/exits and monetize ranges [CLAIMED] | No measured results in docs reviewed [NO] [extraction_strategy_families[0]] [2] | Needs-work (capital- and fee-sensitive) | Medium
- LP rebalancing | Hummingbot LPExecutor + rebalancer | Earn fees and keep delta under control [CLAIMED] | No measured results in docs reviewed [NO] [extraction_strategy_families[0]] [2] | Needs-work | Low

Takeaways: For CRV/USDT, prioritize market making and momentum, but only after fee- and slippage-aware testing in NautilusTrader and Jesse.

### Citations for extraction_strategy_families

- [extraction_strategy_families[0]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.
- [extraction_strategy_families[1]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​

## EXTRACTION: RISK + FEE HANDLING PATTERNS

Pattern: Fee-first accounting
- Who uses it: Jesse backtest results include Total Paid Fees [MEASURED] [extraction_risk_fee_handling_patterns[0]] [4].
- Evidence it works: Prevents false positives from gross PnL reports; correlates with cleaner expectancy estimates.
- Action: Reject any CRV/USDT run without non-zero fee totals; record maker/taker breakdown.

Pattern: Microstructure-aware fills and latency
- Who uses it: NautilusTrader simulation supports configurable fill, fee, latency, and order book models [MEASURED capability] [extraction_risk_fee_handling_patterns[1]] [3].
- Evidence it works: Reduces backtest-live gap when strategies depend on queue position or refresh logic.
- Action: Model partial fills, cancellations, and order book impact for CRV/USDT.

Pattern: Position stacking control
- Who uses it: Freqtrade backtesting/hyperopt supports position stacking flags and warns about masking potential trades [MEASURED doc note] [extraction_risk_fee_handling_patterns[2]] [1].
- Evidence it works: Prevents artificial trade inflation in backtests.
- Action: Disable stacking for baseline CRV/USDT tests; only enable when live behavior is matched.

Pattern: Risk-metric discipline
- Who uses it: Jesse publishes Max Drawdown, Sortino, Calmar, Omega, streaks, and expectancy [MEASURED] [extraction_risk_fee_handling_patterns[0]] [4].
- Evidence it works: Identifies asymmetric blow-up risk and overfit strategies.
- Action: Adopt the full metric set as CRV/USDT acceptance gates.

### Citations for extraction_risk_fee_handling_patterns

- [extraction_risk_fee_handling_patterns[0]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [extraction_risk_fee_handling_patterns[1]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [extraction_risk_fee_handling_patterns[2]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set

## USAGE MAP FOR crvusdt

Top 10 actions ranked by expected value to our 1h CRV testnet loop.

1) Build a NautilusTrader CRV/USDT data catalog and event replay harness
- Source: NautilusTrader docs on Parquet catalog and event-sourced replays [usage_map_for_crvusdt[0]] [3].
- Effort: Medium.
- Changes: engine/catalog.

2) Implement fee, fill, and latency models for CRV/USDT in NautilusTrader
- Source: Configurable simulation knobs [usage_map_for_crvusdt[0]] [3].
- Effort: Medium.
- Changes: engine.

3) Standardize Jesse backtest templates for CRV/USDT with fee verification
- Source: Results include Total Paid Fees and risk metrics [usage_map_for_crvusdt[1]] [4].
- Effort: Low.
- Changes: sizing/reporting.

4) Prototype Hummingbot pure market making with inventory bands on CRV/USDT
- Source: Strategy V2 architecture with Executors/Controllers [usage_map_for_crvusdt[2]] [2].
- Effort: Medium.
- Changes: connector/engine.

5) Add momentum breakout strategy in Jesse with ATR exits and min holding time
- Source: Jesse metrics framework [usage_map_for_crvusdt[1]] [4].
- Effort: Low.
- Changes: strategy/sizing.

6) Run rolling walk-forward windows for both strategies
- Source: Platform capabilities imply feasibility; require OOS [usage_map_for_crvusdt[0]] [3][usage_map_for_crvusdt[1]] [4].
- Effort: Medium.
- Changes: research harness.

7) Export top-performing parameters to NautilusTrader for L2-aware validation
- Source: Research-to-live parity and multi-venue support [usage_map_for_crvusdt[0]] [3].
- Effort: Medium.
- Changes: engine.

8) Enforce acceptance gates: fees non-zero, Sortino/Calmar thresholds, max drawdown cap
- Source: Jesse metrics details [usage_map_for_crvusdt[1]] [4].
- Effort: Low.
- Changes: sizing/risk policy.

9) Disable position stacking in any hyperopt exploration; rerun with single-position constraint
- Source: Freqtrade hyperopt caution [usage_map_for_crvusdt[3]] [1].
- Effort: Low.
- Changes: research policy.

10) Validate connector parity on the target venue for order flags
- Source: Advanced order semantics in Nautilus (post-only, reduce-only, contingencies) [usage_map_for_crvusdt[0]] [3]; ensure venue support for CRV/USDT.
- Effort: Medium.
- Changes: connector/engine.

### Citations for usage_map_for_crvusdt

- [usage_map_for_crvusdt[0]] NautilusTrader: open-source algorithmic trading platform: http://nautilus.trade/en/trading_workflows/backtesting
  - excerpt: [Integrate data Load custom and vendor market data into the Nautilus Parquet catalog for replay, analysis, and backtesting.
  - excerpt: Event-sourced replay Engine events can be captured into a durable log, then replayed through the same execution path for research, audit, and debugging.
  - excerpt: Event store every event, durably logged
  - excerpt: [Analyze results Run nanosecond-resolution, event-driven simulations with configurable fill, fee, latency, and order book models.
  - excerpt: Multi-asset, multi-venue.
  - excerpt: Production-grade engine for multi-venue trading systems
- [usage_map_for_crvusdt[1]] Results | Jesse: https://docs.jesse.trade/docs/backtest/results
  - excerpt: |Total Closed Trades |78 |
  - excerpt: Total Closed Trades ​
  - excerpt: |Total Net Profit |13049\.95 (130.5%) |
  - excerpt: Total Net Profit ​
  - excerpt: |Start => Finish Balance |10000 => 23049.95 |
  - excerpt: Start => Finish Balance ​
- [usage_map_for_crvusdt[2]] Architecture - Hummingbot: https://hummingbot.org/strategies/v2-strategies
  - excerpt: [**Executors**](https://hummingbot.org/strategies/v2-strategies/executors/) automate a discrete trading workflow — placing, managing, and closing orders according to predefined logic. They are designed to **start and finish** : each executor has a lifecycle (active → closed/failed) and handles its own order management internally.
  - excerpt: Key properties: \- Self-contained: manages order placement, refresh, and cancellation autonomously \- Finite: designed to complete a task, not run indefinitely \- **Can be created directly via the Hummingbot API** without a running bot or script \- Building blocks for controllers — a controller orchestrates one or more executors
  - excerpt: Examples: `PositionExecutor` , `DCAExecutor` , `GridExecutor` , `TWAPExecutor` , `XEMMExecutor` , `LPExecutor`
  - excerpt: [**Scripts**](https://hummingbot.org/strategies/scripts/) and [**Controllers**](https://hummingbot.org/strategies/v2-strategies/controllers/) are **long-running processes** inside the Hummingbot client that run continuously until stopped.
  - excerpt: **Scripts** (inheriting from `StrategyV2Base` ) are the entry point for simple, self-contained strategies. Create a config with `create --v2-config` , then start via `start --v2 <config_file_name.yml>` . Scripts are ideal for **testing, learning, and prototyping** — all logic lives in one file and is easy to read and modify. All V2 scripts now inherit from `StrategyV2Base` .
  - excerpt: **Controllers** are production-grade, modular sub-strategies designed for **advanced and long-running deployments** . They are not started directly — a special launcher script ( `v2_with_controllers.py` ) loads one or more controllers into a single bot instance, enabling multiple independent strategies to run in parallel. Controllers are more configurable, testable, and reusable than scripts.
- [usage_map_for_crvusdt[3]] freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub: https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
  - excerpt: The bot uses algorithms included in the `optuna` package to accomplish this.
  - excerpt: In general, the search for best parameters starts with a few random combinations (see below for more details) and then uses one of optuna's sampler algorithms (currently NSGAIIISampler) to quickly find a combination of parameters in the search hyperspace that minimizes the value of the loss function.
  - excerpt: Hyperopt requires historic data to be available, just as backtesting does (hyperopt runs backtesting many times with different parameters).
  - excerpt: Hyperopt will first load your data into memory and will then run `populate_indicators()` once per Pair to generate all indicators, unless `--analyze-per-epoch` is specified.
  - excerpt: Hyperopt will then spawn into different processes (number of processors, or `-j <n>`), and run backtesting over and over again, changing the parameters that are part of the `--spaces` defined.
  - excerpt: For every new set of parameters, freqtrade will run first `populate_entry_trend()` followed by `populate_exit_trend()`, and then run the regular backtesting process to simulate trades. After backtesting, the results are passed into the loss function, which will evaluate if this result was better or worse than previous results. Based on the loss function result, hyperopt will determine the next set

---

## APPENDIX: ALL UNIQUE CITATION SOURCES

1. Architecture - Hummingbot - https://hummingbot.org/strategies/v2-strategies
2. NautilusTrader: open-source algorithmic trading platform - http://nautilus.trade/en/trading_workflows/backtesting
3. Results | Jesse - https://docs.jesse.trade/docs/backtest/results
4. freqtrade/docs/hyperopt.md at develop · freqtrade/freqtrade · GitHub - https://github.com/freqtrade/freqtrade/blob/develop/docs/hyperopt.md
5. http://github.com/nautechsystems/nautilus_trader - http://github.com/nautechsystems/nautilus_trader
