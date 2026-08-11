#!/usr/bin/env python3
"""
pattern-miner.py — systematic pattern mining on CRVUSDT 5m/1h data.

Tests pattern CLASSES, not one strategy:
  P1  candle prediction: WR< -80 -> next candle direction (long-side signal)
  P2  mirror:           WR> -20 -> next candle direction (short-side signal)
  P3  anti-market:      funding negative + price up -> next move
  P4  anti-market:      funding positive + price down -> next move
  P5  streak reversion: 3 red candles -> next candle
  P6  streak momentum:  3 green candles -> next candle
  P7  hour-of-day:      per-hour next-candle direction stats
  P8  vol regime:       ATR percentile bucket -> next direction
  P9  RSI extreme:      RSI<25 / RSI>75 -> next candle
  P10 gap:              open vs prev close -> next candle
  P11 both-sides:       WR<-80 long AND WR>-20 short (the mirror strategy)
  P12 OI+price:         OI up + price up / OI up + price down -> next move

Each pattern: n, win%, avg move, p-value (binomial vs 50%), verdict.
Honest gate: n>=30, |win%-50%| >= 5pts, p<0.05 to call a pattern.
"""
import gzip, csv, json, math, statistics, sys
from datetime import datetime, timezone

DATA = "/home/liebert511/crypto-quant-lab/data"
CRV = f"{DATA}/90d/CRVUSDT.csv.gz"

def load_5m():
    with gzip.open(CRV, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return [float(r[0]) for r in rdr]

closes5 = load_5m()
fund = json.load(open(f"{DATA}/crv/funding-history.json"))
oi = json.load(open(f"{DATA}/crv/openInterestHist-5m.json"))
fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}
oi_by_ts = {o["timestamp"]: float(o["sumOpenInterest"]) for o in oi}
END = max(oi_by_ts)
N5 = len(closes5)

def ts5(i):
    return END - (N5 - i) * 300000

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

def atr(s, period=14):
    out: list[float | None] = [None]*len(s)
    for i in range(period, len(s)):
        win = [abs(s[j]-s[j-1]) for j in range(i-period+1, i+1)]
        out[i] = statistics.mean(win)
    return out

def pvalue_binom(wins, n):
    """two-sided binomial p-value vs 0.5"""
    if n == 0: return 1.0
    p = wins / n
    se = math.sqrt(0.25 / n)
    z = abs(p - 0.5) / se
    # normal approx
    return math.erfc(z / math.sqrt(2))

def test_pattern(name, signals, next_moves, min_n=30, min_edge=0.05):
    """signals: list of (idx, direction) where direction is +1 (expect up) or -1 (expect down).
    next_moves: list of next-candle returns aligned to idx."""
    ups = 0; downs = 0; total_move = 0.0; n = 0
    for idx, direction in signals:
        if idx >= len(next_moves) or next_moves[idx] is None:
            continue
        mv = next_moves[idx]
        total_move += mv
        n += 1
        if (mv > 0) == (direction > 0):
            ups += 1
        else:
            downs += 1
    if n == 0:
        return {"name": name, "n": 0, "win%": None, "avg_move%": None, "p": 1.0, "verdict": "NO_DATA"}
    wr = ups / n
    p = pvalue_binom(ups, n)
    verdict = "PATTERN" if (n >= min_n and abs(wr - 0.5) >= min_edge and p < 0.05) else "noise"
    return {"name": name, "n": n, "win%": wr*100, "avg_move%": total_move/n*100,
            "p": p, "verdict": verdict}

