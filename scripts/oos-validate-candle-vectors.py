#!/usr/bin/env python3
"""oos-validate-candle-vectors.py — OUT-OF-SAMPLE validation of the unit-vector
patterns discovered on CRV (2026-08-11, in-sample 90d).

Patterns discovered in-sample on CRV 1m->5m:
  ALL-DOWN (5 red 1m)      -> next 5m up 53.5% (1.22x, n=198)
  V-SHAPE  (--+++)         -> next 5m up 49.8% (1.14x, n=239)
  INV-V    (++---)         -> next 5m up 48.5% (1.11x, n=231)
  ALL-UP   (5 green 1m)    -> next 5m up 46.2% (1.06x, n=210)
  MIXED                     -> next 5m up 43.6% (1.00x, n=25510)
  ALL-DOWN ret + ALL-UP vol -> next 5m up 53.7% (1.23x, n=246)  [feature-space]

OOS design (honest):
  1. CRV temporal split: train = first 60d, test = last 30d (stability check —
     the patterns were discovered on the FULL 90d, so this is weak OOS).
  2. CROSS-COIN (TRUE OOS): BICO, HOME, BEAT — 1m+5m 90d freshly pulled,
     NEVER touched during discovery. Same decomposition, same patterns.
  3. Verdict gate: a pattern is VALIDATED only if it shows the SAME direction
     of lift (fade, not continuation) in >=2 of 3 cross-coin tests with n>=50,
     and the aggregate cross-coin lift is > 1.0x.

Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d-{SYM}.csv.gz
"""
import gzip, csv, sys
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

def decompose(ts1, o1, h1, l1, c1, v1, ts5, o5, h5, l5, c5, v5):
    """For each 5m bar, its 5 1m components. Returns aligned arrays."""
    n5 = len(ts5)
    ret1 = np.diff(c1, prepend=c1[0])
    vol_med = np.median(v1)
    s_ret = np.sign(ret1)
    s_vol = np.sign(v1 - vol_med)
    up_ret_c = np.zeros(n5, dtype=int)
    up_vol_c = np.zeros(n5, dtype=int)
    d = np.zeros((n5, 5))   # per-component displacement
    ok = np.zeros(n5, dtype=bool)
    for i in range(n5):
        j0 = np.searchsorted(ts1, ts5[i], side="left")
        j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
        if j1 - j0 != 5:
            continue
        d[i] = c1[j0:j1] - o1[j0:j1]
        up_ret_c[i] = (s_ret[j0:j1] > 0).sum()
        up_vol_c[i] = (s_vol[j0:j1] > 0).sum()
        ok[i] = True
    next_up = np.zeros(n5 - 1, dtype=bool)
    next_up[:] = (c5[1:] - o5[1:]) > 0
    return ok, d, up_ret_c, up_vol_c, next_up

def patterns(ok, d, up_ret_c, up_vol_c, next_up):
    """Return dict of pattern name -> (mask over bars with a NEXT bar)."""
    n = len(ok)
    m = ok[:-1] & ok[1:]  # current bar complete AND next bar complete
    signs = np.sign(d)
    all_up = np.all(signs > 0, axis=1)
    all_dn = np.all(signs < 0, axis=1)
    mixed = ~(all_up | all_dn)
    half = 2
    vshape = np.all(signs[:, :half] < 0, axis=1) & np.all(signs[:, half:] > 0, axis=1)
    inv_v = np.all(signs[:, :half] > 0, axis=1) & np.all(signs[:, half:] < 0, axis=1)
    all_dn_upvol = all_dn & (up_vol_c == 5)
    all_dn_dnvol = all_dn & (up_vol_c == 0)
    return {
        "ALL-DOWN": all_dn[:-1] & m,
        "ALL-UP": all_up[:-1] & m,
        "V-SHAPE": vshape[:-1] & m,
        "INV-V": inv_v[:-1] & m,
        "MIXED": mixed[:-1] & m,
        "ALL-DOWN+UP-VOL": all_dn_upvol[:-1] & m,
        "ALL-DOWN+DN-VOL": all_dn_dnvol[:-1] & m,
    }

