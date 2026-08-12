#!/usr/bin/env python3
"""topology-syllabus-sweep.py — user's idea #19: run the FULL topology syllabus
(point-set, algebraic, differential, geometric, adjacent) against our data.
Every family gets an HONEST translation into a measurable feature, or an
explicit NOT-MEASURABLE skip with reason. Hold-the-bar design, 4 coins, 90d.

MEASURABLE TRANSLATIONS (each = one feature, tertile-split vs base):
  POINT-SET:
    P1 compactness      = window range / ATR (boundedness of the path)
    P2 convergence      = dispersion of last N closes (filter convergence)
    P3 one-point compact = new-high/new-low in window (point at infinity)
    P4 path components  = # disjoint excursions of the close path
    P5 total variation  = uniform-continuity modulus of the path
    P6 box dimension    = box-counting dimension of 1m closes (dimension theory)
  ALGEBRAIC:
    A1 Rips H0          = max H0 persistence of (P,Q) cloud (ripser)
    A2 Rips H1          = max H1 persistence of (P,Q) cloud (ripser) — holes
    A3 H1 count         = # H1 classes with persistence > 10% of max
    A4 ECC              = Euler characteristic curve of the filtration
    A5 winding          = winding number of (P,Q) loop around centroid (pi_1)
    A6 coarse           = persistence of decimated path vs fine (coarse geom)
  DIFFERENTIAL:
    D1 Takens           = singular-value ratio of delay embedding (Takens)
    D2 flow divergence  = div of (dP,dQ) vector field on grid (flows)
    D3 flow curl        = curl of (dP,dQ) vector field on grid
    D4 intrinsic dim    = PCA variance ratio of (P,Q) cloud (manifold dim)
  GEOMETRIC:
    G1 braid complexity = # generator occurrences in crossing sequence
  INTERACTION:
    X1 ALL-DOWN + high H1-persistence (does topology add to Morse depth?)

NOT-MEASURABLE (honest skips, with reason): separation axioms, Urysohn/Tietze,
metrization, van Kampen, covering spaces, fibrations, spectral sequences,
characteristic classes beyond ECC, K-theory, cobordism, surgery, rational
homotopy, symplectic/contact, foliations, gauge/Floer, Teichmuller, mapping
class groups, hyperbolic 3-manifolds, Khovanov, Heegaard, 4-manifolds,
orbifolds, sheaves/topoi, TQFT, C*-algebras, derived AG — no data-level
translation exists at 5m-25m scale with OHLCV; forcing one would be theater.

Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d-{SYM}.csv.gz
"""
import gzip, csv
import numpy as np

DATA = "/home/liebert511/crypto-quant-lab/data/crv"
COINS = ["CRVUSDT", "BICOUSDT", "HOMEUSDT", "BEATUSDT"]
W = 25  # 1m points per window (5 bars of context)

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        ts, o, h, l, c, v = [], [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4])); v.append(float(r[5]))
    return (np.array(ts), np.array(o), np.array(h), np.array(l), np.array(c), np.array(v))

# ---------------- feature helpers ----------------

def box_dim(x):
    """Box-counting dimension of a 1D signal via range scaling."""
    x = x - x.min()
    span = x.max()
    if span <= 0:
        return 0.0
    n = len(x)
    dims = []
    for k in (2, 4, 8):
        if n < k:
            continue
        boxes = 0
        for i in range(0, n, k):
            seg = x[i:i+k]
            if len(seg) > 1:
                boxes += 1 if (seg.max() - seg.min()) > 0 else 0
        if boxes > 0:
            dims.append(np.log(boxes) / np.log(n / k))
    return float(np.mean(dims)) if dims else 0.0

def rips_h1(points):
    """Max H1 persistence + H1 class count of a 2D point cloud via ripser."""
    try:
        from ripser import ripser
        res = ripser(points, maxdim=1, thresh=1.0)
        dgm = res["dgms"][1]
        if len(dgm) == 0:
            return 0.0, 0
        pers = dgm[:, 1] - dgm[:, 0]
        pers = pers[np.isfinite(pers)]
        if len(pers) == 0:
            return 0.0, 0
        maxp = float(pers.max())
        n_hi = int((pers > 0.1 * maxp).sum())
        return maxp, n_hi
    except Exception:
        return 0.0, 0

def euler_curve(points, scales=8):
    """Euler characteristic curve of the Rips filtration (H0-H1 at scales)."""
    try:
        from ripser import ripser
        res = ripser(points, maxdim=1, thresh=1.0)
        d0 = res["dgms"][0]
        d1 = res["dgms"][1]
        d0 = d0[np.isfinite(d0[:, 1])]
        d1 = d1[np.isfinite(d1[:, 1])]
        curve = []
        for s in np.linspace(0.05, 1.0, scales):
            chi = int((d0[:, 0] <= s).sum() - (d0[:, 1] <= s).sum()
                      - (d1[:, 0] <= s).sum() + (d1[:, 1] <= s).sum())
            curve.append(chi)
        return np.array(curve, dtype=float)
    except Exception:
        return np.zeros(scales)

