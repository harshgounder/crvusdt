#!/usr/bin/env python3
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(REPO_DIR, 'data', 'paper')
BOOK_PATH = os.path.join(DATA_DIR, 'paper-book.jsonl')
STATE_PATH = os.path.join(DATA_DIR, 'state.json')

API_KLINE = 'https://fapi.binance.com/fapi/v1/klines?symbol=CRVUSDT&interval=1h&limit=500'
API_FUNDING = 'https://fapi.binance.com/fapi/v1/fundingRate?symbol=CRVUSDT&limit=1000'
API_PREMIUM = 'https://fapi.binance.com/fapi/v1/premiumIndex?symbol=CRVUSDT'

STRATEGIES = ['candle3', 'rsi_fade', 'zscore', 'wr14']
VARIANTS = ['BASE', 'HARD-STOP', 'TIME-STOP', 'ATR-STOP']

NOTIONAL = 100.0
FEE_PCT = 0.0005
HARD_STOP_PCT = 0.01
ATR_STOP_MULT = 2.0
ATR_PERIOD = 14
TIME_STOP_BARS = 24
FUNDING_GATE = 0.0002

KLINE_PATH = API_KLINE


def http_json(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/8'})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except (urllib.error.URLError, urllib.error.HTTPError,
                TimeoutError, OSError, json.JSONDecodeError) as exc:
            last = exc
            if attempt < 2:
                time.sleep(2)
    raise last


def fetch_klines():
    rows = http_json(KLINE_PATH)
    bars = []
    for r in rows:
        try:
            bars.append({
                'ot': int(r[0]),
                'o': float(r[1]),
                'h': float(r[2]),
                'l': float(r[3]),
                'c': float(r[4]),
                'ct': int(r[6]),
            })
        except (ValueError, TypeError, IndexError):
            continue
    return [b for b in bars if b['o'] > 0 and b['c'] > 0 and b['h'] > 0 and b['l'] > 0]


def fetch_funding():
    data = http_json(API_PREMIUM)
    try:
        return float(data.get('lastFundingRate', 0.0))
    except (TypeError, ValueError):
        return 0.0


def fetch_funding_history():
    data = http_json(API_FUNDING)
    out = []
    for r in data:
        try:
            out.append((int(r['fundingTime']), float(r['fundingRate'])))
        except (KeyError, TypeError, ValueError):
            continue
    out.sort()
    return out


def resolve_funding(funding, ts):
    if isinstance(funding, (int, float)):
        return float(funding)
    rate = 0.0
    for ft, r in funding:
        if ft <= ts:
            rate = r
        else:
            break
    return rate


def rolling_mean(x, w):
    n = x.shape[0]
    out = np.full(n, np.nan)
    if n < w:
        return out
    c = np.cumsum(np.insert(x, 0, 0.0))
    out[w - 1:] = (c[w:] - c[:-w]) / w
    return out


def rolling_std(x, w):
    n = x.shape[0]
    out = np.full(n, np.nan)
    if n < w:
        return out
    c = np.cumsum(np.insert(x, 0, 0.0))
    c2 = np.cumsum(np.insert(x * x, 0, 0.0))
    s = c[w:] - c[:-w]
    sq = c2[w:] - c2[:-w]
    var = np.maximum(sq / w - (s / w) ** 2, 0.0)
    out[w - 1:] = np.sqrt(var)
    return out


def rsi(close, w):
    n = close.shape[0]
    out = np.full(n, np.nan)
    if n < 2:
        return out
    delta = np.diff(close)
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)
    if n - 1 < w:
        return out
    cg = np.cumsum(np.insert(gain, 0, 0.0))
    cl = np.cumsum(np.insert(loss, 0, 0.0))
    ag = (cg[w:] - cg[:-w]) / w
    al = (cl[w:] - cl[:-w]) / w
    with np.errstate(divide='ignore', invalid='ignore'):
        rs = np.where(al > 1e-12, ag / al, 0.0)
        r = np.where(al > 1e-12, 100.0 - 100.0 / (1.0 + rs), 100.0)
    out[w:] = r
    return out


def williams_r(high, low, close, w):
    n = close.shape[0]
    out = np.full(n, np.nan)
    if n < w:
        return out
    for k in range(w - 1, n):
        hh = float(high[k - w + 1:k + 1].max())
        ll = float(low[k - w + 1:k + 1].min())
        if hh - ll < 1e-12:
            out[k] = -50.0
        else:
            out[k] = (hh - close[k]) / (hh - ll) * -100.0
    return out


def atr(high, low, close, w):
    n = close.shape[0]
    out = np.full(n, np.nan)
    if n < 2:
        return out
    tr = np.maximum(high[1:] - low[1:],
                    np.maximum(np.abs(high[1:] - close[:-1]),
                               np.abs(low[1:] - close[:-1])))
    if n - 1 < w:
        return out
    c = np.cumsum(np.insert(tr, 0, 0.0))
    out[w:] = (c[w:] - c[:-w]) / w
    return out


