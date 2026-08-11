#!/usr/bin/env python3
"""feature-space.py — the coin pair in its basic dimensions.

User's idea: vectors live in a space; a candle's axes aren't just price.
Take every basic element a coin pair can be represented by, make them the
dimensions, and do the vector decomposition in THAT space.

Dimensions (what a perp state IS):
  LEVELS : price, funding rate, OI, spread
  FLOWS  : return, volume, range, taker imbalance
  SHAPE  : close position, high/low position, path ratio
  CONTEXT: hour, weekday, regime, BTC state

Data availability (90d backtest):
  ✅ return, range, volume (klines), funding (1h history), hour, weekday, regime
  🔒 OI, taker, L2 depth — live recorder only (34 snapshots) — NOT backtestable yet

Tests:
  1. IDENTITIES: does 5m vector = sum of 5 1m vectors hold per dimension?
     (flows: exact sum; range: envelope; funding: last value)
  2. PER-DIMENSION POWER: each dim's sign -> next 5m direction
  3. JOINT PATTERNS: ret+volume sign pairs -> next 5m (vs price-only 53.5%)
  4. CONTEXT: funding level, hour-of-day -> next 5m
"""
import gzip, csv, json, math
import numpy as np

CRV1M = "/home/liebert511/crypto-quant-lab/data/crv/klines-1m-90d.csv.gz"
CRV5M = "/home/liebert511/crypto-quant-lab/data/crv/klines-5m-90d.csv.gz"
FUND = "/home/liebert511/crypto-quant-lab/data/crv/funding-history.json"

