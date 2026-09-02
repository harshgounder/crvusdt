# WAVE A: best crypto trading bots + their strategies, DEEP

Mission: produce the definitive evidence-backed map of WHAT CRYPTO
BOTS EXIST, WHAT STRATEGIES THEY ACTUALLY RUN, AND WHAT IS MEASURED
vs MARKETED. This wave exists to FIX A USAGE DEBT: prior research
(1,913-tool arsenal census) was never analyzed into our trading
system. THIS report must land with an actionable extraction.

## OUTPUT CONTRACT (violation = run rejected)

1. 30,000+ chars, 50+ unique inline citations (URL per claim cluster)
2. MUST end with these three machine-usable sections:
   ## EXTRACTION: STRATEGY FAMILIES
   Table: family | source repo/bot | claimed edge | measured evidence
   (backtest numbers w/ fees? yes/no) | port-to-crvusdt fit (1h CRV:
   yes/no/needs-work) | priority
   ## EXTRACTION: RISK + FEE HANDLING PATTERNS
   How do the surviving bots size, stop, and account fees? Per
   pattern: who uses it, evidence it works.
   ## USAGE MAP FOR crvusdt
   Top 10 concrete actions ranked by expected value to our 1h CRV
   paper/testnet loop. Each: action, source (repo/URL), effort,
   what it changes (engine/connector/sizing/catalog).
3. NO marketing claims passed through: every bot's claimed win-rate
   must be labeled [CLAIMED] or [MEASURED, source].
4. Cover at MINIMUM: freqtrade (strategy repo landscape, the public
   strategy dumps and what survived community audits), hummingbot,
   jesse, nautilus_trader, octobot, 3commas-style SaaS bots (fee
   drag autopsy), TradingView-signal bots, DCA/grid bots (the fee
   math), copy-trading platforms (what winners actually do), and
   any 2025-2026 new entrants with measured results.
5. Explicitly hunt for: strategies with PUBLIC walk-forward or
   OOS evidence (rare, name every one), fee-aware backtests, and
   the failure modes that kill retail bots (overtrading, fee drag,
   no slippage modeling, overfit params).

## SEARCH GUIDANCE

- Use processor 'base' for breadth sweeps, 'pro' for the deep reads
  of top repos/docs.
- GitHub is a primary source: search freqtrade strategies, jesse
  strategies, backtest results, 'walk forward' mentions.
- Prefer primary docs (freqtrade.io, hummingbot docs) over blog spam.
- 2025-2026 recency for anything SaaS/marketing-adjacent.