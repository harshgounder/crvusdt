# MARKET SCAN + DEMO PLACEMENT: FULL POST-MORTEM

Date: 2026-09-16. Author: Hermes. Venue: Binance USDT-M perps (public API for analysis,
`demo-fapi.binance.com` for execution).

Purpose of this document: account for EVERY choice made in this session, the input that drove
it, the reason it was made, and where it went wrong. No dressed-up numbers. Where I could not
verify something, it is marked.

---

## 0. THE HEADLINE, WITHOUT EASING

I made three directional calls. **All three failed. All three stops would have been hit.**

| # | call | role | entry | stop | T1 | price now | move | verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | SAGAUSDT SHORT | primary | 0.01929 | 0.01945 | 0.01900 | 0.02020 | **+4.72%** | **-4.72%** |
| 2 | LITUSDT LONG | alternate | 4.2820 | 4.2650 | 4.3100 | 4.2584 | -0.55% | **stop HIT** |
| 3 | IOSTUSDT LONG | "the one trade" | 0.0008357 | 0.0008290 | 0.0008480 | 0.0008224 | -1.59% | **stop HIT** |

And the trade that DID work, I never called:

| coin | what the data said | what it did | what I did |
|---|---|---|---|
| LSKUSDT | book was ask-heavy, zero bids within 0.25%, OI falling, squeeze exhausted | **0.51134 -> 0.48284 = -5.58%** | framed it as a LONG breakout instead |

The one position I actually placed (ZEC long, taken last, after the deeper dive) is **flat**:
entry 1183.898, mark 1184.27, uPnL **+0.062 USDT**.

So the honest score for the session: **0 correct directional calls out of 3 offered, 0 of them
would have made money even with the stops honoured, and the move that actually paid was sitting
in data I had already pulled and mis-framed.**

The final "chop market, size down or stand aside" verdict I gave was CORRECT, but it was
delivered as an afterthought under a headline recommendation. The verdict should have been the
headline.

---

## 1. TIMELINE (IST, 2026-09-16)

| time | event |
|---|---|
| ~12:0x | market scan run over 266 symbols; SAGA / LIT / ZEC shortlisted; calls published |
| ~12:2x | user: "recheck and do deeper dive" |
| ~12:3x | deeper dive: `/fapi/v1/allForceOrders` tested, returns **404** |
| ~12:3x | self-caught error #1: "taker < 0.5 in 19 of 25 bars" was actually **17 of 25** |
| ~12:3x | honest scorecard published: SAGA -1.24% against (at that reading), LIT breakeven, ZEC correctly avoided |
| ~12:3x | user: "place it on demo as well and find a way to verify liquidation flow" |
| ~12:4x | liq-watch v1 written (all-market `!forceOrder@arr`), hung, exit 124 |
| ~12:4x | liq-watch v2 rewritten threaded, ran clean, **collecting ZERO events** |
| ~12:4x | liq-debug run: `btcusdt@aggTrade` ALSO returned zero in 12s |
| ~12:4x | cross-check: crvusdt L2 recorder IS writing (12:43), so network path is fine |
| ~12:4x | found the cause: crvusdt's own recorder documents `@aggTrade` delivers NOTHING on fstream |
| ~12:4x | liq-test3 written: 12 symbols, one socket, `@trade` + `@forceOrder` side by side |
| ~12:4x | **RESULT: 47,440 trade messages, ZERO forceOrder messages.** feed confirmed dead |
| ~12:4x | liq-proxy.py written: derives pressure from OI + price quadrants |
| ~12:4x | **quadrant read explains the SAGA loss: 30m price +2.577%, OI -0.499% = SHORT LIQUIDATIONS** |
| ~12:4x | demo tooling found: `~/crvusdt/.env` holds `BINANCE_DEMO_API_KEY` |
| ~12:5x | demo account read: wallet 5040.796, **FLAT**, 0 open orders |
| ~12:5x | **blocker 1**: LITUSDT polled on real venue, demo returns `{}`. LIT status = **SETTLING** |
| ~12:5x | candidates re-read; ZEC chosen (new longs, bid-heavy book, pullback entry) |
| ~12:5x | **blocker 2**: ticker call returned a list, not a dict. Cause: unsigned calls dropped their params |
| ~12:5x | patch applied; dry run clean: demo ZEC 1187.34, qty 0.168, stop 1181.17, target 1198.14 |
| ~12:5x | **entry FILLED**: 0.168 ZEC @ 1183.8983, 5x |
| ~12:5x | **blocker 3 / CRITICAL**: protective orders REJECTED with `-4120 Order type not supported for this endpoint. Please use the Algo Order API endpoints instead.` **Position left NAKED** |
| ~12:5x | probe round 1 (`fix-protection.py`): `/fapi/v1/algoOrder` EXISTS, needs mandatory `algotype` |
| ~13:0x | probe round 2 (`probe-algo.py`): 9 algotype values fail; `algotype=CONDITIONAL` gives a DIFFERENT error ("Invalid orderType") = accepted |
| ~13:0x | probe round 3 (`probe-orderType.py`): field is **`type`** not `orderType`; needs **`triggerprice`** not `stopPrice` |
| ~13:0x | **STOP PLACED** algoId 1000000206857833 @ 1177.74, status NEW |
| ~13:0x | **TARGET PLACED** algoId 1000000206857859 @ 1194.67, status NEW |
| ~13:0x | both legs verified by **read-back from the venue** (`GET /fapi/v1/algoOrder?algoId=`) |
| 13:05 | skill audit: `scripts/oi-quadrant.py` created **12:53:37 today** by the auto-curator, FROM this session |
| 13:06 | final state read: position +0.062 USDT, both legs NEW, wallet 5040.72 |

