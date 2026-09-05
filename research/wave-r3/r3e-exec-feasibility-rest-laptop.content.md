# Can a Home REST Bot Capture 2-5 bps?

## Executive Summary

- **Executable But Not Yet Faithfully Modeled**: The proposed CRVUSDT lane is operationally executable on a CachyOS home laptop over a residential CGNAT connection because it needs only a few REST calls around each 15-minute boundary, not colocated high-frequency infrastructure. The harder issue is benchmark fidelity: an entry filled at open+45 seconds and an exit initiated at close-30 seconds trade only **825 of the nominal 900 seconds**, or **91.67%** of the modeled bar. The system may be reliable enough to send orders while still being too late to claim the bar-open-to-bar-close return. -> **Adopt the stack for demo/shadow execution, but reject bar-open and bar-close prices as executable fills.**

- **Economics Are Much Tighter Than the 0.849% Range Suggests**: Your modeled round-trip floor is **0.06% = 6 bps = $0.06 per $100 played bar**. Earning the stated **+0.02% to +0.05% net** therefore requires **0.08% to 0.11% gross**, or **8 to 11 bps**, before costs. That consumes **9.42% to 12.96%** of the observed **0.849%** average high-low range. Range is not capturable return, so the fact that **64.4%** of bars range at least **0.6%** is encouraging but does not establish execution feasibility. -> **Retain the target only if it survives replay from actual fill timestamps and prices.**

- **The 2% Oracle Heuristic Misses the Honest Target**: Applying your stated real-system realization rate to the fee- and funding-corrected oracle gives **0.345% x 2% = 0.0069% = 0.69 bp = $0.0069 per $100 bar**. Your **2-5 bp** net target is therefore **2.90x to 7.25x** this heuristic realization and represents **5.80% to 14.49%** of the full oracle, not 2%. -> **Reject any promotion argument that invokes the 0.345% oracle without also explaining why this model can capture 5.8%-14.5% of it.**

- **A 45-Second Entry Gap Is Target-Sized Noise**: Using your **0.849%** average 15-minute range and a transparent Brownian expected-range approximation produces an expected absolute 45-second move of about **0.0949% = 9.49 bps**. Two published one-minute BTC/ETH estimates produce approximately **8.07-8.44 bps**, while another four-asset study implies **10.65-23.18 bps** depending on the asset proxy [15][21]. Even the low proxy equals **161%-404%** of a 2-5 bp target. This is not automatically a negative expected return: absent signal decay, signed drift can average near zero. It is nevertheless a large model-to-fill discrepancy and a source of missed TP touches, changed fill selection, and wider outcome variance. -> **Measure it as implementation shortfall rather than subtracting 8-10 bps mechanically from every trade.**

- **No Defensible Published Binance Kline-Flush Distribution Was Found**: Binance documents that USD-M klines are identified by open time, include open and close timestamps, and return the most recent klines when times are omitted [82]. Binance also says its API system is asynchronous and some response delay is expected [10]. It does not publish a p50/p95 distribution for how quickly a new 15-minute bucket becomes visible through `/fapi/v1/klines`. The documented two-second futures WebSocket kline update cadence does not establish a REST boundary-flush SLA [37]. -> **Mark the exact time-to-first-correct-REST-update as UNKNOWN and instrument it on the same home route and Demo/production endpoints you actually use.**

- **Geography Is Secondary to the Deliberate 12-45 Second Delay, For Now**: Public regional measurements are heterogeneous, non-SLA, and often spot/ticker rather than USD-M order tests. Examples include one-shot REST times of **62 ms Tokyo, 129 ms Hong Kong, and 252 ms Singapore** [24], and indicative ticker round trips of about **23 ms Tokyo through 424 ms N. Virginia** [41]. A larger experiment sent roughly **4,000 limit orders and 200 market orders per regional bot** and ranked Osaka, Seoul, and Tokyo favorably, but its accessible text does not expose fapi p50/p95 numbers [22]. -> **Do not buy a VPS to save 100-300 ms while intentionally waiting 12-45 seconds; first remove scheduler and cold-session delay and measure your own p95/p99.**

- **CGNAT Is Not a Quantified Execution Tax**: The research supports CGNAT as shared-address and inbound-reachability infrastructure, but it did not produce a credible universal number of milliseconds that CGNAT adds to outbound HTTPS. Home broadband itself is variable: an FCC panel measured median idle latency of **7-34 ms**, technology-dependent ranges, and nonzero packet loss, while explicitly not isolating Wi-Fi from wired access [79]. -> **Reject an invented 'CGNAT penalty'; measure DNS, connect, TLS, request, acknowledgement, and loss/retry components separately. Use Ethernet before attributing delays to NAT.**

- **Limit-Only Cannot Guarantee 'Never Across Bars'**: A limit submitted at close-30 seconds can rest, partially fill, be rejected, or remain unresolved through a timeout. Binance warns that some timeout responses leave execution status UNKNOWN and must not be treated as failures [61]. A deterministic no-carry rule therefore requires a reconciliation state machine and a final reduce-only marketable/market action before the boundary, not merely a passive limit at T-30. -> **Reject limit-only force exit as logically inconsistent with the hard no-overnight-bar constraint.**

- **Predictable Close Predation Is Unproven For Ordinary Quarter Hours**: Equity closing auctions provide a useful mechanism analogue: closing imbalances can predict very short-horizon returns, and one study estimates an average **17.7 bp** impact for a 1% ADV closing-auction trade, with some reversal by the next open [28]. But Binance's ordinary 15-minute boundary is a continuous-market timestamp, not an auction, and your **$100** order is immaterial market impact. Funding boundaries are special: Binance lists standard 8-hour settlements at **00:00, 08:00, and 16:00 UTC**, with 4-hour and conditional 1-hour schedules also possible [54]. -> **Reject the claim that 'the market eats every 15-minute force exit'; separately stratify funding and non-funding closes.**

- **The Highest-Leverage Change Is A Resident, Warm, Reconciliating Process**: Replace cron-spawned trading with a continuously running systemd service using a persistent HTTP session, a monotonic deadline loop, explicit server-time offset checks, and deterministic client order IDs. `OnCalendar` is wall-clock based, systemd timer accuracy defaults to **one minute** unless overridden, suspended calendar timers catch up after resume, and an already-active service is not started again [81]. Those defaults are dangerous for a 15-minute lane. -> **Adopt systemd for supervision, but put boundary timing inside the resident process; disable stale catch-up entries and inhibit suspend while armed.**

- **Final Decision**: **ADOPT** the exact home REST stack for Demo and execution-shadow validation, confidence **90%**. **REJECT** live promotion and any backtest using nominal bar open/close fills today, confidence **95%**. **UNKNOWN** whether the strategy itself can earn **+0.02%-0.05% net per played bar**, confidence that it remains unknown **98%**, because the current inputs do not contain CRV-specific distributions of first-update lag, open+45-second drift, passive-limit fill selection, close-lag, or home-route p95/p99. The decisive experiment is a complete bar ledger, not another abstract backtest.

## 1. Decision Frame: Your Exact System, Not An Abstract Bot

The object being evaluated is narrow. It is one **CRVUSDT perpetual-futures 15-minute lane**. A selected bar receives about **$100 notional**. The intended label is enter at the bar open, take profit if touched inside the bar, otherwise force-exit at the bar close, and never carry a position into the next bar. Execution currently occurs on Binance Demo futures from a **CachyOS home Linux laptop**, through a residential connection behind **CGNAT**. Market information and orders use REST only. There is no WebSocket, no continuously captured book, and no streaming status channel. The old cron schedule runs every ten minutes; the proposed schedule aligns to each quarter hour and waits **+12 seconds** for settlement. Actual entry may be posted **10-60 seconds after open**, with **+45 seconds** used as the central lateness case. A limit exit is posted at **close-30 seconds**.

Those details divide feasibility into four separate questions that should not be collapsed into one yes/no answer:

| Feasibility layer | Exact question | Present answer |
|---|---|---|
| Mechanical reachability | Can the laptop usually send a small number of signed REST requests within a 15-minute period? | **Yes** |
| Rule fidelity | Can a late limit entry and T-30 limit exit guarantee open-to-close exposure with no cross-bar carry? | **No** |
| Model fidelity | Can historical bar-open/bar-close and OHLC TP labels represent the fills this process receives? | **Not without correction** |
| Economic feasibility | Does corrected execution retain +2 to +5 bps net per played bar? | **Unknown** |

This separation matters. A script can run flawlessly and still trade the wrong interval. Conversely, a home route can occasionally take 200 ms longer than a Tokyo route without materially changing a process that intentionally waits 12 or 45 seconds. The relevant baseline is not colocated high-frequency market making. It is whether the complete implementation shortfall is small and stable relative to a **2-5 bp net target**.

The available data are useful but uneven. You have or are pulling **400 days of 1-minute and 15-minute fapi klines**, public aggregate trades, funding history, and open-interest history. Those sources can reconstruct clock-time returns, estimate first-minute movement, identify funding strata, and create trade-based approximations to TP timing. They cannot reconstruct historical queue position or the depth consumed by a marketable order. You have **22 days of older trades tape with holes**, plus an L2/trades recorder from another project, but no current continuous capture. Therefore:

1. The 400-day klines are suitable for feature research and coarse timing sensitivity.
2. Aggregate trades are suitable for event-time paths and whether a quoted trade price occurred.
3. Neither source proves that a passive limit would have filled.
4. The 22-day tape can be a pilot, not the primary execution estimate, unless its holes and regime mismatch are modeled.
5. Demo fills can validate code paths but cannot be assumed to reproduce production queueing, commission, or adverse selection.

Binance's kline documentation reinforces the distinction between an exchange bar and an executable path. Klines are uniquely identified by open time; the response has open and close timestamps; and the latest klines are returned when explicit times are absent [82]. Those properties define accounting buckets. They do not promise that the bucket open is still tradable twelve or forty-five seconds later, and they do not tell whether the reported high occurred before or after the reported low.

The central verdict will therefore use three labels throughout:

- **Adopt** means suitable now for Demo, measurement, or a safety mechanism.
- **Reject** means inconsistent with the stated rule or unsupported by available evidence.
- **Unknown** means the needed CRVUSDT or route-specific distribution has not been measured; it does not mean likely good or likely bad.

**Section decision:** Adopt the stack as an execution laboratory. Reject the premise that successfully sending REST orders proves the open-to-close strategy is executable as modeled.

## 2. Exact Economics: Six Cost bps Versus Two To Five Net bps

### 2.1 Convert every supplied percentage into the same unit

One basis point is 0.01%. Your per-side model is:

1. Taker fee: **0.02% = 2 bps**.
2. Slippage: **0.01% = 1 bp**.
3. One executed side: **0.02% + 0.01% = 0.03% = 3 bps**.
4. Entry plus exit: **2 x 0.03% = 0.06% = 6 bps**.
5. On **$100 notional**, cost is **$100 x 0.0006 = $0.06**.

Your honest target is net, not gross:

- Low target: **0.02% = 2 bps = $0.02 per $100 played bar**.
- High target: **0.05% = 5 bps = $0.05 per $100 played bar**.

The strategy must first repay the 6-bp cost floor. Required gross edge is therefore:

- Low case: **6 bps cost + 2 bps net = 8 bps gross = 0.08% = $0.08**.
- High case: **6 bps cost + 5 bps net = 11 bps gross = 0.11% = $0.11**.

That is the first economic hurdle. A model reporting 5 bps before fees loses about 1 bp under the cost floor. A model reporting 8 bps before fees merely reaches the bottom of the target. A model reporting 11 bps before fees reaches the top.