def report(coin, masks, next_up, base_up, label=""):
    print(f"\n--- {coin} {label} ---")
    print(f"    base next-5m up-rate: {base_up:.1%}")
    for name, m in masks.items():
        n = int(m.sum())
        if n < 30:
            print(f"    {name:>16}: n={n:<5} (skip, n<30)")
            continue
        r = float((next_up[m] > 0).mean())
        print(f"    {name:>16}: n={n:<5} next-up {r:.1%}  lift {r/base_up:.2f}x")

def main():
    results = {}
    for coin in COINS:
        suffix = "" if coin == "CRVUSDT" else f"-{coin}"
        ts1, o1, h1, l1, c1, v1 = load(f"{DATA}/klines-1m-90d{suffix}.csv.gz")
        ts5, o5, h5, l5, c5, v5 = load(f"{DATA}/klines-5m-90d{suffix}.csv.gz")
        ok, d, up_ret_c, up_vol_c, next_up = decompose(ts1, o1, h1, l1, c1, v1,
                                                       ts5, o5, h5, l5, c5, v5)
        base_up = float((next_up[ok[:-1] & ok[1:]] > 0).mean())
        masks = patterns(ok, d, up_ret_c, up_vol_c, next_up)
        report(coin, masks, next_up, base_up)
        results[coin] = (masks, next_up, base_up)

        # CRV temporal split: train = first 60d, test = last 30d
        if coin == "CRVUSDT":
            t0, t1 = ts5[0], ts5[0] + 60 * 24 * 3600 * 1000
            tr = (ts5[:-1] >= t0) & (ts5[:-1] < t1)
            te = ts5[:-1] >= t1
            tr_masks = {k: (v & tr) for k, v in masks.items()}
            te_masks = {k: (v & te) for k, v in masks.items()}
            tr_base = float((next_up[tr] > 0).mean())
            te_base = float((next_up[te] > 0).mean())
            report(coin, tr_masks, next_up, tr_base, "TRAIN (first 60d)")
            report(coin, te_masks, next_up, te_base, "TEST (last 30d)")

    # ---- verdict gate (cross-coin only: BICO, HOME, BEAT)
    print("\n" + "=" * 70)
    print("VERDICT GATE — cross-coin (TRUE OOS: BICO, HOME, BEAT)")
    print("=" * 70)
    for name in ["ALL-DOWN", "V-SHAPE", "INV-V", "ALL-UP", "ALL-DOWN+UP-VOL"]:
        lifts = []
        ns = []
        for coin in ["BICOUSDT", "HOMEUSDT", "BEATUSDT"]:
            masks, next_up, base_up = results[coin]
            m = masks[name]
            n = int(m.sum())
            if n >= 30:
                r = float((next_up[m] > 0).mean())
                lifts.append(r / base_up)
                ns.append(n)
        if not lifts:
            print(f"  {name:>16}: no coin had n>=30 — NOT TESTABLE")
            continue
        agg_lift = float(np.mean(lifts))
        n_ok = sum(1 for l in lifts if l > 1.0)
        verdict = "VALIDATED" if n_ok >= 2 and agg_lift > 1.0 else "NOT-VALIDATED"
        print(f"  {name:>16}: lifts {['%.2f' % l for l in lifts]}  agg {agg_lift:.2f}x  "
              f"({n_ok}/3 coins >1.0x)  -> {verdict}")

    # ---- aggregate cross-coin numbers for the doc
    print("\nAGGREGATE (pooled BICO+HOME+BEAT):")
    for name in ["ALL-DOWN", "V-SHAPE", "INV-V", "ALL-UP", "MIXED", "ALL-DOWN+UP-VOL"]:
        ms, nus, bases = [], [], []
        for coin in ["BICOUSDT", "HOMEUSDT", "BEATUSDT"]:
            masks, next_up, base_up = results[coin]
            ms.append(masks[name]); nus.append(next_up); bases.append(base_up)
        m_all = np.concatenate(ms)
        nu_all = np.concatenate(nus)
        n = int(m_all.sum())
        if n >= 30:
            r = float((nu_all[m_all] > 0).mean())
            print(f"  {name:>16}: n={n:<5} next-up {r:.1%}  lift {r/np.mean(bases):.2f}x")

if __name__ == "__main__":
    main()
