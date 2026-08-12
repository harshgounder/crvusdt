# COMPUTE-AUDIT-FINDINGS.md — is the work accurate? does Kaggle GPU help?

> Status: COMPLETE (2026-08-12). User's question (idea #16): "if u want we
> could run these on my kaggle gpu time and all?? like idk if all that u
> did here was taht accurate and with the time and resource limitation
> might have fallen off?"

## THE HONEST ANSWER

**GPU would not change a single number in this work.** Here's why:

1. **The datasets are tiny.** The largest is 129,601 1m bars (90d CRV).
   The quantum-level data is 66-68k events after aggregation. These are
   megabytes, not gigabytes. A GPU's advantage is parallel throughput on
   huge matrices — numpy on 66k rows is instant on CPU.

2. **The algorithms are sequential.** Hawkes intensity is a recursive
   sum: lambda(t_i) depends on ALL previous events. That recursion does
   not parallelize on GPU. The EM fit, the SGD trajectory, the likelihood
   surface — all sequential loops. GPU would sit idle.

3. **The scripts already run in seconds-to-minutes.** The slowest
   (incremental-hawkes.py) runs in ~2-3 minutes on CPU. There is no
   resource limitation to remove.

## THE REAL ACCURACY LIMITS (what actually fell off)

The user's instinct is RIGHT that things fell off — but the cause is
DATA and BUGS, not compute:

### 1. ONE DAY of trade data (the biggest limit)
All quantum-level numbers (CV=78, power-law alpha 1.21, branching 0.004)
are estimates from **22-23 hours** of live recorder data. That's ONE day
of CRV trading. One day is not a distribution — it's a sample. The
electron-cloud and Hawkes numbers will shift as the recorder accumulates.
This is a WAITING problem, not a compute problem.

### 2. The old hawkes-fit.py had TWO bugs (now fixed and verified)
- **The order-splitting artifact**: the @trade stream emits every FILL;
  one market order = many fills at the same ms. The old fit was fitting
  the splitting, not the market. 79.2% of fills were same-ms splits.
- **Bounds too tight**: beta was bounded at 100; the true optimum is
  ~170-435. The old "50/100 at bounds" was the artifact + the bound.

**VERIFIED FIX**: patched hawkes-fit.py with same-ms aggregation + wider
bounds. The MLE now lands at alpha=46.8, beta=169.7, branching 0.276 —
no longer pinned at bounds, consistent with the EM (branching 0.004-0.24)
and the surface ridge (0.2-0.5). The three methods now AGREE on the
branching ratio being small and subcritical.

### 3. The 90d kline data is clean (verified earlier)
The 400d sub-1h files were garbage (corrupted at fetch); the 90d re-pulls
are clean (129,601 bars, zero gaps). The 1h-400d-ts is clean. The
strategy numbers (candle3 +245.58%, WR14 +168.55%) stand on clean data.

## WHAT KAGGLE GPU IS ACTUALLY FOR (the honest list)

Kaggle GPU time IS the right tool for:
- **Deep learning on order flow** — LSTM/transformer on trade sequences
  (needs WEEKS of recorder data first — the 22h we have is too thin)
- **MCMC Bayesian Hawkes** — posterior sampling over (mu, alpha, beta)
  with the full likelihood; GPU-accelerated sampling exists
- **The 526-coin correlation battery v2** — the full nonlinear battery
  (dCor/MIC/MLP/kernel) on all coins, ~4h of CPU work
- **Any future large-scale grid search** over the strategy zoo

NOT for: numpy jobs on 66k rows, sequential Hawkes recursion, or the
current scripts. Those are CPU-bound by algorithm, not size.

## THE VERDICT

- The work is accurate within its data limits. The numbers that matter
  (identities, OOS validation, strategy PnL) are on clean data and
  verified.
- The quantum-level numbers are ONE-DAY estimates — they'll firm up as
  the recorder accumulates. That's the real "accuracy" gap, and no GPU
  closes it.
- The old hawkes-fit.py numbers were artifact + bound-limited; the
  patched version now agrees with the EM and the surface.
- Kaggle GPU: hold it for the deep-learning-on-order-flow phase, which
  needs weeks of data first. The recorder is running — that's the
  bottleneck, not compute.

## FILES

- scripts/hawkes-fit.py — patched (same-ms aggregation + wider bounds)
- scripts/incremental-hawkes.py — the little-at-a-time fit (idea #15)
- data/live/trades/*.jsonl — the growing quantum dataset
