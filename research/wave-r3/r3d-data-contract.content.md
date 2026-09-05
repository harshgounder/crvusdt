# A Corruption-Proof CRVUSDT Futures Data Contract

## Executive Summary

- **Canonical Clock**: Binance USD-M klines are keyed by `openTime`, the exchange reports timezone `UTC`, and all REST timestamps are millisecond integers. A 15-minute bar therefore occupies `[openTime, openTime + 900000)` and its reported inclusive `closeTime` must equal `openTime + 899999`; valid UTC opens occur only at `:00`, `:15`, `:30`, or `:45` [10][14][12]. -> Make `openTime`, never row position or `closeTime`, the sole primary key.

- **Depth Is Sufficient**: Live `exchangeInfo` reports CRVUSDT as a trading perpetual with `onboardDate = 1598943600000`, which converts to **2020-09-01 07:00:00 UTC**. Binance's archive lists every CRVUSDT 1-minute month from **2020-09 through 2026-08**, with matching checksum objects [15], and the 15-minute archive begins in **2020-09** and also reaches the requested recent period [29]. -> The requested **400 days**, or **576,000 1-minute plus 38,400 15-minute bars**, are available; use checksummed archives for completed months and REST or daily archives for the current partial month.

- **Close-Time Rule**: Practitioner documentation of the Binance contract states that `openTime` is inclusive and `closeTime` is the final millisecond of the interval; its 1-minute example is `1609459200000 -> 1609459259999` [14]. -> For 15 minutes, enforce `closeTime - openTime = 899999` exactly. Any other value is quarantine-worthy, not a timezone adjustment.

- **No DST Adjustment**: UTC is the global time standard from which local offsets are defined; daylight-saving changes alter local offsets, not UTC timestamps [31]. -> Parse every Binance timestamp as timezone-aware UTC and never localize through the host's residential timezone.

- **The 34% Match Is Not Evidence Of Shifted FAPI Bars**: The official contract gives deterministic UTC open-time keys, while the practitioner evidence found only a **TRXUSDT 1-minute archive file missing for 2023-11-07**, later marked fixed [16]. A separate forum report shows that `onboardDate` metadata changed for ETHBTC because of probable side configuration, but it reports no kline shift [20]. -> Treat the old **34% positional 1m-to-5m match** as a client pipeline failure until a raw `openTime` diff proves otherwise; do not blame FAPI or silently repair it.

- **The 384-Call Pull Exceeds One Minute**: Kline weights are `1` below limit 100, `2` for 100-499, `5` for 500-1000, and `10` above 1000 [10]. Thus **384 calls x 10 = 3840 weight**, which is **160%** of the live **2400/minute** IP allowance reported by `exchangeInfo` [17]. -> Do not launch all 384 calls concurrently. Prefer archives or `limit=499`, and hard-cap the fetcher below 80% of the observed header value.

- **CGNAT Is A Shared Failure Domain**: Binance states that API limits attach to IP addresses, not API keys, while order limits attach to accounts [8]. CGNAT allows multiple subscribers to share one public IPv4 address [18]. -> `greens-fetch.py` must trust `X-MBX-USED-WEIGHT-1M`, not its own call count, because unrelated traffic behind the residential public IP can consume the same quota.

- **Funding Must Be Event-Mapped, Not Spread Across Bars**: The default schedule is **00:00, 08:00, and 16:00 UTC**, but Binance can change a contract to shorter intervals and reports a **15-second deviation** in actual funding transaction time [21]. `/fapi/v1/fundingRate` supplies historical `fundingTime`, `fundingRate`, and associated `markPrice` in ascending order [4]; `/premiumIndex` supplies only current `lastFundingRate` and `nextFundingTime` [2]. -> Charge funding only to a simulated position exposed to the actual historical event, and pessimistically charge the boundary-opening bar when only bar timestamps are known.

- **AggTrades Are Tape, Not L2**: `/fapi/v1/aggTrades` groups market trades within **100 ms** when price and taking side match; it has request weight **20**, limit **1000**, a REST history horizon of no more than **one year**, and it excludes insurance-fund and ADL trades while leaving RPI orders untagged [5]. CRVUSDT monthly aggTrade archives run from **2020-09 through 2026-08** with checksum companions [25]. -> Use the free tape for aggressor-side volume, realized volatility, impact, and execution diagnostics, but reject any claim that it reconstructs order-book OFI.

- **Internal Economics Need A Hard Reconciliation Gate**: Your exact floor, **2 x (0.02% taker + 0.01% slip) = 0.06%**, is arithmetically sound. However, **49.6% per day** cannot equal **0.345% per 15-minute bar** when a day contains 96 bars: the additive figure is `49.6 / 96 = 0.516667%`, while compounding 0.345% for 96 bars gives about **39.23%**, not 49.6%. -> Preserve both values as internal observations, but block promotion until the oracle denominator and compounding convention are recorded.

- **Promotion Needs Data-Lineage Gates Before Statistical Gates**: PBO/CSCV is explicitly designed to assess backtest-overfitting probability [26], DSR addresses multiple-testing selection bias and non-normal returns [28], and SPA was designed as a more powerful, less irrelevant-alternative-sensitive data-snooping test than the original reality check [24]. -> Keep your **10/11**, `t > 2.228`, plateau, `PBO <= 5%`, and trial-ledger rules, but make data-contract success a prerequisite; no statistical score can redeem a corrupt clock or missing page.

**Decision-ready insight:** The build is viable only if it treats Binance data as a versioned, checksummed event ledger rather than a CSV-shaped time series. The highest-confidence decisions are to key on `openTime`, use completed-month archives, throttle by response headers, map funding by event, and fail closed on any cross-resolution mismatch. The main unresolved risk is not whether 400 days exist; it is whether your internal oracle and green-rate denominators are defined consistently enough to serve as promotion invariants.

## 1. Scope, Evidence, And The Status Of Your Internal Numbers

This report treats your supplied measurements as verified internal premises: CRVUSDT USD-M perpetual, one position at most per 15-minute bar, entry at bar open, take-profit inside that bar or mandatory exit at its close, and no cross-bar carry. The paper notional is **$100 per played bar**, and demo fills are to be modeled as taker fills. Binance's official kline response contains open, high, low, close, volume, close time, quote volume, trade count, and taker-buy volumes, which are the external fields needed to reproduce the bar-level portions of that experiment [10].

The supplied internal performance numbers cannot honestly receive an independent external citation. No Binance document or academic paper can attest that your private CRV tape produced **64.4% winnable bars**, **0.849% average range**, **0.765% median range**, **49.6% oracle return per day**, or **-14.64% for Williams %R**. Citations beside those numbers in this report therefore validate the Binance data contract or the statistical interpretation, not the private measurement itself. Pretending that an exchange document verifies an internal backtest would be false precision.

The distinction matters because the data contract and the strategy result have different truth conditions. Binance can verify that a kline is keyed by open time and provide its twelve fields [10]. A checksum can verify that a downloaded archive equals the object Binance published [7]. Neither fact proves that your resampler used the correct column, that your TP simulator avoided look-ahead, or that a reported daily return used all 96 daily bars.

Your known dead families remain exclusions, not research opportunities: raw OFI at 15 minutes or longer had internal forecast `R2` approximately zero; `wr14` Williams %R at one hour became **-14.64%** with honest next-open fills; and the five-minute pattern families failed under **0.1% round-trip fees** in the August tests. The external microstructure literature can motivate short-horizon order-flow research, but that does not override your own negative tape result. The aggTrade endpoint itself is not L2 because it reports executions, not standing bids, asks, cancellations, or queue position [5].

The contract consequently has four layers:

| Layer | Question | Pass condition | Failure action |
|---|---|---|---|
| Transport | Did Binance return the requested bytes without throttling or truncation? | HTTP success, parseable body, recorded headers, immutable raw hash | Retry under policy or quarantine |
| Temporal | Are all bars on the canonical UTC lattice? | Unique aligned `openTime`, exact delta, exact `closeTime` | Hard fail |
| Semantic | Do 1m and 15m representations agree? | 100% key coverage and deterministic OHLC reconciliation | Hard fail and preserve evidence |
| Research | Are costs, funding, trials, and folds honestly represented? | Economic invariants and promotion ledger all pass | No promotion |

The key principle is non-substitution: a semantic check cannot compensate for a transport failure, and a strong t-statistic cannot compensate for a semantic failure. PBO exists to diagnose selection-driven backtest overfitting [26], not corrupt timestamps.

**Decision:** Adopt the internal figures as explicit, versioned test fixtures, not as undocumented comments in strategy code. Mark them `INTERNAL_VERIFIED`, include their dataset hash and formula, and forbid external citations from being misrepresented as validation of the resulting performance.

## 2. The Internal Economics, Recomputed Step By Step

The cost floor is internally coherent. One side costs `0.02% taker + 0.01% slip = 0.03%`. There are two sides, entry and exit, so:

```text
per-side modeled cost = 0.02% + 0.01% = 0.03%
round-trip modeled cost = 2 x 0.03% = 0.06%
dollar cost at $100 notional = $100 x 0.0006 = $0.06
```

This worst-case floor is compatible with your observed demo commission range of **0.011% to 0.02% per side** because the contract deliberately chooses the upper observed commission and adds modeled slippage. Binance's funding formula is separately `Funding Amount = Nominal Value of Positions x Funding Rate`; Binance says funding is transferred between opposing traders and does not itself levy a funding fee [21]. Funding therefore must not be folded into the 0.06% trading-cost constant.

Your honest target is **+0.02% to +0.05% net per played bar**. The gross hurdle is consequently:

```text
low target gross = 0.06% cost + 0.02% net = 0.08%
high target gross = 0.06% cost + 0.05% net = 0.11%
low target dollars = $100 x 0.0002 = $0.02 net
high target dollars = $100 x 0.0005 = $0.05 net
required gross dollars = $0.08 to $0.11 per played bar
```

