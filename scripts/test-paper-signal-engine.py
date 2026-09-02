#!/usr/bin/env python3
import importlib.util
import json
import os
import tempfile
import sys

import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_engine():
    path = os.path.join(SCRIPT_DIR, 'paper-signal-engine.py')
    spec = importlib.util.spec_from_file_location('paper_signal_engine', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


eng = _load_engine()


def synth(opens, closes):
    bars = []
    for o, c in zip(opens, closes):
        ot = 1700000000000 + len(bars) * 3600000
        bars.append({
            'ot': ot,
            'ct': ot + 3600000,
            'o': o,
            'h': max(o, c),
            'l': min(o, c),
            'c': c,
        })
    return bars


def test_no_lookahead():
    np.random.seed(7)
    close = 100.0 + np.cumsum(np.random.randn(120)) * 2.0
    openp = 100.0 + np.cumsum(np.random.randn(120)) * 2.0
    bars = []
    for i in range(len(close)):
        o = float(openp[i])
        c = float(close[i])
        ot = 1700000000000 + i * 3600000
        bars.append({'ot': ot, 'ct': ot + 3600000,
                     'o': o, 'h': max(o, c), 'l': min(o, c), 'c': c})
    ind = eng.compute_indicators(bars)
    state = {'last_ts': 0, 'positions': {}}
    entries, nstate = eng.process_book(bars, state, 'test', 0.0)
    ots = [b['ot'] for b in bars]
    for rec in entries:
        if rec['event'] != 'ENTRY':
            continue
        idx = ots.index(int(rec['ts']))
        assert idx >= 1, 'entry cannot be at first bar'
        sig_idx = idx - 1
        entry_price = rec['price']
        nopen = ind['open'][idx]
        assert abs(entry_price - nopen) < 1e-9, 'entry not at next bar open'
        sig = eng.signal_at(rec['strategy'], ind, sig_idx, 0.0)
        assert sig == rec['side'], 'no signal at prior close to justify entry'
        assert abs(entry_price - ind['close'][sig_idx]) > 1e-9, \
            'entry must use next open, not signal-bar close'


def test_candle3_fires_on_3_red():
    opens = [100.0] * 40
    closes = [100.0] * 40
    closes[10] = 99.0
    closes[11] = 98.0
    closes[12] = 97.0
    bars = synth(opens, closes)
    ind = eng.compute_indicators(bars)
    state = {'last_ts': 0, 'positions': {}}
    entries, _ = eng.process_book(bars, state, 'test', 0.0)
    found = [r for r in entries if r['strategy'] == 'candle3'
             and r['event'] == 'ENTRY' and r['variant'] == 'BASE']
    assert found, 'candle3 LONG entry expected'
    entry = found[0]
    assert entry['ts'] == bars[13]['ot'], 'entry must fire at bar 13 open'
    assert entry['side'] == 'LONG'


def test_hard_stop_intrabar():
    bars = synth([10.0] * 40, [15.0] * 40)
    bars[0] = {'ot': bars[0]['ot'], 'o': 10.0, 'h': 12.0, 'l': 8.0, 'c': 11.0}
    ind = eng.compute_indicators(bars)
    entry_price = 15.0
    stop = entry_price * (1.0 - eng.HARD_STOP_PCT)
    pos = {'strategy': 'candle3', 'variant': 'HARD-STOP', 'side': 'LONG',
           'entry': entry_price, 'entry_idx': 0, 'stop': stop}
    bars[5] = {'ot': bars[5]['ot'], 'o': 15.0, 'h': 16.0, 'l': 13.0, 'c': 14.0}
    ind = eng.compute_indicators(bars)
    res = eng.exit_check('x', pos, ind, 5)
    assert res is not None
    reason, eprice = res
    assert reason == 'HARD_STOP'
    assert eprice == stop
    assert abs(eprice - bars[5]['c']) > 1e-12, 'stop uses stop price not close'


def test_state_idempotency():
    np.random.seed(3)
    close = 100.0 + np.cumsum(np.random.randn(200)) * 1.5
    openp = np.roll(close, 1)
    openp[0] = close[0]
    bars = []
    for i in range(len(close)):
        o = float(openp[i])
        c = float(close[i])
        ot = 1700000000000 + i * 3600000
        bars.append({'ot': ot, 'ct': ot + 3600000,
                     'o': o, 'h': max(o, c), 'l': min(o, c), 'c': c})
    state = {'last_ts': 0, 'positions': {}}
    entries1, state1 = eng.process_book(bars, state, 'run1', 0.0)
    entries2, state2 = eng.process_book(bars, state1, 'run2', 0.0)
    assert state1['last_ts'] == bars[-1]['ot']
    assert state2['last_ts'] == bars[-1]['ot']
    def keys(book):
        k = set()
        for r in book:
            k.add((r['ts'], r['strategy'], r['variant'], r['event']))
        return k
    k1 = keys(entries1)
    k2 = keys(entries2)
    assert len(k1 & k2) == 0, 'second run re-produced trades from first run'

    legacy = {
        'last_ts': 1788368400000,
        'schema': 1,
        'positions': {
            'candle3|BASE': {'strategy': 'candle3', 'variant': 'BASE',
                             'side': 'LONG', 'entry': 0.3674,
                             'entry_idx': 7},
            'wr14|HARD-STOP': {'strategy': 'wr14', 'variant': 'HARD-STOP',
                               'side': 'LONG', 'entry': 0.237,
                               'entry_idx': 153, 'stop': 0.23463},
        },
    }
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, 'state.json')
        with open(path, 'w') as f:
            json.dump(legacy, f)
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            migrated = eng.load_state(path)
        assert migrated['schema'] == 2, 'legacy schema-1 must migrate to 2'
        assert migrated['positions'] == {}, \
            'legacy entry_idx positions must be dropped'
        assert 'migration: dropped 2 legacy positions' in err.getvalue(), \
            'must warn on stderr about dropped legacy positions'


