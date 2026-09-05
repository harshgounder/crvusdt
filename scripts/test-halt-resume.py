#!/usr/bin/env python3
"""fix9-n TDD test: NO BLIND AUTO-RESUME after an API-error halt.

  h1: halted_until in the past + require_operator_clear + NO clear file
      -> tick returns rc 0, prints the reconciliation dry-report
         (book net, actual qty, expected USD, drift USD + the
         operator-clear line), halt file still exists, zero POSTs.
  h2: same expired+flag halt but WITH the operator-clear file touched
      before the tick -> clear consumed, halt file deleted, run proceeds
      past the halt block (sentinel: delta BUY POST placed), log line
      'operator clear accepted: resuming'.
  h3: non-error reason ('TEST_DRIFT'), halted_until in the past, no clear
      file -> auto-expires as before (halt deleted, operator-clear NOT
      required, run proceeds).
  h4: write_halt('3 consecutive API errors') writes
      require_operator_clear=true into halt.json; write_halt with a
      non-error reason does not set the flag (but preserves a
      pre-existing one).

Sandbox only: scripts/replay-sandbox/halt-resume/. Never touches
data/paper/ real files. The operator-clear path derives from the
effective HALT_PATH (sibling file), so sandboxed runs gate on the
sandbox clear file.

Usage: python3 scripts/test-halt-resume.py
"""

import importlib.util
import io
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
CONNECTOR_FILE = os.path.join(SCRIPT_DIR, "testnet-connector.py")
SANDBOX = os.path.join(SCRIPT_DIR, "replay-sandbox", "halt-resume")

NOW = 1788364800000.0  # fixed clock (ms float), halt fixtures expire vs this
MARK_H1 = 0.351
QTY_H1 = 5600.0  # live-incident-like: book net 2, actual far above target


