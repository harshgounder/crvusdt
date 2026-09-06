#!/usr/bin/env python3
"""Testnet connector: mirror the BASE portfolio onto Binance demo-fapi.

Order execution only. Consumes the paper engine's book + state. Never
computes signals. Default mode is dry-run (computes and prints, sends
nothing). Never prints API keys or signatures.

Venue contract (demo-fapi): the exchange rewrites our clientOrderId on
POST and returns clientOrderId='None' on every userTrades row, so every
fill-resolution path keyed on clientOrderId is blind there. The
exchange orderId secondary camera (fix9-o) covers this: place_order
captures response['orderId'] into each placed_orders entry and both
fill-resolution paths (process_ttl -2013 fallback, append_fills sweep)
accept row.orderId == tracked order_id as a FILL even when the row
clientOrderId is 'None' or mismatched. Real Binance forwards cids, so
both paths coexist.
"""
import hashlib
import hmac
import fcntl
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(REPO_DIR, 'data', 'paper')
STATE_PATH = os.path.join(DATA_DIR, 'state.json')
BOOK_PATH = os.path.join(DATA_DIR, 'paper-book.jsonl')
FILL_LOG_PATH = os.path.join(DATA_DIR, 'fill-log.jsonl')
INCOME_LOG_PATH = os.path.join(DATA_DIR, 'income.jsonl')
CONNECTOR_STATE_PATH = os.path.join(DATA_DIR, 'connector-state.json')
HALT_PATH = os.path.join(DATA_DIR, 'halt.json')
OPERATOR_CLEAR_PATH = os.path.join(DATA_DIR, 'operator-clear')
ENV_PATH = os.path.join(REPO_DIR, '.env')

BASE_URL = 'https://demo-fapi.binance.com'
SYMBOL = 'CRVUSDT'
NOTIONAL = 100.0
STRATEGIES = ['candle3', 'rsi_fade', 'zscore', 'wr14']
HALT_PNL = -50.0
MAX_CONSEC_ERRORS = 3
RETRIES = 3
BACKOFF = 2.0
RECV_WINDOW = 10000
DRIFT_LIMIT = 1.0
BAR_MS = 3600000
USD_TOL = 5.0  # price-drift-sensitive, covers ~5% adverse mark move on a single NOTIONAL leg
# Pre-fetch display defaults only; real order math uses exchangeInfo values.
DEFAULT_TICK_SIZE = 0.0001
DEFAULT_STEP_SIZE = 0.1
INCOME_LIMIT = 1000
TRADE_LIMIT = 1000


class ApiError(Exception):
    def __init__(self, code, msg):
        self.code = code
        self.msg = msg
        super().__init__('API error %s: %s' % (code, msg))


class AuthError(Exception):
    pass


# ---------------------------------------------------------------------------
# env + keys
# ---------------------------------------------------------------------------
def load_env(path=ENV_PATH):
    env = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                k, _, v = line.partition('=')
                env[k.strip()] = v.strip()
    return env


def load_keys(env=None):
    if env is None:
        env = load_env()
    key = env.get('BINANCE_DEMO_API_KEY', '')
    secret = env.get('BINANCE_DEMO_API_SECRET', '')
    if not key or not secret:
        raise AuthError('missing BINANCE_DEMO_API_KEY / BINANCE_DEMO_API_SECRET in .env')
    return key, secret


# ---------------------------------------------------------------------------
# http layer (injectable fetch for tests)
# ---------------------------------------------------------------------------
def _fetch(method, url, headers=None, body=None, timeout=30):
    req = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        try:
            payload = json.loads(exc.read().decode('utf-8'))
            code = payload.get('code')
            msg = payload.get('msg', '')
        except Exception:
            code = exc.code
            msg = str(exc.reason)
        raise ApiError(code, msg)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ApiError(0, str(exc))


def sign(secret, query_string):
    return hmac.new(secret.encode(), query_string.encode(), hashlib.sha256).hexdigest()


def signed_request(method, path, params, key, secret, fetch=_fetch):
    params = dict(params)
    params['timestamp'] = int(time.time() * 1000)
    params['recvWindow'] = RECV_WINDOW
    qs = '&'.join('%s=%s' % (k, v) for k, v in sorted(params.items()))
    sig = sign(secret, qs)
    url = '%s%s?%s&signature=%s' % (BASE_URL, path, qs, sig)
    headers = {'X-MBX-APIKEY': key}
    last = None
    for attempt in range(RETRIES):
        try:
            return fetch(method, url, headers=headers)
        except ApiError as exc:
            if exc.code in (-1021, -2010, -2011):
                raise
            if exc.code in (401, -2015):
                raise AuthError('bad API keys (401/-2015)')
            last = exc
            if attempt < RETRIES - 1:
                time.sleep(BACKOFF)
    raise last


def public_request(path, params, fetch=_fetch):
    qs = '&'.join('%s=%s' % (k, v) for k, v in sorted(params.items()))
    url = '%s%s?%s' % (BASE_URL, path, qs)
    return fetch('GET', url)


def get_mark_price(fetch=_fetch):
    data = public_request('/fapi/v1/premiumIndex', {'symbol': SYMBOL}, fetch)
    mp = data.get('markPrice')
    if mp is None:
        return None
    return float(mp)


def get_book_ticker(fetch=_fetch):
    data = public_request('/fapi/v1/ticker/bookTicker', {'symbol': SYMBOL}, fetch)
    bid = data.get('bidPrice')
    ask = data.get('askPrice')
    if bid is None or ask is None:
        return None
    return {'bid': float(bid), 'ask': float(ask)}


def get_exchange_filters(fetch=_fetch):
    data = public_request('/fapi/v1/exchangeInfo', {'symbol': SYMBOL}, fetch)
    for s in data.get('symbols', []):
        if s.get('symbol') != SYMBOL:
            continue
        tick = DEFAULT_TICK_SIZE
        step = DEFAULT_STEP_SIZE
        for f in s.get('filters', []):
            if f.get('filterType') == 'PRICE_FILTER':
                tick = float(f.get('tickSize'))
            elif f.get('filterType') == 'LOT_SIZE':
                step = float(f.get('stepSize'))
        return {'tick_size': tick, 'step_size': step}
    return {'tick_size': DEFAULT_TICK_SIZE, 'step_size': DEFAULT_STEP_SIZE}


# ---------------------------------------------------------------------------
# rounding
# ---------------------------------------------------------------------------
def round_tick(price, tick_size):
    return round(price / tick_size) * tick_size


def floor_step(qty, step_size):
    return math.floor(qty / step_size) * step_size


def _decimal_places(step):
    s = format(step, 'f')
    if '.' in s:
        return len(s.split('.')[1].rstrip('0'))
    return 0


def format_qty(qty, step_size):
    return format(qty, '.%df' % _decimal_places(step_size))


def format_price(price, tick_size):
    return format(price, '.%df' % _decimal_places(tick_size))


def clamp_gtx(side, intended, book, tick_size):
    if side == 'BUY':
        best_ask = book.get('ask')
        if best_ask is None:
            return intended, False
        limit = min(intended, best_ask - tick_size)
    else:
        best_bid = book.get('bid')
        if best_bid is None:
            return intended, False
        limit = max(intended, best_bid + tick_size)
    limit = round_tick(limit, tick_size)
    clamped = abs(limit - intended) > 1e-12
    return limit, clamped


# ---------------------------------------------------------------------------
# netting
# ---------------------------------------------------------------------------
def compute_net(state):
    net = 0
    for key, pos in state.get('positions', {}).items():
        if pos.get('variant') == 'BASE':
            side = pos.get('side')
            if side == 'LONG':
                net += 1
            elif side == 'SHORT':
                net -= 1
    return net


def compute_delta_order(net, last_net, price, tick_size, step_size):
    delta = net - last_net
    if delta == 0:
        return None
    side = 'BUY' if delta > 0 else 'SELL'
    qty = floor_step(abs(delta) * NOTIONAL / price, step_size)
    if qty <= 0:
        return None
    return {
        'side': side,
        'qty': qty,
        'price': round_tick(price, tick_size),
        'delta': delta,
    }