def test_legacy_schema1_migration():
    legacy = {
        'last_ts': 1788368400000,
        'schema': 1,
        'positions': {
            'candle3|BASE': {'strategy': 'candle3', 'variant': 'BASE',
                             'side': 'LONG', 'entry': 0.3674,
                             'entry_idx': 7},
            'wr14|HARD-STOP': {'strategy': 'wr14', 'variant': 'HARD-STOP',
                               'side': 'LONG', 'entry': 0.237,
                               'entry_idx': 153, 'stop': 0.23463},
        },
    }
    import contextlib
    import io
    eng.STATE_PATH = '/nonexistent/state.json'
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        migrated = eng.load_state_impl(legacy)
    assert migrated['schema'] == 2
    assert migrated['positions'] == {}, \
        'legacy entry_idx positions must be dropped'
    assert 'migration: dropped 2 legacy positions' in err.getvalue(), \
        'must warn on stderr about dropped legacy positions'


def test_state_idempotency_legacy_load():
    import contextlib
    import io
    legacy = {'last_ts': 1788368400000, 'schema': 1, 'positions': {
        'candle3|BASE': {'strategy': 'candle3', 'variant': 'BASE',
                         'side': 'LONG', 'entry': 0.3674, 'entry_idx': 7}}}
    eng.STATE_PATH = '/nonexistent/state.json'
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        migrated = eng.load_state_impl(legacy)
    assert migrated['schema'] == 2
    assert migrated['positions'] == {}
    assert 'migration: dropped 1 legacy positions' in err.getvalue()


def test_fee_math_exact():
    entry = 100.0
    exit_price = 110.0
    side = 'LONG'
    gross = (exit_price - entry) / entry
    expected = gross - 2.0 * eng.FEE_PCT
    got = eng.pnl_pct_of(side, entry, exit_price)
    assert abs(got - expected) < 1e-12
    fees_each = 100.0 * 0.0005
    assert abs(fees_each - 0.05) < 1e-12, '0.05% of 100 notional'
    entry2 = 110.0
    exit2 = 90.0
    side2 = 'SHORT'
    g2 = (entry2 - exit2) / entry2
    exp2 = g2 - 2.0 * eng.FEE_PCT
    assert abs(eng.pnl_pct_of(side2, entry2, exit2) - exp2) < 1e-12


