# VENUE-CONTRACT-FAPI-DEMO.md: what demo-fapi does differently (verified 2026-09-05)

> Read this BEFORE porting the paper loop to any other venue (real
> Binance testnet, real mainnet, or another exchange). Every claim is
> execution-verified on demo-fapi (fapi demo, CRVUSDT) during the
> 09-04/09-05 incident audit; nothing here is folklore. Where a venue
> difference would change connector behavior, the connector code path
> is named.

## 1. The contract facts (each with the evidence that proved it)

V1. CLIENT ORDER ID REWRITE ON POST.
    We send clientOrderId=<our 20-hex cid>. The venue mints and keeps
    its OWN clientOrderId (e.g. 'V6Wp332Kw...'-style base62) instead.
    Our cid survives in the order's identity as far as orderId goes,
    but every GET endpoint reports the VENUE's string, not ours.
    Evidence: allOrders pull shows exchange-side cids that never
    appear in fill-log; connector's own cids (fd16cfa448..., proven
    verbatim in fill-log) are absent from the venue response cids.

V2. userTrades RETURNS clientOrderId='None' (string) ON EVERY ROW.
    Not null: the literal string 'None'. The consequence is total:
    every fill-resolution path that keys off clientOrderId is blind
    on this venue. This is THE root cause of the 09-04 hourly
    re-arm incident (AUDIT-20260905-HOURLY-LOOP.md).
    Evidence: /tmp/exchange_audit.py v2 dump, all 20+ trade rows.
    Connector response: fix9-o camera (match by orderId, the only
    stable join key) + fix9-k-v2b (account-truth completion does not
    need ANY fill visibility).

V3. orderId IS THE STABLE JOIN KEY.
    POST response carries orderId (int); userTrades rows carry the
    same orderId. This is the only working order<->trade join on
    demo-fapi. Proven live: the 09-05 repair SELL booked 9 FILL rows
    via this linkage (order_id 300468219, cio 'None' on every row).
    Real Binance also carries orderId on userTrades, so the camera
    is portable; but on real Binance the PRIMARY cid path starts
    working again, so the venue-blind assumptions do not apply.

V4. GTX / POST-ONLY IS NOT ENFORCED.
    LIMIT with timeInForce=GTX at a would-crossing clamp price is
    ACCEPTED AND FILLED INSTANTLY, not rejected. On real Binance the
    same order is rejected (-5022 reduce-only/post-only checks, or
    immediate cancel). Evidence: 10/10 incident orders + the repair
    SELL: all GTX at book-touch, all FILLED at that touch price.
    Consequence for the port: the clamp+GTX machinery protects the
    maker assumption on the real venue; on demo it is theater and
    every order is effectively a marketable taker. FEE REALITY: demo
    commissions are INCONSISTENT: the 09-05 repair SELL fills all ran
    exactly 0.0200% of notional (e.g. 0.3925 USDT on the 5483.7 CRV
    leg = $1,962.62), while incident-era BUY fills measured 0.0106%
    (0.02083 on $196.73). Same venue, same day class, different rate
    -> do NOT calibrate a fee model on demo commissions. The
    maker-fee probe item from RESEARCH-DEBT stays open.

V5. REDUCE-ONLY IS ACCEPTED AND ENFORCED SEMANTICALLY CORRECTLY.
    The repair SELL 5600 reduceOnly filled fully and flattened; no
    short was opened (positionRisk qty 0.0 after). The 9f
    fabrication-guard logic therefore behaves identically to design
    on demo for the closes case.

V6. RATE LIMITS ARE TIGHTER THAN THE DOCUMENTED PRODUCTION LIMITS.
    The incident's stopper: 3 consecutive API errors at
    00:32/00:43/00:52 UTC (error text never captured; fix9-l
    tick-log now captures it for the future). Assume demo-fapi can
    429/418 under the same request weight production tolerates;
    retry/backoff (RETRIES=3/BACKOFF=2 in signed_request) is not
    optional there.

V7. ALLORDERS RETRIEVES HISTORY; PAGINATE, 500-ROW CAP PER CALL.
    The ground-truth pull for the incident used allOrders with
    startTime/endTime windows. startTime/endTime inclusive/exclusive
    edge behavior not characterized; use overlapping windows when
    auditing.

## 2. Connector design decisions that are DEMO-CONDITIONED

D1. fix9-k-v2b (account-truth completion) exists because of V2. On a
    venue with working cid echo it is inert (it only fires when the
    fill camera saw nothing). It is SAFE to keep on any venue: it
    can only conclude a transition that the account already
    completed.
D2. The stable transition cid (v2a) matters on venues where cid is
    echoed (a real cid match is then possible); on demo it is
    redundant with v2b. Harmless everywhere.
D3. The orderId camera (v2o) is THE primary fill source on demo and
    the secondary on real. Both paths run; dedup via seen_trade_ids.
D4. GTX clamp theater (V4): on real Binance the would-cross GTX will
    be REJECTED or CANCELED (different failure mode: MISSING
    transition instead of extra buys). The account-truth + TTL + rc-2
    paths handle missing transitions; do not assume rejection means
    "no position change possible" without the reconciliation report.

## 3. What is NOT true of real Binance (test before porting)

- cid echo works (V1/V2 do not apply: userTrades.clientOrderId is
  the real string) -> the primary camera works -> the incident is
  structurally impossible there (fill linkage closes).
- GTX is enforced (real maker-only semantics; the fee model can be
  tested honestly).
- Rate limits differ (production weights documented at 2400/min
  class for futures; the 09-04 stopper may not reproduce).
- orderId join still present (camera portable).
OPEN QUESTIONS for the port: real Binance testnet is being retired /
mainnet-KYC required per account status (Binance no-KYC note in
memory); HL fallback is the designated second venue; V-series facts
must be RE-DERIVED per venue, this file is the demo-fapi record only.

## 4. Incident cross-refs

- AUDIT-20260905-HOURLY-LOOP.md (10-order incident, code chain)
- FIX9-K-REFINED-SPEC.md (design decisions, replay harness)
- ADDENDUM-20260905-STAGE-C.md (repair, camera proven live)
- commits 0a9bbb5..8464177 (fixes), a7aea76 (repair), bb48d2d (soak)