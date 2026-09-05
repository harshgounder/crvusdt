#!/usr/bin/env python3
"""Standalone tests for testnet-connector.py. No pytest, no network.

Run: .venv/bin/python scripts/test-testnet-connector.py
"""
import hashlib
import hmac
import importlib.util
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    'testnet_connector', os.path.join(SCRIPT_DIR, 'testnet-connector.py'))
tc = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tc)

PASS = 0
FAIL = 0


FAILED_NAMES = []
def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print('PASS: %s' % name)
    else:
        FAIL += 1
        FAILED_NAMES.append(name)
        print('FAIL: %s' % name)


# 1. signature fixture
def test_signature():
    secret = 'testsecret'
    qs = 'symbol=CRVUSDT&timestamp=1234567890'
    expected = '8b13c95d21ed0d8aa744855a95e428ebd34b44b6bcc5129f8627e389d61c2247'
    got = tc.sign(secret, qs)
    check('signature matches fixture', got == expected)
    check('signature is hex', all(c in '0123456789abcdef' for c in got))


# 2. rounding
def test_rounding():
    tick = 0.0001
    step = 0.1
    check('tick round 0.123456 -> 0.1235',
          abs(tc.round_tick(0.123456, tick) - 0.1235) < 1e-9)
    check('tick round 0.12345 -> 0.1234 (half-even)',
          abs(tc.round_tick(0.12345, tick) - 0.1234) < 1e-9)
    check('step floor 123.4567 -> 123.4',
          abs(tc.floor_step(123.4567, step) - 123.4) < 1e-9)
    check('step floor 0.05 -> 0.0',
          abs(tc.floor_step(0.05, step) - 0.0) < 1e-9)


# 3. netting
def test_netting():
    state = {
        'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'SHORT'},
            'd|BASE': {'variant': 'BASE', 'side': 'FLAT'},
        }
    }
    net = tc.compute_net(state)
    check('net of {+1,+1,-1,0} = +1', net == 1)
    order = tc.compute_delta_order(net, 0, 0.3674, 0.0001, 0.1)
    check('exactly one delta order', order is not None)
    check('delta order is BUY', order['side'] == 'BUY')
    check('delta order qty = 1 x 100/price floored',
          abs(order['qty'] - tc.floor_step(100.0 / 0.3674, 0.1)) < 1e-9)
    check('zero delta -> no order', tc.compute_delta_order(1, 1, 0.3674, 0.0001, 0.1) is None)


# 4. clientOrderId
def test_client_order_id():
    a = tc.client_order_id('candle3', 'ENTRY', 1788343200000)
    b = tc.client_order_id('candle3', 'ENTRY', 1788343200000)
    c = tc.client_order_id('candle3', 'ENTRY', 1788346800000)
    d = tc.client_order_id('wr14', 'ENTRY', 1788343200000)
    check('deterministic', a == b)
    check('distinct per bar', a != c)
    check('distinct per strategy', a != d)
    check('length 20', len(a) == 20)


# 5. slippage math
def test_slippage():
    check('long fill above intended = positive bps',
          tc.slippage_bps('LONG', 0.37, 0.36) > 0)
    check('long fill below intended = negative bps',
          tc.slippage_bps('LONG', 0.35, 0.36) < 0)
    check('short fill below intended = positive bps',
          tc.slippage_bps('SHORT', 0.35, 0.36) > 0)
    check('short fill above intended = negative bps',
          tc.slippage_bps('SHORT', 0.37, 0.36) < 0)
    check('exact value', abs(tc.slippage_bps('LONG', 0.36, 0.36) - 0.0) < 1e-9)


# 6. halt file: --live refuses
def test_halt(tmpdir):
    halt_path = os.path.join(tmpdir, 'halt.json')
    with open(halt_path, 'w') as f:
        json.dump({'halted_until': 9999999999999, 'reason': 'test'}, f)
    halt = tc.load_halt(halt_path)
    check('halt file loads', halt is not None and halt['reason'] == 'test')
    check('halt active', halt['halted_until'] > 0)
    # fix9-e: expired halt proceeds down the normal path, unexpired still halts
    import io
    import time as _time
    orig_time = _time.time
    now = 1788364800000.0
    halt_e = os.path.join(tmpdir, 'halt-expired.json')
    halt_a = os.path.join(tmpdir, 'halt-active.json')
    conn_e = os.path.join(tmpdir, 'connector-state-halt-e.json')
    state_e = os.path.join(tmpdir, 'state-halt-e.json')
    fill_e = os.path.join(tmpdir, 'fill-log-halt-e.jsonl')
    income_e = os.path.join(tmpdir, 'income-halt-e.jsonl')
    for p in (halt_e, halt_a, conn_e, state_e, fill_e, income_e):
        if os.path.exists(p):
            os.remove(p)
    orig_halt = tc.HALT_PATH
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_state = tc.STATE_PATH
    orig_fill = tc.FILL_LOG_PATH
    orig_income = tc.INCOME_LOG_PATH
    orig_stdout = sys.stdout
    try:
        _time.time = lambda: now / 1000.0
        with open(state_e, 'w') as f:
            json.dump({'last_ts': now, 'positions': {}}, f)
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': 0,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0}, conn_e)
        tc.HALT_PATH = halt_e
        tc.CONNECTOR_STATE_PATH = conn_e
        tc.STATE_PATH = state_e
        tc.FILL_LOG_PATH = fill_e
        tc.INCOME_LOG_PATH = income_e

        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '0.0',
                          'positionSide': 'LONG', 'markPrice': '0.36',
                          'marginType': 'cross'}]
            if 'openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        # (1) expired halt: halted_until in the past -> normal path
        with open(halt_e, 'w') as f:
            json.dump({'halted_until': int(now - 1000), 'reason': 'test-expired'}, f)
        buf = io.StringIO()
        sys.stdout = buf
        try:
            rc_e = tc.run_live('k', 's', fake_fetch)
        finally:
            sys.stdout = orig_stdout
        out_e = buf.getvalue()
        check('halt expired proceeds (no HALTED line)', 'HALTED' not in out_e)
        check('halt expired file deleted', not os.path.exists(halt_e))
        check('halt expired reaches live path', rc_e == 0 and 'LIVE' in out_e)
        # (2) unexpired halt: far-future halted_until -> still halts
        with open(halt_a, 'w') as f:
            json.dump({'halted_until': int(now + 86400000), 'reason': 'test-active'}, f)
        tc.HALT_PATH = halt_a
        calls = []
        def no_net_fetch(method, url, headers=None, body=None, timeout=30):
            calls.append(url)
            return {}
        buf2 = io.StringIO()
        sys.stdout = buf2
        try:
            rc_a = tc.run_live('k', 's', no_net_fetch)
        finally:
            sys.stdout = orig_stdout
        out_a = buf2.getvalue()
        check('halt unexpired still prints HALTED', 'HALTED' in out_a)
        check('halt unexpired exits 0', rc_a == 0)
        check('halt unexpired file kept', os.path.exists(halt_a))
    finally:
        _time.time = orig_time
        tc.HALT_PATH = orig_halt
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.STATE_PATH = orig_state
        tc.FILL_LOG_PATH = orig_fill
        tc.INCOME_LOG_PATH = orig_income
        sys.stdout = orig_stdout


# 7. dry-run default
def test_parse_args():
    check('no flags = dry-run', tc.parse_args([]) == 'dry-run')
    check('--dry-run = dry-run', tc.parse_args(['--dry-run']) == 'dry-run')
    check('--live = live', tc.parse_args(['--live']) == 'live')
    check('--reconcile = reconcile', tc.parse_args(['--reconcile']) == 'reconcile')
    check('--status = status', tc.parse_args(['--status']) == 'status')