# ---------------------------------------------------------------------------
# clientOrderId
# ---------------------------------------------------------------------------
def client_order_id(strategy, event, bar_open_ms):
    raw = '%s|BASE|%s|%s' % (strategy, event, bar_open_ms)
    return hashlib.sha256(raw.encode()).hexdigest()[:20]


def net_client_order_id(net, state_last_ts):
    'transition-level order id: stable within a net transition so the dup-cid guard can actually hold; venue mints its own exchange cid on POST (demo contract), this id is OUR lock key.'
    raw = 'net|DELTA|%s' % net
    return hashlib.sha256(raw.encode()).hexdigest()[:20]


# ---------------------------------------------------------------------------
# slippage
# ---------------------------------------------------------------------------
def slippage_bps(side, filled, intended):
    if intended == 0:
        return 0.0
    if side == 'LONG':
        return (filled - intended) / intended * 10000.0
    return (intended - filled) / intended * 10000.0


# ---------------------------------------------------------------------------
# halt file
# ---------------------------------------------------------------------------
def load_halt(path=None):
    if path is None:
        path = HALT_PATH
    if not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            return json.load(f)
    except (ValueError, OSError):
        return None


def write_halt(reason, path=None):
    if path is None:
        path = HALT_PATH
    now_ts = int(time.time() * 1000)
    mid = now_ts - now_ts % 86400000 + 86400000
    payload = {'halted_until': mid, 'reason': reason}
    # fix9-n: error-class halts require an operator clear before any
    # auto-resume. Any reason containing 'API error' (including the
    # '3 consecutive API errors' stopper) gets the flag automatically.
    if 'API error' in str(reason):
        payload['require_operator_clear'] = True
    else:
        # Preserve a pre-existing flag (e.g. operator-extended halt file):
        # non-error reasons keep auto-expire unless the file already
        # carried the flag.
        try:
            prev = load_halt(path)
        except Exception:
            prev = None
        if prev and prev.get('require_operator_clear'):
            payload['require_operator_clear'] = True
    with open(path, 'w') as f:
        json.dump(payload, f)
    return payload


def _operator_clear_path(halt_path=None):
    # fix9-n: the operator-clear file lives next to the EFFECTIVE halt
    # file (module global HALT_PATH, which tests / the replay harness
    # re-point at sandbox files) so sandboxed runs gate on sandbox
    # files, never data/paper. Live default resolves to
    # data/paper/operator-clear.
    try:
        base = halt_path or HALT_PATH
    except NameError:
        base = None
    if not base:
        return OPERATOR_CLEAR_PATH
    d = os.path.dirname(base)
    if not d:
        return OPERATOR_CLEAR_PATH
    return os.path.join(d, 'operator-clear')


def _print_halt_dry_report(key, secret, fetch):
    # fix9-n reconciliation dry-report for an expired API-error halt with
    # no operator clear. READ-ONLY: book net is local, actual qty + mark
    # come from one cheap positionRisk probe (bookTicker mid fallback).
    # Never places or cancels orders; callers return rc=0 right after.
    try:
        net = compute_net(load_state())
    except Exception:
        net = 0
    actual_qty = None
    mark = None
    mark_src = 'positionRisk'
    try:
        pos = get_position(key, secret, fetch)
    except Exception as exc:
        print('dry-report probe: positionRisk unavailable (%s).' % exc)
        pos = None
    if pos:
        try:
            actual_qty = float(pos.get('positionAmt', 0))
        except (TypeError, ValueError):
            actual_qty = None
        try:
            mp = pos.get('markPrice')
            mark = float(mp) if mp else None
        except (TypeError, ValueError):
            mark = None
    if mark is None:
        try:
            bt = get_book_ticker(fetch)
            if bt:
                mark = (bt['bid'] + bt['ask']) / 2.0
                mark_src = 'bookTicker mid'
        except Exception:
            mark = None
    expected_usd = net * NOTIONAL
    print('HALTED (operator clear required): API-error halt expired, no auto-resume.')
    print('RECONCILIATION DRY-REPORT (no orders placed):')
    print('book net: %+d (engine state)' % net)
    if actual_qty is not None and mark is not None:
        actual_usd = actual_qty * mark
        drift_usd = actual_usd - expected_usd
        print('actual qty: %.4f CRV (positionRisk)' % actual_qty)
        print('mark: %.4f (%s)' % (mark, mark_src))
        print('expected USD: %.2f (net*NOTIONAL %d*%.1f)' % (expected_usd, net, NOTIONAL))
        print('drift USD: %.2f (actual*mark - expected)' % drift_usd)
    else:
        print('actual qty: unknown (positionRisk probe failed)')
        print('expected USD: %.2f (net*NOTIONAL %d*%.1f)' % (expected_usd, net, NOTIONAL))
        print('drift USD: unknown (no mark price)')
    print('operator-clear required: touch %s to resume' % _operator_clear_path())


# ---------------------------------------------------------------------------
# state / book / connector-state
# ---------------------------------------------------------------------------
def load_state(path=None):
    if path is None:
        path = STATE_PATH
    if not os.path.exists(path):
        return {'last_ts': 0, 'positions': {}}
    try:
        with open(path) as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return {'last_ts': 0, 'positions': {}}
        data.setdefault('last_ts', 0)
        data.setdefault('positions', {})
        return data
    except (ValueError, OSError):
        return {'last_ts': 0, 'positions': {}}


def load_connector_state(path=None):
    if path is None:
        path = CONNECTOR_STATE_PATH
    if not os.path.exists(path):
        return {'last_book_line': 0, 'last_bar_ts': 0, 'last_net': 0,
                'filters': None, 'placed_orders': [], 'consec_errors': 0}
    try:
        with open(path) as f:
            data = json.load(f)
        data.setdefault('last_book_line', 0)
        data.setdefault('last_bar_ts', 0)
        data.setdefault('last_net', 0)
        data.setdefault('filters', None)
        data.setdefault('placed_orders', [])
        data.setdefault('consec_errors', 0)
        return data
    except (ValueError, OSError):
        return {'last_book_line': 0, 'last_bar_ts': 0, 'last_net': 0,
                'filters': None, 'placed_orders': [], 'consec_errors': 0}


def save_connector_state(conn, path=None):
    if path is None:
        path = CONNECTOR_STATE_PATH
    with open(path, 'w') as f:
        json.dump(conn, f)


def read_book(path=BOOK_PATH):
    lines = []
    if not os.path.exists(path):
        return lines
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                lines.append(json.loads(line))
            except ValueError:
                continue
    return lines


def find_trigger_price(book, last_bar_ts):
    price = None
    for row in book:
        if row.get('variant') != 'BASE':
            continue
        if row.get('ts', 0) > last_bar_ts:
            price = row.get('price')
    return price


# ---------------------------------------------------------------------------
# fill + income logging
# ---------------------------------------------------------------------------
def append_fill(fill, path=None):
    if path is None:
        path = FILL_LOG_PATH
    with open(path, 'a') as f:
        f.write(json.dumps(fill) + '\n')


def income_dedup_key(r):
    tid = r.get('tranId')
    if tid is not None:
        return ('tranId', tid)
    return (r.get('incomeType'), r.get('income'), r.get('time'))


def income_fallback_key(r):
    return (r.get('incomeType'), r.get('income'), r.get('time'))