def test_funding_veto():
    bars = synth([100.0] * 40, [100.0] * 40)
    for i in range(40):
        bars[i]['h'] = 106.0
        bars[i]['l'] = 94.0
    for i in range(6, 40):
        bars[i]['c'] = 95.0
        bars[i]['l'] = 94.0
        bars[i]['h'] = 105.0
    ind = eng.compute_indicators(bars)
    for i in range(20, 40):
        v = ind['wr'][i]
        assert isinstance(v, (int, float)) and not (v > -80), 'expect wr < -80'
        break
    state = {'last_ts': 0, 'positions': {}}
    funding_hist = []
    for i in range(0, 40):
        ft = bars[i]['ot'] + 3600000
        funding_hist.append((ft, 0.0))
    entries, nstate = eng.process_book(bars, state, 'test', funding_hist)
    wr_base = [r for r in entries if r['strategy'] == 'wr14'
               and r['event'] == 'ENTRY' and r['variant'] == 'BASE']
    assert wr_base, 'wr14 should fire when funding is below gate'
    first_ts = wr_base[0]['ts']
    assert first_ts is not None

    big = [(bars[i]['ot'] + 3600000, 0.0005) for i in range(0, 40)]
    entries2, _ = eng.process_book(bars, state, 'test', big)
    wr2 = [r for r in entries2 if r['strategy'] == 'wr14'
           and r['event'] == 'ENTRY'
           and r['ts'] == first_ts]
    assert wr2 == [], 'wr14 must be vetoed when mapped funding > 0.02%'
    entries3, _ = eng.process_book(bars, {'last_ts': 0, 'positions': {}},
                                   'test', big)
    wr3 = [r for r in entries3 if r['strategy'] == 'wr14'
           and r['event'] == 'ENTRY' and r['ts'] == first_ts]
    assert wr3 == [], 'wr14 veto holds when gate funding matches signal bar'


def test_incomplete_bar_ignored():
    bars = synth([100.0] * 20, [100.0] * 20)
    bars[5] = {'ot': bars[5]['ot'], 'ct': bars[5]['ct'],
               'o': 100.0, 'h': 101.0, 'l': 99.0, 'c': 100.0}
    bars[16]['c'] = 99.0
    bars[17]['c'] = 98.0
    bars[18]['c'] = 97.0
    last_ot = bars[-1]['ot']
    last_ct = bars[-1]['ct']
    state = {'last_ts': 0, 'positions': {}}
    mid_last = last_ot + 3600000 // 2
    entries_unclosed, nstate_unclosed = eng.process_book(
        bars, dict(state), 'r', 0.0, now_ms=mid_last)
    assert not any(r['ts'] == last_ot for r in entries_unclosed), \
        'incomplete last bar must not host entries/signals/exits'
    assert nstate_unclosed['last_ts'] == bars[18]['ot'], \
        'incomplete bar must not advance last_ts past last closed bar'
    entries_closed, nstate_closed = eng.process_book(
        bars, dict(state), 'r', 0.0, now_ms=last_ct + 3600000)
    assert any(r['ts'] == last_ot for r in entries_closed), \
        'once closed, the bar is processed for entries'
    assert nstate_closed['last_ts'] == last_ot, \
        'fully closed window must advance last_ts to last bar'


def main():
    tests = [
        test_no_lookahead,
        test_candle3_fires_on_3_red,
        test_hard_stop_intrabar,
        test_state_idempotency,
        test_fee_math_exact,
        test_funding_veto,
        test_incomplete_bar_ignored,
    ]
    for t in tests:
        t()
        print('PASS %s' % t.__name__)
    print('ALL TESTS PASSED')


if __name__ == '__main__':
    main()