# 8. deterministic net clientOrderId (stable per transition: same net -> same id across bars)
def test_net_client_order_id():
    a = tc.net_client_order_id(1, 1788343200000)
    b = tc.net_client_order_id(1, 1788343200000)
    c = tc.net_client_order_id(1, 1788346800000)
    d = tc.net_client_order_id(2, 1788343200000)
    check('net id deterministic', a == b)
    check('net id stable per transition', a == c)
    check('net id distinct per net', a != d)
    check('net id length 20', len(a) == 20)


# 9. midnight math across month boundary
def test_midnight_math():
    import time as _time
    orig = _time.time
    try:
        _time.time = lambda: 1788307140000.0 / 1000.0
        payload = tc.write_halt('test', '/tmp/opencode/halt-test.json')
        halted = payload['halted_until']
        check('halted_until is a multiple of a day', halted % 86400000 == 0)
        check('halted_until is after now', halted > 1788307140000)
        check('halted_until is next midnight', halted == 1788307140000 - 1788307140000 % 86400000 + 86400000)
    finally:
        _time.time = orig


# 10. TTL logic: NEW -> cancel path; FILLED -> fill-log with slippage
def test_ttl_logic(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    fill_path = os.path.join(tmpdir, 'fill-log-test.jsonl')
    if os.path.exists(fill_path):
        os.remove(fill_path)
    orig_fill = tc.FILL_LOG_PATH
    tc.FILL_LOG_PATH = fill_path
    try:
        _time.time = lambda: now / 1000.0
        conn = {'placed_orders': [
            {'clientOrderId': 'cid_new', 'placed_ts': now - 2 * tc.BAR_MS,
             'side': 'BUY', 'qty': 100.0, 'price': 0.36},
            {'clientOrderId': 'cid_filled', 'placed_ts': now - 2 * tc.BAR_MS,
             'side': 'BUY', 'qty': 100.0, 'price': 0.36},
        ]}
        calls = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            calls.append(url)
            if 'origClientOrderId=cid_new' in url:
                return {'status': 'NEW', 'orderId': 1}
            if 'origClientOrderId=cid_filled' in url:
                return {'status': 'FILLED', 'orderId': 2,
                        'avgPrice': '0.37', 'executedQty': '100.0',
                        'updateTime': now}
            if '/allOpenOrders' in url:
                return {}
            return {}
        tc.process_ttl_orders(conn, 'k', 's', fake_fetch)
        check('NEW order dropped from tracking', all(o['clientOrderId'] != 'cid_new' for o in conn['placed_orders']))
        check('FILLED order dropped from tracking', all(o['clientOrderId'] != 'cid_filled' for o in conn['placed_orders']))
        fills = tc.read_fill_log(fill_path)
        new_fills = [f for f in fills if f.get('clientOrderId') in ('cid_new', 'cid_filled')]
        check('NEW order produced SKIPPED row', any(f.get('clientOrderId') == 'cid_new' and f.get('event') == 'SKIPPED' for f in new_fills))
        filled = [f for f in new_fills if f.get('clientOrderId') == 'cid_filled']
        check('FILLED order produced FILL row', len(filled) == 1)
        check('FILL row has slippage_bps', 'slippage_bps' in filled[0])
        check('FILL slippage positive (0.37 vs 0.36)', filled[0]['slippage_bps'] > 0)
    finally:
        _time.time = orig
        tc.FILL_LOG_PATH = orig_fill


# 11. kill switch: realized PnL <= -50 -> halt + close + exit 0
def test_kill_switch(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    halt_path = os.path.join(tmpdir, 'halt.json')
    if os.path.exists(halt_path):
        os.remove(halt_path)
    orig_halt = tc.HALT_PATH
    orig_conn = tc.CONNECTOR_STATE_PATH
    conn_path = os.path.join(tmpdir, 'connector-state.json')
    if os.path.exists(conn_path):
        os.remove(conn_path)
    tc.HALT_PATH = halt_path
    tc.CONNECTOR_STATE_PATH = conn_path
    try:
        _time.time = lambda: now / 1000.0
        calls = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            calls.append(url)
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '-30.0'},
                        {'time': now, 'income': '-30.0'}]
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '100.0',
                         'positionSide': 'LONG', 'markPrice': '0.36'}]
            if '/fapi/v1/allOpenOrders' in url:
                return {}
            if '/fapi/v1/order' in url and 'reduceOnly' in url:
                return {}
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        check('kill switch exits 0', rc == 0)
        check('halt file written', os.path.exists(halt_path))
        halt = tc.load_halt(halt_path)
        check('halt reason set', halt and 'PnL' in halt.get('reason', ''))
        check('close attempted', any('reduceOnly' in u for u in calls))
    finally:
        _time.time = orig
        tc.HALT_PATH = orig_halt
        tc.CONNECTOR_STATE_PATH = orig_conn


# 12. FIX A: slippage measures fill vs intended tracked price
def test_fix_a_slippage_intent(tmpdir):
    fill_path = os.path.join(tmpdir, 'fill-log-fixa.jsonl')
    if os.path.exists(fill_path):
        os.remove(fill_path)
    orig_fill = tc.FILL_LOG_PATH
    tc.FILL_LOG_PATH = fill_path
    try:
        conn = {'placed_orders': [
            {'clientOrderId': 'cid_tracked', 'price': 0.3600}],
            'last_net': 0, 'last_bar_ts': 0, 'consec_errors': 0}
        calls = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            calls.append(url)
            if '/fapi/v1/userTrades' in url:
                return [{'id': 1, 'clientOrderId': 'cid_tracked',
                         'orderId': 100, 'side': 'BUY', 'price': '0.3610',
                         'qty': '100.0', 'time': 1788364800000,
                         'commission': '0.0'}]
            return []
        tc.append_fills_from_trades(conn, 'k', 's', fake_fetch)
        fills = tc.read_fill_log(fill_path)
        check('FIX A: FILL row recorded', len(fills) == 1)
        row = fills[0]
        check('FIX A: intended = tracked order price', abs(row['intended_price'] - 0.3600) < 1e-9)
        check('FIX A: filled = trade price', abs(row['filled_price'] - 0.3610) < 1e-9)
        expected_bps = (0.3610 - 0.3600) / 0.3600 * 10000.0
        check('FIX A: slippage ~ +27.7 bps',
              abs(row['slippage_bps'] - expected_bps) < 0.5)
        check('FIX A: slippage strictly positive', row['slippage_bps'] > 27.0)
    finally:
        tc.FILL_LOG_PATH = orig_fill


# 13. FIX A: no intent ref -> slippage null + note
def test_fix_a_no_intent_ref(tmpdir):
    fill_path = os.path.join(tmpdir, 'fill-log-nointent.jsonl')
    if os.path.exists(fill_path):
        os.remove(fill_path)
    orig_fill = tc.FILL_LOG_PATH
    tc.FILL_LOG_PATH = fill_path
    try:
        conn = {'placed_orders': [], 'last_net': 0, 'last_bar_ts': 0, 'consec_errors': 0}
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/userTrades' in url:
                return [{'id': 2, 'clientOrderId': 'orphan_cid',
                         'orderId': 200, 'side': 'SELL', 'price': '0.35',
                         'qty': '50.0', 'time': 1788364800000,
                         'commission': '0.0'}]
            return []
        tc.append_fills_from_trades(conn, 'k', 's', fake_fetch)
        fills = tc.read_fill_log(fill_path)
        # orphan cid not in known -> should be skipped entirely
        check('FIX A: unknown cid skipped', len(fills) == 0)
    finally:
        tc.FILL_LOG_PATH = orig_fill


