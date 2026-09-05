#!/usr/bin/env python3
"""crvusdt wave-r3 EXTRA: 3 more ultra8x drills on keys 370-372 (execution feasibility, fee floor, ML bar-classifier)."""
import json, os, time, urllib.request, urllib.error

BASE = "https://api.parallel.ai"
KEYS_FILE = "/home/liebert511/Desktop/parallel spams"
OUT = "/home/liebert511/crvusdt/research/wave-r3"
os.makedirs(OUT, exist_ok=True)

FACTS = open(os.path.join(OUT, "facts-injected.txt")).read() if os.path.exists(os.path.join(OUT, "facts-injected.txt")) else ""
# reuse the same facts block as main launcher (kept inline here):
FACTS = """OUR VERIFIED NUMBERS (analyze THESE, cite them, do not speak in abstractions):
- Target system: crypto perp (CRVUSDT, 15m bar lane): enter at bar open, TP intra-bar or FORCE-exit at bar close, never hold across bars. $100 notional/bar paper now on Binance DEMO futures from a HOME LINUX LAPTOP (CachyOS, residential CGNAT line, no colocated server), REST-only polling (cron every 10m -> moving to quarter-hour aligned ticks at +12s settle), no websocket, no streaming.
- Cost floor modeled: 2 x (0.02% taker + 0.01% slip) = 0.06% per played bar. Demo commissions inconsistent (0.011-0.02% per side observed).
- Oracle bound (perfect hindsight, fee- and funding-corrected, measured by us): 15m = ~0.345% net per bar. Real systems land ~2% of oracle. Winnable share: 64.4% of CRV 15m bars range >= 0.6%; avg range 0.849%.
- Honest target family: +0.02..0.05% net per played bar. green-rate = play-rate x hit-rate (we report both dials).
- Promotion bar: >=10/11 walk-forward folds positive, t > 2.228 (10 df), plateau within 20%, PBO <= 5%, trial ledger (DSR computable from birth).
- Data we have free: fapi klines 1m/15m (400d, being pulled), public trades (aggregateTrades), funding history, OI history. NO L2 order book history, no websocket capture infra running (a l2/trades recorder exists from an earlier project: 22d trades tape + holes).
"""

COMMON = FACTS + """
DEMANDS (hard): (1) engage OUR numbers and setup; (2) inline [n] citations to real sources; (3) final VERDICT with explicit adopt/reject/unknown calls + confidence; (4) minimum 12,000 words, depth over breadth; (5) show arithmetic on our figures step by step; (6) name the top-3 ways your conclusions could be wrong.
"""