That is why the **0.849% average** and **0.765% median** high-low ranges do not automatically establish profitability. A high-low range is not the open-to-TP excursion in the predicted direction, and a classifier cannot capture both sides of a path after observing them. Binance klines expose only aggregate OHLC and volumes [10]; the order of high and low inside a minute is not in that schema. Your pessimistic within-minute tie-break is therefore necessary.

The daily oracle statement contains a reconciliation problem. A UTC day has:

```text
minutes per day = 24 x 60 = 1440
15m bars per day = 1440 / 15 = 96
```

If **49.6% per day** is an additive sum over all 96 bars, its average is:

```text
49.6% / 96 = 0.5166667% per bar
```

If **0.345% per bar** compounds across all 96 bars, the daily result is:

```text
(1 + 0.00345)^96 - 1 = approximately 0.3923
approximately 39.23%, not 49.6%
```

Conversely, the compounded per-bar rate that produces 49.6% is:

```text
(1 + 0.496)^(1/96) - 1 = approximately 0.00420
approximately 0.420% per bar
```

The supplied **0.345%** is also above the supplied statement that any per-bar claim above approximately **0.3%** indicates a simulator bug. The most charitable explanations are different denominators, different play counts, long-plus-short oracle opportunities, arithmetic versus geometric averaging, or funding assigned on a different unit. None can be selected without metadata.

The stated heuristic that real systems achieve approximately **2% of oracle** also conflicts with the target family if 0.345% is the base:

```text
2% of 0.345% = 0.02 x 0.345% = 0.0069% per played bar
0.02% target / 0.0069% = approximately 2.90 times larger
0.05% target / 0.0069% = approximately 7.25 times larger
```

On the daily figure, `2% x 49.6% = 0.992% per day`. That could coexist with selective play, but only if the play denominator is defined.

The green-rate identity also needs two explicit populations. If green rate means winning bars divided by all eligible bars, then:

```text
green-rate = play-rate x hit-rate
```

A perfect classifier that plays all **64.4%** of range-qualified bars has `play-rate = 64.4%`, `hit-rate = 100%`, and `green-rate = 64.4%`. A system that selects only **5 sure bars per day** has:

```text
play-rate = 5 / 96 = 0.0520833 = 5.20833%
hit-rate = 100%
green-rate = 5.20833%
```

It cannot simultaneously have 64.4% green rate under that definition. If 64.4% is merely an ex-post range screen and five bars are the implementable high-confidence subset, store those as separate statistics.

**Decision:** Add an `economic_invariants.json` gate that refuses promotion until oracle numerator, denominator, play population, aggregation convention, funding treatment, and compounding convention reconcile exactly. Confidence: **High** that the arithmetic discrepancy is real; **Unknown** which internal definition resolves it.

## 3. The Canonical 15-Minute Clock

Binance's USD-M kline endpoint is `GET /fapi/v1/klines`, and its documentation says klines are uniquely identified by open time [10]. The endpoint supports both `1m` and `15m`, accepts millisecond `startTime` and `endTime`, and permits a maximum `limit` of 1500 [10]. General REST documentation says returned data are ascending, oldest first, and all time-related fields use milliseconds [12].

For fixed minute intervals, the correct model is half-open event time plus an inclusive display close:

```text
Delta_1m  = 1 x 60 x 1000 = 60000 ms
Delta_15m = 15 x 60 x 1000 = 900000 ms
logical interval = [openTime, openTime + Delta)
reported closeTime = openTime + Delta - 1
```

The practitioner contract description explicitly says `openTime` is inclusive and `closeTime` is the interval's last millisecond. Its worked one-minute example closes at `open + 59999` [14]. Therefore:

```text
15m closeTime = openTime + 900000 - 1
              = openTime + 899999
```

The four valid quarter-hour buckets in each UTC hour follow directly from the 900000-millisecond lattice:

| UTC minute | Remainder rule | Valid? |
|---:|---|---|
| `:00` | `openTime % 900000 == 0` | Yes |
| `:15` | next lattice point | Yes |
| `:30` | next lattice point | Yes |
| `:45` | next lattice point | Yes |
| Any other minute | not divisible by 900000 | No |

A bar labeled `12:15` is the interval `[12:15:00.000, 12:30:00.000)`, and its `closeTime` is `12:29:59.999`. It must not be relabeled at `12:30`; doing so changes open-time semantics to right-edge semantics. The websocket schema reinforces the distinction by exposing `k.t` as start time, `k.T` as close time, and `k.x` as the closed flag [30].

No DST rule belongs in this lattice. `exchangeInfo` reports timezone `UTC` [10], and UTC is the standard from which local-time offsets are defined [31]. New York may change from UTC-5 to UTC-4, but UTC itself does not jump with that local policy [31]. A residential machine set to local time must still parse `1598943600000` as an aware UTC instant.

There are three common representations that must not be mixed:

1. **Event key**: integer `openTime` in milliseconds.
2. **Human rendering**: ISO 8601 UTC string such as `2020-09-01T07:00:00.000Z`.
3. **Inclusive close display**: `closeTime = open + Delta - 1`.

Only the integer event key should join datasets. Human strings are presentation. Close times are assertions to validate, not keys.

The current kline is mutable. The official websocket pushes current-kline updates every **250 ms**, if a kline exists, and gives an explicit boolean `k.x` indicating whether it has closed [30]. REST has no equivalent closed flag in its twelve-value row, so historical ingestion must exclude a row whose logical interval has not ended relative to a captured server-time or finality cutoff.

**Decision:** Use `openTime_ms` as a signed 64-bit integer primary key, derive all labels from it in UTC, and assert `openTime % Delta == 0` plus `closeTime == openTime + Delta - 1`. Confidence: **High**.

## 4. Boundary, Off-By-One, And Timezone Traps

The dangerous boundary is not the arithmetic; it is inconsistent interpretation across calls and libraries. `startTime` is a millisecond query parameter, and responses are ascending [10][12]. If a page ends at open time `L`, the next page cursor must be `L + Delta`, not `L`, not `closeTime`, and not `L + 1`.

Using `L` risks receiving the last row again under inclusive-open semantics. Using `L + 1` creates a cursor inside a bucket and delegates boundary selection to endpoint behavior. Using `closeTime` points at the final millisecond of the previous bucket. The deterministic cursor is the next expected open-time lattice point:

```text
next_cursor_1m  = last_open + 60000
next_cursor_15m = last_open + 900000
```

The final requested row should be expressed by open-time bounds. Define `S` and `E` as aligned inclusive open times, then send `startTime=S` and `endTime=E + Delta - 1`. Independently verify that the returned key set equals `S, S+Delta, ..., E`. The fetcher should never infer completeness from `len(page) < limit` alone because current-time cutoffs, listing boundaries, and transient responses can shorten a page.

Pandas can create a second boundary system if left implicit. Its `resample` defaults include `origin='start_day'`; fixed-minute frequencies are affected by `origin`, the origin timezone must match the index timezone, and minute-frequency bins default to left closure and left labels [23]. It also warns that `label='right'` does not itself make the right edge inclusive; that requires `closed='right'` [23]. For this contract, explicit configuration is safer than relying on defaults:

```python
resample(
    "15min",
    origin="epoch",
    offset="0min",
    closed="left",
    label="left"
)
```

The index must already be timezone-aware UTC. `origin='epoch'` makes the library's lattice identical to Binance's Unix-millisecond lattice. `closed='left'` places a trade at exactly 12:15:00.000 into the 12:15 bar. `label='left'` labels the result by Binance `openTime`.

Using `closeTime` as the resample index is a classic one-millisecond poison. One-minute closes occur at `:00:59.999`, `:01:59.999`, and so on. A left-closed resampler then assigns those values according to their close instants, while the native 15-minute kline is keyed by the first minute's open. A positional comparison may look partly correct even when all labels are semantically wrong.

Unit confusion is another trap. Binance's public-data repository warns that **spot** timestamps changed to microseconds from 2025-01-01 [7]. The same document's USD-M example and FAPI contract use milliseconds [7][12]. A generic loader that applies the spot change to USD-M would multiply apparent dates by 1000 or parse them into an invalid era.

Month joins can also duplicate data. Binance supplies daily and monthly files, and monthly files can be revised after issues are found [7]. Concatenating daily and monthly sources without a source-precedence rule creates duplicate keys. Silent `drop_duplicates(keep='last')` then hides which object won.

**Decision:** Express all time windows as aligned inclusive open keys, increment cursors by exactly one interval, configure resampling explicitly, and treat any duplicate as an error requiring source attribution. Confidence: **High**.

## 5. CRVUSDT Listing Date And 400-Day Historical Depth

The live symbol record identifies CRVUSDT as `PERPETUAL`, status `TRADING`, base asset `CRV`, quote and margin asset `USDT`, and `onboardDate = 1598943600000`. Converting from Unix milliseconds gives:

```text
1598943600000 ms / 1000 = 1598943600 Unix seconds
1598943600 -> 2020-09-01 07:00:00 UTC
```

That is the best current first-party listing metadata available here. It is corroborated at month granularity by the archive: the earliest CRVUSDT 1-minute file is `CRVUSDT-1m-2020-09.zip`, and every month through `CRVUSDT-1m-2026-08.zip` appears with a checksum partner [15]. The 15-minute path likewise begins with `CRVUSDT-15m-2020-09.zip` and extends through the recent requested period [29].

The requested 400-day counts are exact before any endpoint or partial-bar exclusions:

```text
15m bars per hour = 60 / 15 = 4
15m bars per day = 24 x 4 = 96
15m bars in 400 days = 400 x 96 = 38,400

1m bars per hour = 60
1m bars per day = 24 x 60 = 1,440
1m bars in 400 days = 400 x 1,440 = 576,000
```

Relative to 2026-09-05, the nominal 400-day start is 2025-08-01: subtract 365 days to 2025-09-05, then another 35 days to 2025-08-01. Completed monthly archives from August 2025 through August 2026 therefore cover almost the whole request, and daily archive or REST data can cover the current partial month. Binance says daily data become available the next day and monthly data on the first Monday of the month [7].

