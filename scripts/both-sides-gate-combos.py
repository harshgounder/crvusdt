#!/usr/bin/env python3
"""
both-sides-gate-combos.py — the both-sides strategy (long WR<-80, short WR>-20)
with EVERY combination of the 7 factor gates, on CRVUSDT 5m (the only timeframe
with measured edge).

Gates (veto entries):
  F1 funding extreme   (|8h funding| > 0.02%)
  F2 OI spike          (OI > 1.5x 2h rolling mean)   — 42h coverage only
  F3 taker long extreme (taker L/S ratio > 1.5)       — 42h coverage only
  F4 global L/S extreme (global L/S ratio > 1.5)      — 42h coverage only
  F5 ATR regime        (ATR > p80 = veto)
  F6 RSI extreme       (RSI < 25 or > 75 = veto)
  F7 trend filter      (SMA20 slope against position = veto)

Two windows:
  FULL 90d: F1, F5, F6, F7 (all combos = 15)
  42h:      F1-F7 (all combos = 127)
Output: full CSV + top-20 table.
"""
import gzip, csv, json, math, statistics, itertools, sys

DATA = "/home/liebert511/crypto-quant-lab/data"
CRV = f"{DATA}/90d/CRVUSDT.csv.gz"

def load_5m():
    with gzip.open(CRV, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return [float(r[0]) for r in rdr]

closes5 = load_5m()

def resample(c5, step):
    return [c5[i:i+step][-1] for i in range(0, len(c5) - step, step)]
fund = json.load(open(f"{DATA}/crv/funding-history.json"))
oi = json.load(open(f"{DATA}/crv/openInterestHist-5m.json"))
taker = json.load(open(f"{DATA}/crv/takerlongshortRatio-5m.json"))
gls = json.load(open(f"{DATA}/crv/globalLongShortAccountRatio-5m.json"))

fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}
oi_by_ts = {o["timestamp"]: float(o["sumOpenInterest"]) for o in oi}
taker_by_ts = {t["timestamp"]: float(t["buySellRatio"]) for t in taker}
gls_by_ts = {g["timestamp"]: float(g["longShortRatio"]) for g in gls}
END = max(oi_by_ts)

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

def atr(s, period=14):
    out: list[float | None] = [None]*len(s)
    for i in range(period, len(s)):
        win = [abs(s[j]-s[j-1]) for j in range(i-period+1, i+1)]
        out[i] = statistics.mean(win)
    return out

def make_gates(prices, step):
    n = len(prices)
    wr = williams_r(prices)
    rsi_arr = rsi(prices)
    atr_arr = atr(prices)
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
        return win[-1] >= win[0]

    return {"F1": g_funding, "F2": g_oi, "F3": g_taker, "F4": g_gls,
            "F5": g_atr, "F6": g_rsi, "F7": g_trend}

def run_both_sides(prices, gates, active):
    """long when WR<-80 (exit WR>-50), short when WR>-20 (exit WR<-50)."""
    n = len(prices)
    wr = williams_r(prices)
    pos = 0; entry = 0; net = 1.0; trades = 0; wins = 0
    for i in range(1, n):
        if pos == 0:
            if wr[i] is not None and wr[i] < -80:
                if all(gates[f](i) for f in active):
                    pos = 1; entry = prices[i]
            elif wr[i] is not None and wr[i] > -20:
                if all(gates[f](i) for f in active):
                    pos = -1; entry = prices[i]
        elif pos == 1:
            if wr[i] is not None and wr[i] > -50:
                ret = prices[i]/entry - 1
                net *= (1 + ret - 0.0005); trades += 1; wins += 1 if ret > 0 else 0
                pos = 0
        elif pos == -1:
            if wr[i] is not None and wr[i] < -50:
                ret = entry/prices[i] - 1
                net *= (1 + ret - 0.0005); trades += 1; wins += 1 if ret > 0 else 0
                pos = 0
    return net, trades, wins

def main():
    results = []
    # TRUE 1h bars (step 12 of 5m data) — the measured edge timeframe
    prices = resample(closes5, 12)
    n = len(prices)
    gates = make_gates(prices, 12)

    # FULL 90d: F1, F5, F6, F7 (all 15 combos)
    full = ["F1", "F5", "F6", "F7"]
    for r in range(0, len(full)+1):
        for combo in itertools.combinations(full, r):
            net, t, w = run_both_sides(prices, gates, list(combo))
            results.append((net, t, w, "FULL", "+".join(combo) if combo else "BASE"))

    # 42h window: all 7 factors (all 127 combos)
    n42 = 42*12  # 42h of 5m bars
    p42 = prices[-n42:]
    gates42 = make_gates(p42, 1)
    allf = ["F1","F2","F3","F4","F5","F6","F7"]
    for r in range(0, len(allf)+1):
        for combo in itertools.combinations(allf, r):
            net, t, w = run_both_sides(p42, gates42, list(combo))
            results.append((net, t, w, "42H", "+".join(combo) if combo else "BASE"))

    results.sort(reverse=True)
    print(f"{'NET%':>9} {'TRADES':>7} {'WR%':>6}  {'WIN':<5} FACTORS")
    print("-"*70)
    for net, t, w, win, combo in results[:20]:
        print(f"{net-1:>9.2%} {t:>7} {w/t*100 if t else 0:>6.1f}  {win:<5} {combo}")
    print(f"\ntotal runs: {len(results)}")

    with open("/home/liebert511/crvusdt/results/both-sides-gate-combos.csv", "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["net_pct", "trades", "winrate_pct", "window", "factors"])
        for net, t, w, win, combo in results:
            wtr.writerow([f"{net-1:.6f}", t, f"{w/t*100 if t else 0:.2f}", win, combo])
    print(f"FULL results -> results/both-sides-gate-combos.csv ({len(results)} rows)")

if __name__ == "__main__":
    main()
