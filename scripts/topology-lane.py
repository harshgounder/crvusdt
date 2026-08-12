#!/usr/bin/env python3
"""topology-lane.py — user's idea #18: the planes aren't planes — CW complexes,
Morse theory, knot theory. Honest testable translations:

  MORSE BRANCH (A): the pattern zoo IS critical-point classification. New
    layer = PERSISTENCE of extrema: how deep is the V before it annihilates
    (Morse cancellation). Per 5m bar from 5x1m components:
      - n_crit: interior local extrema of the close path (0=monotone, 1=turn, 2+)
      - valley_pers: min(left_max, right_max) - valley_floor (normalized by R)
      - peak_pers:  peak_top - max(left_min, right_min) (normalized by R)
      - down_grad: (o - c)/R for monotone-down bars (the ALL-DOWN depth)
    Test: does persistence SPLIT the validated patterns? (deep vs shallow)

  CW/HOMOLOGY BRANCH (B): proper 1D sublevel-set persistence (Morse pairing,
    elder rule) on trailing 25x1m windows. Feature = max persistence of any
    minimum (deepest multi-bar valley before cancellation) + same for maxima.
    This is the exact H0-persistence of the candle chain complex — the
    quantitative version of "which cells survive".

  KNOT BRANCH (C): embed (time, price, volume) over trailing 24x5m bars,
    close the loop, project to (price, volume), compute WRITHE = sum of
    signed self-crossings. |writhe| = tangling of the recent path. Low-prior
    probe (knot invariants are perturbation-unstable — honest expectation:
    weak or nothing; measure it anyway).

Design: same hold-the-bar as fee-aware-backtest (pattern at bar T, long
open T+1 -> close T+1). Universe: CRV + BICO + HOME + BEAT, 90d. Report
win rate + lift vs base, per branch, pooled + per-coin for the pattern
branches. NO gudhi: at bar level (5-25 points) Rips homology is
underpowered; 1D persistence is the principled Morse/CW invariant and is
exact in numpy. Trade-level Rips (the real CW test) = future work, needs
denser clouds + gudhi.

Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d-{SYM}.csv.gz
"""
import gzip, csv
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
COINS = ["CRVUSDT", "BICOUSDT", "HOMEUSDT", "BEATUSDT"]

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        ts, o, h, l, c, v = [], [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4])); v.append(float(r[5]))
    return (np.array(ts), np.array(o), np.array(h), np.array(l), np.array(c), np.array(v))

# ---------------- Morse helpers ----------------

def critical_points(closes):
    """Indices of interior local extrema of a small close sequence."""
    d = np.sign(np.diff(closes))
    idx = []
    for i in range(1, len(d)):
        if d[i] != d[i-1] and d[i-1] != 0:
            idx.append(i)  # extremum between i-1 and i+1, located at i
    return idx

def bar_morse_features(o, h, l, c, v):
    """Per 5m bar from its 5 1m components. Returns dict of Morse features."""
    R = h.max() - l.min()
    feats = {"n_crit": 0, "valley_pers": 0.0, "peak_pers": 0.0,
             "down_grad": 0.0, "up_grad": 0.0, "R": R}
    if R <= 0:
        return feats
    crits = critical_points(c)
    feats["n_crit"] = len(crits)
    # interior valley persistence (Morse cancellation depth)
    vp = 0.0
    for i in crits:
        if i == 0 or i == len(c) - 1:
            continue
        if c[i] < c[i-1] and c[i] < c[i+1]:  # local min in closes
            left_max = h[:i].max() if i > 0 else h[i]
            right_max = h[i+1:].max() if i+1 < len(h) else h[i]
            pers = min(left_max, right_max) - l[i]
            vp = max(vp, pers)
        elif c[i] > c[i-1] and c[i] > c[i+1]:  # local max
            left_min = l[:i].min() if i > 0 else l[i]
            right_min = l[i+1:].min() if i+1 < len(l) else l[i]
            pers = h[i] - max(left_min, right_min)
            feats["peak_pers"] = max(feats["peak_pers"], pers)
    feats["valley_pers"] = vp
    feats["down_grad"] = max(0.0, (o[0] - c[-1]) / R)      # monotone-down depth fraction
    feats["up_grad"] = max(0.0, (c[-1] - o[0]) / R)
    return feats

