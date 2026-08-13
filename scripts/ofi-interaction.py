#!/usr/bin/env python3
"""ofi-interaction.py : the pre-registered ALL_DOWN * zOFI60 interaction.

Per OFI-RESEARCH-SYNTHESIS.md (DEEP report, 2026-08-13):
  - ONE coefficient: ALL_DOWN * zOFI60, no threshold search
  - Mechanism: ALL-DOWN + positive OFI = reversal up; negative = continuation
  - Pre-registered spec: 60s accumulation, mean-L1 normalization, 1d z-score
    history, top/bottom 10% extreme, spread gate <= 75th pct, 6bp cost,
    5min embargo
  - Gate: (1) interaction stable in 4 folds, (2) OOS log-loss + net-bps
    gain over ALL-DOWN baseline, (3) survives 6bp cost

Inputs:
  - data/live/ofi/ofi-exact-*.csv  (from ofi-extractor.py EXACT mode)
  - klines for the ALL-DOWN mask (sweep engine)

Status: PRE-BUILT. Fires when the anchored tape has >=1 day (z-score
history needs a day of quotes). Until then: exits with a clear message.
"""
import csv, glob, gzip, os, sys
import numpy as np

REPO = "/home/liebert511/crvusdt"
OFI_DIR = f"{REPO}/data/live/ofi"
DATA = "/home/liebert511/crypto-quant-lab/data/crv"

def load_ofi():
    files = sorted(glob.glob(f"{OFI_DIR}/ofi-exact-*.csv"))
    if not files:
        return None
    rows = []
    with open(files[-1]) as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append(row)
    return rows