Demo commissions observed at **0.011%-0.02% per side** imply a nominal fee-only round trip of:

- Low Demo fee: **2 x 0.011% = 0.022% = 2.2 bps**.
- High Demo fee: **2 x 0.02% = 0.04% = 4 bps**.
- Add the modeled 1-bp-per-side slippage: **4.2-6.0 bps total**.

This explains why Demo results can swing substantially depending on which fee appears. The difference between 4.2 and 6.0 bps is **1.8 bps**, which equals **90% of the 2-bp low target** and **36% of the 5-bp high target**. Commission inconsistency is not bookkeeping noise at this scale. The ledger must store the commission on every fill rather than applying one post hoc rate.

### 2.2 Compare the hurdle with the 0.849% average range

Your average CRV 15-minute high-low range is **0.849% = 84.9 bps**. The modeled round-trip cost consumes:

**6 / 84.9 = 0.070671 = 7.07% of the average range.**

The required gross return consumes:

- Low target: **8 / 84.9 = 0.094229 = 9.42% of the average range**.
- High target: **11 / 84.9 = 0.129564 = 12.96% of the average range**.

These percentages look attainable only if range is mistaken for tradeable edge. A high-low range is an ex post maximum excursion between two unknown times. An open-to-TP system captures only the favorable excursion after its actual fill. It may encounter the low before the high, or the high before entry, or a favorable print without enough resting quantity to fill. A force exit can also surrender earlier favorable excursion. Therefore **9.42%-12.96% of range** is a useful scale comparison, not a forecast capture ratio.

The **64.4% winnable-share** statistic has the same limitation. It says that 64.4% of full 15-minute bars have a high-low range of at least 0.6%. It does not say 64.4% will hit the TP after a late directional entry. It also does not say whether the threshold is above or below entry for the predicted side.

Still, it is useful for capacity arithmetic. If every bar were played, the maximum share meeting that coarse range condition is 64.4%. If play rate were 25%, and selection were independent of the range condition, the joint share would be:

**25% x 64.4% = 16.1% of all bars.**

At a 10% play rate, the same independence illustration is:

**10% x 64.4% = 6.44% of all bars.**

Those are not forecasts because the model should intentionally select non-random bars. They demonstrate why your chosen reporting identity is correct:

**green-rate = play-rate x hit-rate.**

A system can manufacture a high hit rate by playing almost nothing. Conversely, a broad play rate can create many green bars but low net expectancy. Both dials must remain visible.

| Illustrative play rate | Illustrative hit rate | Green-rate | Meaning |
|---:|---:|---:|---|
| 5% | 70% | 3.5% | High selectivity, few realized green bars |
| 10% | 60% | 6.0% | Moderate selectivity |
| 25% | 55% | 13.75% | More exposure, likely more cost sensitivity |
| 50% | 52% | 26.0% | Small directional edge spread over many fees |

The table is algebra, not a proposed operating point. Expectancy also needs average win, average loss, partial fills, and force-exit losses.

### 2.3 The oracle comparison is more demanding than it first appears

Your perfect-hindsight, fee- and funding-corrected oracle is **0.345% net per bar = 34.5 bps = $0.345 per $100**. Applying the stated **2% real-system realization** literally gives:

1. Convert 2% to decimal: **0.02**.
2. Multiply: **0.345% x 0.02 = 0.0069%**.
3. Convert to bps: **0.0069% x 100 bps per 1% = 0.69 bp**.
4. Convert to dollars: **$100 x 0.000069 = $0.0069**.

This is below the honest target:

- **2 bp / 0.69 bp = 2.8986x**, rounded to **2.90x**.
- **5 bp / 0.69 bp = 7.2464x**, rounded to **7.25x**.

Equivalently, the target requires this fraction of oracle:

- **0.02 / 0.345 = 0.057971 = 5.80%**.
- **0.05 / 0.345 = 0.144928 = 14.49%**.

Thus a 2-5 bp target is not a conservative expression of a 2% oracle realization. It asks for roughly **5.8%-14.5% of oracle**. That may still be possible on selected played bars, especially if the 2% heuristic was measured under a different denominator, but it must be stated explicitly.

There is also a denominator ambiguity. If "real systems land 2% of oracle" refers to net performance divided by a net oracle, the 0.69-bp calculation is direct. If it refers to gross opportunity captured before costs, applying it to a fee-corrected oracle mixes definitions. The ledger should preserve gross, commissions, funding, slippage, and net separately so the ratio is recomputed consistently.

### 2.4 Promotion statistics cannot rescue an execution-biased label

Your statistical promotion bar is demanding:

- At least **10 of 11** walk-forward folds positive.
- **t > 2.228** with **10 degrees of freedom**.
- A parameter plateau within **20%**.
- **PBO <= 5%**.
- A trial ledger from model birth so DSR is computable.

Keep all of it. But these controls operate on the return series supplied to them. If that series credits the bar open while actual entries occur 45 seconds later, all 11 folds can inherit the same optimistic bias. PBO controls selection overfitting; it does not make an impossible fill possible. A t-statistic measures a mean relative to estimated variation; it does not validate a timestamp convention. A plateau can be stable around the wrong execution assumption.

The promotion gate therefore needs an execution layer before the existing statistical layer:

1. **Timestamp gate**: actual fills, not nominal opens and closes.
2. **Cost gate**: actual commissions plus explicitly modeled production slippage.
3. **Fill gate**: unfilled and partial orders retained, not deleted.
4. **Safety gate**: zero unresolved cross-bar positions in the test period.
5. **Then** apply the 10/11, t, plateau, PBO, and DSR requirements.

Academic evidence that crypto intraday predictability exists does not remove this requirement. A broad Bitcoin study reports momentum and reversal, with patterns changing around jumps, FOMC announcements, liquidity, and COVID-19 [26]. Regime dependence makes walk-forward testing valuable, but it also warns against transferring a historical oracle ratio directly into current CRV execution.

**Section decision:** Adopt the **0.06%** cost floor as the primary planning case despite lower Demo prints. Adopt gross-return hurdles of **8-11 bps**. Reject range and oracle percentage as substitutes for executable expectancy.

## 3. What Is The 15-Minute Open When REST Arrives Later?

### 3.1 Exchange bucket time, data visibility time, and fill time are different clocks

For bar beginning at exchange epoch `T`, the system currently has at least six relevant moments:

1. **Scheduled boundary** `T`.
2. **Binance server clock estimate** near `T`.
3. **First REST request send time**.
4. **First response in which the prior bar is final and the new bar is visible**.
5. **Order POST send and acknowledgement time**.
6. **First and final fill time**.

Only the first is the nominal bar open. The fourth is data visibility. The fifth is transport. The sixth is execution. A backtest that assigns all six the same timestamp creates look-ahead and implementation-shortfall risk.

Binance documents `/fapi/v1/klines`, identifies bars by open time, exposes open and close timestamps, and returns recent klines when explicit start and end times are omitted [82]. For small `LIMIT` values, the endpoint's documented request weight is low; the table ranges from weight 1 for limits below 100 through weight 10 above 1,000 [82]. That makes boundary probing technically inexpensive relative to large historical downloads.

What Binance does not document is a REST service-level distribution such as:

- p50 new-bucket visibility = 180 ms;
- p95 = 900 ms;
- p99 = 2.4 seconds.

No such defensible distribution was found. Binance says the API system is asynchronous and some response delay is normal; endpoint data sources affect freshness [10]. Futures WebSocket kline documentation mentions a two-second update cadence [37], but that is neither a REST promise nor a boundary-flush percentile. It cannot justify a claim that REST is always final by +2 seconds, or that +12 seconds is necessary.

The absence of a published number is itself decision-relevant. The requested "distribution of time-to-first-update" is **UNKNOWN**, not zero. It must be measured.

### 3.2 A direct measurement design for your lane

Run a dedicated observer that sends no orders. For each CRVUSDT 15-minute boundary over at least 30 days:

1. Estimate server offset before the boundary using multiple server-time round trips. Store request-send, response-receive, server timestamp, midpoint offset, and RTT.
2. From `T-2s` through `T+15s`, request the two most recent 15-minute klines at a controlled cadence, initially perhaps 5-10 Hz only if current header budgets permit it.
3. Store every raw response hash and returned open time, close time, OHLCV, trade count, and taker volume.
4. Define **new-bucket-visible lag** as the earliest response-receive time for which the newest kline has `openTime = T`.
5. Define **prior-bucket-final-stability lag** as the earliest response after which every subsequent copy of the prior bucket is byte-identical in all relevant fields.
6. In parallel, request aggregate trades around the boundary and identify the first trade with exchange event time at or after `T`.
7. Repeat on Demo and production public market-data endpoints because Demo behavior need not match production.

This yields multiple distributions rather than one vague latency number:

| Metric | Start | End | What it diagnoses |
|---|---|---|---|
| Server-time RTT | local send | local receive | Route plus endpoint response |
| New-bucket visibility | exchange boundary | first response showing new openTime | REST bucket publication |
| Prior-bar finality | exchange boundary | first permanently stable prior record | Feature-settlement requirement |
| Trade visibility | exchange event time | local receive time | Aggregate-trade publication path |
| Decision latency | final feature available | signal finished | Local compute |
| Order transport | POST send | HTTP response | Signed REST path |
| Fill latency | exchange boundary or POST | fill transaction time | Marketability and matching |

Use p50, p90, p95, p99, maximum, and conditional distributions by UTC quarter hour, day, volatility, and funding status. Report missing observations. Do not winsorize away outages if the purpose is operational safety.

### 3.3 The +12-second settle delay is a policy, not measured exchange latency

Waiting to +12 seconds may be sensible during initial testing. It is comfortably larger than ordinary network RTT examples, and it allows asynchronous data to settle. But it creates a deterministic 12-second mismatch even when the prior bar became stable at +0.5 seconds. That mismatch belongs to the strategy definition.

Three possible definitions should not be mixed:

- **Open strategy**: signal uses only information available before `T`; order is sent at `T`.
- **Settled-close strategy**: signal requires prior bar confirmation; order is sent when finality is observed.
- **Open+12 strategy**: order is intentionally sent at `T+12s`, regardless of earlier finality.

If features depend only on bars ending at `T`, the clean implementation is to prepare everything before `T`, then poll only for final confirmation. Submit immediately upon confirmation, not at an arbitrary fixed delay. If the same feature values are already available from one-minute data or a pre-boundary cache, compare them with the final 15-minute object later. This turns +12 seconds from a permanent tax into a temporary safety margin.

At 96 quarter-hour boundaries per UTC day, the observer generates enough samples quickly. Thirty days gives **2,880 boundary observations**. Even if the model plays only 10%, the visibility observer should run on all boundaries because timing measurement does not require a position.

### 3.4 Case study: a false "perfect open" despite perfect system uptime

Suppose the 12:00 UTC bar starts at exchange time `T`:

- At `T+0.4s`, REST first shows the new kline.
- The timer intentionally waits to `T+12s`.
- A cold process performs DNS/TLS and receives features at `T+12.3s`.
- Computation finishes at `T+12.5s`.
- A passive buy limit is posted at `T+12.7s`.
- Price has risen, so the order rests below market.
- A reversal fills it at `T+44.8s`.

The script may record a successful entry and 100% uptime. Economically, the position was selected for fill precisely when price moved back down. Its entry is not merely 44.8 seconds late; it is conditional on an adverse short-term move. Assigning the bar open as its fill hides both drift and selection.

Alternatively, if the limit is placed above the best ask to ensure execution, it behaves as a marketable limit and likely pays taker economics. The limit syntax caps the worst acceptable price, but it does not create passive economics.