def sublevel_persistence(x):
    """H0 sublevel-set persistence of 1D signal x (Morse pairing, elder rule).
    Returns (min_pairs, max_min_pers, max_peak_pers) where max_peak_pers is
    from superlevel sets (persistence of maxima, computed on -x)."""
    n = len(x)
    def run(y):
        order = sorted(range(n), key=lambda i: y[i])
        parent = list(range(n))
        birth = {}
        alive = [False] * n
        comp_birth = {}
        pairs = []
        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for v in order:
            val = y[v]
            nb = [u for u in (v - 1, v + 1) if 0 <= u < n and alive[u]]
            alive[v] = True
            if not nb:
                birth[v] = val
                comp_birth[v] = val
            elif len(nb) == 1:
                parent[v] = find(nb[0])
            else:
                roots = list({find(u) for u in nb})
                if len(roots) == 1:
                    parent[v] = roots[0]
                else:
                    # elder survives; younger (higher birth) dies at val
                    r_old = min(roots, key=lambda r: comp_birth[r])
                    r_new = max(roots, key=lambda r: comp_birth[r])
                    pairs.append((comp_birth[r_new], val))
                    parent[r_new] = r_old
                    parent[v] = r_old
        return pairs
    min_pairs = run(x)
    max_pairs = run(-np.array(x, dtype=float))
    max_min_pers = max((d - b for b, d in min_pairs), default=0.0)
    max_peak_pers = max((d - b for b, d in max_pairs), default=0.0)
    return min_pairs, max_min_pers, max_peak_pers

# ---------------- Knot helpers ----------------

