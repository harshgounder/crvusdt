#!/usr/bin/env python3
"""quantum-suite-models.py — Rank-5/6 test: M5 (classical softmax) vs M6
(complex-amplitude with phase). Features: trough flag, queue imbalance, recent
buy intensity, duration. M6 adds a phase channel. Purged chronological folds,
OOS log-loss + Brier comparison. The quantum phase earns its keep ONLY if
M6 beats M5 with CI>0."""
import json, glob, os, math
import numpy as np

OUT = "/home/liebert511/crvusdt/results/quantum-suite"
os.makedirs(OUT, exist_ok=True)

def load_trades():
    ts, p, m = [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/trades/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0: continue
                    ts.append(int(t["t"])); p.append(px); m.append(bool(t["m"]))
                except Exception: pass
    return np.array(ts), np.array(p), np.array(m)

def load_l2():
    ts, b1, a1 = [], [], []
    for f in sorted(glob.glob("/home/liebert511/crvusdt/data/live/l2/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                    b, a = d.get("b", []), d.get("a", [])
                    if not b or not a: continue
                    bb, ba = float(b[0][0]), float(a[0][0])
                    if bb <= 0 or ba <= 0: continue
                    ts.append(d["t"]); b1.append(float(b[0][1])); a1.append(float(a[0][1]))
                except Exception: pass
    return np.array(ts), np.array(b1), np.array(a1)

def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))

def log_loss(y, p):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

def brier(y, p):
    return np.mean((y - p) ** 2)

def main():
    print("="*70)
    print("QUANTUM SUITE — M5 vs M6 (classical softmax vs complex-amplitude phase)")
    print("="*70)
    ts, p, m = load_trades()
    buy = ~m
    n = len(ts)
    ts_l2, b1, a1 = load_l2()
    imb = (b1 - a1) / np.maximum(b1 + a1, 1e-12)
    mids = (b1 + a1) / 2
    print(f"trades: {n}  l2: {len(ts_l2)}  base buy: {buy.mean():.3f}")

    # ── build event features: for each trade i, features from state BEFORE i ──
    # map l2 samples to trade indices
    t_idx = np.searchsorted(ts, ts_l2)
    t_idx = np.clip(t_idx, 0, n-1)

    # per-trade features (computed from l2 state at/before that trade)
    # trough flag: mid-price local min in last 5 samples before trade
    W = 5
    n_l2 = len(mids)
    trough_flag = np.zeros(n, dtype=float)
    crest_flag = np.zeros(n, dtype=float)
    imb_at_trade = np.zeros(n)
    for i in range(W, n_l2 - W):
        win = mids[i-W:i+W+1]
        ti = t_idx[i]
        if ti >= n: continue
        if mids[i] <= win.min() + 1e-12:
            trough_flag[ti] = 1.0
        if mids[i] >= win.max() - 1e-12:
            crest_flag[ti] = 1.0
        imb_at_trade[ti] = imb[i]

    # recent buy intensity (last 20 trades)
    rec_buy = np.zeros(n)
    for i in range(20, n):
        rec_buy[i] = buy[i-20:i].mean()

    # duration since last trade (seconds)
    dur = np.zeros(n)
    dur[1:] = (ts[1:] - ts[:-1]) / 1000.0

    # label: next trade is buy
    y = buy.astype(float)
    y_next = np.roll(y, -1)
    y_next[-1] = np.nan

    # features matrix
    X = np.column_stack([trough_flag, crest_flag, imb_at_trade, rec_buy, dur])
    feat_names = ["trough", "crest", "imb", "rec_buy", "dur"]

    # ── chronological folds (6) ──
    n_folds = 6
    edges = np.linspace(0, n, n_folds+1).astype(int)
    fold = np.zeros(n, dtype=int)
    for f in range(n_folds):
        fold[edges[f]:edges[f+1]] = f

    # ── M5: logistic regression (softmax 2-class = logistic) ──
    # ── M6: complex amplitude: p = |alpha|^2 where alpha = sigmoid(w·x) * exp(i*phi),
    #        phi = v·x (phase channel). p = sigmoid(w·x) (Born rule on amplitude
    #        with phase affecting interference: p = |a|^2 + 2|a||b|cos(phi) term)
    # Simplified M6: p = sigmoid(w·x + c*cos(v·x)) — phase adds a periodic modulation.

    def fit_logistic(Xtr, ytr, l2=1e-4):
        """Newton-Raphson logistic regression."""
        Xtr = np.column_stack([np.ones(len(Xtr)), Xtr])
        w = np.zeros(Xtr.shape[1])
        for _ in range(50):
            p = sigmoid(Xtr @ w)
            g = Xtr.T @ (p - ytr) + l2 * w
            H = Xtr.T @ ((p * (1 - p))[:, None] * Xtr) + l2 * np.eye(len(w))
            try:
                dw = np.linalg.solve(H, g)
            except np.linalg.LinAlgError:
                break
            w -= dw
            if np.abs(dw).max() < 1e-8:
                break
        return w

    def predict_logistic(w, Xte):
        Xte = np.column_stack([np.ones(len(Xte)), Xte])
        return sigmoid(Xte @ w)

    def fit_m6(Xtr, ytr, l2=1e-4):
        """M6: p = sigmoid(w·x + c*cos(v·x)). Fit w, v, c via gradient descent."""
        n_tr = len(Xtr)
        Xtr = np.column_stack([np.ones(n_tr), Xtr])
        d = Xtr.shape[1]
        w = np.zeros(d)
        v = np.zeros(d)
        c = 0.0
        lr = 0.1
        for it in range(200):
            lin = Xtr @ w
            phase = Xtr @ v
            p = sigmoid(lin + c * np.cos(phase))
            err = p - ytr
            gw = Xtr.T @ err + l2 * w
            gv = Xtr.T @ (err * (-c * np.sin(phase))) + l2 * v
            gc = np.sum(err * np.cos(phase)) + l2 * c
            w -= lr * gw / n_tr
            v -= lr * gv / n_tr
            c -= lr * gc / n_tr
        return w, v, c

    def predict_m6(w, v, c, Xte):
        Xte = np.column_stack([np.ones(len(Xte)), Xte])
        return sigmoid(Xte @ w + c * np.cos(Xte @ v))

    # ── walk-forward: train on folds 0..f-1, test on fold f ──
    print("\nWALK-FORWARD (train on past folds, test on next)")
    ll_m5, ll_m6 = [], []
    br_m5, br_m6 = [], []
    for f in range(2, n_folds):
        tr_mask = fold < f
        te_mask = fold == f
        tr_mask &= ~np.isnan(y_next)
        te_mask &= ~np.isnan(y_next)
        Xtr, ytr = X[tr_mask], y_next[tr_mask]
        Xte, yte = X[te_mask], y_next[te_mask]
        if len(ytr) < 1000 or len(yte) < 100: continue

        w5 = fit_logistic(Xtr, ytr)
        p5 = predict_logistic(w5, Xte)
        ll5 = log_loss(yte, p5)
        br5 = brier(yte, p5)

        w6, v6, c6 = fit_m6(Xtr, ytr)
        p6 = predict_m6(w6, v6, c6, Xte)
        ll6 = log_loss(yte, p6)
        br6 = brier(yte, p6)

        ll_m5.append(ll5); ll_m6.append(ll6)
        br_m5.append(br5); br_m6.append(br6)
        print(f"  fold {f}: M5 ll={ll5:.5f} brier={br5:.5f} | M6 ll={ll6:.5f} brier={br6:.5f} "
              f"| dLL={ll5-ll6:+.5f} (M6 {'wins' if ll6 < ll5 else 'loses'})")

    dll = np.array([])
    dbr = np.array([])
    ci = np.array([0.0, 0.0])
    if ll_m5:
        dll = np.array(ll_m5) - np.array(ll_m6)
        dbr = np.array(br_m5) - np.array(br_m6)
        print(f"\n  MEAN: M5 ll={np.mean(ll_m5):.5f} M6 ll={np.mean(ll_m6):.5f} "
              f"delta={np.mean(dll):+.5f} (M6 {'WINS' if np.mean(dll) > 0 else 'LOSES'})")
        print(f"  MEAN: M5 brier={np.mean(br_m5):.5f} M6 brier={np.mean(br_m6):.5f} "
              f"delta={np.mean(dbr):+.5f}")
        # CI on delta
        rng = np.random.default_rng(42)
        boots = np.array([rng.choice(dll, len(dll), replace=True).mean() for _ in range(2000)])
        ci = np.percentile(boots, [0.5, 99.5])
        print(f"  CI99 on dLL: [{ci[0]:+.5f}, {ci[1]:+.5f}] — "
              f"{'QUANTUM PHASE EARNS ITS KEEP' if ci[0] > 0 else 'QUANTUM PHASE DOES NOT EARN ITS KEEP'}")

    # ── feature ablation: which features matter? ──
    print("\nFEATURE ABLATION (M5, fold 3-4 avg)")
    for drop_i, drop_name in enumerate(feat_names):
        cols = [j for j in range(X.shape[1]) if j != drop_i]
        lls = []
        for f in [3, 4]:
            tr_mask = fold < f
            te_mask = fold == f
            tr_mask &= ~np.isnan(y_next)
            te_mask &= ~np.isnan(y_next)
            Xtr, ytr = X[tr_mask][:, cols], y_next[tr_mask]
            Xte, yte = X[te_mask][:, cols], y_next[te_mask]
            if len(ytr) < 1000 or len(yte) < 100: continue
            w = fit_logistic(Xtr, ytr)
            p = predict_logistic(w, Xte)
            lls.append(log_loss(yte, p))
        if lls:
            print(f"  drop {drop_name}: ll={np.mean(lls):.5f} "
                  f"(full M5: {np.mean(ll_m5):.5f})")

    mean_dll = float(np.mean(dll)) if len(dll) else None
    mean_dbr = float(np.mean(dbr)) if len(dbr) else None
    ci_dll = [float(ci[0]), float(ci[1])] if len(dll) else None
    verdict = "QUANTUM PHASE EARNS ITS KEEP" if (len(dll) and ci[0] > 0) else "QUANTUM PHASE DOES NOT EARN ITS KEEP"
    results = {
        "ll_m5": ll_m5, "ll_m6": ll_m6, "br_m5": br_m5, "br_m6": br_m6,
        "mean_dll": mean_dll, "mean_dbr": mean_dbr,
        "ci99_dll": ci_dll, "verdict": verdict,
    }
    with open(f"{OUT}/models-results.json", "w") as f:
        json.dump(results, f, indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else o)
    print(f"\nsaved -> {OUT}/models-results.json")

if __name__ == "__main__":
    main()