PROMPTS = {
"r3e-exec-feasibility-rest-laptop": COMMON + """Deep research drill: EXECUTION FEASIBILITY of a 15m open->close bar system run exactly like ours: REST polling from a home laptop on CGNAT, entry POSTed 10-60s after bar open, exit POSTed at close-30s, limit orders, no streaming.
Cover with numbers: (1) bar-open slippage reality at crypto perps: distribution of time-to-first-update after 15m boundary on Binance futures (any measured studies/discussions of server-side bucket flush vs REST visibility lag); what price drift is typical in the first 10-60s after an hourly/15m open (published microstructure on periodic-bar effects: 'expiry' clustering, stop-hunt-at-round-times claims and whether they replicate); (2) the cost of BEING LATE: if entry fills at open+45s instead of open, what does our modeled-vs-real gap look like on a 0.849% range bar (compute the expected absolute % drift over 45s on a typical perp minute: derive from 1m std estimates; give the number in bps and as % of our 0.02-0.05% target); (3) REST latency + rate limits from a residential line: documented fapi latency percentiles (SG/Tokyo edges, no US DCs), CGNAT/no-colocation handicap sizes from practitioner reports, timeout/retry storm pitfalls; (4) close execution: force-market-at-close on a 15m bar: adverse-selection at predictable close times (does the market eat the known force-exit flow? cite MOC-analogue evidence in equities and funding-close effects in perps); (5) LAPTOP-SIDE FAILURE MODES: suspend/resume, clock drift (NTP skew on a home box: ms-level vs our +12s settle design), wifi blips, and the mitigation set (systemd timers vs cron, time sync, watchdog); (6) VERDICT: is a 15m-bar grid EXECUTABLE on our exact stack with acceptable modeled bias, what must the bar-log record to measure the entry-lag and close-lag bias empirically (exact fields), at what point does the strategy need a VPS, and the one design change that most reduces our timing handicap.
""",
"r3f-real-fee-floor": COMMON + """Deep research drill: THE FEE FLOOR ITSELF for our system if it ever goes real: a $100-per-bar perp scalper (96 trades/day = $9,600 notional/day) on Binance futures and alternatives.
Cover: (1) current (2025-2026) Binance USDT-M VIP0 taker/maker fee schedule + BNB-discount + any active promos (verify dates: fees change), real cost of a 100-96-trades/day retail account (compute: daily fee $ at $100/bar, at $500/bar: our fee floor as % of bankroll/day: our 0.06% RT x 96 = 5.76%/DAY of NOTIONAL churn vs $5k account: do this arithmetic explicitly for the 5 sizes 100/250/500/1000/2000 per bar); (2) MAKER PATH: which order types reliably give maker at our scale (post-only GTX behavior on REAL Binance vs our demo finding that GTX fills at touch on demo: the real-venue GTX reject semantics: cite exchange docs; conditional orders?); queue-priority at $100 notional: realistic fill fraction of maker orders on liquid alts, citing adverse-selection literature (maker fill rate is NOT 100% and the unfilled ones are the ones that would have won); (3) alternatives: fee schedules on Hyperliquid (our documented fallback venue: current maker/taker + referral discounts + staking tiers), Bybit, OKX, dYdX: which venue gives a $100-bar scalper the LOWEST honest floor and what its data/maker-quality constraints are; (4) the 0.02% problem: our Aug test finding (5m patterns die at 0.1% RT, marginal at 0.05%): at what RT fee level does ANY 15m open-to-close family survive literature-wise? compute break-even gross edge needed at each schedule (0.04/0.06/0.10% RT) and compare to published per-bar gross edges; (5) funding as a fee-adjacent cost: funding at 8h vs our never-hold rule: confirm it is structurally zero for us (and the edge we give up: funding-carry comparisons); (6) VERDICT: the honest floor number to put in the model for LIVE demo-vs-real, whether maker-qualification at $100 is achievable on any venue we use (or it's taker world: plan for 0.06%), and which venue's schedule makes the greens lane most worth porting to.
""",
"r3g-ml-bar-classifier": COMMON + """Deep research drill: SUPERVISED LEARNING on 15m bar direction as the literal 'hundreds of thousands of iterations' optimizer the user described: can a model pick winnable bars better than our rule families, honestly?
Cover: (1) the published record of ML for intraday/short-horizon crypto direction: gradient boosting vs deep (LSTM/TCN/transformer) on minute-horizon returns with kline+volume+cross-asset features: the honest effect sizes AFTER proper purged/embargoed CV (cite López de Prado material + papers that did it right; note the leak epidemic: label leakage via next-bar-open normalization, lookahead via resampling, non-purged folds inflating accuracy 5-15 points: give the documented inflation numbers); (2) accuracy-vs-money: even a 55% directional hit-rate at 15m: compute expectancy net of OUR 0.06% floor using our range stats (avg 0.849%: median move sizes; does a 55% classifier make money at 1h? at 15m? show it); why win-rate is not the metric (asymmetric TP/SL payoff: recompute green-rate-max vs expectancy-max objective divergence with an example on our distributions); (3) the LABEL problem for OUR lane: the right label for 'this bar is winnable at TP t' is MFE-based (max-favorable-excursion > t before adverse-move > stop): cite MFE-labeling literature, purged-CV requirements for path-dependent labels (labels overlap bars: leakage through overlapping windows: how to embargo); (4) feature honesty on free data: what actually predicts 15m direction out-of-sample with NO L2 (klines-derived features, funding, OI, cross-lead BTC lag at 15m, time-of-day one-hots): the reported OOS numbers from the best papers, adjusted for their data advantage vs ours (most used L2/orderbook or tick data: which features survive to bar-aggregates only); (5) THE ITERATION LOOP the user asked for: safe continuous retraining design for a small account: sample size growth per day (96 bars/day = 38k/year: 1 model refresh per month at most with our fold plan), drift detection (green-rate CUSUM on live vs validation), the overfitting-by-repetition trap (each retrain = new search = ledger trial: DSR with retrain count), and the documented 'intraday alpha half-lives' (weeks-months in crypto: cite crowding examples: what got arbitraged away 2021-2025 at minute horizons); (6) VERDICT: does ML beat our 8 rule families ENOUGH given our data to be the lane's optimizer, or is the right answer 'rules + parameter sweep now, ML only after 6 months of bar-log data' (state it as a decision with confidence; if ML: which model class is the only defensible one at our data scale and exactly what purged-CV setup is non-negotiable).
""",
}

def main():
    lines = [l.strip() for l in open(KEYS_FILE) if l.strip()]
    carriers = [372, 371, 370]  # the 3 newest (1-based)
    manifest = {"launched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "runs": {}}
    for i, n in enumerate(sorted(PROMPTS.keys())):
        key_idx = carriers[i] - 1
        payload = {"input": PROMPTS[n], "processor": "ultra8x",
                   "task_spec": {"output_schema": {"type": "text", "description": "Deep markdown research drill quoting our exact numbers and constraints, inline [n] citations, step-by-step arithmetic, final VERDICT with adopt/reject/unknown calls and confidence."}}}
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
    with open(os.path.join(OUT, "manifest-extra.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print("manifest-extra written")

if __name__ == "__main__":
    main()