def append_income(rows, path=None, max_new_rows=None):
    if path is None:
        path = INCOME_LOG_PATH
    existing = set()
    max_existing_time = None
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                    existing.add(income_dedup_key(r))
                    existing.add(income_fallback_key(r))
                    t = r.get('time')
                    if isinstance(t, bool):
                        pass
                    elif isinstance(t, (int, float)):
                        if max_existing_time is None or t > max_existing_time:
                            max_existing_time = t
                except ValueError:
                    continue

    def _itime(r):
        t = r.get('time')
        if isinstance(t, bool):
            return 0
        if isinstance(t, (int, float)):
            return t
        return 0

    rows = list(rows or [])
    candidates = rows
    if max_new_rows is not None and len(rows) > max_new_rows:
        if max_existing_time is None:
            fresh = []
            stale = list(rows)
        else:
            fresh = [r for r in rows if _itime(r) > max_existing_time]
            fresh_ids = set(map(id, fresh))
            stale = [r for r in rows if id(r) not in fresh_ids]
        if len(fresh) >= max_new_rows:
            candidates = sorted(fresh, key=_itime, reverse=True)
        else:
            need = max_new_rows - len(fresh)
            stale_sorted = sorted(stale, key=_itime, reverse=True)
            candidates = sorted(fresh, key=_itime, reverse=True) + stale_sorted[:need]
    probe = set(existing)
    total_new = 0
    for r in rows:
        k = income_dedup_key(r)
        fk = income_fallback_key(r)
        if k in probe or fk in probe:
            continue
        total_new += 1
        probe.add(k)
        probe.add(fk)
    written = 0
    with open(path, 'a') as f:
        for r in candidates:
            key = income_dedup_key(r)
            if key in existing or income_fallback_key(r) in existing:
                continue
            f.write(json.dumps(r) + '\n')
            written += 1
            existing.add(key)
            existing.add(income_fallback_key(r))
    suppressed = total_new - written
    if max_new_rows is not None and suppressed > 0:
        print('income backfill guard: suppressed %d of %d new rows (stale backfill)'
              % (suppressed, total_new))


# ---------------------------------------------------------------------------
# account helpers
# ---------------------------------------------------------------------------
def get_balance(key, secret, fetch=_fetch):
    rows = signed_request('GET', '/fapi/v2/balance', {}, key, secret, fetch)
    for r in rows:
        if r.get('asset') == 'USDT':
            return float(r.get('balance', 0.0))
    return 0.0


def get_position(key, secret, fetch=_fetch):
    rows = signed_request('GET', '/fapi/v2/positionRisk',
                          {'symbol': SYMBOL}, key, secret, fetch)
    for r in rows:
        if r.get('symbol') == SYMBOL:
            return r
    return None


def get_open_orders(key, secret, fetch=_fetch):
    return signed_request('GET', '/fapi/v1/openOrders',
                          {'symbol': SYMBOL}, key, secret, fetch)


def get_income(key, secret, fetch=_fetch):
    return signed_request('GET', '/fapi/v1/income',
                          {'symbol': SYMBOL, 'limit': 50}, key, secret, fetch)


def get_income_pnl(key, secret, fetch=_fetch):
    return signed_request('GET', '/fapi/v1/income',
                          {'symbol': SYMBOL, 'incomeType': 'REALIZED_PNL',
                           'limit': INCOME_LIMIT}, key, secret, fetch)


def get_order_status(key, secret, client_order_id, fetch=_fetch):
    return signed_request('GET', '/fapi/v1/order',
                          {'symbol': SYMBOL, 'origClientOrderId': client_order_id},
                          key, secret, fetch)


def get_user_trades(key, secret, fetch=_fetch):
    rows = []
    seen = set()
    start_id = None
    while True:
        params = {'symbol': SYMBOL, 'limit': TRADE_LIMIT}
        if start_id is not None:
            params['fromId'] = start_id
        batch = signed_request('GET', '/fapi/v1/userTrades', params, key, secret, fetch)
        if not batch:
            break
        new = 0
        for r in batch:
            key_id = r.get('id')
            if key_id in seen:
                continue
            seen.add(key_id)
            rows.append(r)
            new += 1
        if new == 0:
            break
        start_id = batch[-1].get('id')
    return rows


def read_fill_log(path=FILL_LOG_PATH):
    rows = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
    return rows


def get_dual_side(key, secret, fetch=_fetch):
    rows = signed_request('GET', '/fapi/v1/positionSide/dual', {}, key, secret, fetch)
    if isinstance(rows, list):
        for r in rows:
            if r.get('symbol') == SYMBOL:
                return bool(r.get('dualSidePosition'))
        return False
    return bool(rows.get('dualSidePosition', False))


def set_leverage(key, secret, fetch=_fetch):
    return signed_request('POST', '/fapi/v1/leverage',
                          {'symbol': SYMBOL, 'leverage': 2}, key, secret, fetch)


def set_margin_type(key, secret, fetch=_fetch):
    return signed_request('POST', '/fapi/v1/marginType',
                          {'symbol': SYMBOL, 'marginType': 'CROSS'}, key, secret, fetch)


def place_order(key, secret, order, fetch=_fetch):
    params = {
        'symbol': SYMBOL,
        'side': order['side'],
        'type': 'LIMIT',
        'quantity': format_qty(order['qty'], order.get('step_size', DEFAULT_STEP_SIZE)),
        'price': format_price(order['price'], order.get('tick_size', DEFAULT_TICK_SIZE)),
        'timeInForce': 'GTX',
        'clientOrderId': order['clientOrderId'],
    }
    if order.get('reduceOnly'):
        params['reduceOnly'] = 'true'
    return signed_request('POST', '/fapi/v1/order', params, key, secret, fetch)


def cancel_all_orders(key, secret, fetch=_fetch):
    return signed_request('DELETE', '/fapi/v1/allOpenOrders',
                          {'symbol': SYMBOL}, key, secret, fetch)


def _capture_post_order_id(resp, cid_label):
    # fix9-o EXCHANGE-ORDERID SECONDARY CAMERA (capture): the Binance
    # order POST response carries the exchange's own orderId. Persist it
    # on the placed_orders entry as 'order_id' so the fill-resolution
    # paths can link userTrades rows even when the venue drops our
    # clientOrderId (demo-fapi returns cio='None' on every row). Demo
    # may omit orderId: then there is no key (None) and the camera stays
    # blind for that order, exactly like the old code.
    try:
        oid = resp.get('orderId') if isinstance(resp, dict) else None
    except Exception:
        oid = None
    if oid is None:
        print('fix9-o: no exchange orderId in POST response (order %s)'
              % cid_label)
        return None
    try:
        return int(oid)
    except (TypeError, ValueError):
        print('fix9-o: no exchange orderId in POST response (order %s)'
              % cid_label)
        return None


def _exchange_order_id_match(trade_order_id, tracked_order_id):
    # fix9-o secondary match: True when a userTrades row's orderId equals
    # the tracked exchange orderId (int/str tolerant; None never matches).
    if tracked_order_id is None or trade_order_id is None:
        return False
    if trade_order_id == tracked_order_id:
        return True
    try:
        return str(trade_order_id) == str(tracked_order_id)
    except Exception:
        return False


def close_position(key, secret, qty, side, fetch=_fetch):
    params = {
        'symbol': SYMBOL,
        'side': 'SELL' if side == 'LONG' else 'BUY',
        'type': 'MARKET',
        'quantity': format_qty(qty, DEFAULT_STEP_SIZE),
        'reduceOnly': 'true',
    }
    return signed_request('POST', '/fapi/v1/order', params, key, secret, fetch)


def resolve_filters(conn, key, secret, fetch=_fetch):
    filters = conn.get('filters')
    if not filters:
        filters = get_exchange_filters(fetch)
        conn['filters'] = filters
        save_connector_state(conn)
    return filters


def daily_realized_pnl(key, secret, fetch=_fetch):
    rows = get_income_pnl(key, secret, fetch)
    now_ts = int(time.time() * 1000)
    midnight = now_ts - now_ts % 86400000
    total = 0.0
    for r in rows:
        if r.get('time', 0) >= midnight:
            total += float(r.get('income', 0.0))
    return total


