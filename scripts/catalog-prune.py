#!/usr/bin/env python3
"""catalog-prune.py — prune stage B: from 3,110 kline-computable entries to the
top 1000. Dedupe near-identical names, rank by family coverage, keep the
canonical representative per family cluster.

Output: results/monster-hunt/catalog-top1000.csv
"""
import csv, os, re, sys
from collections import defaultdict

IN = "/home/liebert511/crvusdt/results/monster-hunt/catalog-classified.csv"
OUT = "/home/liebert511/crvusdt/results/monster-hunt"
os.makedirs(OUT, exist_ok=True)

# family clusters: canonical name -> keywords that map to it
FAMILIES = [
    ("sma", ["simple moving average", "sma"]),
    ("ema", ["exponential moving average", "ema"]),
    ("wma", ["weighted moving average", "wma"]),
    ("hull-ma", ["hull moving average", "hma"]),
    ("vwma", ["volume weighted moving average", "vwma"]),
    ("tema", ["triple exponential moving average", "tema"]),
    ("dema", ["double exponential moving average", "dema"]),
    ("macd", ["macd", "moving average convergence"]),
    ("rsi", ["rsi", "relative strength index"]),
    ("stochastic", ["stochastic", "stoch"]),
    ("bollinger", ["bollinger"]),
    ("atr", ["atr", "average true range"]),
    ("adx", ["adx", "average directional"]),
    ("cci", ["cci", "commodity channel"]),
    ("roc", ["roc", "rate of change"]),
    ("momentum", ["momentum"]),
    ("williams", ["williams", "william"]),
    ("obv", ["obv", "on balance volume"]),
    ("mfi", ["mfi", "money flow index"]),
    ("chaikin", ["chaikin"]),
    ("parabolic-sar", ["parabolic", "sar"]),
    ("ichimoku", ["ichimoku"]),
    ("supertrend", ["supertrend"]),
    ("keltner", ["keltner"]),
    ("donchian", ["donchian"]),
    ("pivot", ["pivot"]),
    ("fibonacci", ["fibonacci", "fib"]),
    ("candlestick", ["candlestick", "engulfing", "doji", "hammer", "shooting",
                     "harami", "morning star", "evening star", "three white",
                     "three black", "marubozu", "spinning top", "hanging man",
                     "inverted hammer", "piercing", "dark cloud"]),
    ("gap", ["gap"]),
    ("support-resistance", ["support", "resistance", "trendline", "channel"]),
    ("breakout", ["breakout", "golden cross", "death cross", "cross"]),
    ("zigzag", ["zigzag"]),
    ("heikin-ashi", ["heikin", "renko", "kagi", "point and figure"]),
    ("range", ["range", "body", "wick", "shadow"]),
    ("volatility", ["volatility", "standard deviation", "variance", "skew",
                    "kurtosis", "z-score", "percentile", "quantile"]),
    ("return", ["return", "log return", "simple return", "cumulative"]),
    ("drawdown", ["drawdown", "peak", "trough"]),
    ("swing", ["swing", "fractal", "acceleration", "velocity", "impulse"]),
]

def family_of(name):
    n = name.lower()
    for fam, kws in FAMILIES:
        for k in kws:
            if k in n:
                return fam
    return "other"

def main():
    rows = []
    with open(IN) as fh:
        r = csv.DictReader(fh)
        for row in r:
            if row["class"] == "kline-computable":
                rows.append((int(row["num"]), row["name"]))

    # group by family
    fam_groups = defaultdict(list)
    for num, name in rows:
        fam_groups[family_of(name)].append((num, name))

    # pick top 1000: take up to 30 per family, fill rest with "other"
    picked = []
    per_fam = 30
    for fam in sorted(fam_groups.keys()):
        group = sorted(fam_groups[fam])
        picked.extend(group[:per_fam])

    # if under 1000, fill with remaining "other" entries
    if len(picked) < 1000:
        others = [e for e in rows if family_of(e[1]) == "other"]
        picked.extend(others[:1000 - len(picked)])

    picked = picked[:1000]
    picked.sort(key=lambda x: x[0])

    with open(f"{OUT}/catalog-top1000.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["num", "name", "family"])
        for num, name in picked:
            w.writerow([num, name, family_of(name)])

    # summary
    fam_counts = defaultdict(int)
    for num, name in picked:
        fam_counts[family_of(name)] += 1
    print(f"picked {len(picked)} of {len(rows)} kline-computable")
    print("\nfamily distribution:")
    for fam, cnt in sorted(fam_counts.items(), key=lambda x: -x[1]):
        print(f"  {fam}: {cnt}")
    print(f"\nsaved -> {OUT}/catalog-top1000.csv")

if __name__ == "__main__":
    main()
