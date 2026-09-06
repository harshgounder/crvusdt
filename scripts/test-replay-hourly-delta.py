#!/usr/bin/env python3
"""REPLAY HARNESS (FIX9-K-REFINED-SPEC sec 2.1, task b1): deterministic
reproduction of the 09-04/09-05 hourly-delta incident from CURRENT code.

What it does:
  Phase 0: loads the REAL committed data/paper book + connector-state +
           state.json READ-ONLY and prints the incident facts.
  Phase A: simulates the engine advancing state.last_ts hourly through
           13:00..20:00 UTC 09-04; shows compute_net 0->1->2 as last_ts
           crosses wr14|BASE (1788534000000 @ 0.3531) and rsi_fade|BASE
           (1788537600000 @ 0.3571), plus the cid-rotation table (C1).
  Phase B: drives run_live() from the REAL scripts/testnet-connector.py
           module (importlib, file untouched) one tick per incident tick
           (17:31:02 / 17:31:47 TOCTOU twin / 17:41:15 probe / 18:01 ..
           00:01 hourly), with a scripted fake_fetch that FILLS every POST
           instantly at the order price while returning userTrades rows
           with clientOrderId='None' (demo contract), empty openOrders,
           bookTicker derived from the order price, positionRisk reflecting
           accumulated fills, empty income rows, and tick/step filters.
           ALL redirect paths (FILL/INCOME/CONNECTOR-STATE/HALT/BOOK/STATE)
           point at scripts/replay-sandbox/ -- real data/paper is NEVER
           written.
  Phase C: analytical PRE-guard reconstruction (same 10 ticks, window-landed
           guards disabled with line refs) + divergence report.

Future fix flags (toggle via argv or env; harness-side only, module file
is never modified):
  --v2a / FIX9_K_V2A=1   stable transition cid shim (spec v2a formula).
                          After v2a lands in the connector this shim is the
                          same formula as native (kept so --v2a still passes).
  --v2c / FIX9_K_V2C=1   use the connector-native stable cid (no shim) and
                          run the r3 legacy-guard check against the real v2c
                          path in run_live.
  --v2b / FIX9_K_V2B=1   account-truth completion (native v2b path in
                          run_live; stable cid like v2a) + r4/r5/r6 checks
  --camera / FIX9_O_CAMERA=1
                          exchange-orderId secondary camera mode (spec
                          fix9-o, task b7): Phase B replays the window with
                          POST responses that CARRY orderId (300000001...)
                          while userTrades rows still drop our cid
                          (cio='None'); the native camera must book FILLs
                          via orderId linkage (1 POST, last_net=2, FILLs
                          visible). Phase D runs r7/r8/r9. Implies the
                          stable cid shim (like v2a).
  --mlock / FIX9_M_LOCK=1 connector flock (recognized; NO-OP -- reported)
  default (no flags)     PRE-fix reproduction: forces the legacy rotating
                          cid formula via harness shim, so the incident
                          re-arm loop still demonstrates after v2a lands.
                          POST responses omit orderId (demo may omit) so the
                          camera stays blind, exactly like the incident era.

Property checks (Phase D, run in --v2a / --v2c / --v2b modes):
  r1 cid stability: same net across 5 simulated bar closes -> same cid.
  r2 two consecutive runs, same net, different bar closes, EMPTY start ->
     1 POST total (dup-cid guard holds across bars once v2a lands).
  r3 fabricated legacy-format pending cid (old hash, same net) blocks the
     new POST via the native v2c guard (--v2c mode).
  r4 v2b: fills invisible (cio='None'), after the FIRST filled post the
     next tick advances last_net via account truth; 0 additional POSTs
     across 5 more ticks (v2b kills the TTL re-arm) (--v2b mode).
  r5 v2b negative: actual_qty far from target (10x) -> no completion,
     no advance, previous behavior kept (--v2b mode).
   r6 D5: after an rc=2 early return the sandbox connector-state file
      reflects the TTL drops (dropped orders absent) and SKIPPED rows stop
      growing on subsequent ticks (--v2b mode).
   r7 fix9-o camera: POST responses WITH orderId (300000001...) +
      userTrades cio='None' with matching orderId -> connector books FILL
      rows via the camera; last_net advances with NO account-truth line
      (fill path, not v2b) (--camera mode).
   r8 fix9-o no-key fallback: POST response WITHOUT orderId (demo may
      omit) + cio='None' trades -> no FILL row, but v2b account truth
      still converges last_net (no crash) (--camera mode).
   r9 fix9-o mismatch: trade orderId not in oid_map and cio not in known
      -> stays SKIPPED, no false fills (--camera mode).

Acceptance (task b1): harness demonstrates the re-arm loop (multiple POSTs
for one transition with C1/C2 failure modes) with a per-order table
(cid, price, fill time) + which guard fired. Exit 0 when the loop is
demonstrated (>=1 POST with fills invisible and last_net pinned, i.e. real
insight); exit 1 on ZERO insight.

Standalone:  python3 scripts/test-replay-hourly-delta.py
"""
import argparse
import copy
import hashlib
import importlib.util
import io
import json
import os
import sys
import urllib.parse
from contextlib import redirect_stdout
from datetime import datetime, timezone

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
REAL_DATA = os.path.join(REPO_DIR, "data", "paper")
SANDBOX = os.path.join(SCRIPT_DIR, "replay-sandbox")

CONNECTOR_FILE = os.path.join(SCRIPT_DIR, "testnet-connector.py")

SB_STATE = os.path.join(SANDBOX, "state.json")
SB_BOOK = os.path.join(SANDBOX, "paper-book.jsonl")
SB_CONN = os.path.join(SANDBOX, "connector-state.json")
SB_FILL = os.path.join(SANDBOX, "fill-log.jsonl")
SB_INCOME = os.path.join(SANDBOX, "income.jsonl")
SB_HALT = os.path.join(SANDBOX, "halt.json")

BAR_MS = 3600000
MARK = 0.3571  # sandbox mark; equals the rsi_fade ENTRY price (deterministic)
TICK = 0.0001
STEP = 0.1

# incident engine bars (hourly closes) and connector tick wall-times (ms)
T_13 = 1788526800000  # 09-04 13:00 UTC


def ms(h, mi, s, day04=True):
    base = datetime(2026, 9, 4 if day04 else 5, tzinfo=timezone.utc)
    return int((base.replace(hour=h, minute=mi, second=s)).timestamp() * 1000)