def _load_connector():
    spec = importlib.util.spec_from_file_location(
        "halt_resume_target_connector", CONNECTOR_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sb_paths(sandbox=SANDBOX):
    return {
        "state": os.path.join(sandbox, "state.json"),
        "book": os.path.join(sandbox, "paper-book.jsonl"),
        "conn": os.path.join(sandbox, "connector-state.json"),
        "fill": os.path.join(sandbox, "fill-log.jsonl"),
        "income": os.path.join(sandbox, "income.jsonl"),
        "halt": os.path.join(sandbox, "halt.json"),
        "clear": os.path.join(sandbox, "operator-clear"),
    }


def _sandbox_paths(tc, sb=SANDBOX):
    p = _sb_paths(sb)
    tc.STATE_PATH = p["state"]
    tc.BOOK_PATH = p["book"]
    tc.FILL_LOG_PATH = p["fill"]
    tc.INCOME_LOG_PATH = p["income"]
    tc.CONNECTOR_STATE_PATH = p["conn"]
    tc.HALT_PATH = p["halt"]
    tc.BACKOFF = 0
    tc.RETRIES = 1
    # read_book / read_fill_log bind their default path at def time;
    # re-point the defaults at the sandbox so run_live reads sandbox.
    try:
        tc.read_book.__defaults__ = (p["book"],)
    except Exception:
        pass
    try:
        tc.read_fill_log.__defaults__ = (p["fill"],)
    except Exception:
        pass
    return p


def _write_json(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f)


def _seed_common(p, tc, net_longs, last_net=0):
    positions = {}
    for i in range(net_longs):
        positions["s%d|BASE" % i] = {"variant": "BASE", "side": "LONG"}
    _write_json(p["state"], {"last_ts": int(NOW), "positions": positions})
    with open(p["book"], "w") as f:
        f.write(json.dumps({"variant": "BASE", "ts": int(NOW) + 3600000,
                            "price": 0.36}) + "\n")
    tc.save_connector_state({"last_book_line": 0, "last_bar_ts": int(NOW),
                             "last_net": last_net, "filters": None,
                             "placed_orders": [], "consec_errors": 0,
                             "last_confirmed_qty": 0.0}, p["conn"])
    for k in ("fill", "income"):
        open(p[k], "w").close()
    for extra in (p["halt"], p["clear"], p["conn"] + ".lock"):
        try:
            if os.path.exists(extra):
                os.remove(extra)
        except OSError:
            pass


def _full_live_fetch(tc, position_amt, mark, posts, trades=None):
    """Scripted fetch serving a complete live tick (setup + reconcile)."""
    def fake_fetch(method, url, headers=None, body=None, timeout=30):
        if "/fapi/v1/positionSide/dual" in url:
            return {"dualSidePosition": False}
        if "/fapi/v1/leverage" in url:
            return {}
        if "/fapi/v1/marginType" in url:
            return {}
        if "/fapi/v2/positionRisk" in url:
            return [{"symbol": "CRVUSDT", "positionAmt": str(position_amt),
                     "positionSide": "LONG", "markPrice": str(mark),
                     "marginType": "cross"}]
        if "/fapi/v1/openOrders" in url:
            return []
        if "/fapi/v1/exchangeInfo" in url:
            return {"symbols": [{"symbol": "CRVUSDT", "filters": [
                {"filterType": "PRICE_FILTER", "tickSize": "0.0001"},
                {"filterType": "LOT_SIZE", "stepSize": "0.1"}]}]}
        if "/fapi/v1/income" in url and "REALIZED_PNL" in url:
            return [{"time": int(NOW), "income": "0.0"}]
        if "/fapi/v1/ticker/bookTicker" in url:
            return {"bidPrice": "0.3540", "askPrice": "0.3542"}
        if "/fapi/v1/premiumIndex" in url:
            return {"markPrice": str(mark)}
        if "/fapi/v1/order" in url and method == "POST":
            posts.append(url)
            return {"orderId": 700001 + len(posts), "status": "NEW"}
        if "/fapi/v1/order" in url:
            return {}
        if "/fapi/v1/userTrades" in url:
            return list(trades or [])
        if "/fapi/v1/income" in url:
            return []
        return {}
    return fake_fetch


def _run_tick(tc, fetch):
    orig_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    try:
        rc = tc.run_live("k", "s", fetch)
    finally:
        sys.stdout = orig_stdout
    return rc, buf.getvalue()


def h1_expired_flag_no_clear():
    import time as _time
    orig = _time.time
    tc = _load_connector()
    p = _sandbox_paths(tc)
    os.makedirs(SANDBOX, exist_ok=True)
    try:
        _time.time = lambda: NOW / 1000.0
        _seed_common(p, tc, net_longs=2, last_net=2)
        _write_json(p["halt"], {"halted_until": int(NOW - 1000),
                                "reason": "3 consecutive API errors",
                                "require_operator_clear": True})
        posts = []
        rc, out = _run_tick(
            tc, _full_live_fetch(tc, QTY_H1, MARK_H1, posts))
        assert rc == 0, "h1: want rc 0 (silent noop), got %r:\n%s" % (rc, out)
        assert os.path.exists(p["halt"]), \
            "h1: halt file must be KEPT (no auto-resume):\n%s" % out
        assert not os.path.exists(p["clear"]), \
            "h1: no clear file must be created by the tick"
        assert "DRY-REPORT" in out, \
            "h1: dry-report header missing:\n%s" % out
        assert "book net: +2" in out, \
            "h1: book net line missing:\n%s" % out
        assert "actual qty" in out and "5600.0000" in out, \
            "h1: actual qty line missing:\n%s" % out
        assert "expected USD" in out and "200.00" in out, \
            "h1: expected USD (2*100) line missing:\n%s" % out
        drift = QTY_H1 * MARK_H1 - 2 * 100.0
        assert "drift USD" in out and ("%.2f" % drift) in out, \
            "h1: drift USD (%.2f) line missing:\n%s" % (drift, out)
        assert "operator-clear required" in out and "to resume" in out, \
            "h1: operator-clear instruction missing:\n%s" % out
        assert len(posts) == 0, \
            "h1: must place ZERO orders in the dry path, got %r" % (posts,)
        assert "operator clear accepted" not in out, \
            "h1: must not resume without the clear file"
        print("PASS h1 expired+flag, no clear: rc 0, dry-report, halt kept, 0 POSTs")
    finally:
        _time.time = orig


def h2_expired_flag_with_clear():
    import time as _time
    orig = _time.time
    tc = _load_connector()
    p = _sandbox_paths(tc)
    os.makedirs(SANDBOX, exist_ok=True)
    try:
        _time.time = lambda: NOW / 1000.0
        # net 3 vs last_net 0, empty account -> delta BUY placement sentinel.
        _seed_common(p, tc, net_longs=3, last_net=0)
        _write_json(p["halt"], {"halted_until": int(NOW - 1000),
                                "reason": "3 consecutive API errors",
                                "require_operator_clear": True})
        open(p["clear"], "w").close()  # operator touch before the tick
        posts = []
        rc, out = _run_tick(
            tc, _full_live_fetch(tc, 0.0, 0.36, posts))
        assert rc == 0, "h2: want rc 0, got %r:\n%s" % (rc, out)
        assert "operator clear accepted: resuming" in out, \
            "h2: clear-accepted log line missing:\n%s" % out
        assert not os.path.exists(p["halt"]), \
            "h2: halt file must be deleted after operator clear:\n%s" % out
        assert not os.path.exists(p["clear"]), \
            "h2: operator-clear file must be consumed (deleted)"
        assert len(posts) == 1, \
            "h2: run must proceed past the halt block to placement " \
            "(1 delta POST sentinel), got %r:\n%s" % (posts, out)
        print("PASS h2 expired+flag, with clear: halt dropped, 1 POST sentinel")
    finally:
        _time.time = orig


def h3_non_error_expired_auto_expires():
    import time as _time
    orig = _time.time
    tc = _load_connector()
    p = _sandbox_paths(tc)
    os.makedirs(SANDBOX, exist_ok=True)
    try:
        _time.time = lambda: NOW / 1000.0
        _seed_common(p, tc, net_longs=0, last_net=0)
        _write_json(p["halt"], {"halted_until": int(NOW - 1000),
                                "reason": "TEST_DRIFT"})
        posts = []
        rc, out = _run_tick(
            tc, _full_live_fetch(tc, 0.0, 0.36, posts))
        assert rc == 0, "h3: want rc 0, got %r:\n%s" % (rc, out)
        assert not os.path.exists(p["halt"]), \
            "h3: non-error expired halt must auto-expire (file deleted):\n%s" % out
        assert "operator-clear required" not in out, \
            "h3: operator-clear must NOT be required for drift halts:\n%s" % out
        assert "halt expired, resuming normal operation." in out, \
            "h3: normal expiry path missing:\n%s" % out
        print("PASS h3 non-error expired: auto-expires, no clear required")
    finally:
        _time.time = orig


def h4_write_halt_sets_flag():
    import time as _time
    orig = _time.time
    tc = _load_connector()
    p = _sandbox_paths(tc)
    os.makedirs(SANDBOX, exist_ok=True)
    try:
        _time.time = lambda: NOW / 1000.0
        err_path = os.path.join(SANDBOX, "halt-h4-error.json")
        other_path = os.path.join(SANDBOX, "halt-h4-other.json")
        for fp in (err_path, other_path):
            try:
                if os.path.exists(fp):
                    os.remove(fp)
            except OSError:
                pass
        payload = tc.write_halt("3 consecutive API errors", err_path)
        assert payload.get("require_operator_clear") is True, \
            "h4: write_halt return payload missing the flag: %r" % (payload,)
        on_disk = json.load(open(err_path))
        assert on_disk.get("require_operator_clear") is True, \
            "h4: halt.json on disk missing the flag: %r" % (on_disk,)
        payload2 = tc.write_halt("TEST_DRIFT", other_path)
        assert not payload2.get("require_operator_clear"), \
            "h4: non-error reason must not set the flag: %r" % (payload2,)
        # pre-existing flag is preserved across a non-error rewrite.
        payload3 = tc.write_halt("TEST_DRIFT", err_path)
        assert payload3.get("require_operator_clear") is True, \
            "h4: pre-existing flag must be preserved: %r" % (payload3,)
        print("PASS h4 write_halt: API-error sets flag, drift does not, "
              "pre-existing preserved")
    finally:
        _time.time = orig


def main(argv):
    failures = 0
    for name, fn in (("h1", h1_expired_flag_no_clear),
                     ("h2", h2_expired_flag_with_clear),
                     ("h3", h3_non_error_expired_auto_expires),
                     ("h4", h4_write_halt_sets_flag)):
        try:
            fn()
        except Exception as e:  # noqa: BLE001 -- report and continue
            failures += 1
            print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    if failures:
        print("%d test(s) FAILED" % failures)
        return 1
    print("ALL HALT-RESUME TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
