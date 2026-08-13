#!/usr/bin/env python3
"""catalog-classify.py — prune stage A: classify the 11,312-entry catalog
into kline-computable / needs-other-data / not-a-signal.

The screen evaluates: signal at open of candle N (from data up to N-1),
outcome = candle N's limits. Data available: OHLCV per timeframe.
So kline-computable = computable from OHLCV series alone.

Classification is keyword + part-prior based, HONESTLY heuristic. The
triple-check (stage C of the prune) re-verifies the top-1000 list.

v2 (2026-08-13): fixed keyword false-positives found in v1 samples:
  - skew/fractal/regression/kalman/hmm/markov/garch/arch/arima/entropy/
    hurst/lyapunov/evt removed from NOT_SIGNAL (all computable from OHLCV)
  - copula/hawkes moved to NEEDS_DATA (multivariate / event data)
  - var  moved to NOT_SIGNAL (risk metric, not a signal)
  - distribution/statistic/effect removed (too broad, killed computable
    entries like Double Distribution, Scan Statistic, Leverage effect)
  - COMPUTABLE_OVERRIDES added for OHLC-computable classics that keyword
    rules would misclassify (Parkinson/GK/RS/YZ vol, ATR, FRAMA, Hurst,
    entropies, Roll spread, BVC)

Usage: python3 catalog-classify.py [--out results/catalog-classified.csv]
"""
import re, csv, os

MASTER = "/home/liebert511/indicator-catalog/MASTERLIST.md"
OUT = "/home/liebert511/crvusdt/results/catalog-classified.csv"

# ---- part-level priors (from the catalog structure) ----
PART_DEFAULT = {
    "Data Transforms & Scales": "computable",
    "Moving Averages & Mean Family": "computable",
    "Trend & Momentum": "computable",
    "Volatility": "computable",
    "Volume & Liquidity": "computable",
    "Candlestick & Chart Patterns": "computable",
    "Statistics, Tests & Distributions": "not-signal",
    "Stochastic Processes & Time-Series": "computable",
    "Mathematical Functions & Transforms": "computable",
    "Machine Learning Models": "not-signal",
    "Risk & Performance Metrics": "not-signal",
    "Options, Greeks & Exotics": "needs-data",
    "Microstructure & On-Chain": "needs-data",
    "Entropy, Chaos & Complexity": "computable",
    "Portfolio & Benchmarks": "not-signal",
    "Laws, Theories & Axioms": "not-signal",
    "The Composite Space": "not-signal",
    "Frontier Methods (2026)": "needs-data",
    "Verified Additions (parallel.ai)": "needs-data",
}

# ---- OHLC-computable classics that keyword rules would misclassify ----
COMPUTABLE_OVERRIDES = [
    "roll implied", "parkinson", "garman-klass", "garman klass",
    "rogers-satchell", "yang-zhang", "average true range", "true range",
    "kaufman", "fractal adaptive", "frama", "hurst", "lyapunov",
    "approximate entropy", "sample entropy", "permutation entropy",
    "bulk volume", "bvc", "efficiency ratio", "directional movement",
    "adx", "a/d line", "accumulation/distribution", "on-balance",
    "chaikin", "money flow", "force index", "ease of movement",
    "volume weighted", "vwap", "typical price", "median price",
    "weighted close", "high-low", "true range", "standard deviation",
    "variance", "skewness", "kurtosis", "z-score", "z score",
    "momentum", "rate of change", "roc", "relative strength",
    "stochastic", "williams", "cci", "commodity channel",
    "bollinger", "envelope", "donchian", "keltner", "supertrend",
    "parabolic", "sar", "ichimoku", "pivot point", "camarilla",
    "fibonacci", "heikin-ashi", "renko", "point and figure",
    "linear regression channel", "raff regression", "regression channel",
    "kalman", "hmm", "markov", "garch", "arch", "arima", "evt",
    "extreme value", "tail index", "hill estimator", "peaks over",
    "block maxima", "copula", "vine copula",
]

