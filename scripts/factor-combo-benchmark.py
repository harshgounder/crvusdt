#!/usr/bin/env python3
"""
factor-combo-benchmark.py — systematic factor-combination benchmark for CRVUSDT.

Base edge: Williams %R(14) fade (long when WR < -80, exit when WR > -50).
Factors tested as GATES (veto entries) — each alone, then every combination,
on every timeframe (1m/5m/15m/1h).

Factors:
  F1 funding extreme   (|8h funding| > 0.02%)            — full 90d coverage
  F2 OI spike          (OI > 1.5x 2h rolling mean)       — last ~42h only
  F3 taker long extreme (taker long/short ratio > 1.5)    — last ~42h only
  F4 global L/S extreme (global long/short ratio > 1.5)   — last ~42h only
  F5 ATR regime        (ATR percentile > 80 = veto)       — full 90d
  F6 RSI extreme       (RSI(14) > 75 or < 25 = veto)      — full 90d
  F7 trend filter      (SMA20 slope sign = veto against)  — full 90d

Coverage honesty: factors with full coverage run on the full 90d window;
42h-only factors run on the last-42h window (where ALL factors exist).
"""
import gzip, csv, json, math, statistics, sys, itertools

DATA = "/home/liebert511/crypto-quant-lab/data"
CRV = f"{DATA}/90d/CRVUSDT.csv.gz"

# ---------------- load ----------------
def load_5m():
    with gzip.open(CRV, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return [float(r[0]) for r in rdr]

closes5 = load_5m()
fund = json.load(open(f"{DATA}/crv/funding-history.json"))
oi = json.load(open(f"{DATA}/crv/openInterestHist-5m.json"))
taker = json.load(open(f"{DATA}/crv/takerlongshortRatio-5m.json"))
gls = json.load(open(f"{DATA}/crv/globalLongShortAccountRatio-5m.json"))

fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}
oi_by_ts = {o["timestamp"]: float(o["sumOpenInterest"]) for o in oi}
taker_by_ts = {t["timestamp"]: float(t["buySellRatio"]) for t in taker}
gls_by_ts = {g["timestamp"]: float(g["longShortRatio"]) for g in gls}

END = max(oi_by_ts)  # anchor: last OI bucket
N5 = len(closes5)
# 5m bar i timestamp (approx, 90d window ending at END)
def ts5(i):
    return END - (N5 - i) * 300000

# ---------------- resample ----------------
def resample(c5, step):
    return [c5[i:i+step][-1] for i in range(0, len(c5) - step, step)]

def williams_r(s, period=14):
    out = []
    for i in range(len(s)):
        if i < period - 1:
            out.append(None); continue
        win = s[i-period+1:i+1]
        hh, ll = max(win), min(win)
        out.append(-100*(hh-s[i])/(hh-ll) if hh != ll else 0)
    return out

def rsi(s, period=14):
    out: list[float | None] = [None]*len(s)
    if len(s) <= period: return out
    gains, losses = [], []
    for i in range(1, len(s)):
        d = s[i] - s[i-1]
        gains.append(max(d, 0)); losses.append(max(-d, 0))
    ag = sum(gains[:period])/period; al = sum(losses[:period])/period
    for i in range(period, len(s)):
        ag = (ag*(period-1) + gains[i-1])/period
        al = (al*(period-1) + losses[i-1])/period
        out[i] = 100 - 100/(1 + (ag/al if al else 1e9))
    return out

def atr_pct(s, period=14):
    # approximate ATR from closes only (range proxy: |close-close|)
    out = [None]*len(s)
    for i in range(period, len(s)):
        win = [abs(s[j]-s[j-1]) for j in range(i-period+1, i+1)]
        out[i] = statistics.mean(win)
    return out

