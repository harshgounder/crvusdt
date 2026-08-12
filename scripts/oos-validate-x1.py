#!/usr/bin/env python3
"""oos-validate-x1.py — OUT-OF-SAMPLE validation of the X1 composite
(ALL-DOWN + high down_grad + LOW H1-persistence), discovered in-sample
on CRV/BICO/HOME/BEAT (idea #19, TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md).

Discovery numbers (in-sample): CRV 50.8% (1.16x), BEAT 56.8% (1.14x),
HOME 53.0% (1.13x), BICO mid 49.7% (1.11x).

OOS design (honest, same gate as idea #12):
  1. CROSS-COIN (TRUE OOS): WLD, JST, RONIN — 1m+5m 90d freshly pulled,
     NEVER touched during discovery. Same features, same composite.
  2. CRV TEMPORAL SPLIT: tertile thresholds from first 60d, evaluate on
     last 30d (stability check — weak OOS since discovery used full 90d).
  3. VERDICT GATE: composite >= base + 3pp on >=2/3 fresh coins AND
     CRV temporal split >= +2pp.

Composite definition (from the sweep):
  ALL-DOWN = n_crit==0 AND down_grad>0
  high down_grad = down_grad in top tertile of ALL-DOWN bars
  LOW H1 = h1max in bottom tertile of ALL-DOWN bars
  Signal: LONG next 5m bar (hold-the-bar), win = next 5m close > open.
"""
import gzip, csv, importlib.util, sys
import numpy as np

spec = importlib.util.spec_from_file_location(
    "tss", "/home/liebert511/crvusdt/scripts/topology-syllabus-sweep.py")
tss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tss)

DATA = "/home/liebert511/crvusdt/data/oos"
CRV_DATA = "/home/liebert511/crypto-quant-lab/data/crv"
OOS_COINS = ["WLDUSDT", "JSTUSDT", "RONINUSDT"]

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        ts, o, h, l, c, v = [], [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4])); v.append(float(r[5]))
    return (np.array(ts), np.array(o), np.array(h), np.array(l), np.array(c), np.array(v))

def build_features(coin, data_dir):
    """Same feature construction as topology-syllabus-sweep.build() but
    parameterized by data dir. Returns feats dict + next_up + valid mask."""
    suffix = "" if coin == "CRVUSDT" else f"-{coin}"
    ts1, o1, h1, l1, c1, v1 = load(f"{data_dir}/klines-1m-90d{suffix}.csv.gz")
    ts5, o5, h5, l5, c5, v5 = load(f"{data_dir}/klines-5m-90d{suffix}.csv.gz")
    n5 = len(ts5)
    next_up = np.zeros(n5 - 1, dtype=bool)
    next_up[:] = (c5[1:] - o5[1:]) > 0
    n = n5 - 1
    feats = {k: np.full(n, np.nan) for k in ["down_grad", "n_crit", "h1max"]}
    for i in range(n):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            continue
        oc = c1[j0:j1]; oh = h1[j0:j1]; ol = l1[j0:j1]
        R = oh.max() - ol.min()
        if R <= 0:
            continue
        feats["down_grad"][i] = max(0.0, (o1[j0] - oc[-1]) / R)
        d = np.sign(np.diff(oc))
        feats["n_crit"][i] = sum(1 for k in range(1, len(d)) if d[k] != d[k-1] and d[k-1] != 0)
        if i >= 24:
            w0 = np.searchsorted(ts1, ts5[i-24], side="left")
            w1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
            if w1 - w0 == 125:
                x = c1[w0:w1]; xv = v1[w0:w1]
                if x.std() > 0 and xv.std() > 0:
                    zp = (x - x.mean()) / (x.std() + 1e-9)
                    zv = (xv - xv.mean()) / (xv.std() + 1e-9)
                    cloud = np.stack([zp, zv], axis=1)
                    h1max, _ = tss.rips_h1(cloud)
                    feats["h1max"][i] = h1max
    return feats, next_up