def seg_intersect(p1, p2, p3, p4):
    """Do segments (p1,p2) and (p3,p4) properly cross in 2D?"""
    def orient(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    d1 = orient(p3, p4, p1); d2 = orient(p3, p4, p2)
    d3 = orient(p1, p2, p3); d4 = orient(p1, p2, p4)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
        return True
    return False

def projected_writhe(points):
    """Writhe of a closed polygonal curve from its 2D projection:
    sum of signed crossings (orientation sign). points: (N+1, 2) closed."""
    n = len(points) - 1
    w = 0.0
    for i in range(n):
        a1, a2 = points[i], points[i+1]
        for j in range(i+1, n):
            if j == i + 1:
                continue
            b1, b2 = points[j], points[j+1]
            if seg_intersect(a1, a2, b1, b2):
                s = np.sign((a2[0]-a1[0])*(b2[1]-b1[1]) - (a2[1]-a1[1])*(b2[0]-b1[0]))
                w += s
    return w

# ---------------- Main ----------------

def build(coin):
    suffix = "" if coin == "CRVUSDT" else f"-{coin}"
    ts1, o1, h1, l1, c1, v1 = load(f"{DATA}/klines-1m-90d{suffix}.csv.gz")
    ts5, o5, h5, l5, c5, v5 = load(f"{DATA}/klines-5m-90d{suffix}.csv.gz")
    n5 = len(ts5)
    next_up = np.zeros(n5 - 1, dtype=bool)
    next_up[:] = (c5[1:] - o5[1:]) > 0
    feats = []
    for i in range(n5):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            feats.append(None)
            continue
        f = bar_morse_features(o1[j0:j1], h1[j0:j1], l1[j0:j1], c1[j0:j1], v1[j0:j1])
        f["next_up"] = bool(next_up[i]) if i < n5 - 1 else None
        feats.append(f)
    # trailing-window persistence (25x1m closes) + writhe (24x5m loop)
    n = len(feats)
    win_pers = np.zeros(n, dtype=float)
    win_peak = np.zeros(n, dtype=float)
    writhe = np.zeros(n, dtype=float)
    for i in range(n):
        if feats[i] is None:
            continue
        if i >= 24:
            # 25x1m closes ending at bar i
            j0 = np.searchsorted(ts1, ts5[i-24], side="left")
            j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
            if j1 - j0 == 125:
                x = c1[j0:j1]
                _, mp, pp = sublevel_persistence(x)
                win_pers[i] = mp
                win_peak[i] = pp
            # 24x5m (t, close, volume) closed loop -> (price, volume) projection
            a, b = i - 23, i + 1
            if b <= n5:
                pc = c5[a:b]
                pv = v5[a:b]
                if pc.std() > 0 and pv.std() > 0:
                    zp = (pc - pc.mean()) / pc.std()
                    zv = (pv - pv.mean()) / pv.std()
                    loop = np.stack([zp, zv], axis=1)
                    loop = np.vstack([loop, loop[0]])
                    writhe[i] = projected_writhe(loop)
    return feats, win_pers, win_peak, writhe, next_up, ts1, ts5, v1, c1

def tertiles(x, mask):
    """Split mask by x tertiles. Returns (t1_mask, t2_mask, t3_mask)."""
    xv = x[mask]
    if len(xv) < 30:
        return None
    q1, q2 = np.percentile(xv, [33.3, 66.7])
    return (mask & (x < q1), mask & (x >= q1) & (x < q2), mask & (x >= q2))

def lift_table(name, feats, mask, next_up, base, feature, label, want_high):
    def g(f, k, d=0.0):
        return d if f is None else f.get(k, d)
    t = tertiles(np.array([g(f, feature) for f in feats], dtype=float), mask)
    if t is None:
        print(f"    {label}: n<30 skip")
        return None
    rows = []
    for ti, tag in zip(t, ["low", "mid", "high"]):
        n = int(ti.sum())
        if n < 30:
            continue
        r = float((next_up[ti] > 0).mean())
        rows.append((tag, n, r, r / base))
        print(f"    {label} {tag:>4}: n={n:<5} next-up {r:.1%}  lift {r/base:.2f}x")
    return rows

def main():
    for coin in COINS:
        print(f"\n{'='*70}\n{coin}\n{'='*70}")
        feats, win_pers, win_peak, writhe, next_up, ts1, ts5, v1, c1 = build(coin)
        n = len(feats)
        ok = np.array([f is not None for f in feats])[:-1] & np.array([f is not None for f in feats])[1:]
        fv = feats[:n-1]
        nu = next_up[:n-1]
        valid = np.array([f is not None for f in fv])
        base = float(nu[valid].mean())
        print(f"    base next-5m-up: {base:.1%}  (valid bars {int(valid.sum())})")
        def g(f, k, d=0.0):
            return d if f is None else f.get(k, d)
        d = np.array([g(f, "down_grad") for f in fv], dtype=float)
        vp = np.array([g(f, "valley_pers") for f in fv], dtype=float)
        pp = np.array([g(f, "peak_pers") for f in fv], dtype=float)
        nc = np.array([g(f, "n_crit") for f in fv], dtype=int)
        signs = np.sign(d - 0)  # monotone-down flag
        all_dn = valid & (nc == 0) & (d > 0) & (pp == 0)
        all_up = valid & (nc == 0) & (d == 0) & (pp == 0)
        print(f"    ALL-DOWN bars: n={int(all_dn.sum())}  next-up {(nu[all_dn]>0).mean() if all_dn.sum() else 0:.1%}")
        # A: persistence splits
        print("  -- MORSE A: does depth split the patterns? --")
        lift_table(coin, fv, all_dn, nu, base, "down_grad", "ALL-DOWN down_grad", True)
        vshape = valid & (nc >= 1) & (vp > 0) & (pp == 0)
        lift_table(coin, fv, vshape, nu, base, "valley_pers", "V-type valley_pers", True)
        invv = valid & (nc >= 1) & (pp > 0) & (vp == 0)
        lift_table(coin, fv, invv, nu, base, "peak_pers", "INV-V peak_pers", True)
        print(f"    V-type n={int(vshape.sum())}  INV-V n={int(invv.sum())}  ALL-UP n={int(all_up.sum())}")
        # B: window persistence
        print("  -- CW/HOMOLOGY B: trailing-25 window persistence --")
        wm = valid & (win_pers[:n-1] > 0)
        lift_table(name, fv, wm, nu, base, "x", None, True) if False else None
        xp = np.where(valid, win_pers[:n-1], np.nan)
        xm = valid & ~np.isnan(xp)
        t = tertiles(xp, xm)
        if t:
            for ti, tag in zip(t, ["low", "mid", "high"]):
                nn = int(ti.sum())
                if nn < 30: continue
                r = float((nu[ti] > 0).mean())
                print(f"    win_pers {tag:>4}: n={nn:<5} next-up {r:.1%}  lift {r/base:.2f}x")
        # D: 6D — honest 90d slice = (P, Q) state path; C/A/B are live-only
        print("  -- 6D BRANCH D: Q-path persistence (volume as 2nd dim) --")
        # trailing-25 volume persistence
        qp = np.full(len(fv), np.nan)
        for i in range(len(fv)):
            if fv[i] is None or i < 24:
                continue
            j0 = np.searchsorted(ts1, ts5[i-24], side="left")
            j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
            if j1 - j0 == 125:
                _, _, ppq = sublevel_persistence(v1[j0:j1])
                qp[i] = ppq
        qm = valid & ~np.isnan(qp)
        t = tertiles(qp, qm)
        if t:
            for ti, tag in zip(t, ["low", "mid", "high"]):
                nn = int(ti.sum())
                if nn < 30: continue
                r = float((nu[ti] > 0).mean())
                print(f"    Q-peak_pers {tag:>4}: n={nn:<5} next-up {r:.1%}  lift {r/base:.2f}x")
        # joint: P-pers AND Q-pers both high (the 2D-state "mountain")
        joint = qm & (win_pers[:n-1] > np.nanpercentile(np.where(qm, win_pers[:n-1], np.nan), 66.7)) \
                 & (qp > np.nanpercentile(qp, 66.7))
        nn = int(joint.sum())
        if nn >= 30:
            r = float((nu[joint] > 0).mean())
            print(f"    JOINT P+Q high-pers: n={nn:<5} next-up {r:.1%}  lift {r/base:.2f}x")

        # C: writhe
        print("  -- KNOT C: trailing-24 5m-loop projected writhe --")
        wr = np.where(valid, writhe[:n-1], np.nan)
        awr = np.abs(wr)
        t = tertiles(awr, valid)
        if t:
            for ti, tag in zip(t, ["low", "mid", "high"]):
                nn = int(ti.sum())
                if nn < 30: continue
                r = float((nu[ti] > 0).mean())
                print(f"    |writhe| {tag:>4}: n={nn:<5} next-up {r:.1%}  lift {r/base:.2f}x")

if __name__ == "__main__":
    main()
