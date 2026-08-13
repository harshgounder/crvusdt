#!/usr/bin/env python3
"""catalog-classify.py — prune stage A: parse the 11,312-entry indicator catalog,
classify each entry as kline-computable / needs-other-data / not-a-signal.

Output: results/monster-hunt/catalog-classified.csv + a summary.
"""
import csv, os, re, sys

CATALOG = "/home/liebert511/indicator-catalog/MASTERLIST.md"
OUT = "/home/liebert511/crvusdt/results/monster-hunt"
os.makedirs(OUT, exist_ok=True)

# keywords that REQUIRE non-OHLCV data
NEEDS_OTHER = [
    "on-chain", "onchain", "whale", "holder", "exchange flow", "funding rate",
    "open interest", "liquidation", "order book", "orderbook", "depth",
    "bid-ask", "spread", "tape", "tick data", "trade data", "volume profile",
    "VWAP", "market cap", "supply", "circulating", "total value locked",
    "TVL", "gas", "fees collected", "revenue", "P/E", "dividend", "earnings",
    "news", "sentiment", "social", "twitter", "reddit", "google trends",
    "fear and greed", "options", "implied vol", "greeks", "put/call",
    "term structure", "yield", "basis", "correlation matrix", "covariance",
    "factor model", "regression", "machine learning", "neural", "LSTM",
    "transformer", "reinforcement", "deep learning", "clustering", "PCA",
    "autoencoder", "GAN", "random forest", "gradient boosting", "XGBoost",
    "kalman", "HMM", "hidden markov", "monte carlo", "bootstrap", "copula",
    "EVT", "extreme value", "garch", "arch", "arima", "var model", "cointegration",
    "granger", "wavelet", "fourier", "spectral", "entropy", "shannon",
    "kolmogorov", "hurst", "fractal", "lyapunov", "bifurcation", "chaos",
    "topological", "persistent homology", "morse", "braid", "knot",
    "portfolio", "sharpe", "sortino", "calmar", "max drawdown", "var",
    "cvar", "expected shortfall", "black-litterman", "mean-variance",
    "efficient frontier", "optimization", "backtest", "walk-forward",
    "monte carlo", "simulation", "stress test", "scenario",
]

# keywords that are NOT signals (benchmarks, laws, theories, composites)
NOT_SIGNAL = [
    "law", "theorem", "axiom", "principle", "paradox", "conjecture",
    "benchmark", "index", "metric family", "taxonomy", "classification",
    "framework", "methodology", "survey", "review", "overview", "glossary",
    "definition", "notation", "convention", "reference", "appendix",
]

# kline-computable families (strong priors)
KLINE_FAMILIES = [
    "moving average", "sma", "ema", "wma", "hma", "vwma", "tema", "dema",
    "macd", "rsi", "stochastic", "bollinger", "atr", "adx", "cci", "roc",
    "momentum", "williams", "obv", "mfi", "chaikin", "parabolic", "sar",
    "ichimoku", "supertrend", "keltner", "donchian", "pivot", "fibonacci",
    "retracement", "candlestick", "engulfing", "doji", "hammer", "shooting",
    "harami", "morning star", "evening star", "three white", "three black",
    "gap", "support", "resistance", "trendline", "channel", "breakout",
    "divergence", "cross", "golden cross", "death cross", "zigzag",
    "heikin", "renko", "point and figure", "kagi", "range", "body",
    "wick", "shadow", "open", "close", "high", "low", "volume", "volatility",
    "standard deviation", "variance", "skew", "kurtosis", "z-score",
    "percentile", "quantile", "median", "mean", "average", "rolling",
    "window", "lag", "difference", "rate of change", "log return",
    "simple return", "cumulative", "drawdown", "peak", "trough",
    "swing", "fractal", "acceleration", "velocity", "impulse",
]

def classify(name):
    n = name.lower()
    # not a signal?
    for k in NOT_SIGNAL:
        if k in n:
            return "not-a-signal"
    # needs other data?
    for k in NEEDS_OTHER:
        if k in n:
            return "needs-other-data"
    # kline-computable?
    for k in KLINE_FAMILIES:
        if k in n:
            return "kline-computable"
    # default: needs-other-data (conservative)
    return "needs-other-data"

def main():
    entries = []
    with open(CATALOG) as fh:
        for line in fh:
            line = line.strip()
            # entries look like: "123. Name — description" or "123. Name"
            m = re.match(r"^(\d+)\.\s+(.+)$", line)
            if m:
                num = int(m.group(1))
                name = m.group(2).strip()
                entries.append((num, name))
    print(f"parsed {len(entries)} entries from catalog")

    rows = []
    counts = {"kline-computable": 0, "needs-other-data": 0, "not-a-signal": 0}
    for num, name in entries:
        cat = classify(name)
        counts[cat] += 1
        rows.append((num, name, cat))

    with open(f"{OUT}/catalog-classified.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["num", "name", "class"])
        w.writerows(rows)

    print(f"\nclassification summary:")
    for k, v in counts.items():
        print(f"  {k}: {v} ({v/len(entries):.1%})")
    print(f"\nsaved -> {OUT}/catalog-classified.csv")

if __name__ == "__main__":
    main()