def compute_indicators(bars):
    n = len(bars)
    close = np.array([b['c'] for b in bars], dtype=float)
    high = np.array([b['h'] for b in bars], dtype=float)
    low = np.array([b['l'] for b in bars], dtype=float)
    openp = np.array([b['o'] for b in bars], dtype=float)
    sma20 = rolling_mean(close, 20)
    sma50 = rolling_mean(close, 50)
    std50 = rolling_std(close, 50)
    z = np.where(std50 > 1e-12, (close - sma50) / std50, 0.0)
    return {
        'open': openp,
        'close': close,
        'high': high,
        'low': low,
        'sma20': sma20,
        'z': z,
        'rsi': rsi(close, 7),
        'wr': williams_r(high, low, close, 14),
        'atr': atr(high, low, close, ATR_PERIOD),
    }


def signal_at(st, ind, i, funding):
    if st == 'candle3':
        if i < 3:
            return None
        c = ind['close']
        if c[i] < c[i - 1] and c[i - 1] < c[i - 2] and c[i - 2] < c[i - 3]:
            return 'LONG'
        if c[i] > c[i - 1] and c[i - 1] > c[i - 2] and c[i - 2] > c[i - 3]:
            return 'SHORT'
        return None
    if st == 'rsi_fade':
        v = ind['rsi'][i]
        if np.isnan(v):
            return None
        if v < 25:
            return 'LONG'
        if v > 75:
            return 'SHORT'
        return None
    if st == 'zscore':
        if np.isnan(ind['z'][i]):
            return None
        if ind['z'][i] < -2:
            return 'LONG'
        if ind['z'][i] > 2:
            return 'SHORT'
        return None
    if st == 'wr14':
        if abs(funding) > FUNDING_GATE:
            return None
        if np.isnan(ind['wr'][i]):
            return None
        if ind['wr'][i] < -80:
            return 'LONG'
        if ind['wr'][i] > -20:
            return 'SHORT'
        return None
    return None


def compute_stop(var, side, eprice, atr_v):
    if var == 'HARD-STOP':
        if side == 'LONG':
            return eprice * (1.0 - HARD_STOP_PCT)
        return eprice * (1.0 + HARD_STOP_PCT)
    if var == 'ATR-STOP':
        dist = ATR_STOP_MULT * atr_v
        if side == 'LONG':
            return eprice - dist
        return eprice + dist
    return None


def exit_check(key, pos, ind, i, ots=None):
    var = pos['variant']
    side = pos['side']
    low = ind['low'][i]
    high = ind['high'][i]
    close = ind['close'][i]
    if var == 'BASE':
        v = ind['sma20'][i]
        if np.isnan(v):
            return None
        if side == 'LONG' and close > v:
            return ('BASE_SIGNAL', float(close))
        if side == 'SHORT' and close < v:
            return ('BASE_SIGNAL', float(close))
    elif var == 'HARD-STOP':
        stop = pos['stop']
        if stop is None:
            return None
        if side == 'LONG' and low <= stop:
            return ('HARD_STOP', stop)
        if side == 'SHORT' and high >= stop:
            return ('HARD_STOP', stop)
    elif var == 'ATR-STOP':
        stop = pos['stop']
        if stop is None:
            return None
        if side == 'LONG' and low <= stop:
            return ('ATR_STOP', stop)
        if side == 'SHORT' and high >= stop:
            return ('ATR_STOP', stop)
    elif var == 'TIME-STOP':
        if 'entry_ot' in pos and ots is not None:
            held = (ots[i] - pos['entry_ot']) // 3600000
        else:
            held = i - pos.get('entry_idx', 0)
        if held >= TIME_STOP_BARS:
            return ('TIME_STOP', float(close))
    return None


def pnl_pct_of(side, entry, exit_price):
    if side == 'LONG':
        gross = (exit_price - entry) / entry
    else:
        gross = (entry - exit_price) / entry
    return gross - 2.0 * FEE_PCT


def process_book(bars, state, run_id, funding=0.0, now_ms=None):
    n = len(bars)
    new_entries = []
    if n == 0:
        return new_entries, state
    if now_ms is None:
        now_ms = time.time() * 1000.0
    ind = compute_indicators(bars)
    ots = [b['ot'] for b in bars]
    cts = [b['ct'] for b in bars]
    last_ts = state.get('last_ts', 0)
    start = n
    for s_i in range(n):
        if ots[s_i] > last_ts:
            start = s_i
            break
    positions = dict(state.get('positions', {}))
    last_closed = -1
    for i in range(n):
        if cts[i] < now_ms:
            last_closed = i
    max_proc = last_closed + 1
    signals_fired = 0
    for i in range(start, max_proc):
        for key in list(positions.keys()):
            pos = positions[key]
            res = exit_check(key, pos, ind, i, ots)
            if res is None:
                continue
            reason, eprice = res
            pnl = pnl_pct_of(pos['side'], pos['entry'], eprice)
            new_entries.append({
                'ts': ots[i],
                'strategy': pos['strategy'],
                'variant': pos['variant'],
                'event': 'EXIT',
                'side': pos['side'],
                'price': eprice,
                'fees': NOTIONAL * FEE_PCT,
                'pnl_pct': pnl,
                'reason': reason,
                'run_id': run_id,
            })
            del positions[key]
        if i + 1 < max_proc:
            for st in STRATEGIES:
                f_rate = resolve_funding(funding, ots[i] + 3600000)
                side = signal_at(st, ind, i, f_rate)
                if side is None:
                    continue
                signals_fired += 1
                for var in VARIANTS:
                    key = st + '|' + var
                    if key in positions:
                        continue
                    eprice = float(ind['open'][i + 1])
                    stop = compute_stop(var, side, eprice,
                                        float(ind['atr'][i + 1]))
                    if var == 'ATR-STOP' and stop is None:
                        continue
                    new_entries.append({
                        'ts': ots[i + 1],
                        'strategy': st,
                        'variant': var,
                        'event': 'ENTRY',
                        'side': side,
                        'price': eprice,
                        'fees': NOTIONAL * FEE_PCT,
                        'pnl_pct': None,
                        'reason': None,
                        'run_id': run_id,
                    })
                    positions[key] = {
                        'strategy': st,
                        'variant': var,
                        'side': side,
                        'entry': eprice,
                        'entry_ot': ots[i + 1],
                        'stop': stop,
                    }
    if start < max_proc and max_proc >= 1:
        state['last_ts'] = ots[max(0, max_proc - 1)]
    state['positions'] = {k: positions[k] for k in positions}
    return new_entries, state


