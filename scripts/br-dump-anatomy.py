#!/usr/bin/env python3
"""br-dump-anatomy.py — 1m anatomy of the big 4 historical dumps vs the 08-12 dump.
Tests: (1) do all dumps start with a blow-off wick? (2) what's the first-30min
pattern? (3) do they all flush below the first dump low? (4) what's the
recovery pattern? Uses 1m klines."""
import gzip, json
import numpy as np
import datetime

def load_1m():
    with gzip.open("/home/liebert511/crvusdt/data/br/klines-1m-90d.json.gz", "rt") as f:
        rows = json.load(f)
    ts = np.array([int(r[0]) for r in rows])
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    return ts, o, h, lo, c, v

def ts_str(ms):
    return datetime.datetime.utcfromtimestamp(ms/1000).strftime("%m-%d %H:%M")

ts, o, h, lo, c, v = load_1m()

# peak timestamps (from 1h event study, approx)
peaks = {
    "06-03": None, "06-07": None, "06-10": None, "06-11": None,
    "06-16": None, "06-23": None, "07-02": None, "07-18": None,
    "08-01": None, "08-10": None, "08-12": None,
}

# find each peak in 1m data: for each 1h peak window, find the 1m max
import calendar
def to_ms(date_str, hour):
    """date_str like '2026-06-16', hour UTC -> ms"""
    y, m, d = map(int, date_str.split("-"))
    dt = datetime.datetime(y, m, d, hour, tzinfo=datetime.timezone.utc)
    return int(dt.timestamp() * 1000)

# peak windows from the 1h study (date, hour)
peak_windows = [
    ("2026-06-03", 21), ("2026-06-07", 14), ("2026-06-10", 16),
    ("2026-06-11", 23), ("2026-06-16", 21), ("2026-06-23", 16),
    ("2026-07-02", 23), ("2026-07-18", 23), ("2026-08-01", 22),
    ("2026-08-10", 23), ("2026-08-12", 21),
]

print("=" * 80)
print("DUMP ANATOMY — 1m blow-off signature across all pumps")
print("=" * 80)

for date_str, hour in peak_windows:
    t0 = to_ms(date_str, hour)
    t1 = t0 + 3600000
    idx = np.where((ts >= t0) & (ts < t1))[0]
    if len(idx) == 0:
        print(f"{date_str}: no 1m data")
        continue
    # peak bar
    pk = idx[np.argmax(h[idx])]
    pk_hi = h[pk]
    # the 30 min after peak
    end = min(len(ts), pk + 30)
    seg_lo = lo[pk:end].min()
    seg_first3 = lo[pk:min(len(ts), pk+3)].min()
    # blow-off signature: is peak bar a wick (high >> max(open, close))?
    wick = pk_hi - max(o[pk], c[pk])
    body = abs(c[pk] - o[pk])
    is_wick = wick > body * 2
    # dump low: min in next 300 bars (5h)
    end5 = min(len(ts), pk + 300)
    dump_lo = lo[pk:end5].min()
    dump_depth = (dump_lo / pk_hi - 1) * 100
    # recovery: first close back above 90% of peak
    rec = np.where(c[pk:end5] >= pk_hi * 0.9)[0]
    rec_min = rec[0] if len(rec) else -1
    print(f"\n{date_str} {hour}:00 UTC peak {pk_hi:.5f} (1m bar {ts_str(ts[pk])})")
    print(f"  peak bar: o={o[pk]:.5f} h={pk_hi:.5f} l={lo[pk]:.5f} c={c[pk]:.5f} vol={v[pk]:.0f}")
    print(f"  wick vs body: wick={wick*100:.2f}% body={body*100:.2f}% -> {'BLOW-OFF WICK' if is_wick else 'solid bar'}")
    print(f"  first 3 min drop: {(seg_first3/pk_hi-1)*100:.1f}%")
    print(f"  first 30 min drop: {(seg_lo/pk_hi-1)*100:.1f}%")
    print(f"  5h dump: {dump_depth:.1f}%")
    print(f"  90% recovery: {rec_min} min" if rec_min >= 0 else "  90% recovery: none in 5h")