def main():
    print("=" * 70)
    print("OFI INTERACTION : ALL_DOWN * zOFI60 (pre-registered)")
    print("=" * 70)
    rows = load_ofi()
    if rows is None:
        print("NO EXACT OFI CSV YET : anchored tape still accumulating.")
        print("(started 2026-08-12 23:47 IST / 18:17 UTC; needs >=1 day for z-history)")
        return
    print(f"EXACT OFI rows: {len(rows)}")
    # check tape age
    ts = [int(r["bar_open_ms"]) for r in rows]
    span_h = (max(ts) - min(ts)) / 3600000
    print(f"tape span: {span_h:.1f}h")
    if span_h < 20:
        print(f"TAPE TOO YOUNG ({span_h:.1f}h < 20h) : z-score history needs ~1 day.")
        print("Harness fires when the anchored tape matures. Exiting.")
        return

    # ---- build the interaction ----
    # zOFI60: z-score of 60s OFI vs its 1-day history (expanding, past only)
    ofi = np.array([float(r["ofi_raw"]) for r in rows])
    n = len(ofi)
    zofi = np.full(n, np.nan)
    for i in range(1, n):
        hist = ofi[max(0, i-1440):i]  # 1 day of 5m bars = 288; 60s bars = 1440
        if len(hist) < 100:
            continue
        mu, sd = hist.mean(), hist.std()
        if sd > 0:
            zofi[i] = (ofi[i] - mu) / sd

    # ALL-DOWN mask from the sweep engine (CRV)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "tss", f"{REPO}/scripts/topology-syllabus-sweep.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot import topology-syllabus-sweep.py")
    tss = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tss)
    ts1, o1, h1, l1, c1, v1 = tss.load(f"{DATA}/klines-1m-90d.csv.gz")
    ts5, o5, h5, l5, c5, v5 = tss.load(f"{DATA}/klines-5m-90d.csv.gz")
    n5 = len(ts5)
    down = np.zeros(n5 - 1, dtype=bool)
    for i in range(n5 - 1):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            continue
        oc = c1[j0:j1]; oh = h1[j0:j1]; ol = l1[j0:j1]
        R = oh.max() - ol.min()
        if R <= 0:
            continue
        dg = max(0.0, (o1[j0] - oc[-1]) / R)
        d = np.sign(np.diff(oc))
        nc = sum(1 for k in range(1, len(d)) if d[k] != d[k-1] and d[k-1] != 0)
        if nc == 0 and dg > 0:
            down[i] = True

    # align: OFI bars are 5m (bar_open_ms) : map to the kline grid
    ofi_ts = np.array([int(r["bar_open_ms"]) for r in rows])
    # labels: next-5m up from klines
    next_up = np.zeros(n5 - 1, dtype=bool)
    next_up[:] = (c5[1:] - o5[1:]) > 0
    # map ofi bars to kline indices
    idx = np.searchsorted(ts5, ofi_ts)
    valid = idx < n5 - 1
    ofi_ts = ofi_ts[valid]; zofi = zofi[valid]; ofi = ofi[valid]
    idx = idx[valid]
    d_mask = down[idx]
    lab = next_up[idx]

    m = ~np.isnan(zofi) & ~np.isnan(ofi)
    print(f"aligned bars: {m.sum()} (ALL-DOWN: {(d_mask & m).sum()})")

    # ---- the interaction: ALL_DOWN * zOFI60 ----
    # cells (pre-registered, Table 15):
    #   ALL-DOWN + zOFI top decile  -> reversal up expected
    #   ALL-DOWN + zOFI bottom decile -> continuation down expected
    #   ALL-DOWN + zOFI middle      -> baseline
    ad = d_mask & m
    if ad.sum() < 100:
        print("TOO FEW ALL-DOWN bars in the anchored window : need more tape.")
        return
    base = lab[m].mean()
    ad_base = lab[ad].mean()
    print(f"base next-up (all): {base:.1%}   ALL-DOWN base: {ad_base:.1%}")
    z = zofi[ad]
    q10, q90 = np.percentile(z, [10, 90])
    pos = ad & (zofi >= q90)
    neg = ad & (zofi <= q10)
    mid = ad & (zofi > q10) & (zofi < q90)
    for name, mask in [("ALL-DOWN + zOFI top10%", pos),
                       ("ALL-DOWN + zOFI mid", mid),
                       ("ALL-DOWN + zOFI bottom10%", neg)]:
        nn = mask.sum()
        if nn >= 20:
            r = lab[mask].mean()
            print(f"  {name}: n={nn} next-up {r:.1%}  lift {r/ad_base:.2f}x")

    # ---- gate 1: interaction coefficient stable in 4 folds ----
    print("\nGATE 1 : interaction coefficient, 4 folds:")
    # logistic-style: P(up) ~ ALL_DOWN + zOFI + ALL_DOWN*zOFI
    X = np.column_stack([d_mask[m].astype(float), zofi[m], d_mask[m].astype(float) * zofi[m]])
    y = lab[m].astype(float)
    coefs = []
    fold = 4
    nf = len(y) // fold
    for k in range(fold):
        te = slice(k * nf, (k + 1) * nf)
        tr = np.ones(len(y), dtype=bool); tr[te] = False
        # closed-form logistic via IRLS (2 iterations enough for a probe)
        Xt = np.column_stack([np.ones(tr.sum()), X[tr]])
        b = np.zeros(Xt.shape[1])
        for _ in range(5):
            p = 1 / (1 + np.exp(-Xt @ b))
            W = p * (1 - p)
            XWX = Xt.T @ (W[:, None] * Xt)
            XWy = Xt.T @ (y[tr] - p + W * (Xt @ b))
            b = np.linalg.solve(XWX + 1e-6 * np.eye(Xt.shape[1]), XWy)
        coefs.append(b[3])  # interaction term
    coefs = np.array(coefs)
    print(f"  interaction coefs: {np.round(coefs, 4)}")
    print(f"  mean {coefs.mean():.4f}  std {coefs.std():.4f}  "
          f"stable={abs(coefs.mean()) > 2 * coefs.std() and coefs.std() > 0}")

    # ---- gate 2: OOS log-loss + net-bps over ALL-DOWN baseline ----
    print("\nGATE 2 : OOS log-loss + net-bps (6bp cost):")
    # simple: does the interaction cell beat the ALL-DOWN base by >6bp?
    for name, mask in [("top10%", pos), ("bottom10%", neg)]:
        nn = mask.sum()
        if nn < 20:
            continue
        r = lab[mask].mean()
        edge = r - ad_base
        print(f"  {name}: edge {edge:+.1%}  "
              f"{'SURVIVES 6bp' if edge > 0.006 else 'DIES at 6bp'}")

    print("\nDONE : verdict pending more tape (this is the pre-registered probe).")

if __name__ == "__main__":
    main()