# 14. FIX B: reconcile baseline = last known net, not target
def test_fix_b_reconcile_baseline():
    net = 3
    last_net = 0
    actual_qty = 0.0
    mark = 0.36
    expected_baseline_qty, drift = tc.reconcile(net, mark, actual_qty, 0.0001, 0.1, last_net)
    check('FIX B: baseline qty = last_net (0) not target', abs(expected_baseline_qty) < 1e-9)
    check('FIX B: drift = 0 (not blocked)', abs(drift) < 1e-9)
    check('FIX B: within drift limit', abs(drift) <= tc.DRIFT_LIMIT)
    delta_order = tc.compute_delta_order(net, last_net, mark, 0.0001, 0.1)
    check('FIX B: delta order computed (not blocked)', delta_order is not None)
    check('FIX B: delta order BUY', delta_order['side'] == 'BUY')


# 15. FIX C: consecutive-error counter persists and halts after 3
def test_fix_c_persistent_error_count(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    halt_path = os.path.join(tmpdir, 'halt-fixc.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fixc.json')
    for p in (halt_path, conn_path):
        if os.path.exists(p):
            os.remove(p)
    orig_halt = tc.HALT_PATH
    orig_conn = tc.CONNECTOR_STATE_PATH
    tc.HALT_PATH = halt_path
    tc.CONNECTOR_STATE_PATH = conn_path
    try:
        _time.time = lambda: now / 1000.0

        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            # fail the live order path fetch calls
            if '/fapi/v1/leverage' in url:
                raise tc.ApiError(-1001, 'force fail')
            return []

        # run 1: error, no halt yet
        rc1 = tc.run_live('k', 's', fake_fetch)
        c1 = tc.load_connector_state(conn_path)
        check('FIX C: rc still run-through after 1 error', rc1 == 1)
        check('FIX C: counter persisted = 1', c1.get('consec_errors') == 1)
        check('FIX C: halt not yet written', not os.path.exists(halt_path))

        # run 2: second error
        rc2 = tc.run_live('k', 's', fake_fetch)
        c2 = tc.load_connector_state(conn_path)
        check('FIX C: counter carried to 2', c2.get('consec_errors') == 2)
        check('FIX C: halt not yet written after 2', not os.path.exists(halt_path))

        # run 3: third error -> halt
        rc3 = tc.run_live('k', 's', fake_fetch)
        c3 = tc.load_connector_state(conn_path)
        check('FIX C: counter at 3', c3.get('consec_errors') == 3)
        halt = tc.load_halt(halt_path)
        check('FIX C: halt written after 3', halt is not None)
        check('FIX C: halt reason set', 'API' in halt.get('reason', ''))
    finally:
        _time.time = orig
        tc.HALT_PATH = orig_halt
        tc.CONNECTOR_STATE_PATH = orig_conn


# 16. FIX3-A: setup ApiError must NOT advance last_net
def test_fix3_a_setup_error_keeps_last_net(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    conn_path = os.path.join(tmpdir, 'connector-state-fix3a.json')
    if os.path.exists(conn_path):
        os.remove(conn_path)
    orig_conn = tc.CONNECTOR_STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    try:
        _time.time = lambda: now / 1000.0
        # seed a state with last_net already advanced to 2
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': 0,
                                 'last_net': 2, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0}, conn_path)
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                raise tc.ApiError(-1001, 'setup fail')
            return []
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        check('FIX3-A: setup error keeps last_net unchanged', c.get('last_net') == 2)
        check('FIX3-A: setup error bumps consec_errors', c.get('consec_errors') == 1)
        check('FIX3-A: setup error returns 1', rc == 1)
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn


# 17. FIX3-B: GTX clamp BUY
def test_fix3_b_gtx_clamp_buy(tmpdir):
    placed, clamped = tc.clamp_gtx('BUY', 0.3641, {'bid': 0.3540, 'ask': 0.3542}, 0.0001)
    check('FIX3-B: BUY clamped to ask - tick', abs(placed - 0.3541) < 1e-9)
    check('FIX3-B: BUY clamp flagged', clamped is True)


# 18. FIX3-B: GTX clamp SELL
def test_fix3_b_gtx_clamp_sell(tmpdir):
    placed, clamped = tc.clamp_gtx('SELL', 0.3400, {'bid': 0.3540, 'ask': 0.3542}, 0.0001)
    check('FIX3-B: SELL clamped to bid + tick', abs(placed - 0.3541) < 1e-9)
    check('FIX3-B: SELL clamp flagged', clamped is True)


# 19. FIX3-B: already-passive price unchanged
def test_fix3_b_gtx_clamp_passive(tmpdir):
    placed, clamped = tc.clamp_gtx('BUY', 0.3500, {'bid': 0.3540, 'ask': 0.3542}, 0.0001)
    check('FIX3-B: passive BUY unchanged', abs(placed - 0.3500) < 1e-9)
    check('FIX3-B: passive BUY not flagged', clamped is False)
    placed2, clamped2 = tc.clamp_gtx('SELL', 0.3600, {'bid': 0.3540, 'ask': 0.3542}, 0.0001)
    check('FIX3-B: passive SELL unchanged', abs(placed2 - 0.3600) < 1e-9)
    check('FIX3-B: passive SELL not flagged', clamped2 is False)


# 20. FIX3-C: place_order ApiError prints the error line
def test_fix3_c_order_error_printed(tmpdir):
    import io
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix3c.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix3c.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix3c.jsonl')
    for p in (state_path, conn_path, book_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.3641}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'LONG'},
        }}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    orig_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    try:
        _time.time = lambda: now / 1000.0
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '0.0',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url and 'reduceOnly' in url:
                return {}
            if '/fapi/v1/order' in url:
                raise tc.ApiError(-2010, 'would cross')
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        out = buf.getvalue()
        check('FIX3-C: order API error line printed', 'order API error: API error -2010: would cross' in out)
        check('FIX3-C: clamp note printed', '(clamped from 0.3641 to 0.3541, reason: post-only guard)' in out)
    finally:
        sys.stdout = orig_stdout
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state


# 21. FIX D: float-noise serialization formatter
def test_fix_d_formatter():
    check('FIX D: qty 823.9000000000001 @ step 0.1 -> 823.9',
          tc.format_qty(823.9000000000001, 0.1) == '823.9')
    check('FIX D: price 0.35340000000000003 @ tick 0.0001 -> 0.3534',
          tc.format_price(0.35340000000000003, 0.0001) == '0.3534')
    check('FIX D: qty 100.0 @ step 0.1 -> 100.0',
          tc.format_qty(100.0, 0.1) == '100.0')
    check('FIX D: price 0.36 @ tick 0.0001 -> 0.3600',
          tc.format_price(0.36, 0.0001) == '0.3600')


# 22. FIX5-A: -1102 + pos cross -> soft success, no halt, consec unchanged
def test_fix5_a_1102_cross_soft_success(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    conn_path = os.path.join(tmpdir, 'connector-state-fix5a.json')
    halt_path = os.path.join(tmpdir, 'halt-fix5a.json')
    for p in (conn_path, halt_path):
        if os.path.exists(p):
            os.remove(p)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_halt = tc.HALT_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.HALT_PATH = halt_path
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': 0,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 2}, conn_path)
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                raise tc.ApiError(-1102, 'quirk')
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '0.0',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        check('FIX5-A: -1102 cross proceeds past setup (rc 0)', rc == 0)
        check('FIX5-A: consec_errors not incremented (reset to 0 on success)', c.get('consec_errors') == 0)
        check('FIX5-A: no halt written', not os.path.exists(halt_path))
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.HALT_PATH = orig_halt


# 23. FIX5-B: -1102 + pos ISOLATED -> exit 1 with flip message
def test_fix5_b_1102_isolated_exit1(tmpdir):
    import io
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    conn_path = os.path.join(tmpdir, 'connector-state-fix5b.json')
    if os.path.exists(conn_path):
        os.remove(conn_path)
    orig_conn = tc.CONNECTOR_STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    orig_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': 0,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0}, conn_path)
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                raise tc.ApiError(-1102, 'quirk')
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '0.0',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'ISOLATED'}]
            return []
        rc = tc.run_live('k', 's', fake_fetch)
        out = buf.getvalue()
        check('FIX5-B: -1102 isolated exits 1', rc == 1)
        check('FIX5-B: flip message printed', 'Flip to CROSS in the UI' in out)
    finally:
        sys.stdout = orig_stdout
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn


