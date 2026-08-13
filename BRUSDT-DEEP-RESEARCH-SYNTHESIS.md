# BRUSDT-DEEP-RESEARCH-SYNTHESIS.md — the complete picture (2026-08-13)

> 5 parallel pro research runs + live Binance data + Monte Carlo + grid search.
> Reports: br-fundamentals, br-pattern-stats, br-onchain, br-microstructure,
> br-entry-exit (all in ~/parallel-ai-stack/test-results/).

## WHAT BR ACTUALLY IS
- Bedrock (bedrock.technology): multi-asset liquid restaking protocol (ETH/BTC/DePIN),
  BR = governance/utility token, veBR for governance. NOT a meme coin.
- Supply: CMC 261.25M circulating / 1B max; another tracker 301.7M — 40M discrepancy,
  float model NOT buildable from trackers.
- Founders/team/wallets: NOT verified in any report. Contract address NOT captured.
- Red flag: ~$2M uniBTC exploit Sept 2024 (excessive minting via price-calc vuln).
- BRUSDT perp launched March 21 (year unresolved), 25x max lev, 4h funding at launch.
- Spot ATH 0.26316 (March 21, 2026) — current pump peak 0.2446 is BELOW the ATH.

## THE PATTERN (measured from Binance 1d klines)
| date | pump | next-day | dump depth | days to trough |
|------|------|----------|------------|----------------|
| 06-16 | +70.7% | -24.0% | -34.0% | 2 |
| 06-23 | +18.0% | -13.0% | -21.0% | 1 |
| 07-02 | +12.7% | -9.5% | -14.0% | 1 |
| 07-18 | +12.8% | -8.8% | -14.0% | 1 |
| 08-01 | +10.1% | -12.0% | -18.0% | 1 |
| 08-12 | +77.6% | ? | ? | ? |
- 6/6 pumps dumped. Mean depth -20.2%, median -18.0%. Intervals 7-16 days.
- Academic evidence: pumps peak within minutes, quick reversals. No published
  percentile curve for this exact cohort (report refuses to invent one).

## CURRENT STATE (14:45 IST)
- Price 0.2307, -5.7% off peak 0.2446, +81.7% vs pre-pump base 0.127
- Funding: spiked 0.119% at pump → collapsed to 0.005% (squeeze fuel GONE)
- L/S accounts: 33% long / 67% short (crowd short)
- Top traders: 30% long / 70% short (accounts) BUT 1.35 long/short (positions) = whales net long
- Book: bids 238K vs asks 259K BR (0.919) — asks heavier
- Last 500 agg trades: 0.931 buy/sell qty — sellers slightly dominant
- 5m vol: 0.98% per bar (measured, last 24 bars)
- PERCENT_PRICE filter: +/-15% max deviation

## THE ENTRY/EXIT ANSWER (from br-entry-exit + my Monte Carlo)
**Do NOT short at 0.2287-0.2307.** All naive entries are negative EV:
- Monte Carlo grid (6 entries x 5 stops x 5 targets = 150 geometries): BEST -0.09%,
  WORST -4.24%. Zero positive-EV geometries exist at current price.

**Plan A (best geometry): resistance rejection at 0.2400-0.2446**
- Entry ~0.2420 (only after rejection), stop 0.2520, first target 0.1860
- R/R 5.30:1, break-even win rate 15.9%
- Cancel: sustained reclaim above 0.2446

**Plan B (default fallback): break below 0.208 + failed reclaim**
- Entry ~0.2100, stop 0.2220, first target 0.1860
- R/R 1.90:1, break-even 34.5%
- Cancel: reclaim of 0.2220

**Retracement map (staged exits):**
- 0.1858 = 50% pump-range retracement (first TP)
- 0.1564 = 75% (continuation)
- 0.1270 = full retracement (runner only with continued weakness)

## $15 ACCOUNT GEOMETRY (the honest numbers)
- 5x = $75 notional = 325 BR. Round-trip fees $0.14-0.15 = ~1% of account.
- Report's sizing rule: risk $0.075-0.15 per trade, notional = risk/(stop+fees).
  At 5% stop: $2.88 notional (NOT $75). All-in $75 is the dangerous geometry.
- 10% move at 5x = +49% of account. 8% stop = -40% of account.

## THE VERDICT
1. The pattern is real (6/6 dumps) but the ENTRY is everything. Current price is
   mid-consolidation with whales long and 0.98%/bar vol — every geometry is -EV.
2. The trade is: WAIT for a trigger. Either rejection at 0.24-0.2446 (5.3:1) or
   break+retest of 0.208 (1.9:1). No trigger = no trade.
3. Size from risk, not from account: $0.15 risk → tiny notional. The $75 all-in
   version is gambling, not trading.
4. Squeeze risk is real: retail 67% short + whales 1.35 long = the exact setup
   that squeezes. The 0.2446 high is the squeeze line.
5. No verified catalyst for the pump. No manipulation proof. High-risk,
   manipulation-unresolved classification.

## FILES
- scripts/br-model.py — Monte Carlo (6 pumps, $15/5x)
- scripts/br-optimize.py — 150-geometry grid search
- scripts/br-sizing.py — leverage ladder with real specs
- ~/parallel-ai-stack/test-results/br-*.content.md — 5 research reports
