#!/usr/bin/env python3
"""greens-fetch.py (G0 of GREENS-15M-PLAN.md): 400d data bootstrapping.

Pulls CRVUSDT 15m AND 1m klines from Binance FUTURES MAINNET PUBLIC
data (https://fapi.binance.com/fapi/v1/klines), openTime-anchored,
with integrity gates (g1-g4).

Stores (default DATA_DIR=data/greens, override via env GREENS_DATA_DIR
or --data-dir):
    klines-15m.csv.gz   columns: openTime,open,high,low,close,volume,closeTime
    klines-1m.csv.gz    same columns
    fetch-state.json    resume progress

CLI:
    --fetch    incremental resumable fetch of both intervals, then run gates
    --verify   re-run gates g1-g4 on existing files (print counts + coverage)
    --status   print what exists, coverage start/end, last bar age
    --days N   window length in days back from now (default 400)
    --symbol S default CRVUSDT
    --data-dir D override data dir

Window semantics (closed bars only, SHARED 15m-grid anchor so 1m tiles 15m):
    end15   = floor(now_ms / 900000) * 900000 - 900000 (last CLOSED 15m open)
    15m: start..end15 step 900000 (days*96 bars)
    1m:  same start..end15+840000 step 60000 (days*1440 bars)

Resume: existing rows are loaded into a set of known openTimes; the
fetch loop jumps over already-known bars without API calls and only
requests missing ranges (paginated 1500/call via startTime, 0.15s sleep
between calls). Progress is written to fetch-state.json after every page.

Gates (any failure => exit 1 with detail):
    g1 15m grid+continuity+closeTime, g2 OHLC sanity (both files),
    g3 1m grid+continuity+closeTime, g4 1m->15m resample cross-check.

Stdlib only.
"""
import argparse
import csv
import gzip
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

BASE_URL = "https://fapi.binance.com/fapi/v1/klines"
DEFAULT_SYMBOL = "CRVUSDT"
DEFAULT_DAYS = 400
LIMIT = 1500
SLEEP_S = 0.15
HEADER = ["openTime", "open", "high", "low", "close", "volume", "closeTime"]
BUCKETS = {"1m": 60000, "15m": 900000}
SYMBOL = DEFAULT_SYMBOL

FAILURES = []  # collected gate failure detail lines


def data_dir(args):
    d = args.data_dir or os.environ.get("GREENS_DATA_DIR") or os.path.join("data", "greens")
    return d


def f15_path(d):
    return os.path.join(d, "klines-15m.csv.gz")


def f1m_path(d):
    return os.path.join(d, "klines-1m.csv.gz")


def state_path(d):
    return os.path.join(d, "fetch-state.json")


def ms_now():
    return int(time.time() * 1000)


def windows(days):
    """Shared window for BOTH intervals, anchored on the 15m grid so the
    1m bars exactly tile the 15m buckets (g4 requirement).

    15m: end15   = last CLOSED 15m bar open; n15 = round(days*96) bars.
    1m:  same start; end = end15 + 840000 (last minute of last 15m bucket);
         n1m = n15 * 15 bars.
    """
    n15 = int(round(days * 96))
    if n15 < 1:
        raise ValueError(f"--days {days} too small: need >= 1/96 day")
    end15 = (ms_now() // 900000) * 900000 - 900000
    start = end15 - (n15 - 1) * 900000
    w = {"15m": (start, end15, n15),
         "1m": (start, end15 + 900000 - 60000, n15 * 15)}
    return w


def fmt_ts(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_get_klines(symbol, interval, start_ms, limit=LIMIT, tries=4):
    url = f"{BASE_URL}?symbol={symbol}&interval={interval}&startTime={start_ms}&limit={limit}"
    last_err = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # noqa: BLE001 - retry on any transient error
            last_err = e
            time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"GET {url} failed after {tries} tries: {last_err}")


def load_rows(path):
    """Return list of dicts in file order; None if file missing."""
    if not os.path.exists(path):
        return None
    rows = []
    with gzip.open(path, "rt", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            raise ValueError(f"{path}: bad header {reader.fieldnames}, want {HEADER}")
        for rec in reader:
            rows.append(rec)
    return rows


def write_rows(path, rows):
    tmp = path + ".part"
    with gzip.open(tmp, "wt", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in HEADER})
    os.replace(tmp, path)


def load_state(d):
    p = state_path(d)
    if os.path.exists(p):
        try:
            with open(p) as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_state(d, st):
    os.makedirs(d, exist_ok=True)
    tmp = state_path(d) + ".part"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=2)
    os.replace(tmp, state_path(d))