def load_state(state_path=None):
    if state_path is None:
        state_path = STATE_PATH
    if not os.path.exists(state_path):
        return {'last_ts': 0, 'positions': {}}
    try:
        with open(state_path) as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return {'last_ts': 0, 'positions': {}}
        data.setdefault('last_ts', 0)
        data.setdefault('positions', {})
        if data.get('schema', 1) < 2:
            positions = data.get('positions', {})
            dropped = [k for k, pos in positions.items()
                       if 'entry_idx' in pos and 'entry_ot' not in pos]
            for k in dropped:
                del positions[k]
            if dropped:
                sys.stderr.write(
                    'migration: dropped %d legacy positions (entry_idx-era '
                    'state cannot be trusted for time-stop math)\n'
                    % len(dropped))
            data['positions'] = positions
            data['schema'] = 2
        return data
    except (ValueError, OSError):
        return {'last_ts': 0, 'positions': {}}


def sanitize(obj):
    if isinstance(obj, float):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return obj
    if isinstance(obj, dict):
        return {k: sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    return obj


def save_state(state):
    tmp = STATE_PATH + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(sanitize(state), f)
    os.replace(tmp, STATE_PATH)


def open_summary(positions, ind):
    last = float(ind['close'][-1])
    rows = []
    for key, pos in positions.items():
        entry = pos['entry']
        if pos['side'] == 'LONG':
            up = (last - entry) / entry
        else:
            up = (entry - last) / entry
        rows.append((key, pos['side'], up))
    return rows


def real_run():
    try:
        bars = fetch_klines()
        funding_hist = fetch_funding_history()
        funding_live = fetch_funding()
    except Exception as exc:
        sys.stderr.write('error fetching data: %s\n' % (exc,))
        sys.exit(1)
    if not bars:
        sys.stderr.write('error: no valid klines fetched\n')
        sys.exit(1)
    os.makedirs(DATA_DIR, exist_ok=True)
    state = load_state()
    now_ms = time.time() * 1000.0
    new_bars = count_new_bars(bars, state.get('last_ts', 0), now_ms)
    run_id = datetime.now(timezone.utc).isoformat()

    last_ct = max(b['ct'] for b in bars)
    incomplete = last_ct >= now_ms

    new_entries, state = process_book(bars, state, run_id,
                                      funding_hist, now_ms=now_ms)

    existing = set()
    if os.path.exists(BOOK_PATH):
        with open(BOOK_PATH) as f:
            existing = set(f.read().splitlines())
    written = 0
    with open(BOOK_PATH, 'a') as f:
        for rec in new_entries:
            line = json.dumps(rec)
            if line not in existing:
                f.write(line + '\n')
                existing.add(line)
                written += 1
    save_state(state)

    closed = sum(1 for rec in new_entries if rec['event'] == 'EXIT')
    opened = sum(1 for rec in new_entries if rec['event'] == 'ENTRY')
    ind = compute_indicators(bars)
    open_rows = open_summary(state['positions'], ind)
    print('run_id=%s' % run_id)
    print('bars=%d new_bars_processed=%d signals_fired=%d '
          'trades_closed=%d book_entries_created=%d '
          'open_positions=%d' %
          (len(bars), new_bars, opened, closed, written, len(open_rows)))
    for key, side, up in open_rows:
        print('open %s %s unrealized_pnl=%.4f%%' % (key, side, up * 100.0))
    if incomplete:
        print('note: last bar is provisional (not yet closed); '
              'last_ts not advanced past it')


def run():
    real_run()


def count_new_bars(bars, last_ts, now_ms=None):
    if now_ms is None:
        now_ms = time.time() * 1000.0
    n = 0
    for b in bars:
        if b['ot'] > last_ts and b['ct'] < now_ms:
            n += 1
    return n


if __name__ == '__main__':
    run()