The archive's object `Last Modified` timestamp is not the market listing time. The earliest CRV archive object was published or migrated later than the September 2020 market month [15]. Store both fields: `market_period` from the filename and `object_last_modified` from storage metadata.

There is one caution. A Binance developer-community answer says `onboardDate` means the time a contract went live, but another ETHBTC case showed the value had changed because of probable side configuration [20]. That report does not invalidate the CRV value, but it makes `onboardDate` insufficient as the sole historical-depth proof. The first actual kline and first archive key are stronger evidence of data existence.

The correct availability verdict is therefore:

| Requirement | Evidence | Verdict | Confidence |
|---|---|---|---|
| CRVUSDT perpetual existed before 400-day window | 2020-09-01 onboard value | Yes | High |
| 1m history for 400 days | Continuous monthly keys through 2026-08 [15] | Yes | High |
| 15m history for 400 days | Archive starts 2020-09 and covers recent months [29] | Yes | High |
| Current partial month finalized | Monthly publication lags [7] | No | High |
| Onboard metadata is immutable | ETHBTC exception [20] | No | Medium |

**Decision:** Backfill completed months from Binance Vision, verify every checksum, and use FAPI only for the post-archive tail. Independently discover the first actual open time rather than trusting `onboardDate` as an immutable historical fact.

## 6. Request Weight: Exact Cost Of The Historical Pull

The kline endpoint's weight is a step function of `LIMIT` [10]:

| Requested `limit` | Weight per call | Bars per weight at top of band |
|---:|---:|---:|
| 1-99 | 1 | 99.0 |
| 100-499 | 2 | 249.5 |
| 500-1000 | 5 | 200.0 |
| 1001-1500 | 10 | 150.0 |

This makes `limit=1500` fastest in HTTP-call count but not cheapest in weight. For the stated 1-minute pull:

```text
bars = 576,000
bars per call = 1,500
calls = ceil(576,000 / 1,500) = 384
weight per call = 10
historical weight = 384 x 10 = 3,840
```

Live `exchangeInfo` reports `REQUEST_WEIGHT` limit **2400 per one minute**, alongside separate order limits of **1200 per minute** and **300 per 10 seconds** [17]. Therefore:

```text
one-minute capacity fraction = 3,840 / 2,400 = 1.60 = 160%
overage = 3,840 - 2,400 = 1,440 weight
```

All 384 calls cannot legally fit into one observed minute bucket. A nominal minimum is two buckets, but that leaves insufficient operational margin if calls cluster near a reset boundary or another client shares the IP.

The 15-minute lane adds:

```text
15m calls = ceil(38,400 / 1,500) = 26
15m weight = 26 x 10 = 260
combined calls = 384 + 26 = 410
combined weight = 3,840 + 260 = 4,100
```

If REST polls both 1m and 15m once per minute with `limit=2`, each request lies in the first weight band. Live kline polling therefore adds **2 weight per minute**. Polling CRV's symbol-specific premium index adds another **1**, because `/premiumIndex` costs 1 with a symbol and 10 without one [2]. Funding history should not be polled every minute; it has a separate shared `500 requests per 5 minutes per IP` restriction with `fundingInfo` [4][9].

The weight-efficient REST alternative is `limit=499`:

```text
1m calls = ceil(576,000 / 499) = 1,155
15m calls = ceil(38,400 / 499) = 77
combined calls = 1,232
weight per call = 2
combined weight = 1,232 x 2 = 2,464
```

That saves `4,100 - 2,464 = 1,636`, or about **39.9%**, of request weight, at the cost of 822 additional HTTP round trips. It still slightly exceeds one 2400-weight minute, so it must be paced across at least two observed minute buckets.

A safer internal ceiling is 80% of the advertised limit:

```text
safe budget = 2,400 x 0.80 = 1,920 weight/minute
max 1500-limit calls under budget = floor(1,920 / 10) = 192
```

Reserve additional capacity for live polling and unknown neighbors. For example, 180 calls at weight 10 consume 1800, leaving 120 observed units before the 80% cap and 600 before the exchange cap.

The better architecture is archive-first. Completed-month ZIP retrieval is outside the FAPI kline pagination loop, includes checksum companions, and avoids spending the 2400 FAPI request-weight allowance on data that Binance already packages [7].

**Decision:** Use archives by default. For REST tails, prefer `limit=499` when weight is the scarce resource, or a carefully throttled larger limit when latency is scarcer. Never infer available budget from local call count; read the response header after every request.

## 7. IP Weight, Account Weight, And Residential CGNAT

Binance says every request carries an `X-MBX-USED-WEIGHT-(intervalNum)(intervalLetter)` response header showing current IP usage, API limits are based on IP rather than API key, and order rate limits are counted per account [8]. The live one-minute interval makes the expected concrete header `X-MBX-USED-WEIGHT-1M`, but code should match the documented pattern rather than hard-code only one spelling.

CGNAT changes the trust boundary. CGNAT lets multiple subscribers share one public IPv4 address [18]. The laptop's local counter can therefore report 100 used weight while Binance sees 900 because another household or process exits through the same public address. Rotating API keys cannot restore capacity because public request weight is IP-scoped [8].

`greens-fetch.py` should record these response fields for every page:

| Field | Requirement | Reason |
|---|---|---|
| HTTP status | Required | Distinguishes success, malformed request, throttle, ban, and server fault |
| `X-MBX-USED-WEIGHT-*` | Required on successful FAPI response | Authoritative shared-IP consumption |
| `Retry-After` | Required when present | Controls 429/418 recovery |
| `Date` | Record when present | Server-side transport timestamp |
| `Content-Type` | Record when present | Reject HTML/WAF bodies masquerading as data |
| All other headers | Preserve verbatim | Future diagnostics and API changes |
| Body SHA-256 | Locally required | Immutable evidence for page contents |

Binance maps malformed requests to 4xx, WAF violations to 403, backend timeout to 408, rate-limit violation to 429, continued traffic after 429 to IP ban 418, and internal faults to 5xx [8]. Repeated rate-limit violations can produce bans ranging from **2 minutes to 3 days** [8]. A `Retry-After` header accompanies 418 or 429 in Binance's limit guidance [19].

The response policy must be fail closed:

- `200`: parse, validate, hash, and commit only after all gates pass.
- `400` or other deterministic 4xx: stop; changing retry timing will not fix malformed parameters.
- `403`: stop and alert; do not hammer a WAF or geographic-policy response.
- `408`, network timeout, or retryable 5xx: retry the identical page with bounded exponential backoff and log every attempt.
- `429`: stop all workers sharing the process, honor `Retry-After`, then resume below the observed budget.
- `418`: abort the job and require operator review.
- HTML, empty body, or a JSON error object under an unexpected status: quarantine.

Binance's own 503 guidance distinguishes unknown execution from definite service unavailability and recommends exponential backoff such as **200 ms -> 400 ms -> 800 ms**, with **3-5 attempts**, for retryable service failures [12]. Market-data GETs are idempotent, but the body can change if a current candle is requested. Retries must therefore preserve the same final closed-bar cutoff.

**Decision:** Treat the residential public IP as shared, adversarial state. Header-observed usage overrides scheduler estimates. Confidence: **High** for the scope distinction, **Medium** for how much unrelated CGNAT traffic will actually occur.

## 8. The Exact REST Pagination Contract

Define the pull before issuing its first request:

```text
symbol       = CRVUSDT
endpoint     = https://fapi.binance.com/fapi/v1/klines
interval     = 1m or 15m
Delta        = 60000 or 900000 milliseconds
S            = first desired aligned openTime, inclusive
E            = last desired aligned and fully closed openTime, inclusive
limit        = 499 by default
expected_n   = ((E - S) / Delta) + 1
```

Reject the configuration unless `S % Delta == 0`, `E % Delta == 0`, `E >= S`, and `(E-S) % Delta == 0`. The official endpoint requires `symbol` and `interval`, accepts `startTime`, `endTime`, and `limit`, and returns recent klines when bounds are omitted [10]. Therefore bounds must never be omitted in a reproducible backfill.

The request loop is:

```python
cursor = S
while cursor <= E:
    request_end = min(E + Delta - 1, cursor + limit * Delta - 1)
    rows = GET(
        "/fapi/v1/klines",
        symbol="CRVUSDT",
        interval=interval,
        startTime=cursor,
        endTime=request_end,
        limit=limit,
    )

    require HTTP 200
    require 1 <= len(rows) <= limit
    require rows are twelve-field arrays
    require rows[0]== cursor
    require every adjacent openTime difference == Delta
    require every closeTime == openTime + Delta - 1
    require rows[-1]<= E

    persist immutable raw page and manifest entry
    cursor = rows[-1]+ Delta
```

The endpoint's documented ascending ordering supports checking the first and last element directly [12]. Do not sort a page before validating it. Sorting would conceal re-sequencing. Do not deduplicate a page before validating it. Deduplication would conceal overlap.

After page collection, build the expected key set and compare it with the observed set:

```text
expected = {S + k*Delta for k in 0..expected_n-1}
observed = set(all openTime values)
missing = expected - observed
extra = observed - expected
duplicates = total row count - size(observed)
```

The pass condition is exactly:

```text
missing == empty
extra == empty
duplicates == 0
observed_count == expected_n
raw_order is strictly increasing
```

A page that returns zero rows before `cursor > E` is a hard failure. A short page is acceptable only if its rows are contiguous and the next request from `lastOpen + Delta` completes the range. This separates pagination behavior from data completeness.

The final-bar cutoff should be based on a captured server-side or trusted UTC time. For interval `Delta`, the latest eligible open is:

```text
latest_closed_open = floor(serverTime / Delta) * Delta - Delta
```

This excludes the currently forming interval. The websocket's `k.x` closed flag can independently confirm finalization for live collection [30]. REST pages should never be promoted while containing a current mutable bar.

Pagination manifests must include request URL, ordered parameters, request attempt, request start and end timestamps, response headers, response hash, first and last `openTime`, row count, parser version, and code commit. If a retry produces different bytes for a fully closed historical page, retain both bodies and fail until the difference is explained.