def x1_composite(feats, nu, valid, thr_dg=None, thr_h1=None):
    """Composite mask. Thresholds: if None, computed as tertiles of the
    ALL-DOWN subset (discovery behavior); else fixed (temporal split)."""
    all_dn = valid & (feats["n_crit"] == 0) & (feats["down_grad"] > 0)
    dg = feats["down_grad"]; h1 = feats["h1max"]
    m = all_dn & ~np.isnan(h1)
    if thr_dg is None:
        q1, _ = np.percentile(dg[m], [33.3, 66.7])
        thr_dg = q1
    if thr_h1 is None:
        q1h, _ = np.percentile(h1[m], [33.3, 66.7])
        thr_h1 = q1h
    comp = m & (dg >= thr_dg) & (h1 <= thr_h1)
    return comp, thr_dg, thr_h1

def report(coin, feats, nu, valid, base, label=""):
    comp, _, _ = x1_composite(feats, nu, valid)
    nn = int(comp.sum())
    if nn < 30:
        print(f"  {coin} {label}: composite n={nn} <30 SKIP")
        return None
    r = float((nu[comp] > 0).mean())
    lift = r / base
    print(f"  {coin} {label}: base {base:.1%}  X1 n={nn:<5} next-up {r:.1%}  lift {lift:.2f}x  delta {r-base:+.1%}pp")
    return r, nn, lift

def main():
    print("=" * 70)
    print("X1 OOS — CROSS-COIN (fresh: WLD, JST, RONIN)")
    print("=" * 70)
    results = {}
    for coin in OOS_COINS:
        feats, nu = build_features(coin, DATA)
        valid = ~np.isnan(feats["down_grad"]) & ~np.isnan(feats["h1max"])
        base = float(nu[valid].mean())
        res = report(coin, feats, nu, valid, base)
        if res:
            results[coin] = res
    # verdict: >=2/3 coins with delta >= +3pp
    deltas = {c: (results[c][0] - results_base[c]) for c in results}
    print()
    print("  CROSS-COIN VERDICT:")
    for c in results:
        print(f"    {c}: delta {deltas[c]:+.1%}pp")
    n_pass = sum(1 for c in results if deltas[c] >= 0.03)
    print(f"  >=2/3 with +3pp: {n_pass}/3 -> {'PASS' if n_pass >= 2 else 'FAIL'}")

    print()
    print("=" * 70)
    print("X1 OOS — CRV TEMPORAL SPLIT (thresholds from first 60d, test last 30d)")
    print("=" * 70)
    feats, nu = build_features("CRVUSDT", CRV_DATA)
    valid = ~np.isnan(feats["down_grad"]) & ~np.isnan(feats["h1max"])
    # train = first 60d of bars, test = last 30d
    n = len(nu)
    split = int(n * 60 / 90)
    train_mask = np.zeros(n, dtype=bool); train_mask[:split] = True
    test_mask = np.zeros(n, dtype=bool); test_mask[split:] = True
    # thresholds from train ALL-DOWN subset
    all_dn_tr = train_mask & valid & (feats["n_crit"] == 0) & (feats["down_grad"] > 0)
    m_tr = all_dn_tr & ~np.isnan(feats["h1max"])
    q1_dg, _ = np.percentile(feats["down_grad"][m_tr], [33.3, 66.7])
    q1_h1, _ = np.percentile(feats["h1max"][m_tr], [33.3, 66.7])
    # evaluate on test
    test_valid = test_mask & valid
    base_test = float(nu[test_valid].mean())
    comp_test = test_valid & (feats["n_crit"] == 0) & (feats["down_grad"] > 0) \
                & (feats["down_grad"] >= q1_dg) & (feats["h1max"] <= q1_h1)
    nn = int(comp_test.sum())
    if nn >= 30:
        r = float((nu[comp_test] > 0).mean())
        print(f"  CRV test-30d: base {base_test:.1%}  X1 n={nn}  next-up {r:.1%}  delta {r-base_test:+.1%}pp")
        print(f"  TEMPORAL VERDICT: {'PASS' if r - base_test >= 0.02 else 'FAIL'} (need +2pp)")
    else:
        print(f"  CRV test-30d: composite n={nn} <30 SKIP")

def base_of(c):
    return results_base[c]

results_base = {}
# patch: store bases during main loop
_orig_report = report
def report2(coin, feats, nu, valid, base, label=""):
    results_base[coin] = base
    return _orig_report(coin, feats, nu, valid, base, label)
report = report2

if __name__ == "__main__":
    main()