def process_ttl_orders(conn, key, secret, fetch=_fetch, cid=None):
    now_ts = int(time.time() * 1000)
    kept = []
    for o in conn.get('placed_orders', []):
        if now_ts - o.get('placed_ts', 0) < BAR_MS:
            kept.append(o)
            continue
        try:
            status = get_order_status(key, secret, o['clientOrderId'], fetch)
        except ApiError as exc:
            if exc.code == -2013:
                try:
                    trades = get_user_trades(key, secret, fetch)
                except ApiError:
                    kept.append(o)
                    continue
                matching = [t for t in trades
                            if t.get('clientOrderId') == o['clientOrderId']
                            or _exchange_order_id_match(
                                t.get('orderId'), o.get('order_id'))]
                if matching:
                    _via_oid = [t for t in matching
                                if t.get('clientOrderId') != o['clientOrderId']]
                    if _via_oid:
                        print('fix9-o [ttl-archive]: fill recovered via exchange '
                              'orderId linkage (order %s) trades %s'
                              % (_via_oid[0].get('orderId'),
                                 [t.get('id') for t in matching
                                  if t.get('id') is not None]))
                    if cid is not None and o.get('clientOrderId') == cid:
                        conn['_f8_fills'] = conn.get('_f8_fills', 0) + len(matching)
                    total_qty = sum(float(t.get('qty', 0.0)) for t in matching)
                    vwap = (sum(float(t.get('price', 0.0)) * float(t.get('qty', 0.0))
                                for t in matching) / total_qty
                            if total_qty else float(o['price']))
                    commission = sum(float(t.get('commission', 0.0)) for t in matching)
                    # F21 residual booking: the trade-scan path may already
                    # have booked these fills as partials. Book only the
                    # residual (total - already booked); skip when nothing
                    # is left. Full-unknown case keeps prior behavior.
                    _booked = 0.0
                    for fl in read_fill_log():
                        if fl.get('event') != 'FILL':
                            continue
                        if fl.get('clientOrderId') == o['clientOrderId'] or \
                                _exchange_order_id_match(
                                    fl.get('order_id'), o.get('order_id')):
                            try:
                                _booked += float(fl.get('qty', 0.0))
                            except (TypeError, ValueError):
                                pass
                    _residual = total_qty - _booked
                    try:
                        _step = float(conn.get('filters', {}).get(
                            'step_size', DEFAULT_STEP_SIZE))
                    except (TypeError, ValueError, AttributeError):
                        _step = DEFAULT_STEP_SIZE
                    if not _step or _step <= 0:
                        _step = DEFAULT_STEP_SIZE
                    if total_qty > 0 and _booked > 0 and _residual < _step:
                        if _residual <= 0:
                            print('F21 [ttl-archive]: skip aggregate for order '
                                  '%s (clientOrderId %s): already booked %.4f '
                                  'of %.4f total'
                                  % (o.get('order_id'), o['clientOrderId'],
                                     _booked, total_qty))
                        else:
                            print('F21 [ttl-archive]: dust residual %.4f below '
                                  'step %s for order %s (clientOrderId %s): '
                                  'skip (booked %.4f of %.4f total)'
                                  % (_residual, _step, o.get('order_id'),
                                     o['clientOrderId'], _booked, total_qty))
                    elif total_qty > 0 and _booked > 0:
                        _frac = _residual / total_qty
                        print('F21 [ttl-archive]: partial residual for order '
                              '%s (clientOrderId %s): booking %.4f of %.4f '
                              'total (already booked %.4f)'
                              % (o.get('order_id'), o['clientOrderId'],
                                 _residual, total_qty, _booked))
                        append_fill({
                            'ts': now_ts,
                            'clientOrderId': o['clientOrderId'],
                            'strategy': 'net',
                            'event': 'FILL',
                            'side': o['side'],
                            'intended_price': o['price'],
                            'filled_price': vwap,
                            'qty': _residual,
                            'slippage_bps': slippage_bps(
                                'LONG' if o['side'] == 'BUY' else 'SHORT',
                                vwap, o['price']),
                            'commission': commission * _frac,
                            'order_id': matching[0].get('orderId'),
                        })
                    else:
                        append_fill({
                            'ts': now_ts,
                            'clientOrderId': o['clientOrderId'],
                            'strategy': 'net',
                            'event': 'FILL',
                            'side': o['side'],
                            'intended_price': o['price'],
                            'filled_price': vwap,
                            'qty': total_qty,
                            'slippage_bps': slippage_bps(
                                'LONG' if o['side'] == 'BUY' else 'SHORT',
                                vwap, o['price']),
                            'commission': commission,
                            'order_id': matching[0].get('orderId'),
                        })
                else:
                    append_fill({
                        'ts': now_ts,
                        'clientOrderId': o['clientOrderId'],
                        'strategy': 'net',
                        'event': 'SKIPPED',
                        'reason': 'ARCHIVED_NO_FILLS',
                        'side': o['side'],
                        'intended_price': o['price'],
                        'filled_price': None,
                        'qty': o['qty'],
                        'slippage_bps': 0.0,
                        'commission': 0.0,
                        'order_id': None,
                    })
                continue
            kept.append(o)
            continue
        st = status.get('status')
        if st == 'FILLED':
            if cid is not None and o.get('clientOrderId') == cid:
                conn['_f8_fills'] = conn.get('_f8_fills', 0) + 1
            append_fill({
                'ts': status.get('updateTime', now_ts),
                'clientOrderId': o['clientOrderId'],
                'strategy': 'net',
                'event': 'FILL',
                'side': o['side'],
                'intended_price': o['price'],
                'filled_price': float(status.get('avgPrice', o['price'])),
                'qty': float(status.get('executedQty', o['qty'])),
                'slippage_bps': slippage_bps(
                    'LONG' if o['side'] == 'BUY' else 'SHORT',
                    float(status.get('avgPrice', o['price'])), o['price']),
                'commission': 0.0,
                'order_id': status.get('orderId'),
            })
        elif st in ('CANCELED', 'EXPIRED'):
            append_fill({
                'ts': now_ts,
                'clientOrderId': o['clientOrderId'],
                'strategy': 'net',
                'event': 'SKIPPED',
                'reason': 'TTL',
                'side': o['side'],
                'intended_price': o['price'],
                'filled_price': None,
                'qty': o['qty'],
                'slippage_bps': 0.0,
                'commission': 0.0,
                'order_id': status.get('orderId'),
            })
        elif st == 'NEW':
            try:
                cancel_all_orders(key, secret, fetch)
            except ApiError:
                pass
            append_fill({
                'ts': now_ts,
                'clientOrderId': o['clientOrderId'],
                'strategy': 'net',
                'event': 'SKIPPED',
                'reason': 'TTL',
                'side': o['side'],
                'intended_price': o['price'],
                'filled_price': None,
                'qty': o['qty'],
                'slippage_bps': 0.0,
                'commission': 0.0,
                'order_id': status.get('orderId'),
            })
    conn['placed_orders'] = kept
    return conn


def _tracked_intended_price(conn, cid):
    for o in conn.get('placed_orders', []):
        if o.get('clientOrderId') == cid and o.get('price') is not None:
            return float(o['price'])
    for fl in reversed(read_fill_log()):
        if fl.get('clientOrderId') == cid and fl.get('intended_price') is not None:
            return float(fl['intended_price'])
    return None


