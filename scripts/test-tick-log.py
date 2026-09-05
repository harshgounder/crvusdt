#!/usr/bin/env python3
"""fix9-l TDD test: PERSIST ALL CONNECTOR OUTPUT PER TICK.

Runs scripts/paper-tick.sh against stub engine/connector commands in the
sandbox (scripts/replay-sandbox/ticklog/) via the PAPER_TICK_* env hooks --
the real connector/engine scripts are never touched -- and asserts:

  t1 failing connector (prints 'APIError HTTP 429: ...', exit 3) ->
     tick-log.jsonl gains one record with the error line and rc=3, even
     though the wrapper swallows the exit code into its cron summary.
  t2 rotation: a pre-existing >5MB tick-log is moved to tick-log.jsonl.1
     (overwrite) and a fresh log is started.
  t3 normal capture: exactly 1 record holding the connector summary line,
     rc=0, and cron-visible stdout still begins with PAPER TICK SUMMARY
     (engine summary line intact).

Usage: .venv/bin/python scripts/test-tick-log.py
Exit 0 on all-pass, 1 with FAIL lines otherwise.
"""

import json
import os
import shutil
import stat
import subprocess
import sys

REPO = "/home/liebert511/crvusdt"
WRAPPER = os.path.join(REPO, "scripts", "paper-tick.sh")
SANDBOX = os.path.join(REPO, "scripts", "replay-sandbox", "ticklog")

FAIL_LINE = "APIError HTTP 429: rate limit exceeded (stub incident replay)"
FAKE_ENGINE_IDLE = "engine-ok new_bars_processed=0 signals_fired=0 trades_closed=0 book_entries_created=0"
FAKE_ENGINE_BUSY = "engine-ok new_bars_processed=1 signals_fired=0 trades_closed=0 book_entries_created=0"
FAKE_DELTA_LINE = "Placing delta order STUB BUY 100 CRV @ 0.35"


def write_stub(path, body):
    with open(path, "w", encoding="utf-8") as f:
        f.write("#!/usr/bin/env bash\n" + body + "\n")
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def run_wrapper(engine_body, conn_body, log_path):
    eng = os.path.join(SANDBOX, "stub-engine.sh")
    conn = os.path.join(SANDBOX, "stub-conn.sh")
    write_stub(eng, engine_body)
    write_stub(conn, conn_body)
    env = dict(os.environ)
    env["PAPER_TICK_ENGINE_CMD"] = eng
    env["PAPER_TICK_CONN_CMD"] = conn
    env["PAPER_TICK_LOG"] = log_path
    p = subprocess.run(["bash", WRAPPER], cwd=REPO, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, timeout=120)
    return p


def read_records(log_path):
    with open(log_path, encoding="utf-8") as f:
        rows = [ln for ln in f.read().splitlines() if ln.strip()]
    return [json.loads(r) for r in rows]


def check_record_shape(rec):
    assert isinstance(rec["ts"], int) and rec["ts"] > 0, "ts must be unix ms int"
    assert rec["mode"] == "tick", "mode must be 'tick'"
    assert isinstance(rec["lines"], list) and all(isinstance(x, str) for x in rec["lines"]), \
        "lines must be list[str]"
    assert isinstance(rec["rc"], int), "rc must be int"


def t1_failing_connector():
    log = os.path.join(SANDBOX, "t1-tick-log.jsonl")
    if os.path.exists(log):
        os.remove(log)
    p = run_wrapper(
        "printf '%s\\n' '%s'" % (FAKE_ENGINE_IDLE, FAKE_ENGINE_IDLE),
        "printf '%%s\\n' '%s'; exit 3" % FAIL_LINE,
        log,
    )
    recs = read_records(log)
    assert len(recs) == 1, "t1: expected exactly 1 record, got %d" % len(recs)
    rec = recs[0]
    check_record_shape(rec)
    assert rec["rc"] == 3, "t1: expected rc=3, got %r" % rec["rc"]
    assert any("APIError HTTP 429" in ln for ln in rec["lines"]), \
        "t1: error line missing from record: %r" % rec["lines"]
    # Cron-visible stdout keeps its shape (summary, not the raw error dump).
    assert p.stdout.startswith("PAPER TICK SUMMARY\n"), \
        "t1: stdout shape changed: %r" % p.stdout[:120]
    print("PASS t1 failing-connector persisted (rc=3, APIError line in tick-log)")


