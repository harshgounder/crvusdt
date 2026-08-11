# CRV Market Data Without Crossing Paywalls

## Executive Summary

- **Access Is Evidence, Not Entitlement**: Parallel can extract clean content from public JavaScript-heavy pages and PDFs, while OpenAI deep research can read public sources and authenticated connectors the user is already entitled to use [76][67]. Neither capability grants permission to defeat a login, CAPTCHA, paywall, Cloudflare challenge, or vendor API restriction. Use agents to discover and summarize lawfully available evidence, not to manufacture access rights.
- **Free Derivatives Data Comes First**: Binance publishes public futures streams for aggregate trades, mark prices, candles, and liquidation snapshots; its historical open-interest and trader-ratio products generally expose only the latest **30 days [M]** or **1 month [M]** [43][47][55]. Ingest these continuously before paying an aggregator.
- **Premium Value Is Mostly Normalization And Identity**: Raw transfers, books, and trades are available cheaply, but Nansen's wallet labels, CoinGlass's cross-exchange liquidation views, and Kaiko/Tardis/Amberdata's normalized multi-venue history remove substantial engineering and entity-resolution work [19][17][11][10]. Test whether that convenience adds out-of-sample alpha before buying it.
- **Research Runs Are An Evidence Pipeline, Not A Live Feed**: At approximately **$2.40 [E] per Ultra8x run** from the user's stated estimate, a run can economically collect dated public observations, citations, methodology, and disclosed samples. It is too slow and nondeterministic to drive a **1h [P]** execution loop. Official REST/WebSocket APIs should supply trading features; research runs should supply slower context and provenance.
- **The Free Stack Covers Most Core Signal Families**: Binance plus Binance Vision covers price, volume, trade flow, books, funding, open interest, account ratios, and liquidation events; Etherscan covers CRV transfers and contract activity; Curve and DefiLlama cover pools, gauges, TVL, and volume; Dune Free adds SQL joins. This is plausibly about **80% [E]** of the practical information value for a **$5-$40 [P]** mean-reversion position, although it is not **80% [E]** of premium vendors' convenience or historical cleanliness.
- **Retention Is The Hidden Failure Mode**: Binance OI, taker-flow, and long/short history can disappear after about **30 days [M]** [43][47]. A research agent cannot reconstruct missing tick history reliably from occasional charts. Start a compliant archival collector now and use premium history only for backfill or validation.
- **Small Notional Changes The Buy Decision**: CoinGlass API plans begin at **$29 [M]/month**, CryptoQuant paid plans begin at **$29 [M]/month**, Glassnode Advanced is **$49 [M]/month billed annually**, and Tardis plans are far more expensive [21][15][19][17]. At the stated trade size, subscriptions require unusually large and demonstrated improvement in risk-adjusted performance.
- **Credential Pools Are A Compliance Risk**: Nansen makes API credentials confidential, limits use to the subscription scope, prohibits rate-limit circumvention, and restricts raw-data redistribution [69]. CryptoQuant prohibits automated scraping and third-party use of access credentials [74]. Pooling keys to evade per-account limits is therefore not a legitimate research optimization.
- **The Correct Escalation Path Is License, Connector, Or Omission**: If the public page does not disclose the requested number, the agent should return `PAYWALLED_NOT_EXTRACTED`, use the user's own licensed API/connector, request a trial, buy the dataset, or omit the feature. OpenAI's authenticated connectors illustrate the lawful pattern: the user supplies an existing entitlement and the agent performs read-only analysis [67].

### Scope and notation

This is a technical and commercial risk framework, not legal advice. **[M]** means a number directly measured or quoted from a source; **[E]** means an estimate or inference; **[P]** means a run-time or strategy placeholder. Numbers inside citation markers and URLs are identifiers rather than reported measurements.

## Paywalled CRV/DeFi Landscape: Ten Products, Uneven Free Access

| Provider | CRV-relevant premium value | Current public cost evidence | Free or entry access | Important qualification |
|---|---|---|---|---|
| Glassnode | Entity-adjusted on-chain series plus standardized spot, futures, options, ETF, and macro data. CRV appears as a supported Ethereum token, but metric-by-metric CRV availability must still be queried before purchase [23]. | Advanced: **$49 [M]/month**, billed annually; Professional: configure; Vector starts at **$749 [M]/month** [21]. | No zero-cost plan appears on the captured pricing page. Advanced provides **300+ [M]** daily metrics, **4 years [M]** of history, and Light API access with **14 days [M]** of history and **50 [M]** daily calls/downloads [21]. | Full API access is for Professional; Advanced gets the limited Light API [3]. Do not treat a published Glassnode chart as a downloadable Glassnode time series. |
| Nansen | Wallet labels, Smart Money activity, wallet profiles, token holder distributions, and labeled token inflows/outflows. This is the hardest free capability to reproduce [10]. | The captured API page advertised pay-per-call access from **$0.01 [M]** and a premium rate of **$0.05 [M]** per call; re-read the live page before budgeting because usage packaging can change [10]. | Limited labels, prompts, watchlists, and portfolio tracking are advertised at the entry level; complete label and Smart Money entitlements sit higher [10]. | CRV-specific support should be tested with the contract address. API terms restrict scraping, credential sharing, rate-limit circumvention, caching, and raw redistribution [69]. |
| CoinGlass | Cross-exchange OI, funding, liquidations, liquidation heatmaps, top-trader ratios, options, and order-flow views [19]. | Hobbyist **$29 [M]/month**; Startup **$79 [M]/month**; Standard **$299 [M]/month**; Professional **$699 [M]/month**; Enterprise is quote-based [19]. | Public dashboard pages expose selected market observations. No free API entitlement was stated on the captured API-pricing text [77][19]. | Its strongest incremental value is aggregation and heatmap methodology, not exchange-originated CRV funding or OI that Binance already publishes. |
| CryptoQuant | Exchange inflow/outflow, reserves, transaction aggregates, alerts, and higher-resolution network/market analytics [64]. | Basic **$0 [M]**; Advanced **$29 [M]/month** annually; Professional **$99 [M]/month** annually; Premium **$799 [M]/month** annually [15]. | Basic gives up to **3 years [M]** at daily resolution and **1 [M]** alert; API history is only **7 days [M]** on Basic/Advanced [15]. | Confirm CRV asset coverage before paying. The terms prohibit automated page scraping and third-party access through the subscriber's credentials [74]. |
| Kaiko | Institutional normalized trades, Level 1/Level 2 order books, liquidity, reference rates, and cross-venue spot/derivatives history [78][4]. | Public self-service price not established; request a quote [78]. | Research articles and product documentation are public; no general free production feed was verified [78]. | High value for reproducible multi-venue microstructure, lower value if the strategy trades only Binance and can archive Binance directly. |
| Tardis.dev | Tick-by-tick trades, incremental L2, snapshots, quotes, derivative tickers, funding, OI, and liquidations in normalized CSV/replay formats [17]. | The page ordering suggests Academic **$650 [E]/month**, Solo **$1,200 [E]/month**, Professional **$2,200 [E]/month**, and Business **$6,000 [E]/month**; verify the mapping before purchase [17]. | Sample files are public, and the first day of each month is downloadable without an API key [17][18]. Free open-source real-time libraries are also advertised [17]. | Binance USDS-M history covers all instruments from **2019-11-17 [M]**, but CRVUSDT's own listing date bounds its usable history [18]. |
| Amberdata | Real-time and historical market, derivatives, blockchain, DeFi, wallet, and protocol data with normalized institutional delivery [11]. | Quote/order-page pricing; no stable public number was verified [79]. | Public research, docs, and demonstrations; no broad free production entitlement was verified [11]. | The captured product claims span **1,000+ [M]** centralized/decentralized exchanges, **13+ [M] years**, and **500K+ [M]** pairs, but pair-level CRV availability still requires a catalog query [11]. |
| Dune | SQL over decoded on-chain tables, community dashboards, scheduled/API query execution, private queries, and exports [20]. | Free: **$0 [M]/month** with **2,500 [M] credits/month**. Paid prices and credit economics should be read from the live pricing page rather than hardcoded [20][42]. | All on-chain data access and public queries are available on Free, subject to credits [20]. | Failed or timed-out execution can consume credits under stated billing rules [42]. Free Dune is often enough for CRV transfers, locks, gauges, and pool joins. |
| Token Terminal | Standardized protocol financial statements: fees, revenue, incentives, earnings, treasury, token metrics, and comparable protocol KPIs [80]. | Free is **$0 [M]**. Third-party trackers disagreed around **$325-$350 [E]/month** for paid access, so use the live official quote at procurement [81][16]. | The official page says all core data and full historical data are free; workflow integrations, customization, downloads, Sheets, API, MCP, and BigQuery require an upgrade [16]. | For a single protocol, DefiLlama and Curve can reproduce many raw fundamentals; premium value is standardized definitions and delivery. |
| Binance itself | Venue-native CRVUSDT market data, account ratios, funding, OI, trades, books, and liquidation events [43][47][55]. | Public market-data endpoints are **$0 [M]** beyond infrastructure costs [38]. | REST, WebSocket, and downloadable Vision archives [38]. | It is not a premium analytics vendor, but it is the primary source against which every paid derivative field should be validated. |