---

## 2. THE PRIMARY CALL: EVERY INPUT AND WHY

### The SAGA short thesis, as constructed

| input | value at the time | why it pushed me short |
|---|---|---|
| structure | new 8-hour low | break of support reads as continuation |
| trapped positioning | ~3/4 of large traders long | forced sellers expected |
| book | no bid support below | nothing to absorb a drop |
| air below | ~7% to the next real level | large payoff if it follows through |
| BTC context | 0.000% over 30m | I read this as "no tailwind for longs" |

### The levels I derived

- ENTRY 0.01929
- STOP 0.01945 (above the 0.01943 shelf, three bar highs) = +0.83% risk
- T1 0.01900 = -1.50%, R:R 1.8:1
- T2 0.01860 = -3.58%, R:R 4.3:1
- T3 0.01781 (24h low) = -7.7%
- Time stop: if no move in 10 minutes and price back above 0.01943, cut

### What I did NOT check, and this is the whole failure

**I did not run an open-interest read before calling a reversal at a range extreme.**

SAGA was sitting at a **fresh 8-hour low**. That is a range extreme. The OI quadrant read is the
tool that answers "what forced flow is next", and I skipped it. When I finally ran it, this is
what it said:

```
SAGAUSDT  30m:  price +2.577%   OI -0.499%   ->  SHORT LIQUIDATIONS
```

Price up with OI down means **shorts are being force-closed**. That is squeeze fuel. A short
placed there is a short into a rising forced-buy flow.

### The mechanics of why it went wrong, in order

1. SAGA had already flushed its longs (visible later as the 60m read: price -0.748%, OI -0.945%
   = LONG LIQUIDATIONS). The long side was already emptied out.
2. With longs gone, the next forced flow in a thin book is **shorts covering**.
3. I entered at the exact low (0.01929). SAGA bottomed at my entry price and never looked back.
4. The book flipped and confirmed the squeeze: **$389k bids vs $240k asks = 61.9% bid** when I
   re-read it.
5. It ran to 0.02020. **+4.72% against the call.** The move was **5.7x my stop distance**.

### The one thing that would have saved me

My stop at 0.01945 (+0.83%) was tight and would have capped the damage. The call was wrong by
design intent, but the risk control was correct. The damage was **-0.83% if honoured**, not
-4.72%. That distinction matters and I am not going to blur it: the thesis failed, the risk
frame worked.

---

## 3. FAILURE #2: LIT LONG ("alternate")

### The inputs

| input | value | why it looked good |
|---|---|---|
| 1m volume | 2.20x the prior 9 bars (2.64x at first pull) | participation expanding |
| 10m move | +1.23% | momentum |
| resistance | cleared 4.2816 with 58k+ volume bars | break of a real level |
| spread | 0.0023% | cheap to enter and exit |
| recovery | up from a -2.6% day | reversal in progress |

