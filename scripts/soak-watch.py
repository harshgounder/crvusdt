#!/usr/bin/env python3
"""Stage D soak watcher (task b8 of FIX9-K-REFINED-SPEC.md, section 3 STAGE D).

24h zero-unrequested-POST assertion for the live loop. A cron job runs this
periodically; this script only checks and prints. READ-ONLY on data/paper/.

  python scripts/soak-watch.py [--hours N] [--status] [--self-test]

Checks (soak window = tick-log records with ts >= now-hours, and -- by the
task brief -- only ts >= INCIDENT_CUTOFF_MS counts for violations):
  - every connector POST line in the window is AUTHORIZED:
      delta POST      <- a BASE ENTRY/EXIT book event in [-15min, +2min]
                         of the tick record, at most ONE delta per event
      correction POST <- qty <= 6000 and NO BASE event within +/-2min
      any other 'Placing' line -> VIOLATION (unrequested POST class)
  - flags (NOTEs, exit stays 0): HALT lines, API-error lines, exit-7 busy
    records, rc!=0 (non-7) records, tick-log gaps (>20min) / sparse coverage.
  - incident-era records (ts < INCIDENT_CUTOFF_MS = 06:00 UTC 09-05) are
    HISTORICAL: counted as 'SOAK NOTE: N historical incident-era POSTs
    (pre-07:00 UTC)', never violations.

Exit 0 = SOAK OK (+ optional NOTEs); exit 1 = SOAK VIOLATION lines.
Output is kept short (<1KB) for telegram delivery.
"""

import argparse
import json
import os
import re
import sys
import time

REPO = "/home/liebert511/crvusdt"
DEFAULT_DATA_DIR = os.path.join(REPO, "data", "paper")

# 06:00 UTC 2026-09-05: incident-era / soak-era boundary (task brief).
INCIDENT_CUTOFF_MS = 1788588000000

NOTIONAL = 100.0
CORR_MAX_QTY = 6000.0
DELTA_LOOKBACK_MS = 15 * 60 * 1000
DELTA_LOOKAHEAD_MS = 2 * 60 * 1000
CORR_EXCL_MS = 2 * 60 * 1000
GAP_MS = 20 * 60 * 1000
COVERAGE_PER_HOUR = 6.0  # cron every 10 min -> ~1 tick record per 10 min

DELTA_RE = re.compile(
    r"Placing delta order:\s*(BUY|SELL)\s*([\d.]+)\s*@\s*([\d.]+)")
CORR_RE = re.compile(
    r"Placing (?:reduce-only )?correction:\s*(BUY|SELL)\s*([\d.]+)\s*@\s*([\d.]+)")
HALT_RE = re.compile(r"HALT", re.IGNORECASE)
APIERR_RE = re.compile(r"api[\s_\-]?error", re.IGNORECASE)
BUSY_RE = re.compile(r"connector busy|exit 7 busy", re.IGNORECASE)


def data_dir():
    d = os.environ.get("SOAK_DATA_DIR", "")
    if d:
        return d
    return DEFAULT_DATA_DIR


def load_jsonl(path):
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if ln:
                    try:
                        rows.append(json.loads(ln))
                    except json.JSONDecodeError:
                        continue
    except FileNotFoundError:
        pass
    return rows


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def fmt_ts(ms):
    return time.strftime("%H:%M", time.gmtime(ms / 1000.0))