def main():
    results = []
    # step=12 of 5m data = 60m = TRUE 1h bars; step=144 = 720m = 12h bars.
    # (Historical bug: these were mislabeled "5m"/"1h" — fixed 2026-08-11.)
    for step, tf in [(12, "1h"), (144, "12h")]:
        prices = resample(closes5, step)
        n = len(prices)
        wr = williams_r(prices)
        rsi_arr = rsi(prices)
        atr_arr = atr(prices)
        atr_vals = [a for a in atr_arr if a]
        atr_p20 = sorted(atr_vals)[int(0.2*len(atr_vals))] if atr_vals else 1e9
        atr_p80 = sorted(atr_vals)[int(0.8*len(atr_vals))] if atr_vals else 1e9
        next_moves: list[float | None] = [None]*n
        for i in range(n-1):
            next_moves[i] = prices[i+1]/prices[i] - 1

        # P1: WR<-80 -> next up
        s1 = [(i, +1) for i in range(n) if wr[i] is not None and wr[i] < -80]
        results.append(test_pattern(f"P1 WR<-80->up {tf}", s1, next_moves))
        # P2: WR>-20 -> next down
        s2 = [(i, -1) for i in range(n) if wr[i] is not None and wr[i] > -20]
        results.append(test_pattern(f"P2 WR>-20->down {tf}", s2, next_moves))
        # P3: funding<0 + price up -> next down (anti-market)
        s3 = []
        for i in range(n):
            ts = END - (n - i) * step * 300000
            fr = None
            for t, r in fund_by_ts.items():
                if 0 <= ts - t < 8*3600000:
                    fr = r; break
            if fr is not None and fr < 0 and i > 0 and prices[i] > prices[i-1]:
                s3.append((i, -1))
        results.append(test_pattern(f"P3 negfund+up->down {tf}", s3, next_moves))
        # P4: funding>0 + price down -> next up
        s4 = []
        for i in range(n):
            ts = END - (n - i) * step * 300000
            fr = None
            for t, r in fund_by_ts.items():
                if 0 <= ts - t < 8*3600000:
                    fr = r; break
            if fr is not None and fr > 0 and i > 0 and prices[i] < prices[i-1]:
                s4.append((i, +1))
        results.append(test_pattern(f"P4 posfund+down->up {tf}", s4, next_moves))
        # P5: 3 red -> next up
        s5 = [(i, +1) for i in range(3, n) if prices[i-1] < prices[i-2] < prices[i-3]]
        results.append(test_pattern(f"P5 3red->up {tf}", s5, next_moves))
        # P6: 3 green -> next down
        s6 = [(i, -1) for i in range(3, n) if prices[i-1] > prices[i-2] > prices[i-3]]
        results.append(test_pattern(f"P6 3green->down {tf}", s6, next_moves))
        # P7: hour-of-day (TRUE 1h bars only — step=12; 12h bars would give
        # n=7-8 per hour and read as noise, which is what the old mislabel did)
        if step == 12:
            for h in range(24):
                s7 = []
                for i in range(n):
                    ts = END - (n - i) * 3600000
                    dt = datetime.fromtimestamp(ts/1000, tz=timezone.utc)
                    if dt.hour == h:
                        s7.append((i, +1))
                r7 = test_pattern(f"P7 hour{h:02d}->up {tf}", s7, next_moves, min_n=50, min_edge=0.03)
                results.append(r7)
        # P8: ATR regime
        s8a = [(i, +1) for i in range(n) if atr_arr[i] is not None and atr_arr[i] > atr_p80]
        results.append(test_pattern(f"P8 highATR->up {tf}", s8a, next_moves))
        s8b = [(i, +1) for i in range(n) if atr_arr[i] is not None and atr_arr[i] < atr_p20]
        results.append(test_pattern(f"P8 lowATR->up {tf}", s8b, next_moves))
        # P9: RSI extremes
        s9a = [(i, +1) for i in range(n) if rsi_arr[i] is not None and rsi_arr[i] < 25]
        results.append(test_pattern(f"P9 RSI<25->up {tf}", s9a, next_moves))
        s9b = [(i, -1) for i in range(n) if rsi_arr[i] is not None and rsi_arr[i] > 75]
        results.append(test_pattern(f"P9 RSI>75->down {tf}", s9b, next_moves))
        # P10: gap (open vs prev close proxy: price vs prev)
        s10a = [(i, -1) for i in range(1, n) if prices[i] > prices[i-1]*1.003]
        results.append(test_pattern(f"P10 bigup->down {tf}", s10a, next_moves))
        s10b = [(i, +1) for i in range(1, n) if prices[i] < prices[i-1]*0.997]
        results.append(test_pattern(f"P10 bigdown->up {tf}", s10b, next_moves))
        # P11: both-sides strategy (WR<-80 long, WR>-20 short) — net P&L
        pos = 0; entry = 0; net = 1.0; trades = 0; wins = 0
        for i in range(1, n):
            if pos == 0:
                if wr[i] is not None and wr[i] < -80:
                    pos = 1; entry = prices[i]
                elif wr[i] is not None and wr[i] > -20:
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
        results.append({"name": f"P11 both-sides {tf}", "n": trades, "win%": wins/trades*100 if trades else None,
                        "avg_move%": (net-1)/trades*100 if trades else None, "p": 0.0,
                        "verdict": f"NET {net-1:+.2%}"})

    # P12: OI+price combos (5m only, last 42h)
    prices5 = closes5
    n5 = len(prices5)
    next5: list[float | None] = [None]*n5
    for i in range(n5-1):
        next5[i] = prices5[i+1]/prices5[i] - 1
    oi_sorted = sorted(oi_by_ts.items())
    for combo, direction in [("OIup+priceup->down", -1), ("OIup+pricedown->up", +1),
                             ("OIdown+priceup->up", +1), ("OIdown+pricedown->down", -1)]:
        s12 = []
        for i in range(1, n5):
            ts = ts5(i)
            prev_ts = ts - 300000
            cur = None; prev = None
            for t, v in oi_sorted:
                if t <= ts: cur = v
                if t <= prev_ts: prev = v
            if cur is None or prev is None: continue
            oi_up = cur > prev
            price_up = prices5[i] > prices5[i-1]
            if (combo.startswith("OIup") == oi_up) and (combo.split("+")[1].startswith("priceup") == price_up):
                s12.append((i, direction))
        results.append(test_pattern(f"P12 {combo} 5m", s12, next5, min_n=20, min_edge=0.05))

    # report
    results.sort(key=lambda r: (r["verdict"] == "PATTERN", -(r["win%"] or 0)))
    print(f"{'PATTERN':<32} {'n':>6} {'win%':>7} {'avg%':>8} {'p':>7}  verdict")
    print("-"*75)
    for r in results:
        wr = f"{r['win%']:.1f}" if r['win%'] is not None else "  -"
        avg = f"{r['avg_move%']:+.3f}" if r['avg_move%'] is not None else "  -"
        p = f"{r['p']:.3f}" if r['p'] else "  -"
        print(f"{r['name']:<32} {r['n']:>6} {wr:>7} {avg:>8} {p:>7}  {r['verdict']}")

    # save
    with open("/home/liebert511/crvusdt/results/pattern-miner.csv", "w") as fh:
        fh.write("pattern,n,win_pct,avg_move_pct,p,verdict\n")
        for r in results:
            fh.write(f"{r['name']},{r['n']},{r['win%']},{r['avg_move%']},{r['p']},{r['verdict']}\n")
    print(f"\nsaved -> results/pattern-miner.csv ({len(results)} patterns)")

if __name__ == "__main__":
    main()
