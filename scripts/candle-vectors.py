#!/usr/bin/env python3
"""candle-vectors.py — the candle-as-vector decomposition.

User's idea: each 1m candle is a vector; the 5m candle is the sum of 5
vectors. If we know the components, we know where the 5m candle started,
its range envelope, and where it ended.

Sections:
1. VERIFY THE IDENTITIES: d5m == sum(d1m) exact; range5m <= sum(range1m);
   alignment by timestamp (robust to gaps).
2. THE LOSS: how much of the 1m path is determined by the 5m candle?
   (4 numbers vs 20 — quantify the reconstruction gap).
3. PATH FEATURES from the decomposition (per 5m candle):
   path_ratio (sum range1m / range5m = retracement/choppiness),
   high_pos / low_pos (where the extremes occurred within the candle),
   close_pos (CLV), last_dir (boundary momentum), dir_changes.
4. PREDICTIVE TESTS: does each feature predict the NEXT candle's
   direction / range? (honest: base rate ~50%, n, lift)
5. POSITION WEIGHTS: which 1m position (1st..5th) best predicts the
   NEXT 5m displacement? (where does the information live)
6. Repeat 5m->15m and 15m->1h (timestamp-aligned, 90d overlap).

Data: clean CRV files only (1m/5m/15m = 90d re-pulls, 1h = 400d-ts).
"""
import gzip, csv, numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
FILES = {
    "1m":  f"{DATA}/klines-1m-90d.csv.gz",
    "5m":  f"{DATA}/klines-5m-90d.csv.gz",
    "15m": f"{DATA}/klines-15m-90d.csv.gz",
    "1h":  f"{DATA}/klines-1h-400d-ts.csv.gz",
}
STEP = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600}

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        o, h, l, c, ts = [], [], [], [], []
        for r in rdr:
            o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4]))
            ts.append(int(r[0]))
    return np.array(o), np.array(h), np.array(l), np.array(c), np.array(ts)

def decompose(lo, hi):
    """For each hi-scale bar, collect its lo-scale components (timestamp-aligned)."""
    o_lo, h_lo, l_lo, c_lo, ts_lo = load(FILES[lo])
    o_hi, h_hi, l_hi, c_hi, ts_hi = load(FILES[hi])
    span = STEP[hi] * 1000
    expect = span // (STEP[lo] * 1000)  # full component count
    comps = []  # per hi bar: (o_hi, c_hi, h_hi, l_hi, [lo displacements], [lo ranges], [lo highs], [lo lows])
    for i in range(len(ts_hi)):
        j0 = np.searchsorted(ts_lo, ts_hi[i], side="left")
        j1 = np.searchsorted(ts_lo, ts_hi[i] + span, side="left")
        n = j1 - j0
        if n != expect:
            continue  # gap or partial coverage (e.g. 15m file is 90d, 1h file is 400d) — skip
        d = c_lo[j0:j1] - o_lo[j0:j1]
        r = h_lo[j0:j1] - l_lo[j0:j1]
        comps.append((o_hi[i], c_hi[i], h_hi[i], l_hi[i], d, r, h_lo[j0:j1], l_lo[j0:j1], ts_hi[i]))
    return comps