def check(data_dir_path, hours, status_tail=False):
    """Run all checks. Returns (exit_code, [output lines])."""
    notes = []
    violations = []
    tick_recs = load_jsonl(os.path.join(data_dir_path, "tick-log.jsonl"))
    book_rows = load_jsonl(os.path.join(data_dir_path, "paper-book.jsonl"))
    state = load_json(os.path.join(data_dir_path, "state.json"))
    conn = load_json(os.path.join(data_dir_path, "connector-state.json"))

    tick_recs = [r for r in tick_recs
                 if isinstance(r, dict) and isinstance(r.get("ts"), int)]
    tick_recs.sort(key=lambda r: r["ts"])

    wall_now = int(time.time() * 1000)
    latest = max([r["ts"] for r in tick_recs]) if tick_recs else wall_now
    now = max(wall_now, latest)

    if status_tail:
        window = tick_recs[-1:] if tick_recs else []
        label = "status(tail)"
    else:
        window = [r for r in tick_recs if r["ts"] >= now - hours * 3600 * 1000]
        label = "%dg" % hours if hours == int(hours) else "%gh" % hours

    # BASE book events sorted by ts (net +1 ENTRY / -1 EXIT from 0).
    base = sorted(
        [r for r in book_rows
         if isinstance(r, dict) and r.get("variant") == "BASE"
         and r.get("event") in ("ENTRY", "EXIT")
         and isinstance(r.get("ts"), int)],
        key=lambda r: r["ts"])
    book_net = 0
    for r in base:
        book_net += 1 if r["event"] == "ENTRY" else -1
    base_ts = [r["ts"] for r in base]

    # Terminal truth cross-check (state.json positions as terminal truth).
    last_net = conn.get("last_net", None)
    if last_net is not None and last_net != book_net:
        notes.append("SOAK NOTE: book net %d != connector last_net %s" % (
            book_net, last_net))

    # Split window into historical (pre-cutoff) vs soak records.
    hist_posts = 0
    soak = [r for r in window if r["ts"] >= INCIDENT_CUTOFF_MS]
    for r in window:
        if r["ts"] < INCIDENT_CUTOFF_MS:
            for ln in (r.get("lines") or []):
                if "Placing " in ln:
                    hist_posts += 1
    if hist_posts:
        notes.append("SOAK NOTE: %d historical incident-era POSTs "
                     "(pre-07:00 UTC)" % hist_posts)

    # POST authorization over soak records.
    n_delta = 0
    n_corr = 0
    consumed = set()  # base indices already authorizing a delta POST

    def nearest_base(ts, lo, hi):
        best = None
        for i, bts in enumerate(base_ts):
            if lo <= bts <= hi and i not in consumed:
                if best is None or abs(bts - ts) < abs(base_ts[best] - ts):
                    best = i
        return best

    def any_base(ts, span):
        return any(abs(bts - ts) <= span for bts in base_ts)

    for r in soak:
        rts = r["ts"]
        for ln in (r.get("lines") or []):
            if "Placing " not in ln:
                continue
            m = DELTA_RE.search(ln)
            if m:
                n_delta += 1
                side, qty, price = m.group(1), float(m.group(2)), float(m.group(3))
                exp = abs(NOTIONAL / price) if price > 0 else 0.0
                i = nearest_base(rts, rts - DELTA_LOOKBACK_MS,
                                 rts + DELTA_LOOKAHEAD_MS)
                if i is None:
                    violations.append(
                        "%s unrequested delta POST (no BASE event -15/+2min): %s"
                        % (fmt_ts(rts), ln.strip()[:120]))
                else:
                    consumed.add(i)
                    # Second delta POST consuming nothing -> caught above;
                    # qty sanity is informational only.
                    _ = (side, qty, exp)
                continue
            m = CORR_RE.search(ln)
            if m:
                n_corr += 1
                qty = float(m.group(2))
                if qty > CORR_MAX_QTY:
                    violations.append(
                        "%s oversize correction POST (qty %s > 6000): %s"
                        % (fmt_ts(rts), m.group(2), ln.strip()[:120]))
                elif any_base(rts, CORR_EXCL_MS):
                    violations.append(
                        "%s correction POST with concurrent BASE transition "
                        "(should be delta): %s"
                        % (fmt_ts(rts), ln.strip()[:120]))
                continue
            violations.append("%s unknown Placing line (unrequested POST): %s"
                              % (fmt_ts(rts), ln.strip()[:120]))

    # Flags (NOTEs only).
    n_halt = sum(1 for r in soak
                 for ln in (r.get("lines") or []) if HALT_RE.search(ln))
    if n_halt:
        notes.append("SOAK NOTE: %d halted-tick records" % n_halt)
    n_apierr = sum(1 for r in soak
                   for ln in (r.get("lines") or [])
                   if APIERR_RE.search(ln) and not HALT_RE.search(ln))
    if n_apierr:
        notes.append("SOAK NOTE: %d API-error lines" % n_apierr)
    busy_ts = [r["ts"] for r in soak
               if r.get("rc") == 7
               or any(BUSY_RE.search(ln) for ln in (r.get("lines") or []))]
    if busy_ts:
        clash = any(b - a <= 60 * 60 * 1000
                    for a, b in zip(busy_ts, busy_ts[1:]))
        if clash and len(busy_ts) > 1:
            notes.append("SOAK NOTE: repeated exit-7 busy x%d "
                         "(lock contention, benign)" % len(busy_ts))
        else:
            notes.append("SOAK NOTE: %d exit-7 busy record%s "
                         "(benign lock contention)" % (
                             len(busy_ts), "" if len(busy_ts) == 1 else "s"))
    bad_rc = [r for r in soak
              if isinstance(r.get("rc"), int) and r.get("rc") not in (0, 7)]
    if bad_rc:
        notes.append("SOAK NOTE: rc!=0 x%d (first %s rc=%s)" % (
            len(bad_rc), fmt_ts(bad_rc[0]["ts"]), bad_rc[0]["rc"]))

    if not status_tail and soak:
        sts = sorted(r["ts"] for r in soak)
        gaps = []
        for a, b in zip(sts, sts[1:]):
            if b - a > GAP_MS:
                gaps.append((a, b))
        if gaps:
            shown = ", ".join("%s->%s (%dmin)" % (
                fmt_ts(a), fmt_ts(b), round((b - a) / 60000.0))
                for a, b in gaps[:3])
            if len(gaps) > 3:
                shown += " +%d more" % (len(gaps) - 3)
            notes.append("SOAK NOTE: tick-log gaps: %s" % shown)
        expected = hours * COVERAGE_PER_HOUR
        if expected > 0 and len(soak) < 0.6 * expected:
            notes.append("SOAK NOTE: tick-log sparse %d/%d records (%d%%)" % (
                len(soak), int(expected),
                round(100.0 * len(soak) / expected)))
    if not status_tail and not soak:
        notes.append("SOAK NOTE: empty soak window (no tick-log records)")

    # Position for the summary: connector last_confirmed_qty (0.0 = FLAT).
    pos = None
    try:
        pos = float(conn.get("last_confirmed_qty", 0.0))
    except (TypeError, ValueError):
        pos = 0.0
    n_post = n_delta + n_corr
    out = []
    if violations:
        out.append("SOAK VIOLATION: %s, %d records, %d POSTs" % (
            label, len(soak), n_post))
        for v in violations[:10]:
            out.append("SOAK VIOLATION: " + v)
        if len(violations) > 10:
            out.append("SOAK VIOLATION: +%d more" % (len(violations) - 10))
        for n in notes[:4]:
            out.append(n)
        code = 1
    else:
        out.append("SOAK OK: %s, %d records, %d POSTs "
                   "(%d delta, %d correction), book net %d, position %s" % (
                       label, len(soak), n_post, n_delta, n_corr,
                       book_net, pos))
        out.extend(notes[:6])
        code = 0
    # Telegram budget: keep it short.
    total = "\n".join(out)
    if len(total) > 1000:
        total = total[:1000]
    return code, total.split("\n")