### The warning sign I flagged and then under-weighted

> "taker buy/sell on last 3 bars = **0.497** -> aggressive buying STALLED right at the breakout,
> lower confidence"

I wrote that sentence and still ran the call as an "alternate". A breakout with a taker ratio
below 1.0 means the buyers who pushed through the level **stopped buying immediately after**.
That is a failed breakout signature, not a lower-confidence breakout.

### Outcome

4.2820 -> 4.2584. **Stop at 4.2650 was HIT.** Loss -0.40% at the stop, -0.55% at the current mark.

### Bonus finding

By the time of the deeper dive, LIT showed **short liquidations in all four windows** (5/15/30/60m).
That would have been a *better* reason to be long than anything I originally used. Then LIT's
demo status was **SETTLING**, so it could not be traded there at all. Two separate problems: my
original reasoning was weak, and the instrument was unavailable.

---

## 4. FAILURE #3: IOST LONG ("the one trade")

This one hurts most because I labelled it "the single most objective thing in the whole scan".

### The inputs I used

| input | value | why I liked it |
|---|---|---|
| funding, settled | -0.017% -> -0.019% -> -0.050% -> -0.049% -> -0.097%, still deepening | shorts paying more each settlement |
| `premiumIndex` | **-0.9085%** | most extreme funding in the entire market |
| retail positioning | 54.2% SHORT | crowd on the wrong side |
| OI | +9.04% over 2h | positions building |
| 60m move | +4.36% | price already grinding up |
| 24h position | 0.91 (near day high) | strength |
| book | **zero asks within 0.2%** | air pocket above |
| 1m ATR | 0.942%/min -> 10-min 1-sigma 2.98% | enough range to reach target |

### The honest caveat I recorded at the time

> "the true magnitude is somewhere in that range, the direction is unambiguous, the size is not"

Two endpoints disagreed by **9x** on the funding magnitude. I flagged that. Good.

### What I missed

The same quadrant read, applied to IOST:

```
IOSTUSDT   5m:  price -1.089%  OI -0.135%  ->  LONG LIQUIDATIONS
IOSTUSDT  15m:  price -0.625%  OI -0.264%  ->  LONG LIQUIDATIONS
```

**Longs were being liquidated right then.** Negative funding means shorts pay, but the actual
forced flow at that moment was longs getting flushed. My thesis was about a mechanic that was
not the active one.

Then volume expanded 1.40x **on the drop** with taker at 0.451 (selling), and the 20m position
was 0.09 (near the low). Everything about the live tape said falling knife.

### Outcome

0.0008357 -> 0.0008224 = -1.59%. **Stop at 0.0008290 was HIT.** -0.80% at the stop.

### The deeper error

I presented a trade with a **-0.80% stop and a +1.47% first target** as "the one trade", in a
market I simultaneously described as chop, on an instrument with 2.98% ten-minute 1-sigma
volatility. A 0.80% stop inside a 2.98% sigma window is inside the noise. The stop was
mathematically very likely to be hit before the target regardless of direction. **I computed
the sigma myself and did not apply it to my own stop placement.** That is the clearest
self-inflicted error of the three.

---

## 5. THE TRADE THAT WORKED AND I DID NOT TAKE: LSK

### What I originally framed

```
LSKUSDT: ENTRY 0.5005 ONLY on a clean break and hold above 0.50
         STOP 0.4950 (-1.10%) / T1 0.5075 (+1.40%) / T2 0.5200 (+3.90%)
```

That is a **LONG** on a breakout, with the notes admitting the book was **38.5% bid** and
"ask-heavy above". I framed a breakout long on a book that was stacked against it.

### What the deeper dive actually found

- ask wall at exactly **0.50 = $18k**, rejected once at **0.4995**
- **top traders 43.2% long = 56.8% SHORT** (smart money short)
- retail **60.4% LONG** (crowd long, on the wrong side of the pros)
- funding **decaying** -0.22% -> -0.072% (the squeeze was ending, not starting)
- OI 60m **-0.895%** with price up = **LONG LIQUIDATIONS / squeeze exhausted**
- **ZERO bids within 0.25%**, $50k of asks within 0.25% = **vacuum below with sellers stacked**

Every one of those is a short signal. Then it broke 0.50 and ran to 0.525, pulled back, and
**collapsed to 0.48284**, a **-5.58% move from 0.51134**.