This is why the log must distinguish:

- decision price;
- limit price;
- contemporaneous best bid/ask from REST;
- first fill price;
- volume-weighted fill price;
- nominal bar open;
- and whether the order was marketable when accepted.

**Section decision:** Adopt +12 seconds only as a temporary measurement setting. Reject it as evidence-based until the local finality distribution is measured. The exact Binance REST flush distribution remains UNKNOWN.

## 4. The Cost Of Being 45 Seconds Late

### 4.1 First derivation from your own 0.849% average range

A simple zero-drift Brownian benchmark has expected high-low range:

**E[Range] = sigma x sqrt(8 / pi).**

This is not asserted as a complete CRV model. It is a transparent way to translate the supplied average range into a volatility scale.

Your range is **0.849%** over 900 seconds. The constant is:

**sqrt(8 / pi) = 1.59577.**

Estimated 15-minute standard deviation:

**sigma_15m = 0.849% / 1.59577 = 0.53203%.**

Scale to 45 seconds under square-root time:

1. Time fraction: **45 / 900 = 0.05**.
2. Square root: **sqrt(0.05) = 0.223607**.
3. 45-second standard deviation: **0.53203% x 0.223607 = 0.11897% = 11.90 bps**.

For a centered normal return, expected absolute movement is:

**E|r| = sigma x sqrt(2 / pi)**, where **sqrt(2 / pi) = 0.797885**.

Therefore:

**E|r_45s| = 0.11897% x 0.797885 = 0.09492% = 9.49 bps.**

Compare this with the target:

- Versus 2 bps: **9.49 / 2 = 4.746 = 474.6%**.
- Versus 5 bps: **9.49 / 5 = 1.898 = 189.8%**.
- Versus the 6-bp cost floor: **9.49 / 6 = 158.2%**.
- Versus the 84.9-bp range: **9.49 / 84.9 = 11.18%**.

The result is not "45 seconds costs 9.49 bps." It says the expected absolute difference between the boundary price and a 45-second-later price is of that order under the benchmark. Expected signed movement could be zero. But a model trained on the boundary price experiences approximately target-multiple timestamp noise at actual entry.

### 4.2 Second derivation from published one-minute estimates

A published study constructed one-minute Bitcoin and Ethereum data from **April 4, 2020 through August 17, 2022** and reported one-minute continuously compounded return standard deviations of **0.1168193% for Bitcoin** and **0.1221597% for Ethereum** [15]. Apply the same scaling:

For BTC:

1. **sigma_1m = 0.1168193% = 11.68193 bps**.
2. **sigma_45s = 11.68193 x sqrt(45/60) = 10.116 bps**.
3. **E|r_45s| = 10.116 x 0.797885 = 8.07 bps**.

For ETH:

1. **sigma_1m = 0.1221597% = 12.21597 bps**.
2. **sigma_45s = 12.21597 x sqrt(45/60) = 10.579 bps**.
3. **E|r_45s| = 10.579 x 0.797885 = 8.44 bps**.

Another one-minute four-asset study reported standard deviations of **0.001541 BTC, 0.001865 ETH, 0.002275 LTC, and 0.003355 XRP** in return units [21]. Interpreted as 0.1541%, 0.1865%, 0.2275%, and 0.3355%, the same 45-second expected-absolute factor is:

**sqrt(45/60) x sqrt(2/pi) = 0.69099.**

| Proxy | 1m sigma | Expected absolute 45s move | As share of 2-bp target | As share of 5-bp target |
|---|---:|---:|---:|---:|
| BTC, study A | 11.68 bps | **8.07 bps** | 403.5% | 161.4% |
| ETH, study A | 12.22 bps | **8.44 bps** | 422.1% | 168.8% |
| BTC, study B | 15.41 bps | **10.65 bps** | 532.4% | 212.9% |
| ETH, study B | 18.65 bps | **12.89 bps** | 644.4% | 257.8% |
| LTC, study B | 22.75 bps | **15.72 bps** | 786.0% | 314.4% |
| XRP, study B | 33.55 bps | **23.18 bps** | 1,159.1% | 463.7% |
| CRV range-implied benchmark | 11.90-bp 45s sigma | **9.49 bps** | 474.6% | 189.8% |

CRV is not BTC, ETH, LTC, or XRP. Samples and regimes differ. The useful result is not a single precise forecast. It is convergence on a scale: a 45-second boundary-to-fill difference plausibly measures **several to tens of bps**, while the target is only 2-5 bps.

### 4.3 Why absolute drift is not automatically adverse slippage

There are three different quantities:

1. **Signed drift**: `fill_price / open_price - 1`, signed for market direction.
2. **Absolute drift**: magnitude of that difference.
3. **Implementation shortfall**: side-adjusted difference between actual execution and the executable benchmark.

If a buy signal has no relation to the next 45 seconds, positive and negative signed drift can cancel. The absolute drift remains large, but it increases variance rather than necessarily reducing mean return.

If the signal predicts continuation beginning at the boundary, lateness is adverse: buys occur after prices rise and shorts after prices fall. If the signal predicts reversal, waiting can improve the price. If a passive limit fills only on retracement, the sample of filled orders is selected and cannot be compared with all signals. Therefore the empirical estimate must report:

- signed drift by side;
- absolute drift;
- fill-conditioned drift;
- drift for unfilled orders using a defined counterfactual;
- and final net P&L difference between nominal and actual execution.

Do not subtract 9.49 bps from every forecast. Do not ignore it either.

### 4.4 Close-30 seconds creates a second target-sized mismatch

The nominal force exit is at bar close, but the proposed limit order is posted at `T_close - 30s`. If it fills immediately, the strategy exits 30 seconds early.

Using the range-implied 15-minute sigma of 53.203 bps:

1. **30/900 = 0.033333**.
2. **sigma_30s = 53.203 x sqrt(30/900) = 9.71 bps**.
3. **E|r_30s| = 9.71 x 0.797885 = 7.75 bps**.

Using the lower published BTC one-minute sigma:

**11.68193 x sqrt(30/60) x 0.797885 = 6.59 bps.**

Again, this is absolute benchmark mismatch, not guaranteed loss. It still exceeds the **2-5 bp** target in magnitude.

If entry occurs at +45 seconds and exit occurs at close-30 seconds, actual exposure is:

- Full bar: **900 seconds**.
- Missed at start: **45 seconds**.
- Missed at end: **30 seconds**.
- Held: **900 - 45 - 30 = 825 seconds**.
- Fraction held: **825 / 900 = 91.6667%**.
- Fraction omitted: **75 / 900 = 8.3333%**.

Under independent Brownian increments, combined endpoint return-error standard deviation from the omitted 75 seconds is approximately:

**53.203 x sqrt(75/900) = 15.36 bps.**

Expected absolute combined error is:

**15.36 x 0.797885 = 12.25 bps.**

That is **245% of the 5-bp target** and **612% of the 2-bp target**. It is also larger than the required **8-11 bp gross** hurdle. This is the most important numerical finding in the report: scheduler and horizon mismatch can be economically larger than the target even when every REST request is technically fast.

### 4.5 TP labels are especially vulnerable

A late entry changes more than entry price. If the full bar reaches the TP during the first 30 seconds, the backtest may mark a win that the live process could never enter. If the bar reaches both TP and adverse levels inside one one-minute candle, 15-minute OHLC cannot determine path order. Public aggregate trades can identify print order, but not whether a passive limit had queue priority or enough size ahead of it.

At minimum, replay should:

1. Start the eligible path at actual or simulated entry timestamp.
2. Set TP from actual fill price, not nominal open.
3. Use aggregate-trade chronology to determine first touch.
4. Require sufficient traded volume beyond the limit as a conservative fill proxy, while labeling it a proxy.
5. Preserve ambiguous cases rather than resolving them optimistically.
6. End the path at actual force-exit fill, not kline close.

The existing 22-day trades tape can test the replay engine, but holes must become explicit missing-data bars. Never silently bridge a tape hole with OHLC and call the result tick-accurate.

### 4.6 Periodic-bar and stop-hunt claims

The evidence does support clock-time variation, but not a universal quarter-hour stop hunt. One one-minute BTC study found no consistent weekly seasonality and did not isolate first-minute boundary effects [18]. A 45-asset hourly study found volume and volatility differences around major-market sessions, including elevated activity during the London-New York overlap, but did not test minute or 15-minute boundaries [27].

A separate Bitcoin intraday study used tick data from five exchanges through 2020. It found that a defined first half-hour predicted a last half-hour, with pooled slope **0.968**, t-statistic **4.38**, and out-of-sample R-squared **1.09%**; effects varied with volume [63]. It also reported transaction-cost break-even values of **3, 7, and 10 bps** for different strategies, while a cited 25-bp fee defeated profitability [63]. This supports the proposition that clock-time return structure and costs can matter. It does not demonstrate a 00/15/30/45-minute effect on CRVUSDT.

Research using VPIN finds that order-flow toxicity predicts future Bitcoin price jumps and that jumps and toxicity show positive serial correlation [42]. The study does not establish stop hunting and does not test quarter-hour timing [42]. Therefore:

- **Adopt** the hypothesis that flow toxicity and scheduled clocks may change short-horizon risk.
- **Reject** "stop hunts happen at every 15-minute open" as an established empirical fact.
- **Unknown** whether CRV has a repeatable quarter-hour first-minute effect.

Test it directly by comparing seconds 0-10, 10-30, 30-60, and later control windows at every quarter hour, then stratify by funding, volume, spread proxy, and market regime. Correct for examining many bins.

**Section decision:** Treat **8-10 bps expected absolute entry mismatch** as the central planning estimate, with a broad sensitivity band. Do not call it expected loss until side-adjusted CRV data show that sign.

## 5. REST Latency, Geography, Rate Limits, And Retry Storms

### 5.1 What public latency numbers actually establish

The available public measurements do not provide an authoritative distribution for your exact path: home residential access -> Binance Demo USD-M `POST /fapi/v1/order` -> CRVUSDT acknowledgement. They mix domains, endpoints, regions, and methods.

One VPS article measured command-line REST calls at **62 ms from Tokyo, 129 ms from Hong Kong, and 252 ms from Singapore** [24]. Another source presents indicative ticker round trips of approximately **23 ms Tokyo, 72 ms Seoul, 75 ms Hong Kong, 160 ms Northern California, 206 ms Singapore, 268 ms Frankfurt, 269 ms London, and 424 ms Northern Virginia**, expressly describing them as comparative measurements rather than an SLA [41].

A more substantial regional experiment placed and canceled limit orders every 30 seconds and sent market orders every five minutes. A 24-hour Asian comparison produced about **4,000 limit orders and 200 market orders per bot**. Osaka ranked best, with Seoul and Tokyo close, but the accessible text embeds the statistical values in images and does not provide usable p50/p95/p99 figures [22]. It also used WebSocket events for confirmations, unlike your REST-only state machine.

A separate engineering project reports average latency falling from **55.8 ms without retained TCP connections to around 10 ms with persistent connections**; it also reports smaller availability-zone and OS differences [50]. Its endpoint and production environment are not sufficiently specified to transplant the numbers. Its mechanism is still relevant: connection reuse can save more than kernel micro-tuning.

| Evidence | Measurement | Useful conclusion | Do not infer |
|---|---|---|---|
| VPS curl examples | 62-252 ms | Geography and route matter | fapi order p95 |
| Indicative regional ticker table | 23-424 ms | Tokyo-like regions can be much nearer | Demo matching latency |
| Multi-region order experiment | About 4,000 limits and 200 markets per bot | Asia, especially Osaka/Seoul/Tokyo, ranked well | Exact home handicap |
| Persistent-connection project | 55.8 ms to about 10 ms average | Warm sessions can materially reduce request time | Guaranteed production result |
| Your intentional timing | +12 to +45 seconds | Dominates all cited millisecond differences | That network quality is irrelevant to tail safety |

