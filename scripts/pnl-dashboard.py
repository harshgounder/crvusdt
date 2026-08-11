#!/usr/bin/env python3
"""pnl-dashboard.py — exhaustive PnL dashboard for the 2 validated CRV 1h
strategies (WR14 both-sides + funding gate; candle3).

Reproduces the exact walk-forward aggregates (+168.55% / +245.58%) and slices
the OOS equity into daily/weekly/monthly PnL distributions, drawdown,
per-trade stats, and holding times. All numbers measured from trade logs with
timestamps — nothing derived from aggregates.

Mirrors: walk-forward-validate.py (WR14: open prices, per-fold grid, gate,
0.05% fee/side) and strategy-zoo.py simulate (candle3: close prices, +10% TP
cap, -100% liq floor, 0.05% fee/side).
"""
import gzip, csv, json, itertools, math, statistics as st
from datetime import datetime, timezone
import pandas as pd

CRV1H = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
FUND = "/home/liebert511/crypto-quant-lab/data/crv/funding-history.json"
OUTCSV = "/home/liebert511/crvusdt/results/pnl-dashboard.csv"
FEE = 0.0005
TP = 0.10

# ---------------------------------------------------------------- data
def load_1h():
    with gzip.open(CRV1H, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return [(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in rdr]

bars = load_1h()
ts_all = [b[0] for b in bars]
open_all = [b[1] for b in bars]
close_all = [b[4] for b in bars]
N = len(close_all)
fund = json.load(open(FUND))
fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}

# ---------------------------------------------------------------- WR14 (mirror walk-forward-validate.py)
def williams_r(s, period):
    out = []
    for i in range(len(s)):
        if i < period - 1:
            out.append(None); continue
        win = s[i-period+1:i+1]
        hh, ll = max(win), min(win)
        out.append(-100*(hh-s[i])/(hh-ll) if hh != ll else 0)
    return out

def run_wr(prices, ts, period, thresh):
    """Mirror of run_both_sides + trade log (fee-adjusted return per trade)."""
    n = len(prices)
    wr = williams_r(prices, period)
    pos = 0; entry = 0; entry_i = 0; net = 1.0; trades = 0; wins = 0; log = []
    for i in range(1, n):
        if pos == 0:
            ts_i = ts[i]
            veto = False
            for t, r in fund_by_ts.items():
                if 0 <= ts_i - t < 8*3600000 and abs(r) > thresh:
                    veto = True; break
            if not veto:
                if wr[i] is not None and wr[i] < -80:
                    pos = 1; entry = prices[i]; entry_i = i
                elif wr[i] is not None and wr[i] > -20:
                    pos = -1; entry = prices[i]; entry_i = i
        elif pos == 1:
            if wr[i] is not None and wr[i] > -50:
                ret = prices[i]/entry - 1
                r_adj = ret - 0.0005
                net *= (1 + r_adj); trades += 1; wins += 1 if ret > 0 else 0
                log.append((ts[i], r_adj, i - entry_i))
                pos = 0
        elif pos == -1:
            if wr[i] is not None and wr[i] < -50:
                ret = entry/prices[i] - 1
                r_adj = ret - 0.0005
                net *= (1 + r_adj); trades += 1; wins += 1 if ret > 0 else 0
                log.append((ts[i], r_adj, i - entry_i))
                pos = 0
    return net, trades, wins, log

# ---------------------------------------------------------------- candle3 (mirror strategy-zoo.py)
def sma_arr(s, p):
    """MUST be byte-identical to strategy-zoo.py's sma (pandas rolling mean).
    (Fixed 2026-08-11: a running-sum implementation accumulated float error —
    at bars where price == SMA exactly, the strict > comparison flipped and
    produced ONE phantom extra trade: +252.24%/632t vs validated +245.58%/631t.
    pandas rolling matches the zoo exactly.)"""
    return pd.Series(s).rolling(p, min_periods=p).mean().to_numpy()

def run_candle3(closes, ts):
    c = closes
    n = len(c)
    up3 = [False]*n; dn3 = [False]*n
    for i in range(2, n):
        up3[i] = c[i] > c[i-1] > c[i-2]
        dn3[i] = c[i] < c[i-1] < c[i-2]
    s20 = sma_arr(c, 20)
    pos = 0; entry = 0; entry_i = 0; net = 1.0; trades = 0; wins = 0; log = []
    for i in range(1, n):
        if pos == 0:
            if dn3[i]:
                pos = 1; entry = c[i]; entry_i = i
            elif up3[i]:
                pos = -1; entry = c[i]; entry_i = i
        elif pos == 1:
            if s20[i] is not None and c[i] > s20[i]:
                r = c[i]/entry - 1
                r = max(r, -1.0); r = min(r, TP)
                r_adj = r - 2*FEE
                net *= (1 + r_adj); trades += 1; wins += 1 if r > 0 else 0
                log.append((ts[i], r_adj, i - entry_i))
                pos = 0
        elif pos == -1:
            if s20[i] is not None and c[i] < s20[i]:
                r = entry/c[i] - 1
                r = max(r, -1.0); r = min(r, TP)
                r_adj = r - 2*FEE
                net *= (1 + r_adj); trades += 1; wins += 1 if r > 0 else 0
                log.append((ts[i], r_adj, i - entry_i))
                pos = 0
    return net, trades, wins, log

# ---------------------------------------------------------------- walk-forward skeleton
H = 24
train_b, test_b, roll_b = 60*H, 30*H, 30*H

def wf_wr14():
    folds = []
    start = 0
    while start + train_b + test_b <= N:
        tr = open_all[start:start+train_b]; tr_ts = ts_all[start:start+train_b]
        te = open_all[start+train_b:start+train_b+test_b]; te_ts = ts_all[start+train_b:start+train_b+test_b]
        best = None
        for period, thresh in itertools.product([7, 14, 21], [0.0001, 0.0002, 0.0003]):
            net, t, w, _ = run_wr(tr, tr_ts, period, thresh)
            if t >= 10 and (best is None or net > best[0]):
                best = (net, period, thresh, t)
        if best is None:
            start += roll_b
            continue
        _, period, thresh, tr_t = best
        net, t, w, log = run_wr(te, te_ts, period, thresh)
        folds.append({"start": start, "period": period, "thresh": thresh,
                      "test_net": net-1, "trades": t, "wr": w/t if t else 0, "log": log})
        start += roll_b
    return folds

def wf_candle3():
    folds = []
    start = 0
    while start + train_b + test_b <= N:
        te = close_all[start+train_b:start+train_b+test_b]
        te_ts = ts_all[start+train_b:start+train_b+test_b]
        net, t, w, log = run_candle3(te, te_ts)
        folds.append({"test_net": net-1, "trades": t, "wr": w/t if t else 0, "log": log})
        start += roll_b
    return folds

# ---------------------------------------------------------------- analytics
def bucketize(log):
    daily, weekly, monthly = {}, {}, {}
    for ts, r, held in log:
        dt = datetime.fromtimestamp(ts/1000, tz=timezone.utc)
        d = dt.date().isoformat()
        w = f"{dt.isocalendar()[0]}-W{dt.isocalendar()[1]:02d}"
        m = dt.strftime("%Y-%m")
        daily.setdefault(d, []).append(r)
        weekly.setdefault(w, []).append(r)
        monthly.setdefault(m, []).append(r)
    def agg(buckets):
        return [(k, math.exp(sum(math.log1p(r) for r in rs)) - 1, len(rs))
                for k, rs in sorted(buckets.items())]
    return agg(daily), agg(weekly), agg(monthly)

def stats(rows):
    rets = [r for _, r, _ in rows]
    n = len(rets)
    if n == 0:
        return None
    pos = sum(1 for r in rets if r > 0)
    return {"n": n, "pos_pct": pos/n, "mean": st.mean(rets), "median": st.median(rets),
            "std": st.stdev(rets) if n > 1 else 0.0, "best": max(rets), "worst": min(rets),
            "cum": math.prod(1+r for r in rets) - 1}

def max_dd(log):
    eq = 1.0; peak = 1.0; peak_ts = None; mdd = 0.0; trough_ts = None
    for ts, r, held in log:
        eq *= (1 + r)
        if eq > peak:
            peak = eq; peak_ts = ts
        dd = eq/peak - 1
        if dd < mdd:
            mdd = dd; trough_ts = ts
    return mdd, (trough_ts - peak_ts)/3600000 if peak_ts and trough_ts else 0

def trade_stats(log):
    rs = [r for _, r, _ in log]
    held = [h for _, _, h in log]
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r <= 0]
    aw = st.mean(wins) if wins else 0
    al = st.mean(losses) if losses else 0
    return {"trades": len(rs), "wr": len(wins)/len(rs) if rs else 0,
            "avg_win": aw, "avg_loss": al,
            "payoff_ratio": aw/abs(al) if al else float('inf'),
            "profit_factor": sum(wins)/abs(sum(losses)) if losses else float('inf'),
            "best": max(rs) if rs else 0, "worst": min(rs) if rs else 0,
            "avg_hold_h": st.mean(held) if held else 0,
            "med_hold_h": st.median(held) if held else 0}