**Decision:** Adopt this cursor contract verbatim. Confidence: **High** for deterministic coverage and duplicate detection. The remaining uncertainty is whether Binance could revise already closed historical values, which is why raw versions and archive comparisons are required.

## 9. What The 34% Positional Match Actually Says

Your old finding was severe: a 1-minute to 5-minute resample matched the native data at only **34%** of positions. The correct conclusion is that the old file cannot be trusted. It is not, by itself, evidence that Binance shifted 66% of its bars.

The official contract makes systematic exchange-side shifting unlikely. FAPI klines have a UTC timezone, millisecond fields, and unique open-time keys [10]. Practitioner documentation gives inclusive open and final-millisecond close semantics [14]. A truly shifted native 5-minute series would violate the lattice and be immediately visible in `openTime % 300000`.

The practitioner counterexample found in this research concerns a different failure class. A GitHub issue reported that the Binance Vision **TRXUSDT 1-minute futures file for 2023-11-07 was missing** [16]. A maintainer later replied `fixed`, and the issue closed on 2024-03-21 [16]. That proves archives can have omissions and later corrections. It does not prove that FAPI returned shifted rows, that CRVUSDT was affected, or that bar order changed.

The highest-probability client causes are:

| Failure | How it produces low positional agreement | Detection |
|---|---|---|
| Missing early page | Every later row shifts position | Key-set diff shows one or more missing opens |
| Duplicate boundary row | All later positions offset by one | Duplicate `openTime` and page-boundary overlap |
| Current partial candle | Last aggregate differs and row count changes | Closed-bar cutoff or websocket `k.x` |
| `closeTime` used as index | One-millisecond/right-edge labeling mismatch | Compare index against source `openTime` |
| Naive local timestamps | UTC conversion or DST rendering changes labels | Require aware UTC and integer keys |
| Wrong resample origin/labels | Bins differ from epoch-left lattice | Explicit pandas arguments [23] |
| Daily plus monthly overlap | Duplicate historical rows | Source-aware unique-key gate |
| Spot microsecond rule applied to futures | Unit catastrophe after 2025-01-01 | Product-specific schema [7] |
| `/continuousKlines` mixed with `/klines` | Different economic series | Endpoint manifest and symbol identity |
| Positional join | One defect cascades through all later comparisons | Keyed outer join only |

The **34%** value is especially characteristic of comparison by position after one or more discontinuities. A keyed comparison should report separate coverage statistics: native keys found, resampled keys found, intersection size, missing native keys, missing resampled keys, and value mismatches on the intersection. One percentage collapses those failure modes.

### Case study: a single duplicated page boundary

Suppose each page contains 1500 one-minute rows and the next call starts at the previous page's last `openTime`. If the boundary is inclusive, one row repeats. A client that appends pages has one duplicate after page one, two after page two, and so on. A positional comparison remains correct only until the first duplicate. A later sort does not remove the duplicate, while `drop_duplicates` removes evidence of the fetch bug.

Under the required cursor, the second call starts at `lastOpen + 60000`, so the duplicate cannot occur. More importantly, if Binance nevertheless returns the old row, `rows[0]!= cursor` fails before persistence.

### Case study: right-edge resampling

If the client converts 1-minute `closeTime` into a datetime index and labels 5-minute bins on the right, a native 12:00 open may be compared with a resampled 12:05 label. Values can occasionally match by chance during flat prices, producing a misleading nonzero percentage. Explicit epoch-origin, left-closed, left-labeled resampling prevents that ambiguity [23].

**Verdict on shifted FAPI bars:** No documentation or practitioner report found here establishes systematic shifted or re-sequenced FAPI sub-hour klines. The evidence establishes that archive files can be missing and later fixed [16], current klines are mutable [30], and some metadata can change [20]. The **34%** incident should therefore be classified as **old-fetch corruption, cause unknown**, with client pagination or anchoring the leading hypothesis.

**Decision:** Reject the old files. Preserve them only as a regression corpus. Confidence: **High** that they fail the contract; **Medium** that the root cause was client-side; **Low** that the exact old bug can be identified without the raw requests and manifests.

## 10. Cross-Resolution Reconciliation: The Non-Negotiable Gate

The requested build has a rare advantage: it downloads both native 15-minute and 1-minute bars. That makes a deterministic cross-resolution oracle possible.

For every aligned 15-minute open `T`, select exactly these 15 one-minute opens:

```text
T + 0*60000
T + 1*60000
...
T + 14*60000
```

The reconstructed values are:

```text
open_15  = open of minute 0
high_15  = max(high of minutes 0..14)
low_15   = min(low of minutes 0..14)
close_15 = close of minute 14
volume_15 = sum(base volume of minutes 0..14)
quote_volume_15 = sum(quote volume of minutes 0..14)
trades_15 = sum(number of trades of minutes 0..14)
taker_base_15 = sum(taker-buy base volume)
taker_quote_15 = sum(taker-buy quote volume)
openTime_15 = T
closeTime_15 = T + 899999
```

Those fields follow directly from Binance's twelve-column kline schema [10][7]. Use decimal arithmetic from the original strings, never binary floating point. Price equality should be exact at the source's decimal representation. Integer trade counts must be exact. Summed volume fields may require a documented final-decimal tolerance if Binance aggregates with a different internal precision, but that tolerance must be learned from clean data and frozen, not expanded until a corrupt pull passes.

The gate should produce a mismatch table rather than one score:

| Check | Required result |
|---|---:|
| Native 15m expected keys | 38,400 for an exact 400-day closed window |
| Reconstructed 15m keys | Same 38,400 |
| Key intersection | 38,400 |
| Missing native keys | 0 |
| Missing reconstructed keys | 0 |
| Groups with other than 15 one-minute rows | 0 |
| Open mismatches | 0 |
| High mismatches | 0 |
| Low mismatches | 0 |
| Close mismatches | 0 |
| Trade-count mismatches | 0 |
| Timestamp mismatches | 0 |
| Volume mismatches outside frozen tolerance | 0 |

A **99.99%** pass rate is still a failure. One bad group can alter a TP label, funding exposure, fold boundary, or feature lag. Quarantine the affected day or source object, then re-fetch from an independent path.

The archive checksum validates transport integrity, not semantic agreement. Each ZIP has a `.CHECKSUM` companion, and Binance documents SHA-256 verification commands [7]. The cross-resolution check validates semantic aggregation. Neither replaces the other.

### Case study: a corrupt source that passes its checksum

If Binance publishes a ZIP missing one minute and publishes the checksum of that same ZIP, SHA-256 passes. The TRXUSDT issue demonstrates that a published daily archive could be missing [16]. A key-lattice check detects the missing minute, and the 15-minute reconstruction detects the incomplete group. This is why G1 checksum and G3 semantics must both exist.

### Case study: an intact download parsed with the wrong unit

A checksummed USD-M archive can be parsed incorrectly if a loader applies the spot microsecond rule to futures. The bytes remain perfect, but dates are wrong. Product-specific schema validation catches this because FAPI timestamps are milliseconds [7][12].

**Decision:** Require 100% key and OHLC reconciliation for the promoted 400-day window. Any exception must be represented as an explicit quarantined interval that is excluded before folds are generated, never forward-filled.

## 11. Funding: Endpoint Semantics And Bar-Level Mapping

Funding has three distinct interfaces that must not be confused.

| Interface | Purpose | Relevant fields | Historical? |
|---|---|---|---|
| `/fapi/v1/fundingRate` | Settled funding history | `symbol`, `fundingRate`, `fundingTime`, `markPrice` | Yes [4] |
| `/fapi/v1/premiumIndex` | Current mark and next funding snapshot | `markPrice`, `indexPrice`, `lastFundingRate`, `nextFundingTime`, `time` | No backfill [2] |
| `/fapi/v1/fundingInfo` | Current adjusted cap, floor, or interval information | `adjustedFundingRateCap`, `adjustedFundingRateFloor`, `fundingIntervalHours` | Current adjustment state, not history [9] |

Funding history accepts inclusive millisecond `startTime` and `endTime`, defaults to 100 with maximum 1000, returns ascending records, and returns the range starting from `startTime` when more records exist than the limit [4]. It shares a `500 requests per 5 minutes per IP` limit with `fundingInfo` [4].

The default funding schedule is every eight hours at **00:00, 08:00, and 16:00 UTC** [21]. It is not an eternal invariant. Binance reserves the right to change intervals under volatility [21]. Effective 2025-05-02, a capped or floored USD-M funding settlement can move from eight or four hours to one hour, and a 2026 rule can revert qualifying one-hour contracts to four hours [21].

Therefore, do not generate historical events with `date_range(freq='8h')`. Use the actual `fundingTime` rows. `fundingInfo` can warn about a current adjustment, but because it is not historical, it cannot reconstruct past schedule changes [9].

For a position with $100 nominal value and settled rate `r`:

```text
funding amount = nominal value x funding rate
               = $100 x r
```

If `r = 0.0001`, or 0.01%, the magnitude is `$100 x 0.0001 = $0.01`. Positive funding generally means longs pay shorts, while negative funding means shorts pay longs [21]. The simulator must encode direction and sign rather than treating all funding as a cost.

Your no-carry strategy eliminates most funding events. Binance says liability exists only when a position is open at the specified funding time; closing before it avoids funding [21]. However, Binance also reports a **15-second deviation** in actual funding transaction time and says a position opened at **08:00:05 UTC** could still pay or receive [21].

That creates four cases:

1. **Bar not near funding event**: funding is zero.
2. **Position closes before event**: funding is zero under the stated rule.
3. **Position survives through event**: apply the event's historical rate and direction.
4. **Position opens in the boundary bar at nominal event time**: bar-only simulation cannot know exact matching-engine ordering; pessimistically apply adverse funding unless execution timestamps prove no liability.

For default eight-hour funding, event bars are opens at 00:00, 08:00, and 16:00 UTC. That is three of 96 daily 15-minute bars, or:

```text
3 / 96 = 0.03125 = 3.125% of daily bars
```

Shorter schedules increase that share. An hourly schedule has 24 nominal events, or 25% of 15-minute opens.

Do not spread one funding charge across the 32 preceding 15-minute bars. Funding is a discrete account event. Also do not read current `lastFundingRate` from `/premiumIndex` and paste it backward: that field is a current snapshot [2].

The funding ledger should contain `symbol`, `fundingTime`, `fundingRate`, associated mark price, source response hash, fetch time, direction, simulated position interval, eligibility decision, nominal value at event, and signed amount. Join by event-time overlap, not by row number.

**Decision:** Historical `/fundingRate` is authoritative for event values; `/premiumIndex` is monitoring only; `/fundingInfo` is a current schedule/cap alert. Apply an adverse-funding convention to boundary-opening bars until fill-level timing is available. Confidence: **High** for endpoint roles, **Medium** for the conservative boundary allocation, because Binance explicitly allows 15-second settlement deviation.

## 12. AggTrades: What The Free Tape Can And Cannot Do

The endpoint is `GET /fapi/v1/aggTrades`. Binance describes it as compressed aggregate market trades: fills occurring within **100 ms** at the same price and with the same taking side are combined [5]. The response carries aggregate trade ID, price, quantity, first and last underlying trade IDs, timestamp, and whether the buyer was the maker [5].

Its REST contract is comparatively expensive:

- Request weight: **20**.
- Default limit: **500**.
- Maximum limit: **1000**.
- `fromId` is inclusive.
- `startTime` and `endTime` are inclusive.
- REST futures history is limited to trades not older than one year.
- When both times are used under the documented contract, their span must be less than one hour.
- Insurance-fund and ADL trades are excluded.
- RPI orders are aggregated without a distinguishing tag [5].

A 400-day request exceeds one year by roughly 35 days in a non-leap 365-day comparison. REST alone therefore cannot guarantee the full stated window. Binance Vision solves this historical-depth problem: CRVUSDT monthly aggTrade archives exist from **2020-09 through 2026-08**, with corresponding `.CHECKSUM` files [25].

The maker flag permits aggressor inference:

```text
buyerIsMaker = false -> buyer was taker -> buyer-initiated volume
buyerIsMaker = true  -> seller was taker -> seller-initiated volume
```

At a 15-minute horizon, the free tape can generate:

- buyer- and seller-initiated volume;
- signed trade imbalance;
- trade count and aggregate-event count;
- VWAP and realized volatility;
- large-print concentration;
- inter-arrival intensity;
- first-to-last trade path;
- impact-conditioned execution diagnostics.

It cannot reconstruct standing depth, queue priority, cancellations, hidden liquidity, book replenishment, or the counterfactual fill of your $100 order. Aggregation also removes some event granularity, and RPI trades have no special tag [5]. These are structural limits, not bugs.

That distinction protects the project from reselling dead OFI. Your internal result says raw OFI at 15 minutes or longer has forecast `R2` approximately zero. Aggressor imbalance is not an excuse to rename the same failed feature. Use aggTrades first for data validation and execution realism: compare kline volume with summed trade quantity, estimate spread-independent impact proxies, identify abnormal activity, and audit whether TP touches happened on meaningful prints rather than isolated extrema.

### Case study: a 15-minute high touched by one tiny print

A kline reports the maximum executed price but not how much traded there [10]. If a TP is labeled hit solely because `high >= TP`, the aggTrade tape can show whether the price was reached by a tiny aggregate print or sustained volume. This does not prove a $100 marketable order would fill at that price, but it identifies fragile touch labels.

### Case study: tape complete, book unknown

A sequence of buyer-initiated prints can coincide with rapidly replenishing ask liquidity. AggTrades show pressure but not the replenishment. Calling that sequence L2 OFI would claim information the endpoint never returns [5].

**Decision:** Adopt checksummed aggTrade archives as an optional validation and execution-diagnostics layer. Reject aggTrades as a substitute for L2 and reject raw 15-minute OFI as an alpha family unless a new, pre-ledgered hypothesis passes all gates. Confidence: **High**.

## 13. Live Collection: REST Polling Versus WebSocket Finalization

Per-minute REST polling is inexpensive relative to backfill but operationally inferior for finalization. A `limit=2` kline request costs one request-weight unit under the kline table [10]. Polling both `1m` and `15m` once per minute costs two units per minute; adding symbol-specific premium index costs one more [2].

The websocket stream is designed for the live state. It publishes updates to the current kline every **250 ms**, supports both 1m and 15m, and exposes `k.x` as the closed indicator [30]. A single connection may listen to multiple streams; Binance documents a 10 incoming-message-per-second control-message limit and a maximum of 1024 streams per connection [32].

For this one-symbol build, use websocket events to observe closure, then use REST to reconcile and repair. The workflow is:

1. Subscribe to `crvusdt@kline_1m` and `crvusdt@kline_15m`.
2. Persist all events or, at minimum, the final event with `k.x=true`.
3. Verify start and close times against the lattice.
4. After a short finality delay, fetch the closed REST row by explicit bounds.
5. Compare websocket final OHLCV and trade IDs with REST.
6. If disconnected, fill the exact missing key range through REST.

Websocket receipt time is not event time. Store both the exchange event time `E` and local monotonic receipt metadata. The bar key remains `k.t`.

The websocket does not eliminate funding ambiguity. Its kline close flag says the bar is final; it does not say whether an account funding transfer occurred before or after a boundary fill. Funding still needs the historical event ledger and conservative sequencing [21].

A polling-only fallback remains valid if it computes the latest fully closed open and excludes the current bar. Do not repeatedly request unspecified "most recent" klines and append the final row; that pattern repeatedly observes the same mutable candle and can create duplicates.

**Decision:** Use WebSocket for low-latency closure notification and REST for authoritative repair. Keep backfill and live-poll budgets in one IP-scoped scheduler. Confidence: **High**.

## 14. Exact Schema And Value Invariants

Each USD-M kline row has twelve ordered fields: open time, open, high, low, close, base volume, close time, quote volume, number of trades, taker-buy base volume, taker-buy quote volume, and ignore [7]. Positional arrays are fragile, so decode immediately into named fields while retaining the raw row.

Required types:

| Field | Internal type | Rule |
|---|---|---|
| `openTime` | int64 | aligned UTC milliseconds, unique primary key |
| `open`, `high`, `low`, `close` | decimal string -> Decimal | positive and finite |
| `volume` | Decimal | nonnegative |
| `closeTime` | int64 | `openTime + Delta - 1` |
| `quoteVolume` | Decimal | nonnegative |
| `numTrades` | integer | nonnegative |
| `takerBuyBaseVolume` | Decimal | between zero and base volume |
| `takerBuyQuoteVolume` | Decimal | between zero and quote volume |
| `ignore` | preserved raw | no strategy use |

OHLC invariants are:

```text
high >= open
high >= close
low <= open
low <= close
high >= low
```

Volume consistency is:

```text
0 <= takerBuyBaseVolume <= volume
0 <= takerBuyQuoteVolume <= quoteVolume
numTrades >= 0 and integral
```

Do not require one bar's close to equal the next bar's open. Crypto trades continuously, but the first execution in a new bucket can differ from the last execution in the previous bucket. Such a difference is a price gap or microstructure transition, not automatically corruption.

Do require exact temporal continuity while the contract status is trading. If one aligned key is absent, record it as missing. Do not synthesize a zero-volume candle unless Binance's formal product contract explicitly requires such synthesis; no such permission appears in the cited FAPI kline contract [10].

The `ignore` field must remain ignored analytically but preserved for schema-change detection. If the row length changes, a field changes type, or Binance populates a previously unused field, fail until the parser version is updated.

`exchangeInfo` should be snapshotted with each run. The CRV record currently reports tick size, lot constraints, status, and asset identities. These are useful for execution simulation but must not be applied retroactively without a dated history. Current filters may differ from historical filters.

**Decision:** Implement strict named-schema decoding with Decimal values and reject all violations before dataframe construction. Confidence: **High**.

## 15. Pin-Down Contract Page For `greens-fetch.py`

### 15.1 Immutable configuration

Every run must begin with a canonical JSON configuration containing:

```json
{
  "venue": "binance",
  "product": "usd-m-perpetual",
  "base_url": "https://fapi.binance.com",
  "symbol": "CRVUSDT",
  "endpoint": "/fapi/v1/klines",
  "intervals": ["1m", "15m"],
  "timestamp_unit": "ms",
  "timezone": "UTC",
  "pagination_limit": 499,
  "start_open_ms": "<aligned integer>",
  "end_open_ms": "<aligned closed integer>",
  "current_bar_policy": "exclude",
  "raw_format_version": 1,
  "parser_version": "<git commit>"
}
```

The official base endpoint is `https://fapi.binance.com`, responses are JSON objects or arrays, data are ascending, and timestamps are milliseconds [12].

### 15.2 Request headers

Send the smallest stable public-market request:

```http
GET /fapi/v1/klines?symbol=CRVUSDT&interval=1m&startTime=...&endTime=...&limit=499 HTTP/1.1
Host: fapi.binance.com
Accept: application/json
Accept-Encoding: gzip
User-Agent: greens-fetch/<version>
```

Do not send trading credentials to public historical-data workers. The general documentation distinguishes signed trade and user-data endpoints, which require API-key and signature machinery [12]; the kline endpoint's own market-data contract specifies only its query parameters [10].

### 15.3 Response evidence

For every attempt, persist:

```text
run_id
page_id
attempt_number
requested_url_and_params
request_started_utc
response_received_utc
http_status
all_response_headers
x_mbx_used_weight_headers
retry_after_if_present
body_sha256
body_byte_count
json_row_count
first_open_ms
last_open_ms
validation_result
```

Binance documents the used-weight response-header pattern and its IP scope [8].

### 15.4 Pagination rules