# 24. FIX6-A: -2013 + userTrades 2 matching fills -> FILL row with VWAP
def test_fix6_a_archived_filled(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    fill_path = os.path.join(tmpdir, 'fill-log-fix6a.jsonl')
    if os.path.exists(fill_path):
        os.remove(fill_path)
    orig_fill = tc.FILL_LOG_PATH
    tc.FILL_LOG_PATH = fill_path
    try:
        _time.time = lambda: now / 1000.0
        conn = {'placed_orders': [
            {'clientOrderId': 'cid_arch', 'placed_ts': now - 2 * tc.BAR_MS,
             'side': 'BUY', 'qty': 100.0, 'price': 0.36}]}
        calls = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            calls.append(url)
            if 'origClientOrderId=cid_arch' in url:
                raise tc.ApiError(-2013, 'Order does not exist')
            if '/fapi/v1/userTrades' in url:
                return [{'id': 1, 'clientOrderId': 'cid_arch', 'orderId': 7,
                         'side': 'BUY', 'price': '0.35', 'qty': '40.0',
                         'time': now, 'commission': '0.01'},
                        {'id': 2, 'clientOrderId': 'cid_arch', 'orderId': 7,
                         'side': 'BUY', 'price': '0.37', 'qty': '60.0',
                         'time': now, 'commission': '0.02'}]
            return []
        tc.process_ttl_orders(conn, 'k', 's', fake_fetch)
        check('FIX6-A: placed_orders emptied', len(conn['placed_orders']) == 0)
        fills = tc.read_fill_log(fill_path)
        check('FIX6-A: one FILL row', len(fills) == 1)
        row = fills[0]
        check('FIX6-A: event FILL', row['event'] == 'FILL')
        check('FIX6-A: qty = sum (100)', abs(row['qty'] - 100.0) < 1e-9)
        vwap = (0.35 * 40.0 + 0.37 * 60.0) / 100.0
        check('FIX6-A: filled_price = VWAP', abs(row['filled_price'] - vwap) < 1e-9)
        check('FIX6-A: intended_price = tracked price', abs(row['intended_price'] - 0.36) < 1e-9)
        check('FIX6-A: commission = sum', abs(row['commission'] - 0.03) < 1e-9)
        expected_bps = (vwap - 0.36) / 0.36 * 10000.0
        check('FIX6-A: slippage_bps correct', abs(row['slippage_bps'] - expected_bps) < 0.5)
    finally:
        _time.time = orig
        tc.FILL_LOG_PATH = orig_fill


# 25. FIX6-B: -2013 + no matching trades -> SKIPPED ARCHIVED_NO_FILLS
def test_fix6_b_archived_no_fills(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    fill_path = os.path.join(tmpdir, 'fill-log-fix6b.jsonl')
    if os.path.exists(fill_path):
        os.remove(fill_path)
    orig_fill = tc.FILL_LOG_PATH
    tc.FILL_LOG_PATH = fill_path
    try:
        _time.time = lambda: now / 1000.0
        conn = {'placed_orders': [
            {'clientOrderId': 'cid_arch2', 'placed_ts': now - 2 * tc.BAR_MS,
             'side': 'SELL', 'qty': 50.0, 'price': 0.40}]}
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if 'origClientOrderId=cid_arch2' in url:
                raise tc.ApiError(-2013, 'Order does not exist')
            if '/fapi/v1/userTrades' in url:
                return [{'id': 9, 'clientOrderId': 'other_cid', 'orderId': 8,
                         'side': 'SELL', 'price': '0.40', 'qty': '50.0',
                         'time': now, 'commission': '0.0'}]
            return []
        tc.process_ttl_orders(conn, 'k', 's', fake_fetch)
        check('FIX6-B: placed_orders emptied', len(conn['placed_orders']) == 0)
        fills = tc.read_fill_log(fill_path)
        check('FIX6-B: one SKIPPED row', len(fills) == 1)
        row = fills[0]
        check('FIX6-B: event SKIPPED', row['event'] == 'SKIPPED')
        check('FIX6-B: reason ARCHIVED_NO_FILLS', row['reason'] == 'ARCHIVED_NO_FILLS')
        check('FIX6-B: filled_price None', row['filled_price'] is None)
    finally:
        _time.time = orig
        tc.FILL_LOG_PATH = orig_fill


# 26. FIX6-C: book changes net 0 -> 3, position static, no tracked order:
#     the delta order must be PLACED and last_net must NOT advance until fill
def test_fix6_c_mirror_in_sync(tmpdir):
    import io
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix6c.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix6c.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix6c.jsonl')
    for p in (state_path, conn_path, book_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'LONG'},
        }}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    orig_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0,
                                 'last_confirmed_qty': 0.0}, conn_path)
        placed = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT',
                         'positionAmt': '0.0',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url:
                placed.append(url)
                return {}
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        out = buf.getvalue()
        check('FIX6-C: BUY delta order placed for net 3', len(placed) == 1)
        check('FIX6-C: last_net NOT advanced without fill', c.get('last_net') == 0)
        check('FIX6-C: exit 0', rc == 0)
        check('FIX6-C: sync message not printed', 'mirror in sync' not in out)
    finally:
        sys.stdout = orig_stdout
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state


# 27. FIX8-A: book net 3 -> 0 while position static, no tracked order:
#     place SELL delta order, do NOT advance last_net before fill, exit 0
def test_fix8_a_delta_placed_no_advance(tmpdir):
    import io
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix8a.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix8a.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix8a.jsonl')
    for p in (state_path, conn_path, book_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {}}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    orig_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 3, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0,
                                 'last_confirmed_qty': 823.9}, conn_path)
        placed = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '823.9',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url:
                placed.append(url)
                return {}
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        check('FIX8-A: SELL delta order placed', len(placed) == 1)
        check('FIX8-A: last_net NOT advanced before fill', c.get('last_net') == 3)
        check('FIX8-A: exit 0', rc == 0)
        check('FIX8-A: no reduce-only halt', 'RECONCILE' not in buf.getvalue())
    finally:
        sys.stdout = orig_stdout
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state


# 28. FIX8-B: delta order SKIPPED (TTL expired, no fill) -> last_net unchanged,
#     fill-log gains SKIPPED row, next tick places a fresh order for same delta
def test_fix8_b_skipped_no_advance(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix8b.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix8b.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix8b.jsonl')
    fill_path = os.path.join(tmpdir, 'fill-log-fix8b.jsonl')
    for p in (state_path, conn_path, book_path, fill_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {}}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    orig_fill = tc.FILL_LOG_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    tc.FILL_LOG_PATH = fill_path
    try:
        _time.time = lambda: now / 1000.0
        cid = tc.net_client_order_id(0, now)
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 3, 'filters': None,
                                 'placed_orders': [{'clientOrderId': cid,
                                                    'placed_ts': now - 2 * tc.BAR_MS,
                                                    'side': 'SELL', 'qty': 833.3,
                                                    'price': 0.36}],
                                 'consec_errors': 0,
                                 'last_confirmed_qty': 823.9}, conn_path)
        placed = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '823.9',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if 'origClientOrderId=' + cid in url:
                return {'status': 'CANCELED', 'orderId': 1}
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url:
                placed.append(url)
                return {}
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        fills = tc.read_fill_log(fill_path)
        skipped = [f for f in fills if f.get('event') == 'SKIPPED']
        check('FIX8-B: SKIPPED row logged', len(skipped) == 1)
        check('FIX8-B: last_net unchanged (no advance on skip)', c.get('last_net') == 3)
        check('FIX8-B: fresh delta order placed', len(placed) == 1)
        check('FIX8-B: exit 0', rc == 0)
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state
        tc.FILL_LOG_PATH = orig_fill


