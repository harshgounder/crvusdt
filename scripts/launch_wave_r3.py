#!/usr/bin/env python3
"""crvusdt wave-r3: greens-plan hardening wave (4 ultra8x drills, keys alive on /v1/tasks/runs).
Carriers: keys 369,368 (newest) + rotation on 401."""
import json, os, time, urllib.request, urllib.error

BASE = "https://api.parallel.ai"
KEYS_FILE = "/home/liebert511/Desktop/parallel spams"
OUT = "/home/liebert511/crvusdt/research/wave-r3"
os.makedirs(OUT, exist_ok=True)

FACTS = """OUR VERIFIED NUMBERS (analyze THESE, cite them, do not speak in abstractions):
- Target system: crypto perp (CRVUSDT, 15m bar lane): enter at bar open, TP intra-bar or FORCE-exit at bar close, never hold across bars. $100 notional/bar paper now; demo venue fills = taker reality.
- Cost floor modeled: 2 x (0.02% taker + 0.01% slip) = 0.06% per played bar. Demo commissions inconsistent (0.011-0.02% per side observed): worst-case modeled.
- Oracle bound (perfect hindsight, fee- and funding-corrected, measured by us): 15m = +49.6%/day = ~0.345% net per bar. Any per-bar claim above ~0.3% = simulator bug. Real systems land ~2% of oracle.
- Winnable-bar share (our tape, CRV 15m): 64.4% of bars range >= 0.6%; avg 15m range 0.849%, median 0.765%. So green-rate ceiling with a PERFECT winnable-bar classifier ~64%, and that is play-rate collapse (5 sure bars/day), not money.
- Honest target family (our r2 drills): +0.02..0.05% net per played bar on favorable-structure bars.
- Decomposition we enforce: green-rate = play-rate x hit-rate. A high green-rate at low play-rate is a fake. We report both.
- Statistical promotion bar we use (established on this repo's r1 wave): >=10/11 walk-forward folds positive (sign test p<=0.05), paired t > 2.228 at 10 df, plateau (neighbors within 20%), PBO-style <= 5%, trial ledger for DSR/SPA (this lane builds the ledger from birth; the old 1h lane has 14,408 historical looks, un-ledgered).
- Known dead things (do not resell them): raw OFI at 15m+ forecast R2 ~0 on our tape; wr14 Williams-%R at 1h turned NEGATIVE under next-open honest fills (-14.64%); 5m pattern families died under 0.1% RT fees in Aug tests.
- Data: 400d 15m + 1m Binance fapi klines (openTime-anchored, being pulled now, ~38,400 / ~576,000 bars), 15m TP paths reconstructed at 1m resolution with pessimistic within-minute tie-break.
"""

COMMON = FACTS + """
DEMANDS (hard): (1) engage OUR numbers and constraints above, quoting exact figures; (2) every claim gets an inline [n] citation to a real source (papers, exchange docs, practitioner writeups with dates); (3) final VERDICT section: explicit recommendations for OUR build (what to adopt, what to reject, what stays unknown), with confidence levels; (4) minimum 12,000 words, depth over breadth: edge cases, counterexamples, failure scenarios, numbers; (5) any computation on our figures: show the arithmetic step by step; (6) skeptic discipline: name the top-3 ways this section's conclusions could be wrong.
"""