# 10 replay ticks: (label, wall_ms, engine last_ts ms)
TICKS = [
    ("T1  17:31:02 cron", ms(17, 31, 2), 1788541200000),   # bar 17:00
    ("T2  17:31:47 manual/TOCTOU twin", ms(17, 31, 47), 1788541200000),
    ("T2b 17:41:15 probe", ms(17, 41, 15), 1788541200000),
    ("T3  18:01:10", ms(18, 1, 10), 1788544800000),        # bar 18:00
    ("T4  19:01:11", ms(19, 1, 11), 1788548400000),
    ("T5  20:01:11", ms(20, 1, 11), 1788552000000),
    ("T6  21:01:12", ms(21, 1, 12), 1788555600000),
    ("T7  22:01:14", ms(22, 1, 14), 1788559200000),
    ("T8  23:01:13", ms(23, 1, 13), 1788562800000),
    ("T9  00:01:15 +1d", ms(0, 1, 15, day04=False), 1788579600000),
]


def load_connector():
    spec = importlib.util.spec_from_file_location(
        "replay_target_connector", CONNECTOR_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_flags(argv):
    p = argparse.ArgumentParser(description="replay harness flags")
    p.add_argument("--v2a", action="store_true",
                   default=os.environ.get("FIX9_K_V2A") == "1")
    p.add_argument("--v2c", action="store_true",
                   default=os.environ.get("FIX9_K_V2C") == "1")
    p.add_argument("--v2b", action="store_true",
                   default=os.environ.get("FIX9_K_V2B") == "1")
    p.add_argument("--camera", action="store_true",
                   default=os.environ.get("FIX9_O_CAMERA") == "1")
    p.add_argument("--mlock", action="store_true",
                   default=os.environ.get("FIX9_M_LOCK") == "1")
    return p.parse_args(argv)


class FakeExchange:
    """Scripted demo-fapi per task b1(2): instant fills at order price,
    userTrades cio='None', openOrders empty, bookTicker from order price
    (ask=MARK so BUY clamps by exactly one tick, mirroring clamp-touch),
    positionRisk accumulating fills, empty income, tick/step filters."""

    def __init__(self, tc):
        self.tc = tc
        self.qty = 0.0
        self.next_oid = 900001
        self.next_tid = 500001
        self.trades = []
        self.posts = []       # (wall_ms, cid, side, qty, price)
        self.status_q = 0
        self.calls = []
        self.now_ms = 0
        # fix9-o: incident-era demo POST responses omit orderId (the live
        # connector-state.json placed_orders of the INCIDENT carry no
        # order_id, which is expected: the capture did not exist then).
        # Subclasses modeling the camera venue set this True.
        self.include_oid_in_post = False

    def __call__(self, method, url, headers=None, body=None, timeout=30):
        self.calls.append((method, url.split("?")[0].split("/")[-1]))
        if "/fapi/v1/positionSide/dual" in url:
            return {"dualSidePosition": False}
        if "/fapi/v1/leverage" in url:
            return {}
        if "/fapi/v2/positionRisk" in url:
            return [{"symbol": "CRVUSDT", "positionAmt": str(self.qty),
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
            return list(self.trades)
        if "/fapi/v1/order" in url and method == "POST":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            g = lambda k: q.get(k, [""])[0]
            cid, side = g("clientOrderId"), g("side")
            qty, price = float(g("quantity")), float(g("price"))
            oid = self.next_oid
            self.next_oid += 1
            self.posts.append((self.now_ms, cid, side, qty, price))
            if side == "BUY":
                self.qty += qty
            else:
                self.qty -= qty
            tid = self.next_tid
            self.next_tid += 1
            # demo contract: exchange mints its own cid; userTrades cio='None'
            self.trades.append({"id": tid, "orderId": oid, "price": str(price),
                                "qty": str(qty), "time": self.now_ms,
                                "clientOrderId": "None", "side": side,
                                "commission": "0.0001"})
            # fix9-o: incident-era demo POST responses carry NO orderId, so
            # the camera has no key and fills stay invisible (C2). Camera
            # venues (CameraExchange) include it.
            if self.include_oid_in_post:
                return {"orderId": oid, "status": "FILLED"}
            return {"status": "FILLED"}
        if "/fapi/v1/order" in url and "origClientOrderId" in url:
            # demo does not know OUR cid -> -2013 (venue truth, audit C2)
            self.status_q += 1
            raise self.tc.ApiError(-2013, "Order does not exist.")
        if "/fapi/v1/order" in url:
            return {}
        return {}


class CameraExchange(FakeExchange):
    """fix9-o camera venue (task b7 r7): POST responses CARRY the exchange
    orderId (incrementing 300000001...) while userTrades rows still drop
    our cid (cio='None') with orderId matching the posted order. The
    connector must book FILL rows via the exchange-orderId secondary
    camera and advance last_net on the fill path (no account-truth)."""

    def __init__(self, tc):
        super().__init__(tc)
        self.next_oid = 300000001
        self.include_oid_in_post = True


def main(argv=None):
    flags = parse_flags(argv or [])
    tc = load_connector()

    # ---- redirect ALL connector paths to the sandbox (module file untouched)
    tc.STATE_PATH = SB_STATE
    tc.BOOK_PATH = SB_BOOK
    tc.FILL_LOG_PATH = SB_FILL
    tc.INCOME_LOG_PATH = SB_INCOME
    tc.CONNECTOR_STATE_PATH = SB_CONN
    tc.HALT_PATH = SB_HALT
    tc.BACKOFF = 0      # same raise/return semantics, no sleeping
    tc.RETRIES = 1      # -2013 raises identically; single attempt, counted
    if flags.v2a or flags.v2b or flags.camera:
        # spec fix9-k-v2a exact formula, harness-side shim only
        # (--v2b rides the same stable cid; v2b itself is native in run_live.
        # --camera implies the stable cid too: the camera test runs against
        # current-code cid stability, not the legacy rotation.)
        tc.net_client_order_id = lambda net, ts: hashlib.sha256(
            ("net|DELTA|%s" % net).encode()).hexdigest()[:20]
    elif flags.v2c:
        # v2c mode exercises the connector-native path (v2a landed, no
        # shim) so r3 tests the real migration guard in run_live.
        pass
    else:
        # PRE-fix reproduction: force the legacy rotating formula so the
        # default mode keeps demonstrating the incident after v2a lands
        # in the connector file.
        tc.net_client_order_id = lambda net, ts: hashlib.sha256(
            ("net|DELTA|%s|%s" % (net, ts)).encode()).hexdigest()[:20]

    os.makedirs(SANDBOX, exist_ok=True)

    out = []
    log = lambda s="": (out.append(s), print(s))

    # ================= Phase 0: real committed facts (read-only) ==========
    log("=" * 72)
    log("PHASE 0: committed facts (data/paper, read-only)")
    book_all = [json.loads(l) for l in open(
        os.path.join(REAL_DATA, "paper-book.jsonl")) if l.strip()]
    base_rows = [r for r in book_all if r.get("variant") == "BASE"]
    wr14 = [r for r in base_rows if r.get("strategy") == "wr14"
            and r.get("event") == "ENTRY" and r["ts"] >= 1788500000000]
    rsi = [r for r in base_rows if r.get("strategy") == "rsi_fade"
           and r.get("event") == "ENTRY" and r["ts"] >= 1788500000000]
    log("book rows total=%d BASE=%d" % (len(book_all), len(base_rows)))
    for r in wr14 + rsi:
        log("  ENTRY %s|BASE ts=%d (%s) price=%s" % (
            r["strategy"], r["ts"], datetime.fromtimestamp(
                r["ts"] / 1000, timezone.utc).isoformat(), r["price"]))
    real_conn = json.load(open(os.path.join(REAL_DATA, "connector-state.json")))
    real_state = json.load(open(os.path.join(REAL_DATA, "state.json")))
    log("real connector-state: last_net=%s last_bar_ts=%s last_confirmed_qty=%s "
        "placed_orders=%d consec_errors=%s" % (
            real_conn.get("last_net"), real_conn.get("last_bar_ts"),
            real_conn.get("last_confirmed_qty"),
            len(real_conn.get("placed_orders", [])),
            real_conn.get("consec_errors")))
    log("real state.json: last_ts=%s (%s) positions=%d" % (
        real_state.get("last_ts"), datetime.fromtimestamp(
            real_state["last_ts"] / 1000, timezone.utc).isoformat(),
        len(real_state.get("positions", {}))))
    nfill = sum(1 for _ in open(os.path.join(REAL_DATA, "fill-log.jsonl")))
    log("real fill-log rows=%d (1 FILL + SKIPPED ARCHIVED_NO_FILLS = C2)" % nfill)

    # ================= Phase A: engine hourly sim =========================
    log("=" * 72)
    log("PHASE A: engine last_ts 13:00..20:00 UTC 09-04 (net + cid rotation)")
    log("%-6s %-15s %-4s %-10s %s" % ("bar", "last_ts", "net", "cid(2,ts)",
                                      "note"))
    _phase_a_cids = []
    for h in range(13, 21):
        ts = T_13 + (h - 13) * BAR_MS
        pos = {}
        for r in sorted(base_rows, key=lambda x: x["ts"]):
            if r["ts"] > ts:
                continue
            k = "%s|BASE" % r["strategy"]
            if r.get("event") == "ENTRY":
                pos[k] = {"variant": "BASE", "side": r.get("side")}
            elif r.get("event") == "EXIT":
                pos.pop(k, None)
        net = tc.compute_net({"positions": pos})
        cid = tc.net_client_order_id(2, ts)[:10]
        _phase_a_cids.append(tc.net_client_order_id(2, ts))
        note = ("ENTRY wr14 0.3531" if ts == 1788534000000
                else "ENTRY rsi_fade 0.3571" if ts == 1788537600000 else "")
        log("%02d:00  %-15d %-4d %-10s %s" % (h, ts, net, cid, note))
    log("compute_net 0->1->2 as last_ts crosses 15:00/16:00 ENTRYs: OK")
    if flags.v2a or flags.v2c or flags.v2b or flags.camera:
        assert len(set(_phase_a_cids)) == 1, "r1: cid must be stable in v2a/v2c/v2b/camera"
        log("cid STABLE across bars (v2a): one cid for net 2 (C1 killed).")
    else:
        assert len(set(_phase_a_cids)) > 1, "legacy cid must rotate"
        log("cid rotates every bar (C1): each bar-close mints a fresh delta cid.")

    # ================= Phase B: drive REAL run_live =======================
    log("=" * 72)
    log("PHASE B: replay via REAL run_live (current code on disk)")
    log("flags: V2A=%s V2C=%s V2B=%s CAMERA=%s MLOCK=%s%s" % (
        flags.v2a, flags.v2c, flags.v2b, flags.camera, flags.mlock,
        " (V2A shim active)" if flags.v2a else
        (" (V2B native account-truth mode)" if flags.v2b else
          (" (CAMERA fix9-o orderId-linkage mode)" if flags.camera else
            (" (V2C native-guard mode)" if flags.v2c else
              " (legacy-cid PRE-fix reproduction shim)")))))
    if flags.camera:
        log("note: CAMERA native orderId-linkage path exercised (connector "
            "fix9-o): POSTs carry orderId 300000001+ while userTrades "
            "cio='None'.")
    if flags.v2b:
        log("note: V2B native account-truth path exercised (connector v2b).")
    if flags.mlock:
        log("note: MLOCK flock NOT in connector; flag recognized, no-op.")

    # sandbox book = exact copies of the two incident ENTRY rows
    inc = [r for r in book_all if r.get("variant") == "BASE"
           and r.get("event") == "ENTRY" and r["ts"] in
           (1788534000000, 1788537600000)]
    with open(SB_BOOK, "w") as f:
        for r in inc:
            f.write(json.dumps(r) + "\n")
    for p in (SB_FILL, SB_INCOME):
        open(p, "w").close()
    if os.path.exists(SB_HALT):
        os.remove(SB_HALT)
    tc.save_connector_state({
        "last_book_line": 0, "last_bar_ts": T_13, "last_net": 0,
        "filters": {"tick_size": TICK, "step_size": STEP},
        "placed_orders": [], "consec_errors": 0,
        "last_confirmed_qty": 0.0, "seen_trade_ids": {}})

    fx = CameraExchange(tc) if flags.camera else FakeExchange(tc)
    import time as _time
    real_time = _time.time
    per_tick = []
    for label, wall_ms, bar_ts in TICKS:
        state = {"last_ts": bar_ts, "positions": {
            "wr14|BASE": {"strategy": "wr14", "variant": "BASE",
                          "side": "LONG", "entry": 0.3531,
                          "entry_ot": 1788534000000, "stop": None},
            "rsi_fade|BASE": {"strategy": "rsi_fade", "variant": "BASE",
                              "side": "LONG", "entry": 0.3571,
                              "entry_ot": 1788537600000, "stop": None}}}
        with open(SB_STATE, "w") as f:
            json.dump(state, f)
        fx.now_ms = wall_ms
        fills_before = sum(1 for _ in open(SB_FILL)) \
            if os.path.exists(SB_FILL) else 0
        posts_before = len(fx.posts)
        _time.time = lambda wall_ms=wall_ms: wall_ms / 1000.0
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                rc = tc.run_live("k", "s", fx)
        finally:
            _time.time = real_time
        text = buf.getvalue()
        conn = tc.load_connector_state()
        fills_after = sum(1 for _ in open(SB_FILL)) \
            if os.path.exists(SB_FILL) else 0
        new_posts = fx.posts[posts_before:]
        if "account-truth sync" in text:
            guard = "V2B-ACCOUNT-TRUTH"
        elif "dup-cid guard" in text:
            guard = "DUP-CID (fix9-i)"
        elif "RECONCILE: drift" in text:
            guard = "RC-2 ambiguity halt"
        elif "fabrication-guard" in text:
            guard = "fabrication-guard (9f)"
        elif new_posts:
            guard = "-"
        else:
            guard = "?"
        per_tick.append({"label": label, "rc": rc, "posts": new_posts,
                         "guard": guard, "pending": len(conn.get(
                             "placed_orders", [])),
                         "last_net": conn.get("last_net"),
                         "fills_added": fills_after - fills_before,
                         "text": text})
        log("%-28s rc=%d POST=%s guard=%-20s pending=%d last_net=%d fillrows=+%d"
            % (label, rc,
               ",".join("%s@%s" % (c[:8], p) for (_, c, _, _, p) in new_posts)
               or "none", guard, len(conn.get("placed_orders", [])),
               conn.get("last_net", -9), fills_after - fills_before))
    n_posts = len(fx.posts)
    conn_end = tc.load_connector_state()
    fills_end = [json.loads(l) for l in open(SB_FILL) if l.strip()]
    n_f8 = sum(1 for r in fills_end if r.get("event") == "FILL")

    log("-" * 72)
    log("PER-ORDER TABLE (current code, sandbox exchange fills):")
    log("%-4s %-10s %-6s %-8s %-19s %s" % (
        "ord", "cid[:10]", "side", "qty", "fill-time(UTC)", "price"))
    for i, (wall_ms, cid, side, qty, price) in enumerate(fx.posts, 1):
        log("#%-3d %-10s %-6s %-8s %-19s %s" % (
            i, cid[:10], side, qty, datetime.fromtimestamp(
                wall_ms / 1000, timezone.utc).isoformat(), price))
    if flags.camera and n_f8:
        log("exchange position after replay: %.1f CRV (userTrades cio='None' "
            "on all %d rows, but %d FILL rows recovered via the orderId "
            "camera: fills VISIBLE)" % (fx.qty, len(fx.trades), n_f8))
    else:
        log("exchange position after replay: %.1f CRV (fills invisible to "
            "connector: userTrades cio='None' on all %d rows)" % (
                fx.qty, len(fx.trades)))
    _ln = conn_end.get("last_net")
    _ln_note = ("advanced to 2 via account truth: v2b kills TTL re-arm"
                if _ln == 2 and not (flags.camera and n_f8) else
                ("advanced to 2 via orderId camera fills (fix9-o)"
                 if _ln == 2 else "pinned at 0: C2"))
    _f8_note = ("fills recovered via orderId camera (fix9-o)"
                if flags.camera and n_f8 else "_f8_fills always 0")
    log("connector last_net=%s (%s), FILL rows=%d, "
        "SKIPPED rows=%d, %s" % (
            _ln, _ln_note, n_f8, len(fills_end) - n_f8, _f8_note))
    # cross-check: replay cids must appear VERBATIM in the real fill log
    # (proves the rotation formula + tick/bar mapping are exactly right)
    real_cids = set()
    with open(os.path.join(REAL_DATA, "fill-log.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    real_cids.add(json.loads(line).get("clientOrderId"))
                except ValueError:
                    pass
    replay_cids = [c for (_, c, _, _, _) in fx.posts]
    hit = [c for c in replay_cids if c in real_cids]
    log("cid cross-check vs real fill-log: %d/%d replay cids verbatim "
        "present (%s)" % (len(hit), len(replay_cids),
                          ", ".join(c[:10] for c in hit) or "none"))
    if not flags.v2a and not flags.v2c and not flags.v2b and not flags.camera:
        assert len(hit) == len(replay_cids) and replay_cids, "cid mismatch"
    else:
        log("V2A/V2B/V2C/CAMERA active: stable cid intentionally differs from "
            "history; cross-check skipped (and T3+ blocked by dup guard: "
            "v2a kills C1 by construction).")
    log("run_live call chain hit (tick T1): %s" % (
        sorted({c for _, c in fx.calls})))
    for must in ("dual", "leverage", "positionRisk", "openOrders",
                 "income", "bookTicker", "order", "userTrades"):
        assert any(must in c for _, c in fx.calls), "chain missing " + must
    log("call-chain assertion: dual/leverage/positionRisk/openOrders/"
        "income/bookTicker/order/userTrades all exercised: OK")

    # ================= Phase C: pre-guard reconstruction ==================
    log("=" * 72)
    log("PHASE C: PRE-guard reconstruction (analytical, same 10 ticks)")
    log("model = placement logic MINUS guards that landed during the window:")
    log("  - fix9-i dup-cid block (connector lines 1285-1299) + start-of-run")
    log("    placed_orders dedupe (lines 1076-1101): landed 09-04 17:44 UTC,")
    log("    AFTER orders 1-3 -> could not have blocked T1/T2/T2b.")
    log("  - fix9-b pre-place reconcile (lines 1272-1284): no-op under C2")
    log("    (fills invisible -> _f8_fills stays 0 either way).")
    log("  - fix9-a seen_trade_ids / 9e halt-expiry / 9j income-cap: no-ops")
    log("    here (no visible trades, no halt file, empty income).")
    log("  - TTL-drop (-2013 -> userTrades cio mismatch -> SKIPPED + drop,")
    log("    lines 616-672/732-841) PREDATES the window: kept as-is.")
    pend, actual, pre_posts = [], 0.0, []
    for label, wall_ms, bar_ts in TICKS:
        pend = [o for o in pend if wall_ms - o[1] < BAR_MS]
        cid = tc.net_client_order_id(2, bar_ts)[:10] \
            if not flags.v2a and not flags.v2c and not flags.v2b else "stable-v2a"
        pre_posts.append((label, cid))
        pend.append((cid, wall_ms))
        actual += 560.0
    log("pre-guard outcome: %d POSTs over 10 ticks (one per tick, incl. the"
        " TOCTOU twin: no dup check, fresh-or-same cid POSTs regardless)."
        % len(pre_posts))
    log("observed live: 10 orders. current-code replay: %d POSTs." % n_posts)

    log("=" * 72)
    log("DIVERGENCE (line-level):")
    d = []
    d.append("D1 T2+T2b (orders 2-3): replay BLOCKED by fix9-i dup-cid guard "
             "(print line ~1289; dedupe lines 1076-1101). Pre-9i code had no "
             "same-cid check (only the venue-blind `existing` set, line "
             "1316, which never contains our cid per C2) -> POSTed. Live "
             "orders 2-3 share bar 17:00 cid %s."
             % tc.net_client_order_id(2, 1788541200000)[:10])
    d.append("D2 T4..T9 (orders 5-10): replay returns rc=2 via the ambiguity "
             "branch (lines 1263-1271: net!=last_net, tracked empty after "
             "hourly TTL-drop, actual 1120 vs confirmed 0.0 vs target "
             "~560.1 matches neither). Live PLACED them anyway (audit s3.3 "
             "open point): replay-consistent explanation = live tracked set "
             "was NON-empty (sub-hourly cron ticks keep pending young, and "
             "the 3601s TTL boundary keeps the :01-order alive at the next "
             ":01 tick within the same second) so `not tracked_cids` was "
             "False and the branch was skipped. Hourly replay ticks drain "
             "the pending set exactly; sub-hourly live ticks did not.")
    d.append("D3 fix9-b (1272-1284, incl. append_fills_from_trades lines "
             "742-841 gate line 765 `tc_cid not in known`): fires every "
             "replay tick but books 0 fills (cio 'None' never in known) -> "
             "no POST-count effect; documents C2, does not stop C1.")
    d.append("D4 fix9-a (seen_trade_ids), fix9-e (halt expiry 1056-1072), "
             "fix9-j (income cap 390-461), fix9-d (engine lens): no POST "
             "effect in this window (empty sandbox income, no halt file, "
             "engine untouched). fix9-f correction path (net==last_net "
             "branch) never entered: delta=2 pinned all 10 ticks.")
    d.append("D5 BONUS finding (harness-surfaced, PRE-b3 code): the rc=2 "
             "early return skipped save_connector_state, so the "
             "in-memory TTL drops are never persisted: sandbox conn file "
             "still lists the 2 dropped orders while the fill log grew by "
             "+2 SKIPPED rows on EVERY T4..T9 tick (12 total, unbounded). "
             "Any early/rc!=0 return path that skips the save leaves a "
             "stale placed_orders file behind. Fixed by D5 (save before "
             "every rc!=0 return); r6 proves it.)")
    for x in d:
        log("  " + x)

    log("=" * 72)
    # ================= Phase D: r1/r2/r3 (v2a/v2c, spec task b2) + r4/r5/r6 (v2b, task b3) + r7/r8/r9 (camera fix9-o, task b7) ==========
    if flags.v2a or flags.v2c or flags.v2b or flags.camera:
        log("PHASE D: r1/r2/r3/r4/r5/r6/r7/r8/r9 property checks (isolated sandbox ticks)")
        d_fail = []

        def _one_tick(bar_ts, wall_ms, fx):
            _st = {"last_ts": bar_ts, "positions": {
                "wr14|BASE": {"strategy": "wr14", "variant": "BASE",
                              "side": "LONG", "entry": 0.3531,
                              "entry_ot": 1788534000000, "stop": None},
                "rsi_fade|BASE": {"strategy": "rsi_fade", "variant": "BASE",
                                  "side": "LONG", "entry": 0.3571,
                                  "entry_ot": 1788537600000, "stop": None}}}
            with open(SB_STATE, "w") as f:
                json.dump(_st, f)
            fx.now_ms = wall_ms
            _time.time = lambda wall_ms=wall_ms: wall_ms / 1000.0
            _buf = io.StringIO()
            try:
                with redirect_stdout(_buf):
                    _rc = tc.run_live("k", "s", fx)
            finally:
                _time.time = real_time
            return _rc, _buf.getvalue()

        def _fresh_conn(placed):
            if os.path.exists(SB_HALT):
                os.remove(SB_HALT)
            for _p in (SB_FILL, SB_INCOME):
                open(_p, "w").close()
            tc.save_connector_state({
                "last_book_line": 0, "last_bar_ts": T_13, "last_net": 0,
                "filters": {"tick_size": TICK, "step_size": STEP},
                "placed_orders": placed, "consec_errors": 0,
                "last_confirmed_qty": 0.0, "seen_trade_ids": {}})

        # r1: same net across 5 bar closes -> same cid
        _r1 = [tc.net_client_order_id(2, T_13 + i * BAR_MS) for i in range(5)]
        if len(set(_r1)) == 1:
            log("r1 cid stability: PASS (net 2 x5 bars -> %s)" % _r1[0][:10])
        else:
            log("r1 cid stability: FAIL (%s)"
                % ",".join(_c[:10] for _c in _r1))
            d_fail.append("r1")

        # r2: two consecutive runs, same net, different bars, EMPTY start
        _fresh_conn([])
        _fx2 = FakeExchange(tc)
        _w0 = ms(18, 5, 0)
        _one_tick(1788544800000, _w0, _fx2)
        _one_tick(1788548400000, _w0 + 45000, _fx2)
        if len(_fx2.posts) == 1:
            log("r2 consecutive-run dup hold: PASS (1 POST across 2 bars)")
        else:
            log("r2 consecutive-run dup hold: FAIL (%d POSTs, want 1)"
                % len(_fx2.posts))
            d_fail.append("r2")

        # r3: legacy-format pending cid (same net) blocks the new POST
        if flags.v2c:
            _bar3 = 1788544800000
            _wall3 = ms(18, 5, 0)
            _leg_state = hashlib.sha256(
                ("net|DELTA|%s|%s" % (2, _bar3)).encode()).hexdigest()[:20]
            _fresh_conn([{"clientOrderId": _leg_state,
                          "placed_ts": _wall3 - 60000, "side": "BUY",
                          "qty": 560.0, "price": MARK,
                          "intended_price": MARK}])
            _fx3a = FakeExchange(tc)
            _, _t3a = _one_tick(_bar3, _wall3, _fx3a)
            _r3a = (len(_fx3a.posts) == 0
                    and "v2c: legacy pending cid" in _t3a)
            _pts3 = _wall3 - 120000
            _leg_pts = hashlib.sha256(
                ("net|DELTA|%s|%s" % (2, _pts3)).encode()).hexdigest()[:20]
            _fresh_conn([{"clientOrderId": _leg_pts, "placed_ts": _pts3,
                          "side": "BUY", "qty": 560.0, "price": MARK,
                          "intended_price": MARK}])
            _fx3b = FakeExchange(tc)
            _, _t3b = _one_tick(_bar3, _wall3, _fx3b)
            _r3b = (len(_fx3b.posts) == 0
                    and "v2c: legacy pending cid" in _t3b)
            if _r3a and _r3b:
                log("r3 legacy-guard block: PASS "
                    "(state_ts + placed_ts variants, 0 POSTs)")
            else:
                log("r3 legacy-guard block: FAIL "
                    "(state_ts=%s placed_ts=%s)"
                    % ("ok" if _r3a else "BLOCK-MISS",
                       "ok" if _r3b else "BLOCK-MISS"))
                d_fail.append("r3")
        if flags.v2b:
            # r4 v2b: fills invisible, first filled post then account-truth
            # advance; 0 extra POSTs over 5 more ticks (kills TTL re-arm)
            _fresh_conn([])
            _fx4 = FakeExchange(tc)
            _bar4 = 1788544800000
            _w4 = ms(18, 5, 0)
            _rc4a, _t4a = _one_tick(_bar4, _w4, _fx4)
            _n4_first = len(_fx4.posts)
            _t4_texts = [_t4a]
            for _i in range(5):
                _rc4, _tx4 = _one_tick(
                    _bar4 + (_i + 1) * BAR_MS,
                    _w4 + (_i + 1) * BAR_MS + 60000, _fx4)
                _t4_texts.append(_tx4)
            _conn4 = tc.load_connector_state()
            _sync4 = any("account-truth sync" in _x for _x in _t4_texts)
            if _n4_first == 1 and len(_fx4.posts) == 1 \
                    and _conn4.get("last_net") == 2 and _sync4:
                log("r4 v2b account-truth advance: PASS "
                    "(1 POST then last_net=2, 0 extra POSTs over 5 ticks)")
            else:
                log("r4 v2b account-truth advance: FAIL "
                    "(first=%d total=%d last_net=%s sync=%s)"
                    % (_n4_first, len(_fx4.posts),
                       _conn4.get("last_net"), _sync4))
                d_fail.append("r4")
            # r5 v2b negative: actual far from target (10x) -> no
            # completion, no advance, previous behavior kept
            _fresh_conn([])
            _fx5 = FakeExchange(tc)
            _fx5.qty = 5600.0
            _rc5, _t5 = _one_tick(1788544800000, ms(18, 5, 0), _fx5)
            _conn5 = tc.load_connector_state()
            if _rc5 == 2 and len(_fx5.posts) == 0 \
                    and _conn5.get("last_net") == 0 \
                    and "account-truth sync" not in _t5:
                log("r5 v2b negative (far qty): PASS "
                    "(no completion, no advance, rc=2 kept)")
            else:
                log("r5 v2b negative (far qty): FAIL "
                    "(rc=%s posts=%d last_net=%s sync=%s)"
                    % (_rc5, len(_fx5.posts), _conn5.get("last_net"),
                       ("account-truth sync" in _t5)))
                d_fail.append("r5")
            # r6 D5: rc=2 early return persists TTL drops; SKIPPED stops growing
            _bar6 = 1788548400000
            _wall6 = ms(19, 5, 0)
            _fresh_conn([
                {"clientOrderId": "r6-old-1",
                 "placed_ts": _wall6 - 2 * BAR_MS,
                 "side": "BUY", "qty": 560.0, "price": MARK,
                 "intended_price": MARK},
                {"clientOrderId": "r6-old-2",
                 "placed_ts": _wall6 - 2 * BAR_MS,
                 "side": "BUY", "qty": 560.0, "price": MARK,
                 "intended_price": MARK}])
            _fx6 = FakeExchange(tc)
            _fx6.qty = 1120.0
            _rc6a, _t6a = _one_tick(_bar6, _wall6, _fx6)
            _conn6a = tc.load_connector_state()
            _fills6a = [json.loads(_l) for _l in open(SB_FILL)
                        if _l.strip()]
            _skip6a = sum(1 for _r in _fills6a
                           if _r.get("event") == "SKIPPED")
            _placed6a = [o.get("clientOrderId")
                         for o in _conn6a.get("placed_orders", [])]
            _rc6b, _t6b = _one_tick(_bar6, _wall6 + 60000, _fx6)
            _conn6b = tc.load_connector_state()
            _fills6b = [json.loads(_l) for _l in open(SB_FILL)
                        if _l.strip()]
            _skip6b = sum(1 for _r in _fills6b
                           if _r.get("event") == "SKIPPED")
            if _rc6a == 2 and _rc6b == 2 and len(_placed6a) == 0 \
                    and len(_conn6b.get("placed_orders", [])) == 0 \
                    and _skip6a == 2 and _skip6b == 2 \
                    and "r6-old-1" not in _placed6a \
                    and "r6-old-2" not in _placed6a:
                log("r6 D5 early-return save: PASS "
                    "(rc=2 persists drops, SKIPPED 2->2 no regrow)")
            else:
                log("r6 D5 early-return save: FAIL "
                    "(rc=%s/%s placed=%s/%s skipped=%s/%s)"
                    % (_rc6a, _rc6b, _placed6a,
                       _conn6b.get("placed_orders", []), _skip6a, _skip6b))
                d_fail.append("r6")
        if d_fail:
            log("PHASE D VERDICT: FAIL (%s). exit 1." % ",".join(d_fail))
            return 1
        if flags.camera:
            # r7 fix9-o camera: POST WITH orderId + cio='None' trades with
            # matching orderId -> FILL booked via the camera; last_net
            # advances on the fill path (NO account-truth line: proves the
            # advance came from fills_for_cid, i.e. _f8_fills >= 1, not v2b).
            _fresh_conn([])
            _fx7 = CameraExchange(tc)
            _bar7 = 1788544800000
            _w7 = ms(18, 5, 0)
            _rc7, _t7 = _one_tick(_bar7, _w7, _fx7)
            _conn7 = tc.load_connector_state()
            _fills7 = [json.loads(_l) for _l in open(SB_FILL)
                        if _l.strip()]
            _fill7 = sum(1 for _r in _fills7
                          if _r.get("event") == "FILL")
            _placed7 = _conn7.get("placed_orders", [])
            _oid7 = _placed7[0].get("order_id") if _placed7 else None
            _cam7 = ("fix9-o [trade-scan]: fill recovered via exchange "
                     "orderId linkage"
                     in _t7)
            # second tick: transition resolved -> 0 new POSTs (no re-arm)
            _rc7b, _t7b = _one_tick(_bar7 + BAR_MS, _w7 + BAR_MS + 60000,
                                    _fx7)
            if _rc7 == 0 and _rc7b == 0 and len(_fx7.posts) == 1 \
                    and _fill7 >= 1 and _conn7.get("last_net") == 2 \
                    and "account-truth sync" not in _t7 \
                    and _cam7 and _oid7 == 300000001:
                log("r7 camera fill recovery: PASS "
                    "(POST orderId=300000001 captured, %d FILL via orderId "
                    "linkage, last_net=2 with no account-truth line = fill "
                    "path, 0 extra POSTs next tick)" % _fill7)
            else:
                log("r7 camera fill recovery: FAIL "
                    "(rc=%s/%s posts=%d fills=%d last_net=%s v2b=%s "
                    "camera=%s order_id=%s)"
                    % (_rc7, _rc7b, len(_fx7.posts), _fill7,
                       _conn7.get("last_net"),
                       ("account-truth sync" in _t7), _cam7, _oid7))
                d_fail.append("r7")
            # r8 fix9-o no-key fallback: POST WITHOUT orderId (demo may
            # omit) + cio='None' trades -> camera blind (no FILL row) but
            # v2b account truth still converges last_net; no crash.
            _fresh_conn([])
            _fx8 = FakeExchange(tc)
            _bar8 = 1788544800000
            _w8 = ms(18, 5, 0)
            _rc8a, _t8a = _one_tick(_bar8, _w8, _fx8)
            _rc8b, _t8b = _one_tick(_bar8 + BAR_MS, _w8 + BAR_MS + 60000,
                                    _fx8)
            _conn8 = tc.load_connector_state()
            _fills8 = [json.loads(_l) for _l in open(SB_FILL)
                        if _l.strip()]
            _fill8 = sum(1 for _r in _fills8
                          if _r.get("event") == "FILL")
            _sync8 = ("account-truth sync" in _t8a
                      or "account-truth sync" in _t8b)
            _nooid8 = "fix9-o: no exchange orderId in POST response" in _t8a
            if _rc8a == 0 and _rc8b == 0 and _fill8 == 0 \
                    and _conn8.get("last_net") == 2 and _sync8 and _nooid8:
                log("r8 no-key v2b fallback: PASS "
                    "(no orderId captured, 0 FILL rows, last_net=2 via "
                    "account-truth sync, no crash)")
            else:
                log("r8 no-key v2b fallback: FAIL "
                    "(rc=%s/%s fills=%d last_net=%s sync=%s no-oid-log=%s)"
                    % (_rc8a, _rc8b, _fill8, _conn8.get("last_net"),
                       _sync8, _nooid8))
                d_fail.append("r8")
            # r9 fix9-o mismatch: tracked order_id present but the visible
            # trade carries a DIFFERENT orderId and an unknown cio -> no
            # fill; the TTL fallback leaves SKIPPED rows (no false fills).
            # A legacy entry without order_id rides along (old schema fine).
            _wall9 = ms(19, 5, 0)
            _bar9 = 1788548400000
            _fresh_conn([
                {"clientOrderId": "r9-tracked-1",
                 "placed_ts": _wall9 - 2 * BAR_MS,
                 "side": "BUY", "qty": 560.0, "price": MARK,
                 "intended_price": MARK, "order_id": 400000001},
                {"clientOrderId": "r9-legacy-1",
                 "placed_ts": _wall9 - 2 * BAR_MS,
                 "side": "BUY", "qty": 560.0, "price": MARK,
                 "intended_price": MARK}])
            _fx9 = FakeExchange(tc)
            _fx9.qty = 1120.0
            _fx9.trades.append(
                {"id": 777001, "orderId": 399999999,
                 "price": str(MARK), "qty": "560.0",
                 "time": _wall9 - 1000, "clientOrderId": "None",
                 "side": "BUY", "commission": "0.0001"})
            _rc9, _t9 = _one_tick(_bar9, _wall9, _fx9)
            _conn9 = tc.load_connector_state()
            _fills9 = [json.loads(_l) for _l in open(SB_FILL)
                        if _l.strip()]
            _fill9 = sum(1 for _r in _fills9
                          if _r.get("event") == "FILL")
            _skip9 = sum(1 for _r in _fills9
                          if _r.get("event") == "SKIPPED")
            _cam9 = ("fix9-o [trade-scan]: fill recovered via exchange "
                     "orderId linkage"
                     in _t9)
            if _rc9 == 2 and _fill9 == 0 and _skip9 == 2 \
                    and len(_conn9.get("placed_orders", [])) == 0 \
                    and not _cam9:
                log("r9 mismatch stays SKIPPED: PASS "
                    "(stranger orderId 399999999 vs tracked 400000001 + "
                    "legacy entry: 0 FILLs, 2 SKIPPED, rc=2, no camera line)")
            else:
                log("r9 mismatch stays SKIPPED: FAIL "
                    "(rc=%s fills=%d skipped=%d placed=%s camera=%s)"
                    % (_rc9, _fill9, _skip9,
                       _conn9.get("placed_orders", []), _cam9))
                d_fail.append("r9")
        if d_fail:
            log("PHASE D VERDICT: FAIL (%s). exit 1." % ",".join(d_fail))
            return 1
        if flags.v2b:
            _which = "r1+r2+r4+r5+r6" + ("+r3" if flags.v2c else "")
        else:
            _which = ("r1+r2+r3" if flags.v2c else "r1+r2")
        if flags.camera:
            _which += "+r7+r8+r9"
        log("PHASE D VERDICT: all requested checks GREEN "
            "(%s). continuing to window verdict." % _which)

    # ================= Phase E: F21 TTL-archive residual booking ==========
    # Live proof (order 300468219): the trade-scan path booked 9 partial
    # rows summing to 5600.0, then the TTL-archive tick booked a 10th
    # aggregate row for 5600.0 again (commission-sum equality). The
    # TTL-archive path must book only the RESIDUAL (total - already
    # booked), skipped entirely when nothing is left.
    log("=" * 72)
    log("PHASE E: F21 residual booking (TTL-archive must not re-book fills)")
    e_fail = []
    _E_OID = 300468219
    # read_fill_log binds its default path at def time (real data/paper);
    # re-point it at the sandbox seed for the Phase E ticks only.
    _e_orig_fill_default = tc.read_fill_log.__defaults__
    try:
        tc.read_fill_log.__defaults__ = (SB_FILL,)
    except Exception:
        pass
    _E_QTYS = [14.7, 14.9, 14.1, 14.9, 14.5, 14.7, 14.3, 14.2, 5483.7]
    _E_COMM = 0.40084796
    _E_TOTAL = sum(_E_QTYS)  # 5600.0

    def _e_trades():
        return [{"id": 600001 + i, "orderId": _E_OID,
                 "price": str(MARK), "qty": str(q),
                 "time": ms(7, 8 + i, 0),
                 "clientOrderId": "None", "side": "SELL",
                 "commission": str(_E_COMM * q / _E_TOTAL)}
                for i, q in enumerate(_E_QTYS)]

    def _e_run(tag, seed_qtys, want_new_fills, want_residual):
        e_cid = "f21-e-%s" % tag
        for _p in (SB_FILL, SB_INCOME):
            open(_p, "w").close()
        if os.path.exists(SB_HALT):
            os.remove(SB_HALT)
        now_ms = int(real_time() * 1000)
        _seed_sum = sum(seed_qtys)
        _seed_comm = _E_COMM * _seed_sum / _E_TOTAL
        with open(SB_FILL, "w") as _f:
            for _i, _q in enumerate(seed_qtys):
                _f.write(json.dumps({
                    "ts": now_ms - 3600000 + _i * 1000,
                    "clientOrderId": e_cid, "strategy": "net",
                    "event": "FILL", "side": "SELL",
                    "intended_price": MARK, "filled_price": MARK,
                    "qty": _q, "slippage_bps": 0.0,
                    "commission": _seed_comm * _q / _seed_sum,
                    "order_id": _E_OID}) + "\n")
        _conn = {"placed_orders": [{
            "clientOrderId": e_cid, "placed_ts": now_ms - 2 * BAR_MS,
            "side": "SELL", "qty": _E_TOTAL, "price": MARK,
            "intended_price": MARK, "order_id": _E_OID}],
            "seen_trade_ids": {}, "_f8_fills": 0}
        _trades = _e_trades()

        def _fake(method, url, headers=None, body=None, timeout=30):
            if "/fapi/v1/order" in url and "origClientOrderId" in url:
                raise tc.ApiError(-2013, "Order does not exist.")
            if "/fapi/v1/userTrades" in url:
                if "fromId" in url:
                    return []
                return list(_trades)
            raise AssertionError("unexpected Phase E call " + url)

        _buf = io.StringIO()
        with redirect_stdout(_buf):
            _out = tc.process_ttl_orders(_conn, "k", "s",
                                         fetch=_fake, cid=e_cid)
        _rows = [json.loads(_l) for _l in open(SB_FILL) if _l.strip()]
        _new = _rows[len(seed_qtys):]
        _new_fills = [_r for _r in _new if _r.get("event") == "FILL"]
        _ok = (len(_new_fills) == want_new_fills)
        if want_residual is not None:
            _ok = _ok and len(_new_fills) == 1 and abs(
                float(_new_fills[0].get("qty", -1)) - want_residual) < 1e-6
        _f8 = _out.get("_f8_fills", 0)
        if tag == "full" and _f8 != len(_trades):
            _ok = False
        log("E-%s: seed %.1f/%.1f pre-booked -> +%d FILL rows "
            "(want %d)%s _f8_fills=%s :: %s" % (
                tag, _seed_sum, _E_TOTAL, len(_new_fills),
                want_new_fills,
                (" residual=%.1f (want %.1f)" % (
                    float(_new_fills[0].get("qty", 0)) if _new_fills else 0.0,
                    want_residual) if want_residual is not None else ""),
                _f8, "PASS" if _ok else "FAIL"))
        if not _ok:
            e_fail.append("E-" + tag)

    _e_run("full", _E_QTYS, 0, None)
    _e_run("partial60", [14.7, 14.9, 14.1, 14.9, 14.5, 14.7, 14.3, 14.2,
                         3243.7], 1, 2240.0)
    # restore: Phase E re-pointed read_fill_log at the sandbox seed below
    try:
        tc.read_fill_log.__defaults__ = (_e_orig_fill_default,)
    except Exception:
        pass
    if e_fail:
        log("PHASE E VERDICT: FAIL (%s). exit 1." % ",".join(e_fail))
        return 1
    log("PHASE E VERDICT: all requested checks GREEN (full-dup + partial60). "
        "continuing to window verdict.")

    log("=" * 72)
    rearm = (n_posts >= 2 and conn_end.get("last_net") == 0 and n_f8 == 0)
    single = (n_posts == 1 and conn_end.get("last_net") == 0 and n_f8 == 0)
    v2b_fixed = (n_posts == 1 and conn_end.get("last_net") == 2 and n_f8 == 0)
    camera_fixed = (flags.camera and n_posts == 1
                    and conn_end.get("last_net") == 2 and n_f8 >= 1)
    if rearm:
        how = ("stable cid (V2A/V2B shim or V2C native): T2/T2b/T3 blocked "
               "by dup guard, re-POST only after hourly TTL-drop evicted "
               "pending (TTL re-arm survives v2a: v2b layer still needed)"
               if flags.v2a or flags.v2c or flags.v2b else
               "fresh cid per bar (C1)")
        log("VERDICT: RE-ARM LOOP REPRODUCED with current code: %d POSTs for "
            "ONE transition (net 2, last_net pinned 0), 0 visible fills "
            "(C2), %s. exit 0." % (n_posts, how))
        return 0
    if single and any(t["guard"].startswith("DUP-CID") for t in per_tick):
        log("VERDICT: single POST + dup-cid block shown (V2A-like stability "
            "from 9i within a bar); C2 blindness shown; partial insight. "
            "exit 0.")
        return 0
    if v2b_fixed:
        log("VERDICT: V2B FIXED with current code: 1 POST for ONE transition "
            "(net 2), last_net advanced to 2 via account truth, 0 visible "
            "fills (C2 blind but harmless: TTL re-arm dead). exit 0.")
        return 0
    if camera_fixed:
        log("VERDICT: CAMERA FIXED with current code: 1 POST for ONE "
            "transition (net 2), last_net advanced to 2 on the FILL path "
            "(%d FILL rows recovered via exchange orderId linkage, "
            "cio='None' everywhere: fix9-o kills C2). exit 0." % n_f8)
        return 0
    log("VERDICT: ZERO insight (0 POSTs). exit 1.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