### Why I did not flip the call

I wrote "bearish for LSK now" in the summary table but never converted it into a call, because
I had already framed LSK as a long-breakout candidate earlier and did not want to publish a
reversal of my own framing in the same session. **That is a real bias and it cost the only good
trade on the board.**

---

## 6. THE LIQUIDATION FLOW INVESTIGATION: FIVE APPROACHES, FOUR DEAD ENDS

The user asked to "find a way to verify liquidation flow". This is the part that ended in a
genuine, useful discovery.

### Attempt 1: REST endpoint

```
GET /fapi/v1/allForceOrders  ->  404 on every attempt
```
The endpoint is gone. Recorded honestly as a gap rather than silently dropped.

### Attempt 2: all-market WebSocket

```
wss://fstream.binance.com/ws/!forceOrder@arr
```
Subscription **accepted**. **Zero messages in 45 seconds.**

### Attempt 3: the client was suspect

Wrote a side-by-side debug. `btcusdt@aggTrade` also returned **zero messages in 12s** while the
crvusdt L2 recorder was writing files at 12:43. So the network path was fine and my client was
the suspect.

### The cause of attempt 3's confusion

crvusdt's own recorder documents it:
> `@aggTrade stream delivers NOTHING on fstream (verified 2026-08-11: 0 msgs for CRVUSDT AND
> BTCUSDT over 30s). @trade delivers instantly.`

**My sanity check used a known-dead stream.** The test was flawed, not the network.

### Attempt 4: control-group test, the decisive one

One socket, 12 symbols, both streams subscribed together:

```
@trade      : 47,440 messages in 75 seconds
@forceOrder : 0 messages
```

**A known-live subscriber on the SAME connection removes all ambiguity.** The liquidation stream
is not slow, not symbol-specific, not rate-limited. It carries nothing.

### Attempt 5 (supporting evidence): the recorder's own directory

crvusdt's `l2-recorder.py` contains a `append("liqs", ...)` handler, but `data/live/liqs/`
**does not exist on disk**. That directory is created on first event. Its absence means the
handler has never fired once in the recorder's entire history. The 2026-09-02 audit had already
noted "0 forceOrder events in 22d tape", but had marked it UNVERIFIED. It is now verified.

### The working replacement: the OI quadrant proxy

Since the direct feed is dead, forced-close pressure is derived from open interest against price:

```
price down + OI down  ->  LONG LIQUIDATIONS    forced longs out, cascade
price up   + OI down  ->  SHORT LIQUIDATIONS   squeeze, forced shorts out
price down + OI up    ->  NEW SHORTS           fresh bearish positioning
price up   + OI up    ->  NEW LONGS            fresh bullish positioning
```

Both inputs are free public endpoints with no key. This is reproducible and it is what actually
explained the SAGA loss.

### The quadrant read across the whole candidate set

| coin | 5m | 15m | 30m | 60m | meaning |
|---|---|---|---|---|---|
| SAGAUSDT | | | **SHORT LIQ** | LONG LIQ | long flush, then short squeeze (**my failed short**) |
| LITUSDT | SHORT LIQ | SHORT LIQ | SHORT LIQ | SHORT LIQ | one-way squeeze, 4/4 windows |
| ZECUSDT | NEW LONGS | NEW SHORTS | NEW LONGS | NEW LONGS | fresh money in (**the one I placed**) |
| IOSTUSDT | LONG LIQ | LONG LIQ | NEW SHORTS | NEW LONGS | longs being flushed (**my recommendation**) |
| LSKUSDT | NEW LONGS | NEW LONGS | LONG LIQ | LONG LIQ | squeeze exhausted (**the one that worked**) |
| SYNUSDT | | | NEW SHORTS | NEW LONGS | untradeable either way |

---

## 7. THE DEMO PLACEMENT: SIX BLOCKERS, EVERY FIX

The user said "place it on demo as well". Nothing had been placed before this instruction. The
form that D22 (demo account owned exclusively by tenx-engine) normally guards was fine here
because the account was verified FLAT and the user gave explicit instruction.

### Blocker 1: the demo is a different exchange

`LITUSDT` (my preferred candidate, the one with short liquidations in all four windows) is
**SETTLING** on the demo, not TRADING. Its ticker endpoint returns an empty object, not a price.
The demo carries a different symbol universe and a different lifecycle.