def print_report(name, folds, oos_note=""):
    logs = [t for f in folds for t in f["log"]]
    agg = math.prod(1 + f["test_net"] for f in folds) - 1
    tot_t = sum(f["trades"] for f in folds)
    days = 30 * len(folds)
    daily, weekly, monthly = bucketize(logs)
    ds = stats(daily); ws = stats(weekly); ms = stats(monthly)
    assert ds and ws and ms, "empty bucket — cannot happen (every trade lands in a bucket)"
    mdd, mdd_h = max_dd(logs)
    ts_ = trade_stats(logs)
    print("=" * 72)
    print(f"{name}  {oos_note}")
    print("=" * 72)
    print(f"TOTAL (OOS {len(folds)} folds x 30d = {days}d): {agg:+.2%}   "
          f"annualized (365d): {(1+agg)**(365/days)-1:+.1%}")
    print(f"Folds: {len(folds)}   trades: {tot_t}   trades/day: {tot_t/days:.2f}   wr: {ts_['wr']:.1%}")
    print(f"Per-fold (monthly) nets: " + " ".join(f"{f['test_net']:+.1%}" for f in folds))
    print()
    print(f"--- DAILY PnL ({ds['n']} trading days) ---")
    print(f"  mean {ds['mean']:+.3%}  median {ds['median']:+.3%}  std {ds['std']:.3%}  "
          f"best {ds['best']:+.3%}  worst {ds['worst']:+.3%}  positive {ds['pos_pct']:.0%}  "
          f"cum {ds['cum']:+.2%}")
    active = [(k, r, t) for k, r, t in daily if t > 0]
    if active:
        ar = [r for _, r, _ in active]
        print(f"  days WITH trades: {len(active)}  mean {st.mean(ar):+.3%}  median {st.median(ar):+.3%}  "
              f"best {max(ar):+.3%}  worst {min(ar):+.3%}")
    worst_days = sorted(daily, key=lambda x: x[1])[:5]
    best_days = sorted(daily, key=lambda x: x[1], reverse=True)[:5]
    print(f"  worst 5 days: " + " | ".join(f"{k} {r:+.2%}" for k, r, _ in worst_days))
    print(f"  best  5 days: " + " | ".join(f"{k} {r:+.2%}" for k, r, _ in best_days))
    print()
    print(f"--- WEEKLY PnL ({ws['n']} weeks) ---")
    print(f"  mean {ws['mean']:+.3%}  median {ws['median']:+.3%}  std {ws['std']:.3%}  "
          f"best {ws['best']:+.3%}  worst {ws['worst']:+.3%}  positive {ws['pos_pct']:.0%}  "
          f"cum {ws['cum']:+.2%}")
    print("  week table (week: return, trades):")
    for k, r, t in weekly:
        print(f"    {k}: {r:+7.2%}  ({t}t)")
    print()
    print(f"--- MONTHLY PnL ({ms['n']} months) ---")
    print(f"  mean {ms['mean']:+.3%}  median {ms['median']:+.3%}  std {ms['std']:.3%}  "
          f"best {ms['best']:+.3%}  worst {ms['worst']:+.3%}  positive {ms['pos_pct']:.0%}  "
          f"cum {ms['cum']:+.2%}")
    for k, r, t in monthly:
        print(f"    {k}: {r:+7.2%}  ({t}t)")
    print()
    print(f"--- RISK ---")
    print(f"  max drawdown (OOS equity): {mdd:.1%}   duration peak->trough: {mdd_h:.0f}h")
    print(f"  per-trade: avg win {ts_['avg_win']:+.3%}  avg loss {ts_['avg_loss']:+.3%}  "
          f"payoff ratio {ts_['payoff_ratio']:.2f}  profit factor {ts_['profit_factor']:.2f}")
    print(f"  best trade {ts_['best']:+.2%}  worst trade {ts_['worst']:+.2%}  "
          f"avg hold {ts_['avg_hold_h']:.1f}h  median hold {ts_['med_hold_h']:.1f}h")
    print()
    return {"name": name, "agg": agg, "days": days, "trades": tot_t, "wr": ts_["wr"],
            "daily": ds, "weekly": ws, "monthly": ms, "mdd": mdd, "ts": ts_}