PROMPTS = {
"r3a-intrabar-exit": COMMON + """Deep research drill: INTRA-BAR EXIT POLICY for must-be-flat-at-close bar systems (our lane).
Cover with evidence: (1) census of TP forms: fixed ATR-fraction, trailing, time-decayed TP (higher TP early, lower late), VWAP-cross, order-flow-triggered, none (pure open-to-close): published empirical results on horizons 5-30 min, crypto perps AND intraday equity (ORB systems, MOC-imbalance literature, scalping microstructure studies). For each form: expected green-rate vs mean-net-per-trade TRADEOFF shape (which forms maximize hit-rate vs which maximize expectancy: our green-rate = play-rate x hit-rate dial). (2) The MAKER-AT-TP problem: our TP is a resting limit inside the bar: adverse selection / toxicity floor: quantify from literature (limit-order fill probability models, 'the trade only fills when you are right and the market agrees' effect; Glosten-type selection; crypto queue-position evidence): if our TP fills early on a bar that then reverses, do we book a green bar with stale risk? What is the residual exposure given our force-close-at-bar-close rule? (3) The 1m-PATH RECONSTRUCTION problem: TP-touched determination from 1m sub-bars with pessimistic tie-break: literature on intra-bar path inference, how often within-minute ambiguity flips a TP decision at our target levels (0.02-0.05% vs 1m bar ranges), what does the bias cost in green-rate and expectancy (sign and rough magnitude on numbers like ours: 15m avg range 0.849%). (4) force-close execution: bar-close market vs limit-at-close with sub-bar TTL: slippage evidence at crypto close-of-bar horizons; our venue fills at touch (GTX theater): which exit form is robust when limits fill instantly (taker) vs when they don't (maker-if-enforced on real venue)? (5) VERDICT: the exact TP policy grid OUR simulator should sweep (levels + forms), the exit form to run live, and the two policies we should pre-REJECT with reasons.
""",
"r3b-signal-census-15m": COMMON + """Deep research census: EVERY credible predictive signal with 5-30 minute holding horizons, filtered by OUR cost floor (0.06% per round trip) and our known-dead list.
For EACH signal family give: mechanism, best published effect size, whether it survives 6-10bps RT at 15m horizons (do the arithmetic on the reported gross numbers), replication status (independent tests), regime stability (pre/post 2024 crypto structure changes, maker-taker shifts), data requirements (what tape we'd need: we have klines 15m/1m + trades tape + funding + OI), and what it maps to among our families P1-P8 (momentum, reversal, RSI-fade, SMA carry, range-breakout, vwap-deviation, random, flat). Families to cover at minimum: short-horizon momentum-vs-reversal splits (time-scale dependence literature), cross-asset lead-lag (BTC->alt half-life at minute scale: empirical estimates, does it beat our fee floor net of our 1m data latency), funding/OI interaction signals (funding as positioning proxy: intraday predictive evidence), order-flow imbalance and book-imbalance (which tape depth produced non-zero FORECAST power and at what horizon: our 15m was R2~0, is 5m or 1m with L2 different per literature? cite the tape quality), liquidation-feed signals, time-of-day / session effects in crypto 24/7 markets (do 15m bars have systematic MFE/MAE asymmetry by UTC hour?), trailing-stop/volatility-regime filters as signal CONDITIONERS (which regime gates raise winnable-bar share above 64%: our measured static share), candle-pattern continuation/reversal at 15m (the academic candlestick literature quality verdict). VERDICT: the honest shortlist for OUR data + OUR cost floor: which families deserve simulator time, which are dead on arrival (with the number that kills them), and the single best signal the literature says we could build with free fapi data at 15m horizons.
""",
"r3c-green-grid-optimization": COMMON + """Deep research drill: THE ALL-GREEN BAR GRID as a formal optimization problem (our stated asymptote).
Cover: (1) the objective function: maximize per-bar green rate subject to cost floor + play-rate honesty: formalize (classification with asymmetric payoffs: TP-hit distribution vs close distribution; report the closed-form: given per-bar return distribution F and TP level t, green-rate(t) and E[net|played](t), and show the monotonic tradeoff: why 100% green = degenerate play-rate, using our numbers: 64.4% winnable share, 0.849% avg 15m range). (2) THE TOXICITY FLOOR: adverse selection in green-rate-chasing: cite limit-order fill models + market-making adverse-selection literature: why bars where TP fills 'easily' are disproportionately bars that reverse after your fill (and how our force-close-at-bar-close rule caps that tail); quantify tail risk: 99 green + 1 bad bar: what does the 1 bar cost if it gaps through the close (crypto perp 24/7: gap distribution at bar boundaries, funding-boundary jumps)? (3) OVERFIT BUDGET: with 38,400 bars (15m, 400d) and our promotion bar (10/11 folds, t>2.228, plateau, PBO<=5%): compute the effective number of INDEPENDENT observations (autocorrelation at 15m: cite volatility-clustering evidence; autocorrelation of bar-to-bar direction: our own prior result 361/1111 vs 418/1111 chi2 2.78 n.s. = near-independence of direction, volatility clustered); derive the max parameter grid size before walk-forward certification is statistically empty, and the DSR/SPA inputs our trial ledger must record (exact fields); the combinatorial search-debt sin (14,408 looks, no ledger): the minimum ledger discipline that makes DSR computable retroactively? (4) REGIME ROT: metrics that say 'retire this policy NOW': CUSUM/EWMA on green-rate with our base rates, rolling PBO, the documented failure modes of intraday equity signals post-2020 (crowding) and crypto microstructure shifts 2024-2026 (exchange fee changes, perp funding compressions): the early-warning lead time. (5) THE ITERATION QUESTION (user's phrasing: 'thousands to hundreds of thousands of iterations'): what an honest nightly re-sweep can and cannot do over months: param drift vs data growth vs regime rot, with published examples of intraday systems that survived years via re-certification vs those that silently decayed. (6) VERDICT: the exact objective our optimizer should use (green-rate? net-per-played-bar? utility-weighted?), the grid size cap, the retirement metric thresholds, and the honest statement of what green-rate is achievable at $50/day-scale PnL using our data alone.
""",
"r3d-data-contract": COMMON + """Short-contract research drill (8,000+ words still, this is the cheapest run but be exact): BINANCE FUTURES (fapi) DATA CONTRACT for our build.
Verify from docs + practitioner reports: (1) klines openTime/closeTime semantics per interval (15m: bucket boundaries on the minute: :00/:15/:30/:45 UTC; is the last bar's closeTime exactly openTime+899999; any DST/UTC quirks; the known off-by-one / boundary-report threads), (2) historical depth for CRVUSDT perp 15m AND 1m (list date: is 400d available? CRVUSDT futures listing date on Binance; if 1m at 400d is available), (3) rate limits: the documented request-weight system, what 384-call historical pulls + per-minute live polling costs against it, the IP-weight vs account-weight distinction for public market-data endpoints from a residential CGNAT line, (4) timestamp anchor traps: exchangeInfo timezone-free ms correctness, any documented silent bar drops/re-sequencing at sub-1h intervals (our old files were positionally corrupt: 1m->5m resample matched only 34%: is there any documented cause or is that purely our old fetch bug? state the verdict on whether fapi itself can produce shifted bars), (5) funding rate endpoint semantics (premiumIndex lastFundingRate vs fundingRate history: 8h boundaries exact times; how to map funding onto 15m bars correctly for our cost model), (6) trade/tape endpoints for the same symbol (aggregateTrades: public, rate limits, what the free-of-L2 tape gives at 15m horizons), (7) VERDICT: a pin-down contract page for greens-fetch.py (exact headers, pagination, gap-detection rules, and what our g1-g4 gates should additionally demand so a corrupt pull can NEVER pass again: give the exact check list).
""",
}