**Decision insight.** The premium hierarchy is not "expensive equals better." Nansen buys semantic identity; CoinGlass buys cross-venue aggregation; Kaiko/Tardis/Amberdata buy normalization and history; Glassnode/CryptoQuant buy curated on-chain methodology; Dune/Token Terminal buy workflow and standardization. For a **$5-$40 [P]** position, start with the venue-native and on-chain public stack, then license only the missing semantic layer.

### Case study: Tardis history versus a Binance-native collector

Tardis offers a clean backfill without the engineering burden of operating collectors continuously. Its Binance USDS-M archive begins on **2019-11-17 [M]**, includes trades, book updates, mark/funding data, and liquidations, and provides the first day of every month without an API key [18]. That free sample is ideal for measuring schema quality, missing-event behavior, and whether L2 features improve a **1h [P]** CRV model.

The alternative is to collect Binance WebSocket data prospectively. This is nearly free but cannot recreate history that was never stored, and the liquidation stream publishes only the latest order in each **1,000 ms [M]** window [18][55]. The practical decision is to validate with Tardis samples, start the Binance collector immediately, and buy only the historical window required for a controlled backtest.

## What Research Agents Can Legally Extract

| Evidence object | Can an agent use it? | Correct treatment | Boundary |
|---|---|---|---|
| Public API documentation | Yes | Extract endpoint names, parameters, limits, examples, and licensing caveats with citations [43][47]. | Documentation is not permission to call paid endpoints without a valid plan. |
| Public REST/WebSocket response | Yes, within documented rules | Record URL, request parameters, retrieval time, status, units, and raw-response hash [38]. | Respect rate limits, geographic restrictions, and retention rules. |
| Exchange bulk archive | Yes when officially published | Download from the official archive and retain the manifest/checksum [5]. | Do not rehost or resell unless the license permits it. |
| Free-tier response | Yes | Use the assigned key and stay inside the plan's quotas [48]. | Creating many accounts or pooling keys to evade one user's quota is not a free tier. |
| Public chart with visible labels | Usually, for the disclosed observations | Transcribe only visibly disclosed values, title, units, timestamp, methodology note, and page URL [77]. | A chart image is not authorization to reverse-engineer the hidden full series. |
| Public research article | Yes | Extract claims, figures, and quoted methods; attribute every row [82]. | Copyright permits neither wholesale republication nor removal of access controls. |
| Public blog or market note | Yes | Treat reported numbers as article observations, not as the vendor API's canonical history [82]. | Preserve qualifiers such as "approximately" and "estimated." |
| Public PDF | Yes when the URL is public | Parse tables and footnotes, retaining page-level citations. Parallel advertises PDF extraction [76]. | A publicly indexed abstract does not make a subscriber-only PDF public. |
| Academic paper or preprint | Yes under its access/license terms | Extract methods and reported statistics; link the lawful copy. | Do not fetch an illicit mirror when the publisher copy is restricted. |
| Public JavaScript-rendered dashboard | Often | Parallel can convert public JavaScript-heavy pages into clean content [76]. | JavaScript rendering is a technical convenience, not paywall circumvention. |
| Public embedded JSON | Usually | Use only if delivered to an ordinary unauthenticated visitor and terms permit automated collection. | Do not replay private API calls, signed URLs, session tokens, or hidden credentials. |
| Search snippet | Yes as a discovery lead | Use the snippet only for what it visibly states, then prefer the primary page [68]. | A snippet does not license copying a blocked article or imply the full context. |
| User-uploaded licensed export | Yes if the user's license permits analysis | Analyze the file privately; record license and redistribution restrictions [67]. | Do not publish raw rows if the license permits internal use only. |
| Authenticated connector | Yes with an existing entitlement | OpenAI deep research can read enabled sources such as FactSet or PitchBook using read actions [67]. | The connector inherits the user's subscription scope; it is not a bypass. |
| Logged-in Glassnode/Nansen page | Only if the user is authorized and the tool/vendor permits automation | Prefer the vendor API, MCP, export, or approved connector [21][10]. | Do not inject shared cookies into an unapproved crawler. |
| Paywall body not shown to the agent | No | Return `PAYWALLED_NOT_EXTRACTED`. | Do not defeat scripts, overlays, metering, tokens, or subscriber checks. |
| CAPTCHA or Cloudflare challenge | No bypass | Stop, switch to an official API/export, or request permission. | A browser that happens to pass a challenge does not create permission for bulk automation. |
| Leaked API key or session cookie | No | Quarantine and report it; never use it. | Unauthorized credential use is prohibited regardless of whether the key works. |
| Derived statistic from lawful inputs | Yes | Publish formula, input provenance, timestamp alignment, and error handling. | Check whether the input license restricts external derived products. |

**Decision insight.** Research services expand the set of public formats an agent can read. They do not convert restricted data into public data. The lawful value proposition is format conversion, source discovery, cross-checking, and citation, not access-control avoidance.

### Agent comparison: capability does not equal entitlement

| Service | Supported research path | Legitimate paid-data path | What it does not prove |
|---|---|---|---|
| Parallel | Live search, public URL extraction, JS-heavy pages, PDFs, deep research, and citations [83][76][82]. | Vendor-authorized public pages, user-provided documents, or a licensed API used outside the research run. | No cited Parallel source promises paywall, CAPTCHA, or login bypass. |
| ChatGPT deep research | Public web, user-specified sites, uploaded files, and read-only connected apps [67]. | An authenticated source the user already has access to, such as a supported industry connector [67]. | Connector availability does not grant a Glassnode, Nansen, or CoinGlass license. |
| Perplexity | Real-time internet search with sources and citations [68]. | Public vendor pages and any separately authorized integration. | The cited help material makes no paywall-bypass claim. |
| Direct vendor API | Deterministic JSON/CSV, explicit fields, and documented quotas [3][64]. | Buy the correct plan and use the assigned credential. | Payment does not necessarily grant redistribution rights. |

## Research-Run As A Citation-First Data Pipeline

A robust pattern separates **acquisition**, **interpretation**, and **execution**. The research run discovers sources, reads public or licensed material, and emits an auditable table. A deterministic collector verifies and stores API observations. The strategy process consumes versioned features, never prose copied directly from an agent response.

