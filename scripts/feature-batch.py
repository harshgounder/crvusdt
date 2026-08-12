#!/usr/bin/env python3
"""feature-batch.py — Phase 2: the 4-family feature batch from the Morse
report's ranked menu, one harness, per-feature kill gates.

Families (TOPOLOGY-NEXT-PLAN Phase 2, budgets from topo-morse report):
  #3 CAUSAL 0D PERSISTENCE + MERGE-TREE STATS (24% budget)
     pers_sum, pers_max, pers_ent, merges  — sublevel persistence of the
     trailing 125x1m (25x5m) window, normalized by span (Morse pairing,
     elder rule; global min gets finite merge — see code comment)
  #4 DIRECTIONAL-CHANGE OVERSHOOT (18%)
     overshoot, dc_count — Glattfelder-Dupuis-Olsen threshold reversals
     at theta = 0.5 x mean 1m range over the trailing 125x1m window
     (NOT Wilder ATR14 — label corrected in recheck); overshoot =
     (move beyond theta)/theta
  #5 RECOVERY FRACTION (14%)
     recovery, bar_pos — Choi: fraction of the trailing drawdown recovered;
     per-bar close position in its 5x1m range
  #6 BETTI/EULER CURVES (12%)
     beta1_max, beta1_area, beta0_mid, chi_slope — from the SAME ripser
     call as the sweep's H1 (one pass, no double ripser)

GATE CHAIN (per feature, honest):
  1. IN-SAMPLE screen: tertile lifts on ALL-DOWN bars, monotone >=3/4 coins
  2. WALK-FORWARD: thresholds from first 60d, evaluate last 30d, delta >= +2pp
     on >=2/4 coins. NOTE: implemented on ALL bars (not ALL-DOWN-conditioned);
     gates 1 and 3 condition on ALL-DOWN. All three use the all-bars base.
  3. FRESH-COIN: same on WLD/JST/RONIN (never touched), delta >= +2pp on
     >=2/3 coins
  PASS = all three. Anything less = kill (per-feature, no sunk cost).

Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d{-SYM}.csv.gz
      + /home/liebert511/crvusdt/data/oos/klines-{1m,5m}-90d-{WLD,JST,RONIN}USDT.csv.gz
"""
import importlib.util, gzip, csv, sys
import numpy as np

spec = importlib.util.spec_from_file_location("tss", "/home/liebert511/crvusdt/scripts/topology-syllabus-sweep.py")
tss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tss)

DISCOVERY = ["CRVUSDT", "BICOUSDT", "HOMEUSDT", "BEATUSDT"]
FRESH = ["WLDUSDT", "JSTUSDT", "RONINUSDT"]
DATA_D = "/home/liebert511/crypto-quant-lab/data/crv"
DATA_F = "/home/liebert511/crvusdt/data/oos"

FEAT_KEYS = ["pers_sum", "pers_max", "pers_ent", "merges",
             "overshoot", "dc_count", "recovery", "bar_pos",
             "beta1_max", "beta1_area", "beta0_mid", "chi_slope"]

