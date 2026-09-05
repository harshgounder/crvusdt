#!/usr/bin/env python3
"""fix9-m TDD test: SERIALIZE THE CONNECTOR (flock).

  l1: two run_live processes, same sandbox state, started simultaneously
      with a scripted fetch that fills every POST immediately: exactly
      ONE exit 0 and ONE exit 7 (busy), winner POSTs exactly once.
      Uses subprocess (real processes, real flock semantics).
  l2: after winner exits, third sequential run_live succeeds (exit 0,
      no busy message; lock was released).
  l3: --status works while a lock is held (no lock taken, exit 0).

Sandbox only: scripts/replay-sandbox/connector-lock/. Never touches
data/paper/ real files. Lock path derives from the effective
CONNECTOR_STATE_PATH (sandbox conn + '.lock').

Usage: python3 scripts/test-connector-lock.py
Child mode (internal): python3 scripts/test-connector-lock.py --child-live <sandbox>
                       python3 scripts/test-connector-lock.py --child-status <sandbox>
"""

import importlib.util
import json
import os
import subprocess
import sys
import time
import urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
CONNECTOR_FILE = os.path.join(SCRIPT_DIR, "testnet-connector.py")
SANDBOX = os.path.join(SCRIPT_DIR, "replay-sandbox", "connector-lock")

MARK = 0.3571
TICK = 0.0001
STEP = 0.1
BAR_TS = 1788544800000
HOLD_S = 2.0  # POST-path sleep: winner holds the flock across the race window

BUSY_MSG = "connector busy: another run_live holds the lock (TOCTOU guard fix9-m)"


def _sb_paths(sandbox):
    return {
        "state": os.path.join(sandbox, "state.json"),
        "book": os.path.join(sandbox, "paper-book.jsonl"),
        "conn": os.path.join(sandbox, "connector-state.json"),
        "fill": os.path.join(sandbox, "fill-log.jsonl"),
        "income": os.path.join(sandbox, "income.jsonl"),
        "halt": os.path.join(sandbox, "halt.json"),
    }


