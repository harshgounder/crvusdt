#!/usr/bin/env python3
"""two-state-softmax.py — the honest baseline for ideas #24-26.

Per QUANTUM-TRADE-RESEARCH-SYNTHESIS.md (rank 5, EV 8.4):
  A real-valued 2-state softmax baseline BEFORE any complex-amplitude
  model. The superposition framing earns its phase parameter ONLY if
  it beats this OOS. Without that ablation, |psi|^2 is just a
  complicated way to write a probability.

Model: P(B) = sigmoid(w·x + b) — logistic regression on pre-fill
state features (Table 14):
  - TROUGH flag (mid-price local min, window 5)
  - CREST flag (mid-price local max, window 5)
  - queue imbalance (bidQty-askQty)/(bidQty+askQty) at best level
  - flow: signed trade imbalance over last 1s/5s
  - duration: time since last trade
  - burst: event count in last 1s

Gate (the 6 collapse tests, adapted to what the tape supports):
  1. Calibration: Brier score + reliability
  2. OOS log loss vs the base-rate model (no features)
  3. TROUGH coefficient: positive and significant (bootstrap CI)
  4. Economic value: net bps per trade at 6bp cost (does the edge
     survive? — the trough edge is sub-second, so this is expected
     to FAIL at 5m; the honest question is at next-trade horizon)

Data: data/live/l2/*.jsonl (mid + queue) + data/live/trades/*.jsonl.
"""
import json, glob
import numpy as np

REPO = "/home/liebert511/crvusdt"