# ---------------------------------------------------------------- run
if __name__ == "__main__":
    wr_folds = wf_wr14()
    print(f"WR14: {len(wr_folds)} folds, aggregate {math.prod(1+f['test_net'] for f in wr_folds)-1:+.2%} "
          f"(expect +168.55%)")
    c3_folds = wf_candle3()
    print(f"candle3: {len(c3_folds)} folds, aggregate {math.prod(1+f['test_net'] for f in c3_folds)-1:+.2%} "
          f"(expect +245.58%)")
    print()

    r1 = print_report("STRATEGY 1: WR14 both-sides + funding gate", wr_folds,
                      "(fixed: per-fold grid period/thresh, open-price entries, 0.05%/side)")
    r2 = print_report("STRATEGY 2: candle3 (3green->short / 3red->long, SMA20 exit)",
                      c3_folds, "(frozen params, close-price entries, 0.05%/side, +10% TP cap, -100% liq floor)")

    # OOS date range
    first = ts_all[train_b]
    last = ts_all[train_b + test_b*len(wr_folds) - 1]
    print("OOS WINDOW:", datetime.fromtimestamp(first/1000, tz=timezone.utc).date(),
          "->", datetime.fromtimestamp(last/1000, tz=timezone.utc).date(),
          f"({len(wr_folds)*30} days)")

    # ---------------------------------------------------------------- CSV
    with open(OUTCSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["strategy", "bucket", "key", "return", "trades"])
        for r, folds in [(r1, wr_folds), (r2, c3_folds)]:
            logs = [t for fl in folds for t in fl["log"]]
            daily, weekly, monthly = bucketize(logs)
            for k, v, t in daily:
                w.writerow([r["name"], "daily", k, f"{v:.6f}", t])
            for k, v, t in weekly:
                w.writerow([r["name"], "weekly", k, f"{v:.6f}", t])
            for k, v, t in monthly:
                w.writerow([r["name"], "monthly", k, f"{v:.6f}", t])
    print(f"\nsaved -> {OUTCSV}")
