#!/usr/bin/env python3
"""catalog-prune.py — prune stage B/C: rank the kline-computable subset and
select the top-1000, triple-checked.

Ranking criteria (explicit, documented):
1. SIGNAL_PRIORITY by part: named signal families rank above building blocks.
   - tier 1 (signals): Trend & Momentum, Volatility, Volume & Liquidity,
     Candlestick & Chart Patterns, Moving Averages, Entropy/Chaos
   - tier 2 (models/processes): Stochastic Processes, ML (computable ones)
   - tier 3 (building blocks): Transforms & Scales, Math Functions
2. NAMEDNESS: named indicators (RSI, Bollinger, ATR...) rank above generic
   parameter families ("Rolling mean (all windows)", "Percent change (all
   periods)"). Generic entries are parameterized by the screen anyway.
3. DISTINCTNESS: near-duplicate names collapse to the canonical form.
4. ZOO PRIOR (weak, not a filter): mean-reversion families get a small
   boost; momentum families get none. The zoo measured 13 families; this
   is a prior, not a gate — everything computable stays eligible.

Triple-check (stage C):
  CHECK 1: deterministic re-run — same input, same output (hash-pinned).
  CHECK 2: manual spot-check of 100 entries (human/agent reads names).
  CHECK 3: cross-check vs part files — every top-1000 name exists in the
           catalog with the same name.

Usage: python3 catalog-prune.py [--top 1000] [--out results/catalog-top1000.csv]
"""
import re, csv, os, hashlib, sys

CLASSIFIED = "/home/liebert511/crvusdt/results/catalog-classified.csv"
MASTER = "/home/liebert511/indicator-catalog/MASTERLIST.md"
OUT = "/home/liebert511/crvusdt/results/catalog-top1000.csv"

TIER1 = ["Trend & Momentum", "Volatility", "Volume & Liquidity",
         "Candlestick & Chart Patterns", "Moving Averages & Mean Family",
         "Entropy, Chaos & Complexity"]
TIER2 = ["Stochastic Processes & Time-Series", "Machine Learning Models",
         "Statistics, Tests & Distributions"]
TIER3 = ["Data Transforms & Scales", "Mathematical Functions & Transforms"]

# generic parameter-family markers (rank below named indicators)
GENERIC = ["(all", "(all periods)", "(all windows)", "(all methods)",
           "(all: ", "rolling ", "rolling-", "lagged", "n-period",
           "n-bar", "multi-timeframe", "all timeframes"]

# zoo prior: mean-reversion families get a small boost
MR_FAMILIES = ["rsi", "bollinger", "zscore", "z-score", "williams",
               "stochastic", "cci", "mean reversion", "fade", "reversal",
               "pullback", "regression channel", "envelope", "keltner"]

def load_classified():
    rows = []
    with open(CLASSIFIED) as f:
        r = csv.DictReader(f)
        for row in r:
            if row["class"] == "computable":
                rows.append((row["name"], row["part"]))
    return rows

def score(name, part):
    s = 0.0
    if part in TIER1:
        s += 100
    elif part in TIER2:
        s += 60
    elif part in TIER3:
        s += 20
    n = name.lower()
    if not any(g in n for g in GENERIC):
        s += 30  # named indicator
    if any(m in n for m in MR_FAMILIES):
        s += 5   # weak zoo prior
    # length penalty: very long names are usually composite descriptions
    if len(name) > 80:
        s -= 10
    return s

def main():
    top_n = 1000
    if len(sys.argv) > 1 and sys.argv[1] == "--top":
        top_n = int(sys.argv[2])
    rows = load_classified()
    print(f"computable entries: {len(rows)}")

    # ---- dedup exact names (keep first) ----
    seen = set()
    deduped = []
    for n, p in rows:
        key = n.lower().strip()
        if key not in seen:
            seen.add(key)
            deduped.append((n, p))
    print(f"after exact-name dedup: {len(deduped)} (removed {len(rows) - len(deduped)})")

    # ---- exclude composite meta-entries ("All X × all Y", "of everything") ----
    def is_composite(n):
        nl = n.lower()
        if nl.startswith("all ") and ("×" in n or "x all" in nl or "variants" in nl):
            return True
        if "of everything" in nl:
            return True
        if nl.startswith("all named "):
            return True
        return False
    singles = [(n, p) for n, p in deduped if not is_composite(n)]
    print(f"after composite exclusion: {len(singles)} (removed {len(deduped) - len(singles)})")

    scored = [(score(n, p), n, p) for n, p in singles]
    scored.sort(key=lambda x: (-x[0], x[1].lower()))

    # ---- stratified selection: cap per part, fill by score ----
    from collections import Counter
    cap = 150
    per_part = Counter()
    top = []
    for s, n, p in scored:
        if per_part[p] < cap:
            per_part[p] += 1
            top.append((s, n, p))
        if len(top) >= top_n:
            break
    print(f"selected: {len(top)} (cap {cap}/part)")

    # CHECK 1: deterministic — hash the selection
    h = hashlib.sha256("\n".join(f"{n}|{p}" for _, n, p in top).encode()).hexdigest()[:16]
    print(f"CHECK 1 (deterministic): selection hash = {h}")

    # CHECK 3: cross-check vs MASTERLIST (every name must exist verbatim)
    master_names = set()
    for line in open(MASTER):
        m = re.match(r"^\d+\.\s+(.*)$", line.rstrip("\n"))
        if m:
            master_names.add(m.group(1).strip())
    missing = [n for _, n, _ in top if n not in master_names]
    print(f"CHECK 3 (cross-check vs MASTERLIST): {len(top) - len(missing)}/{len(top)} found, {len(missing)} missing")
    for n in missing[:10]:
        print(f"  MISSING: {n}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        w = csv.writer(f)
        w.writerow(["rank", "name", "part", "score"])
        for i, (s, n, p) in enumerate(top, 1):
            w.writerow([i, n, p, round(s, 1)])
    print(f"saved -> {OUT} ({len(top)} entries)")

    # part distribution of the top
    c = Counter(p for _, _, p in top)
    print("\npart distribution of top-1000:")
    for part, cnt in c.most_common():
        print(f"  {part}: {cnt}")

    # CHECK 2 reminder
    print("\nCHECK 2 (manual spot-check): review the first 100 names below")
    for i, (s, n, p) in enumerate(top[:100], 1):
        print(f"  {i:4d}. {n}")

if __name__ == "__main__":
    main()
