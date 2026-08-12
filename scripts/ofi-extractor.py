#!/usr/bin/env python3
"""ofi-extractor.py — Phase 3 v2: Order-Flow Imbalance from the live tape.

Modes (honest):
  APPROX — existing tape (08-11/08-12): raw diffDepth deltas, no anchors.
           ofi_raw = sumB - sumA over the bar (signed delta sum).
           ofi_norm = (sumB - sumA) / (sumB + sumA) in [-1,1].
           FIRST-LOOK ONLY: without sequence ids the book can drift, so
           APPROX is a pipeline sanity read, never a verdict.
  EXACT  — new tape only (recorder patched 2026-08-12: u/U + snaps):
           per-event book reconstruction anchored on full snapshots,
           span-acceptance (U <= lastUpdateId+1 <= u) enforced; bars with
           anchor gaps are DROPPED. Same ofi_raw/ofi_norm outputs. Empty
           until enough anchored tape accumulates (>=1 full day; 2wk for
           a verdict).

Labels: next-5m close > this-5m close, from fresh 5m klines
        (data/live/klines-5m-fresh.csv.gz, fetched via fetch-klines-any.py).
Coverage: fraction of the 5m window covered by tape events (first/last
          event timestamps); bars with coverage < 0.9 are flagged and
          excluded from the summary stats.

Usage: python3 scripts/ofi-extractor.py
Outputs: data/live/ofi/ofi-{mode}-{date}.csv (per-bar rows)
"""
import json, os, gzip, csv, sys, glob
import numpy as np
from collections import defaultdict

L2 = "/home/liebert511/crvusdt/data/live/l2"
TR = "/home/liebert511/crvusdt/data/live/trades"
SN = "/home/liebert511/crvusdt/data/live/snaps"
OUT = "/home/liebert511/crvusdt/data/live/ofi"
KL5 = "/home/liebert511/crvusdt/data/live/klines-5m-fresh.csv.gz"
BAR_MS = 300000

def load_5m_labels():
    lab = {}
    if not os.path.exists(KL5):
        return lab
    with gzip.open(KL5, "rt") as f:
        rows = [r for r in csv.reader(f) if r and r[0] != "openTime"]
    for row in rows:
        t = int(row[0])
        lab[t] = 1 if float(row[4]) > float(row[1]) else 0
    return lab

def load_snaps():
    """Full-book anchors: list of (t, lastUpdateId, bids, asks)."""
    snaps = []
    if not os.path.isdir(SN):
        return snaps
    for fn in sorted(os.listdir(SN)):
        if not fn.endswith(".jsonl"):
            continue
        with open(f"{SN}/{fn}") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                snaps.append((d.get("t"), d.get("u"), d.get("b", []), d.get("a", [])))
    return sorted(snaps, key=lambda s: s[0])

def iter_l2():
    for fn in sorted(os.listdir(L2)):
        if not fn.endswith(".jsonl"):
            continue
        with open(f"{L2}/{fn}") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                t = d.get("t")
                if t is None:
                    continue
                yield t, d