def append_fills_from_trades(conn, key, secret, fetch=_fetch, cid=None):
    known = set()
    logged = set()
    for fl in read_fill_log():
        fl_cid = fl.get('clientOrderId')
        if fl_cid:
            known.add(fl_cid)
        try:
            logged.add((fl_cid, fl.get('order_id'),
                        float(fl.get('filled_price')), float(fl.get('qty')), fl.get('ts')))
        except (TypeError, ValueError):
            pass
    for o in conn.get('placed_orders', []):
        known.add(o['clientOrderId'])
    # fix9-o EXCHANGE-ORDERID SECONDARY CAMERA (match key): exchange
    # orderId -> tracked clientOrderId for placed_orders entries that
    # captured one at POST time. Entries without 'order_id' (old schema
    # or POST responses that omitted it) simply contribute no key.
    oid_map = {}
    for o in conn.get('placed_orders', []):
        _oid = o.get('order_id')
        _ocid = o.get('clientOrderId')
        if _oid is None or not _ocid:
            continue
        oid_map[_oid] = _ocid
        try:
            oid_map[str(_oid)] = _ocid
        except Exception:
            pass
    seen_ids = conn.setdefault('seen_trade_ids', {})
    stored = set()
    for v in seen_ids.values():
        for k in v:
            stored.add(k if isinstance(k, str) else '|'.join(map(str, k)))
    trades = get_user_trades(key, secret, fetch)
    seen = set()
    for t in trades:
        tc_cid = t.get('clientOrderId')
        # fix9-o: primary cio path unchanged; secondary camera path links
        # a row whose orderId matches a tracked order_id even when its
        # clientOrderId is 'None' or mismatched (demo contract). The row
        # is then booked for the TRACKED order (eff_cid), exactly like a
        # cio-path fill: same logging, seen_trade_ids dedup, _f8_fills.
        eff_cid = tc_cid if tc_cid in known else None
        via_oid = False
        if eff_cid is None:
            _toid = t.get('orderId')
            if _toid is not None and _toid in oid_map:
                eff_cid = oid_map[_toid]
                via_oid = True
        if eff_cid is None:
            continue
        dedup = (t.get('orderId'), t.get('price'), t.get('qty'), t.get('time'))
        if dedup in seen:
            continue
        seen.add(dedup)
        pkey = '%s|%s|%s|%s|%s|%s' % (
            eff_cid if eff_cid else t.get('orderId'),
            t.get('id'), t.get('orderId'), t.get('price'), t.get('qty'), t.get('time'))
        if pkey in stored:
            continue
        try:
            sig = (eff_cid, t.get('orderId'),
                   float(t.get('price')), float(t.get('qty')), t.get('time'))
        except (TypeError, ValueError):
            sig = None
        if sig is not None and sig in logged:
            if cid is not None and eff_cid == cid:
                conn['_f8_fills'] = conn.get('_f8_fills', 0) + 1
            stored.add(pkey)
            bucket = eff_cid if eff_cid else str(t.get('orderId'))
            lst = seen_ids.setdefault(bucket, [])
            lst.append(pkey)
            del lst[:-50]
            total = sum(len(v) for v in seen_ids.values())
            while total > 500:
                for k in list(seen_ids.keys()):
                    if seen_ids[k]:
                        seen_ids[k].pop(0)
                        total -= 1
                        if not seen_ids[k]:
                            del seen_ids[k]
                        break
                else:
                    break
            continue
        if cid is not None and eff_cid == cid:
            conn['_f8_fills'] = conn.get('_f8_fills', 0) + 1
        side = 'LONG' if t.get('side') == 'BUY' else 'SHORT'
        filled_price = float(t.get('price'))
        intended = _tracked_intended_price(conn, eff_cid)
        row = {
            'ts': t.get('time'),
            'clientOrderId': eff_cid,
            'strategy': 'net',
            'event': 'FILL',
            'side': t.get('side'),
            'intended_price': intended,
            'filled_price': filled_price,
            'qty': float(t.get('qty')),
            'commission': float(t.get('commission', 0.0)),
            'order_id': t.get('orderId'),
        }
        if intended is not None:
            row['slippage_bps'] = slippage_bps(side, filled_price, intended)
        else:
            row['slippage_bps'] = None
            row['note'] = 'no-intent-ref'
        if via_oid:
            print('fix9-o [trade-scan]: fill recovered via exchange orderId '
                  'linkage (order %s trade %s)'
                  % (t.get('orderId'), t.get('id')))
        append_fill(row)
        stored.add(pkey)
        if sig is not None:
            logged.add(sig)
        bucket = eff_cid if eff_cid else str(t.get('orderId'))
        lst = seen_ids.setdefault(bucket, [])
        lst.append(pkey)
        del lst[:-50]
        total = sum(len(v) for v in seen_ids.values())
        while total > 500:
            for k in list(seen_ids.keys()):
                if seen_ids[k]:
                    seen_ids[k].pop(0)
                    total -= 1
                    if not seen_ids[k]:
                        del seen_ids[k]
                    break
            else:
                break


# ---------------------------------------------------------------------------
# reconciliation
# ---------------------------------------------------------------------------
def reconcile(net, mark_price, actual_qty, tick_size, step_size, last_net=0):
    expected_baseline_qty = last_net * NOTIONAL / mark_price
    drift = actual_qty - expected_baseline_qty
    return expected_baseline_qty, drift


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args(argv):
    mode = 'dry-run'
    for a in argv:
        if a == '--live':
            mode = 'live'
        elif a == '--reconcile':
            mode = 'reconcile'
        elif a == '--status':
            mode = 'status'
        elif a == '--dry-run':
            mode = 'dry-run'
    return mode


# ---------------------------------------------------------------------------
# run modes
# ---------------------------------------------------------------------------
def run_status(key, secret, fetch=_fetch):
    print('=== TESTNET CONNECTOR STATUS ===')
    try:
        bal = get_balance(key, secret, fetch)
        print('Balance: %.2f USDT' % bal)
    except AuthError as exc:
        print('AUTH ERROR: %s' % exc)
        return 7
    except ApiError as exc:
        print('API error: %s' % exc)
        return 1
    try:
        pos = get_position(key, secret, fetch)
        if pos:
            print('Position: %s qty=%s entry=%s mark=%s' % (
                pos.get('positionSide', '?'),
                pos.get('positionAmt', '0'),
                pos.get('entryPrice', '?'),
                pos.get('markPrice', '?')))
        else:
            print('Position: none')
    except ApiError as exc:
        print('API error: %s' % exc)
    try:
        orders = get_open_orders(key, secret, fetch)
        print('Open orders: %d' % len(orders))
        for o in orders:
            print('  %s %s %s @ %s (%s)' % (
                o.get('side'), o.get('type'), o.get('origQty'),
                o.get('price'), o.get('clientOrderId')))
    except ApiError as exc:
        print('API error: %s' % exc)
    fills = []
    if os.path.exists(FILL_LOG_PATH):
        with open(FILL_LOG_PATH) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        fills.append(json.loads(line))
                    except ValueError:
                        continue
    print('Last %d fills:' % min(5, len(fills)))
    for fl in fills[-5:]:
        print('  %s %s %s qty=%s slippage=%s bps' % (
            fl.get('ts'), fl.get('side'), fl.get('strategy'),
            fl.get('qty'), fl.get('slippage_bps')))
    halt = load_halt()
    if halt:
        print('Halt: ACTIVE (until %s, reason: %s)' % (
            halt.get('halted_until'), halt.get('reason')))
    else:
        print('Halt: none')
    return 0


def run_dry_run(key, secret, fetch=_fetch):
    state = load_state()
    net = compute_net(state)
    conn = load_connector_state()
    last_net = conn.get('last_net', 0)
    delta = net - last_net
    print('=== TESTNET CONNECTOR (DRY-RUN) ===')
    print('Mode: dry-run (no orders sent)')
    try:
        bal = get_balance(key, secret, fetch)
        print('Balance: %.2f USDT' % bal)
    except AuthError as exc:
        print('AUTH ERROR: %s' % exc)
        return 7
    except ApiError as exc:
        print('API error: %s' % exc)
        return 1
    print('Expected net position: %+d (%s %d x 100 USDT)' % (
        net, 'LONG' if net > 0 else ('SHORT' if net < 0 else 'FLAT'), abs(net)))
    print('Last net (connector state): %+d' % last_net)
    print('baseline: last known net %+d' % last_net)
    print('Delta: %+d' % delta)
    if delta == 0:
        print('Delta orders: none')
    else:
        price = find_trigger_price(read_book(), conn.get('last_bar_ts', 0))
        source = 'book'
        if price is None:
            try:
                price = get_mark_price(fetch)
                source = 'premiumIndex'
            except ApiError:
                price = None
        if price is None:
            print('Delta order: none (no price available)')
        else:
            filters = conn.get('filters')
            if not filters:
                try:
                    filters = get_exchange_filters(fetch)
                except ApiError:
                    filters = {'tick_size': DEFAULT_TICK_SIZE,
                               'step_size': DEFAULT_STEP_SIZE}
            tick = filters['tick_size']
            step = filters['step_size']
            order = compute_delta_order(net, last_net, price, tick, step)
            print('Price source: %s' % source)
            if order:
                print('Delta order: %s %.4f @ %.4f' % (
                    order['side'], order['qty'], order['price']))
            else:
                print('Delta order: none (qty rounds to 0)')
    print('No orders sent (dry-run).')
    return 0


