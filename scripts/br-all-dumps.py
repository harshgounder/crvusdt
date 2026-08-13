#!/usr/bin/env python3
"""br-all-dumps.py — deep event study of ALL 6 BRUSDT pump-dump cycles.
For each pump: exact peak (from 1h), dump depth, time to trough, recovery,
volume structure, and the 1m/1h anatomy of the reversal."""
import gzip, json
import numpy as np
import datetime

def load(tf):
    with gzip.open(f"/home/liebert511/crvusdt/data/br/klines-{tf}-90d.json.gz", "rt") as f:
        rows = json.load(f)
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    ts = np.array([int(r[0]) for r in rows])
    return ts, o, h, lo, c, v

def ts_str(ms):
    return datetime.datetime.utcfromtimestamp(ms/1000).strftime("%m-%d %H:%M")

# use 1h for event detection (6 pumps are daily-scale)
ts, o, h, lo, c, v = load("1h")

# detect pump events: daily return > +8%
# group by day
days = {}
for i, t in enumerate(ts):
    d = datetime.datetime.utcfromtimestamp(t/1000).strftime("%Y-%m-%d")
    days.setdefault(d, []).append(i)

print("=" * 80)
print("BRUSDT ALL-PUMP EVENT STUDY (1h granularity, 90d)")
print("=" * 80)

events = []
for d, idxs in sorted(days.items()):
    day_o = o[idxs[0]]
    day_c = c[idxs[-1]]
    ret = (day_c - day_o) / day_o * 100
    day_hi = h[idxs].max()
    day_lo = lo[idxs].min()
    if ret > 8:
        events.append((d, ret, day_o, day_c, day_hi, day_lo, idxs))

for d, ret, day_o, day_c, day_hi, day_lo, idxs in events:
    # find peak bar within pump day
    pk = idxs[np.argmax(h[idxs])]
    pk_time = ts_str(ts[pk])
    pk_price = h[pk]
    # find trough: min low in next 7 days
    end = min(len(ts), pk + 7 * 24)
    trough_idx = pk + np.argmin(lo[pk:end])
    trough_price = lo[trough_idx]
    trough_time = ts_str(ts[trough_idx])
    depth = (trough_price / pk_price - 1) * 100
    hours_to_trough = (ts[trough_idx] - ts[pk]) / 3600000
    # volume structure
    vol_pump = v[pk]
    vol_avg = v[max(0, pk-24):pk].mean()
    vol_ratio = vol_pump / max(vol_avg, 1)
    # dump anatomy: first 6h after peak
    dump6 = lo[pk:min(len(ts), pk+6)].min()
    dump6_depth = (dump6 / pk_price - 1) * 100
    print(f"\n{'='*60}")
    print(f"PUMP {d}: {ret:+.1f}%  (o {day_o:.4f} -> c {day_c:.4f})")
    print(f"  peak: {pk_time} UTC @ {pk_price:.5f}")
    print(f"  trough: {trough_time} UTC @ {trough_price:.5f} ({depth:.1f}% from peak, {hours_to_trough:.1f}h later)")
    print(f"  first-6h dump: {dump6_depth:.1f}%")
    print(f"  peak bar volume: {vol_pump:.0f} vs 24h avg {vol_avg:.0f} = {vol_ratio:.1f}x")
    # recovery
    rec_idx = np.where(c[pk:] >= pk_price * 0.9)[0]
    if len(rec_idx):
        rec_h = (ts[pk + rec_idx[0]] - ts[pk]) / 3600000
        print(f"  recovered 90% of peak: {rec_h:.1f}h later" if rec_h < 500 else f"  never recovered 90% (checked {rec_h/24:.0f}d)")
    else:
        print(f"  never recovered 90% of peak in window")

print("\n" + "=" * 80)
print("DUMP PATTERN CROSS-COMPARISON")
print("=" * 80)
print(f"{'date':<12} {'pump%':>7} {'depth%':>8} {'to_trough_h':>12} {'first6h%':>9} {'vol_x':>6}")
for d, ret, day_o, day_c, day_hi, day_lo, idxs in events:
    pk = idxs[np.argmax(h[idxs])]
    end = min(len(ts), pk + 7 * 24)
    trough_idx = pk + np.argmin(lo[pk:end])
    depth = (lo[trough_idx] / h[pk] - 1) * 100
    hours = (ts[trough_idx] - ts[pk]) / 3600000
    dump6 = (lo[pk:min(len(ts), pk+6)].min() / h[pk] - 1) * 100
    vol_ratio = v[pk] / max(v[max(0, pk-24):pk].mean(), 1)
    print(f"{d:<12} {ret:>7.1f} {depth:>8.1f} {hours:>12.1f} {dump6:>9.1f} {vol_ratio:>6.1f}")