def main():
    lines = [l.strip() for l in open(KEYS_FILE) if l.strip()]
    carriers = [369, 368, 367, 366]  # 1-based: newest first
    manifest = {"launched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "runs": {}}
    for i, n in enumerate(sorted(PROMPTS.keys())):
        key_idx = carriers[i] - 1
        payload = {"input": PROMPTS[n], "processor": "ultra8x",
                   "task_spec": {"output_schema": {"type": "text", "description": "Deep markdown research drill quoting our exact numbers, tables, inline [n] citations, step-by-step arithmetic, final VERDICT with build recommendations and confidence."}}}
        fname = os.path.join(OUT, f"prompt-{n}.txt")
        with open(fname, "w") as f:
            f.write(PROMPTS[n])
        launched = False
        for attempt in range(10):
            key = lines[key_idx]
            req = urllib.request.Request(f"{BASE}/v1/tasks/runs", method="POST")
            req.add_header("x-api-key", key)
            req.add_header("Content-Type", "application/json")
            try:
                with urllib.request.urlopen(req, json.dumps(payload).encode(), timeout=60) as r:
                    body = json.loads(r.read())
                rid = body.get("task_id") or body.get("id") or body.get("run_id")
                print(f"[{n}] launched key#{key_idx+1} ...{key[-6:]}: {rid}")
                manifest["runs"][n] = {"run_id": rid, "key_idx": key_idx + 1, "key_tail": key[-6:]}
                launched = True
                break
            except urllib.error.HTTPError as e:
                print(f"[{n}] key#{key_idx+1} HTTP {e.code}, rotating")
                key_idx = (key_idx - 1) % len(lines)
                time.sleep(3)
            except Exception as e:
                print(f"[{n}] {type(e).__name__}, rotating")
                key_idx = (key_idx - 1) % len(lines)
                time.sleep(3)
        if not launched:
            manifest["runs"][n] = {"error": "launch failed"}
            print(f"[{n}] FAILED")
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print("manifest written:", os.path.join(OUT, "manifest.json"))

if __name__ == "__main__":
    main()