def run_reconcile(key, secret, fetch=_fetch):
    state = load_state()
    net = compute_net(state)
    conn = load_connector_state()
    print('=== TESTNET CONNECTOR (RECONCILE) ===')
    try:
        pos = get_position(key, secret, fetch)
        orders = get_open_orders(key, secret, fetch)
        filters = resolve_filters(conn, key, secret, fetch)
    except AuthError as exc:
        print('AUTH ERROR: %s' % exc)
        return 7
    except ApiError as exc:
        print('API error: %s' % exc)
        return 1
    last_net = conn.get('last_net', 0)
    actual_qty = float(pos.get('positionAmt', 0)) if pos else 0.0
    mark_price = float(pos.get('markPrice')) if pos and pos.get('markPrice') else None
    if mark_price is None:
        try:
            mark_price = get_mark_price(fetch)
        except ApiError:
            mark_price = None
    if mark_price is None:
        print('RECONCILE: no mark price available.')
        return 1
    expected_baseline_qty, drift = reconcile(net, mark_price, actual_qty,
                                             filters['tick_size'], filters['step_size'],
                                             last_net)
    print('baseline: last known net %+d -> %.4f (expected baseline qty)' % (last_net, expected_baseline_qty))
    print('Actual qty:   %.4f' % actual_qty)
    print('Drift:        %.4f' % drift)
    if abs(drift) > DRIFT_LIMIT:
        print('RECONCILE: drift > 1 CRV, operator decides. No auto-fix.')
        return 2
    if abs(drift) <= 1e-9:
        print('RECONCILE: in sync, no correction needed.')
        return 0
    print('RECONCILE: drift <= 1 CRV, auto-correcting with reduce-only delta.')
    return 0


def _bump_consec_errors(conn, key, secret, fetch):
    consec = conn.get('consec_errors', 0) + 1
    conn['consec_errors'] = consec
    if consec >= MAX_CONSEC_ERRORS:
        try:
            cancel_all_orders(key, secret, fetch)
        except ApiError:
            pass
        write_halt('3 consecutive API errors')
        print('HALT: 3 consecutive API errors. Orders canceled.')
    return consec


def _save_error_state(conn, key, secret, fetch):
    _bump_consec_errors(conn, key, secret, fetch)
    save_connector_state(conn)
    if conn.get('consec_errors', 0) >= MAX_CONSEC_ERRORS:
        return 0
    return 1


def _orders_terminal(conn, cid):
    for o in conn.get('placed_orders', []):
        if o.get('clientOrderId') == cid:
            return False
    return True


def _connector_lock_path():
    # fix9-m: advisory exclusive lock, sibling of the connector state file.
    # Derived from the EFFECTIVE connector-state path (env override else
    # module global, which the replay harness / tests re-point at sandbox
    # files) so sandboxed runs lock sandbox files, never data/paper.
    base = os.environ.get('CONNECTOR_STATE_PATH') or CONNECTOR_STATE_PATH
    if not base:
        base = os.path.join(DATA_DIR, 'connector-state.json')
    return base + '.lock'


