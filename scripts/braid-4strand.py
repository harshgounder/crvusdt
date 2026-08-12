#!/usr/bin/env python3
"""braid-4strand.py — Phase 5: 4-strand braid from synchronized coins.

TOPOLOGY-NEXT-PLAN Phase 5 (measure-it-anyway, 10% confidence):
4 synchronized coins (CRV/BICO/HOME/BEAT) 5m closes = 4 strands.
A braid word in B4: strands cross when the rank order of the 4 closes
changes between consecutive bars. Each adjacent transposition = a
generator (s1,s2,s3 or their inverses, by direction of the swap).

Features per bar (trailing 25x5m window, same convention as the lab):
  cross_rate  — crossings / (bars-1): how often the rank order churns
  gen_imb     — (signed generator sum) / crossings: direction imbalance
  red_len     — word length after light reduction (adjacent s_i s_i^-1
                cancellation only; full B4 rewriting is out of scope,
                labeled LIGHT)

Gate (per plan): tertile lifts on ALL-DOWN bars, monotone >=3/4 coins,
in-sample only. Honest: this is a measure-it-anyway — flat is a result.

Usage: python3 scripts/braid-4strand.py
"""
import gzip, csv
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
COINS = ["CRVUSDT", "BICOUSDT", "HOMEUSDT", "BEATUSDT"]

def load(coin):
    suffix = "" if coin == "CRVUSDT" else f"-{coin}"
    with gzip.open(f"{DATA}/klines-5m-90d{suffix}.csv.gz", "rt") as f:
        r = csv.reader(f)
        rows = [row for row in r if row and row[0] != "openTime"]
    ts = np.array([int(x[0]) for x in rows])
    c = np.array([float(x[4]) for x in rows])
    o = np.array([float(x[1]) for x in rows])
    return ts, o, c

def braid_word(closes):
    """Rank-order crossings between consecutive bars. Returns list of
    signed generators: +k = strands k,k+1 swap so that k rises above k+1;
    -k = the reverse. Sign convention is arbitrary; only imbalance matters."""
    ranks = np.argsort(np.argsort(closes, axis=0), axis=0)  # per-bar ranks
    word = []
    for i in range(1, closes.shape[1]):
        r0 = ranks[:, i-1]
        r1 = ranks[:, i]
        # count adjacent transpositions to go from r0 to r1 (bubble sort)
        # strand order by rank: pos->strand
        order0 = np.argsort(r0)
        order1 = np.argsort(r1)
        # compute minimal adjacent swaps (inversion distance on the
        # permutation mapping order0 -> order1)
        pos1 = {strand: i for i, strand in enumerate(order1)}
        pi = np.array([pos1[s] for s in range(4)])
        # bubble sort pi to identity, recording swaps
        pi = pi.copy()
        for a in range(4):
            for b in range(3 - a):
                if pi[b] > pi[b+1]:
                    word.append(b + 1 if closes[b, i] > closes[b+1, i] else -(b+1))
                    pi[b], pi[b+1] = pi[b+1], pi[b]
    return word

def light_reduce(word):
    """Cancel adjacent s_i s_i^-1 pairs (LIGHT reduction only)."""
    w = word[:]
    changed = True
    while changed:
        changed = False
        nw = []
        i = 0
        while i < len(w):
            if i+1 < len(w) and w[i] == -w[i+1]:
                i += 2
                changed = True
            else:
                nw.append(w[i])
                i += 1
        w = nw
    return w