| Pipeline stage | Required action | Machine-checkable output | Failure rule |
|---|---|---|---|
| Source allowlist | Provide exact vendor, exchange, explorer, documentation, and research URLs. | `source_url`, `source_class`, `license_basis`. | Unknown domains become `REVIEW_REQUIRED`, not silent substitutes [67]. |
| Authorization declaration | State `public`, `free_api`, `licensed_api`, `user_upload`, or `connector`. | `access_basis`. | Missing basis becomes `NOT_AUTHORIZED`. |
| No-bypass guardrail | Tell the agent not to bypass logins, paywalls, CAPTCHAs, robots, signed URLs, or rate limits. | `access_result`. | Return `PAYWALLED_NOT_EXTRACTED` [69][74]. |
| Exact instrument | Require `CRVUSDT`, Binance USDS-M perpetual, contract address, chain, and venue. | Canonical instrument identifiers. | Do not substitute CRV spot, another exchange, or another chain. |
| Exact interval | Require **1h [P]** bins and UTC boundaries. | `window_start_utc`, `window_end_utc`. | Reject local-time or mixed-frequency rows. |
| Exact metric | Define funding, OI, taker ratio, liquidation notional, TVL, or flow mathematically. | `metric_name`, `formula`, `unit`. | Do not accept an unlabeled chart axis. |
| Retrieval timestamp | Capture when the page/API was observed. | `retrieved_at_utc`. | A live dashboard without a retrieval time is non-reproducible. |
| Visible-value rule | Extract only explicit page/API values. | `value`, `display_precision`. | No interpolation from pixels unless explicitly marked **[E]**. |
| Row-level citation | Require a citation beside every row. | `citation_id`, `source_url`. | Uncited rows are discarded [83][82]. |
| Numeric status | Tag every reported number **[M]**, **[E]**, or **[P]**. | `number_status`. | Untagged numbers fail schema validation. |
| Cross-check | Compare agent output with the official exchange/explorer API when possible. | `verification_source`, `difference`. | Differences outside `{TOLERANCE [P]}` are quarantined. |
| Raw preservation | Save lawful raw JSON/CSV or a permitted page excerpt plus hash. | `raw_hash`, `schema_version`. | Never preserve subscriber data beyond the licensed caching window [69]. |
| Freshness policy | Set a maximum age by feature class. | `max_age_seconds`. | Research-run context is not accepted as a live execution signal. |
| Error taxonomy | Distinguish missing, paywalled, blocked, unsupported asset, rate-limited, and parser failure. | Stable error enum. | Never convert missing data to **0 [M]**. |
| Promotion gate | Backtest a feature with costs and walk-forward validation. | Incremental Sharpe, turnover, drawdown, and stability. | A plausible narrative does not enter production. |

### Exact base prompt

```text
You are building an auditable market-data evidence table for CRVUSDT on Binance
USDS-M perpetuals.

AUTHORIZED SOURCES: {URL_LIST [P]}
ACCESS BASIS FOR EACH URL: {public|free_api|licensed_api|user_upload [P]}
WINDOW: {START_UTC [P]} to {END_UTC [P]}
INTERVAL: 1h [P]

Rules:
1. Do not bypass any login, paywall, CAPTCHA, robots restriction, signed URL,
   geographic block, rate limit, or technical access control.
2. Do not use shared credentials, leaked keys, pooled accounts, cached sessions,
   or data that the user is not licensed to access.
3. Extract only numbers explicitly visible in an authorized source. Do not infer
   hidden time-series points from a chart.
4. If a requested value is inaccessible, output PAYWALLED_NOT_EXTRACTED,
   BLOCKED_NOT_EXTRACTED, UNSUPPORTED_ASSET, or MISSING_SOURCE_VALUE.
5. Return one markdown table. Every row must contain metric, instrument, venue,
   chain if applicable, window_start_utc, window_end_utc, value, unit,
   number_status ([M], [E], or [P]), retrieval_time_utc, source_url, and an
   inline citation.
6. Preserve source qualifiers and report disagreements as separate rows.
7. Add a short methods note describing endpoint parameters, aggregation,
   timezone, missing-data handling, and known limitations.
```

### What the research run adds over a direct call

| Capability | Research-run advantage | Direct API advantage | Production decision |
|---|---|---|---|
| JavaScript rendering | Reads public dashboards that a simple HTTP client cannot render [76]. | Stable schema and lower parser risk. | Agent for discovery; API for recurring collection. |
| PDF extraction | Finds tables, footnotes, and methodology in research reports [76]. | Usually unavailable from market-data APIs. | Store slow-moving context only. |
| Multi-source synthesis | Compares vendor claims, methodology, and conflicting figures with citations [83]. | Exact numeric response from one provider. | Use synthesis to choose and validate data, not to place orders. |
| Article-embedded observations | Captures publicly disclosed snapshots and event explanations. | Cannot retrieve narrative unless separately exposed. | Use as event metadata, never as continuous history. |
| Cloudflare/JS page handling | May render a genuinely public page that defeats a basic client. | Official API avoids browser defenses. | A challenge or denial remains a stop signal, not an invitation to evade it. |
| Historical reconstruction | Can find scattered published snapshots. | Bulk archive provides complete ordered records. | Never call scattered snapshots a continuous dataset. |
| Citation trail | Produces human-reviewable provenance [82]. | Requires the engineer to add provenance. | Require both citation and raw API metadata. |

### Case study: the **30-day [M]** Binance retention trap

The official taker buy/sell endpoint and open-interest statistics endpoint retain only roughly the latest **30 days [M]** or **1 month [M]** [43][47]. Global and top-trader ratios have similar short windows in Binance documentation [58]. A monthly deep-research run may summarize what is still visible, but it cannot guarantee a complete sequence if a run fails or the page changes.

The solution is not more aggressive scraping. Run a small scheduled collector within the documented endpoint limits, write immutable hourly partitions, and have Parallel audit the archive against official documentation and public observations. This turns the agent into a quality-control and provenance layer rather than an unreliable replacement for collection.

## Free Alternatives For Premium Metrics