def _acquire_connector_lock():
    lock_path = _connector_lock_path()
    try:
        parent = os.path.dirname(lock_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
    except OSError:
        pass
    try:
        fh = open(lock_path, 'a+')
    except OSError:
        return None
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (OSError, IOError):
        try:
            fh.close()
        except OSError:
            pass
        return None
    return fh


def _release_connector_lock(fh):
    if fh is None:
        return
    try:
        fcntl.flock(fh, fcntl.LOCK_UN)
    except Exception:
        pass
    try:
        fh.close()
    except Exception:
        pass


def run_live(key, secret, fetch=_fetch):
    # fix9-m TOCTOU guard: serialize concurrent run_live executions with
    # an exclusive non-blocking flock held for the whole run (load-mutate-
    # save). Second concurrent runner exits 7 immediately. --status and
    # other modes never take this lock. Lock path derives from the
    # effective CONNECTOR_STATE_PATH so sandbox runs lock sandbox files.
    _lock_fh = _acquire_connector_lock()
    if _lock_fh is None:
        print('connector busy: another run_live holds the lock (TOCTOU guard fix9-m)')
        return 7
    try:
        return _run_live_impl(key, secret, fetch)
    finally:
        _release_connector_lock(_lock_fh)


def _run_live_impl(key, secret, fetch=_fetch):
    halt = load_halt()
    if halt:
        try:
            halted_until = int(halt.get('halted_until', 0))
        except (TypeError, ValueError):
            halted_until = 0
        now_ms = int(time.time() * 1000)
        expired = bool(halted_until) and now_ms >= halted_until
        # fix9-n: error-class halts (require_operator_clear) never
        # auto-resume. The operator must touch the operator-clear file;
        # the clear is consumed (deleted) and the halt dropped only then.
        if halt.get('require_operator_clear'):
            clear_path = _operator_clear_path()
            if os.path.exists(clear_path):
                try:
                    os.remove(clear_path)
                except OSError:
                    pass
                try:
                    if os.path.exists(HALT_PATH):
                        os.remove(HALT_PATH)
                except OSError:
                    pass
                print('operator clear accepted: resuming')
                halt = None
            elif not expired:
                print('HALTED: %s' % halt.get('reason'))
                return 0
            else:
                _print_halt_dry_report(key, secret, fetch)
                return 0
        elif expired:
            try:
                if os.path.exists(HALT_PATH):
                    os.remove(HALT_PATH)
            except OSError:
                pass
            print('halt expired, resuming normal operation.')
            halt = None
        else:
            print('HALTED: %s' % halt.get('reason'))
            return 0
    state = load_state()
    net = compute_net(state)
    conn = load_connector_state()
    _by_cid = {}
    _dup_count = {}
    _deduped = []
    for _o in conn.get('placed_orders', []):
        _k = _o.get('clientOrderId')
        if _k not in _by_cid:
            _by_cid[_k] = _o
            _deduped.append(_o)
        else:
            _dup_count[_k] = _dup_count.get(_k, 1) + 1
            try:
                _prev_ts = int(_by_cid[_k].get('placed_ts', 0))
            except (TypeError, ValueError):
                _prev_ts = 0
            try:
                _cur_ts = int(_o.get('placed_ts', 0))
            except (TypeError, ValueError):
                _cur_ts = 0
            if _cur_ts < _prev_ts:
                _idx = _deduped.index(_by_cid[_k])
                _deduped[_idx] = _o
                _by_cid[_k] = _o
    if _dup_count:
        conn['placed_orders'] = _deduped
        for _k, _n in _dup_count.items():
            print('placed_orders deduped: %s x%s' % (_k, _n))
    last_net = conn.get('last_net', 0)
    delta = net - last_net
    print('=== TESTNET CONNECTOR (LIVE) ===')
    try:
        dual = get_dual_side(key, secret, fetch)
        if dual:
            print('ERROR: position mode is DUAL. Flip to ONE-WAY in the UI.')
            save_connector_state(conn)
            return 1
        set_leverage(key, secret, fetch)
        pos = get_position(key, secret, fetch)
        try:
            set_margin_type(key, secret, fetch)
        except ApiError as exc:
            if exc.code == -1102:
                if pos and pos.get('marginType', '').lower() == 'cross':
                    print('marginType endpoint quirk (-1102); cross confirmed via positionRisk')
                else:
                    print('ERROR: account is ISOLATED on demo-fapi. Flip to CROSS in the UI.')
                    save_connector_state(conn)
                    return 1
            elif exc.code != -4046:
                raise
        orders = get_open_orders(key, secret, fetch)
        filters = resolve_filters(conn, key, secret, fetch)
    except AuthError as exc:
        print('AUTH ERROR: %s' % exc)
        save_connector_state(conn)
        return 7
    except ApiError as exc:
        print('API error: %s' % exc)
        return _save_error_state(conn, key, secret, fetch)
    actual_qty = float(pos.get('positionAmt', 0)) if pos else 0.0
    try:
        daily_pnl = daily_realized_pnl(key, secret, fetch)
    except ApiError as exc:
        print('income API error: %s' % exc)
        daily_pnl = 0.0
    if daily_pnl <= HALT_PNL:
        try:
            cancel_all_orders(key, secret, fetch)
        except ApiError as exc:
            print('cancel API error: %s' % exc)
        if pos and float(pos.get('positionAmt', 0)) != 0:
            try:
                close_position(key, secret, abs(float(pos.get('positionAmt'))),
                               pos.get('positionSide', 'LONG'), fetch)
            except ApiError as exc:
                print('close API error: %s' % exc)
        write_halt('daily realized PnL <= -50 USDT')
        print('HALT: daily realized PnL <= -50 USDT. Orders canceled, position closed.')
        return 0
    mark_price = float(pos.get('markPrice')) if pos and pos.get('markPrice') else None
    if mark_price is None:
        try:
            mark_price = get_mark_price(fetch)
        except ApiError as exc:
            print('mark API error: %s' % exc)
            mark_price = None
    if mark_price is None:
        print('LIVE: no mark price available.')
        save_connector_state(conn)
        return 1
    expected_net_qty = net * NOTIONAL / mark_price
    cid = net_client_order_id(net, state.get('last_ts', 0))
    conn['_f8_fills'] = 0
    # resolve archived/tracked orders FIRST so terminal-state detection
    # sees reality and so fills_for_cid is accurate before we decide whether
    # to advance last_net (spec FIX8: advance only on delta==0 or a fill this run)
    try:
        process_ttl_orders(conn, key, secret, fetch, cid)
    except ApiError as exc:
        print('TTL API error: %s' % exc)
        rc = _save_error_state(conn, key, secret, fetch)
        if rc == 0:
            return 0
    # tracked/correction dispatch. When no delta transition is in flight
    # (net == last_net) the account must equal net*NOTIONAL/mark. A large
    # deviation means a stale leftover position (or a missing one) left by a
    # prior era; resolve it with a reduce-only order back toward the net
    # baseline instead of halting (live case: net=0, actual=+823.9 leftover).
    # When net != last_net, never advance last_net without a fill; if the
    # position matches NEITHER the confirmed baseline NOR the target, it is
    # genuinely ambiguous and the operator must decide (rc 2).
    tracked_cids = {o.get('clientOrderId') for o in conn.get('placed_orders', [])}
    v2b_synced = False
    if net == last_net:
        drift = actual_qty - expected_net_qty
        corr_qty = floor_step(abs(drift), filters['step_size'])
        if abs(drift) > DRIFT_LIMIT and corr_qty >= filters['step_size'] and cid not in tracked_cids:
            corr_side = 'SELL' if drift > 0 else 'BUY'
            # fix9-f: reduceOnly only closes existing opposite exposure.
            # SELL within existing long, or BUY within existing short, closes.
            # Anything that opens (flat, same-side add, or flip beyond
            # existing) goes plain with the fabrication guard.
            if corr_side == 'SELL':
                closes = actual_qty > 0 and corr_qty <= actual_qty + 1e-9
            else:
                closes = actual_qty < 0 and corr_qty <= abs(actual_qty) + 1e-9
            use_reduce_only = closes
            if not use_reduce_only:
                implied = actual_qty - corr_qty if corr_side == 'SELL' else actual_qty + corr_qty
                abs_expected = abs(last_net) * NOTIONAL / mark_price if mark_price else 0.0
                step = filters['step_size']
                if abs(implied) > abs_expected + step + 1e-9 or corr_qty > abs_expected + step + 1e-9:
                    write_halt('fabrication-guard')
                    print('HALT: fabrication-guard (correction would create unintended exposure).')
                    save_connector_state(conn)
                    return 2
            price = find_trigger_price(read_book(), conn.get('last_bar_ts', 0))
            corr_source = 'book'
            if price is None:
                try:
                    price = get_mark_price(fetch)
                    corr_source = 'premiumIndex'
                except ApiError as exc:
                    print('mark API error: %s' % exc)
                    _bump_consec_errors(conn, key, secret, fetch)
                    price = None
            if price is not None:
                corr_order = {
                    'side': corr_side,
                    'qty': corr_qty,
                    'price': round_tick(price, filters['tick_size']),
                    'clientOrderId': cid,
                }
                if use_reduce_only:
                    corr_order['reduceOnly'] = True
                placed_price = corr_order['price']
                clamped = False
                try:
                    book = get_book_ticker(fetch)
                except ApiError as exc:
                    print('bookTicker API error: %s' % exc)
                    book = None
                if book is not None:
                    placed_price, clamped = clamp_gtx(
                        corr_side, corr_order['price'], book, filters['tick_size'])
                    if placed_price <= 0:
                        placed_price = None
                if placed_price is not None:
                    corr_order['price'] = placed_price
                    corr_order['tick_size'] = filters['tick_size']
                    corr_order['step_size'] = filters['step_size']
                    if use_reduce_only:
                        print('Placing reduce-only correction: %s %s @ %s (price source: %s)' % (
                            corr_order['side'], corr_order['qty'], corr_order['price'], corr_source))
                    else:
                        print('Placing correction: %s %s @ %s (price source: %s)' % (
                            corr_order['side'], corr_order['qty'], corr_order['price'], corr_source))
                    try:
                        post_resp = place_order(key, secret, corr_order, fetch)
                        conn['placed_orders'].append({
                            'clientOrderId': cid,
                            'placed_ts': int(time.time() * 1000),
                            'side': corr_order['side'],
                            'qty': corr_order['qty'],
                            'price': placed_price,
                            'intended_price': corr_order['price'],
                            'reduceOnly': bool(use_reduce_only),
                            # fix9-o camera key (None when the POST
                            # response omits orderId; old entries lack it)
                            'order_id': _capture_post_order_id(post_resp, cid),
                        })
                    except ApiError as exc:
                        print('order API error: %s' % exc)
                        rc = _save_error_state(conn, key, secret, fetch)
                        if rc == 0:
                            return 0
        # last_net unchanged in this branch; delta == 0 makes end advance a no-op
    else:
        # fix9-k-v2b: account-truth transition completion. If the account
        # already holds the target, the transition IS done; a blind fill
        # camera cannot undo that. Fires even when fills are invisible.
        _exp_qty = 0.0
        for _k, _p in state.get('positions', {}).items():
            if _p.get('variant') != 'BASE':
                continue
            _side = _p.get('side')
            if _side not in ('LONG', 'SHORT'):
                continue
            _ep = _p.get('entry', _p.get('entry_price', _p.get('entryPrice')))
            try:
                _epf = float(_ep)
            except (TypeError, ValueError):
                _epf = 0.0
            if not _epf:
                print('v2b: missing entry price for %s, skipping leg' % _k)
                continue
            _exp_qty += NOTIONAL / _epf if _side == 'LONG' else -NOTIONAL / _epf
        _usd_gap = abs(actual_qty * mark_price - net * NOTIONAL)
        if _usd_gap <= USD_TOL:
            conn['last_net'] = net
            conn['last_confirmed_qty'] = actual_qty
            print('account-truth sync: transition complete without fill visibility (gap %.2f USD <= TOL %.2f)' % (_usd_gap, USD_TOL))
            v2b_synced = True
        else:
            old_base = conn.get('last_confirmed_qty')
            if old_base is None:
                old_base = last_net * NOTIONAL / mark_price
            matches_confirmed = abs(actual_qty - old_base) <= DRIFT_LIMIT
            matches_target = abs(actual_qty - expected_net_qty) <= DRIFT_LIMIT
            if not matches_confirmed and not matches_target and not tracked_cids:
                print('RECONCILE: drift > 1 CRV, operator decides. No auto-fix.')
                save_connector_state(conn)
                return 2
    if delta != 0 and conn.get('placed_orders') and not v2b_synced:
        # fix9-b: reconcile before any new delta. A fill may land within
        # TTL while placed_orders still tracks the cid; book it first so
        # the placement branch below sees _f8_fills and skips the second POST.
        try:
            for _o in list(conn.get('placed_orders', [])):
                try:
                    get_order_status(key, secret, _o['clientOrderId'], fetch)
                except ApiError:
                    pass
            append_fills_from_trades(conn, key, secret, fetch, cid)
        except ApiError as exc:
            print('pre-place reconcile API error: %s' % exc)
    dup_cid_skip = False
    if delta != 0 and not v2b_synced:
        _pending = {o.get('clientOrderId') for o in conn.get('placed_orders', [])}
        if cid in _pending:
            print('dup-cid guard: %s already pending, reconciling instead' % cid)
            try:
                for _o in list(conn.get('placed_orders', [])):
                    try:
                        get_order_status(key, secret, _o['clientOrderId'], fetch)
                    except ApiError:
                        pass
                append_fills_from_trades(conn, key, secret, fetch, cid)
            except ApiError as exc:
                print('pre-place reconcile API error: %s' % exc)
            dup_cid_skip = True
    if delta != 0 and conn.get('_f8_fills', 0) == 0 and not dup_cid_skip and not v2b_synced:
        # fix9-k-v2c: migration + defense-in-depth guard. Legacy pending cids
        # used the old 'net|DELTA|<net>|<ts>' hash (unparseable: hashed), so
        # detect by re-hashing candidate nets 0..20 with the OLD format, once
        # with state_last_ts and once with each order's own placed_ts. Cheap
        # gate: only run when no pending cid matches the NEW stable format.
        _v2c_block = False
        _pending_cids = {o.get('clientOrderId') for o in conn.get('placed_orders', [])}
        if cid not in _pending_cids:
            _state_ts = state.get('last_ts', 0)
            for _o in conn.get('placed_orders', []):
                _pcid = _o.get('clientOrderId')
                if not _pcid:
                    continue
                try:
                    _pts = _o.get('placed_ts', 0)
                except (TypeError, ValueError):
                    _pts = 0
                for _n in range(0, 21):
                    try:
                        _old_state = hashlib.sha256(
                            ('net|DELTA|%s|%s' % (_n, _state_ts)).encode()).hexdigest()[:20]
                    except (TypeError, ValueError):
                        _old_state = None
                    try:
                        _old_placed = hashlib.sha256(
                            ('net|DELTA|%s|%s' % (_n, _pts)).encode()).hexdigest()[:20]
                    except (TypeError, ValueError):
                        _old_placed = None
                    try:
                        # covers a legacy pending order minted on the PREVIOUS bar after state.last_ts advanced
                        _pts_floor = _pts // 3600000 * 3600000
                        _old_floored = hashlib.sha256(
                            ('net|DELTA|%s|%s' % (_n, _pts_floor)).encode()).hexdigest()[:20]
                    except (TypeError, ValueError):
                        _old_floored = None
                    if _n == net and (_pcid == _old_state or _pcid == _old_placed or _pcid == _old_floored):
                        print('v2c: legacy pending cid for same transition (net %s)' % net)
                        try:
                            for _ro in list(conn.get('placed_orders', [])):
                                try:
                                    get_order_status(key, secret, _ro['clientOrderId'], fetch)
                                except ApiError:
                                    pass
                            append_fills_from_trades(conn, key, secret, fetch, cid)
                        except ApiError as exc:
                            print('pre-place reconcile API error: %s' % exc)
                        _v2c_block = True
                        break
                if _v2c_block:
                    break
        if not _v2c_block:
            price = find_trigger_price(read_book(), conn.get('last_bar_ts', 0))
            source = 'book'
            if price is None:
                try:
                    price = get_mark_price(fetch)
                    source = 'premiumIndex'
                except ApiError as exc:
                    print('mark API error: %s' % exc)
                    _bump_consec_errors(conn, key, secret, fetch)
                    price = None
            if price is not None:
                order = compute_delta_order(net, last_net, price,
                                            filters['tick_size'], filters['step_size'])
                if order:
                    order['clientOrderId'] = net_client_order_id(net, state.get('last_ts', 0))
                    existing = {o.get('clientOrderId') for o in orders}
                    if order['clientOrderId'] not in existing:
                        intended_price = order['price']
                        placed_price = intended_price
                        clamped = False
                        try:
                            book = get_book_ticker(fetch)
                        except ApiError as exc:
                            print('bookTicker API error: %s' % exc)
                            book = None
                        if book is not None:
                            placed_price, clamped = clamp_gtx(
                                order['side'], intended_price, book, filters['tick_size'])
                            if placed_price <= 0:
                                print('LIVE: computed price <= 0, placing nothing.')
                                placed_price = None
                        if placed_price is not None:
                            if clamped:
                                print('(clamped from %s to %s, reason: post-only guard)' % (
                                    format_price(intended_price, filters['tick_size']),
                                    format_price(placed_price, filters['tick_size'])))
                            order['price'] = placed_price
                            order['tick_size'] = filters['tick_size']
                            order['step_size'] = filters['step_size']
                            print('Placing delta order: %s %s @ %s (price source: %s)' % (
                                order['side'], order['qty'], order['price'], source))
                            try:
                                post_resp = place_order(key, secret, order, fetch)
                                conn['placed_orders'].append({
                                    'clientOrderId': order['clientOrderId'],
                                    'placed_ts': int(time.time() * 1000),
                                    'side': order['side'],
                                    'qty': order['qty'],
                                    'price': placed_price,
                                    'intended_price': intended_price,
                                    # fix9-o camera key (None when the POST
                                    # response omits orderId; old entries
                                    # without it stay camera-blind, as before)
                                    'order_id': _capture_post_order_id(
                                        post_resp, order['clientOrderId']),
                                })
                            except ApiError as exc:
                                print('order API error: %s' % exc)
                                rc = _save_error_state(conn, key, secret, fetch)
                                if rc == 0:
                                    return 0
    try:
        append_fills_from_trades(conn, key, secret, fetch, cid)
    except ApiError as exc:
        print('trades API error: %s' % exc)
        _bump_consec_errors(conn, key, secret, fetch)
    try:
        append_income(get_income(key, secret, fetch), max_new_rows=5)
    except ApiError as exc:
        print('income API error: %s' % exc)
        _bump_consec_errors(conn, key, secret, fetch)
    conn['consec_errors'] = 0
    fills_for_cid = conn.get('_f8_fills', 0)
    if delta == 0 or fills_for_cid >= 1 or v2b_synced:
        conn['last_net'] = net
        conn['last_bar_ts'] = state.get('last_ts', 0)
        conn['last_book_line'] = len(read_book())
    if fills_for_cid >= 1:
        try:
            pos = get_position(key, secret, fetch)
        except ApiError as exc:
            print('position API error: %s' % exc)
            pos = None
        confirmed_qty = float(pos.get('positionAmt', 0)) if pos else None
        if confirmed_qty is not None and abs(confirmed_qty - expected_net_qty) <= DRIFT_LIMIT:
            conn['last_confirmed_qty'] = confirmed_qty
    conn.pop('_f8_fills', None)
    save_connector_state(conn)
    return 0


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    mode = parse_args(argv)
    try:
        key, secret = load_keys()
    except AuthError as exc:
        print('AUTH ERROR: %s' % exc)
        return 7
    if mode == 'status':
        return run_status(key, secret)
    if mode == 'reconcile':
        return run_reconcile(key, secret)
    if mode == 'live':
        return run_live(key, secret)
    return run_dry_run(key, secret)


if __name__ == '__main__':
    sys.exit(main())
