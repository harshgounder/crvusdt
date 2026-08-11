# CRV-DATA-MAP.md — every data source for CRVUSDT, with our coverage status

> Last audit: 2026-08-11. Status legend:
>   ✅ HAVE      — data on disk now
>   🟡 PARTIAL   — have a piece (snapshot only, or only Binance)
>   ⬜ CAN-GET   — free/cheap, not pulled yet
>   🔒 PAID      — requires subscription

## 1. CANDLES / KLINES

| Source | How | Status |
|---|---|---|
| Binance futures klines 1m/5m/15m/1h × 400d | REST fapi/v1/klines | ✅ HAVE (data/crv/klines-*.csv.gz) |
| Binance futures 5m × 90d | sweep | ✅ HAVE (data/90d/CRVUSDT.csv.gz) |
| Binance spot klines (since 2020-08-13 listing) | data.binance.vision bulk zips | ⬜ CAN-GET |
| Bybit klines | public.bybit.com + CCXT | ⬜ CAN-GET |
| OKX / KuCoin / Gate / MEXC / HTX / CoinEx klines | CCXT loop | ⬜ CAN-GET |
| Kraken Futures CRV/USD perp | CCXT krakenfutures | ⬜ CAN-GET |
| Phemex CRV/USDT perp | CCXT phemex | ⬜ CAN-GET |
| WhiteBIT CRV perp (real volume per Coinglass) | CCXT whitebit | ⬜ CAN-GET |
| On-chain DEX OHLCV (Curve pools, all chains) | GeckoTerminal API (keyless) | ⬜ CAN-GET |
| freqtrade bulk download (all venues at once) | `freqtrade download-data` | ⬜ CAN-GET (tool not installed) |

## 2. ORDER BOOK / MICROSTRUCTURE

| Source | How | Status |
|---|---|---|
| Binance depth snapshot (1000 levels) | REST | ✅ HAVE (one snapshot) |
| Binance aggTrades (1000 recent) | REST | ✅ HAVE (one snapshot) |
| Continuous L2 book + trades (Binance/Bybit/OKX parallel) | cryptofeed or ccxt.pro asyncio | 🟡 PARTIAL — pattern known, not running |
| Binance !forceOrder@arr liquidation stream | WS | ⬜ CAN-GET (need live recorder) |
| tick-by-tick L2 across venues (GB/day) | cryptofeed | ⬜ CAN-GET (storage: SQLite→TimescaleDB) |

## 3. DERIVATIVES / POSITIONING (Binance, all ✅ HAVE via /futures/data/)

| Data | File |
|---|---|
| Funding history (500 entries, 2026-02-25→) | funding-history.json |
| OI history 5m | openInterestHist-5m.json |
| OI history 1h | openInterestHist-1h.json |
| OI history 1d | openInterestHist-1d.json |
| Taker long/short ratio 5m + 1d | takerlongshortRatio-*.json |
| Global long/short account ratio 5m | globalLongShortAccountRatio-5m.json |
| Top-trader account ratio 5m | topLongShortAccountRatio-5m.json |
| Top-trader position ratio 5m | topLongShortPositionRatio-5m.json |
| Current OI, mark price, funding now | premiumIndex (single call) |