def t2_rotation():
    log = os.path.join(SANDBOX, "t2-tick-log.jsonl")
    rot = log + ".1"
    for p in (log, rot):
        if os.path.exists(p):
            os.remove(p)
    # Pre-fill >5MB log (contents irrelevant; size triggers rotation).
    with open(log, "w", encoding="utf-8") as f:
        f.write("x" * (5 * 1024 * 1024 + 1024) + "\n")
    big = os.path.getsize(log)
    assert big > 5 * 1024 * 1024, "t2 setup: log not >5MB"
    p = run_wrapper(
        "printf '%s\\n' '%s'" % (FAKE_ENGINE_BUSY, FAKE_ENGINE_BUSY),
        "printf '%%s\\n' '%s'" % FAKE_DELTA_LINE,
        log,
    )
    assert os.path.exists(rot), "t2: rotation did not create tick-log.jsonl.1"
    assert os.path.getsize(rot) == big, "t2: .1 must hold the old >5MB content"
    recs = read_records(log)
    assert len(recs) == 1, "t2: fresh log must hold exactly 1 record, got %d" % len(recs)
    check_record_shape(recs[0])
    assert os.path.getsize(log) < 1024 * 1024, "t2: fresh log must be small"
    print("PASS t2 rotation (>5MB -> .1, fresh log started)")


def t3_normal_shape():
    log = os.path.join(SANDBOX, "t3-tick-log.jsonl")
    if os.path.exists(log):
        os.remove(log)
    if os.path.exists(log + ".1"):
        os.remove(log + ".1")
    p = run_wrapper(
        "printf '%s\\n' '%s'" % (FAKE_ENGINE_BUSY, FAKE_ENGINE_BUSY),
        "printf '%%s\\n' '%s'" % FAKE_DELTA_LINE,
        log,
    )
    recs = read_records(log)
    assert len(recs) == 1, "t3: expected exactly 1 record, got %d" % len(recs)
    rec = recs[0]
    check_record_shape(rec)
    assert rec["rc"] == 0, "t3: expected rc=0, got %r" % rec["rc"]
    assert any("Placing delta order" in ln for ln in rec["lines"]), \
        "t3: connector summary line missing: %r" % rec["lines"]
    lines = p.stdout.splitlines()
    assert lines and lines[0] == "PAPER TICK SUMMARY", \
        "t3: stdout must begin with PAPER TICK SUMMARY, got %r" % lines[:2]
    assert any(l.startswith("engine: new_bars_processed=1") for l in lines), \
        "t3: engine summary line changed/missing: %r" % lines[1:3]
    assert any("Placing delta order" in l for l in lines), \
        "t3: connector delta line missing from stdout"
    print("PASS t3 normal capture (1 record, stdout shape unchanged)")


def main():
    os.makedirs(SANDBOX, exist_ok=True)
    failures = 0
    for t in (t1_failing_connector, t2_rotation, t3_normal_shape):
        try:
            t()
        except Exception as e:  # noqa: BLE001 -- report and continue
            failures += 1
            print("FAIL %s: %s: %s" % (t.__name__, type(e).__name__, e))
    # Leave the sandbox dir in place (harness convention) but drop test files.
    shutil.rmtree(SANDBOX, ignore_errors=True)
    if failures:
        print("%d test(s) FAILED" % failures)
        return 1
    print("ALL TICK-LOG TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