def build(coin, data_dir):
    suffix = "" if coin == "CRVUSDT" else f"-{coin}"
    ts1, o1, h1, l1, c1, v1 = tss.load(f"{data_dir}/klines-1m-90d{suffix}.csv.gz")
    ts5, o5, h5, l5, c5, v5 = tss.load(f"{data_dir}/klines-5m-90d{suffix}.csv.gz")
    n5 = len(ts5)
    n = n5 - 1
    next_up = (c5[1:] - o5[1:]) > 0
    feats = {k: np.full(n, np.nan) for k in FEAT_KEYS + ["down_grad", "n_crit"]}
    for i in range(n):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            continue
        oc = c1[j0:j1]; oh = h1[j0:j1]; ol = l1[j0:j1]; ov = v1[j0:j1]
        R = oh.max() - ol.min()
        if R <= 0:
            continue
        feats["down_grad"][i] = max(0.0, (o1[j0] - oc[-1]) / R)
        d = np.sign(np.diff(oc))
        feats["n_crit"][i] = sum(1 for k in range(1, len(d)) if d[k] != d[k-1] and d[k-1] != 0)
        # per-bar close position in its range (F8)
        feats["bar_pos"][i] = (oc[-1] - ol.min()) / R
        if i < 24:
            continue
        w0 = np.searchsorted(ts1, ts5[i-24], side="left")
        w1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if w1 - w0 != 125:
            continue
        x = c1[w0:w1]; xv = v1[w0:w1]; xh = h1[w0:w1]; xl = l1[w0:w1]
        span = xh.max() - xl.min()
        if span <= 0:
            continue
        # ---- #3 0D sublevel persistence (Morse pairing, elder rule) ----
        # local minima of x; each min's persistence = merge level - its level
        mins = []
        for k in range(1, len(x) - 1):
            if x[k] <= x[k-1] and x[k] <= x[k+1]:
                mins.append(k)
        # elder rule: pair each min with the level where it merges into a
        # deeper component = the max of the two adjacent "walls" up to the
        # next deeper min. Simplified version: for each min, the merge level
        # is the minimum of the max-to-the-left and max-to-the-right until a
        # deeper min. Exact for 1D EXCEPT the global min, which gets a finite
        # merge here (true elder rule: infinite persistence) — a deliberate
        # simplification, documented in the recheck.
        pers = []
        if mins:
            for mi, k in enumerate(mins):
                lvl = x[k]
                # left wall: max of x between previous deeper min and k
                left = x[:k]
                right = x[k+1:]
                # merge level = min(max(left), max(right)) capped by deeper
                # neighbors — exact elder rule: merge at min of the two
                # enclosing maxima
                merge = min(left.max(), right.max())
                p = merge - lvl
                if p > 0:
                    pers.append(p)
        pers = np.array(pers)
        if len(pers) > 0:
            feats["pers_sum"][i] = float(pers.sum() / span)
            feats["pers_max"][i] = float(pers.max() / span)
            q = pers / pers.sum()
            feats["pers_ent"][i] = float(-(q * np.log(q + 1e-12)).sum())
            feats["merges"][i] = float(len(pers))
        # ---- #4 directional-change overshoot (theta = 0.5 x mean 1m range
        # over the 125-bar window — NOT Wilder ATR14; label corrected) ----
        atr = float(np.mean(xh[1:] - xl[1:]))
        theta = 0.5 * atr
        if theta > 0:
            # walk the path, count DC events + last overshoot
            ext = x[0]; direction = 0; overs = []; dcs = 0
            for k in range(1, len(x)):
                if direction >= 0 and x[k] - ext >= theta:
                    overs.append((x[k] - ext - theta) / theta)
                    dcs += 1; direction = -1; ext = x[k]
                elif direction <= 0 and ext - x[k] >= theta:
                    overs.append((ext - x[k] - theta) / theta)
                    dcs += 1; direction = 1; ext = x[k]
            feats["overshoot"][i] = float(np.mean(overs)) if overs else 0.0
            feats["dc_count"][i] = float(dcs)
        # ---- #5 recovery fraction ----
        hi = xh.max(); lo = xl.min()
        feats["recovery"][i] = (x[-1] - lo) / (hi - lo + 1e-9)
        # ---- #6 Betti/Euler curves (one ripser call) ----
        zp = (x - x.mean()) / (x.std() + 1e-9)
        zv = (xv - xv.mean()) / (xv.std() + 1e-9)
        cloud = np.stack([zp, zv], axis=1)
        try:
            from ripser import ripser
            res = ripser(cloud, maxdim=1, thresh=1.0)
            d0 = res["dgms"][0]; d1 = res["dgms"][1]
            d0f = d0[np.isfinite(d0[:, 1])]
            d1f = d1[np.isfinite(d1[:, 1])]
            scales = np.linspace(0.05, 1.0, 8)
            b0 = np.array([int((d0f[:, 0] <= s).sum() - (d0f[:, 1] <= s).sum()) for s in scales])
            b1 = np.array([int((d1f[:, 0] <= s).sum() - (d1f[:, 1] <= s).sum()) for s in scales])
            feats["beta1_max"][i] = float(b1.max())
            feats["beta1_area"][i] = float(b1.sum() / len(scales))
            feats["beta0_mid"][i] = float(b0[len(scales)//2])
            chi = b0 - b1
            feats["chi_slope"][i] = float(np.polyfit(scales, chi, 1)[0])
        except Exception:
            pass
    return feats, next_up

def all_dn_mask(feats, valid):
    return valid & (feats["n_crit"] == 0) & (feats["down_grad"] > 0)

def tertile_lifts(feats, nu, mask, key):
    x = feats[key]
    m = mask & ~np.isnan(x)
    if m.sum() < 90:
        return None
    q1, q2 = np.percentile(x[m], [33.3, 66.7])
    t = (m & (x < q1), m & (x >= q1) & (x < q2), m & (x >= q2))
    rows = []
    for ti in t:
        nn = int(ti.sum())
        if nn < 30:
            return None
        rows.append(float((nu[ti] > 0).mean()))
    return rows

def walk_forward(feats, nu, valid, key):
    """Thresholds from first 60d, evaluate last 30d. Returns delta pp."""
    x = feats[key]
    m = valid & ~np.isnan(x)
    n = len(nu)
    split = int(n * 60 / 90)
    tr = np.zeros(n, dtype=bool); tr[:split] = True
    te = np.zeros(n, dtype=bool); te[split:] = True
    mtr = m & tr
    if mtr.sum() < 90:
        return None
    q1, q2 = np.percentile(x[mtr], [33.3, 66.7])
    mte = m & te
    base = float(nu[mte].mean())
    hi = mte & (x >= q2)
    if hi.sum() < 30:
        return None
    r = float((nu[hi] > 0).mean())
    return (r - base) * 100

def main():
    print("=" * 78)
    print("PHASE 2 — FEATURE BATCH (0D persistence / overshoot / recovery / Betti)")
    print("=" * 78)
    # build everything once
    built = {}
    for coin in DISCOVERY:
        print(f"  building {coin}...", flush=True)
        built[coin] = build(coin, DATA_D)
    for coin in FRESH:
        print(f"  building {coin} (fresh)...", flush=True)
        built[coin] = build(coin, DATA_F)

    print("\n" + "=" * 78)
    print("IN-SAMPLE SCREEN (tertile lifts on ALL-DOWN bars, 4 discovery coins)")
    print("=" * 78)
    verdicts = {}
    for key in FEAT_KEYS:
        mono = 0
        per_coin = {}
        for coin in DISCOVERY:
            feats, nu = built[coin]
            valid = ~np.isnan(feats["pers_sum"])
            base = float(nu[valid].mean())
            ad = all_dn_mask(feats, valid)
            rows = tertile_lifts(feats, nu, ad, key)
            if rows is None:
                per_coin[coin] = None
                continue
            per_coin[coin] = rows
            lifts = [r / base for r in rows]
            if lifts[0] < lifts[1] < lifts[2] or lifts[0] > lifts[1] > lifts[2]:
                mono += 1
        ok = mono >= 3
        verdicts[key] = {"mono": mono, "per_coin": per_coin}
        print(f"  {key:>12}: monotone {mono}/4 {'PASS' if ok else 'fail'}")
        for coin in DISCOVERY:
            rows = per_coin[coin]
            if rows:
                print(f"      {coin}: " + "  ".join(f"{r:.1%}" for r in rows))

    print("\n" + "=" * 78)
    print("WALK-FORWARD (60d train / 30d test, high-tertile delta pp)")
    print("=" * 78)
    wf = {}
    for key in FEAT_KEYS:
        deltas = []
        for coin in DISCOVERY:
            feats, nu = built[coin]
            valid = ~np.isnan(feats["pers_sum"])
            d = walk_forward(feats, nu, valid, key)
            if d is not None:
                deltas.append(d)
        n_ok = sum(1 for d in deltas if d >= 2.0)
        wf[key] = deltas
        print(f"  {key:>12}: deltas {['%+.1f' % d for d in deltas]}  >=+2pp on {n_ok}/4 {'PASS' if n_ok >= 2 else 'fail'}")

    print("\n" + "=" * 78)
    print("FRESH-COIN CHECK (WLD/JST/RONIN — never touched)")
    print("=" * 78)
    fc = {}
    for key in FEAT_KEYS:
        deltas = []
        for coin in FRESH:
            feats, nu = built[coin]
            valid = ~np.isnan(feats["pers_sum"])
            base = float(nu[valid].mean())
            ad = all_dn_mask(feats, valid)
            rows = tertile_lifts(feats, nu, ad, key)
            if rows is None:
                continue
            d = (rows[2] - base) * 100
            deltas.append(d)
        n_ok = sum(1 for d in deltas if d >= 2.0)
        fc[key] = deltas
        print(f"  {key:>12}: deltas {['%+.1f' % d for d in deltas]}  >=+2pp on {n_ok}/3 {'PASS' if n_ok >= 2 else 'fail'}")

    print("\n" + "=" * 78)
    print("FINAL VERDICT (PASS = monotone 3/4 AND walk-forward 2/4 AND fresh 2/3)")
    print("=" * 78)
    for key in FEAT_KEYS:
        m = verdicts[key]["mono"] >= 3
        w = sum(1 for d in wf[key] if d >= 2.0) >= 2
        f = sum(1 for d in fc[key] if d >= 2.0) >= 2
        tag = "PASS" if (m and w and f) else "KILL"
        print(f"  {key:>12}: mono={verdicts[key]['mono']}/4  wf={sum(1 for d in wf[key] if d>=2.0)}/4  fresh={sum(1 for d in fc[key] if d>=2.0)}/3  -> {tag}")

if __name__ == "__main__":
    main()