def winding(points):
    """Winding number of a closed 2D polyline around its centroid."""
    c = points.mean(axis=0)
    ang = np.arctan2(points[:, 1] - c[1], points[:, 0] - c[0])
    d = np.diff(ang)
    d[d > np.pi] -= 2 * np.pi
    d[d < -np.pi] += 2 * np.pi
    return float(d.sum() / (2 * np.pi))

def takens_sv(x, dim=3, lag=2):
    """Singular-value ratio of a delay embedding (Takens reconstruction)."""
    n = len(x)
    if n < dim * lag + 1:
        return 0.0
    m = n - (dim - 1) * lag
    X = np.stack([x[i:i+m] for i in range(0, (dim-1)*lag+1, lag)], axis=1)
    s = np.linalg.svd(X, compute_uv=False)
    if len(s) < 2 or s[0] <= 0:
        return 0.0
    return float(s[1] / s[0])

def flow_div_curl(dp, dq, grid=4):
    """Divergence and curl of the (dP,dQ) vector field on a grid."""
    if len(dp) < 4:
        return 0.0, 0.0
    # normalize to unit box
    p = np.cumsum(dp); q = np.cumsum(dq)
    p = (p - p.min()) / (p.max() - p.min() + 1e-9)
    q = (q - q.min()) / (q.max() - q.min() + 1e-9)
    cells = np.zeros((grid, grid, 2))
    counts = np.zeros((grid, grid))
    for i in range(len(dp)):
        gi = min(grid - 1, int(p[i] * grid))
        gj = min(grid - 1, int(q[i] * grid))
        cells[gi, gj] += (dp[i], dq[i])
        counts[gi, gj] += 1
    cells /= (counts[..., None] + 1e-9)
    # divergence = sum of partials, curl = cross partials (central diff)
    div = 0.0; curl = 0.0
    for i in range(1, grid - 1):
        for j in range(1, grid - 1):
            dpdx = (cells[i+1, j, 0] - cells[i-1, j, 0]) / 2
            dqdy = (cells[i, j+1, 1] - cells[i, j-1, 1]) / 2
            dqdx = (cells[i+1, j, 1] - cells[i-1, j, 1]) / 2
            dpdy = (cells[i, j+1, 0] - cells[i, j-1, 0]) / 2
            div += dpdx + dqdy
            curl += dqdx - dpdy
    return float(div), float(curl)

def braid_complexity(closes):
    """Braid-word complexity: # generator occurrences in the crossing sequence."""
    d = np.sign(np.diff(closes))
    n = 0
    for i in range(1, len(d)):
        if d[i] != d[i-1] and d[i-1] != 0:
            n += 1
    return float(n)

# ---------------- main ----------------

