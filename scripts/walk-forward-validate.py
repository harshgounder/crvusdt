#!/usr/bin/env python3
"""
walk-forward-validate.py — out-of-sample validation of the CRV both-sides
Williams %R + F1 funding-gate strategy.

Method: rolling walk-forward on 400d of 1h bars.
  - window: train 60d, test 30d, roll 30d
  - train: find best WR period (7/14/21) + funding threshold (0.01/0.02/0.03%)
    by net on train window
  - test: apply the trained params to the NEXT 30d (untouched)
  - report: per-fold test net, aggregate test net, trades, winrate
  - honest gate: aggregate out-of-sample net > 0 required to call it real

Data: data/crv/klines-1h-400d-ts.csv.gz (400d of 1h bars WITH openTime, from
fetch-klines-1h-ts.py). The original klines-1h-400d.csv.gz had no timestamps,
so bar_ts() was anchored to a fixed END constant and the funding gate never
fired (0 vetoes across all folds). Fixed 2026-08-11: real openTime per bar.
"""
import gzip, csv, json, math, statistics, itertools, sys

CRV1H = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
FUND = "/home/liebert511/crypto-quant-lab/data/crv/funding-history.json"

def load_1h():
    with gzip.open(CRV1H, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return [(int(r[0]), float(r[1])) for r in rdr]  # (openTime, open)

bars = load_1h()
prices = [b[1] for b in bars]
bar_ts = [b[0] for b in bars]
fund = json.load(open(FUND))
fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}
N = len(prices)

def williams_r(s, period):
    out = []
    for i in range(len(s)):
        if i < period - 1:
            out.append(None); continue
        win = s[i-period+1:i+1]
        hh, ll = max(win), min(win)
        out.append(-100*(hh-s[i])/(hh-ll) if hh != ll else 0)
    return out

def run_both_sides(prices, ts, period, fund_thresh):
    """prices/ts are ALIGNED slices (same start index). ts[i] is the openTime
    of prices[i]. (Bug fixed 2026-08-11: previously indexed the GLOBAL bar_ts
    with the slice-local i, so test windows read timestamps from the wrong
    bars and the funding gate never fired.)"""
    n = len(prices)
    wr = williams_r(prices, period)
    pos = 0; entry = 0; net = 1.0; trades = 0; wins = 0
    for i in range(1, n):
        # funding gate: veto if |funding| in prior 8h > thresh
        if pos == 0:
            ts_i = ts[i]
            veto = False
            for t, r in fund_by_ts.items():
                if 0 <= ts_i - t < 8*3600000 and abs(r) > fund_thresh:
                    veto = True; break
            if not veto:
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
    return net, trades, wins

def main():
    H = 24  # bars per day
    train_d, test_d, roll_d = 60, 30, 30
    train_b, test_b, roll_b = train_d*H, test_d*H, roll_d*H
    folds = []
    start = 0
    while start + train_b + test_b <= N:
        tr = prices[start:start+train_b]
        tr_ts = bar_ts[start:start+train_b]
        te = prices[start+train_b:start+train_b+test_b]
        te_ts = bar_ts[start+train_b:start+train_b+test_b]
        # train: grid search
        best = None
        for period, thresh in itertools.product([7, 14, 21], [0.0001, 0.0002, 0.0003]):
            net, t, w = run_both_sides(tr, tr_ts, period, thresh)
            if t >= 10 and (best is None or net > best[0]):
                best = (net, period, thresh, t)
        if best is None:
            start += roll_b
            continue
        _, period, thresh, tr_t = best
        # test: apply trained params
        net, t, w = run_both_sides(te, te_ts, period, thresh)
        folds.append({"train_start": start, "test_start": start+train_b,
                      "period": period, "thresh": thresh, "train_trades": tr_t,
                      "test_net": net-1, "test_trades": t, "test_wr": w/t if t else 0})
        start += roll_b

    print(f"{'FOLD':<6} {'PER':>3} {'THR':>6} {'TRN_T':>5} {'TST_NET':>9} {'TST_T':>5} {'TST_WR':>6}")
    print("-"*55)
    agg_net = 1.0; agg_t = 0; agg_w = 0
    for i, f in enumerate(folds):
        print(f"{i+1:<6} {f['period']:>3} {f['thresh']:>6.4f} {f['train_trades']:>5} {f['test_net']:>+9.2%} {f['test_trades']:>5} {f['test_wr']:>6.1%}")
        agg_net *= (1 + f['test_net'])
        agg_t += f['test_trades']
        agg_w += f['test_wr'] * f['test_trades']
    print("-"*55)
    print(f"AGGREGATE out-of-sample: net={agg_net-1:+.2%}  trades={agg_t}  wr={agg_w/agg_t if agg_t else 0:.1%}  folds={len(folds)}")
    verdict = "REAL" if agg_net > 1.0 and agg_t >= 30 else "NOT-PROVEN"
    print(f"VERDICT: {verdict}")

    with open("/home/liebert511/crvusdt/results/walk-forward.csv", "w") as fh:
        fh.write("fold,period,thresh,train_trades,test_net,test_trades,test_wr\n")
        for i, f in enumerate(folds):
            fh.write(f"{i+1},{f['period']},{f['thresh']},{f['train_trades']},{f['test_net']},{f['test_trades']},{f['test_wr']}\n")
    print(f"saved -> results/walk-forward.csv ({len(folds)} folds)")

if __name__ == "__main__":
    main()
