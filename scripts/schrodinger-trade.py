#!/usr/bin/env python3
"""schrodinger-trade.py — ideas #24-26: the trade as a quantum object.

USER IDEAS (verbatim, USER-IDEAS-LOG.md #24/#25/#26):
  #24: every trade is a superposition of buy AND sell until the decision
      moment (the fill). Trades come in BURSTS at known intervals
      conditioned on recent trade data. The wave function collapses when
      the decision is made.
  #25: wave-function graphs — TROUGH = BUY, CREST = SELL (and vice versa
      as a later variant). User's reasoning: every sell requires a prior
      buy — you can't sell what was never bought, so only-buy (trough)
      states exist without their crest counterpart.
  #26: superposition model instead of full Schrödinger — the lab's
      existing quantum framework (electron cloud, hierarchy) extended to
      the buy/sell superposition collapse.

BUILDS ON (measured in this lab):
  - Hawkes branching 0.276 (bursts real, count prediction weak)
  - electron-cloud CV=78, power-law 1.21 (arrival structure)
  - quantum identity 96.6% (1m candle = sum of its trades)
  - ALL-DOWN 54.6% OOS (directional pattern at 1m level)

WHAT THIS SCRIPT MEASURES (all honest, all falsifiable):
  1. BURST STRUCTURE: burst detection on the trade tape (Hawkes-style
     intensity threshold), burst size/interval distributions.
  2. SUPERPOSITION COLLAPSE: within-burst buy/sell ratio dynamics —
     does the direction resolve EARLY (first trades decide) or LATE
     (last trades decide) in the burst? "Collapse at the decision"
     = direction is determined late, near the burst end.
  3. TROUGH=BUY / CREST=SELL: local extrema of the trade-price wave.
     Does a trough (local min) predict more buys? Does a crest (local
     max) predict more sells? The user's asymmetry hypothesis: troughs
     are cleaner signals than crests.
  4. NEXT-BAR DIRECTION: burst-end state (collapse direction) -> next 5m
     up/down. The tradeable version of the idea.
  5. TOPOLOGY LAYER (per user: "adding the topology layer and all"):
     sublevel persistence of the trade-price wave (the existing Morse
     machinery) applied to wave-function troughs/crests — do deep
     troughs (high persistence minima) beat shallow ones?

Data: data/live/trades/*.jsonl (2+ days, ~577K trades).
"""
import json, glob, os
import numpy as np
from collections import defaultdict

TRADES = "/home/liebert511/crvusdt/data/live/trades"

def load_trades():
    ts, p, q, m = [], [], [], []
    for f in sorted(glob.glob(f"{TRADES}/*.jsonl")):
        with open(f) as fh:
            for line in fh:
                try:
                    t = json.loads(line)
                    px = float(t["p"])
                    if px <= 0:
                        continue
                    ts.append(int(t["t"])); p.append(px)
                    q.append(float(t["q"])); m.append(bool(t["m"]))
                except Exception:
                    pass
    return (np.array(ts), np.array(p), np.array(q), np.array(m))

def detect_bursts(ts, dt_ms=1000, min_burst=5):
    """Burst = >=min_burst trades within any dt_ms window (sliding).
    Returns burst index groups."""
    n = len(ts)
    bursts = []
    i = 0
    while i < n:
        j = i
        while j < n and ts[j] - ts[i] <= dt_ms:
            j += 1
        if j - i >= min_burst:
            bursts.append((i, j))
        i = j
    return bursts