# 29. FIX8-C: order FILLS -> last_net advances, fill-log gains FILL row,
#     last_confirmed_qty written to actual post-fill qty
def test_fix8_c_fill_advances(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix8c.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix8c.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix8c.jsonl')
    fill_path = os.path.join(tmpdir, 'fill-log-fix8c.jsonl')
    for p in (state_path, conn_path, book_path, fill_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'LONG'},
        }}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    orig_fill = tc.FILL_LOG_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    tc.FILL_LOG_PATH = fill_path
    try:
        _time.time = lambda: now / 1000.0
        cid = tc.net_client_order_id(3, now)
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [{'clientOrderId': cid,
                                                    'placed_ts': now - 2 * tc.BAR_MS,
                                                    'side': 'BUY', 'qty': 833.3,
                                                    'price': 0.36}],
                                 'consec_errors': 0,
                                 'last_confirmed_qty': 0.0}, conn_path)
        placed = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '833.3',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if 'origClientOrderId=' + cid in url:
                return {'status': 'FILLED', 'orderId': 2,
                        'avgPrice': '0.37', 'executedQty': '833.3',
                        'updateTime': now}
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url:
                placed.append(url)
                return {}
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        fills = tc.read_fill_log(fill_path)
        filled = [f for f in fills if f.get('event') == 'FILL']
        check('FIX8-C: FILL row logged', len(filled) == 1)
        check('FIX8-C: last_net advanced to 3', c.get('last_net') == 3)
        check('FIX8-C: last_confirmed_qty written', abs(c.get('last_confirmed_qty') - 833.3) < 1e-9)
        check('FIX8-C: no duplicate order placed', len(placed) == 0)
        check('FIX8-C: exit 0', rc == 0)
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state
        tc.FILL_LOG_PATH = orig_fill


# 30. FIX8-D: EXACT live corrupted state. net == last_net == 0, actual 823.9,
#     last_confirmed_qty 823.9. Reduce-only SELL 823.9 placed, no rc 2 halt,
#     and after fill-resolution last_confirmed_qty becomes 0.0 + EXIT FILL row
def test_fix8_d_live_corrupted_reduce_only(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix8d.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix8d.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix8d.jsonl')
    fill_path = os.path.join(tmpdir, 'fill-log-fix8d.jsonl')
    for p in (state_path, conn_path, book_path, fill_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.355}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {}}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    orig_fill = tc.FILL_LOG_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    tc.FILL_LOG_PATH = fill_path
    try:
        _time.time = lambda: now / 1000.0
        cid = tc.net_client_order_id(0, now)
        state = {'placed': False, 'qty': 823.9}
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0,
                                 'last_confirmed_qty': 823.9}, conn_path)
        placed = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': repr(state['qty']),
                         'positionSide': 'LONG', 'markPrice': '0.355',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3500', 'askPrice': '0.3510'}
            if '/fapi/v1/order' in url and 'reduceOnly' in url:
                state['placed'] = True
                state['qty'] = 0.0
                placed.append(url)
                return {}
            if '/fapi/v1/order' in url:
                return {}
            if '/fapi/v1/userTrades' in url and state['placed']:
                return [{'id': 1, 'clientOrderId': cid, 'orderId': 9,
                         'side': 'SELL', 'price': '0.3505', 'qty': '823.9',
                         'time': now, 'commission': '0.0'}]
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        # tick 1: place reduce-only order, no halt
        rc1 = tc.run_live('k', 's', fake_fetch)
        c1 = tc.load_connector_state(conn_path)
        check('FIX8-D: reduce-only SELL placed', len(placed) == 1)
        check('FIX8-D: no rc 2 halt on drift', rc1 == 0)
        check('FIX8-D: last_net stays 0', c1.get('last_net') == 0)
        # tick 2: order resolved as filled -> last_confirmed_qty -> 0.0
        rc2 = tc.run_live('k', 's', fake_fetch)
        c2 = tc.load_connector_state(conn_path)
        fills = tc.read_fill_log(fill_path)
        filled = [f for f in fills if f.get('event') == 'FILL']
        check('FIX8-D: EXIT FILL row logged', len(filled) == 1)
        check('FIX8-D: last_confirmed_qty becomes 0.0', abs(c2.get('last_confirmed_qty') - 0.0) < 1e-9)
        check('FIX8-D: exit 0', rc2 == 0)
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state
        tc.FILL_LOG_PATH = orig_fill


# 30b. FIX9-A: crash-between-append-and-save recovery. Fill row already in
#     log (sig match), _f8_fills absent -> logged-hit path must still count
#     the fill for cid so transition can advance.
def test_fix9_a_crash_recovery_fills_counter(tmpdir):
    now = 1788364800000.0
    fill_path = os.path.join(tmpdir, 'fill-log-fix9a.jsonl')
    if os.path.exists(fill_path):
        os.remove(fill_path)
    orig_fill = tc.FILL_LOG_PATH
    tc.FILL_LOG_PATH = fill_path
    # read_fill_log() binds its default path at import time, so route its
    # no-arg internal reads to the temp log for this test (same override idea).
    orig_read = tc.read_fill_log
    tc.read_fill_log = lambda path=fill_path: orig_read(path)
    try:
        cid = tc.net_client_order_id(0, now)
        trade = {'id': 1, 'clientOrderId': cid, 'orderId': 9,
                 'side': 'SELL', 'price': '0.3505', 'qty': '823.9',
                 'time': now, 'commission': '0.0'}
        with open(fill_path, 'w') as f:
            f.write(json.dumps({'ts': now, 'clientOrderId': cid,
                                'strategy': 'net', 'event': 'FILL',
                                'side': 'SELL', 'intended_price': 0.355,
                                'filled_price': 0.3505, 'qty': 823.9,
                                'slippage_bps': -126.76, 'commission': 0.0,
                                'order_id': 9}) + '\n')
        before = tc.read_fill_log(fill_path)
        conn = {'placed_orders': [{'clientOrderId': cid,
                                   'placed_ts': now,
                                   'side': 'SELL', 'qty': 823.9,
                                   'price': 0.355}],
                'last_net': 0, 'last_bar_ts': now, 'consec_errors': 0}
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/userTrades' in url:
                return [dict(trade)]
            return []
        tc.append_fills_from_trades(conn, 'k', 's', fake_fetch, cid)
        after = tc.read_fill_log(fill_path)
        check('FIX9-A: no duplicate FILL row appended', len(after) == len(before))
        check('FIX9-A: _f8_fills counted on logged-hit path', conn.get('_f8_fills') == 1)
        pkey = '%s|%s|%s|%s|%s|%s' % (
            cid, trade.get('id'), trade.get('orderId'),
            trade.get('price'), trade.get('qty'), trade.get('time'))
        seen = conn.get('seen_trade_ids', {})
        check('FIX9-A: seen_trade_ids contains pkey', pkey in seen.get(cid, []))
    finally:
        tc.read_fill_log = orig_read
        tc.FILL_LOG_PATH = orig_fill