| Premium metric or convenience | Best lawful free substitute | What the free version preserves | Residual premium gap |
|---|---|---|---|
| Glassnode CRV transfers | Etherscan ERC-20 transfer/API logs [12]. | Exact on-chain events. | Entity adjustment, curated cohorts, and ready-made series. |
| Glassnode active addresses | Etherscan logs plus locally deduplicated senders/receivers [12]. | Transparent address count. | Sybil/entity clustering and methodology maintenance. |
| Glassnode exchange balances | Publicly labeled exchange addresses plus Etherscan balances/transfers. | Auditable address-level movements. | Complete label set and entity-adjusted reserves. |
| Glassnode futures metrics | Binance funding, mark price, OI, and trades [47][55]. | Venue-native observations. | Standardized cross-venue history. |
| Nansen wallet labels | Etherscan labels/contract names, public disclosures, and a versioned local label registry [12]. | Known contracts and explicitly attributed wallets. | Nansen's proprietary label graph and Smart Money classifications. |
| Nansen token flows | ERC-20 Transfer logs joined to the local label registry. | Exact transfer amount and counterparties. | Label completeness and decoded portfolio context. |
| Nansen holder distribution | Etherscan holder endpoints where entitled, or reconstruct balances from Transfer logs [12]. | Address-level holdings. | Fast snapshots, labels, PnL, and cross-chain identity. |
| CoinGlass funding | Binance funding/mark-price data [55]. | Exact Binance rate and next-funding time. | Cross-exchange weighted funding and arbitrage views. |
| CoinGlass open interest | Binance OI statistics [47]. | Binance contract and notional OI. | Cross-venue normalization and long history. |
| CoinGlass taker ratio | Binance taker buy/sell endpoint [43]. | Buy/sell volume and ratio at **1h [P]**. | Cross-venue aggregation. |
| CoinGlass long/short ratios | Binance global, top-account, and top-position ratios [58]. | Venue-native positioning proxies. | Unified history and comparison UI. |
| CoinGlass liquidation feed | Binance `forceOrder` WebSocket [55]. | Observed liquidation snapshots. | Heatmap model, cross-venue totals, and events omitted by exchange snapshot semantics. |
| CoinGlass heatmap | Locally aggregate liquidation events and combine with OI/book levels. | Transparent realized liquidation intensity. | Estimated liquidation clusters and proprietary visualization. |
| CryptoQuant exchange flows | Etherscan transfers to/from versioned exchange labels. | Raw on-chain flow. | Label breadth, internal-wallet filtering, and entity adjustment. |
| CryptoQuant exchange reserve | Sum balances of the approved exchange-address registry. | Reproducible lower-bound reserve. | Hidden wallets and provider methodology. |
| Kaiko normalized trades | Binance REST/WebSocket and Vision archives [55][38]. | Native trades at the traded venue. | Cross-venue normalization, corrections, and service levels. |
| Tardis tick history | Binance Vision archives plus prospective WebSocket capture [5][55]. | Raw venue history where published. | Normalized replay, long backfill, metadata, and support. |
| Amberdata derivatives | Binance endpoints plus DefiLlama/Curve/Etherscan on-chain data [57][56][55]. | Core venue and protocol fields. | One schema spanning venues, chains, derivatives, and DeFi. |
| Dune paid API/private queries | Dune Free public SQL with **2,500 [M] credits/month** [20]. | On-chain joins and public dashboards. | More compute, privacy, scheduling, exports, and workflow integration. |
| Token Terminal paid delivery | Token Terminal Free core/history plus DefiLlama protocol pages and Curve API [16][57][56]. | Core protocol fundamentals. | Standard definitions, exports, API/MCP/BigQuery, and support. |
| Paid Curve analytics | Curve's public API, contracts, gauge documentation, and Dune queries [14][56]. | Pool state, gauge mechanism, and on-chain events. | Clean historical joins, labels, and supported dashboards. |
| Paid emissions calendar | Curve gauge/controller contracts and published tokenomics [14][84]. | Verifiable emission and allocation state. | Ready-made forecasts and alerting. |

**Decision insight.** A free substitute is often economically equivalent but operationally unequal. The raw observation may be free while labels, corrections, point-in-time history, and legal redistribution rights remain premium. Evaluate the whole pipeline cost, not only the API invoice.

## CRVUSDT Dataset Blueprint: **66 [M]** Features

The list below is intentionally broader than a first production model. Each row separates the free acquisition path from the premium convenience. Derived features must be calculated from archived raw inputs with point-in-time joins; they are not additional scraped datasets.

### Price, trade, and order-book features

| Feature | Definition for the **1h [P]** model | Free source | Premium version |
|---|---|---|---|
| Open | First CRVUSDT futures trade price in the UTC hour. | Binance futures kline/WebSocket [55]. | Kaiko, Tardis, Amberdata normalized bars. |
| High | Maximum trade price in the hour. | Binance kline stream [55]. | Kaiko/Tardis/Amberdata. |
| Low | Minimum trade price in the hour. | Binance kline stream [55]. | Kaiko/Tardis/Amberdata. |
| Close | Last trade price in the hour. | Binance kline stream [55]. | Kaiko/Tardis/Amberdata. |
| Base volume | CRV contract/base volume during the hour. | Binance kline payload [55]. | Kaiko/Tardis/Amberdata. |
| Quote volume | USDT notional volume during the hour. | Binance kline payload [55]. | Kaiko/Tardis/Amberdata. |
| Trade count | Number of trades represented in the candle. | Binance kline payload [55]. | Kaiko/Tardis/Amberdata. |
| Taker-buy base volume | Aggressive buy volume in CRV units. | Binance kline payload [55]. | CoinGlass/Kaiko/Tardis. |
| Taker-buy quote volume | Aggressive buy volume in USDT. | Binance kline payload [55]. | CoinGlass/Kaiko/Tardis. |
| VWAP | Sum of price times quantity divided by quantity. | Compute from Binance aggregate trades [55]. | Kaiko/Tardis normalized trades. |
| Log return | Log of current close divided by prior close. | Compute from Binance close [55]. | Any normalized bar vendor. |
| Intrahour range | `(high-low)/open`. | Compute from Binance kline [55]. | Any normalized bar vendor. |
| Realized volatility | Sum of squared sub-hour returns; use `{SUBINTERVAL [P]}`. | Binance aggregate trades or lower-interval klines [55]. | Kaiko/Tardis tick data. |
| Volume z-score | Current volume versus trailing `{LOOKBACK [P]}` mean and deviation. | Compute from archived Binance volume [55]. | CoinGlass/Kaiko analytics. |
| Best bid | Last bid before the hourly cutoff. | Binance book/depth stream or REST depth. | Tardis/Kaiko L1. |
| Best ask | Last ask before the hourly cutoff. | Binance book/depth stream or REST depth. | Tardis/Kaiko L1. |
| Spread | `(ask-bid)/mid`. | Compute from Binance book. | Kaiko/Tardis/Amberdata. |
| Depth within band | Bid/ask quantity within `{BPS_BAND [P]}` of mid. | Binance depth stream. | Kaiko/Tardis L2. |
| Book imbalance | `(bid_depth-ask_depth)/(bid_depth+ask_depth)`. | Compute from Binance depth. | Kaiko/Tardis/Amberdata L2. |
| Aggregate trade imbalance | Buyer-initiated minus seller-initiated notional. | Binance `aggTrade`, including buyer-market-maker flag [55]. | Tardis/Kaiko tick trades. |
| Large-trade count | Trades above `{USD_THRESHOLD [P]}`. | Compute from Binance aggregate trades [55]. | Kaiko/Tardis. |
| Median trade size | Median USDT notional of aggregate trades. | Compute from Binance aggregate trades [55]. | Kaiko/Tardis. |
| Price-impact slope | Mid-price change per signed trade notional. | Binance trades plus depth. | Kaiko/Tardis L2 and trades. |

### Derivatives, positioning, and liquidation features