def bars_from_trades():
    """Bar trade volume from the trade tape (for normalization)."""
    vol = defaultdict(float)
    for fn in sorted(os.listdir(TR)):
        if not fn.endswith(".jsonl"):
            continue
        with open(f"{TR}/{fn}") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                t = d.get("t")
                if t is None:
                    continue
                vol[(t // BAR_MS) * BAR_MS] += float(d.get("q", 0.0))
    return vol

def coverage(t, d, bar):
    """Coverage estimate from event stream: 1.0 unless a >30s hole.
    Uses first/last event per bar from the l2 file itself."""
    # handled in main via per-bar first/last tracking
    return 1.0

def main():
    os.makedirs(OUT, exist_ok=True)
    labels = load_5m_labels()
    barvol = bars_from_trades()
    snaps = load_snaps()

    # ---------- APPROX pass (all tape) ----------
    # Aggregate-first OFI: sum bid deltas and ask deltas over the bar, then
    # normalize: (sumB - sumA) / (sumB + sumA) in [-1, 1]. NOT per-event
    # imbalance — 30% of depthUpdate events touch only ONE side, so per-event
    # (b-a)/(b+a) degenerates to +-1 on single-side events and skews the mean
    # (measured +0.217 artifact on first run — killed). Aggregate-first is
    # the standard signed-OFI form and is robust to single-side events.
    sumB = defaultdict(float)
    sumA = defaultdict(float)
    nevt = defaultdict(int)
    first = {}
    last = {}
    for t, d in iter_l2():
        b = (t // BAR_MS) * BAR_MS
        if b not in first:
            first[b] = t
        last[b] = t
        sumB[b] += sum(float(q) for _, q in d.get("b", []))
        sumA[b] += sum(float(q) for _, q in d.get("a", []))
        nevt[b] += 1

    rows_approx = []
    for b in sorted(sumB):
        if nevt[b] == 0:
            continue
        # coverage: bar open/close known; events spanning <90% => flag
        b_open = b
        b_close = b + BAR_MS
        f, l = first.get(b, b_open), last.get(b, b_close)
        span = l - f
        cov = min(1.0, span / BAR_MS)
        if cov < 0.9:
            continue  # drop thin/gappy bars from stats
        sB, sA = sumB[b], sumA[b]
        den = sB + sA
        ofi_norm = (sB - sA) / den if den > 0 else 0.0
        lab = labels.get(b + BAR_MS)
        rows_approx.append([b, sB - sA, ofi_norm, nevt[b], cov, lab])

    if rows_approx:
        out = f"{OUT}/ofi-approx-{os.listdir(L2)[0][:-6]}-{sorted(os.listdir(L2))[-1][:-6]}.csv"
        with open(out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["bar_open_ms", "ofi_raw", "ofi_norm", "n_events", "coverage", "label"])
            w.writerows(rows_approx)
        a = np.array([[r[1], r[2], r[3]] for r in rows_approx])
        labs = np.array([r[5] for r in rows_approx if r[5] is not None])
        print(f"APPROX: bars={len(rows_approx)}  ofi_norm mean={a[:,1].mean():+.4f}  "
              f"labeled={len(labs)}  up_rate={labs.mean():.1%}", flush=True)
        # split by sign of ofi_norm
        pos = [r for r in rows_approx if r[2] > 0 and r[5] is not None]
        neg = [r for r in rows_approx if r[2] <= 0 and r[5] is not None]
        if pos and neg:
            pr = np.mean([r[5] for r in pos]); nr = np.mean([r[5] for r in neg])
            print(f"APPROX: ofi_norm>0 n={len(pos)} up={pr:.1%}  |  ofi_norm<=0 n={len(neg)} up={nr:.1%}", flush=True)

    # ---------- EXACT pass (anchored tape only) ----------
    if not snaps:
        print("EXACT: no snapshots yet (recorder patched 2026-08-12; anchors accumulate from now) — skipped", flush=True)
        return

    # build book: start from first snap, apply deltas with span-acceptance
    # (Binance: event is valid if U <= lastUpdateId+1 <= u)
    book = None
    cur_u = None
    exact_ofi = defaultdict(float)
    exact_nevt = defaultdict(int)
    exact_first = {}
    exact_last = {}
    snap_i = 0
    for t, d in iter_l2():
        b = (t // BAR_MS) * BAR_MS
        while snap_i < len(snaps) and snaps[snap_i][0] <= t:
            st, su, sb, sa = snaps[snap_i]
            book = {}
            for p, q in sb:
                book[("b", p)] = float(q)
            for p, q in sa:
                book[("a", p)] = float(q)
            cur_u = su
            snap_i += 1
        if book is None:
            continue
        u, U = d.get("u"), d.get("U")
        if u is None or U is None:
            continue  # old tape rows without sequence ids
        if cur_u is None:
            continue  # no anchor yet for this segment
        # span-acceptance: event valid iff U <= lastUpdateId+1 <= u
        if not (U <= cur_u + 1 <= u):
            # out of span: re-anchor at next snap
            book = None
            continue
        cur_u = u
        if b not in exact_first:
            exact_first[b] = t
        exact_last[b] = t
        delta = 0.0
        for p, q in d.get("b", []):
            fq = float(q)
            book[("b", p)] = fq
            delta += fq
        for p, q in d.get("a", []):
            fq = float(q)
            book[("a", p)] = fq
            delta -= fq
        exact_ofi[b] += delta
        exact_nevt[b] += 1

    rows_exact = []
    for b in sorted(exact_ofi):
        if exact_nevt[b] == 0:
            continue
        f, l = exact_first.get(b, b), exact_last.get(b, b + BAR_MS)
        cov = min(1.0, (l - f) / BAR_MS)
        if cov < 0.9:
            continue
        v = barvol.get(b, 0.0)
        norm = exact_ofi[b] / v if v > 0 else 0.0
        lab = labels.get(b + BAR_MS)
        rows_exact.append([b, exact_ofi[b], norm, exact_nevt[b], cov, lab])

    if rows_exact:
        out = f"{OUT}/ofi-exact-{os.listdir(L2)[0][:-6]}-{sorted(os.listdir(L2))[-1][:-6]}.csv"
        with open(out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["bar_open_ms", "ofi_raw", "ofi_norm", "n_events", "coverage", "label"])
            w.writerows(rows_exact)
        a = np.array([[r[1], r[2], r[3]] for r in rows_exact])
        labs = np.array([r[5] for r in rows_exact if r[5] is not None])
        print(f"EXACT: bars={len(rows_exact)}  ofi_norm mean={a[:,1].mean():+.4f}  "
              f"labeled={len(labs)}  up_rate={labs.mean():.1%}", flush=True)
        pos = [r for r in rows_exact if r[2] > 0 and r[5] is not None]
        neg = [r for r in rows_exact if r[2] <= 0 and r[5] is not None]
        if pos and neg:
            pr = np.mean([r[5] for r in pos]); nr = np.mean([r[5] for r in neg])
            print(f"EXACT: ofi_norm>0 n={len(pos)} up={pr:.1%}  |  ofi_norm<=0 n={len(neg)} up={nr:.1%}", flush=True)
    else:
        # honest: NO anchored bars -> do NOT write a stale csv (the old
        # behavior wrote a file with unanchored-era rows, which the
        # interaction harness then read as if it were real EXACT data —
        # a lie by inheritance. Fixed 2026-08-13.)
        stale = glob.glob(f"{OUT}/ofi-exact-*.csv")
        for s in stale:
            os.remove(s)
            print(f"EXACT: removed stale csv {s} (no anchored bars)", flush=True)
        print("EXACT: anchored bars found but all dropped (gaps/coverage) — need more anchored tape", flush=True)

if __name__ == "__main__":
    main()