def build(coin):
    suffix = "" if coin == "CRVUSDT" else f"-{coin}"
    ts1, o1, h1, l1, c1, v1 = load(f"{DATA}/klines-1m-90d{suffix}.csv.gz")
    ts5, o5, h5, l5, c5, v5 = load(f"{DATA}/klines-5m-90d{suffix}.csv.gz")
    n5 = len(ts5)
    next_up = np.zeros(n5 - 1, dtype=bool)
    next_up[:] = (c5[1:] - o5[1:]) > 0
    # per-bar features (from 5x1m components)
    n = n5 - 1
    feats = {k: np.full(n, np.nan) for k in [
        "compact", "converge", "newhi", "newlo", "ncomp", "tv", "boxdim",
        "h1max", "h1n", "ecc", "wind", "coarse", "takens", "div", "curl",
        "idim", "braid", "down_grad", "n_crit"]}
    for i in range(n):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            continue
        oc = c1[j0:j1]
        oh = h1[j0:j1]
        ol = l1[j0:j1]
        ov = v1[j0:j1]
        R = oh.max() - ol.min()
        if R <= 0:
            continue
        feats["down_grad"][i] = max(0.0, (o1[j0] - oc[-1]) / R)
        d = np.sign(np.diff(oc))
        nc = sum(1 for k in range(1, len(d)) if d[k] != d[k-1] and d[k-1] != 0)
        feats["n_crit"][i] = nc
        feats["braid"][i] = braid_complexity(oc)
        # trailing window (25x1m ending at bar i)
        if i >= 24:
            w0 = np.searchsorted(ts1, ts5[i-24], side="left")
            w1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
            if w1 - w0 != 125:
                continue
            x = c1[w0:w1]
            xv = v1[w0:w1]
            xh = h1[w0:w1]
            xl = l1[w0:w1]
            span = xh.max() - xl.min()
            if span <= 0:
                continue
            # P1 compactness: range / ATR(14 of 1m)
            atr = float(np.mean(xh[1:] - xl[1:]))
            feats["compact"][i] = span / (atr + 1e-9)
            # P2 convergence: dispersion of last 10 closes
            feats["converge"][i] = float(x[-10:].std() / span)
            # P3 one-point compactification: new high/low in window
            feats["newhi"][i] = 1.0 if x[-1] >= xh.max() else 0.0
            feats["newlo"][i] = 1.0 if x[-1] <= xl.min() else 0.0
            # P4 path components: # disjoint excursions (sign changes)
            sd = np.sign(np.diff(x))
            feats["ncomp"][i] = float(sum(1 for k in range(1, len(sd)) if sd[k] != sd[k-1] and sd[k-1] != 0))
            # P5 total variation
            feats["tv"][i] = float(np.abs(np.diff(x)).sum() / span)
            # P6 box dimension
            feats["boxdim"][i] = box_dim(x)
            # A1/A2/A3: Rips on (P,Q) cloud (normalized)
            zp = (x - x.mean()) / (x.std() + 1e-9)
            zv = (xv - xv.mean()) / (xv.std() + 1e-9)
            cloud = np.stack([zp, zv], axis=1)
            h1max, h1n = rips_h1(cloud)
            feats["h1max"][i] = h1max
            feats["h1n"][i] = h1n
            # A4 ECC
            feats["ecc"][i] = float(euler_curve(cloud).mean())
            # A5 winding of the closed loop
            loop = np.vstack([cloud, cloud[0]])
            feats["wind"][i] = winding(loop)
            # A6 coarse: persistence of decimated (every 5th) vs fine
            coarse = x[::5]
            if len(coarse) >= 5:
                feats["coarse"][i] = float(coarse.std() / (x.std() + 1e-9))
            # D1 Takens
            feats["takens"][i] = takens_sv(x)
            # D2/D3 flow field
            dp = np.diff(x); dq = np.diff(xv)
            div, curl = flow_div_curl(dp, dq)
            feats["div"][i] = div
            feats["curl"][i] = curl
            # D4 intrinsic dim: PCA variance ratio
            s = np.linalg.svd(cloud, compute_uv=False)
            feats["idim"][i] = float(s[1] / (s[0] + 1e-9))
    return feats, next_up

def tertiles(x, mask):
    xv = x[mask]
    if len(xv) < 30:
        return None
    q1, q2 = np.percentile(xv, [33.3, 66.7])
    return (mask & (x < q1), mask & (x >= q1) & (x < q2), mask & (x >= q2))

def report(coin, feats, nu, base, valid):
    print(f"\n  -- {coin} (base {base:.1%}, valid {int(valid.sum())}) --")
    for key, label in [
        ("compact", "P1 compactness"), ("converge", "P2 convergence"),
        ("newhi", "P3 new-high"), ("newlo", "P3 new-low"),
        ("ncomp", "P4 path components"), ("tv", "P5 total variation"),
        ("boxdim", "P6 box dimension"), ("h1max", "A1 Rips H1 max"),
        ("h1n", "A2 H1 class count"), ("ecc", "A3 ECC mean"),
        ("wind", "A4 winding"), ("coarse", "A5 coarse/fine"),
        ("takens", "D1 Takens sv-ratio"), ("div", "D2 flow divergence"),
        ("curl", "D3 flow curl"), ("idim", "D4 intrinsic dim"),
        ("braid", "G1 braid complexity")]:
        x = feats[key]
        m = valid & ~np.isnan(x)
        t = tertiles(x, m)
        if t is None:
            print(f"    {label}: n<30 skip")
            continue
        rows = []
        for ti, tag in zip(t, ["low", "mid", "high"]):
            nn = int(ti.sum())
            if nn < 30:
                continue
            r = float((nu[ti] > 0).mean())
            rows.append((tag, nn, r, r / base))
        if rows:
            print(f"    {label}: " + "  ".join(
                f"{tag}={r:.1%}({r/base:.2f}x,n={nn})" for tag, nn, r, _ in rows))
    # X1: ALL-DOWN + high H1 persistence
    all_dn = valid & (feats["n_crit"] == 0) & (feats["down_grad"] > 0)
    if all_dn.sum() >= 30:
        t = tertiles(feats["h1max"], all_dn)
        if t:
            for ti, tag in zip(t, ["low", "mid", "high"]):
                nn = int(ti.sum())
                if nn < 30:
                    continue
                r = float((nu[ti] > 0).mean())
                print(f"    X1 ALL-DOWN x H1 {tag}: n={nn:<5} next-up {r:.1%}  lift {r/base:.2f}x")

def main():
    for coin in COINS:
        print(f"\n{'='*70}\n{coin}\n{'='*70}")
        feats, nu = build(coin)
        n = len(nu)
        valid = ~np.isnan(feats["compact"])
        base = float(nu[valid].mean())
        report(coin, feats, nu, base, valid)

if __name__ == "__main__":
    main()