| Feature | Definition for the **1h [P]** model | Free source | Premium version |
|---|---|---|---|
| Mark price | Binance fair-value mark at the hourly cutoff. | Binance mark-price stream [55]. | CoinGlass/Kaiko/Amberdata. |
| Index price | Underlying index at the cutoff. | Binance mark-price stream [55]. | Kaiko/Amberdata. |
| Mark-index basis | `(mark-index)/index`. | Compute from Binance mark and index [55]. | CoinGlass/Kaiko. |
| Contract basis | `(futures-index)/index`, annualized only with an explicit convention. | Binance basis/price endpoints. | CoinGlass/Kaiko/Amberdata. |
| Funding rate | Most recently applicable CRVUSDT funding rate. | Binance mark/funding stream [55]. | CoinGlass, Glassnode, Kaiko. |
| Next funding time | Scheduled timestamp for the next rate. | Binance mark/funding stream [55]. | CoinGlass. |
| Funding change | Current funding minus prior funding. | Compute from archived Binance funding. | CoinGlass/Glassnode. |
| Funding z-score | Funding versus `{LOOKBACK [P]}` history. | Compute from archived Binance funding. | CoinGlass/Glassnode. |
| Open interest contracts | Sum of open CRVUSDT positions. | Binance OI statistics [47]. | CoinGlass/Kaiko/Amberdata. |
| Open interest value | USDT value of open interest. | Binance OI response [47]. | CoinGlass/Kaiko/Amberdata. |
| OI change | Percentage change over **1h [P]**. | Compute from Binance OI [47]. | CoinGlass. |
| OI-price quadrant | Classify price up/down against OI up/down. | Binance close plus OI [47][55]. | CoinGlass analytics. |
| Taker buy/sell ratio | `buyVol/sellVol` at **1h [P]**. | Binance endpoint, latest **30 days [M]** [43]. | CoinGlass. |
| Taker buy volume | Aggressive buy volume. | Binance taker endpoint [43]. | CoinGlass/Kaiko. |
| Taker sell volume | Aggressive sell volume. | Binance taker endpoint [43]. | CoinGlass/Kaiko. |
| Global account long/short ratio | Long-account share divided by short-account share. | Binance global ratio [58]. | CoinGlass. |
| Top-account long/short ratio | Ratio among designated top accounts. | Binance top-account ratio [58]. | CoinGlass. |
| Top-position long/short ratio | Long versus short position share among top traders. | Binance top-position ratio [58]. | CoinGlass. |
| Liquidation side | Buy or sell direction of each observed forced order. | Binance `forceOrder` stream [55]. | CoinGlass/Tardis. |
| Liquidation quantity | Original and filled quantity in the event. | Binance `forceOrder` payload [55]. | CoinGlass/Tardis. |
| Liquidation notional | Event price times filled quantity. | Compute from Binance `forceOrder` [55]. | CoinGlass/Amberdata. |
| Hourly liquidation intensity | Sum of observed liquidation notional per hour. | Archive `forceOrder` events [55]. | CoinGlass heatmap/history. |
| Liquidation imbalance | Long-liquidation notional minus short-liquidation notional. | Compute from event side/notional [55]. | CoinGlass. |
| Liquidation/OI ratio | Hourly liquidation notional divided by OI value. | Binance liquidation stream plus OI [47][55]. | CoinGlass. |
| Cross-exchange funding dispersion | Maximum minus minimum funding across venues. | Public exchange APIs individually. | CoinGlass/Kaiko/Amberdata normalized cross-venue feed. |
| Cross-exchange OI share | Binance OI divided by tracked-venue total. | Public exchange APIs individually. | CoinGlass/Kaiko. |

### On-chain, wallet, protocol, and governance features

| Feature | Definition for the **1h [P]** or slower context layer | Free source | Premium version |
|---|---|---|---|
| CRV transfer count | Count of ERC-20 Transfer events. | Etherscan/API logs [12]. | Glassnode/Amberdata. |
| CRV transfer volume | Sum of transferred CRV after decimal normalization. | Etherscan Transfer logs [12]. | Glassnode/Amberdata. |
| Unique senders | Deduplicated sender addresses in `{WINDOW [P]}`. | Etherscan Transfer logs. | Glassnode entity-adjusted activity. |
| Unique receivers | Deduplicated receiver addresses in `{WINDOW [P]}`. | Etherscan Transfer logs. | Glassnode entity-adjusted activity. |
| Exchange inflow | CRV sent to the versioned exchange-address registry. | Etherscan logs plus local labels. | CryptoQuant/Nansen/Glassnode. |
| Exchange outflow | CRV sent from the exchange-address registry. | Etherscan logs plus local labels. | CryptoQuant/Nansen/Glassnode. |
| Exchange netflow | Inflow minus outflow. | Compute from Etherscan events. | CryptoQuant/Nansen. |
| Exchange reserve lower bound | Sum of CRV balances for known exchange addresses. | Etherscan balances plus local labels. | CryptoQuant/Glassnode. |
| Whale transfer count | Transfers above `{CRV_OR_USD_THRESHOLD [P]}`. | Etherscan logs plus a price join. | Nansen/Glassnode. |
| Whale netflow | Net CRV flow for a reviewed whale-address set. | Etherscan plus local labels. | Nansen Token God Mode. |
| Top-holder concentration | Share held by top `{N_HOLDERS [P]}` addresses. | Etherscan holder data or reconstructed balances. | Nansen/Glassnode. |
| Holder count | Addresses with positive reconstructed balance. | Etherscan logs. | Nansen/Glassnode. |
| Smart Money netflow | Net CRV flow for Nansen's Smart Money cohort. | No equivalent label set; use only explicitly disclosed public labels. | Nansen Smart Money/flows [10]. |
| Wallet realized PnL | Realized PnL for labeled CRV wallets. | Local reconstruction from lawful trades/transfers, marked **[E]**. | Nansen wallet profiler. |
| CRV supply | Contract/API reported total supply. | Etherscan token/supply endpoints [12]. | Glassnode/Token Terminal. |
| Curve TVL | Protocol or chain-specific value locked. | DefiLlama API/Curve data [57][56]. | Token Terminal/Amberdata. |
| Curve DEX volume | Swap volume by protocol, chain, pool, or day. | DefiLlama volume API, Curve data, or Dune Free [57][56]. | Token Terminal/Amberdata. |
| Curve fees | Fees generated over `{WINDOW [P]}`. | DefiLlama fees/revenue data or on-chain calculation. | Token Terminal. |
| Curve protocol revenue | Defined revenue under an explicit methodology. | DefiLlama plus governance/contract verification. | Token Terminal standardized statement [80]. |
| Pool virtual price | Pool contract/API virtual price. | Curve API response [56]. | Amberdata. |
| Pool balances | Coin balances and imbalance by Curve pool. | Curve API/contracts [56]. | Amberdata/Dune paid delivery. |
| Pool utilization context | Volume divided by TVL. | Compute from DefiLlama/Curve series. | Token Terminal. |
| Gauge weight | Relative CRV emission weight for a gauge. | Curve gauge/controller data. Weekly emissions follow gauge weights [14]. | Dune/Token Terminal dashboards. |
| Gauge-weight change | Current weight minus prior weekly weight. | Curve contracts/Dune Free. | Dune paid scheduling. |
| CRV emissions | CRV allocated to gauges over `{WINDOW [P]}`. | Curve contracts and tokenomics [14][84]. | Token Terminal/Dune paid. |
| Emission concentration | Share of emissions going to top `{N_GAUGES [P]}`. | Compute from Curve gauge weights. | Dune/Token Terminal. |
| veCRV locked supply | CRV locked into voting escrow. | Curve contracts/Dune Free. | Token Terminal/Nansen. |
| veCRV lock inflow | New or extended locks during `{WINDOW [P]}`. | Curve event logs/Etherscan/Dune Free. | Nansen/Dune paid. |
| Governance vote activity | Vote count, weight, and voter concentration. | Curve governance contracts/Dune Free. | Nansen/Dune paid. |
| Gauge vote timing | Days or blocks to the next effective gauge allocation. | Curve gauge documentation/contracts [14]. | Dune scheduled analytics. |
| Token unlock context | Scheduled supply changes and actual transfers. | Curve tokenomics/contracts [84]. | DefiLlama Unlocks/Token Terminal. |
| Gas cost | Ethereum gas price and estimated CRV transfer/swap cost. | Etherscan gas/API data [12]. | Amberdata. |

### Cross-market controls

| Feature | Purpose | Free source | Premium version |
|---|---|---|---|
| BTC return | Control for broad crypto beta. | Binance public market data [38]. | Kaiko/Amberdata. |
| ETH return | Control for Ethereum/DeFi beta. | Binance public market data [38]. | Kaiko/Amberdata. |
| DeFi basket return | Distinguish CRV-specific reversion from sector movement. | Public exchange APIs and an explicit basket. | Kaiko/Glassnode. |
| Market-wide funding | Detect crowded leverage regimes. | Public exchange APIs. | CoinGlass weighted funding. |
| Market-wide liquidation intensity | Detect forced-deleveraging regimes. | Public exchange streams. | CoinGlass liquidation aggregation. |
| Stablecoin deviation | Control for USDT or Curve-pool stress. | Binance/Curve public data [56][38]. | Kaiko/Amberdata. |
| Data-quality flag | Missing bars, stale OI, sequence gap, or partial liquidation snapshot. | Collector diagnostics. | Managed vendors' corrections and service levels [17]. |
| Venue-status flag | Maintenance, delisting, symbol migration, or API anomaly. | Binance status/docs. | Kaiko/Amberdata reference data. |