def analyze(lo, hi):
    comps = decompose(lo, hi)
    print("=" * 78)
    print(f"DECOMPOSITION {lo} -> {hi}  ({len(comps)} {hi} bars)")
    print("=" * 78)

    # ---- 1. identities
    max_err = 0.0
    env_ok = 0
    path_ratios = []
    for o, c, h, l, d, r, hh, ll, ts in comps:
        err = abs(d.sum() - (c - o))
        max_err = max(max_err, err)
        if (h - l) <= r.sum() + 1e-12:
            env_ok += 1
        if (h - l) > 0:
            path_ratios.append(r.sum() / (h - l))
    path_ratios = np.array(path_ratios)
    print(f"\n1. IDENTITIES:")
    print(f"   displacement: max |sum(d1m) - d{hi}| = {max_err:.2e}  (exact = 0)")
    print(f"   envelope: range{hi} <= sum(range{lo}) in {env_ok}/{len(comps)} bars ({100*env_ok/len(comps):.1f}%)")
    print(f"   path_ratio (sum range{lo} / range{hi}): median {np.median(path_ratios):.2f}x, "
          f"p25 {np.percentile(path_ratios,25):.2f}x, p75 {np.percentile(path_ratios,75):.2f}x")
    print(f"   -> the {hi} candle is a {4}-number projection of {len(comps[0][4])*4}-number paths: "
          f"{100*(1-4/(len(comps[0][4])*4)):.0f}% of the path info is NOT recoverable")

    # ---- 2. features + next-candle targets
    n = len(comps)
    feats = {"path_ratio": np.zeros(n), "high_pos": np.zeros(n), "low_pos": np.zeros(n),
             "close_pos": np.zeros(n), "last_dir": np.zeros(n), "dir_changes": np.zeros(n),
             "first_dir": np.zeros(n)}
    next_dir = np.zeros(n)   # +1 up, -1 down
    next_range = np.zeros(n)
    next_disp = np.zeros(n)
    pos_d = np.zeros((n, len(comps[0][4])))  # per-position displacements
    for i, (o, c, h, l, d, r, hh, ll, ts) in enumerate(comps):
        rng = h - l
        feats["path_ratio"][i] = r.sum() / rng if rng > 0 else 0
        feats["high_pos"][i] = np.argmax(hh) / (len(d) - 1)
        feats["low_pos"][i] = np.argmin(ll) / (len(d) - 1)
        feats["close_pos"][i] = (c - l) / rng if rng > 0 else 0.5
        feats["last_dir"][i] = np.sign(d[-1]) if d[-1] != 0 else 0
        feats["first_dir"][i] = np.sign(d[0]) if d[0] != 0 else 0
        flips = 0
        for k in range(1, len(d)):
            if np.sign(d[k]) != np.sign(d[k-1]) and d[k] != 0 and d[k-1] != 0:
                flips += 1
        feats["dir_changes"][i] = flips
        pos_d[i, :len(d)] = d
        if i + 1 < n:
            o2, c2, h2, l2, d2, r2, _, _, _ = comps[i+1]
            next_dir[i] = np.sign(c2 - o2) if c2 != o2 else 0
            next_range[i] = h2 - l2
            next_disp[i] = abs(c2 - o2)
    # drop last bar (no next)
    for k in feats:
        feats[k] = feats[k][:-1]
    next_dir = next_dir[:-1]; next_range = next_range[:-1]; next_disp = next_disp[:-1]
    pos_d = pos_d[:-1]
    n = len(next_dir)

    base_up = float((next_dir > 0).mean())
    med_range = np.median(next_range)
    print(f"\n2. BASE RATES (next {hi} candle): up-rate {base_up:.1%}  median range {med_range:.5f}")

    # ---- 3. directional feature tests
    print(f"\n3. DIRECTIONAL FEATURES -> next {hi} direction (up-rate, lift vs base {base_up:.1%}):")
    for fname in ["last_dir", "first_dir"]:
        up = feats[fname] > 0
        dn = feats[fname] < 0
        if up.sum() >= 100 and dn.sum() >= 100:
            up_rate = (next_dir[up] > 0).mean()
            dn_rate = (next_dir[dn] > 0).mean()
            print(f"   {fname:>10} +: {up_rate:.1%} (n={up.sum():>5}, lift {up_rate/base_up:.2f}x)   "
                  f"-: {dn_rate:.1%} (n={dn.sum():>5}, lift {dn_rate/base_up:.2f}x)")

    # ---- 4. continuous feature tests (terciles)
    print(f"\n4. CONTINUOUS FEATURES -> next {hi} (terciles: up-rate / median next range):")
    for fname in ["path_ratio", "close_pos", "high_pos", "low_pos", "dir_changes"]:
        f = feats[fname]
        q1, q2 = np.percentile(f, [33.3, 66.7])
        t1 = f <= q1; t2 = (f > q1) & (f <= q2); t3 = f > q2
        row = []
        for t in [t1, t2, t3]:
            if t.sum() >= 50:
                row.append(f"{ (next_dir[t]>0).mean():.1%}/{np.median(next_range[t]):.5f} (n={t.sum()})")
            else:
                row.append("n<50")
        print(f"   {fname:>12}: lo {row[0]}  mid {row[1]}  hi {row[2]}")

    # ---- 5. position weights: which lo position predicts next hi displacement?
    print(f"\n5. POSITION WEIGHTS: corr(lo displacement at position k, NEXT {hi} displacement):")
    for k in range(pos_d.shape[1]):
        c_ = np.corrcoef(pos_d[:, k], next_disp)[0, 1]
        print(f"   position {k+1}: r={c_:+.3f}")

    # ---- 6. boundary momentum: last lo move vs next hi move
    last = pos_d[:, -1]
    up = last > 0; dn = last < 0
    if up.sum() >= 100 and dn.sum() >= 100:
        up_rate = (next_dir[up] > 0).mean()
        dn_rate = (next_dir[dn] > 0).mean()
        print(f"\n6. BOUNDARY MOMENTUM (last {lo} displacement):")
        print(f"   last {lo} up  -> next {hi} up {up_rate:.1%} (n={up.sum()}, lift {up_rate/base_up:.2f}x)")
        print(f"   last {lo} down-> next {hi} up {dn_rate:.1%} (n={dn.sum()}, lift {dn_rate/base_up:.2f}x)")

    # ---- 7. UNIT-VECTOR PATTERNS (user's idea: unknowns as unit vectors)
    # each lo component -> sign (+1/-1/0). The path is a unit-vector sequence.
    # Test: does a specific direction-pattern predict the next hi candle?
    print(f"\n7. UNIT-VECTOR PATH PATTERNS (signs of the {len(comps[0][4])} {lo} components):")
    signs = np.sign(pos_d)
    n_comp = signs.shape[1]
    # pattern strings
    pats = []
    for i in range(n):
        pats.append("".join("+" if signs[i, k] > 0 else ("-" if signs[i, k] < 0 else "0") for k in range(n_comp)))
    pats = np.array(pats)
    uniq, counts = np.unique(pats, return_counts=True)
    order = np.argsort(-counts)
    print(f"   top patterns by frequency (up-rate of NEXT {hi} candle, base {base_up:.1%}):")
    for j in order[:8]:
        p = uniq[j]
        m = pats == p
        if m.sum() < 50:
            continue
        r = (next_dir[m] > 0).mean()
        print(f"   {p}: n={m.sum():>5}  next-up {r:.1%}  lift {r/base_up:.2f}x")
    # aggregate: all-same vs mixed
    all_up = np.all(signs > 0, axis=1)
    all_dn = np.all(signs < 0, axis=1)
    mixed = ~(all_up | all_dn)
    for name, m in [("ALL-UP", all_up), ("ALL-DOWN", all_dn), ("MIXED", mixed)]:
        if m.sum() >= 50:
            r = (next_dir[m] > 0).mean()
            print(f"   {name:>8}: n={m.sum():>5}  next-up {r:.1%}  lift {r/base_up:.2f}x")
    # V-shape (down then up) vs inverted-V (up then down)
    half = n_comp // 2
    vshape = np.all(signs[:, :half] < 0, axis=1) & np.all(signs[:, half:] > 0, axis=1)
    inv_v = np.all(signs[:, :half] > 0, axis=1) & np.all(signs[:, half:] < 0, axis=1)
    for name, m in [("V-SHAPE", vshape), ("INV-V", inv_v)]:
        if m.sum() >= 30:
            r = (next_dir[m] > 0).mean()
            print(f"   {name:>8}: n={m.sum():>5}  next-up {r:.1%}  lift {r/base_up:.2f}x")
    return {"lo": lo, "hi": hi, "n": n, "base_up": base_up, "max_err": max_err,
            "path_ratio_med": float(np.median(path_ratios))}

print("candle-vectors.py — the candle-as-vector decomposition")
results = []
results.append(analyze("1m", "5m"))
results.append(analyze("5m", "15m"))
results.append(analyze("15m", "1h"))
print("\nDONE")