1. Bounds are mandatory.
2. `S` and `E` are inclusive open times.
3. `endTime` sent for the final desired bar is `E + Delta - 1`.
4. First returned open must equal cursor.
5. Rows must remain in returned order for validation.
6. Every adjacent open difference must equal `Delta`.
7. Next cursor is `lastOpen + Delta`.
8. Empty page before completion is failure.
9. Duplicate open time is failure.
10. A retry with different closed-history bytes is a version conflict, not an overwrite.

### 15.5 Archive rules

1. Prefer monthly ZIPs for finalized months.
2. Download the matching `.CHECKSUM` object.
3. Verify SHA-256 before decompression; Binance gives `sha256sum -c` and `shasum -a 256 -c` examples [7].
4. Store object key, object modified time, checksum text, ZIP hash, and decompressed CSV hash.
5. Never combine daily and monthly objects without a source-precedence manifest.
6. Re-check archive metadata because Binance warns that archives may be updated after discovered issues [7].
7. A changed object creates a new dataset version; it never silently replaces a version used in a published backtest.

### 15.6 Gap rules

For each interval:

```text
expected_count = ((E-S)/Delta)+1
unique_count must equal expected_count
minimum key must equal S
maximum key must equal E
all key deltas must equal Delta
missing set must be empty
extra set must be empty
duplicate count must be zero
```

No interpolation, forward fill, backfill, zero candle, or row deletion is allowed in the raw layer.

### 15.7 1m-to-15m reconciliation

Every 15-minute group must contain exactly 15 one-minute rows. Open, high, low, close, timestamps, and trade count must match exactly; volumes must match under a frozen decimal policy. Comparison is an outer join on `openTime`, never positional.

### 15.8 Funding rules

1. Fetch `/fapi/v1/fundingRate` with explicit bounds.
2. Preserve actual `fundingTime` and associated `markPrice` [4].
3. Do not substitute `/premiumIndex.lastFundingRate` for history [2].
4. Snapshot `/fundingInfo`, but do not treat its current interval as historical [9].
5. Join discrete funding events to simulated position intervals.
6. Apply pessimistic adverse funding to the event-opening bar when fill sequence is unresolved because transaction time can deviate by 15 seconds [21].

### 15.9 AggTrade rules

1. For more than one year, use archives, not the REST endpoint's constrained history [5].
2. Verify archive checksums [25].
3. Validate aggregate IDs and underlying first/last trade-ID ordering.
4. Infer taking side from buyer-maker status, but label the result `trade_imbalance`, not `book_OFI`.
5. Record that insurance/ADL trades are absent and RPI trades are untagged [5].

### 15.10 Atomic commit

Write raw pages and manifests to a staging dataset. Promote only after every page, key set, schema check, archive checksum, cross-resolution check, and funding join passes. The promotion operation must be atomic: readers see either the previous complete dataset or the new complete dataset, never a partially replaced directory.

**Decision:** This page should live beside the fetcher as a machine-tested specification. Every numbered rule needs a unit or integration test. Confidence: **High**.

## 16. Additional G1-G4 Demands

Because the current definitions of your G1-G4 gates were not supplied, the following is a precise additional contract rather than a claim about what those gates already do.

### G1: Provenance And Transport

G1 must require:

- exact endpoint, host, product, symbol, interval, bounds, and limit;
- parser and code commit;
- all attempts, including failures;
- HTTP status and complete response headers;
- authoritative used-weight header;
- `Retry-After` handling on throttle responses;
- raw-body SHA-256 and byte count;
- archive checksum verification;
- no credentials in public-data logs;
- immutable version ID for every upstream object.

A G1 failure stops the run. A successful retry does not erase the failed attempt. Binance's documented 429/418 behavior makes this essential [8].

### G2: Temporal And Schema Integrity

G2 must require:

- twelve fields per kline row [7];
- integer millisecond timestamps [12];
- open-time modulo interval equals zero;
- exact close-time identity;
- strict raw ordering;
- no missing, extra, or duplicate keys;
- no current mutable bar;
- valid OHLC and volume inequalities;
- Decimal parsing without float round trips;
- exact expected row count;
- explicit source conflict when archive and REST differ.

A single failure quarantines the complete run, not merely the row.

### G3: Cross-Source And Cross-Resolution Reconciliation

G3 must require:

- each 15-minute bar has exactly 15 one-minute members;
- exact keyed equality for timestamps and OHLC;
- exact trade-count equality;
- documented fixed decimal tolerance for aggregate volumes;
- a full outer-join report, not only a match percentage;
- archive-versus-REST overlap comparison;
- optional aggTrade-versus-kline volume reconciliation;
- dataset-version pinning after Binance archive updates.

The old **34%** result would fail immediately because the gate exposes whether the problem is keys, membership, or values.

### G4: Label, Economics, And Research Lineage

G4 must require:

- first 1-minute open equals 15-minute entry open;
- TP path uses only the 15 constituent minutes;
- no data after bar close affects the label;
- ambiguous within-minute order uses the stated pessimistic rule;
- force exit uses the final eligible price convention, explicitly named;
- every played bar pays the **0.06%** modeled round trip;
- funding is event-based and direction-signed;
- play rate, hit rate, and all-bar green rate are separately stored;
- oracle ceiling formula and denominator reconcile;
- every model, feature family, hyperparameter neighbor, and rerun enters the trial ledger before results are viewed;
- dead OFI, Williams %R, and five-minute pattern families cannot re-enter under aliases without a new preregistered hypothesis;
- walk-forward fold membership is generated only after the final clean key set is frozen.

The gate should also block the old one-hour lane's **14,408 unledgered historical looks** from being treated as a clean multiple-testing universe. DSR is specifically intended to correct performance inflation from selection under multiple testing and non-normal returns [28], but it cannot reconstruct an unknown trial history.

### Why "corrupt can never pass" needs a boundary

These gates can make every defined contract violation fail. They cannot prove that Binance's upstream economic record is true if Binance publishes the same wrong values through REST, archive, checksum, and both timeframes. A checksum proves identity to a published object, not market truth. The TRX archive issue shows that publication defects occur and may later be fixed [16].

The strongest feasible assurance is three-way reconciliation: native 1m, native 15m, and aggTrades. If all three agree, a client-side corruption is extremely unlikely. A perfectly consistent upstream error remains possible and must be covered by dataset versioning and later correction handling.

**Decision:** Add all four gates before any feature generation. Define "cannot pass" as "cannot pass while violating this explicit contract," not as a claim of omniscience about Binance's matching engine. Confidence: **High** for client corruption detection; **Medium** for independent upstream assurance.

## 17. Execution Labels And The $100 Paper Contract

The target strategy enters at a 15-minute open, exits at an intrabar TP if reached, otherwise exits at bar close, and never carries across bars. That is a strict finite-horizon label, not a conventional next-bar return.

The entry reference should be native 15-minute `open` and must equal the first one-minute `open` after reconciliation. The force-exit reference should be native 15-minute `close` and equal minute 14's close. Both values are in the Binance kline schema [10].

A long TP at price `P_entry x (1+t)` is reachable if a constituent minute's high reaches it. A short TP at `P_entry x (1-t)` is reachable if a constituent minute's low reaches it. The first minute that reaches the threshold determines the exit minute. Because one-minute OHLC does not reveal the sequence of prices within that minute, any strategy with multiple barriers must apply the pessimistic tie-break. AggTrades can refine sequence when complete, but a mixed label regime must be avoided unless every bar receives equivalent treatment.

The $100 notional makes percentage and cent P&L easy to audit:

| Net return per played bar | Net dollars at $100 | Gross return needed after 0.06% cost |
|---:|---:|---:|
| 0.02% | $0.02 | 0.08% |
| 0.03% | $0.03 | 0.09% |
| 0.04% | $0.04 | 0.10% |
| 0.05% | $0.05 | 0.11% |

The venue demo's observed commission range of **0.011% to 0.02% per side** should be logged but not allowed to lower the research floor after observing performance. A strategy that survives 0.06% can later be stress-tested at observed fees. A strategy that only survives by choosing 0.011% after the fact is fee-overfit.

The **64.4%** range-qualified share should be labeled `range_ge_0p6_share`, not `winnable`. A bar with a 0.6% high-low range may never travel the required distance from its open in the predicted direction. It may also hit the adverse side first. The labels should include `long_mfe_from_open`, `short_mfe_from_open`, first TP minute, force-exit return, cost, funding event, and final signed net return.

Play rate and hit rate must use frozen definitions:

```text
eligible bars = all clean closed 15m bars in evaluation window
played bars = bars on which the model acts
winning bars = played bars with net return > 0
play_rate = played / eligible
hit_rate = winning / played
green_rate = winning / eligible = play_rate x hit_rate
```

A no-trade bar is not green. A force-exit gain is green only after all costs and funding. A TP touch is not green if modeled slippage and fees make net P&L nonpositive.

**Decision:** Rename ambiguous internal metrics, store all denominators, and make each bar's label auditable from its 15 one-minute children plus discrete funding events. Confidence: **High**.

## 18. Statistical Promotion After Data Promotion

Your stated bar is at least **10 positive folds out of 11**, sign-test `p <= 0.05`, paired `t > 2.228` at 10 degrees of freedom, neighbor plateau within 20%, PBO-style `<= 5%`, and a complete trial ledger for DSR/SPA.

The exact sign-test arithmetic under independent fair signs is stronger than 0.05:

```text
P(X >= 10 | n=11, p=0.5)
= [C(11,10) + C(11,11)] / 2^11
= (11 + 1) / 2048
= 12 / 2048
= 0.005859375 one-sided
```

A symmetric two-sided value is `2 x 0.005859375 = 0.01171875`. Both are below 0.05. Independence is the important caveat: adjacent walk-forward folds can share training data, market regimes, and hyperparameter choices.

For a paired t-test, 11 paired fold differences imply `df = 11 - 1 = 10`. NIST says a two-sided 5% test uses the `1 - alpha/2 = 0.975` column and rejects when the absolute statistic exceeds the corresponding `t` critical value [27]. Your supplied threshold **2.228** is the conventional df-10 value under that rule. The test still relies on the distribution of fold differences; eleven observations provide limited robustness to one extreme fold.