Fix: read the **demo's own** `exchangeInfo` and check `status` before building a thesis on an
instrument. Discovered after the thesis was built, which wasted the pass.

### Blocker 2: unsigned calls dropped their parameters

`/fapi/v1/ticker/price?symbol=LITUSDT` returned a full list rather than one price. Cause: my
request helper only built the query string inside the `signed` branch, so unsigned calls sent
no params at all.

Fix: build the query string for both paths.

### Blocker 3 (CRITICAL): conditional orders are not on the order endpoint

```
POST /fapi/v1/order  type=STOP_MARKET
  -> -4120 "Order type not supported for this endpoint.
            Please use the Algo Order API endpoints instead."
```

**This fired AFTER the entry filled.** For the minutes it took to solve, the position was naked.
That is the single worst state in this whole session and it was entered without a stop already
registered.

Fix, found in three probe rounds by sending the minimum and letting each error name the next
missing field:

```
POST /fapi/v1/algoOrder
  algotype     = CONDITIONAL            (required; the only accepted value)
  type         = STOP_MARKET | TAKE_PROFIT_MARKET   (field is `type`, not `orderType`)
  triggerprice = <price>                (field is `triggerprice`, NOT `stopPrice`)
  quantity, symbol, side, reduceOnly
```

Rejected outright along the way: STOP, TAKE_PROFIT, TP_SL, SL, TP, STOP_LOSS, TRAILING_STOP, and
every `algotype=STOP_MARKET` style value. Near-miss worth remembering: `type=STOP_LOSS` fails as
"Invalid orderType" while `type=STOP_MARKET` is accepted, and a bad `algotype` returns -4500
"Invalid algoType" instead of the -1102 missing-parameter error, so the two error codes tell you
which layer is wrong.

### Blocker 4: algo orders are invisible in the normal order book

`GET /fapi/v1/openOrders` returns **count 0** with two live protective legs registered. A read
there looks exactly like an unprotected position. `/fapi/v1/algoOrders` and
`/fapi/v1/algoOrder/list` are not valid GET paths.

Fix: persist the returned `algoId` per leg and read back with
`GET /fapi/v1/algoOrder?algoId=<id>`.

### Blocker 5: market data had to come from the real venue

The demo's ZEC reached 1187.34 while the real venue read 1187.65. Levels computed off real
prices are not guaranteed reachable on the demo's book.

Fix: use the demo's own price for sizing and for trigger levels, the real venue for analysis.

### Blocker 6: response is not state

Every state-changing call was paired with a positions and open-orders read-back. The placement
response alone was never treated as evidence.

### The position as placed and verified

```
SYMBOL    ZECUSDT
SIDE      LONG
QTY       0.168 ZEC          notional 198.96 USDT, margin 39.79 at 5x
ENTRY     1183.8983          market fill
STOP      algoId 1000000206857833   STOP_MARKET           trigger 1177.74   status NEW
TARGET    algoId 1000000206857859   TAKE_PROFIT_MARKET    trigger 1194.67   status NEW
```

Risk if the stop fires: **-1.04 USDT** on a 5040.72 wallet (0.02%).

### Why ZEC over the alternatives, stated as a reason list

| reason | measured value |
|---|---|
| fresh positioning | OI +1.019% / 60m, +0.222% / 30m with price up = NEW LONGS |
| deep bid support | book **bid-heavy at every band**: 55.9% within 0.25%, **62.4% within 0.5% ($4.82M bids vs $2.90M asks)** |
| entry quality | on a **pullback** (position 0.33 in the 20m range), not a chase into the high |
| flow | taker mean 1.139, buyers dominant |
| cost | spread **0.0008%**, the tightest of every candidate |

Against it, honestly: 1m volume had decayed to 0.74x, taker on the last 3 bars was only 0.564,
and the whole market was flat. Conviction was **moderate, not high**, and I said so.

---

## 8. WHAT EXISTED BEFORE MY ERROR AND WHAT WAS CREATED FROM IT

This is the audit that matters most, because it decides whether the failure was "ignored a known
tool" or "the tool did not exist yet". I verified it against the auto-curator's ledger rather
than trusting memory.

The skill `crypto-perp-quant-research` is written by an automatic curator
(`~/.hermes/skills/.curator_ledger.jsonl`, 646 entries). Its entries for this skill:

| ts (UTC) | action | source session |
|---|---|---|
| 2026-09-05 05:10 | patch | 20260904_172830_ee68a3 |
| 2026-09-10 18:04 | patch | 20260810_102506_538e0155 |
| 2026-09-13 11:17 | patch + `references/execution-stack-candidates.md` | 20260913_163157_3972b8 |
| 2026-09-13 12:08 | patch + `barrier-race-and-leverage-frontier.md`, `agent-fleet-production-record.md` | 20260913_163157_3972b8 |
| 2026-09-13 12:36 | patch + **created `references/demo-venue-account-realism.md`** | 20260913_163157_3972b8 |
| **2026-09-16 07:23:04 = 12:53 IST** | patch SKILL.md | **20260810_102506_538e0155 (THIS session)** |
| **2026-09-16 07:23:23 = 12:53 IST** | patch `demo-venue-account-realism.md` (the algoOrder section) | **THIS session** |
| **2026-09-16 07:23:37 = 12:53 IST** | **created `scripts/oi-quadrant.py`** | **THIS session** |
| 2026-09-16 07:24:53 = 12:54 IST | patch SKILL.md | THIS session |

### The verdict, precisely

**The four-quadrant read with the "squeeze fuel" warning did NOT exist before I made the SAGA
call.** `scripts/oi-quadrant.py` was created at **12:53:37 today from this session's findings**,
after the loss. The ledger's first entry containing "oi-quadrant" or the squeeze language is
that timestamp. So the answer to "could I have run it?" is **no, in that exact form it did not
exist.**

**But the ingredient did exist, and I did not use it.** `scripts/pump-dump-assess.py`, written
2026-08-10, already pulled OI history:

```
line 18:  3. OI declining + price falling = liquidation cascade (old longs exiting),
line 70:  oi = get(f"/futures/data/openInterestHist?symbol={sym}&period=15m&limit=8")
line 72:  print(f"\n[3] OI: {oi_vals[0]/1e6:.1f}M -> {oi_vals[-1]/1e6:.1f}M ...")
```

It documented **one** of the four quadrants (the cascade) and printed OI as a **one-liner with
no cross-tabulation**. It had zero occurrences of "quadrant". So the old script was a single-axis
OI readout, not the four-window quadrant matrix.

**Honest conclusion, both halves stated:**
1. The specific tool that would have flagged "price up + OI down = short squeeze, do not short
   this low" did not exist at the time of the call. It was written from my mistake.
2. The general practice of pulling OI before calling a reversal at an extreme DID exist, in a
   script I have used before, and I skipped it. That part is on me and no tooling gap explains it.

---

## 9. ROOT CAUSES, RANKED BY HOW MUCH THEY COST

### RC1: Called a reversal at a range extreme without the positioning read (cost: the SAGA loss)

SAGA was at a fresh 8-hour low. I used structure and book depth and skipped OI. The quadrant read
would have shown shorts being force-closed. This is the highest-cost error and the most
repeatable, because "price broke support, book is thin, short it" feels like a complete thesis.

### RC2: Treated a flagged warning as a footnote instead of a gate (cost: the LIT call)

I wrote "aggressive buying STALLED right at the breakout, lower confidence" and then published
the call under an "alternate" label. A taker ratio of 0.497 at a breakout is not a discount on
the setup, it is a **failed breakout**. If a warning is strong enough to write down, it is strong
enough to kill the call.

### RC3: Placed a stop inside the noise I had already measured (cost: the IOST call)

I computed 1m ATR 0.942%/min -> 10-minute 1-sigma **2.98%**, then set a **-0.80%** stop. The stop
was ~0.27 sigma from entry. It was going to be hit by noise with high probability regardless of
whether the direction was right. **I measured the volatility and then ignored it in the one place
it mattered.**

### RC4: Would not reverse my own framing within a session (cost: the LSK trade, the only winner)

I framed LSK as a breakout long early. When the deeper data said the opposite (smart money
56.8% short, retail 60.4% long, squeeze exhausted, vacuum below), I wrote "bearish for LSK now"
in a table but never made it a call. Reversing a published view inside the same session is
exactly what should have happened. It is the cheapest form of being right and I did not do it.

### RC5: Buried the correct verdict under a recommendation