### Missing derivatives (⬜ CAN-GET / 🔒)
- Bybit/OKX funding + OI history — CCXT or REST, free
- Coinglass API (CRV per-exchange futures volume) — free tier
- Coinalyze (aggregated funding/OI/liquidations) — free key
- Velo Data (velodata.app) — API-first derivatives aggregator
- Basis (perp vs spot) — compute from spot+perp klines once spot pulled
- Insurance fund balance — Binance/Bybit endpoints
- Deribit options — ❌ DOES NOT EXIST (Deribit doesn't list CRV; perp-only across all venues, no dated futures anywhere)

## 4. ON-CHAIN / WHALE (all ⬜ CAN-GET, free tier)

| Source | What |
|---|---|
| Etherscan tokenholderlist | top holders off contract 0xD533a949740bb3306d119CC777fa900bA034cd52 |
| Etherscan Transfer logs | build own whale-move detector |
| Dune Analytics (free tier) | dex.trades SQL, Curve spellbook; existing veCRV-locker dashboards |
| The Graph | Curve subgraph swap events |
| Bitquery / Covalent / GoldRush | cross-chain DEX trade data (free tiers) |
| Google BigQuery public | token_transfers + logs, 1TB/mo free |
| Arkham Intelligence | entity-labeled wallets (web free, API paid) |
| Nansen | smart-money labels (🔒 paid) |
| Whale Alert | large-transfer alerts (API paid, feed free) |
| DeBank | per-wallet portfolio view |
| Bubblemaps | holder cluster map |
| Santiment / IntoTheBlock / Glassnode | holder concentration, whale tx count (check CRV coverage) |
| Lookonchain / Spot On Chain / EmberCN | X bots — real-time on-chain sleuths (free, human-curated) |

## 5. CRV-SPECIFIC (lending, governance, protocol) — all ⬜ CAN-GET

| Source | What |
|---|---|
| DefiLlama per-asset collateral | CRV as loan collateral, bad-debt exposure |
| LlamaRisk | CRV collateral cascade risk methodology |
| Aave subgraph/dashboard | supply/borrow/health factors for CRV |
| Curve LlamaLend UI/API | live liquidation ranges (Egorov $140M liquidation June 2024, LlamaLend bad debt Oct) |
| dao.curve.fi | governance votes — which veCRV wallets vote, with weight (whale-intent signal) |
| Tally.xyz | governance tracker |
| curvemonitor.com | protocol fees, revenue split, pool activity |
| api.curve.fi | official Curve API — pool TVL/APY/balances |
| resources.curve.finance | veCRV/gauge mechanics docs (why whales lock, not sell) |
| DefiLlama unlocks + token.unlocks.app | vesting/unlock schedule |
| DefiLlama DEX volume (/overview/dexs/curve) | protocol-level swap volume, keyless |
| 1inch/0x/Paraswap/CowSwap APIs | real executable price across all on-chain liquidity |
| LayerZero/Axelar/Wormhole scans | cross-chain CRV moves |
| L2Beat | L2 context |
| Flipside / Footprint | alternative SQL platforms to Dune |

## 6. VOLUME / AGGREGATORS / SENTIMENT

| Source | How | Status |
|---|---|---|
| Binance /api/v3/ticker/24hr | 24h vol, quote vol, trades, VWAP | ⬜ CAN-GET (spot side) |
| CoinGecko /tickers | per-exchange volume + trust score + spread | ⬜ CAN-GET (free tier) |
| CoinMarketCap market-pairs | per-exchange volume + liquidity score | ⬜ CAN-GET |
| CryptoCompare/CCData | histominute/histohour/histoday | ⬜ CAN-GET |
| Kaiko/Amberdata | wash-trading-adjusted volume | 🔒 PAID (institutional) |
| CryptoDataDownload.com | no-signup CSV (Binance_CRVUSDT_d.csv) | ⬜ CAN-GET |
| LunarCrush | social volume/engagement | ⬜ CAN-GET (free tier) |
| Santiment social | social volume + dev activity | ⬜ CAN-GET (limited free) |
| CryptoPanic / Messari | news feeds, governance/fundraising | ⬜ CAN-GET |

## 7. COVERAGE SUMMARY

```
Candles (Binance futures, 4 TF × 400d)     ✅  100%
Positioning (funding/OI/ratios)            ✅  100% (Binance only)
Order book + trades                        🟡  LIVE recorder running (L2 100ms + trades + liqs + snapshots)
Spot + multi-exchange candles              ✅  binance spot+perp + bybit spot+perp FULL 400d; 7 partials (kucoin/htx/coinex/phemex/whitebit/gate/mexc/okx-perp)
On-chain / whale / holders                 🟡  top-30 holders snapshot only — Etherscan+DefiLlama free tier not pulled
Lending / collateral / governance          ⬜  0% — CRV-specific, all free
Sentiment / news / social                  ⬜  0% — free tiers
Liquidations (live forceOrder stream)      🟡  recorder subscribed (no events yet — CRV liqs are rare)
Bulk archives (data.binance.vision, 2020→) ⬜  0% — full history since listing
```

**Honest verdict: we own ~30% of the map** — the Binance futures core is complete and
battle-tested (it produced the Williams %R edge), multi-exchange candles landed
(binance+bybit full 400d, 7 partials), and the live recorder now captures
L2/trades/liqs. Still one script away: on-chain, governance, sentiment, spot
history. Priority order for pull (matches the strategy build):
1. Live L2/trades/liquidation recorder (the t28 data edge, needs the recorder anyway)
2. Spot klines (basis computation) + multi-exchange candles via CCXT (cross-venue checks)
3. Etherscan holders + DefiLlama CRV collateral/TVL (factor-tree level-1 data)
4. Funding/OI from Bybit+OKX (the 403-gated Binance gaps, covered elsewhere)
5. Governance votes + unlocks (whale-intent, slower signal)