**Decision insight.** Start production research with a compact subset: returns, volume z-score, funding z-score, OI change, taker ratio, top-position ratio, liquidation/OI, book imbalance, Curve TVL change, and labeled exchange netflow. The remaining rows are candidates, not permission to data-mine until something backtests well.

## LEGAL And ToS Boundary: Green, Gray, Red

The following is a conservative operating policy. Laws and contracts vary by jurisdiction and use case; counsel should review any commercial redistribution or systematic collection from non-API pages.

| Zone | Practice | Status and action |
|---|---|---|
| Green | Call a documented public Binance market-data endpoint within published limits. | Generally the preferred path; public market-data URLs require no authentication [38]. |
| Green | Use Binance Vision files published for download. | Preserve manifests and follow any attached license/terms [5]. |
| Green | Use your own Etherscan key within its plan. | Follow the live quota; the captured pricing page lists Free at **$0 [M]** with a **3 calls/second [M]** limit [48]. |
| Green | Run Dune Free public queries within the assigned **2,500 [M] monthly credits**. | Use API keys only as documented and attribute public outputs [20][32]. |
| Green | Call DefiLlama's official public APIs subject to its terms. | Official APIs are part of the defined service; review the current terms for commercial use [73]. |
| Green | Read Curve public API and contract state. | Preserve chain, block, contract, and methodology [56]. |
| Green | Analyze a user-uploaded export the user is licensed to analyze. | Keep it private if the license is internal-use only [67]. |
| Green | Use a vendor's approved API, MCP, CLI, export, or connector. | This is the correct authenticated automation path [21][10]. |
| Gray | Periodically transcribe a visibly published dashboard number. | Review site terms and robots policy; keep frequency low, attribute it, and do not reconstruct a hidden series. |
| Gray | Cache licensed API responses. | Allowed only for the contractual retention period; Nansen expressly restricts permanent or overlong cached copies [69]. |
| Gray | Publish a derived signal trained on licensed data. | Obtain advice on whether the signal reveals or substitutes for the raw dataset; Nansen allows analysis but restricts disclosure of raw or substantially unmodified data [69]. |
| Gray | Use public address labels assembled from multiple sources. | Track provenance, corrections, privacy concerns, and false-positive risk. Do not present inferred identity as fact. |
| Gray | Rely on `robots.txt` alone. | It is a machine-readable preference, not the complete legal analysis; contracts, access controls, copyright, privacy, and database rights remain relevant. |
| Red | Circumvent a paywall, password, CAPTCHA, signed URL, or technical access control. | Do not do it. US copyright law states that no person shall circumvent a technological measure controlling access to a protected work [85]. |
| Red | Reuse another subscriber's login, cookie, token, or API key. | Do not do it. CryptoQuant bars third-party access through credentials; Binance advises never sharing API keys [71][74]. |
| Red | Pool keys or accounts to evade rate limits or plan quotas. | Do not do it. Nansen prohibits circumvention of rate-limiting mechanisms [69]. |
| Red | Use an automated scraper where the vendor terms forbid it. | CryptoQuant expressly prohibits scrapers, bots, spiders, data mining, and automated tools against its service [74]. Nansen similarly prohibits automated extraction except as authorized [69]. |
| Red | Replay private browser XHR calls or signed asset URLs outside the licensed application. | Do not treat discoverability in developer tools as authorization. Use the documented API/export. |
| Red | Reconstruct and redistribute a premium vendor's complete dataset from article snippets or chart points. | This is a substitute database, not ordinary research. Nansen restricts raw, bulk, and aggregated redistribution without consent [69]. |
| Red | Defeat geographic, sanctions, or product-eligibility controls. | Stop and obtain a compliant product path. |
| Red | Use leaked datasets or credentials. | Quarantine them; do not access, validate, or redistribute them. |

The Ninth Circuit's public-website analysis in *hiQ v. LinkedIn* is not a universal scraping license. The opinion was filed on **April 18, 2022 [M]** and arose in a specific CFAA/public-profile context [13]. It does not erase contract, copyright, anti-circumvention, trespass, privacy, or state-law exposure. The practical rule is simpler: prefer official APIs; honor explicit terms and technical denials; never use an agent to defeat a control.

### Case study: why Nansen's API is safer than scraping Nansen

Nansen's API terms grant a limited, non-transferable, internal-business-use license and make the customer responsible for credential confidentiality [69]. The same terms prohibit unapproved automated extraction, rate-limit circumvention, excessive caching, and raw redistribution [69]. That provides a clear contractual path: pay per call or subscribe, request CRV by contract address, and retain only what the plan allows.

Scraping the logged-in dashboard with pooled cookies in order to avoid API charges would invert that path. It introduces authorization, security, reproducibility, and redistribution risk while producing a more fragile dataset. A research run should instead read Nansen's public methodology and research, call an authorized Nansen API when licensed, or mark the label field unavailable.

## Verdict: Top **10 [M]** Premium Targets And Exact Safe Prompts

Apply this prefix to every prompt: `Use only public pages or data available through credentials explicitly authorized for this run. Do not bypass any paywall, login, CAPTCHA, robots restriction, signed URL, or rate limit. If the requested observation is not explicitly accessible, return PAYWALLED_NOT_EXTRACTED.`

