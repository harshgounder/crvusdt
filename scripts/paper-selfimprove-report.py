#!/usr/bin/env python3
"""paper-selfimprove-report.py - offline self-improvement review for the
crvusdt paper loop.

Reads data/paper/paper-book.jsonl (the engine's event book), groups EXIT
rows by (strategy, variant), and prints a per-cell evidence table:

  n, winrate, avg pnl_pct per trade, expectancy (sum of pnl_pct), max
  drawdown of the cumulative curve, first/last ts, late-vs-early flip.

For BASE cells (the books the connector mirrors) it also prints a WEIGHT
SUGGESTION table guarded by the >=5 settled outcomes noise rule. This tool
is READ ONLY: it writes nothing, touches no state, needs no keys, no
network. It is advisory. A human approves every weight change.

Usage:
  python3 scripts/paper-selfimprove-report.py [path-to-paper-book.jsonl]

Repo rules: stdlib only, UTC, no em dashes, no AI-tell words.
"""

import collections
import json
import os
import sys


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
DEFAULT_BOOK = os.path.join(REPO_DIR, 'data', 'paper', 'paper-book.jsonl')

STRATEGIES = ['candle3', 'rsi_fade', 'zscore', 'wr14']
VARIANTS = ['BASE', 'HARD-STOP', 'TIME-STOP', 'ATR-STOP']
MIN_EVIDENCE = 5          # noise guard: weights only move at n >= 5
WEIGHT_MIN = 0.25
WEIGHT_MAX = 2.0
WEIGHT_STEP = 0.25        # one notch per +-0.05% per-trade expectancy
EDGE_NOTCH = 0.0005       # 0.05% expectancy per trade = one weight notch
LATE_FRAC = 0.5           # late window = most recent half of exits


def load_book(path):
    rows = []
    bad = 0
    if not os.path.exists(path):
        return rows, bad
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                bad += 1
    return rows, bad


def table_line(cells, title):
    print()
    print('=== %s ===' % title)
    hdr = '%-18s %6s %7s %12s %12s %12s %14s %10s %10s' % (
        'strategy|variant', 'n', 'win%', 'avg_pnl%', 'expect%',
        'maxDD%', 'trades/day', 'early%', 'late%')
    print(hdr)
    print('-' * len(hdr))
    for key in sorted(cells):
        c = cells[key]
        early = ('%9.3f%%' % (100.0 * c['early_avg'])) if c['early_avg'] is not None else '%9s' % '-'
        late = ('%9.3f%%' % (100.0 * c['late_avg'])) if c['late_avg'] is not None else '%9s' % '-'
        print('%-18s %6d %6.1f%% %11.4f%% %11.4f%% %11.4f%% %13.2f %s %s%s' % (
            key, c['n'], 100.0 * c['winrate'], 100.0 * c['avg'],
            100.0 * c['expect'], 100.0 * c['maxdd'], c['per_day'],
            early, late,
            '  <-- FLIP' if (c['flip'] and c['n'] >= MIN_EVIDENCE) else ''))
    return True


def analyze(rows):
    exits = [r for r in rows if r.get('event') == 'EXIT']
    cells = collections.defaultdict(lambda: {
        'n': 0, 'wins': 0, 'sum': 0.0, 'curve': [], 'ts': [],
        'reasons': collections.Counter()})
    for r in exits:
        key = '%s|%s' % (r.get('strategy', '?'), r.get('variant', '?'))
        c = cells[key]
        pnl = r.get('pnl_pct')
        ts = r.get('ts')
        if pnl is None:
            continue
        c['n'] += 1
        if pnl > 0:
            c['wins'] += 1
        c['sum'] += pnl
        c['curve'].append(pnl)
        c['ts'].append(ts)
        c['reasons'][r.get('reason', '?')] += 1
    for c in cells.values():
        if c['n'] == 0:
            continue
        c['winrate'] = c['wins'] / c['n']
        c['avg'] = c['sum'] / c['n']
        c['expect'] = c['sum']
        order = sorted(zip(c['ts'], c['curve']))
        run = 0.0
        peak = 0.0
        maxdd = 0.0
        for _, p in order:
            run += p
            if run > peak:
                peak = run
            dd = run - peak
            if dd < maxdd:
                maxdd = dd
        c['maxdd'] = maxdd
        span_days = 1.0
        if len(order) >= 2:
            span_days = max((order[-1][0] - order[0][0]) / 86400000.0, 1.0 / 24.0)
        c['per_day'] = c['n'] / span_days
        half = max(1, int(c['n'] * LATE_FRAC))
        early = sorted(order)[:-half] if half < len(order) else []
        late = sorted(order)[-half:]
        c['early_avg'] = (sum(p for _, p in early) / len(early)) if early else None
        c['late_avg'] = (sum(p for _, p in late) / len(late)) if late else None
        c['flip'] = (c['early_avg'] is not None and c['late_avg'] is not None
                     and c['early_avg'] > 0 and c['late_avg'] < 0)
    return cells