def main():
    print("=" * 70)
    print("PHASE 5 — 4-STRAND BRAID (measure-it-anyway, 10% confidence)")
    print("=" * 70)
    # load synchronized 5m closes — align by TIMESTAMP intersection,
    # not index (files differ by 1 bar at the tail; index alignment
    # would silently misalign the last bar)
    closes = {}
    tsets = []
    for coin in COINS:
        t, o, c = load(coin)
        closes[coin] = (t, c)
        tsets.append(set(t.tolist()))
    common = sorted(set.intersection(*tsets))
    ts = np.array(common)
    n = len(ts)
    print(f"  {n} synchronized 5m bars (timestamp-intersected), {len(COINS)} strands")
    # map each coin's closes onto common ts
    close_m = {}
    for coin in COINS:
        t, c = closes[coin]
        idx = np.searchsorted(t, ts)
        close_m[coin] = c[idx]

    # label: next-bar up for CRV (the lab's convention)
    next_up = (close_m[COINS[0]][1:] - close_m[COINS[0]][:-1]) > 0

    # per-bar features from trailing 25-bar window of the 4-strand braid
    W = 25
    feats = {k: np.full(n - 1, np.nan) for k in ["cross_rate", "gen_imb", "red_len"]}
    for i in range(W, n - 1):
        win = np.stack([close_m[c][i-W+1:i+1] for c in COINS])  # 4 x W
        word = braid_word(win)
        if len(word) < 2:
            continue
        feats["cross_rate"][i] = len(word) / (W - 1)
        feats["gen_imb"][i] = np.mean(np.sign(word))
        rw = light_reduce(word)
        feats["red_len"][i] = len(rw) / max(1, len(word))

    # ALL-DOWN mask: need the lab's down_grad/n_crit — reuse sweep engine
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "tss", "/home/liebert511/crvusdt/scripts/topology-syllabus-sweep.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot import topology-syllabus-sweep.py")
    tss = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tss)

    print("\n  TERTILE LIFTS ON ALL-DOWN BARS (in-sample, 4 coins)")
    print("  " + "-" * 60)
    mono_count = {k: 0 for k in feats}
    for coin in COINS:
        # rebuild ALL-DOWN mask for this coin via sweep engine
        suffix = "" if coin == "CRVUSDT" else f"-{coin}"
        ts1, o1, h1, l1, c1, v1 = tss.load(f"{DATA}/klines-1m-90d{suffix}.csv.gz")
        ts5, o5, h5, l5, c5, v5 = tss.load(f"{DATA}/klines-5m-90d{suffix}.csv.gz")
        n5 = len(ts5)
        nu = np.zeros(n5 - 1, dtype=bool)
        nu[:] = (c5[1:] - o5[1:]) > 0
        down = np.zeros(n5 - 1, dtype=bool)
        ncrit = np.zeros(n5 - 1)
        dgrad = np.zeros(n5 - 1)
        for i in range(n5 - 1):
            j0 = np.searchsorted(ts1, ts5[i], side="left")
            j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
            if j1 - j0 != 5:
                continue
            oc = c1[j0:j1]
            oh = h1[j0:j1]
            ol = l1[j0:j1]
            R = oh.max() - ol.min()
            if R <= 0:
                continue
            dgrad[i] = max(0.0, (o1[j0] - oc[-1]) / R)
            d = np.sign(np.diff(oc))
            ncrit[i] = sum(1 for k in range(1, len(d)) if d[k] != d[k-1] and d[k-1] != 0)
            if ncrit[i] == 0 and dgrad[i] > 0:
                down[i] = True
        # map this coin's mask onto the COMMON timeline via timestamp dict
        down_by_ts = {int(ts5[i]): down[i] for i in range(len(down))}
        nu_by_ts = {int(ts5[i]): bool(nu[i]) for i in range(len(nu))}
        down = np.array([down_by_ts.get(int(t), False) for t in ts[:-1]])
        nu = np.array([nu_by_ts.get(int(t), False) for t in ts[:-1]])
        for k in feats:
            x = feats[k]
            m = down & ~np.isnan(x)
            if m.sum() < 90:
                continue
            base = float(nu[m].mean())
            # rank-based tertile split: equal groups by rank — percentile
            # splits degenerate on heavily-tied discrete features (q1==q2
            # empties the middle tertile)
            order = np.argsort(x[m], kind="stable")
            idx_m = np.where(m)[0][order]
            n3 = len(idx_m)
            cut1, cut2 = n3 // 3, 2 * n3 // 3
            t = (
                np.zeros_like(m, dtype=bool),
                np.zeros_like(m, dtype=bool),
                np.zeros_like(m, dtype=bool),
            )
            t[0][idx_m[:cut1]] = True
            t[1][idx_m[cut1:cut2]] = True
            t[2][idx_m[cut2:]] = True
            rows = []
            ok = True
            for ti in t:
                nn = int(ti.sum())
                if nn < 30:
                    ok = False
                    break
                rows.append(float(nu[ti].mean()))
            if not ok:
                continue
            lifts = [r / base for r in rows]
            mono = lifts[0] < lifts[1] < lifts[2] or lifts[0] > lifts[1] > lifts[2]
            if mono:
                mono_count[k] += 1
            print(f"    {coin}: {k:>10}  " + "  ".join(f"{r:.1%}" for r in rows)
                  + f"  (base {base:.1%}, lifts {'MONO' if mono else 'flat'})")

    print("\n  VERDICT (monotone >=3/4 = keep, else kill):")
    for k in feats:
        tag = "KEEP" if mono_count[k] >= 3 else "KILL"
        # honest degeneracy checks (recheck 2026-08-13):
        # red_len is CONSTANT (light-reduce never reduces: 0/2000 words) —
        # a constant feature cannot have real tertile lifts; the rank-split
        # artifact is NOT a signal.
        # gen_imb is a monotone transform of cross_rate (corr 0.9995, all
        # words all-same-sign) — same measurement, not independent.
        if k == "red_len":
            tag = "KILL (constant feature — lift is rank-split artifact)"
        elif k == "gen_imb":
            tag = "KILL (duplicate of cross_rate, corr 0.9995)"
        print(f"    {k:>10}: monotone {mono_count[k]}/4 -> {tag}")

if __name__ == "__main__":
    main()
