#!/usr/bin/env python3
"""br-candle-vectors.py — 1m composition of 5m candles + pattern stats for BRUSDT."""
import gzip, json
import numpy as np

def load(tf):
    with gzip.open(f"/home/liebert511/crvusdt/data/br/klines-{tf}-90d.json.gz", "rt") as f:
        rows = json.load(f)
    o = np.array([float(r[1]) for r in rows])
    h = np.array([float(r[2]) for r in rows])
    lo = np.array([float(r[3]) for r in rows])
    c = np.array([float(r[4]) for r in rows])
    v = np.array([float(r[5]) for r in rows])
    return o, h, lo, c, v

m1_o, m1_h, m1_l, m1_c, m1_v = load("1m")
o5, h5, l5, c5, v5 = load("5m")

# ALIGN BY openTime (1m and 5m files may start at different offsets)
def load_ts(tf):
    with gzip.open(f"/home/liebert511/crvusdt/data/br/klines-{tf}-90d.json.gz", "rt") as f:
        rows = json.load(f)
    return np.array([int(r[0]) for r in rows])

t1 = load_ts("1m")
t5 = load_ts("5m")
# map: for each 5m bar, find its 5 constituent 1m bars by timestamp
idx5 = {t: i for i, t in enumerate(t5)}
m = 0
aligned = []  # (5m_idx, [1m_idx x5])
for i, t in enumerate(t5):
    seg_start = [j for j in range(len(t1)) if t1[j] == t]
    if not seg_start:
        continue
    j0 = seg_start[0]
    if j0 + 4 < len(t1) and t1[j0+4] == t + 240000:
        aligned.append((i, list(range(j0, j0+5))))
        m += 1
print(f"aligned 5m bars: {m}/{len(t5)}")

# 1m sums to 5m check
ok = 0
for i, idxs in aligned[:2000]:
    seg = m1_c[idxs]
    if abs(seg[-1] - c5[i]) / c5[i] < 1e-6:
        ok += 1
print(f"1m->5m close alignment: {ok}/2000 ({ok/2000*100:.1f}%)")

# candle vector: 1m path inside 5m
# ALL-DOWN: all 5 1m closes lower than previous
all_down = np.zeros(m, dtype=bool)
all_up = np.zeros(m, dtype=bool)
for k, (i, idxs) in enumerate(aligned):
    seg = m1_c[idxs]
    d = np.diff(seg)
    if len(d) == 4 and (d < 0).all():
        all_down[k] = True
    if len(d) == 4 and (d > 0).all():
        all_up[k] = True

# next 5m direction (5m bar i+1) — indexed by 5m bar position i
next_dir = np.sign(c5[1:] - o5[1:])
next_dir = np.concatenate([next_dir, [0]])
# map all_down/all_up (indexed by k) back to 5m bar positions
bar_pos = np.array([i for i, idxs in aligned])
ad_pos = bar_pos[all_down]
au_pos = bar_pos[all_up]
print(f"\nALL-DOWN 5m bars: {len(ad_pos)} ({len(ad_pos)/m*100:.1f}%)")
print(f"  next 5m up: {(next_dir[ad_pos] > 0).mean()*100:.1f}%")
print(f"ALL-UP 5m bars: {len(au_pos)} ({len(au_pos)/m*100:.1f}%)")
print(f"  next 5m down: {(next_dir[au_pos] < 0).mean()*100:.1f}%")
print(f"baseline next-up: {(next_dir[:m] > 0).mean()*100:.1f}%")

# volume discrimination: ALL-DOWN + high vol
vol_med = np.median(v5[:m])
ad_hi = ad_pos[v5[ad_pos] > vol_med]
ad_lo = ad_pos[v5[ad_pos] <= vol_med]
if len(ad_hi) > 30:
    print(f"\nALL-DOWN + high vol: n={len(ad_hi)} next-up {(next_dir[ad_hi] > 0).mean()*100:.1f}%")
if len(ad_lo) > 30:
    print(f"ALL-DOWN + low vol:  n={len(ad_lo)} next-up {(next_dir[ad_lo] > 0).mean()*100:.1f}%")

# path info: how much of 5m range is covered by 1m path
print("\nPATH INFO (1m path vs 5m range, first 7 aligned bars):")
for k, (i, idxs) in enumerate(aligned[:7]):
    seg = m1_c[idxs]
    path = np.abs(np.diff(seg)).sum()
    rng = h5[i] - l5[i]
    if rng > 0:
        print(f"  bar {i}: path/range = {path/rng:.2f}")
