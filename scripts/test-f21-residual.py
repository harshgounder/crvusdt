#!/usr/bin/env python3
"""F21 residual-booking unit tests (FIX21-SPEC.md sec 2a/2b).

Exercises process_ttl_orders from the REAL scripts/testnet-connector.py
module (importlib, file untouched) with a scripted fetch: order status
raises -2013 (archived) and userTrades returns the full 9-partial trade
set for order 300468219 (summing to 5600.0, mirroring the live proof).

Cases:
  t1 full-dup:    5600.0 pre-booked -> 0 new FILL rows, _f8_fills credited,
                  skip line printed.
  t2 partial-60:  3360.0 pre-booked -> exactly 1 residual row, qty 2240.0,
                  pro-rata commission (0.4 share), vwap intact.
  t3 dust:        residual 0.03 < step 0.1 -> 0 new rows, dust line printed.
  t4 full-unknown: nothing pre-booked -> legacy aggregate row unchanged
                  (qty 5600.0, full commission), no F21 print.
  t5 forensic tag: ttl-archive camera print carries the path label plus
                  matched trade ids.

ALL paths redirect to scripts/replay-sandbox/ -- data/paper is NEVER
written. Exit 0 when all pass, 1 otherwise.
"""
import importlib.util
import io
import json
import os
import sys
import time
from contextlib import redirect_stdout

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX = os.path.join(SCRIPT_DIR, "replay-sandbox")
SB_FILL = os.path.join(SANDBOX, "f21-fill-log.jsonl")

CONNECTOR_FILE = os.path.join(SCRIPT_DIR, "testnet-connector.py")

MARK = 0.3571
OID = 300468219
QTYS = [14.7, 14.9, 14.1, 14.9, 14.5, 14.7, 14.3, 14.2, 5483.7]
TOTAL = sum(QTYS)  # 5600.0
COMM = 0.40084796
STEP = 0.1

FAIL = []


def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL") + ": F21-" + name
          + (" (%s)" % detail if detail and not cond else ""))
    if not cond:
        FAIL.append(name)