def run_self_test():
    import shutil
    import tempfile
    global INCIDENT_CUTOFF_MS
    INCIDENT_CUTOFF_MS = 0  # synthetic ts are wall-clock; keep them in soak
    sandbox = os.path.join(REPO, "scripts", "replay-sandbox", "soak-selftest")
    shutil.rmtree(sandbox, ignore_errors=True)
    os.makedirs(sandbox, exist_ok=True)
    fails = 0

    def setup(ticks, book):
        for p in ("tick-log.jsonl", "paper-book.jsonl"):
            try:
                os.remove(os.path.join(sandbox, p))
            except FileNotFoundError:
                pass
        with open(os.path.join(sandbox, "tick-log.jsonl"), "w",
                  encoding="utf-8") as f:
            for t in ticks:
                f.write(json.dumps(t) + "\n")
        with open(os.path.join(sandbox, "paper-book.jsonl"), "w",
                  encoding="utf-8") as f:
            for b in book:
                f.write(json.dumps(b) + "\n")
        net = sum(1 if b.get("event") == "ENTRY" else -1 for b in book)
        with open(os.path.join(sandbox, "state.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"last_ts": int(time.time() * 1000),
                       "positions": {}, "schema": 2}, f)
        with open(os.path.join(sandbox, "connector-state.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"last_book_line": len(book),
                       "last_bar_ts": int(time.time() * 1000),
                       "last_net": net, "filters": {},
                       "placed_orders": [], "consec_errors": 0,
                       "last_confirmed_qty": 0.0,
                       "seen_trade_ids": {}}, f)

    def tick(ts, lines, rc=0):
        return {"ts": ts, "mode": "tick", "lines": lines, "rc": rc}

    def entry(ts):
        return {"ts": ts, "strategy": "wr14", "variant": "BASE",
                "event": "ENTRY", "side": "LONG", "price": 0.3515}

    try:
        base = int(time.time() * 1000)
        m = 60 * 1000

        # s1: authorized delta POST after a BASE ENTRY -> OK.
        setup([tick(base - 4 * m, ["Placing delta order: BUY 560.0 @ 0.3515 "
                                   "(price source: book)"])],
              [entry(base - 5 * m)])
        code, out = check(sandbox, 1)
        if code == 0 and any(l.startswith("SOAK OK") for l in out):
            print("PASS s1 authorized delta -> OK")
        else:
            fails += 1
            print("FAIL s1: code=%s out=%r" % (code, out))

        # s2: delta POST with NO book event -> VIOLATION exit 1.
        setup([tick(base - 4 * m, ["Placing delta order: BUY 560.0 @ 0.3515 "
                                   "(price source: book)"])], [])
        code, out = check(sandbox, 1)
        if code == 1 and any("SOAK VIOLATION" in l for l in out):
            print("PASS s2 orphan delta -> VIOLATION")
        else:
            fails += 1
            print("FAIL s2: code=%s out=%r" % (code, out))

        # s3: exit-7 busy pair 1 min apart -> NOTE, not violation.
        setup([tick(base - 2 * m, ["connector busy: another run_live holds "
                                   "the lock (TOCTOU guard fix9-m)"], rc=7),
               tick(base - 1 * m, ["connector busy: another run_live holds "
                                   "the lock (TOCTOU guard fix9-m)"], rc=7)],
              [])
        code, out = check(sandbox, 1)
        if code == 0 and any("busy" in l for l in out):
            print("PASS s3 busy pair -> NOTE, exit 0")
        else:
            fails += 1
            print("FAIL s3: code=%s out=%r" % (code, out))

        # s4: 3h gap -> NOTE (gaps), not violation.
        setup([tick(base - 180 * m, ["idle tick"]), tick(base, ["idle tick"])],
              [])
        code, out = check(sandbox, 4)
        if code == 0 and any("gap" in l for l in out):
            print("PASS s4 3h gap -> NOTE, exit 0")
        else:
            fails += 1
            print("FAIL s4: code=%s out=%r" % (code, out))

        # s5: correction POST without book event -> OK (authorized class).
        setup([tick(base - 4 * m, ["Placing reduce-only correction: SELL "
                                   "500.0 @ 0.35 (price source: book)"])],
              [])
        code, out = check(sandbox, 1)
        if code == 0 and any(l.startswith("SOAK OK") for l in out):
            print("PASS s5 drift correction -> OK")
        else:
            fails += 1
            print("FAIL s5: code=%s out=%r" % (code, out))
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)

    if fails:
        print("%d self-test(s) FAILED" % fails)
        return 1
    print("ALL SOAK-WATCH SELF-TESTS PASSED")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage D soak watcher")
    ap.add_argument("--hours", type=float, default=24.0)
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return run_self_test()
    code, out = check(data_dir(), args.hours, status_tail=args.status)
    for ln in out:
        print(ln)
    return code


if __name__ == "__main__":
    sys.exit(main())