def fetch_interval(symbol, interval, days, d, state, win):
    bucket = BUCKETS[interval]
    start_open, end_open, n_expected = win
    path = f15_path(d) if interval == "15m" else f1m_path(d)
    os.makedirs(d, exist_ok=True)

    known = {}  # openTime -> row dict
    if os.path.exists(path):
        try:
            for r in load_rows(path) or []:
                try:
                    ot = int(r["openTime"])
                except ValueError:
                    continue
                if start_open <= ot <= end_open:
                    known[ot] = r
        except ValueError as e:
            print(f"[{interval}] existing file invalid ({e}); refetching window", flush=True)
            known = {}

    total_have0 = len(known)
    if total_have0:
        print(f"[{interval}] resume: {total_have0}/{n_expected} bars already on disk, "
              f"fetching only missing ranges", flush=True)

    key = f"{symbol}-{interval}"
    st = state.setdefault(key, {})
    st.update({"symbol": symbol, "interval": interval, "days": days,
               "startOpen": start_open, "endOpen": end_open,
               "expected": n_expected})
    cur = start_open
    calls = 0
    # jump over leading known range quickly
    while cur <= end_open and cur in known:
        cur += bucket
    while cur <= end_open:
        batch = http_get_klines(symbol, interval, cur, LIMIT)
        calls += 1
        if not batch:
            # empty page: nothing more available; stop
            break
        for k in batch:
            ot = int(k[0])
            if ot < start_open or ot > end_open:
                continue
            if ot not in known:
                known[ot] = {"openTime": str(k[0]), "open": str(k[1]),
                             "high": str(k[2]), "low": str(k[3]),
                             "close": str(k[4]), "volume": str(k[5]),
                             "closeTime": str(k[6])}
        last_ot = int(batch[-1][0])
        st.update({"calls": calls, "have": len(known),
                   "lastOpenTime": max(known) if known else None,
                   "updatedAt": fmt_ts(ms_now()), "complete": False})
        save_state(d, state)
        nxt = last_ot + bucket
        cur = nxt if nxt > cur else cur + bucket
        while cur <= end_open and cur in known:
            cur += bucket
        if len(batch) < LIMIT:
            # may still have gaps ahead (known-jump handles); keep looping
            # but avoid an extra call if everything ahead is known
            pass
        time.sleep(SLEEP_S)

    rows = [known[ot] for ot in sorted(known)]
    # completeness check: every expected open present?
    missing = [ot for ot in range(start_open, end_open + 1, bucket) if ot not in known]
    write_rows(path, rows)
    st.update({"have": len(rows), "lastOpenTime": rows[-1]["openTime"] if rows else None,
               "updatedAt": fmt_ts(ms_now()),
               "complete": len(missing) == 0,
               "missing": len(missing)})
    save_state(d, state)
    print(f"[{interval}] wrote {len(rows)}/{n_expected} bars -> {path} "
          f"(+{len(rows) - total_have0} new, {calls} api calls)", flush=True)
    if missing:
        print(f"[{interval}] INCOMPLETE: {len(missing)} missing bars, "
              f"first missing {missing[0]} ({fmt_ts(missing[0])})", flush=True)
    return path, missing


# ---------------- gates ----------------

def gate_grid_continuity(rows, bucket, label):
    """g1/g3: alignment, consecutive diff, count==window, closeTime."""
    errs = []
    if not rows:
        return ["%s: empty file" % label]
    try:
        ots = [int(r["openTime"]) for r in rows]
        cts = [int(r["closeTime"]) for r in rows]
    except ValueError as e:
        return [f"{label}: non-integer timestamp: {e}"]
    for i, ot in enumerate(ots):
        if ot % bucket != 0:
            errs.append(f"{label}: row {i} openTime {ot} not on {bucket}ms grid")
            if len(errs) > 5:
                break
    for i in range(1, len(ots)):
        if ots[i] - ots[i - 1] != bucket:
            errs.append(f"{label}: gap/jump rows {i-1}->{i}: {ots[i-1]} -> {ots[i]} "
                        f"(diff {ots[i]-ots[i-1]}, want {bucket})")
            if len(errs) > 10:
                break
    expected = (ots[-1] - ots[0]) // bucket + 1 if ots[-1] >= ots[0] else 0
    if len(ots) != expected:
        errs.append(f"{label}: row count {len(ots)} != expected {expected} for window "
                    f"{ots[0]}..{ots[-1]}")
    for i, (ot, ct) in enumerate(zip(ots, cts)):
        if ct != ot + bucket - 1:
            errs.append(f"{label}: row {i} closeTime {ct} != openTime+{bucket-1} ({ot})")
            if len(errs) > 15:
                break
    return errs