def load_connector():
    spec = importlib.util.spec_from_file_location(
        "f21_target_connector", CONNECTOR_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.FILL_LOG_PATH = SB_FILL
    # read_fill_log binds its default path at def time; re-point the
    # default at the sandbox so process_ttl_orders reads the seed
    # (same pattern as scripts/test-halt-resume.py _sandbox_paths).
    try:
        mod.read_fill_log.__defaults__ = (SB_FILL,)
    except Exception:
        pass
    return mod


def make_trades():
    return [{"id": 600001 + i, "orderId": OID,
             "price": str(MARK), "qty": str(q),
             "time": 1788592124000 + i * 1000,
             "clientOrderId": "None", "side": "SELL",
             "commission": str(COMM * q / TOTAL)}
            for i, q in enumerate(QTYS)]


def make_fetch(tc, trades):
    def _fake(method, url, headers=None, body=None, timeout=30):
        if "/fapi/v1/order" in url and "origClientOrderId" in url:
            raise tc.ApiError(-2013, "Order does not exist.")
        if "/fapi/v1/userTrades" in url:
            if "fromId" in url:
                return []
            return list(trades)
        raise AssertionError("unexpected F21 call " + url)
    return _fake


def seed_fills(seed_qtys, cid, seed_comm_total):
    now_ms = int(time.time() * 1000)
    s = sum(seed_qtys)
    with open(SB_FILL, "w") as f:
        for i, q in enumerate(seed_qtys):
            f.write(json.dumps({
                "ts": now_ms - 3600000 + i * 1000,
                "clientOrderId": cid, "strategy": "net",
                "event": "FILL", "side": "SELL",
                "intended_price": MARK, "filled_price": MARK,
                "qty": q, "slippage_bps": 0.0,
                "commission": seed_comm_total * q / s if s else 0.0,
                "order_id": OID}) + "\n")


def run_ttl(tc, cid, extra_conn=None):
    now_ms = int(time.time() * 1000)
    conn = {"placed_orders": [{
        "clientOrderId": cid, "placed_ts": now_ms - 2 * tc.BAR_MS,
        "side": "SELL", "qty": TOTAL, "price": MARK,
        "intended_price": MARK, "order_id": OID}],
        "seen_trade_ids": {}, "_f8_fills": 0,
        "filters": {"tick_size": 0.0001, "step_size": STEP}}
    if extra_conn:
        conn.update(extra_conn)
    n_before = sum(1 for _ in open(SB_FILL)) if os.path.exists(SB_FILL) else 0
    buf = io.StringIO()
    with redirect_stdout(buf):
        out = tc.process_ttl_orders(conn, "k", "s",
                                    fetch=make_fetch(tc, make_trades()),
                                    cid=cid)
    rows = [json.loads(l) for l in open(SB_FILL) if l.strip()]
    new = rows[n_before:]
    return out, buf.getvalue(), [r for r in new if r.get("event") == "FILL"]


def main():
    os.makedirs(SANDBOX, exist_ok=True)
    tc = load_connector()

    # t1: full duplicate -> skip, no new row, fills still credited
    seed_fills(QTYS, "f21-u-full", COMM)
    out, text, new_fills = run_ttl(tc, "f21-u-full")
    check("t1-skip-no-new-row", len(new_fills) == 0,
          "new FILL rows=%d want 0" % len(new_fills))
    check("t1-f8-credited", out.get("_f8_fills") == 9,
          "_f8_fills=%s want 9" % out.get("_f8_fills"))
    check("t1-skip-line", "F21 [ttl-archive]: skip aggregate" in text,
          "no skip line")

    # t2: 60% pre-booked -> exactly the 40% residual row
    seed60 = [14.7, 14.9, 14.1, 14.9, 14.5, 14.7, 14.3, 14.2, 3243.7]
    seed_fills(seed60, "f21-u-part", COMM * sum(seed60) / TOTAL)
    out, text, new_fills = run_ttl(tc, "f21-u-part")
    check("t2-one-residual-row", len(new_fills) == 1,
          "new FILL rows=%d want 1" % len(new_fills))
    if len(new_fills) == 1:
        r = new_fills[0]
        check("t2-residual-qty",
              abs(float(r.get("qty", -1)) - 2240.0) < 1e-6,
              "qty=%s want 2240.0" % r.get("qty"))
        check("t2-prorata-commission",
              abs(float(r.get("commission", -1)) - COMM * 0.4) < 1e-9,
              "commission=%s want %s" % (r.get("commission"), COMM * 0.4))
        check("t2-vwap-intact",
              abs(float(r.get("filled_price", -1)) - MARK) < 1e-12,
              "vwap=%s want %s" % (r.get("filled_price"), MARK))
    check("t2-partial-line",
          "F21 [ttl-archive]: partial residual" in text,
          "no partial-residual line")

    # t3: dust residual (0.03 < step 0.1) -> treated as zero
    seed_dust = [14.7, 14.9, 14.1, 14.9, 14.5, 14.7, 14.3, 14.2, 5483.67]
    check("t3-setup", abs(TOTAL - sum(seed_dust) - 0.03) < 1e-6,
          "seed residual=%s want 0.03" % (TOTAL - sum(seed_dust)))
    seed_fills(seed_dust, "f21-u-dust", COMM * sum(seed_dust) / TOTAL)
    out, text, new_fills = run_ttl(tc, "f21-u-dust")
    check("t3-dust-no-new-row", len(new_fills) == 0,
          "new FILL rows=%d want 0" % len(new_fills))
    check("t3-dust-line", "F21 [ttl-archive]: dust residual" in text,
          "no dust line")

    # t4: full-unknown -> legacy aggregate behavior exactly
    open(SB_FILL, "w").close()
    out, text, new_fills = run_ttl(tc, "f21-u-new")
    check("t4-legacy-one-row", len(new_fills) == 1,
          "new FILL rows=%d want 1" % len(new_fills))
    if len(new_fills) == 1:
        r = new_fills[0]
        check("t4-legacy-qty",
              abs(float(r.get("qty", -1)) - TOTAL) < 1e-6,
              "qty=%s want %s" % (r.get("qty"), TOTAL))
        check("t4-legacy-commission",
              abs(float(r.get("commission", -1)) - COMM) < 1e-9,
              "commission=%s want %s" % (r.get("commission"), COMM))
    check("t4-no-f21-print", "F21 [ttl-archive]" not in text,
          "unexpected F21 print on full-unknown path")

    # t5: forensic tag on the ttl-archive camera line
    seed_fills(QTYS, "f21-u-tag", COMM)
    out, text, _ = run_ttl(tc, "f21-u-tag")
    check("t5-path-label", "fix9-o [ttl-archive]:" in text,
          "no ttl-archive path label")
    check("t5-trade-ids", "600001" in text and "600009" in text,
          "matched trade ids missing from camera line")

    if os.path.exists(SB_FILL):
        os.remove(SB_FILL)
    print("RESULT: %s (%d failed)" % (
        "ALL F21 UNIT TESTS PASSED" if not FAIL else "FAILURES",
        len(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
