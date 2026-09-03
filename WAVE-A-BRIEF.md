# WAVE A REFIRE: best crypto trading bots + their strategies, DEEP

Mission: produce the definitive evidence-backed map of WHAT CRYPTO
BOTS EXIST, WHAT STRATEGIES THEY ACTUALLY RUN, AND WHAT IS MEASURED
vs MARKETED. This is the REFIRE of wave A (trun_5eaca51a81754e7fba7e23aeb64fa739
): that run was a PARTIAL FAIL on contract, only 12 unique URLs and
zero coverage of octobot / 3commas-class SaaS / TradingView-signal /
copy-trading. Same contract, hardened. THIS report must land with an
actionable extraction.

## OUTPUT CONTRACT (violation = run rejected, hard gates)

1. 30,000+ chars AND 50+ UNIQUE inline citation URLs. This is a HARD
   gate, not a target. The previous run shipped 12 and was rejected.
   Rule: every claim cluster of 2+ factual statements carries at least
   one inline URL. A report paragraph with no source in or near it
   does not ship. If you cannot find sources for a claim cluster,
   either dig until you can or drop the cluster.
2. CITATION REGISTER (mandatory section, place last):
   ## CITATION REGISTER
   Numbered list of EVERY unique URL cited, one line each:
   N. <URL> : <what it evidences in <=15 words>
   The second-to-last line of the report MUST be:
   SELF-CHECK: <N> unique URLs, <M> of 10 coverage items addressed
   If N < 50 or M < 10, the run FAILED its own contract: keep
   researching instead of writing the closing section.
3. MUST end with these three machine-usable sections:
   ## EXTRACTION: STRATEGY FAMILIES
   Table: family | source repo/bot (URL) | claimed edge | measured
   evidence (backtest numbers w/ fees? yes/no) | port-to-crvusdt fit
   (1h CRV: yes/no/needs-work) | priority
   Every row's source cell MUST be a URL. Rows without URLs do not
   count toward the register.
   ## EXTRACTION: RISK + FEE HANDLING PATTERNS
   How do the surviving bots size, stop, and account fees? Per
   pattern: who uses it (URL), evidence it works.
   ## USAGE MAP FOR crvusdt
   Top 10 concrete actions ranked by expected value to our 1h CRV
   paper/testnet loop. Each: action, source (repo/URL), effort,
   what it changes (engine/connector/sizing/catalog).
4. NO marketing claims passed through: every bot's claimed win-rate
   must be labeled [CLAIMED] or [MEASURED, source].
5. COVERAGE LIST IS HARD (all 10, each named item gets its own
   section or subsection with at least 3 distinct URLs):
   1. freqtrade (strategy repo landscape: the public strategy dumps,
      freqtrade/freqtrade-strategies, what survived community audits)
   2. hummingbot (incl. V2 strategies/controllers architecture)
   3. jesse (docs.jesse.trade, strategy library, backtest results)
   4. nautilus_trader (nautechsystems, backtesting workflow docs)
   5. octobot (Drakkar-Devs/octobot, strategies + public results)
   6. 3commas-class SaaS bots (3commas, cryptohopper, coinrule,
      bots.io-class: fee drag autopsy on their published claims)
   7. TradingView-signal bots (webhook -> execution pipelines,
      pine-script signal bots, what breaks in live)
   8. DCA/grid bots (the fee math: grid step vs fee round-trip,
      when does grid beat hold, measured examples)
   9. copy-trading platforms (bitget/bybit/bingx copy trading,
      OKX signal bots: what winners actually do, leaderboards real?)
   10. 2025-2026 new entrants with measured results (anything new
       with public backtests or audited results)
6. Explicitly hunt for: strategies with PUBLIC walk-forward or OOS
   evidence (rare, name every one, URL each), fee-aware backtests,
   and the failure modes that kill retail bots (overtrading, fee
   drag, no slippage modeling, overfit params).

## SEARCH GUIDANCE

- GitHub is a primary source: search freqtrade strategies, jesse
  strategies, backtest results, 'walk forward' mentions, octobot
  strategies repo, hummingbot scripts repo.
- Prefer primary docs (freqtrade.io, hummingbot.org, docs.jesse.trade,
  nautilus.trade) over blog spam. Blogs OK when they carry numbers.
- 2025-2026 recency for anything SaaS/marketing-adjacent.
- Do not stop researching because length looks sufficient: the URL
  gate is the binding constraint, not length.