# ---------------- factor gates ----------------
# Each gate: fn(bar_index_in_timeframe, prices, wr, rsi_arr, atr_arr) -> bool (allow entry)
def make_gates(prices, step):
    n = len(prices)
    wr = williams_r(prices)
    rsi_arr = rsi(prices)
    atr_arr = atr_pct(prices)
    atr_vals = [a for a in atr_arr if a]
    atr_p80 = sorted(atr_vals)[int(0.8*len(atr_vals))] if atr_vals else 1e9

    def bar_ts(i):
        return END - (n - i) * step * 300000

    def g_funding(i):
        ts = bar_ts(i)
        for t, r in fund_by_ts.items():
            if 0 <= ts - t < 8*3600000 and abs(r) > 0.0002:
                return False
        return True

    def g_oi(i):
        ts = bar_ts(i)
        recent = [v for t, v in sorted(oi_by_ts.items()) if t <= ts][-24:]
        if len(recent) < 5: return True
        v = oi_by_ts.get(min(oi_by_ts, key=lambda t: abs(t-ts)), recent[-1])
        return v < 1.5 * (sum(recent)/len(recent))

    def g_taker(i):
        ts = bar_ts(i)
        best = min(taker_by_ts, key=lambda t: abs(t-ts))
        return taker_by_ts[best] < 1.5

    def g_gls(i):
        ts = bar_ts(i)
        best = min(gls_by_ts, key=lambda t: abs(t-ts))
        return gls_by_ts[best] < 1.5

    def g_atr(i):
        return atr_arr[i] is None or atr_arr[i] < atr_p80

    def g_rsi(i):
        return rsi_arr[i] is None or 25 < rsi_arr[i] < 75

    def g_trend(i):
        if i < 20: return True
        win = prices[i-20:i+1]
        return win[-1] >= win[0]  # allow long only when SMA20 slope >= 0

    return {"F1": g_funding, "F2": g_oi, "F3": g_taker, "F4": g_gls,
            "F5": g_atr, "F6": g_rsi, "F7": g_trend}

# ---------------- strategy ----------------
def run(wr, prices, gates, active):
    pos = 0; entry = 0; net = 1.0; trades = 0; wins = 0
    for i in range(1, len(prices)):
        if pos == 0:
            if wr[i] is not None and wr[i] < -80:
                if all(gates[f](i) for f in active):
                    pos = 1; entry = prices[i]
        else:
            if wr[i] is not None and wr[i] > -50:
                ret = prices[i]/entry - 1
                net *= (1 + ret - 0.0005)
                trades += 1; wins += 1 if ret > 0 else 0
                pos = 0
    return net, trades, wins

# ---------------- benchmark ----------------
def bench(prices, step, active_set, label):
    gates = make_gates(prices, step)
    wr = williams_r(prices)
    net, t, w = run(wr, prices, gates, active_set)
    return (net, t, w, label)

def main():
    results = []
    for step, tf in [(1, "1m"), (12, "5m"), (36, "15m"), (144, "1h")]:
        prices = resample(closes5, step)
        if len(prices) < 200: continue
        # full-window factors (F1, F5, F6, F7)
        full = ["F1", "F5", "F6", "F7"]
        # all combos of full factors
        combos = []
        for r in range(1, len(full)+1):
            combos += list(itertools.combinations(full, r))
        combos.append(())  # base, no gates
        for combo in combos:
            net, t, w, _ = bench(prices, step, list(combo), tf)
            results.append((net, t, w, tf, "+".join(combo) if combo else "BASE"))
        # last-42h window with ALL factors (F1-F7)
        n42 = int(42*24*12)  # 42h of 5m bars
        p42 = prices[-n42//step:] if n42//step < len(prices) else prices
        if len(p42) > 200:
            allf = ["F1","F2","F3","F4","F5","F6","F7"]
            for r in range(1, len(allf)+1):
                for combo in itertools.combinations(allf, r):
                    net, t, w, _ = bench(p42, step, list(combo), tf)
                    results.append((net, t, w, tf+"-42h", "+".join(combo)))
            net, t, w, _ = bench(p42, step, [], tf)
            results.append((net, t, w, tf+"-42h", "BASE"))

    results.sort(reverse=True)
    print(f"{'NET%':>8} {'TRADES':>7} {'WR%':>6}  {'TF':<8} FACTORS")
    print("-"*60)
    for net, t, w, tf, combo in results[:30]:
        print(f"{net-1:>8.2%} {t:>7} {w/t*100 if t else 0:>6.1f}  {tf:<8} {combo}")
    print(f"\ntotal runs: {len(results)}")

    # FULL dump: every combination, every timeframe
    import csv as _csv
    with open("/home/liebert511/crvusdt/results/factor-combo-full.csv", "w", newline="") as fh:
        wtr = _csv.writer(fh)
        wtr.writerow(["net_pct", "trades", "winrate_pct", "timeframe", "factors"])
        for net, t, w, tf, combo in results:
            wtr.writerow([f"{net-1:.6f}", t, f"{w/t*100 if t else 0:.2f}", tf, combo])
    print(f"FULL results -> results/factor-combo-full.csv ({len(results)} rows)")

if __name__ == "__main__":
    main()
