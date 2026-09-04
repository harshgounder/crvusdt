#!/usr/bin/env python3
"""paper-book-exit-audit.py : class D research (EVO-0001).

Breaks the committed paper book's EXIT rows down by (strategy, variant,
exit reason): count, winrate, avg pnl_pct, summed pnl_pct. Read-only, runs
on the committed data/paper/paper-book.jsonl, stdlib only. No network, no
writes. Purpose: decide whether exit shaping (class B) is worth proposing.

Usage: python3 research/paper-book-exit-audit.py [path-to-paper-book.jsonl]
"""

import collections, json, os, sys

DEFAULT_BOOK = os.path.join(os.path.dirname(__file__), "..", "data", "paper",
                            "paper-book.jsonl")

def load(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows

def fmt_pct(x):
    if x is None:
        return "   n/a  "
    return f"{x:8.3f}"

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BOOK
    if not os.path.exists(path):
        print(f"book not found: {path}")
        sys.exit(2)
    rows = load(path)
    exits = [r for r in rows if r.get("event") == "EXIT"]
    print(f"book rows: {len(rows)}  exits: {len(exits)}\n")

    cells = collections.defaultdict(list)
    for r in exits:
        key = (r.get("strategy"), r.get("variant"), r.get("reason"))
        cells[key].append(r.get("pnl_pct"))

    hdr = (f"{'strategy':<10} {'variant':<10} {'reason':<18} "
           f"{'n':>4} {'win%':>7} {'avg%':>8} {'sum%':>9}")
    print(hdr)
    print("-" * len(hdr))
    totals = collections.defaultdict(list)
    for (strat, var, reason), pnls in sorted(cells.items()):
        valid = [p for p in pnls if p is not None]
        n = len(valid)
        if n == 0:
            continue
        wins = sum(1 for p in valid if p > 0)
        avg = sum(valid) / n
        total = sum(valid)
        print(f"{str(strat):<10} {str(var):<10} {str(reason):<18} "
              f"{n:>4} {100.0*wins/n:>6.1f}% {fmt_pct(avg)} {fmt_pct(total)}")
        totals[var].extend(p for p in pnls if p is not None)

    print("\nby variant (all reasons pooled):")
    for var, pnls in sorted(totals.items()):
        n = len(pnls)
        wins = sum(1 for p in pnls if p > 0)
        avg = sum(pnls) / n
        total = sum(pnls)
        print(f"  {str(var):<10} n={n:>4} win={100.0*wins/n:5.1f}% "
              f"avg={avg:+.3f} sum={total:+.2f}")

if __name__ == "__main__":
    main()