The practical hierarchy is clear. First eliminate seconds of avoidable local delay. Then optimize hundreds of milliseconds if the measured economics justify it.

### 5.2 There are no credible "SG/Tokyo fapi percentiles" to quote

The demand asks for documented fapi latency percentiles at Singapore or Tokyo edges and notes no US colocated data center. The defensible answer is **UNKNOWN**. No first-party Binance fapi p50/p95/p99 SLA was found. The best regional order experiment does not expose text-readable percentile values, and the vendor tables are not endpoint-equivalent.

A proper report should not convert a one-shot `curl` time into p95, nor describe a ticker GET as order acknowledgement. Instead, create your own distributions on the exact route:

- public `GET /fapi/v1/time` or an equivalent lightweight endpoint;
- `GET /fapi/v1/klines` with the production parameters;
- Demo signed new-order POST;
- signed query-order reconciliation;
- and, when safe, minimum-size production canary orders in a separate approved phase.

For each, store DNS, TCP connect, TLS, time-to-first-byte, total duration, HTTP status, Binance code, and matching timestamps. A single total duration cannot tell whether the delay is Wi-Fi, ISP, routing, Binance gateway, or matching engine.

### 5.3 CGNAT and the no-colocation handicap

CGNAT means the ISP shares public IPv4 addressing and performs translation upstream. It can complicate inbound services, remote recovery, source-address stability, and attribution of IP rate limits. The research did not support a universal numeric outbound latency penalty. Saying "CGNAT costs 20 ms" would be fabricated.

For outbound signed HTTPS, route distance, queueing, packet loss, Wi-Fi contention, DNS, connection setup, and remote processing may dominate. CGNAT can still matter indirectly:

- A shared public IP may interact with IP-based exchange request limits.
- Address remapping or ISP maintenance can reset connections.
- Inbound watchdog access is harder without an overlay or outbound management channel.
- Carrier equipment can add another failure domain.

Binance states that request-weight limits are IP-based and exposes weight and order-count headers [61]. It also requires backoff on 429 responses and can return a 418 ban after continued violation [61]. On a shared carrier address, conservative header-aware throttling is preferable to assuming only your laptop contributes traffic, even if other subscribers normally cannot use your account.

No-colocation is also not a fixed handicap in bps. If a Tokyo-hosted process saves 200 ms, use volatility scaling to estimate its size. With the published BTC one-minute sigma:

**Expected absolute 0.2-second move = 11.68193 bps x sqrt(0.2/60) x 0.797885 = about 0.54 bp.**

With the range-implied CRV scale:

**53.203 bps x sqrt(0.2/900) x 0.797885 = about 0.63 bp.**

Those values are material relative to a 2-bp target but much smaller than the approximately 8-10 bps associated with 45 seconds. They also describe movement, not guaranteed economic loss.

### 5.4 Rate-limit reality for a 15-minute system

A basic lane has only 96 bars per day. One feature fetch, one order, a few status queries, and one exit sequence per played bar are not intrinsically request-heavy. Historical backfills, aggressive boundary probes, runaway retries, and querying all symbols are the larger risks.

Binance documents response headers for used request weight and order counts [61]. The kline endpoint uses a low weight for small limits [82]. Query-order has request weight 1 and accepts either `orderId` or `origClientOrderId` [49]. The robust design is therefore:

1. Parse rate-limit headers on every response.
2. Maintain a local token budget below observed limits.
3. Reserve capacity for emergency exit and reconciliation.
4. Stop nonessential history downloads during the execution window.
5. Honor `Retry-After` and exponential backoff for safe read operations.
6. Never blindly retry an order whose execution status is unknown.

### 5.5 The timeout/retry storm is the main REST correctness risk

Binance's futures general information warns that certain timeout or unknown responses mean the request may have succeeded. The execution status is **UNKNOWN**, and the client should verify through updates or order queries before treating it as failure [61]. Because this system deliberately has no WebSocket, query-order and account-trade reconciliation are mandatory.

A dangerous close sequence is:

1. Send reduce-only exit.
2. Local socket times out.
3. Assume failure.
4. Send another exit with a new ID.
5. First order fills.
6. Second order is accepted before position state propagates or is misconfigured without reduce-only.
7. Position flips or duplicate state appears.

The safe state machine is:

1. Generate deterministic `clientOrderId` from environment, symbol, bar-open epoch, purpose, and attempt number.
2. Persist intent before sending.
3. Send once.
4. On definitive rejection, correct or abort according to code.
5. On unknown outcome, query by original client ID.
6. Query fills/account trades and current position.
7. Only issue a replacement after proving the original is absent or canceled.
8. Make every exit reduce-only where the account mode supports it.
9. Persist every transition so restart recovery resumes reconciliation, not order creation.

Signed requests require a millisecond timestamp and support a `recvWindow`, defaulting to **5,000 ms** in the cited futures documentation [61]. Expanding `recvWindow` to hide bad clock sync is not a timing solution. A wide window controls request validity, not market freshness.

### 5.6 Home broadband tails matter more than averages

An FCC fixed-broadband panel measured median idle latency from **7 to 34 ms**. Reported technology ranges included DSL **23-34 ms**, cable **12-24 ms**, and fiber **7-14 ms**, with wider ranges under some speed groupings [79]. Its idle test sent about **2,000 packets per hour**; working-latency tests ran at ten packets per second during load [79]. Packet loss of at least 1% appeared for some subscribers, with fiber generally lowest [79].

The FCC does not isolate Wi-Fi versus Ethernet; its clients were in-home measurement boxes [79]. Therefore use those values as evidence that residential paths have measurable latency and loss, not as your laptop's forecast.

The operational response is simple:

- Ethernet to the router while armed.
- Persistent HTTP connections with keepalive.
- Local DNS caching, but retain failover resolvers.
- A backup WAN path tested but not switched automatically mid-order without reconciliation.
- Health requests before the entry and exit windows.
- An outbound alert path because CGNAT complicates inbound monitoring.
- No simultaneous large download during execution windows.

**Section decision:** The home route is adequate for Demo measurement. Exact home-to-fapi p95/p99 remains UNKNOWN. A VPS is not the first fix while 12-45 seconds of deliberate/local delay remains.

## 6. Close Execution: T-30 Limit, Force Market, And Predictable Flow

### 6.1 The hard contradiction

The system says both:

- exit limit POST at close-30 seconds; and
- never hold across bars.

A passive limit provides price control, not time certainty. It cannot guarantee the second rule. If the market moves away, if the order is partial, if REST times out, or if the laptop loses connectivity, the position can survive the boundary.

There are only three coherent alternatives:

1. **Soft horizon**: keep the limit and admit occasional cross-bar carry.
2. **Hard horizon**: use an increasingly marketable reduce-only exit before the boundary and accept variable taker/slippage cost.
3. **Exchange-hosted safety**: place a suitable server-side protective/close instruction in advance, reconcile its current API semantics, and still define what happens if it triggers early.

Given the explicit "never hold across bars" constraint, option 2 or a validated form of option 3 is required. Limit-only should be rejected.

### 6.2 A practical staged close state machine

For Demo validation, test a deterministic schedule such as:

- **T-30s**: submit reduce-only passive or near-touch limit.
- **T-10s**: query order, fills, and position.
- **T-5s**: cancel remaining passive quantity and reconcile cancellation.
- **T-3s**: submit reduce-only IOC marketable limit within an explicit protection band.
- **T-1s**: if any position remains and the route is healthy, submit reduce-only market for residual.
- **T+1s**: reconcile fills, position, and any open orders; declare a hard safety violation if nonzero.

The exact seconds must come from measured p99 cancellation, acknowledgement, and fill latency. They are initial test points, not universal constants. Crucially, the backtest must use the same staged policy. If the force action happens at T-1 rather than the official close, its fill is the modeled exit.

A marketable limit can cap a disastrously distant execution, but the protection band creates non-fill risk. A pure market order prioritizes completion but has unbounded short-horizon slippage. With $100 notional in a normally liquid book, size impact may be small; spread, volatility, route failure, and contract state remain.

### 6.3 Does the market eat predictable close flow?

Equity closing auctions show why predictable flow can have impact. On the NYSE, later auction entry had higher immediate impact for a given size. Orders around **2.4% of consolidated average daily volume** moved the reference price by about **0.3-0.4 times the daily spread**, depending on timing [17]. Another study reports closing-auction volume averaging **7.10% of ADV**, growing from around 4% to around 10% over its sample [28]. It estimates average closing impact of **17.7 bps** for a 1% ADV trade, with median **8.4 bps**, and reports that a last-trade-to-close jump tended to reverse by the next open [28].

A thesis using published closing imbalances found rapid predictability: for one model, an estimated **28% of spread** appeared within two seconds and **34% within twenty seconds**, after which the curve flattened [19]. This is a concrete case of public, time-concentrated flow being incorporated into price.

But direct transplantation would be wrong:

| Equity MOC auction | Binance ordinary 15m boundary |
|---|---|
| Formal auction with concentrated matching | Continuous order book |
| Published imbalance messages | No analogous public bar-close imbalance feed |
| Large benchmark/index flow | Unknown aggregate quarter-hour strategy flow |
| Exchange close once per day | 96 quarter-hour boundaries per day |
| Your analogue evidence has large percentage-of-ADV orders | Your order is only $100 |

Your $100 order will not cause a measurable market-wide impact. The risk is that many larger participants use the same time convention, creating correlated flow before a clock boundary. The present research does not demonstrate that on CRVUSDT. Therefore the claim that counterparties systematically "eat" this specific order at every close is **rejected**.

There is still ordinary adverse selection. A passive sell exit tends to fill when buyers lift it, potentially just before price continues upward, which is favorable for a seller only relative to waiting if the move reverses. A passive buy-to-cover fills when sellers hit it. Fill probability and subsequent movement are correlated. This is why filled passive orders cannot be evaluated without unfilled signals.

### 6.4 Funding boundaries are genuinely special clock times

Binance documents standard eight-hour funding settlements at **00:00, 08:00, and 16:00 UTC** and four-hour settlements at **00:00, 04:00, 08:00, 12:00, 16:00, and 20:00 UTC** [54]. It also implemented a process under which contracts hitting the funding cap or floor can move from eight- or four-hour settlement to hourly settlement, completed approximately 15 minutes after the triggering settlement [54]. The BTC example uses a **+/-0.3%** cap/floor, but CRV's current terms must be queried rather than copied from BTC [54].

This matters in three ways:

1. Funding may be paid or received if the position exists at the eligibility timestamp.
2. Traders adjusting positions around funding can change volume, basis, or short-horizon volatility.
3. A fixed list of "special hours" can become stale when Binance changes settlement frequency.

The funding mechanism exists to keep perpetual prices aligned through periodic long-short cash flows [25]. That supports special handling, not a guaranteed directional edge.

For each bar, log:

- current contract funding interval;
- next funding timestamp returned before entry;
- estimated rate before entry;
- realized funding income entry from account history;
- position quantity at the settlement timestamp;
- whether entry or force exit straddled funding;
- and minutes to funding at entry and exit.

Analyze four strata at minimum:

- no funding boundary within the bar;
- funding at bar open;
- funding at bar close;
- hourly-adjusted funding regime.

Do not pool them and call the result a generic quarter-hour effect.

### 6.5 Case study: the 15:45-16:00 UTC bar

