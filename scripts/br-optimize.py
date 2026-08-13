#!/usr/bin/env python3
"""br-optimize.py — grid search over entry/stop/target for the BRUSDT short.
Finds the geometry with max EV for a $15 account, 5x lev, 0.1% fees."""
import json, numpy as np

# historical dump depths (5 completed pumps, % from peak)
depths = np.array([-34.0, -21.0, -14.0, -14.0, -18.0])
peak = 0.2446
cur = 0.2307
FEE = 0.001
N = 10000
VOL = 0.00977  # measured 5m vol

def simulate(entry, stop_pct, target_pct, horizon_bars=288):
    total_dump = np.random.choice(depths)
    peak_to_entry = (entry / peak - 1) * 100
    remaining = total_dump - peak_to_entry
    if remaining <= 0:
        return np.random.normal(0, 0.005)
    drift = remaining / horizon_bars
    for i in range(horizon_bars):
        px = entry * (1 + drift * (i+1) + np.random.normal(0, VOL))
        if px >= entry * (1 + stop_pct):
            return -stop_pct
        if px <= entry * (1 - target_pct):
            return target_pct
    px = entry * (1 + drift * horizon_bars + np.random.normal(0, VOL * 2))
    return (entry - px) / entry

# grid: entries (break levels + current + bounce), stops, targets
entries = [0.208, 0.215, 0.220, 0.2287, 0.235, 0.240]
stops = [0.04, 0.05, 0.06, 0.08, 0.10]
targets = [0.10, 0.15, 0.20, 0.25, 0.30]

results = []
for entry in entries:
    for stop in stops:
        for target in targets:
            if target <= stop * 1.5:
                continue  # need R:R >= 1.5
            pnls = np.array([simulate(entry, stop, target) for _ in range(N)])
            net = pnls - FEE
            ev = net.mean()
            wr = (net > 0).mean()
            results.append((ev, wr, entry, stop, target))

results.sort(reverse=True)
print(f"{'entry':>7} {'stop':>5} {'target':>7} {'EV%':>7} {'win%':>6}")
for ev, wr, e, s, t in results[:15]:
    print(f"{e:>7.4f} {s:>5.1%} {t:>7.1%} {ev*100:>7.2f} {wr*100:>6.1f}")
print("\nWORST 5:")
for ev, wr, e, s, t in results[-5:]:
    print(f"{e:>7.4f} {s:>5.1%} {t:>7.1%} {ev*100:>7.2f} {wr*100:>6.1f}")