# 30c. FIX9-B: restart race guard (PROBE-A). Fill lands within TTL, next
#     tick must place ZERO new orders (exactly 1 POST total across 2 ticks).
def test_fix9_b_restart_race_guard(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix9b.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix9b.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix9b.jsonl')
    fill_path = os.path.join(tmpdir, 'fill-log-fix9b.jsonl')
    for p in (state_path, conn_path, book_path, fill_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'LONG'},
        }}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    orig_fill = tc.FILL_LOG_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    tc.FILL_LOG_PATH = fill_path
    orig_read = tc.read_fill_log
    tc.read_fill_log = lambda path=fill_path: orig_read(path)
    orig_rb = tc.read_book
    tc.read_book = lambda path=book_path: orig_rb(path)
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0,
                                 'last_confirmed_qty': 0.0}, conn_path)
        cid = tc.net_client_order_id(3, now)
        trade = {'id': 1, 'clientOrderId': cid, 'orderId': 2,
                 'side': 'BUY', 'price': '0.36', 'qty': '833.3',
                 'time': now, 'commission': '0.0'}
        phase = {'n': 1}
        posts = []
        status_queries = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                amt = '0.0' if phase['n'] == 1 else '833.3'
                return [{'symbol': 'CRVUSDT', 'positionAmt': amt,
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if 'origClientOrderId=' + cid in url:
                status_queries.append(url)
                return {'status': 'FILLED', 'orderId': 2,
                        'avgPrice': '0.36', 'executedQty': '833.3',
                        'updateTime': now}
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url and method == 'POST':
                posts.append(url)
                return {}
            if '/fapi/v1/order' in url:
                return {}
            if '/fapi/v1/userTrades' in url:
                if phase['n'] == 1:
                    return []
                return [dict(trade)]
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc1 = tc.run_live('k', 's', fake_fetch)
        check('FIX9-B: tick1 places one delta order', len(posts) == 1)
        check('FIX9-B: tick1 exit 0', rc1 == 0)
        phase['n'] = 2
        rc2 = tc.run_live('k', 's', fake_fetch)
        c2 = tc.load_connector_state(conn_path)
        fills = tc.read_fill_log(fill_path)
        filled = [f for f in fills if f.get('event') == 'FILL']
        check('FIX9-B: exactly 1 POST total across 2 ticks', len(posts) == 1)
        check('FIX9-B: tick2 exit 0', rc2 == 0)
        check('FIX9-B: last_net advanced to 3', c2.get('last_net') == 3)
        check('FIX9-B: FILL row booked', len(filled) >= 1)
    finally:
        _time.time = orig
        tc.read_fill_log = orig_read
        tc.read_book = orig_rb
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state
        tc.FILL_LOG_PATH = orig_fill


# 31. FIX8-E: genuinely ambiguous drift (net != last_net, position matches
#     neither baseline) -> rc 2 operator halt
def test_fix8_e_ambiguous_halt(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix8e.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix8e.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix8e.jsonl')
    for p in (state_path, conn_path, book_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'LONG'},
        }}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0,
                                 'last_confirmed_qty': None}, conn_path)
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '500.0',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        check('FIX8-E: ambiguous drift halts rc 2', rc == 2)
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state


# 32. FIX8-F: delta == 0 and position in sync -> no orders, no state change, exit 0
def test_fix8_f_in_sync_noop(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix8f.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix8f.json')
    for p in (state_path, conn_path):
        if os.path.exists(p):
            os.remove(p)
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {}}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_state = tc.STATE_PATH
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.STATE_PATH = state_path
    try:
        _time.time = lambda: now / 1000.0
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [], 'consec_errors': 0,
                                 'last_confirmed_qty': 0.0}, conn_path)
        placed = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '0.0',
                         'positionSide': 'LONG', 'markPrice': '0.36',
                         'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if '/fapi/v1/order' in url:
                placed.append(url)
                return {}
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        rc = tc.run_live('k', 's', fake_fetch)
        c = tc.load_connector_state(conn_path)
        check('FIX8-F: no order placed', len(placed) == 0)
        check('FIX8-F: last_net unchanged at 0', c.get('last_net') == 0)
        check('FIX8-F: last_confirmed_qty unchanged', abs(c.get('last_confirmed_qty') - 0.0) < 1e-9)
        check('FIX8-F: exit 0', rc == 0)
    finally:
        _time.time = orig
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.STATE_PATH = orig_state


# 30d. FIX9-C: income dedup key uses tranId, fallback for legacy rows.
def test_fix9_c_income_dedup_key(tmpdir):
    income_path = os.path.join(tmpdir, 'income-fix9c.jsonl')
    if os.path.exists(income_path):
        os.remove(income_path)
    orig_income = tc.INCOME_LOG_PATH
    tc.INCOME_LOG_PATH = income_path
    if hasattr(tc, 'INCOME_PATH'):
        orig_ip = tc.INCOME_PATH
        tc.INCOME_PATH = income_path
    else:
        orig_ip = None
    try:
        t0 = 1788364800000
        rows = [
            {'tranId': 101, 'incomeType': 'COMMISSION',
             'income': '-0.01000000', 'time': t0, 'symbol': 'CRVUSDT'},
            {'tranId': 102, 'incomeType': 'REALIZED_PNL',
             'income': '1.50000000', 'time': t0, 'symbol': 'CRVUSDT'},
            {'tranId': 103, 'incomeType': 'COMMISSION',
             'income': '-0.02000000', 'time': t0 + 1, 'symbol': 'CRVUSDT'},
            {'tranId': 104, 'incomeType': 'REALIZED_PNL',
             'income': '-2.00000000', 'time': t0 + 2, 'symbol': 'CRVUSDT'},
        ]
        tc.append_income(rows)
        with open(income_path) as f:
            lines = [l for l in f if l.strip()]
        check('FIX9-C: same-ms COMMISSION+PNL both survive (4 rows)', len(lines) == 4)
        tc.append_income(rows)
        with open(income_path) as f:
            lines2 = [l for l in f if l.strip()]
        check('FIX9-C: re-append same 4 adds 0 rows', len(lines2) == 4)
        legacy_path = os.path.join(tmpdir, 'income-fix9c-legacy.jsonl')
        if os.path.exists(legacy_path):
            os.remove(legacy_path)
        legacy_rows = []
        for r in rows:
            legacy_rows.append({'incomeType': r['incomeType'],
                                'income': r['income'], 'time': r['time'],
                                'symbol': 'CRVUSDT'})
        with open(legacy_path, 'w') as f:
            for r in legacy_rows:
                f.write(json.dumps(r) + '\n')
        tc.INCOME_LOG_PATH = legacy_path
        if hasattr(tc, 'INCOME_PATH'):
            tc.INCOME_PATH = legacy_path
        tc.append_income(rows)
        with open(legacy_path) as f:
            lines3 = [l for l in f if l.strip()]
        check('FIX9-C: legacy rows not duplicated by tranId arrivals', len(lines3) == 4)
    finally:
        tc.INCOME_LOG_PATH = orig_income
        if orig_ip is not None:
            tc.INCOME_PATH = orig_ip