| Rank | Premium target and why it matters | Free substitute | Exact source-specific prompt template |
|---|---|---|---|
| **1 [M]** | Nansen labeled CRV Smart Money and exchange flows. Labels may add information unavailable in raw transfers [10]. | Etherscan transfers plus a versioned public-label registry. | `For CRV contract {CRV_CONTRACT [P]} on Ethereum and {WINDOW [P]}, use only Nansen public research or my authorized Nansen API. Return hourly label_category, inflow_crv, outflow_crv, netflow_crv, wallet_count, source_url, and citation. Do not expose raw Nansen bulk data. If CRV or the endpoint is not entitled, return PAYWALLED_NOT_EXTRACTED.` |
| **2 [M]** | CoinGlass cross-exchange CRV liquidation history and heatmaps. It can reveal deleveraging beyond Binance [19]. | Archive Binance `forceOrder` and other exchanges' public streams. | `From {COINGLASS_PUBLIC_OR_LICENSED_URL [P]}, extract only explicitly accessible CRV liquidation totals for {WINDOW [P]} by venue and side. Include interval, unit, methodology text, retrieval time, URL, and a citation per row. Never infer hidden heatmap cells. Otherwise return PAYWALLED_NOT_EXTRACTED.` |
| **3 [M]** | CoinGlass aggregated CRV OI and weighted funding. Useful for crowded-position regimes [19]. | Binance OI/funding plus public APIs from other venues. | `Collect publicly visible or licensed CRV open interest and weighted funding for {WINDOW [P]}. Return one row per venue plus any explicitly published aggregate, preserving the provider's weighting methodology. Cross-check Binance against its official endpoint and report differences.` |
| **4 [M]** | Tardis CRVUSDT tick trades and incremental L2 history. Best single-venue backfill candidate [17]. | Binance Vision plus prospective WebSocket capture. | `Use only Tardis sample files or my licensed Tardis export for binance-futures CRVUSDT over {WINDOW [P]}. Report file names, coverage, message types, first/last timestamps, row counts, sequence gaps, and schema. Do not request or reconstruct dates outside the authorized sample/license.` |
| **5 [M]** | Kaiko normalized CRV spot/perpetual trades and books across venues. Best for cross-venue microstructure [78][4]. | Exchange-native archives and a local normalization schema. | `Using only public Kaiko research/sample material or my licensed Kaiko feed, list explicit CRV venue, instrument, trade, L1, and L2 coverage for {WINDOW [P]}. Return actual observations only when licensed; otherwise return coverage metadata and PAYWALLED_NOT_EXTRACTED for values.` |
| **6 [M]** | Amberdata unified CRV market, derivatives, blockchain, and DeFi history [11]. | Binance plus Etherscan, Curve, and DefiLlama. | `Using {AMBERDATA_PUBLIC_OR_LICENSED_SOURCE [P]}, extract CRV coverage metadata and authorized values for funding, OI, trades, liquidations, wallet flows, and Curve metrics in {WINDOW [P]}. Separate provider-wide capability from verified CRV coverage and cite every row.` |
| **7 [M]** | CryptoQuant CRV exchange flows/reserves, if CRV is supported. Curated exchange entities are the main value [64]. | Etherscan transfers against reviewed exchange labels. | `First verify whether CryptoQuant explicitly supports CRV and this metric. If supported and authorized, return exchange, inflow, outflow, netflow, reserve, interval, unit, endpoint/page, retrieval time, and citations for {WINDOW [P]}. Do not scrape the logged-in site; otherwise return UNSUPPORTED_ASSET or PAYWALLED_NOT_EXTRACTED.` |
| **8 [M]** | Glassnode CRV entity-adjusted transfer, holder, and exchange metrics, where available. CRV is listed as an Ethereum token, but individual metrics need verification [23]. | Etherscan logs and transparent address-level formulas. | `Query the public Glassnode catalog or my authorized Glassnode API for asset CRV. Return metric_path, CRV_supported, resolution, history, plan_required, unit, and latest explicitly accessible value. Do not assume that general Ethereum metrics exist for CRV; return UNSUPPORTED_METRIC where absent.` |
| **9 [M]** | Dune scheduled/private CRV analytics and API delivery. Valuable after a public query has proved useful [20][42]. | Dune Free public queries with **2,500 [M] credits/month**. | `Run only query {DUNE_QUERY_ID [P]} under my authorized Dune plan for {WINDOW [P]}. Return query ID, parameters, execution ID, credit status, row count, schema, results URL, and citations. Do not scrape another user's private query or bypass query permissions.` |
| **10 [M]** | Token Terminal standardized Curve financials and workflow integrations [80][16]. | Token Terminal Free, DefiLlama, Curve API, and a local methodology. | `From Token Terminal's public core data or my authorized export/API, return Curve fees, revenue, incentives, TVL, and volume for {WINDOW [P]}, including exact metric definitions, units, frequency, source URL, and citations. If download/API access is not entitled, use only visible free values and mark the rest PAYWALLED_NOT_EXTRACTED.` |

### Purchase order for this strategy

1. Build the free Binance collector and archive first. Its OI/taker/ratio retention is short [43][47].
2. Build Etherscan plus Curve/DefiLlama slower-context features next [57][56].
3. Use Tardis's free monthly samples to test whether tick/L2 features improve **1h [P]** performance before purchasing history [18].
4. Trial Nansen labels because they represent the least reproducible free capability [10].
5. Trial CoinGlass only if cross-exchange leverage and liquidations improve the model over Binance-native fields [19].
6. Consider Kaiko or Amberdata only if the strategy expands to multiple venues or needs institution-grade normalization [11][4].
7. Use Dune/Token Terminal paid workflow features only after a free query or core metric becomes operationally important [16][20].

## Synthesis: Coverage, Latency, Reproducibility, And Cost

| Strategy | Mechanism | Scope | Main trade-off | Evidence base | Best time horizon |
|---|---|---|---|---|---|
| Parallel/Perplexity public research | Finds and synthesizes public pages, PDFs, charts, and articles with citations [83][76][68]. | Broad but observation-level. | High breadth, low schema/latency guarantees. | Public disclosures. | Event, daily, weekly. |
| Authenticated deep-research connector | Reads data the user is already entitled to access [67]. | Connector and license dependent. | Convenient analysis but no new rights or redistribution permission. | Licensed source. | Daily to strategic. |
| Official exchange API | Direct venue-native REST/WebSocket collection [43][55]. | One venue and its methodology. | Lowest latency, but short retention and engineering burden. | Primary market source. | Tick to hourly. |
| Free on-chain stack | Etherscan, Curve, DefiLlama, and Dune public queries [12][20][57][56]. | Transparent raw/protocol state. | Labels and standardized history require work. | Chain/explorer/protocol data. | Hourly to weekly. |
| Premium semantic analytics | Nansen, Glassnode, CryptoQuant, CoinGlass, Token Terminal. | Curated labels, entities, aggregates, and definitions. | Subscription cost and methodology dependence. | Vendor-curated. | Hourly to monthly. |
| Premium normalized history | Kaiko, Tardis, Amberdata. | Multi-venue trades, books, derivatives, and long history [17][11][4]. | Highest cost, but strongest reproducibility and support. | Captured/normalized venue feeds. | Tick backtests to execution research. |

The central tension is that the data easiest for an agent to read is rarely the data safest to trade directly. A rendered chart is human-legible but weakly structured; an exchange API is machine-legible but narrow; a premium vendor is normalized but contract-bound. The robust architecture combines all three without pretending that one substitutes perfectly for another.

For CRVUSDT mean reversion, latency and venue specificity make Binance the primary source. Protocol and wallet context should be slower regime variables, not triggers derived from a research report. Premium products become rational only when they solve a measured failure: missing history, incomplete entity labels, cross-venue blind spots, or normalization errors. That sequencing protects both compliance and economics.

## References