def suggest_weights(cells):
    print()
    print('=== BASE WEIGHT SUGGESTION (advisory, human approves) ===')
    print('rule: equal 1.0 baseline; n >= %d required to move; one %s notch '
          'per %s expectancy/trade; clamp [%s, %s].' %
          (MIN_EVIDENCE, WEIGHT_STEP, EDGE_NOTCH, WEIGHT_MIN, WEIGHT_MAX))
    print('%-10s %6s %11s %10s %10s' % ('strategy', 'n', 'avg_pnl%', 'weight', 'note'))
    print('-' * 47)
    for st in STRATEGIES:
        c = cells.get('%s|BASE' % st)
        if c is None or c['n'] == 0:
            print('%-10s %6s %11s %10s %10s' % (st, '0', '-', '1.00', 'no exits yet'))
            continue
        if c['n'] < MIN_EVIDENCE:
            print('%-10s %6d %10.4f%% %10s %10s' % (
                st, c['n'], 100.0 * c['avg'], '1.00', 'n < %d, hold' % MIN_EVIDENCE))
            continue
        notches = round(c['avg'] / EDGE_NOTCH)
        w = 1.0 + WEIGHT_STEP * notches
        w = max(WEIGHT_MIN, min(WEIGHT_MAX, w))
        note = 'demote candidate' if w < 1.0 else ('promote candidate' if w > 1.0 else 'hold')
        print('%-10s %6d %10.4f%% %9.2f  %s' % (st, c['n'], 100.0 * c['avg'], w, note))
    print()
    print('noise guard: any move requires >= %d settled exits per strategy and '
          'a human approval. weights.json is NOT written by this tool.' %
          MIN_EVIDENCE)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BOOK
    rows, bad = load_book(path)
    if not rows:
        print('error: no rows in %s' % path)
        return 1
    print('book: %s' % path)
    print('rows: %d (ENTRY %d, EXIT %d, other %d), malformed skipped: %d' % (
        len(rows),
        sum(1 for r in rows if r.get('event') == 'ENTRY'),
        sum(1 for r in rows if r.get('event') == 'EXIT'),
        sum(1 for r in rows if r.get('event') not in ('ENTRY', 'EXIT')),
        bad))
    runs = {r.get('run_id') for r in rows if r.get('run_id')}
    print('distinct engine runs seen: %d' % len(runs))
    feed = any(r.get('event') == 'EXIT' and ('mfe' in r or 'mae' in r) for r in rows)
    print('MFE/MAE excursion feed: %s' % ('PRESENT' if feed else 'ABSENT (see SELF-IMPROVEMENT-BRIEF phase 1)'))
    cells = analyze(rows)
    if not cells:
        print('no EXIT rows yet: book is still warming up')
        return 0
    table_line(cells, 'PER-CELL EVIDENCE (all 16 variants)')
    print()
    print('=== REASON MIX PER CELL (exit rule that fired) ===')
    for key in sorted(cells):
        c = cells[key]
        if c['n'] == 0:
            continue
        mix = ', '.join('%s=%d' % (r, k) for r, k in c['reasons'].most_common())
        print('%-18s %s' % (key, mix))
    suggest_weights(cells)
    print()
    print('verdict scale for humans: flip flag means late-window expectancy '
          'turned negative vs early. investigate before touching weights.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