def load(path):
    with gzip.open(path, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        ts, o, h, l, c, v = [], [], [], [], [], []
        for r in rdr:
            ts.append(int(r[0])); o.append(float(r[1])); h.append(float(r[2]))
            l.append(float(r[3])); c.append(float(r[4])); v.append(float(r[5]))
    return (np.array(ts), np.array(o), np.array(h), np.array(l), np.array(c), np.array(v))

ts1, o1, h1, l1, c1, v1 = load(CRV1M)
ts5, o5, h5, l5, c5, v5 = load(CRV5M)
fund = json.load(open(FUND))
fund_by_ts = {f["fundingTime"]: float(f["fundingRate"]) for f in fund}

print("=" * 70)
print("FEATURE SPACE — the coin pair in its basic dimensions")
print("=" * 70)

# ---------------------------------------------------------------- 1. identities
print("\n1. IDENTITIES in the full space (5m vector vs sum of 5 1m vectors):")
# align: for each 5m bar, its 5 1m components
n5 = len(ts5)
ret1 = np.diff(c1, prepend=c1[0])          # 1m returns (close-to-close)
ret5 = np.diff(c5, prepend=c5[0])
max_err_ret = 0.0; max_err_vol = 0.0; env_ok = 0; fund_ok = 0; fund_n = 0
for i in range(n5):
    j0 = np.searchsorted(ts1, ts5[i], side="left")
    j1 = np.searchsorted(ts1, ts5[i] + 300000, side="left")
    if j1 - j0 != 5:
        continue
    s_ret = ret1[j0:j1].sum()
    s_vol = v1[j0:j1].sum()
    s_rng = (h1[j0:j1] - l1[j0:j1]).sum()
    max_err_ret = max(max_err_ret, abs(s_ret - ret5[i]))
    max_err_vol = max(max_err_vol, abs(s_vol - v5[i]))
    if s_rng >= (h5[i] - l5[i]) - 1e-12:
        env_ok += 1
    # funding: the 1h funding covering this 5m bar
    for t, r in fund_by_ts.items():
        if 0 <= ts5[i] - t < 3600000:
            fund_ok += 1
            break
    fund_n += 1
print(f"   return:  max |sum(1m) - 5m| = {max_err_ret:.2e}  (exact = 0)")
print(f"   volume:  max |sum(1m) - 5m| = {max_err_vol:.2e}  (exact = 0)")
print(f"   range:   envelope holds in {env_ok}/{fund_n} bars")
print(f"   funding: 5m bar covered by an hourly funding in {fund_ok}/{fund_n}")

# ---------------------------------------------------------------- 2. per-dim power
print("\n2. PER-DIMENSION POWER (sign -> next 5m direction, base up-rate):")
base_up = (ret5[1:] > 0).mean()
print(f"   base next-5m up-rate: {base_up:.1%}")
# volume direction: bar with up-close vs down-close (volume is always positive — use close dir)
# funding sign
fund_arr = np.zeros(n5)
for i in range(n5):
    for t, r in fund_by_ts.items():
        if 0 <= ts5[i] - t < 3600000:
            fund_arr[i] = r
            break
pos_f = fund_arr[:-1] > 0
neg_f = fund_arr[:-1] < 0
if pos_f.sum() >= 50 and neg_f.sum() >= 50:
    print(f"   funding +: next-up {(ret5[1:][pos_f] > 0).mean():.1%} (n={pos_f.sum()}, lift {((ret5[1:][pos_f] > 0).mean())/base_up:.2f}x)")
    print(f"   funding -: next-up {(ret5[1:][neg_f] > 0).mean():.1%} (n={neg_f.sum()}, lift {((ret5[1:][neg_f] > 0).mean())/base_up:.2f}x)")
# hour of day
print("   hour-of-day (next-5m up-rate, hours with n>=200):")
for hr in range(24):
    m = (ts5[:-1] // 3600000) % 24 == hr
    if m.sum() >= 200:
        r = (ret5[1:][m] > 0).mean()
        print(f"     {hr:02d}:00 UTC  {r:.1%}  (n={m.sum()}, lift {r/base_up:.2f}x)")

# ---------------------------------------------------------------- 3. joint patterns
print("\n3. JOINT PATTERNS (ret + volume signs of the 5 1m components -> next 5m):")
# per 1m bar: ret sign, volume sign (volume vs its own 1m median)
vol_med = np.median(v1)
s_ret = np.sign(ret1)
s_vol = np.sign(v1 - vol_med)
# aggregate over the 5 components: counts of up-ret, up-vol
up_ret_c = np.zeros(n5, dtype=int); up_vol_c = np.zeros(n5, dtype=int)
for i in range(n5):
    j0 = np.searchsorted(ts1, ts5[i], side="left")
    j1 = j0 + 5
    if j1 > len(ts1):
        continue
    up_ret_c[i] = (s_ret[j0:j1] > 0).sum()
    up_vol_c[i] = (s_vol[j0:j1] > 0).sum()
# ret-count patterns (0..5 up bars)
print("   ret-count (up 1m bars in the 5m):")
for k in range(6):
    m = up_ret_c[:-1] == k
    if m.sum() >= 50:
        r = (ret5[1:][m] > 0).mean()
        print(f"     {k}/5 up: next-up {r:.1%}  (n={m.sum()}, lift {r/base_up:.2f}x)")
# vol-count patterns
print("   vol-count (high-vol 1m bars in the 5m):")
for k in range(6):
    m = up_vol_c[:-1] == k
    if m.sum() >= 50:
        r = (ret5[1:][m] > 0).mean()
        print(f"     {k}/5 high-vol: next-up {r:.1%}  (n={m.sum()}, lift {r/base_up:.2f}x)")
# joint: all-down-ret + all-up-vol (the "selling into strength" pattern)
all_dn_ret = up_ret_c[:-1] == 0
all_up_vol = up_vol_c[:-1] == 5
for name, m in [("ALL-DOWN ret (price-only)", all_dn_ret),
                ("ALL-DOWN ret + ALL-UP vol", all_dn_ret & all_up_vol),
                ("ALL-DOWN ret + ALL-DOWN vol", all_dn_ret & (up_vol_c[:-1] == 0))]:
    if m.sum() >= 30:
        r = (ret5[1:][m] > 0).mean()
        print(f"   {name}: next-up {r:.1%}  (n={m.sum()}, lift {r/base_up:.2f}x)")

# ---------------------------------------------------------------- 4. funding + regime context
print("\n4. CONTEXT: funding level x ret pattern")
# funding terciles
f_lo, f_hi = np.percentile(fund_arr[fund_arr != 0], [33, 67]) if (fund_arr != 0).sum() > 100 else (0, 0)
for name, m in [("funding low tercile", fund_arr[:-1] <= f_lo),
                ("funding high tercile", fund_arr[:-1] >= f_hi)]:
    if m.sum() >= 50:
        r = (ret5[1:][m] > 0).mean()
        print(f"   {name}: next-up {r:.1%}  (n={m.sum()}, lift {r/base_up:.2f}x)")

print("\nDONE")