def main():
    ts, p, q, m = load_trades()
    print("=" * 70)
    print("SCHRODINGER TRADE — ideas #24/25/26 (quantum trade representation)")
    print("=" * 70)
    print(f"trades: {len(ts)}  span: {(ts[-1]-ts[0])/3600000:.1f}h")
    buy = ~m  # m=True = buyer-maker = sell; buy = taker-buy
    sell = m
    print(f"buys: {buy.sum()} ({buy.mean():.1%})  sells: {sell.sum()} ({sell.mean():.1%})")

    # ---- 1. BURST STRUCTURE ----
    print("\n1. BURST STRUCTURE (trades clustered in time):")
    for dt in [250, 500, 1000, 2000]:
        bursts = detect_bursts(ts, dt_ms=dt)
        sizes = [b[1]-b[0] for b in bursts]
        if sizes:
            print(f"   dt={dt}ms: {len(bursts)} bursts, "
                  f"size median={np.median(sizes):.0f} mean={np.mean(sizes):.1f} "
                  f"max={max(sizes)}")
    # burst intervals (Hawkes-adjacent)
    bursts = detect_bursts(ts, dt_ms=1000)
    starts = [ts[b[0]] for b in bursts]
    gaps = np.diff(starts)
    print(f"   burst intervals (dt=1s): median={np.median(gaps)/1000:.2f}s "
          f"mean={np.mean(gaps)/1000:.2f}s, CV={np.std(gaps)/np.mean(gaps):.2f}")

    # ---- 2. SUPERPOSITION COLLAPSE ----
    print("\n2. SUPERPOSITION COLLAPSE (when does direction resolve?):")
    # for each burst, buy-ratio trajectory: first-k vs last-k
    bursts = detect_bursts(ts, dt_ms=1000)
    early_ratios = []; late_ratios = []; full_ratios = []
    for (i, j) in bursts:
        if j - i < 10:
            continue
        k = max(3, (j - i) // 3)
        eb = buy[i:i+k].mean(); lb = buy[j-k:j].mean()
        early_ratios.append(eb); late_ratios.append(lb)
        full_ratios.append(buy[i:j].mean())
    early_ratios = np.array(early_ratios); late_ratios = np.array(late_ratios)
    full_ratios = np.array(full_ratios)
    if len(early_ratios) > 100:
        # correlation: does the burst's final direction track its early or late part?
        print(f"   bursts analyzed: {len(early_ratios)} (>=10 trades)")
        # direction change within burst: |early - late|
        flip = np.abs(early_ratios - late_ratios)
        print(f"   |early-late| buy-ratio shift: mean={flip.mean():.3f} "
              f"(0=no collapse, 1=full flip)")
        print(f"   early buy-ratio mean={early_ratios.mean():.3f} "
              f"late buy-ratio mean={late_ratios.mean():.3f}")
        # collapse test: does the burst END more decided than it STARTED?
        decided = lambda r: np.abs(r - 0.5)
        print(f"   decidedness early={decided(early_ratios).mean():.3f} "
              f"late={decided(late_ratios).mean():.3f} "
              f"-> {'LATE collapse' if decided(late_ratios).mean() > decided(early_ratios).mean() else 'EARLY resolve'}")

    # ---- 3. TROUGH=BUY / CREST=SELL ----
    print("\n3. WAVE-FUNCTION EXTREMA (trough=buy, crest=sel):")
    # local extrema on the trade-price series (window=5 trades)
    W = 5
    n = len(p)
    trough_idx = []; crest_idx = []
    for i in range(W, n - W):
        win = p[i-W:i+W+1]
        if p[i] <= win.min() + 1e-9:
            trough_idx.append(i)
        if p[i] >= win.max() - 1e-9:
            crest_idx.append(i)
    trough_idx = np.array(trough_idx); crest_idx = np.array(crest_idx)
    print(f"   troughs: {len(trough_idx)}  crests: {len(crest_idx)}")
    # next-k trade direction after each extremum
    for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
        for k in [1, 5, 20]:
            nb = np.array([buy[i+1:i+1+k].mean() for i in idx[:5000] if i+k < n])
            print(f"   {name}: next-{k} trade buy-ratio mean={nb.mean():.3f} "
                  f"(base {buy.mean():.3f}) -> "
                  f"{'BUY bias' if nb.mean() > buy.mean() else 'SELL bias'}")
    # asymmetry: troughs vs crests as PREDICTORS (user's hypothesis:
    # troughs are cleaner because every sell needs a prior buy)
    for name, idx in [("TROUGH", trough_idx), ("CREST", crest_idx)]:
        nb = np.array([buy[i+1] for i in idx if i+1 < n])
        print(f"   {name}: next-trade buy-rate={nb.mean():.3f} vs base {buy.mean():.3f} "
              f"-> lift {nb.mean()/buy.mean():.2f}x")

    # ---- 4. BURST-COLLAPSE DIRECTION -> NEXT 5m ----
    print("\n4. BURST COLLAPSE -> NEXT 5m DIRECTION (the tradeable version):")
    # label: next 5m up from the trade tape itself (5m bars from trades)
    bar5 = (ts // 300000) * 300000
    closes = defaultdict(float)
    for t, pr in zip(bar5, p):
        closes[t] = pr
    keys = sorted(closes)
    next_up = {}
    for i in range(len(keys) - 1):
        next_up[keys[i]] = closes[keys[i+1]] > closes[keys[i]]
    # burst-end direction: last-10-trade buy ratio in burst
    for (i, j) in bursts:
        if j - i < 10:
            continue
        end_buy = buy[j-10:j].mean()
        b_start = (ts[i] // 300000) * 300000
        if b_start in next_up:
            pass  # aggregated below
    # aggregate: bursts whose END is buy-dominated vs sell-dominated
    end_dom = defaultdict(list)  # bar -> end buy ratio
    for (i, j) in bursts:
        if j - i < 10:
            continue
        b_start = (ts[i] // 300000) * 300000
        end_dom[b_start].append(buy[j-10:j].mean())
    rows = []
    for b, v in end_dom.items():
        if b in next_up:
            rows.append((b, np.mean(v), next_up[b]))
    rows = np.array([(b, v, u) for b, v, u in rows if isinstance(u, (bool, np.bool_))],
                    dtype=object)
    if len(rows) > 30:
        bu = np.array([r[1] for r in rows]); up = np.array([bool(r[2]) for r in rows])
        base = up.mean()
        hi = bu > 0.55; lo = bu < 0.45
        if hi.sum() >= 20 and lo.sum() >= 20:
            print(f"   bars with burst-end state: {len(rows)}, base next-up={base:.1%}")
            print(f"   burst-end BUY-heavy (n={hi.sum()}): next-up {up[hi].mean():.1%} "
                  f"lift {up[hi].mean()/base:.2f}x")
            print(f"   burst-end SELL-heavy (n={lo.sum()}): next-up {up[lo].mean():.1%} "
                  f"lift {up[lo].mean()/base:.2f}x")

    # ---- 5. TOPOLOGY LAYER: sublevel persistence on the wave ----
    print("\n5. TOPOLOGY LAYER (sublevel persistence of the trade wave):")
    # use the lab's Morse machinery: persistence of the trade-price path
    # sampled at 1s intervals (the wave function), deep troughs = high
    # persistence minima
    # build 1s wave
    sec_ts = (ts // 1000) * 1000
    wave = []
    wave_t = []
    last = None
    for t, pr in zip(sec_ts, p):
        if wave_t and wave_t[-1] == t:
            wave[-1] = pr
        else:
            wave_t.append(t); wave.append(pr)
    wave = np.array(wave); wave_t = np.array(wave_t)
    print(f"   1s wave: {len(wave)} points over {(wave_t[-1]-wave_t[0])/3600000:.1f}h")
    # sublevel persistence: for each local min, the max rise before a
    # deeper min (the lab's elder-rule pairing)
    mins = [i for i in range(1, len(wave)-1)
            if wave[i] < wave[i-1] and wave[i] < wave[i+1]]
    maxs = [i for i in range(1, len(wave)-1)
            if wave[i] > wave[i-1] and wave[i] > wave[i+1]]
    print(f"   local minima: {len(mins)}  maxima: {len(maxs)}")
    # depth of troughs: how far below the surrounding crests?
    if len(mins) > 10 and len(maxs) > 10:
        depths = []
        for mi in mins:
            left = max([wave[mx] for mx in maxs if mx < mi], default=wave[mi])
            right = min([wave[mx] for mx in maxs if mx > mi], default=wave[mi])
            depths.append(min(left, right) - wave[mi])
        depths = np.array(depths)
        q1, q2 = np.percentile(depths, [33.3, 66.7])
        # next-1s direction after deep vs shallow troughs
        def next_dir(idx_list):
            outs = []
            for mi in idx_list:
                if mi + 5 < len(wave):
                    outs.append(wave[mi+5] > wave[mi])
            return np.array(outs) if outs else np.array([False])
        deep = [mins[i] for i in range(len(mins)) if depths[i] >= q2]
        shal = [mins[i] for i in range(len(mins)) if depths[i] <= q1]
        d = next_dir(deep); s = next_dir(shal)
        if len(d) > 30 and len(s) > 30:
            print(f"   trough depths: median={np.median(depths):.5f} "
                  f"q1={q1:.5f} q2={q2:.5f}")
            print(f"   DEEP trough (n={len(d)}): next-5s up {d.mean():.1%}")
            print(f"   SHALLOW trough (n={len(s)}): next-5s up {s.mean():.1%}")
            print(f"   -> depth lift {d.mean()/max(s.mean(),1e-9):.2f}x")

    print("\nDONE")

if __name__ == "__main__":
    main()