PBO and DSR address different problems. PBO/CSCV estimates the risk that an in-sample winner fails out of sample across strategy configurations [26]. DSR corrects Sharpe inflation caused by multiple testing and non-normal returns [28]. SPA compares predictive alternatives while being less sensitive than the original reality check to poor and irrelevant alternatives [24]. None works honestly if failed trials are omitted.

The plateau rule should be defined before results:

```text
neighbor performance >= 80% of selected configuration performance
```

But specify whether "performance" is mean net return, t-statistic, Sharpe, or another metric; whether negative values are possible; and which dimensions define a neighbor. A 20% relative band around a near-zero result can be meaningless.

The trial ledger needs:

- immutable trial ID and timestamp;
- code and dataset hashes;
- complete parameter vector;
- feature family lineage;
- hypothesis declared before run;
- all fold outcomes;
- selection metric;
- whether the result informed later trials;
- parent trial IDs;
- failed and aborted runs;
- data-gate version.

The old one-hour lane's **14,408 historical looks** are not recoverable as a precise DSR/SPA universe if they were unledgered. Treat that research lineage as contaminated prior exploration. The new 15-minute lane can start clean only if the ledger begins before the first result is viewed.

**Decision:** Keep the numerical promotion bar, but sequence it after G1-G4. Add dependence-aware sensitivity analysis and define the plateau metric and neighbor graph before running. Confidence: **High** that the ledger is necessary; **Medium** that the exact thresholds alone control false discovery under dependent folds.

## 19. Failure Scenarios And Required Responses

| Scenario | Detection | Required response | Can run continue? |
|---|---|---|---|
| One archive checksum fails | SHA-256 mismatch | Delete staging object, re-download, retain failure log | No until verified |
| Checksum passes but minute missing | Key lattice and 15m group count | Quarantine source version, fetch REST/daily alternate | No promotion |
| Boundary duplicate | Duplicate open key or first row before cursor | Preserve raw pages, fail pagination test | No |
| Current candle included | End beyond latest closed open or websocket `x=false` | Remove entire run and refetch with fixed cutoff | No silent row drop |
| 429 received | Status and `Retry-After` | Stop workers, wait, lower concurrency | Later |
| 418 received | Status | Abort and operator review | No |
| 5xx during closed-history page | Status/body | Bounded identical retry with backoff | Only after validated retry |
| Retry body differs | Hash conflict | Version both, reconcile | No |
| Archive object later changes | Metadata/checksum change | New dataset version and regression rerun | Old results remain pinned |
| 1m-to-15m OHLC mismatch | Cross-resolution gate | Re-fetch both paths and aggTrades if needed | No |
| Volume differs by tiny decimal | Decimal diagnostic | Apply only frozen precision policy | Maybe, if pre-authorized |
| `onboardDate` changes | exchangeInfo snapshot diff | Do not rewrite history; compare first kline | Yes after review |
| Funding interval changes | Actual history plus current fundingInfo | Use actual events; alert schedule monitor | Yes |
| TP and adverse barrier inside same minute | Label ambiguity | Pessimistic tie-break | Yes |
| Funding event and entry share boundary | 15-second uncertainty | Charge adverse funding absent fill proof | Yes |
| Old 34% file accidentally loaded | Dataset hash denylist and G3 | Hard reject | No |
| OFI family reintroduced under new name | Feature lineage | Reject unless preregistered as genuinely distinct | No promotion |

### Failure case: corrected archive after research publication

Binance warns that archived files may be updated after newly discovered issues [7], and the TRX issue shows a missing futures archive date later marked fixed [16]. If a CRV object changes, the old backtest is not automatically false, but it belongs to the old dataset hash. Re-run G1-G4 and quantify label and outcome changes before accepting the new version.

### Failure case: rate limiter appears locally safe

A process schedules 1800 weight in a minute, below its 1920 internal ceiling. Another CGNAT subscriber consumes 500. Binance sees 2300, leaving only 100 before the 2400 limit. The next 1500-bar request costs 10 and may still fit, but concurrency can cross the threshold. The response header, not local estimates, is the feedback signal [8].

### Failure case: impressive statistics on corrupt folds

A duplicated row near the beginning shifts feature and label alignment. The strategy may still produce 10 positive folds, a high t-statistic, and a low PBO estimate because every trial shares the same corruption. Statistical consistency is not evidence of temporal correctness. That is why fold construction must wait until the clean dataset hash is frozen.

**Decision:** Implement each table row as an automated fault-injection test. Confidence: **High** that these tests cover the failure modes evidenced in the docs and your old corruption; **Medium** that they cover every future API change.

## 20. The Top Three Ways These Conclusions Could Be Wrong

### 1. Binance could be consistently wrong across every checked source

The proposed three-way checks compare representations derived from Binance itself. REST klines, archive klines, and aggTrades may share upstream processing. A consistent upstream error could pass checksums and cross-resolution aggregation. Binance's archive revision warning and the fixed missing-file report show that published history is not immutable [7][16].

**Mitigation:** Version every source; monitor object changes; retain raw websocket observations prospectively; optionally compare aggregate prices and volumes with an independent institutional vendor. **Residual confidence:** Medium-high for detecting client corruption, not absolute market truth.

### 2. Funding and intraminute execution could be sequenced differently from the conservative simulator

Binance states that funding transaction time can deviate by 15 seconds and that a position opened at 08:00:05 may still be liable [21]. One-minute OHLC also omits within-minute event order. The pessimistic rule avoids optimistic bias but can understate a real system's result and can misclassify exact boundary cases.

**Mitigation:** Capture demo fill timestamps, account funding ledger events, aggTrades, and websocket events. Replace pessimistic assumptions only when the complete event sequence is available. **Residual confidence:** Medium.

### 3. The internal performance invariants may use incompatible denominators

The supplied **49.6% per day**, **0.345% per bar**, approximate **0.3% bug ceiling**, **2% oracle capture**, **64.4% winnable share**, and **5 sure bars/day** cannot all be combined under one simple 96-bar-per-day denominator. This may be a documentation issue rather than a simulator bug, but until resolved the oracle cannot be a reliable corruption sentinel.

**Mitigation:** Recompute every internal metric from a bar-level ledger, publish numerator and denominator, and make the reconciliation a G4 prerequisite. **Residual confidence:** High that clarification is necessary; low confidence about which figure is misdefined.

**Decision-ready insight:** The strongest challenge to this report is not a missing Binance endpoint. It is epistemic independence: exchange-derived sources are correlated, bar data are temporally coarse, and the internal benchmark definitions currently conflict. The contract should make those limits visible rather than promising impossible certainty.

## 21. Synthesis: Mechanism, Scope, Trade-Offs, And Evidence

| Component | Mechanism | Scope | Main trade-off | Evidence strength | Required use |
|---|---|---|---|---|---|
| Native 1m klines | Exchange OHLCV buckets | Path reconstruction | Loses intraminute order | High contract confidence [10] | Mandatory |
| Native 15m klines | Exchange OHLCV buckets | Entry/exit lane | Cannot validate itself | High [10] | Mandatory |
| Vision archives | Packaged historical files plus checksums | Completed months | Can be revised or omit an object | High availability, medium immutability [7] | Default backfill |
| FAPI REST | Explicit bounded pages | Current tail and repair | IP weight and current-bar risk | High [10] | Tail/reconciliation |
| Kline WebSocket | 250ms current updates and close flag | Live finalization | Disconnect and event-stream operations | High [30] | Live notification |
| Funding history | Settled event rows | Historical funding | Separate quota and timing ambiguity | High [4][21] | Mandatory cost correction |
| Premium index | Current last/next snapshot | Monitoring | Not historical | High [2] | Monitoring only |
| Funding info | Current adjusted interval/caps | Schedule alert | Not interval history | High [9] | Monitoring only |
| AggTrades | 100ms same-price/same-side trade aggregates | Tape diagnostics | No L2, weight 20, one-year REST horizon | High [5] | Optional validation |
| Statistical gates | Fold consistency and multiple-test controls | Model promotion | Cannot repair bad data | High conceptual support [28][26] | After data gates |

The major tension is efficiency versus assurance. Maximum `limit=1500` minimizes calls but consumes **4100** weight for both requested lanes. `limit=499` lowers that to **2464** but increases calls. Archives are cheaper still for completed months, yet archives can be revised and have had missing objects. The correct architecture combines them: archive for bulk, REST for an overlap and tail, websocket for prospective closure, and aggTrades for selected semantic audits.

A second tension is exactness versus pessimism. Exact millisecond timestamps and deterministic key lattices are available, so there is no reason to be approximate about bars. Intraminute path and boundary funding order are not available from klines, so exact-looking simulation there would be false. The build should be exact where the data are exact and explicitly conservative where they are not.

A third tension is high hit rate versus economic coverage. Your identity `green-rate = play-rate x hit-rate` correctly exposes selective abstention. A five-bar perfect system produces only **5.2083%** all-bar green rate. The 64.4% ex-post range-qualified share is a different population. Reporting all three metrics prevents a selective classifier from advertising hit rate as opportunity capture.

A fourth tension is first-party authority versus source independence. Binance is authoritative for its own contract and settlement records, but REST, archive, and websocket are not fully independent observations of economic truth. Checksums and cross-resolution comparison provide strong engineering assurance, not philosophical certainty.

The non-obvious conclusion is that the 1-minute lane is more valuable as an integrity witness than as a feature source. Its first duty is to prove each 15-minute bar and TP path. Only after it passes that duty should it produce volatility, path, or tape features. This ordering directly prevents a corrupt high-resolution feed from creating apparently sophisticated alpha.

**Decision:** Build a layered evidence system, not one downloader: archive bulk layer, FAPI repair layer, websocket finalization layer, funding event layer, and optional aggTrade audit layer. Make the native 1m-to-15m identity the central invariant.