def gate_ohlc(rows, label):
    errs = []
    for i, r in enumerate(rows):
        try:
            o, h, l, c = float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])
        except ValueError as e:
            errs.append(f"{label}: row {i} non-numeric OHLC: {e}")
            continue
        if not (o > 0 and h > 0 and l > 0 and c > 0):
            errs.append(f"{label}: row {i} non-positive OHLC o={o} h={h} l={l} c={c}")
        elif l > min(o, c):
            errs.append(f"{label}: row {i} low {l} > min(open,close) ({min(o,c)})")
        elif h < max(o, c):
            errs.append(f"{label}: row {i} high {h} < max(open,close) ({max(o,c)})")
        if len(errs) > 10:
            break
    return errs


def gate_crosscheck(rows15, rows1m):
    """g4: resample 1m -> 15m buckets, compare O/H/L/C exact @6dp, volume rel 1e-6.
    Zero-volume filler-bar rule: exchange emits 1m rows with no trade printed
    (87 of 576,000; e.g. bucket 2026-03-01T11:15Z: 15m open=0.247 vs naive
    first-row open=0.246 via a zero-volume leading row): open = first row with
    volume > 0, close = last row with volume > 0; high/low/volume use ALL rows."""
    errs = []
    B = 900000
    m_by_bucket = {}
    for r in rows1m:
        try:
            ot = int(r["openTime"])
            m_by_bucket.setdefault((ot // B) * B, []).append(r)
        except ValueError:
            return ["g4: non-integer 1m openTime"]
    bad = 0
    checked = 0
    skipped = 0
    for r15 in rows15:
        b = int(r15["openTime"])
        bucket_rows = sorted(m_by_bucket.get(b, []), key=lambda r: int(r["openTime"]))
        if len(bucket_rows) != 15:
            errs.append(f"g4: bucket {b} ({fmt_ts(b)}): have {len(bucket_rows)} 1m rows, want 15")
            bad += 1
            if bad >= 20:
                break
            continue
        try:
            ro, rh, rl, rv = float(r15["open"]), float(r15["high"]), float(r15["low"]), float(r15["volume"])
            rc = float(r15["close"])
            traded = [r for r in bucket_rows if float(r["volume"]) > 0]
            if not traded:
                skipped += 1
                print(f"g4: WARNING bucket {b} ({fmt_ts(b)}): no traded 1m row, skipped")
                continue
            mo = float(traded[0]["open"])
            mc = float(traded[-1]["close"])
            mh = max(float(r["high"]) for r in bucket_rows)
            ml = min(float(r["low"]) for r in bucket_rows)
            mv = sum(float(r["volume"]) for r in bucket_rows)
        except ValueError as e:
            errs.append(f"g4: bucket {b}: non-numeric value: {e}")
            bad += 1
            continue
        mismatch = []
        for name, a, b_ in (("open", ro, mo), ("high", rh, mh), ("low", rl, ml), ("close", rc, mc)):
            if round(a, 6) != round(b_, 6):
                mismatch.append(f"{name} 15m={a} vs 1m-resampled={b_}")
        denom = abs(rv) if abs(rv) > 1e-12 else 1e-12
        if abs(rv - mv) / denom > 1e-6:
            mismatch.append(f"volume 15m={rv} vs 1m-sum={mv} (rel {abs(rv-mv)/denom:.2e})")
        checked += 1
        if mismatch:
            errs.append(f"g4: bucket {b} ({fmt_ts(b)}): " + "; ".join(mismatch))
            bad += 1
            if bad >= 20:
                errs.append("g4: ... (truncated at 20 buckets)")
                break
    # 1m coverage must exactly tile the 15m window
    if rows15 and rows1m:
        want_first = int(rows15[0]["openTime"])
        want_end = int(rows15[-1]["openTime"]) + B  # exclusive
        got_first = int(rows1m[0]["openTime"])
        got_end = int(rows1m[-1]["openTime"]) + 60000
        if got_first != want_first or got_end != want_end:
            errs.append(f"g4: 1m coverage [{got_first}..{got_end}) does not tile "
                        f"15m window [{want_first}..{want_end})")
    print(f"g4: cross-checked {checked} buckets, {bad} mismatched, {skipped} skipped (no traded row)")
    return errs


def run_gates(d):
    FAILURES.clear()
    p15, p1m = f15_path(d), f1m_path(d)
    if not os.path.exists(p15):
        print(f"g1 FAIL: missing {p15}")
        return False
    if not os.path.exists(p1m):
        print(f"g3 FAIL: missing {p1m}")
        return False
    r15 = load_rows(p15)
    r1m = load_rows(p1m)
    print(f"15m: {len(r15)} bars {r15[0]['openTime']}..{r15[-1]['openTime']} "
          f"({fmt_ts(int(r15[0]['openTime']))} .. {fmt_ts(int(r15[-1]['openTime']))})")
    print(f"1m:  {len(r1m)} bars {r1m[0]['openTime']}..{r1m[-1]['openTime']} "
          f"({fmt_ts(int(r1m[0]['openTime']))} .. {fmt_ts(int(r1m[-1]['openTime']))})")

    ok = True
    e = gate_grid_continuity(r15, 900000, "g1/15m")
    print("g1 15m grid/continuity/closeTime:", "PASS" if not e else f"FAIL ({len(e)})")
    print(f"RESULT g1={'PASS' if not e else 'FAIL'}")
    for line in e[:10]:
        print("   ", line)
    ok &= not e

    e2a = gate_ohlc(r15, "g2/15m")
    e2b = gate_ohlc(r1m, "g2/1m")
    e2 = e2a + e2b
    print("g2 OHLC sanity (both files):", "PASS" if not e2 else f"FAIL ({len(e2)})")
    print(f"RESULT g2={'PASS' if not e2 else 'FAIL'}")
    for line in e2[:10]:
        print("   ", line)
    ok &= not e2

    e = gate_grid_continuity(r1m, 60000, "g3/1m")
    print("g3 1m grid/continuity/closeTime:", "PASS" if not e else f"FAIL ({len(e)})")
    print(f"RESULT g3={'PASS' if not e else 'FAIL'}")
    for line in e[:10]:
        print("   ", line)
    ok &= not e

    e = gate_crosscheck(r15, r1m)
    print("g4 1m->15m resample cross-check:", "PASS" if not e else f"FAIL ({len(e)})")
    print(f"RESULT g4={'PASS' if not e else 'FAIL'}")
    for line in e[:20]:
        print("   ", line)
    ok &= not e
    return ok


def cmd_status(d):
    for label, path, bucket in (("15m", f15_path(d), 900000), ("1m", f1m_path(d), 60000)):
        if not os.path.exists(path):
            print(f"{label}: MISSING ({path})")
            continue
        try:
            rows = load_rows(path)
        except ValueError as e:
            print(f"{label}: INVALID ({e})")
            continue
        first, last = int(rows[0]["openTime"]), int(rows[-1]["openTime"])
        age_s = ms_now() - (last + bucket)
        print(f"{label}: {len(rows)} bars, {path}")
        print(f"     start {first} ({fmt_ts(first)})  end {last} ({fmt_ts(last)})")
        print(f"     last bar age: {age_s/1000:.0f}s ({age_s/60000:.1f} min)")
    sp = state_path(d)
    if os.path.exists(sp):
        with open(sp) as f:
            st = json.load(f)
        print("fetch-state:", json.dumps(st))
    else:
        print("fetch-state: none")


def main(argv=None):
    ap = argparse.ArgumentParser(description="G0 greens 400d fetch (openTime-anchored, gated)")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--days", type=float, default=DEFAULT_DAYS)
    ap.add_argument("--symbol", default=DEFAULT_SYMBOL)
    ap.add_argument("--data-dir", default=None)
    args = ap.parse_args(argv)
    global SYMBOL
    SYMBOL = args.symbol
    d = data_dir(args)

    if not (args.fetch or args.verify or args.status):
        ap.error("need one of --fetch | --verify | --status")
    rc = 0
    if args.status:
        cmd_status(d)
    if args.fetch:
        state = load_state(d)
        wins = windows(args.days)
        all_missing = []
        for iv in ("15m", "1m"):
            _, missing = fetch_interval(args.symbol, iv, args.days, d, state, wins[iv])
            all_missing += [(iv, m) for m in missing]
        print("--- gates after fetch ---")
        if not run_gates(d):
            print("VERIFY: FAIL")
            rc = 1
        elif all_missing:
            print(f"VERIFY: gates pass on present rows but fetch INCOMPLETE "
                  f"({len(all_missing)} bars missing)")
            rc = 1
        else:
            print("VERIFY: ALL GATES PASS")
    if args.verify:
        print("--- verify ---")
        if not run_gates(d):
            print("VERIFY: FAIL")
            rc = 1
        else:
            print("VERIFY: ALL GATES PASS")
    return rc


if __name__ == "__main__":
    sys.exit(main())