Suppose CRV uses an eight-hour schedule and a position is entered at 15:45:45 UTC. A passive close order is posted at 15:59:30. If it fills before 16:00, the account may avoid the 16:00 funding transfer. If it remains open through the timestamp, it may pay or receive funding and then exit in the next bar, violating the horizon. If a force market is sent at 15:59:59 but acknowledgement is unknown, the account cannot infer funding eligibility from local send time.

The correct record is exchange fill time, position snapshot, and realized funding ledger. The wrong record is "exit scheduled at close, funding = 0."

This case also demonstrates why `close-30s` is a different strategy. Even with a successful immediate fill, it may systematically avoid funding and omit the final 30 seconds. If the historical oracle is funding-corrected at the official close, the live policy's funding exposure and price horizon differ.

**Section decision:** Adopt a staged reduce-only close with an explicit force deadline and actual-fill benchmark. Reject passive-limit-only as satisfying no-carry. Treat funding closes as a separate regime. Ordinary 15-minute close predation remains UNKNOWN, not proven.

## 7. CachyOS Laptop Failure Tree And Mitigation

### 7.1 Cron is the wrong process model

Cron can launch periodic jobs, but the trading requirement is a stateful sequence: fetch, decide, submit, reconcile, manage TP, stage close, force residual, and verify flat. Independent cron invocations risk overlap and state loss. The old "every ten minutes" schedule is also not aligned to 15-minute bars; some runs occur five minutes into a bar.

Systemd provides better supervision, but its timer defaults require care. `OnCalendar` defines real-time wall-clock events [81]. `AccuracySec` defaults to **one minute** [81], which is unacceptable if left unchanged. If the target service is already active, a timer does not start a second instance [81]. That behavior can silently skip a bar if the prior invocation hangs.

The strongest design is not a separate process every quarter hour. It is:

- one resident systemd service;
- `Restart=on-failure` or an explicitly tested restart policy;
- a persistent local state store;
- one process-level lock;
- a warm HTTP client and connection pool;
- a monotonic event loop for deadlines;
- wall-clock/server-time mapping refreshed regularly;
- and external heartbeat monitoring.

A systemd timer can supervise startup or recovery, but the resident process should calculate quarter-hour deadlines.

### 7.2 Suspend and resume can create stale trades

Systemd documents that the real-time clock continues while suspended. Calendar events missed during sleep are processed after resume; `WakeSystem=true` can wake supported hardware and defaults to false [81]. `Persistent=true` also catches up events missed while the timer was inactive [81]. Catch-up is useful for backups. It is dangerous for entries.

If the laptop sleeps at 12:14 and resumes at 12:19, it must not send the missed 12:15 entry. Required controls:

1. Inhibit suspend while the bot is armed.
2. Require AC power or a configured battery threshold.
3. Set entry `Persistent=false`.
4. On every wake or process start, enter **reconciliation mode**, not trading mode.
5. Compare monotonic boot time with real time to detect a sleep gap.
6. Query current position and open orders.
7. Cancel stale entry orders.
8. Flatten only according to a predeclared emergency policy.
9. Resume new entries only at a future clean boundary.

Do not rely only on `WakeSystem=true`. Firmware wake can fail, and an awakened laptop still needs network reassociation and time synchronization.

### 7.3 Wall clock, monotonic clock, and Binance time

Three clocks serve different purposes:

- **Wall clock (`CLOCK_REALTIME`)** identifies UTC boundaries and signed-request timestamps.
- **Monotonic clock** measures durations and deadlines without stepping backward when NTP adjusts wall time.
- **Binance server time** is the authority used to estimate exchange-clock offset.

The process should estimate:

**offset = server_time - midpoint(local_send, local_receive).**

Store RTT and reject high-RTT offset samples. Use several samples and a robust median. Never schedule from a single noisy response.

Chrony exposes tracking fields for system time, last offset, RMS offset, root delay, root dispersion, leap status, and a `waitsync` operation [76]. The sources do not establish that every home laptop is automatically accurate to a particular number of milliseconds. Therefore "NTP is always within 1 ms" would be unsupported.

Use engineering gates, explicitly identified as policy rather than sourced universal thresholds. For example:

- block new entries if absolute estimated exchange offset exceeds **100 ms**;
- block if chrony leap status is not normal;
- block if root dispersion exceeds **250 ms**;
- block if no valid sync sample exists for **10 minutes**;
- log and alert if the wall clock steps by more than **50 ms** while armed.

Your +12-second settlement delay is 120 times a 100-ms gate. Healthy clock error should therefore be much smaller than the deliberate settle wait. Clock discipline matters more for correct bars, signed requests, and close safety than for explaining the whole 12-second gap.

### 7.4 Wi-Fi, ISP blips, and packet loss

Residential median latency can be low while tails remain operationally important. The FCC study found median idle latency of **7-34 ms** and packet-loss bands including subscribers above 1% [79]. It did not isolate Wi-Fi, so it cannot tell whether your CachyOS host or ISP contributes a given delay [79].

Mitigation order:

1. Use wired Ethernet.
2. Disable Wi-Fi power saving if Wi-Fi must remain a backup.
3. Keep the router and laptop on UPS power if outages are material.
4. Test DNS and TLS health before the trading window.
5. Maintain an already-established keepalive session.
6. Use a secondary network only under a deterministic failover state machine.
7. Never change routes after an unknown POST without querying order state.
8. Emit heartbeats to an external monitor over outbound HTTPS.
9. Store logs locally first and replicate asynchronously.
10. Pause new entries when recent packet loss, RTT, or timeout thresholds fail.

A mobile backup can preserve the ability to flatten, but automatic failover can change source IP and break an in-flight session. Safety logic must assume acknowledgements can be lost while orders succeed.

### 7.5 Watchdogs and hung processes

A process can remain alive but fail to advance its state machine. Use two watchdog layers:

- **Internal deadline watchdog**: each bar state has a latest permissible monotonic time.
- **External supervisor watchdog**: systemd or another process expects periodic liveness notification.

The internal watchdog should recognize states such as `WAIT_BOUNDARY`, `FETCH_FINAL`, `DECIDE`, `ENTRY_UNKNOWN`, `POSITION_OPEN`, `EXIT_PASSIVE`, `EXIT_UNKNOWN`, `VERIFY_FLAT`, and `SAFE_HALT`. If the state deadline passes, it transitions to reconciliation or flattening, not blindly to the next action.

The external watchdog restarts a dead or wedged process. On restart, the first action is always:

1. Read durable intent log.
2. Query open orders.
3. Query position.
4. Query recent fills.
5. Reconstruct state.
6. Cancel or flatten under the emergency policy.
7. Wait for a clean future boundary.

### 7.6 Failure-mode table

| Failure | Detection field | Entry response | Open-position response |
|---|---|---|---|
| Laptop suspend | boot/monotonic discontinuity | Skip stale bar | Reconcile and flatten policy |
| Clock unsynced | offset, RMS, dispersion, leap | Block entry | Continue safety exit using server checks |
| Wi-Fi loss | link event, request timeout | Skip bar | Fail over only after order reconciliation |
| DNS/TLS cold delay | phase timings | Prewarm; skip if late | Use existing session or backup endpoint policy |
| HTTP 429 | status and headers | Back off, skip | Preserve reserved exit budget and obey headers |
| HTTP 418 | status | Safe halt | Alert and use declared emergency path |
| Unknown POST | client ID, query results | Do not resend blindly | Query order, fills, and position |
| Partial close | cumulative filled quantity | N/A | Force residual before hard deadline |
| Process hung | state deadline/watchdog | Restart into reconciliation | Reconcile before any new order |
| Power loss | missing heartbeat | No new entry | UPS/backup host or exchange-side safety |

**Section decision:** Adopt a resident systemd-supervised process, Ethernet, chrony monitoring, suspend inhibition, and durable reconciliation. Reject default systemd timer accuracy, `Persistent=true` for entries, and restart-then-resend behavior.

## 8. The Execution-Truth Bar Ledger

A trial ledger for DSR is necessary, but execution feasibility needs a lower-level event ledger. Store raw events append-only. Derived bar rows can be rebuilt from them.

### 8.1 Identity and reproducibility fields

Every event and bar should include:

- `run_id`
- `trial_id`
- `strategy_birth_id`
- `strategy_version`
- `git_commit`
- `config_hash`
- `feature_schema_version`
- `model_artifact_hash`
- `environment` = demo or production
- `account_mode`
- `symbol` = CRVUSDT
- `contract_type`
- `bar_interval` = 15m
- `fold_id`
- `parameter_set_id`
- `host_id`
- `OS_kernel_version`
- `process_start_id`

These fields prevent a later code change from being pooled invisibly with earlier trials. The birth ID must be assigned before any result is observed so DSR and selection accounting include failed variants.

### 8.2 Exchange and local clock fields

For every REST request and order event, record:

- `bar_open_exchange_ms`
- `bar_close_exchange_ms`
- `local_realtime_send_ns`
- `local_realtime_receive_ns`
- `local_monotonic_send_ns`
- `local_monotonic_receive_ns`
- `binance_server_time_ms`
- `server_offset_estimate_ms`
- `server_offset_sample_rtt_ms`
- `chrony_system_time_offset_ms`
- `chrony_last_offset_ms`
- `chrony_rms_offset_ms`
- `chrony_root_delay_ms`
- `chrony_root_dispersion_ms`
- `chrony_leap_status`
- `time_sync_sample_age_ms`
- `suspend_resume_counter`
- `boot_id`

Derived timestamps should never overwrite raw ones.

### 8.3 REST request phase fields

For every call:

- `request_id`
- `endpoint`
- `HTTP_method`
- sanitized parameter hash
- `DNS_start/end`
- `TCP_connect_start/end`
- `TLS_start/end`
- `request_bytes_sent_time`
- `first_byte_time`
- `response_complete_time`
- `connection_reused`
- `remote_IP`
- `local_route/interface`
- `HTTP_status`
- `binance_code`
- `binance_message`
- `retry_after`
- all `X-MBX-USED-WEIGHT-*` headers
- all `X-MBX-ORDER-COUNT-*` headers
- `response_hash`
- `timeout_phase`
- `retry_classification` = safe-read, definitive-reject, or unknown-write

Binance's IP-weight and order-count headers make these values directly useful [61]. Query-order should use the persisted order or client ID rather than an inferred current order [49].

### 8.4 Kline finality and market snapshot fields

For each boundary poll:

- request send/receive times
- returned newest `openTime`
- prior bar `openTime` and `closeTime`
- prior bar O/H/L/C
- base volume
- quote volume
- trade count
- taker-buy base/quote volume
- raw response hash
- `new_bucket_visible` boolean
- `prior_bar_changed_since_last_poll` boolean
- `first_new_bucket_visible_lag_ms`
- `prior_bar_final_stability_lag_ms`

Also store immediately before each order:

- best bid price and quantity from REST
- best ask price and quantity
- book snapshot event/output time if supplied
- mark price
- index price
- last aggregate-trade price and exchange timestamp
- recent aggregate-trade count and volume
- open interest and age of observation
- next funding time
- estimated funding rate

A REST best-bid/ask snapshot is not a historical L2 book. It still lets you classify whether a limit was marketable when submitted.

### 8.5 Signal and no-play fields

Store:

- `feature_available_time`
- full feature vector hash
- optionally immutable feature vector
- missing-data flags
- model score
- calibrated probability, if applicable
- side
- threshold
- predicted TP
- predicted stop/emergency bound
- intended quantity
- `play` boolean
- `no_play_reason`
- decision monotonic and real times
- decision reference price