## 22. Final VERDICT

### Adopt - High confidence

1. **Adopt `openTime` as the only bar key.** Enforce UTC-aware millisecond parsing, `openTime % Delta == 0`, and exact `closeTime = openTime + Delta - 1` [14][10].

2. **Adopt archive-first ingestion for completed months.** CRVUSDT has sufficient 1m and 15m depth from September 2020 onward [15][29]. Verify every `.CHECKSUM`, store hashes, and version later upstream revisions [7].

3. **Adopt explicit, bounded REST pagination.** Use aligned inclusive open bounds, `endTime=E+Delta-1`, and `next_cursor=lastOpen+Delta`. Never omit bounds, append an unclosed final row, sort before validation, or silently deduplicate.

4. **Adopt `limit=499` as the default weight-efficient REST page size.** It costs 2 weight and gives 249.5 bars per weight, versus 150 bars per weight at 1500 [10]. Allow a larger limit only under a header-driven scheduler.

5. **Adopt authoritative response-header throttling.** Parse all `X-MBX-USED-WEIGHT-*` headers, honor `Retry-After`, and treat 429 as a global process pause and 418 as a fatal operator event [8][19].

6. **Adopt a CGNAT safety reserve.** Target no more than 80% of the observed 2400/minute limit, because IP quota is shared and API keys do not isolate it [8][17][18].

7. **Adopt 100% cross-resolution reconciliation.** Every native 15-minute bar must equal the deterministic aggregation of exactly 15 one-minute bars. One mismatch fails promotion.

8. **Adopt websocket close notification plus REST repair.** Use `k.x=true` and the 250ms stream for live closure, but reconcile finalized values through REST [30].

9. **Adopt event-based funding.** Use historical `/fundingRate` rows, current `/premiumIndex` only for monitoring, and `/fundingInfo` only as a current-adjustment signal [4][9][2].

10. **Adopt pessimistic funding at boundary opens.** Binance's 15-second settlement deviation makes a bar-only exact sequence unknowable [21].

11. **Adopt aggTrade archives for selected audits.** Use them for aggressor-side tape and execution fragility, not L2 reconstruction [5][25].

12. **Adopt G1-G4 before folds.** Freeze the clean dataset hash before labels, features, or walk-forward assignment.

13. **Adopt the complete trial ledger from birth.** DSR, PBO, and SPA all lose meaning when failed or exploratory alternatives disappear from the universe [24][28][26].

### Reject - High confidence

1. **Reject the old positionally corrupt files.** A **34%** positional match is not a usable partial pass.

2. **Reject positional joins.** All joins must be keyed outer joins on `openTime`.

3. **Reject local-time and DST adjustment.** Binance's clock is UTC [10].

4. **Reject silent gap filling, deduplication, re-sorting, or current-bar deletion after the fact.** These operations erase evidence.

5. **Reject an all-at-once 384-call, limit-1500 burst.** It costs **3840**, exceeding the **2400/minute** IP allowance by **1440**.

6. **Reject current `lastFundingRate` as historical funding.** It is a snapshot field [2].

7. **Reject fixed eight-hour event generation.** Eight hours is the default, not a universal historical law [21].

8. **Reject aggTrades as L2 or raw OFI.** The endpoint has no depth, queue, or cancellation state [5].

9. **Reject the dead feature families.** Do not resell raw 15m+ OFI, one-hour `wr14`, or the five-minute pattern families under renamed wrappers.

10. **Reject green-rate reporting without play and hit rates.** A five-play perfect day is **5.2083%**, not 64.4%, under the supplied all-bar identity.

11. **Reject statistical promotion on a failed data contract.** A high t-statistic cannot certify the clock.

### Must be resolved before promotion - confidence varies

1. **Oracle denominator and arithmetic - High confidence that unresolved.** Reconcile **49.6%/day**, **0.345%/bar**, and the approximate **0.3% bug ceiling**. Current arithmetic does not permit all three under 96 bars/day.

2. **Meaning of "winnable" - High confidence that unresolved.** Separate high-low range qualification from open-anchored, direction-specific, after-cost reachability.

3. **Five sure bars versus 64.4% ceiling - High confidence that definitions differ.** Record separate populations and denominators.

4. **Exact root cause of the old 34% corruption - Unknown.** The leading causes are pagination, indexing, source overlap, or current-bar contamination. There is no evidence here of systematic shifted FAPI bars.

5. **Historical CRV funding schedule changes - Medium uncertainty.** Derive them from actual history; current `fundingInfo` is not a historical schedule [9].

6. **Intraminute TP sequence - Medium uncertainty.** One-minute OHLC cannot reveal path order. Preserve the pessimistic rule unless aggTrade-level reconstruction is complete for every evaluated bar.

7. **Demo commission inconsistency - Medium uncertainty.** Continue modeling **0.02% per side plus 0.01% slippage** until account-level evidence supports a stable lower schedule.

8. **Upstream market truth - Irreducible uncertainty.** Three-way Binance reconciliation is strong but not independent.

### Release criterion

`greens-fetch.py` may mark a dataset `PROMOTABLE` only when all of the following are true:

```text
G1 transport/provenance: PASS
G2 time/schema/key lattice: PASS
G3 1m/native-15m reconciliation: PASS at 100%
G4 labels/costs/funding/research lineage: PASS
archive checksums: PASS
missing keys: 0
extra keys: 0
duplicate keys: 0
mutable current bars: 0
unresolved source conflicts: 0
oracle arithmetic reconciliation: PASS
trial ledger started before first model result: TRUE
```

Then, and only then, apply the model-promotion bar of at least **10/11 positive folds**, paired `t > 2.228`, a predeclared neighbor plateau within 20%, PBO-style `<= 5%`, and ledger-aware DSR/SPA. The sign-test tail for 10 or 11 positives is **0.005859375 one-sided** or **0.01171875 two-sided**, assuming independent fair signs.

**Overall verdict:** **BUILD, but only as a fail-closed, archive-first, openTime-keyed evidence pipeline.** Historical depth is not the blocker. Rate limits are manageable. Funding is mappable with a conservative boundary rule. AggTrades add useful tape diagnostics but not L2. The immediate blockers are the old data's failed cross-resolution integrity and the unreconciled oracle/green-rate definitions. Overall confidence: **High** on the Binance clock, depth, weight, checksum, and endpoint contracts; **Medium** on attribution of the old 34% failure and conservative funding allocation; **Low** on the present internal oracle denominator until its ledger is rebuilt.

## References

1. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
2. *Mark Price | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Mark-Price
3. *Binance Data Collection*. https://data.binance.vision/?prefix=data%2Ffutures%2Fum%2Fmonthly%2Fklines%2FCRVUSDT%2F1m%2F
4. *Get Funding Rate History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History
5. *Compressed Aggregate Trades List | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Compressed-Aggregate-Trades-List
6. *Binance Data Collection*. https://data.binance.vision/?prefix=data/futures/um/monthly/klines/CRVUSDT/15m/
7. *GitHub - binance/binance-public-data: Details on how to get Binance public data · GitHub*. https://github.com/binance/binance-public-data
8. *General Info | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/general-info
9. *Market Data - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-Info
10. *Market Data - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Exchange-Information
11. *Issues · binance/binance-public-data · GitHub*. https://github.com/binance/binance-public-data/issues
12. *General Info | Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/general-info
13. *Binance Futures Rate Limits – VIP Tiers, Sub-Accounts & Volume Share | Binance Futures rate limit,Futures order limit,Special rate limit,VIP rate limit*. https://www.binance.com/en/support/faq/detail/281596e222414cdd9051664ea621cdc3
14. *Klines and Historical Data | ccxt/go-binance | DeepWiki*. https://deepwiki.com/ccxt/go-binance/9.4-klines-and-historical-data
15.(https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=%2F%26prefix=data%2Ffutures%2Fum%2Fmonthly%2Fklines%2FCRVUSDT%2F1m%2F)
16. *【MISSING KLINE】 · Issue #290 · binance/binance-public-data · GitHub*. https://github.com/binance/binance-public-data/issues/290
17. *fapi.binance.com*. https://fapi.binance.com/fapi/v1/exchangeInfo
18. *Carrier-grade NAT (CGN) and Its Implications for IPv4 Exhaustion*. https://interlir.com/2024/10/30/carrier-grade-nat-cgn-and-its-implications-for-ipv4-exhaustion
19. *LIMITS | Binance Open Platform*. https://developers.binance.com/docs/binance-spot-api-docs/rest-api/limits
20. *onboardDate of /fapi/v1/exchangeInfo - API / Futures API - Binance Developer Community*. https://dev.binance.vision/t/onboarddate-of-fapi-v1-exchangeinfo/16191
21. *Introduction to Binance Futures Funding Rates | Binance Futures,What is funding rate,Binance Futures Funding Rates*. https://www.binance.com/en/support/faq/detail/360033525031
22. *Binance Developer Docs*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/websocket-market-streams/Kline-Candlestick-Streams
23. *pandas.DataFrame.resample — pandas 3.0.5 documentation*. https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.resample.html
24. *A Test for Superior Predictive Ability - JSTOR*. https://www.jstor.org/stable/27638834
25.(https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=%2F&prefix=data%2Ffutures%2Fum%2Fmonthly%2FaggTrades%2FCRVUSDT%2F)
26. *THE PROBABILITY OF BACKTEST OVERFITTING - David H. Bailey*. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
27. *1.3.6.7.2. Critical Values of the Student's-t Distribution*. https://www.itl.nist.gov/div898/handbook/eda/section3/eda3672.htm
28. *The Deflated Sharpe Ratio: Correcting for Selection ... - SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
29.(https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=%2F&prefix=data%2Ffutures%2Fum%2Fmonthly%2Fklines%2FCRVUSDT%2F15m%2F)
30. *Kline Candlestick Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Kline-Candlestick-Streams
31. *UTC: Coordinated Universal Time*. https://www.timeanddate.com/time/aboututc.html
32. *Websocket Market Streams - Binance*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/websocket-market-streams