def load_mid():
    ts_mid, mids, bq, aq = [], [], [], []
    for f in sorted(glob.glob(f"{REPO}/data/live/l2/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                    b, a = d.get("b", []), d.get("a", [])
                    if not b or not a:
                        continue
                    bb, ba = float(b[0][0]), float(a[0][0])
                    if bb <= 0 or ba <= 0:
                        continue
                    ts_mid.append(d["t"])
                    mids.append((bb + ba) / 2)
                    bq.append(float(b[0][1]))
                    aq.append(float(a[0][1]))
                except Exception:
                    pass
    return (np.array(ts_mid), np.array(mids), np.array(bq), np.array(aq))

def load_trades():
    ts, p, m = [], [], []
    for f in sorted(glob.glob(f"{REPO}/data/live/trades/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0:
                        continue
                    ts.append(int(t["t"])); p.append(px); m.append(bool(t["m"]))
                except Exception:
                    pass
    return np.array(ts), np.array(p), np.array(m)

def main():
    print("=" * 70)
    print("TWO-STATE SOFTMAX BASELINE — ideas #24-26 honest test")
    print("=" * 70)
    ts_mid, mids, bq, aq = load_mid()
    ts, p, m = load_trades()
    buy = ~m
    base = buy.mean()
    print(f"mid: {len(mids)}  trades: {len(ts)}  base buy-rate: {base:.3f}")

    # ---- features at each TRADE (pre-fill state) ----
    # for each trade, look back at the mid tape for the last mid sample
    # before it: trough/crest flag, queue imbalance, duration, burst
    W = 5
    trough = np.zeros(len(mids), dtype=bool)
    crest = np.zeros(len(mids), dtype=bool)
    for i in range(W, len(mids) - W):
        win = mids[i-W:i+W+1]
        if mids[i] <= win.min() + 1e-9:
            trough[i] = True
        if mids[i] >= win.max() - 1e-9:
            crest[i] = True

    # map each trade to the last mid sample before it
    mid_idx = np.searchsorted(ts_mid, ts, side="right") - 1
    valid = mid_idx >= 0
    mid_idx = mid_idx[valid]
    t_valid = ts[valid]
    b_valid = buy[valid]

    # features
    X = []
    y = []
    n = len(t_valid)
    for i in range(n):
        mi = mid_idx[i]
        if mi < W or mi >= len(mids) - W:
            continue
        # trough/crest at the last mid sample
        f_trough = 1.0 if trough[mi] else 0.0
        f_crest = 1.0 if crest[mi] else 0.0
        # queue imbalance
        qb, qa = bq[mi], aq[mi]
        f_queue = (qb - qa) / (qb + qa + 1e-9)
        # flow: signed trade imbalance over last 5s
        t0 = t_valid[i]
        j0 = np.searchsorted(ts, t0 - 5000)
        j1 = np.searchsorted(ts, t0)
        if j1 - j0 > 0:
            f_flow = (buy[j0:j1].sum() - (~buy[j0:j1]).sum()) / (j1 - j0)
        else:
            f_flow = 0.0
        # duration: time since last trade
        f_dur = 0.0 if i == 0 else min(10.0, (t_valid[i] - t_valid[i-1]) / 1000.0)
        # burst: event count in last 1s
        jb = np.searchsorted(ts, t0 - 1000)
        f_burst = min(50.0, float(i - jb))
        X.append([f_trough, f_crest, f_queue, f_flow, f_dur, f_burst])
        y.append(1.0 if b_valid[i] else 0.0)
    X = np.array(X)
    y = np.array(y)
    print(f"samples: {len(y)}  features: {X.shape[1]}")

    # ---- train/test split (temporal: first 70% train, last 30% test) ----
    split = int(0.7 * len(y))
    Xtr, ytr = X[:split], y[:split]
    Xte, yte = X[split:], y[split:]
    print(f"train: {len(ytr)}  test: {len(yte)}")

    # ---- logistic regression (IRLS, closed-form) ----
    def logit_fit(Xt, yt, iters=20):
        Xb = np.column_stack([np.ones(len(Xt)), Xt])
        b = np.zeros(Xb.shape[1])
        for _ in range(iters):
            p = 1 / (1 + np.exp(-Xb @ b))
            Wd = p * (1 - p)
            XWX = Xb.T @ (Wd[:, None] * Xb)
            XWy = Xb.T @ (yt - p + Wd * (Xb @ b))
            b = np.linalg.solve(XWX + 1e-6 * np.eye(Xb.shape[1]), XWy)
        return b

    coef = logit_fit(Xtr, ytr)
    names = ["bias", "trough", "crest", "queue", "flow", "dur", "burst"]
    print("\ncoefficients:")
    for nm, c in zip(names, coef):
        print(f"  {nm:>7}: {c:+.4f}")

    # ---- test metrics ----
    Xb_te = np.column_stack([np.ones(len(Xte)), Xte])
    p_te = 1 / (1 + np.exp(-Xb_te @ coef))
    # log loss vs base-rate model
    ll_model = -np.mean(yte * np.log(p_te + 1e-12) + (1 - yte) * np.log(1 - p_te + 1e-12))
    ll_base = -np.mean(yte * np.log(base + 1e-12) + (1 - yte) * np.log(1 - base + 1e-12))
    brier = np.mean((p_te - yte) ** 2)
    brier_base = np.mean((base - yte) ** 2)
    print(f"\ntest log loss: model {ll_model:.4f} vs base {ll_base:.4f} "
          f"({'BEATS' if ll_model < ll_base else 'LOSES'})")
    print(f"test Brier: model {brier:.4f} vs base {brier_base:.4f} "
          f"({'BEATS' if brier < brier_base else 'LOSES'})")

    # ---- trough coefficient significance (bootstrap) ----
    rng = np.random.default_rng(42)
    coefs = []
    for _ in range(200):
        idx = rng.choice(len(ytr), len(ytr), replace=True)
        coefs.append(logit_fit(Xtr[idx], ytr[idx], iters=10)[1])
    coefs = np.array(coefs)
    lo, hi = np.percentile(coefs, [2.5, 97.5])
    print(f"\ntrough coef: {coef[1]:+.4f}  CI95 [{lo:+.4f}, {hi:+.4f}]  "
          f"({'SIGNIFICANT' if lo > 0 or hi < 0 else 'NOT significant'})")

    # ---- economic value: next-trade edge at 6bp ----
    # the model's edge: P(B) > 0.5 -> buy next trade. expected move?
    # (we don't have per-trade PnL; the honest proxy is the win rate
    # of the model's directional call vs base)
    call = p_te > 0.5
    if call.sum() > 0:
        wr = yte[call].mean()
        print(f"\nmodel calls buy on {call.sum()}/{len(yte)} test trades, "
              f"win rate {wr:.1%} vs base {base:.1%} "
              f"({'EDGE' if wr > base + 0.006 else 'no 6bp edge'})")

    print("\nDONE")

if __name__ == "__main__":
    main()