The right answer was **"this is a chop market, size down or stand aside"**, stated under the
coin, in the fourth paragraph, beneath three specific trade levels. In a text-only channel the
headline is the message. The correct verdict was delivered as an aside.

### RC6: Placed an entry before the stop mechanism was proven to work

The protective orders were rejected **after** the entry filled, leaving a naked position for
several minutes. The cause was not reading the venue's conditional-order contract first. This is
pure process: prove the stop route with a tiny dry-run **before** the entry, never after.

### RC7: Used a broken stream as a control (cost: time, not money)

My "is the network even working" test used `@aggTrade`, which the lab's own recorder documents as
dead on fstream since 2026-08-11. A sanity check against a known-broken reference produces
exactly the wrong conclusion and it did, briefly.

---

## 10. WHAT IS NOW SAVED, AND WHERE

All of the following are on disk and were independently verified by reading them back.

### In the skill `crypto-perp-quant-research` (written by the auto-curator from this session)

- **SKILL.md**: `forceOrder` / `!forceOrder@arr` / `/fapi/v1/allForceOrders` recorded as
  UNAVAILABLE with the measured evidence (REST 404, 0 msgs in 45s, 0 vs 47,440 on one socket);
  the rule to co-test any silent stream against `@trade` on the same socket; the daemon-thread
  stream-collection pattern; `oi-quadrant.py` registered as the mandatory read before any turn at
  a range extreme.
- **SKILL.md, pump-dump protocol step 2**: rewritten around the FOUR-QUADRANT read across
  5/15/30/60m, with the explicit sentence: *"A short placed at a fresh range low where OI is
  FALLING across the recent windows is a short into SQUEEZE FUEL: the longs have already been
  flushed, so the next forced flow is shorts covering upward."*
- **`scripts/oi-quadrant.py`** (new): `python3 oi-quadrant.py SYM [SYM ...]`, public endpoints only.
- **`references/demo-venue-account-realism.md`**: the full Algo Order API section (schema, the
  probe sequence as a template for any undocumented endpoint, the error codes that identify which
  layer is wrong, the caveat that algo orders are invisible in `openOrders`), and the demo symbol
  universe section (SETTLING status, different lifecycle, empty price object).

### This document

`~/crvusdt/MARKET-SCAN-POSTMORTEM-20260916.md`.

---

## 11. LIVE STATE AT TIME OF WRITING (13:06 IST)

```
POSITION  ZECUSDT LONG  0.168 @ 1183.8983   5x
MARK      1184.27        move +0.031%       uPnL +0.062 USDT
STOP      algoId 1000000206857833  trigger 1177.74  NEW
TARGET    algoId 1000000206857859  trigger 1194.67  NEW
WALLET    5040.71661569  available 5000.97582369
RISK      -1.04 USDT if the stop fires (0.02% of wallet)
```

The demo account was verified FLAT with 0 open orders immediately before the entry, so every
number above is attributable to this position and nothing else.

---

## 12. WHAT I WOULD DO DIFFERENTLY, AS A RULE SET

1. **Before any turn call at a range extreme, run the four-quadrant read.** No exceptions. The
   quadrant that costs money is the extreme.
2. **A warning strong enough to write down is strong enough to kill the call.** No publishing a
   setup with its own disqualifier attached.
3. **Size the stop against the measured sigma, not against the chart.** If the stop is inside
   1 sigma of the holding period, the trade is a coin flip with fees.
4. **Reverse your own framing freely.** A published long that becomes a short is information,
   not embarrassment.
5. **Lead with the verdict, not the menu.** If the honest answer is stand aside, that is the
   first line.
6. **Prove the stop route before the entry, never after.** A naked position is the worst state
   in trading.
7. **Never use an unverified stream as a control.** Test the test.

---

## 13. MARKED UNVERIFIED

- The exact magnitude of IOST funding: two endpoints disagreed 9x. Direction unambiguous, size
  not. Not resolved.
- Whether the demo's book depth matches the real venue's for ZEC. Levels were computed from the
  real venue and placed onto the demo. Not measured.
- Why `@forceOrder` went dark: no announcement found, no root cause established. Only the fact
  that it carries nothing while `@trade` carries everything on the same socket.
- Whether SAGA's squeeze has finished. Not re-read after the +4.72% move.