# 30e. FIX9-I: dup-cid re-POST guard. Placement would rebuild an
#     existing pending cid -> no second POST, reconcile ran, dedupe to 1.
def test_fix9_i_dup_cid_guard(tmpdir):
    import io
    import time as _time
    orig = _time.time
    now = 1788364800000.0
    state_path = os.path.join(tmpdir, 'state-fix9i.json')
    conn_path = os.path.join(tmpdir, 'connector-state-fix9i.json')
    book_path = os.path.join(tmpdir, 'paper-book-fix9i.jsonl')
    fill_path = os.path.join(tmpdir, 'fill-log-fix9i.jsonl')
    halt_path = os.path.join(tmpdir, 'halt-fix9i.json')
    for p in (state_path, conn_path, book_path, fill_path, halt_path):
        if os.path.exists(p):
            os.remove(p)
    with open(book_path, 'w') as f:
        f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
    with open(state_path, 'w') as f:
        json.dump({'last_ts': now, 'positions': {
            'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'b|BASE': {'variant': 'BASE', 'side': 'LONG'},
            'c|BASE': {'variant': 'BASE', 'side': 'LONG'},
        }}, f)
    orig_conn = tc.CONNECTOR_STATE_PATH
    orig_book = tc.BOOK_PATH
    orig_state = tc.STATE_PATH
    orig_fill = tc.FILL_LOG_PATH
    orig_halt = tc.HALT_PATH
    orig_stdout = sys.stdout
    tc.CONNECTOR_STATE_PATH = conn_path
    tc.BOOK_PATH = book_path
    tc.STATE_PATH = state_path
    tc.FILL_LOG_PATH = fill_path
    tc.HALT_PATH = halt_path
    orig_read = tc.read_fill_log
    tc.read_fill_log = lambda path=fill_path: orig_read(path)
    orig_rb = tc.read_book
    tc.read_book = lambda path=book_path: orig_rb(path)
    try:
        _time.time = lambda: now / 1000.0
        cid = tc.net_client_order_id(3, now)
        early_ts = int(now - 90000)
        late_ts = int(now - 45000)
        tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                 'last_net': 0, 'filters': None,
                                 'placed_orders': [
                                     {'clientOrderId': cid, 'placed_ts': early_ts,
                                      'side': 'BUY', 'qty': 833.3, 'price': 0.36},
                                     {'clientOrderId': cid, 'placed_ts': late_ts,
                                      'side': 'BUY', 'qty': 833.3, 'price': 0.36}],
                                 'consec_errors': 0,
                                 'last_confirmed_qty': 0.0}, conn_path)
        posts = []
        status_queries = []
        def fake_fetch(method, url, headers=None, body=None, timeout=30):
            if '/fapi/v1/positionSide/dual' in url:
                return {'dualSidePosition': False}
            if '/fapi/v1/leverage' in url:
                return {}
            if '/fapi/v1/marginType' in url:
                return {}
            if '/fapi/v2/positionRisk' in url:
                return [{'symbol': 'CRVUSDT', 'positionAmt': '0.0',
                          'positionSide': 'LONG', 'markPrice': '0.36',
                          'marginType': 'cross'}]
            if '/fapi/v1/openOrders' in url:
                return []
            if '/fapi/v1/exchangeInfo' in url:
                return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                    {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                    {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
            if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                return [{'time': now, 'income': '0.0'}]
            if 'origClientOrderId=' + cid in url:
                status_queries.append(url)
                return {'status': 'NEW', 'orderId': 5,
                        'avgPrice': '0.36', 'executedQty': '0.0',
                        'updateTime': now}
            if '/fapi/v1/ticker/bookTicker' in url:
                return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
            if '/fapi/v1/order' in url and method == 'POST':
                posts.append(url)
                return {}
            if '/fapi/v1/order' in url:
                return {}
            if '/fapi/v1/userTrades' in url:
                return []
            if '/fapi/v1/income' in url:
                return []
            return {}
        buf = io.StringIO()
        sys.stdout = buf
        try:
            rc = tc.run_live('k', 's', fake_fetch)
        finally:
            sys.stdout = orig_stdout
        out = buf.getvalue()
        c = tc.load_connector_state(conn_path)
        check('FIX9-I: no second POST for pending cid', len(posts) == 0)
        check('FIX9-I: reconcile path ran (status queried)', len(status_queries) >= 1)
        check('FIX9-I: guard line printed',
              ('dup-cid guard: %s already pending, reconciling instead' % cid) in out)
        check('FIX9-I: dedupe line printed',
              ('placed_orders deduped: %s x2' % cid) in out)
        check('FIX9-I: placed_orders collapsed to 1 entry', len(c.get('placed_orders', [])) == 1)
        kept = c.get('placed_orders', [{}])[0]
        check('FIX9-I: earliest placed_ts kept', kept.get('placed_ts') == early_ts)
        check('FIX9-I: exit 0', rc == 0)
    finally:
        _time.time = orig
        tc.read_fill_log = orig_read
        tc.read_book = orig_rb
        tc.CONNECTOR_STATE_PATH = orig_conn
        tc.BOOK_PATH = orig_book
        tc.STATE_PATH = orig_state
        tc.FILL_LOG_PATH = orig_fill
        tc.HALT_PATH = orig_halt


# 30f. FIX9-J: income backfill guard caps one tick to newest 5.
def test_fix9_j_backfill_guard(tmpdir):
    import io
    income_path = os.path.join(tmpdir, 'income-fix9j.jsonl')
    if os.path.exists(income_path):
        os.remove(income_path)
    orig_income = tc.INCOME_LOG_PATH
    tc.INCOME_LOG_PATH = income_path
    if hasattr(tc, 'INCOME_PATH'):
        orig_ip = tc.INCOME_PATH
        tc.INCOME_PATH = income_path
    else:
        orig_ip = None
    orig_stdout = sys.stdout
    try:
        base = 1788300000000
        seed = [
            {'tranId': 1, 'incomeType': 'COMMISSION',
             'income': '-0.01000000', 'time': base, 'symbol': 'CRVUSDT'},
            {'tranId': 2, 'incomeType': 'REALIZED_PNL',
             'income': '0.50000000', 'time': base, 'symbol': 'CRVUSDT'},
        ]
        tc.append_income(seed)
        batch = []
        for i in range(7):
            batch.append({'tranId': 100 + i, 'incomeType': 'COMMISSION',
                          'income': '-0.01000000',
                          'time': base - 7000 + i * 1000, 'symbol': 'CRVUSDT'})
        for i in range(3):
            batch.append({'tranId': 200 + i, 'incomeType': 'REALIZED_PNL',
                          'income': '1.00000000',
                          'time': base + 1000 + i * 1000, 'symbol': 'CRVUSDT'})
        buf = io.StringIO()
        sys.stdout = buf
        try:
            tc.append_income(batch, max_new_rows=5)
        finally:
            sys.stdout = orig_stdout
        out = buf.getvalue()
        with open(income_path) as f:
            lines = [json.loads(l) for l in f if l.strip()]
        check('FIX9-J: guard keeps exactly 5 of 10 new (7 total)', len(lines) == 7)
        kept_times = sorted([r['time'] for r in lines if r.get('tranId', 0) >= 100])
        expected5 = sorted([r['time'] for r in batch], reverse=True)[:5]
        check('FIX9-J: kept are the 5 newest', kept_times == sorted(expected5))
        check('FIX9-J: alert line printed',
              'income backfill guard: suppressed 5 of 10 new rows (stale backfill)' in out)
        check('FIX9-J: fresh rows present',
              all(t in kept_times for t in (base + 1000, base + 2000, base + 3000)))
        n_before = len(lines)
        buf2 = io.StringIO()
        sys.stdout = buf2
        try:
            tc.append_income(batch, max_new_rows=5)
        finally:
            sys.stdout = orig_stdout
        with open(income_path) as f:
            lines2 = [l for l in f if l.strip()]
        check('FIX9-J: second call adds 0 rows', len(lines2) == n_before)
    finally:
        tc.INCOME_LOG_PATH = orig_income
        if orig_ip is not None:
            tc.INCOME_PATH = orig_ip
        sys.stdout = orig_stdout


# 30g. FIX9-F: flat-side correction guard. Correction that would OPEN
#     exposure (flat account + deficit drift) goes plain (no reduceOnly).
#     Correction that would create exposure beyond the strategy baseline
#     halts with fabrication-guard rc 2 and no POST.
def test_fix9_f_flat_side_correction(tmpdir):
    import time as _time
    orig = _time.time
    now = 1788364800000.0

    def _run_case(suffix, position_amt, expect_post, expect_rc, expect_halt):
        state_path = os.path.join(tmpdir, 'state-fix9f-%s.json' % suffix)
        conn_path = os.path.join(tmpdir, 'connector-state-fix9f-%s.json' % suffix)
        book_path = os.path.join(tmpdir, 'paper-book-fix9f-%s.jsonl' % suffix)
        fill_path = os.path.join(tmpdir, 'fill-log-fix9f-%s.jsonl' % suffix)
        income_path = os.path.join(tmpdir, 'income-fix9f-%s.jsonl' % suffix)
        halt_path = os.path.join(tmpdir, 'halt-fix9f-%s.json' % suffix)
        for p in (state_path, conn_path, book_path, fill_path, income_path, halt_path):
            if os.path.exists(p):
                os.remove(p)
        with open(book_path, 'w') as f:
            f.write(json.dumps({'variant': 'BASE', 'ts': now + 3600000, 'price': 0.36}) + '\n')
        with open(state_path, 'w') as f:
            json.dump({'last_ts': now, 'positions': {
                'a|BASE': {'variant': 'BASE', 'side': 'LONG'},
            }}, f)
        orig_conn = tc.CONNECTOR_STATE_PATH
        orig_book = tc.BOOK_PATH
        orig_state = tc.STATE_PATH
        orig_fill = tc.FILL_LOG_PATH
        orig_income = tc.INCOME_LOG_PATH
        orig_halt = tc.HALT_PATH
        tc.CONNECTOR_STATE_PATH = conn_path
        tc.BOOK_PATH = book_path
        tc.STATE_PATH = state_path
        tc.FILL_LOG_PATH = fill_path
        tc.INCOME_LOG_PATH = income_path
        tc.HALT_PATH = halt_path
        orig_read = tc.read_fill_log
        tc.read_fill_log = lambda path=fill_path: orig_read(path)
        orig_rb = tc.read_book
        tc.read_book = lambda path=book_path: orig_rb(path)
        try:
            _time.time = lambda: now / 1000.0
            tc.save_connector_state({'last_book_line': 0, 'last_bar_ts': now,
                                     'last_net': 1, 'filters': None,
                                     'placed_orders': [], 'consec_errors': 0}, conn_path)
            posts = []
            def fake_fetch(method, url, headers=None, body=None, timeout=30):
                if '/fapi/v1/positionSide/dual' in url:
                    return {'dualSidePosition': False}
                if '/fapi/v1/leverage' in url:
                    return {}
                if '/fapi/v1/marginType' in url:
                    return {}
                if '/fapi/v2/positionRisk' in url:
                    return [{'symbol': 'CRVUSDT', 'positionAmt': position_amt,
                              'positionSide': 'LONG', 'markPrice': '0.36',
                              'marginType': 'cross'}]
                if '/fapi/v1/openOrders' in url:
                    return []
                if '/fapi/v1/exchangeInfo' in url:
                    return {'symbols': [{'symbol': 'CRVUSDT', 'filters': [
                        {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                        {'filterType': 'LOT_SIZE', 'stepSize': '0.1'}]}]}
                if '/fapi/v1/income' in url and 'REALIZED_PNL' in url:
                    return [{'time': now, 'income': '0.0'}]
                if '/fapi/v1/ticker/bookTicker' in url:
                    return {'bidPrice': '0.3540', 'askPrice': '0.3542'}
                if '/fapi/v1/order' in url and method == 'POST':
                    posts.append(url)
                    return {}
                if '/fapi/v1/order' in url:
                    return {}
                if '/fapi/v1/userTrades' in url:
                    return []
                if '/fapi/v1/income' in url:
                    return []
                return {}
            rc = tc.run_live('k', 's', fake_fetch)
            halt = tc.load_halt(halt_path)
            return rc, posts, halt
        finally:
            _time.time = orig
            tc.read_fill_log = orig_read
            tc.read_book = orig_rb
            tc.CONNECTOR_STATE_PATH = orig_conn
            tc.BOOK_PATH = orig_book
            tc.STATE_PATH = orig_state
            tc.FILL_LOG_PATH = orig_fill
            tc.INCOME_LOG_PATH = orig_income
            tc.HALT_PATH = orig_halt

    # case 1: flat account, long-side deficit (net=last_net=1, actual 0.0)
    rc1, posts1, halt1 = _run_case('flat', '0.0', True, 0, False)
    check('FIX9-F: flat deficit posts one order', len(posts1) == 1)
    check('FIX9-F: flat deficit order is plain (no reduceOnly)', len(posts1) == 1 and 'reduceOnly' not in posts1[0])
    check('FIX9-F: flat deficit order is BUY', len(posts1) == 1 and 'side=BUY' in posts1[0])
    check('FIX9-F: flat deficit rc 0', rc1 == 0)
    check('FIX9-F: flat deficit no halt', halt1 is None)
    # case 2: fabrication (actual short 500 vs long baseline 277 -> BUY 777 beyond baseline)
    rc2, posts2, halt2 = _run_case('fab', '-500.0', False, 2, True)
    check('FIX9-F: fabrication posts nothing', len(posts2) == 0)
    check('FIX9-F: fabrication halts rc 2', rc2 == 2)
    check('FIX9-F: fabrication halt reason set',
          halt2 is not None and halt2.get('reason') == 'fabrication-guard')


def main():
    test_signature()
    test_rounding()
    test_netting()
    test_client_order_id()
    test_slippage()
    test_halt('/tmp/opencode')
    test_parse_args()
    test_net_client_order_id()
    test_midnight_math()
    test_ttl_logic('/tmp/opencode')
    test_kill_switch('/tmp/opencode')
    test_fix_a_slippage_intent('/tmp/opencode')
    test_fix_a_no_intent_ref('/tmp/opencode')
    test_fix_b_reconcile_baseline()
    test_fix_c_persistent_error_count('/tmp/opencode')
    test_fix3_a_setup_error_keeps_last_net('/tmp/opencode')
    test_fix3_b_gtx_clamp_buy('/tmp/opencode')
    test_fix3_b_gtx_clamp_sell('/tmp/opencode')
    test_fix3_b_gtx_clamp_passive('/tmp/opencode')
    test_fix3_c_order_error_printed('/tmp/opencode')
    test_fix_d_formatter()
    test_fix5_a_1102_cross_soft_success('/tmp/opencode')
    test_fix5_b_1102_isolated_exit1('/tmp/opencode')
    test_fix6_a_archived_filled('/tmp/opencode')
    test_fix6_b_archived_no_fills('/tmp/opencode')
    test_fix6_c_mirror_in_sync('/tmp/opencode')
    test_fix8_a_delta_placed_no_advance('/tmp/opencode')
    test_fix8_b_skipped_no_advance('/tmp/opencode')
    test_fix8_c_fill_advances('/tmp/opencode')
    test_fix8_d_live_corrupted_reduce_only('/tmp/opencode')
    test_fix9_a_crash_recovery_fills_counter('/tmp/opencode')
    test_fix9_b_restart_race_guard('/tmp/opencode')
    test_fix9_c_income_dedup_key('/tmp/opencode')
    test_fix8_e_ambiguous_halt('/tmp/opencode')
    test_fix8_f_in_sync_noop('/tmp/opencode')
    test_fix9_i_dup_cid_guard('/tmp/opencode')
    test_fix9_j_backfill_guard('/tmp/opencode')
    test_fix9_f_flat_side_correction('/tmp/opencode')
    print('')
    print('RESULT: %d passed, %d failed' % (PASS, FAIL))
    if FAILED_NAMES:
        print('FAILED CHECKS:')
        for n in FAILED_NAMES:
            print('  - %s' % n)
    return 0 if FAIL == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