No-play bars must remain in the ledger. Otherwise play-rate and selection bias cannot be audited.

### 8.6 Entry intent, order, acknowledgement, and fill fields

Before POST, persist:

- `entry_intent_created_time`
- `entry_target_send_time`
- `entry_hard_latest_time`
- side and quantity
- intended order type
- time-in-force
- intended limit price
- protection band
- deterministic `clientOrderId`
- `recvWindow`
- signed timestamp

After POST and reconciliation, store:

- local POST send/receive times
- exchange order ID
- accepted client ID
- transaction/update time
- initial order status
- reject code/message
- first query time
- reconciliation count
- cancel request/ack times
- each fill ID
- each fill exchange time
- fill price
- fill quantity
- maker/taker indicator if available
- commission amount and asset
- realized P&L field
- cumulative quantity
- average fill price
- final status
- remaining quantity

Derived entry metrics:

1. `decision_lag = decision_time - bar_open`.
2. `POST_lag = POST_send - bar_open`.
3. `ACK_lag = response_receive - POST_send`.
4. `first_fill_lag = first_fill_exchange_time - bar_open`.
5. `last_fill_lag = last_fill_exchange_time - bar_open`.
6. `open_to_fill_signed_bps` side-adjusted.
7. `open_to_fill_absolute_bps`.
8. `arrival_shortfall_bps` versus contemporaneous mid or touch.
9. `effective_spread_bps` where possible.
10. `unfilled_opportunity_return` under a predeclared benchmark.

### 8.7 TP and close fields

For TP:

- TP intent and price
- TP order ID/client ID
- placement time
- order status sequence
- first eligible trade touch time
- fill times and quantities
- cancel time/reason
- whether historical OHLC alone would have called TP
- whether aggregate-trade replay calls TP
- whether actual Demo order filled

For force exit:

- nominal bar close
- passive-close target time, such as T-30
- passive POST/ACK/fill times
- passive price and quantity
- cancel request/ack
- residual quantity after cancel
- marketable/IOC force target time
- force POST/ACK/fill
- final market fallback event
- `reduceOnly` flag
- position before each action
- position after each action
- first verified-flat time
- `cross_bar_violation` boolean
- cross-bar duration and residual notional
- funding paid/received during any carry

Derived exit metrics:

- `exit_fill_minus_bar_close_ms`
- `close_benchmark_shortfall_bps`
- `passive_fill_selection_bps`, measured by subsequent short returns
- `force_slippage_bps`
- `residual_duration_ms`
- `close_failure_reason`

### 8.8 Outcome decomposition

Every played bar should report:

- nominal open-to-close gross return
- actual fill-to-fill gross return
- entry timing difference
- exit timing difference
- spread/slippage estimate
- commissions by fill
- funding
- net actual return
- MFE/MAE from nominal open
- MFE/MAE from actual fill
- TP hit under nominal bar
- TP hit under aggregate-trade replay
- TP actual fill
- force-exit result
- green/flat/red classification
- play-rate numerator/denominator
- hit-rate numerator/denominator
- green-rate

Use the identity:

**actual net = signal return over actual holding window - entry implementation shortfall - exit implementation shortfall - commissions +/- funding**, with sign conventions documented.

Do not force components to add if benchmarks overlap; define them precisely enough that the equality can be audited.

### 8.9 Host-health fields

Per boundary and on every error:

- AC/battery state
- battery percentage
- suspend inhibitor active
- CPU load
- memory pressure
- disk free space
- process RSS
- event-loop scheduling lateness
- network interface and signal strength if Wi-Fi
- router/gateway ping distribution
- Binance lightweight endpoint RTT
- packet-loss estimate
- DNS resolver
- current public IP hash
- connection reuse count
- recent timeout count
- recent 429/418 count
- watchdog state
- last successful external heartbeat

### 8.10 Exact empirical estimands

After sufficient data, publish these distributions:

1. REST new-bucket visibility p50/p90/p95/p99/max.
2. Prior-bar finality p50/p90/p95/p99/max.
3. Local scheduler lateness.
4. POST-to-ACK and POST-to-first-fill latency.
5. Open-to-fill signed and absolute bps.
6. T-30-to-fill and close-to-fill bps.
7. Passive fill rate, partial rate, cancel rate, and non-fill opportunity P&L.
8. Cross-bar violation rate.
9. Unknown-write rate and reconciliation duration.
10. Actual commission distribution.
11. Net return by entry-lag bins: 0-10s, 10-20s, 20-30s, 30-45s, 45-60s, over 60s.
12. Net return by close-lag bins.
13. Funding versus non-funding bars.
14. Ethernet versus Wi-Fi and home versus VPS shadow path.
15. Demo versus minimum-size production canaries when authorized.

**Section decision:** Adopt this event-sourced ledger before collecting more model trials. Without it, the exact execution bias requested by the question cannot be measured.

## 9. Validation Plan And Revised Promotion Gate

### 9.1 Phase A: boundary observer, no orders

Run all 96 daily boundaries for at least 30 days. That yields about **2,880 observations**. Measure REST visibility, prior-bar stability, aggregate-trade visibility, server offset, and route latency. Use the laptop and residential line exactly as deployed.

Success criteria can be policy choices:

- no missing boundary records without an explicit outage code;
- p99 prior-bar finality comfortably below the chosen entry deadline;
- stable offset and no stale resume trades;
- complete rate-limit headers and raw response hashes.

This phase answers the currently UNKNOWN Binance flush question for your route.

### 9.2 Phase B: Demo shadow on every signal

For every model signal, calculate three parallel outcomes:

1. nominal bar-open/bar-close model;
2. timestamp-corrected aggregate-trade replay;
3. actual Demo order fills.

Keep unfilled orders. Use the staged close. Continue until there are at least several hundred played bars and enough force exits to estimate close tails. Because the strategy's play rate is unknown, specify the required **played-bar count**, not only elapsed days.

A reasonable initial analysis checkpoint is **500 played bars**, not a final proof threshold. At 10% play rate, 500 plays require about 5,000 bars, or roughly 52 days at 96 bars per day. At 25% play rate, it takes about 21 days. These are arithmetic planning estimates.

### 9.3 Phase C: walk-forward execution correction

Recompute each of the 11 folds with its own execution observations or a model fit only on prior execution data. Never estimate one global slippage number using future folds. For fold `j`:

- train the signal on prior market data;
- estimate execution correction from data available before fold `j`;
- lock parameters;
- score actual/shadow fills in fold `j`;
- include skipped, rejected, partial, and force-exit bars.

Then apply the existing requirements:

- >=10/11 folds positive;
- t > 2.228 on the specified fold statistic;
- plateau within 20%;
- PBO <=5%;
- DSR from the birth ledger.

Add execution requirements:

| Gate | Proposed requirement | Reason |
|---|---:|---|
| Actual net mean | >=2 bps per played bar at low target | Enforces stated objective |
| Conservative-cost mean | Positive at 6 bps plus measured tail add-on | Prevents Demo fee optimism |
| Nominal-to-actual degradation | <=20% of nominal net edge | Mirrors plateau tolerance |
| Cross-bar carry | 0 unresolved cases | Hard strategy constraint |
| Unknown-order reconciliation | 100% resolved | Prevents duplicate exposure |
| Entry-lag stability | No monotonic collapse across lag bins without policy response | Detects decaying signal |
| Close shortfall | Included in every fold | Avoids pooled optimistic correction |
| Funding strata | Positive or explicitly excluded by locked rule | Prevents clock confounding |

The 20% degradation threshold is a proposal, not a sourced law. If nominal net is 3 bps, 20% is only 0.6 bp, so measurement uncertainty must be reported.

### 9.4 Confidence intervals and tail reporting

The target is small, so mean alone is insufficient. Report:

- mean and median net return;
- bootstrap or otherwise defensible confidence interval respecting dependence;
- fold distribution;
- downside quantiles;
- maximum cross-bar duration;
- p95/p99 entry and exit shortfall;
- worst timeout/reconciliation sequence;
- return conditioned on execution health.

Do not delete bars affected by outages. Publish both unconditional operational performance and conditional strategy performance. The first answers whether the deployed system earns money; the second helps diagnose whether a better host could help.

### 9.5 Case study: how a false winner passes 10 of 11 folds

Imagine nominal results average 4 bps net after the modeled 6-bp floor in each fold. All but one fold are positive, the t-statistic passes, parameters are stable, and PBO is low. Actual entry loses 2 bps on average from continuation during the delay, close execution loses 1.5 bps, and partial/non-fill selection costs 1 bp. Actual mean becomes:

**4 - 2 - 1.5 - 1 = -0.5 bp.**

The research statistics were not wrong. They answered the wrong execution question. The revised gate forces the same folds to contain actual or causally estimated execution.

**Section decision:** Keep the existing promotion standards and add an execution-truth layer. Do not promote from Demo solely because nominal walk-forward statistics pass.

## 10. When The Strategy Needs A VPS

A VPS is justified when measured host/network failures consume material edge or violate safety, not because "serious bots use VPS."

### 10.1 Quantitative migration triggers

Migrate or run an active-active safety host if any of these persist after the resident-process, Ethernet, time-sync, and keepalive changes:

1. **Any unresolved cross-bar position** caused by laptop power, suspend, or residential connectivity.
2. **p99 order POST-to-ACK or reconciliation latency above 2 seconds** during entry/exit windows.
3. **p95 above 500 ms** when a regional shadow VPS demonstrates a stable reduction of at least 300 ms on the same endpoints.
4. **Missed entry or force-exit deadline rate above 0.1%** over at least 2,000 observed boundaries.
5. **Unknown-write events unresolved before the next safety deadline**.
6. **More than 1 bp of estimated mean execution shortfall** attributable specifically to the home route rather than the fixed +12-second policy or passive fill selection.
7. **Host unavailability above 0.1% of armed boundaries**, including suspend, reboot, ISP loss, and watchdog failure.
8. The strategy scales to multiple symbols such that rate budgeting, reconciliation, or CPU scheduling creates deadline contention.

These are recommended engineering gates. They are intentionally much stricter for safety than for ordinary data collection.

### 10.2 A/B the route before migrating

Run a VPS shadow observer without credentials or orders. At the same timestamps, both home and VPS hosts request server time, klines, and book ticker. Compare paired observations:

- p50/p95/p99 RTT;
- first-new-bucket visibility;
- response disagreement;
- outage rate;
- route stability;
- and cost of host operation.

A paired design controls for Binance load at that moment. If the VPS is 200 ms faster but both see the new bucket at +1.2 seconds and the production policy waits until +12 seconds, migration does not recover the ten-second policy gap. If the home path has repeated multi-second outages near close, the VPS has immediate safety value.

Regional public data suggest Tokyo/nearby Asian regions can be faster, but the measurements vary from **23 ms** indicative ticker RTT to different order-ranking results [22][41]. Select location by your paired fapi measurements, not by a static claim that Binance "is in Tokyo."

### 10.3 The single design change that most reduces the timing handicap

**Replace cron-spawned jobs with one resident, warm, systemd-supervised state machine that precomputes before the boundary and submits immediately after observed prior-bar finality.**

This one change attacks multiple components:

- eliminates ten-minute misalignment;
- avoids process-start jitter;
- reuses DNS/TCP/TLS sessions;
- maintains server-time offset continuously;
- preloads the model and data;
- turns fixed +12 seconds into measured finality wait;
- preserves order state across the bar;
- supports deterministic reconciliation;
- and stages the exit with monotonic deadlines.

It keeps the user's REST-only constraint. It does not require WebSocket or a VPS. It is more valuable now than moving an unchanged cron job closer to the exchange.

A concrete operating sequence is:

1. At T-60s, refresh health, funding, exchange metadata, and server offset.
2. At T-5s, precompute all features not dependent on the final prior-bar values.
3. At T, start rapid, header-aware REST confirmation of prior-bar finality.
4. At first stable confirmation, complete the small feature delta and submit.
5. Manage TP and state through REST queries.
6. At T_close-30s, begin staged exit.
7. Before the hard deadline, force residual and verify flat.
8. At T_close+1s, reconcile and write the complete bar row.

**Section decision:** Do not require a VPS yet for research. Require one when measured tails or safety violations cross explicit gates. Adopt the resident process immediately.

## 11. Synthesis: Economics, Timing, Market Structure, And Reliability

### 11.1 Four mechanisms, four different remedies

| Mechanism | Present magnitude/evidence | What it threatens | Correct remedy |
|---|---|---|---|
| Explicit cost | 6 bps modeled round trip | Net expectancy | Trade selection and fee-aware testing |
| Horizon mismatch | About 8-10 bps expected absolute at entry; 6-8 bps at early close proxies | Label fidelity and variance | Timestamp-correct replay and earlier submission |
| Network/route | Tens to hundreds of ms in public examples; exact home fapi tails unknown | Tail safety, occasional slippage | Keepalive, Ethernet, measurement, then VPS |
| Passive fill selection | No historical L2; Demo fills not production truth | Fill rate and adverse selection | Actual fills, unfilled counterfactuals, recorder |
| Funding clocks | 8h/4h/possible 1h schedules | Returns, flow, funding payment | Dynamic funding strata |
| Laptop state | Suspend, clock, process, connectivity | Stale entry and cross-bar carry | Resident state machine and watchdog |

The non-obvious conclusion is that "latency" is not one thing. Your largest known timing handicap is self-imposed horizon mismatch, not propagation from home to Binance. Geographic RTT matters only after the process stops waiting unnecessarily and after the model is trained on actual execution time.

### 11.2 The 0.849% range both helps and misleads

The observed range provides enough movement that an 8-11 bp gross hurdle is not absurd. It also implies that prices can move several target multiples during a 45-second delay. The same volatility that offers TP opportunity makes open-price labels fragile.

The **64.4% range >=0.6%** statistic similarly has two faces. It says large-enough bars are common. It does not identify direction, path, post-entry availability, fill, or net profitability. A late-entry model might select bars whose favorable excursion already occurred. Conversely, if the signal becomes more reliable after observing the first 30 seconds, redefining the strategy as an open+30 system could improve it. That would be a legitimate new strategy, not proof that open execution was feasible.

### 11.3 The close evidence contains a key contrast

Equity MOC evidence shows real predictable imbalance and measurable impact, including an average 17.7-bp estimate for a 1% ADV auction trade [28]. Funding schedules create real crypto clock events [54]. Yet neither proves that every Binance quarter-hour boundary is predatory.

The correct synthesis is:

- predictable clocks can concentrate behavior;
- formal auction evidence establishes a mechanism, not direct CRV magnitude;
- funding boundaries deserve special strata;
- your $100 order has negligible self-impact;
- passive fill selection and broad participant flow, not the market identifying your individual bot, are the credible concerns.

### 11.4 The statistical and engineering standards must meet

The existing promotion bar is strong against backtest selection. The execution ledger is strong against implementation fiction. Neither is sufficient alone.

A strategy ready for live capital should satisfy both:

1. statistical robustness across 11 folds;
2. execution robustness across actual timing and fills;
3. operational flatness at every bar boundary;
4. cost robustness at the conservative 6-bp floor;
5. regime robustness across funding and volatility states;
6. trial accounting from birth.

The target should remain **net per played bar**, while play-rate, hit-rate, and green-rate remain separate. This prevents a high win rate from hiding low opportunity or high forced-exit losses.

### 11.5 What is known, rejected, and still unknown

**Known from your verified inputs:** cost floor, Demo fee observations, oracle, 2% heuristic, range distribution summary, target, promotion standards, data inventory, and exact deployment constraints.

**Known from sources:** Binance kline schema and asynchronous API caveat; timeout/unknown-state and rate-limit behavior; regional latency order of magnitude; published one-minute volatility proxies; clock-time crypto effects at hourly/half-hour scales; equity close impact mechanisms; Binance funding schedules; systemd timer/suspend semantics; and residential broadband variability.

**Rejected:** open-price fill assumption for a +45-second entry; close-price fill assumption for an immediate T-30 fill; limit-only guarantee of no carry; automatic retry after unknown order status; a fabricated numeric CGNAT tax; a claimed published fapi p95 that the evidence does not provide; universal quarter-hour stop hunting; and live promotion from nominal bars alone.

**Unknown:** CRV's signed open+45-second drift; actual passive fill selection; local REST kline finality distribution; home-to-Demo and home-to-production order p95/p99; Demo-to-production execution transfer; and whether corrected net mean reaches 2-5 bps.

**Synthesis decision:** The stack is mechanically adequate for discovery but the current open-to-close economic claim is not yet validated. The path to an answer is well defined and does not initially require streaming or colocation.

## 12. Top Three Ways These Conclusions Could Be Wrong

### 1. The Brownian volatility proxies may badly misdescribe CRV at selected entries

The **8-10 bp** central 45-second absolute-move estimate comes from a Brownian translation of the **0.849% average range** and published BTC/ETH minute standard deviations [15]. CRV may have jumps, mean reversion, volatility clustering, spread effects, and selection-conditioned behavior that violate square-root scaling. The model may deliberately choose quiet bars whose first 45 seconds move only 1-2 bps, or explosive bars whose movement is 30 bps.

Why this could change the verdict: if selected CRV bars have sub-2-bp implementation differences and stable fills, timing bias is much smaller than estimated. If they have larger continuation, the report understates the problem.

How to falsify it: calculate empirical side-adjusted and absolute `open -> 10s/20s/30s/45s/60s` returns on the full 400-day CRV one-minute/trade sample, then separately on out-of-sample played signals. Use aggregate trades for sub-minute work. Confidence in the current proxy-scale conclusion: **70%**.

### 2. Demo and public REST behavior may not represent the live production order path

Public regional studies mix ticker, spot, Hummingbot, and vendor tests [24][22][41]. Demo matching, fees, liquidity simulation, and routing can differ from production. A home setup could look stable in Demo and fail under production load, or Demo could be worse and understate feasibility.

Why this could change the verdict: the recommended Demo/shadow phase might estimate code correctness but not real fill probability or fee class. A production canary could reveal much lower or higher execution shortfall.

How to falsify it: after safety and policy approval, run minimum-size, predeclared production canaries with the same deterministic ledger, while keeping the model decision frozen. Compare paired endpoint RTT, acknowledgement, fill, fee, partial, cancel, and close distributions. Confidence that Demo alone is insufficient: **95%**.

### 3. A real quarter-hour CRV flow effect may exist despite weak published evidence

The research found hourly and half-hour crypto patterns, funding clocks, and price-jump predictability, but not a replicated CRV 15-minute boundary effect [27][42][63]. Absence of located evidence is not evidence of absence. Algorithmic bars, liquidation engines, indicator users, and exchange processes could cluster around quarter hours.

Why this could change the verdict: first-45-second drift might be systematically favorable or adverse by side and UTC bin, not centered noise. Likewise, close-30 flow may have repeatable reversal or continuation.

How to falsify it: pre-register second-level bins around all quarter-hour boundaries, compare against matched non-boundary windows, stratify funding and liquidation regimes, and correct for multiple testing. Replicate across periods and at least one other liquid altcoin. Confidence in rejecting a universal stop-hunt claim: **85%**; confidence that there is no CRV-specific effect: only **40%**.

## Final VERDICT

### Explicit calls

| Item | Call | Confidence | Reason |
|---|---|---:|---|
| Home CachyOS + residential CGNAT + REST for Demo research | **ADOPT** | **90%** | Request volume is low; measurement value is high; no evidence requires colocation for a 15m experiment |
| Quarter-hour aligned scheduler | **ADOPT WITH CHANGE** | **95%** | Alignment is necessary, but use a resident monotonic process rather than cron-spawned jobs |
| Fixed +12s settle | **ADOPT TEMPORARILY / THEN RETEST** | **80%** | Safe as an initial cushion, but not evidence-based until REST finality is measured |
| Nominal bar-open fill when actual fill is +10-60s | **REJECT** | **99%** | It trades a different price and possibly a selected subset of signals |
| Nominal bar-close fill when passive exit is posted T-30 | **REJECT** | **99%** | Immediate fill exits early; non-fill can cross the boundary |
| Passive limit-only close under a no-carry rule | **REJECT** | **98%** | Limit orders cannot guarantee completion by time |
| Reduce-only staged close plus final force action | **ADOPT** | **92%** | Makes the hard horizon operationally coherent, subject to measured deadlines |
| Naked retry after timeout | **REJECT** | **99%** | Binance explicitly warns execution status may be unknown [61] |
| Conservative 0.06% cost floor | **ADOPT** | **90%** | It matches the supplied fee-plus-slip model and avoids Demo fee optimism |
| 0.02%-0.05% net target | **ADOPT AS A RESEARCH HURDLE** | **75%** | Honest and explicit, but 2.9x-7.25x the stated 2%-of-oracle result |
| Strategy currently achieves that target | **UNKNOWN** | **98%** | No timestamp-correct CRV fill ledger yet |
| Published Binance REST kline flush p95 | **UNKNOWN** | **99%** | No authoritative distribution was found |
| Home-to-fapi order p95/p99 | **UNKNOWN** | **99%** | Must be measured on the actual route |
| Universal 15m stop-hunt/close predation | **REJECT** | **85%** | Evidence supports toxicity and scheduled effects, not this universal claim |
| Immediate VPS requirement | **REJECT** | **85%** | Seconds of local/policy delay dominate current public millisecond comparisons |
| VPS after stated tail/safety gates fail | **ADOPT** | **90%** | Then the move addresses measured rather than imagined constraints |
| Live-capital promotion now | **REJECT** | **97%** | Rule fidelity, fill selection, route tails, and production transfer are unresolved |

### Bottom line

A 15-minute CRVUSDT grid is **mechanically executable** from the stated home laptop using REST. It is **not yet executable as the current open-to-close model describes it**. At entry+45 seconds and close-30 seconds, it is an approximately **13-minute-45-second actual holding-window system**, not a full 15-minute system. Transparent volatility calculations put the expected absolute endpoint mismatch around **10-12 bps combined**, larger than the **2-5 bp net target** and comparable with or larger than the **8-11 bp required gross edge**.

That does not prove the live bias is negative. It proves the bias is too large to ignore and its sign is empirical.

The immediate program is:

1. Replace cron with the resident warm systemd-supervised state machine.
2. Measure all 96 boundaries for at least 30 days.
3. Persist the exact execution-truth fields listed above.
4. Rebuild TP and force-exit outcomes from actual timestamps.
5. Use a staged reduce-only close that can satisfy no-carry.
6. Apply actual commissions, funding, unfilled orders, and timeout reconciliation.
7. Re-run the 11-fold promotion tests on timestamp-correct net returns.
8. A/B a VPS only after local hardening, and migrate when explicit tail or safety gates fail.

**Final call: ADOPT for Demo/shadow execution; REJECT live deployment and nominal open/close fills; UNKNOWN economic alpha until the execution ledger is populated. Overall confidence: 93%.**

## References