1. *Website Terms - Cloudflare*. http://cloudflare.com/website-terms
2. *Market Data - Futures (USDⓈ-M) REST API | Binance Developer Docs*. http://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data
3. *API Setup*. https://docs.glassnode.com/basic-api/api
4. *Level 1 and Level 2 Market Data: A Comprehensive Overview - Kaiko*. https://www.kaiko.com/products/l1-l2-data
5. *Binance Data Collection*. https://data.binance.vision/?prefix=data%2Ffutures%2F
6. *Curve Knowledge Hub*. https://docs.curve.finance/
7. *Overview*. http://docs.parallel.ai/getting-started/overview
8. *Kaiko Acquires Amberdata in Landmark Digital Asset Data Consolidation*. http://blog.amberdata.io/kaiko-acquires-amberdata-in-landmark-digital-asset-data-consolidation
9. *A new line of advanced processors: Ultra2x, Ultra4x, and Ultra8x  | Parallel*. https://parallel.ai/blog/new-advanced-processors
10. *title: Nansen API description: Nansen API is a way to get programmatic access to comprehensive onchain data including Profiler wallet analysis, Token God Mode analytics, and Smart Money insights. published: "Jul 30, 2026, 11:04 AM UTC"*. http://nansen.ai/api
11. *Best Crypto Market & Blockchain API | Amberdata*. https://www.amberdata.io/
12. [
	Ethereum API - Etherscan API
](http://etherscan.io/api)
13. *cdn.ca9.uscourts.gov*. http://cdn.ca9.uscourts.gov/datastore/opinions/2022/04/18/17-16783.pdf
14. *Gauge Weights | Curve Knowledge Hub*. https://docs.curve.finance/user/dao/gauge-weights
15. *Pricing | CryptoQuant*. https://cryptoquant.com/pricing
16. *Token Terminal | Fundamentals for crypto*. https://tokenterminal.com/pricing
17. *The most granular data for cryptocurrency markets — Tardis.dev*. https://tardis.dev/
18. *Binance USDS-M Futures*. https://docs.tardis.dev/historical-data-details/binance-futures
19. *Crypto Data API: Futures, Spot & Options | L2 & L3 Order Book | CoinGlass*. https://www.coinglass.com/pricing
20. *Pricing | Dune*. https://dune.com/pricing
21. *Pricing - Glassnode Studio*. https://studio.glassnode.com/pricing
22. *ANALISIS ONCHAIN PV | CryptoQuant*. https://cryptoquant.com/community/dashboard/6802b9bb9463dd34ce2ea7d0
23. *Supported Assets*. http://docs.glassnode.com/introduction/supported-assets
24. *Selexted Onchain School | CryptoQuant*. https://cryptoquant.com/community/dashboard/636a4de48527be6e890d0c3c
25. *Curve.finance*. https://www.curve.finance/dex/ethereum/pools
26. *Crypto Bridge Protocols - TVL, Volume, & Fees*. http://defillama.com/protocols/bridge
27. *Spark Fi: Why This DeFi Liquidity Layer Is Becoming a Core Infrastructure for Onchain Finance | C...*. https://cryptoquant.com/community/dashboard/6a136cc6f2609c4353777af3
28. *Spark TVL, Fees & Revenue*. https://defillama.com/protocol/spark?events=false&fees=true&tvl=false
29. *Data API Overview*. http://docs.dune.com/api-reference/api-overview
30. *Overview*. http://docs.dune.com/api-reference/overview/introduction
31. *Spark TVL, Fees & Revenue*. https://defillama.com/protocol/spark
32. *Execute Query*. https://docs.dune.com/api-reference/executions/endpoint/execute-query
33. *Temple DAO TVL & Volume*. https://defillama.com/protocol/temple-dao
34. *Introduction - Etherscan*. http://docs.etherscan.io/introduction
35. *Index Price Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/coin-margined-futures/market-data/rest-api/Index-Price-Kline-Candlestick-Data
36. *The Digital Millennium Copyright Act | U.S. Copyright Office*. http://copyright.gov/dmca
37. *Definition: circumvent a technological measure from 17 USC § 1201(a)(3) | LII / Legal Information Institute*. https://www.law.cornell.edu/definitions/uscode.php?def_id=17-USC-1838631189-2041315756
38. *Market Data Only | Binance Open Platform*. http://developers.binance.com/docs/binance-spot-api-docs/faqs/market_data_only
39. *Token God Mode 101 - Nansen*. https://academy.nansen.ai/articles/3874203-token-god-mode-101
40. *Digital Asset Market Data | On-Chain, Spot & Derivatives – Glassnode*. http://glassnode.com/products/data
41. *Rulemaking Proceedings Under Section 1201 of Title 17 | U.S. Copyright Office*. https://www.copyright.gov/1201
42. *Billing*. https://docs.dune.com/api-reference/overview/billing
43. *Taker Buysell Volume | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/market-data/rest-api/Taker-BuySell-Volume
44. *Authoritative Guide to Cryptocurrency Data APIs | CoinGlass*. http://coinglass.com/learn/crypto-data-api-en
45. *Market Data endpoints | Binance Open Platform*. http://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints
46. *What Is an API Key and How to Use It Securely? | Binance Academy on Binance Square*. https://www.binance.com/en/square/post/151145
47. *Open Interest Statistics | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics
48. [
	Etherscan APIs - Ethereum (ETH) API Provider
](https://etherscan.io/api/pricing)
49. *Taker Buysell Volume | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Taker-BuySell-Volume
50. [
	Etherscan API's Terms and Policies
](http://etherscan.io/apiterms)
51. *CoinGlass | Crypto Market Data: Derivatives, Options, Spot, Order Flow, Liquidity & Order Depth, Liquidation Heatmaps*. https://www.coinglass.com/
52. [
	Etherscan Terms and Policies
](https://etherscan.io/terms)
53. *Terms of Service | Dune*. http://dune.com/terms
54. *WebSocket Streams | Binance Open Platform*. http://developers.binance.com/docs/binance-spot-api-docs/web-socket-streams
55. *Market - Futures (USDⓈ-M) WebSocket Market Streams | Binance Developer Docs*. http://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/All-Market-Liquidation-Order-Streams
56. *api.curve.finance*. http://api.curve.finance/api/getPools/arbitrum/main
57. *API Docs - DefiLlama*. http://api-docs.defillama.com/
58. *Market Data - Futures (COIN-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/coin-margined-futures/market-data/rest-api/Mark-Price-Kline-Candlestick-Data
59. *17 U.S. Code § 1201 - Circumvention of copyright protection systems | U.S. Code | US Law | LII / Legal Information Institute*. https://www.law.cornell.edu/uscode/text/17/1201
60. *curve-api API | Curve Knowledge Hub*. https://docs.curve.finance/developer/integration/api/curve-api
61. *Amberdata Docs*. http://docs.amberdata.io/
62. *What Are API Keys and Security Types?*. https://www.binance.com/en/academy/articles/what-are-api-keys-and-security-types
63. *Home | Perplexity Help Center*. https://www.perplexity.ai/help-center/en
64. *API Docs | CryptoQuant*. https://cryptoquant.com/docs
65. *Building and Testing Trading Robots and Backtesting Strategies | KillaBiT on Binance Square*. https://www.binance.com/en/square/post/23660208682434
66. *2026 AI 'Lobster Farming' Ultimate Guide: A Complete Strategy from Zero Deployment to Monthly Income of 140,000 | 红豆加冰 on Binance Square*. https://www.binance.com/en/square/post/299932054519809
67. *Deep research in ChatGPT | OpenAI Help Center*. https://help.openai.com/en/articles/10500283
68. *Perplexity - Help Center*. https://www.perplexity.ai/hub/helpcenter
69. *Nansen*. https://nansen.ai/legal/api
70. *Terms of Service | Amberdata*. https://www.amberdata.io/terms
71. *What is an API key and how to use it safely? | Binance Academy on Binance Square*. https://www.binance.com/en/square/post/584029
72. *Deep research in ChatGPT | OpenAI Help Center*. http://help.openai.com/en/articles/10500283-deep-research-in-chatgpt
73. *Terms of Use - DefiLlama*. http://defillama.com/terms
74. *Terms of Service | CryptoQuant*. https://cryptoquant.com/terms-of-service
75. *Data Redistribution Guidelines*. https://docs.nansen.ai/guides/redistribution-guide
76. *http://docs.parallel.ai/integrations/agent-skills.md*. http://docs.parallel.ai/integrations/agent-skills.md
77. *Bitcoin Futures Market Data, Liquidations, Open Interest, Long/Short Ratio, Funding Rate | CoinGlass*. https://www.coinglass.com/currencies/BTC/futures
78. *Products - Kaiko*. https://www.kaiko.com/products
79. *Pricing | Amberdata*. http://amberdata.io/pricing
80. *Token Terminal | Fundamentals for crypto*. https://tokenterminal.com/
81. *Token Terminal API Pricing 2026: Free-$350/month | CostBench*. https://costbench.com/software/blockchain-data-api/token-terminal-api
82. *http://parallel.ai/blog/chat-api*. http://parallel.ai/blog/chat-api
83. *http://docs.parallel.ai/responses-api/responses-quickstart*. http://docs.parallel.ai/responses-api/responses-quickstart
84. *CRV | Curve Knowledge Hub*. http://docs.curve.finance/user/curve-tokens/crv
85. *17 USC 1201: Circumvention of copyright protection systems*. https://uscode.house.gov/view.xhtml?req=%28title%3A17%20section%3A1201%20edition%3Aprelim%29