# ---- keyword rules (override part default) ----
NEEDS_DATA = [
    # on-chain
    "mvr", "sopr", "nvt", "nupl", "hodl", "realized cap", "coin days", "cdd",
    "exchange flow", "exchange reserve", "stablecoin", "whale", "miner",
    "hash rate", "difficulty", "staking", "validator", "active address",
    "transaction count", "gas", "tvl", "dex volume", "liquidation",
    "mev", "amm", "impermanent loss", "liquidity pool", "rollup",
    "blob", "sequencer", "airdrop", "token unlock", "vesting",
    # options
    "options", "greeks", "implied vol", "iv ", "volatility skew",
    "option skew", "smile", "term structure", "put/call", "vix",
    # perp
    "funding rate", "open interest", "long/short ratio", "taker buy",
    "basis", "perp premium",
    # order book / tape
    "order book", "depth", "order flow", "vpin", "queue", "microprice",
    "bid-ask", "bid ask", "quoted spread", "effective spread", "footprint",
    "volume profile", "market profile", "tpo", "poc", "vah", "val",
    "auction", "iceberg", "spoof", "dark pool", "block trade",
    # fundamental
    "earnings", "dividend", "pe ratio", "market cap", "dominance",
    # macro
    "dxy", "treasury", "yield", "cpi", "pmi", "gdp", "unemployment",
    "election", "opec", "fomc", "fed ", "central bank",
    # alt data
    "sentiment", "news", "social", "twitter", "reddit", "google trend",
    "search volume", "weather", "satellite", "card spend", "web traffic",
    "app download", "job posting", "esg", "carbon", "freight", "shipping",
    # flow
    "etf flow", "fund flow", "margin debt", "short interest",
    "cftc", "cot ", "positioning", "insider", "buyback",
    # multivariate / event
    "correlation matrix", "hawkes",
]
NOT_SIGNAL = [
    "law", "theorem", "axiom", "principle", "paradox", "hypothesis",
    "theory of", "test", "criterion", "sharpe", "sortino", "calmar",
    "max drawdown", "var ", "cvar", "expected shortfall", "omega ratio",
    "alpha ", "beta ", "portfolio", "benchmark", "index return",
    "allocation", "optimization", "utility", "risk parity", "vol targeting",
    "kelly", "monte carlo", "bootstrap", "backtest", "walk-forward",
    "classifier", "neural", "lstm", "transformer", "random forest",
    "gradient boosting", "svm", "k-means", "pca", "factor model",
    "stationarity", "cointegration", "granger", "causality",
    "poisson", "brownian", "random walk", "martingale",
    "chaos", "bifurcation", "attractor",
]

def classify(name, part):
    n = name.lower()
    for kw in COMPUTABLE_OVERRIDES:
        if kw in n:
            return "computable"
    for kw in NEEDS_DATA:
        if kw in n:
            return "needs-data"
    for kw in NOT_SIGNAL:
        if kw in n:
            return "not-signal"
    return PART_DEFAULT.get(part, "needs-data")

def main():
    entries = []
    part = "Unknown"
    for line in open(MASTER):
        line = line.rstrip("\n")
        if line.startswith("## "):
            part = line[3:].strip()
            continue
        m = re.match(r"^\d+\.\s+(.*)$", line)
        if m:
            entries.append((m.group(1).strip(), part))

    rows = []
    for name, part in entries:
        rows.append((name, part, classify(name, part)))

    counts = {}
    for _, _, cls in rows:
        counts[cls] = counts.get(cls, 0) + 1
    print(f"total entries: {len(rows)}")
    for cls in ["computable", "needs-data", "not-signal"]:
        print(f"  {cls}: {counts.get(cls, 0)}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        w = csv.writer(f)
        w.writerow(["name", "part", "class"])
        for name, part, cls in rows:
            w.writerow([name, part, cls])
    print(f"saved -> {OUT}")

    # sample check: 10 computable, 10 needs-data, 10 not-signal
    for cls in ["computable", "needs-data", "not-signal"]:
        print(f"\n--- sample {cls}:")
        for name, part, c in [r for r in rows if r[2] == cls][:10]:
            print(f"  [{part}] {name}")

if __name__ == "__main__":
    main()