1. *Cryptocurrency volatility: A review, synthesis, and research agenda - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0275531924002654
2. *systemd.guru*. https://systemd.guru/documentation.html
3. *Client Challenge*. https://www.jstor.org/stable/43186450
4. *Optimize tick-to-trade latency for digital assets exchanges and trading platforms on AWS | AWS Web3 Blog*. https://aws.amazon.com/blogs/web3/optimize-tick-to-trade-latency-for-digital-assets-exchanges-and-trading-platforms-on-aws
5. *Aggregate Trade Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Aggregate-Trade-Streams
6. [
			Binance's New Funding Intervals: What Crypto Traders MUST Know! | Cryptodamus		](https://cryptodamus.io/en/articles/news/binance-s-funding-shift-how-it-impacts-your-crypto-trades-2025-update)
7. *Liquidation Order Streams | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Liquidation-Order-Streams
8. *systemd.guru*. https://systemd.guru/
9. *Perpetual Futures Basis Arbitrage: Complete.*. https://coincryptorank.com/blog/perpetual-basis-arbitrage
10. *Binance Developer Docs*. https://developers.binance.com/en/docs/products/spot/rest-api
11. *Variance Decomposition and Cryptocurrency Return Prediction*. https://www.scheller.gatech.edu/directory/research/finance/lee/pdf/crypto_variance_leewang_5feb2024.pdf
12. *systemd-timesyncd - ArchWiki*. https://wiki.archlinux.org/title/Systemd-timesyncd
13. *Bitcoin at High Frequency*. https://www.mdpi.com/1911-8074/12/1/36
14. *systemd/Timers - ArchWiki*. https://wiki.archlinux.org/title/Systemd/Timers
15. *Exploring asymmetries in cryptocurrency intraday returns and implied volatility: New evidence for high-frequency traders - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1057521924005490
16. *Binance API Closest Server Guide for Traders — VoiceOfChain Academy*. https://voiceofchain.com/academy/binance-api-closest-server
17. *Closing Auction: Immediate market impact, price drift and transaction cost of trading*. https://www.nyse.com/data-insights/closing-auction-immediate-market-impact-price-drift-and-transaction-cost-of-trading
18. *Bayesian Analysis of Bitcoin Volatility Using Minute-by-Minute Data and Flexible Stochastic Volatility Models*. https://www.mdpi.com/2227-7390/13/16/2691
19. *Math Finance*. https://www.imperial.ac.uk/media/imperial-college/faculty-of-natural-sciences/department-of-mathematics/math-finance/MORAND_CLEA_01805978.pdf
20. *Bitcoin Perpetual Futures Data*. https://www.emergentmind.com/topics/bitcoin-perpetual-futures-contract-data
21. *Cryptocurrencies Intraday High-Frequency Volatility Spillover Effects Using Univariate and Multivariate GARCH Models | MDPI*. https://www.mdpi.com/2227-7072/10/3/51
22. *A Latency Analysis of Binance Exchange Across AWS Regions*. https://viktoriatsybko.substack.com/p/an-analysis-of-binance-exchange-across
23. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/coin-margined-futures/market-data/rest-api/Kline-Candlestick-Data
24. *Low-latency Crypto VPS – Gunbot & Binance Ready*. https://www.edisglobal.com/blog/crypto-trading-vps
25. *Designing funding rates for perpetual futures in cryptocurrency markets*. https://arxiv.org/html/2506.08573v1
26. *Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both - ScienceDirect*. https://www.sciencedirect.com/science/article/abs/pii/S1062940822000833
27. *Intraday and daily dynamics of cryptocurrency - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S1059056024006506
28. *JFQ_2610259 1..36*. https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0F72910A79C5B42CF6E85F55164CE846/S0022109026102592a.pdf/div-class-title-price-impact-in-closing-auctions-opening-auctions-and-continuous-markets-a-benchmark-for-cost-of-trading-on-anomalies-div.pdf
29. *Future Algo - Algo Trading REST API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/advanced-trading-algo-trading/api/rest-api/future-algo
30. *Checking you are not a bot*. https://www.freedesktop.org/software/systemd/man/systemd.timer.html
31. *User Data Streams | Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/user-data-streams
32. *GitHub - mda590/cloudping.co: AWS Inter-Region Latency Monitoring · GitHub*. https://github.com/mda590/cloudping.co
33. *Configure CGNAT (Carrier-Grade NAT) IPs - Cisco*. https://www.cisco.com/c/en/us/support/docs/security/umbrella/225267-configure-cgnat-carrier-grade-nat-ips.html
34. *GitHub - supervik/crypto-exchanges-latencies-test: data and hummingbot script testing crypto CEX latencies · GitHub*. https://github.com/supervik/crypto-exchanges-latencies-test
35. *chrony – Documentation*. https://chrony-project.org/documentation.html
36. *Perpetual Futures Pricing - Ackerer - 2026 - Mathematical Finance - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/full/10.1111/mafi.70018
37. *REST Open API v1.0.0*. https://www.binance.th/api-docs/en
38. *One IP address, many users: Detecting CGNAT to reduce collateral effects*. https://blog.cloudflare.com/detecting-cgn-to-reduce-collateral-damage/
39. *Bitcoin intraday time series momentum - Shen - 2022 - Financial Review - Wiley Online Library*. https://onlinelibrary.wiley.com/doi/full/10.1111/fire.12290
40. *An Empirical Study of a Dynamic Stop Loss Strategy with Deep Reinforcement Learning on the NASDAQ Stock Market | Springer Nature Link*. https://link.springer.com/chapter/10.1007/978-3-031-78465-1_15
41. *Binance Server Location — AWS Tokyo | Arbitron*. https://arbitron.app/learn/binance-server-location
42. *Bitcoin wild moves: Evidence from order flow toxicity and price jumps*. https://ideas.repec.org/a/eee/riibaf/v81y2026ics0275531925004192.html
43. *Order Book | Binance Open Platform*. http://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Order-Book
44. *Binance Options API & WebSocket – Endpoints, Streams & Market Maker Guide | ,Binance Options REST API,Binance WebSocket,Binance Options APIs*. https://www.binance.com/en/support/faq/detail/fe0be251ac014a8082e702f83d089e54
45. *Synchronize time using chrony*. https://ubuntu.com/server/docs/how-to/networking/chrony-client
46. *Mass Adoption of NATs: Survey and experiments on carrier-grade NATs*. https://arxiv.org/pdf/2311.04658
47. *systemd Timer and OnCalendar Guide | CronWizard*. https://cronwizard.com/systemd-timer
48. *Liquidity Sweeps and Stop Hunts: What Market-Microstructure Research Actually Documents | IndicatorEdge*. https://indicatoredge.io/learn/liquidity-sweeps-stop-hunts-microstructure-research
49. *Query Order | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/trade/websocket-api/Query-Order
50. *GitHub - harshagl2002/Reducing-Latency-in-Crypto-Exchange: Reducing Latency between Binance Exchange and AWS servers in different availability zones · GitHub*. https://github.com/harshagl2002/Reducing-Latency-in-Crypto-Exchange
51. *Implementing a Secure Data Transmission Channel Based on Mesh VPN Under Limited IPv4 Addressing*. http://ijeais.org/wp-content/uploads/2026/6/IJAISR260605.pdf
52. *Trade - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/trade
53. *Binance Futures to Launch MUUSDT and SNDKUSDT Perpetual Contracts | Binance News on Binance Square*. https://www.binance.com/en/square/post/04-03-2026-binance-futures-to-launch-muusdt-and-sndkusdt-perpetual-contracts-308559121238081
54. *Important Updates on Funding Rate Settlement Frequency of USDⓈ-M Perpetual Contracts (2025-05-02) | Binance announcement,Binance news,Binance Futures*. https://www.binance.com/en/support/announcement/detail/3243c81a35bd4f0c86a37315c3dc96cc
55. *Symbol Order Book Ticker | Binance Open Platform*. http://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Symbol-Order-Book-Ticker
56. *Bitcoin wild moves: Evidence from order flow toxicity and price jumps - ScienceDirect*. https://www.sciencedirect.com/science/article/pii/S0275531925004192
57. *Binance Futures Will End Last Price Protected Period on USDⓈ-Margined GUAUSDT Perpetual Contract (2026-07-10) | Binance announcement,Binance news*. https://www.binance.com/en/support/announcement/detail/c4fce51c6060498497ec3e8a6ee8780f
58. *arxiv.org*. https://arxiv.org/pdf/1605.05606
59. *When Markets Never Sleep:  Intraday Liquidity Patterns and Volatility Effects in Cryptocurrency Trading by Aleksander R. Mercik, Barbara Bedowska-Sojka :: SSRN*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6401099
60. *An Empirical Study of a Dynamic Stop Loss Strategy with Deep Reinforcement Learning on the NASDAQ Stock Market | Springer Nature Link*. https://link.springer.com/content/pdf/10.1007/978-3-031-78465-1_15
61. *General Info | Binance Open Platform*. http://developers.binance.com/docs/derivatives/usds-margined-futures/general-info
62. *Binance Futures Will Launch MUUSDT and SNDKUSDT USDⓈ-Margined Equity Perpetual Contracts (2026-04-07) | Binance Support*. https://www.binance.com/en/support/announcement/detail/80549fadb3e447d1a859b8cedd0ccd69
63. *21Sep2021Bitcoin Intraday Time Series Momentum.R2*. https://centaur.reading.ac.uk/100181/3/21Sep2021Bitcoin%20Intraday%20Time-Series%20Momentum.R2.pdf
64. *302 Moved Temporarily*. https://obkio.com/blog-packet-loss
65. *USD-S Futures API | binance/binance-api-postman | DeepWiki*. https://deepwiki.com/binance/binance-api-postman/4.2-usd-s-futures-api
66. *Trade - Futures (USDⓈ-M) WebSocket API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/ws-api/trade
67. *Binance Developer Docs*. http://developers.binance.com/en/docs
68. *User Data Streams - Futures (USDⓈ-M) REST API | Binance Developer Docs*. https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/user-data-streams
69. *binance-futures-algo-endpoint-migration/README.md at main · MankhongGarden/binance-futures-algo-endpoint-migration · GitHub*. https://github.com/MankhongGarden/binance-futures-algo-endpoint-migration/blob/main/README.md
70. *General Info | Binance Open Platform*. https://developers.binance.com/legacy-docs/derivatives/usds-margined-futures/general-info
71. *chrony – chronyc(1)*. https://chrony-project.org/doc/3.3/chronyc.html
72. *chrony – chronyc(1)*. https://chrony-project.org/doc/2.4/chronyc.html
73. *General Info | Binance Developer Docs*. https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/general-info
74. *Broadband Speed Test – Check Download, Upload, Latency | Virgin Media *. https://www.virginmedia.com/broadband/speed-test
75. *Measuring Broadband America - Open Methodology | Federal Communications Commission*. https://www.fcc.gov/oet/mba/measuring-broadband-america-open-methodology
76. *chrony – chronyc(1)*. https://chrony-project.org/doc/4.8/chronyc.html
77. [
         How to Verify NTP Synchronization Using chronyc Commands on RHEL
    ](https://oneuptime.com/blog/post/2026-03-04-verify-ntp-synchronization-chronyc-commands-rhel-9/view)
78. *chrony – chronyc(1)*. https://chrony-project.org/doc/4.0/chronyc.html
79. *Measuring Fixed Broadband - Thirteenth Report | Federal Communications Commission*. https://www.fcc.gov/reports-research/reports/measuring-broadband-america/measuring-fixed-broadband-thirteenth-report
80. *Measuring Fixed Broadband - Eleventh Report | Federal Communications Commission*. https://www.fcc.gov/reports-research/reports/measuring-broadband-america/measuring-fixed-broadband-eleventh-report
81. *systemd.timer*. https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html
82. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