def _load_connector():
    spec = importlib.util.spec_from_file_location(
        "lock_target_connector", CONNECTOR_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sandbox_paths(tc, sb):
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


def setup_sandbox(sandbox=SANDBOX):
    os.makedirs(sandbox, exist_ok=True)
    p = _sb_paths(sandbox)
    state = {"last_ts": BAR_TS, "positions": {
        "wr14|BASE": {"strategy": "wr14", "variant": "BASE", "side": "LONG",
                      "entry": 0.3531, "entry_ot": 1788534000000, "stop": None},
        "rsi_fade|BASE": {"strategy": "rsi_fade", "variant": "BASE", "side": "LONG",
                           "entry": 0.3571, "entry_ot": 1788537600000, "stop": None}}}
    with open(p["state"], "w") as f:
        json.dump(state, f)
    with open(p["book"], "w") as f:
        f.write(json.dumps({"variant": "BASE", "strategy": "wr14",
                             "event": "ENTRY", "ts": BAR_TS,
                             "price": MARK, "side": "LONG"}) + "\n")
    with open(p["conn"], "w") as f:
        json.dump({"last_book_line": 0, "last_bar_ts": BAR_TS - 3600000,
                   "last_net": 0,
                   "filters": {"tick_size": TICK, "step_size": STEP},
                   "placed_orders": [], "consec_errors": 0,
                   "last_confirmed_qty": 0.0, "seen_trade_ids": {}}, f)
    for k in ("fill", "income"):
        open(p[k], "w").close()
    for extra in (p["halt"], p["conn"] + ".lock"):
        try:
            if os.path.exists(extra):
                os.remove(extra)
        except OSError:
            pass
    return p


def child_live(sandbox):
    tc = _load_connector()
    _sandbox_paths(tc, sandbox)

    st = {"qty": 0.0, "posts": 0, "next_oid": 900001, "next_tid": 500001,
          "trades": []}

    def fetch(method, url, headers=None, body=None, timeout=30):
        if "/fapi/v1/positionSide/dual" in url:
            return {"dualSidePosition": False}
        if "/fapi/v1/leverage" in url:
            return {}
        if "/fapi/v2/positionRisk" in url:
            return [{"symbol": "CRVUSDT", "positionAmt": str(st["qty"]),
                     "positionSide": "LONG", "markPrice": str(MARK),
                     "marginType": "cross"}]
        if "/fapi/v1/marginType" in url:
            return {}
        if "/fapi/v1/openOrders" in url:
            return []
        if "/fapi/v1/exchangeInfo" in url:
            return {"symbols": [{"symbol": "CRVUSDT", "filters": [
                {"filterType": "PRICE_FILTER", "tickSize": str(TICK)},
                {"filterType": "LOT_SIZE", "stepSize": str(STEP)}]}]}
        if "/fapi/v1/income" in url:
            return []
        if "/fapi/v1/premiumIndex" in url:
            return {"markPrice": str(MARK)}
        if "/fapi/v1/ticker/bookTicker" in url:
            return {"bidPrice": str(round(MARK - TICK, 4)),
                    "askPrice": str(MARK)}
        if "/fapi/v1/allOpenOrders" in url:
            return {}
        if "/fapi/v1/userTrades" in url:
            return list(st["trades"])
        if "/fapi/v1/order" in url and method == "POST":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            g = lambda k: q.get(k, [""])[0]
            cid, side = g("clientOrderId"), g("side")
            qty, price = float(g("quantity")), float(g("price"))
            oid = st["next_oid"]
            st["next_oid"] += 1
            st["posts"] += 1
            if side == "BUY":
                st["qty"] += qty
            else:
                st["qty"] -= qty
            tid = st["next_tid"]
            st["next_tid"] += 1
            st["trades"].append({"id": tid, "orderId": oid,
                                 "price": str(price), "qty": str(qty),
                                 "time": int(time.time() * 1000),
                                 "clientOrderId": "None", "side": side,
                                 "commission": "0.0001"})
            # widen the race window: winner holds the flock during this
            # blocking network call (intended: lock held for whole run).
            time.sleep(HOLD_S)
            return {"orderId": oid, "status": "FILLED"}
        if "/fapi/v1/order" in url and "origClientOrderId" in url:
            raise tc.ApiError(-2013, "Order does not exist.")
        if "/fapi/v1/order" in url:
            return {}
        return {}

    rc = tc.run_live("k", "s", fetch)
    # machine-readable post count for the parent assertions
    print("CHILD_POSTS=%d" % st["posts"])
    sys.stdout.flush()
    return rc


def child_status(sandbox):
    tc = _load_connector()
    _sandbox_paths(tc, sandbox)

    def fetch(method, url, headers=None, body=None, timeout=30):
        if "balance" in url:
            return [{"asset": "USDT", "balance": "10000.0"}]
        if "positionRisk" in url:
            return [{"symbol": "CRVUSDT", "positionAmt": "0",
                     "positionSide": "BOTH", "entryPrice": "0",
                     "markPrice": str(MARK)}]
        if "openOrders" in url:
            return []
        return {}

    rc = tc.run_status("k", "s", fetch)
    print("CHILD_STATUS_DONE=1")
    sys.stdout.flush()
    return rc


def _run_child(mode, sandbox):
    return subprocess.run(
        [sys.executable, os.path.abspath(__file__), mode, sandbox],
        cwd=REPO_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, timeout=120)


def _parse_posts(out):
    for line in out.splitlines():
        if line.startswith("CHILD_POSTS="):
            try:
                return int(line.split("=", 1)[1])
            except ValueError:
                pass
    return None


def l1_concurrent():
    setup_sandbox()
    a = subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "--child-live", SANDBOX],
        cwd=REPO_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True)
    b = subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "--child-live", SANDBOX],
        cwd=REPO_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True)
    try:
        out_a, _ = a.communicate(timeout=120)
        out_b, _ = b.communicate(timeout=120)
    finally:
        for p in (a, b):
            try:
                p.kill()
            except Exception:
                pass
    rc_a, rc_b = a.returncode, b.returncode
    assert sorted([rc_a, rc_b]) == [0, 7], \
        "l1: want exactly one rc=0 + one rc=7, got rc=%s/%s\n--- A ---\n%s\n--- B ---\n%s" % (
            rc_a, rc_b, out_a, out_b)
    loser_out = out_a if rc_a == 7 else out_b
    winner_out = out_b if rc_a == 7 else out_a
    assert "connector busy" in loser_out and "TOCTOU guard fix9-m" in loser_out, \
        "l1: busy message missing in loser output:\n%s" % loser_out
    assert "connector busy" not in winner_out, \
        "l1: winner must not print busy:\n%s" % winner_out
    w_posts = _parse_posts(winner_out)
    l_posts = _parse_posts(loser_out)
    assert w_posts == 1, "l1: winner must POST exactly once, got %r:\n%s" % (
        w_posts, winner_out)
    assert l_posts == 0, "l1: loser must POST zero times, got %r:\n%s" % (
        l_posts, loser_out)
    conn = json.load(open(os.path.join(SANDBOX, "connector-state.json")))
    assert len(conn.get("placed_orders", [])) == 1, \
        "l1: state must hold exactly 1 placed order, got %r" % (
            conn.get("placed_orders", []))
    print("PASS l1 concurrent: rc 0+7, busy guard, winner POSTs exactly once")
    return (out_a, out_b)


def l2_sequential():
    p = _run_child("--child-live", SANDBOX)
    assert p.returncode == 0, \
        "l2: sequential run must exit 0, got %s:\n%s" % (p.returncode, p.stdout)
    assert "connector busy" not in p.stdout, \
        "l2: no busy message expected after lock release:\n%s" % p.stdout
    print("PASS l2 sequential: lock released, third run exit 0, no busy")


def l3_status_while_locked():
    import fcntl
    lock_path = os.path.join(SANDBOX, "connector-state.json.lock")
    fh = open(lock_path, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        raise AssertionError("l3 setup: could not hold sandbox lock")
    try:
        p = _run_child("--child-status", SANDBOX)
    finally:
        try:
            fcntl.flock(fh, fcntl.LOCK_UN)
        except Exception:
            pass
        fh.close()
    assert p.returncode == 0, \
        "l3: --status must exit 0 while lock held, got %s:\n%s" % (
            p.returncode, p.stdout)
    assert "connector busy" not in p.stdout, \
        "l3: --status must not take the lock:\n%s" % p.stdout
    print("PASS l3 status-while-locked: exit 0, no lock taken")


def main(argv):
    if len(argv) == 3 and argv[1] == "--child-live":
        sys.exit(child_live(argv[2]))
    if len(argv) == 3 and argv[1] == "--child-status":
        sys.exit(child_status(argv[2]))
    failures = 0
    for name, fn in (("l1", l1_concurrent), ("l2", l2_sequential),
                     ("l3", l3_status_while_locked)):
        try:
            fn()
        except Exception as e:  # noqa: BLE001 -- report and continue
            failures += 1
            print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    if failures:
        print("%d test(s) FAILED" % failures)
        return 1
    print("ALL CONNECTOR-LOCK TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
