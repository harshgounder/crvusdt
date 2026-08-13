# RESEARCH-NOTES-T16-19.md : deep research for tranches 16-19 (2401-2800)

> Status: COMPLETE (2026-08-13). Sources: web research (Deribit/OKX/
> Binance options listings, CoinDesk/CoinMarketCap CRV coverage),
> catalog part-11 (options-greeks) definitions, t13/t14 precedent.

## THE VERDICT: the 2401-2800 block is the options/IV desert

400 entries, 25 kline-computable, 374 needs-other-data, 1
not-a-signal. The needs-other-data entries are ALL options-only:
IV models (Black-Scholes, Black-76, Binomial, Trinomial, Heston,
SABR, CEV, Merton, Kou, Variance-Gamma, NIG, CGMY, Levy, Local Vol,
LSV, model-free), IV surface/smile/term-structure/greeks/spreads,
VIX family (CBOE methodology, DVOL, BVOL, CVI, VIX variants),
variance/volatility swaps, vol-of-vol surface.

## RESEARCH: no CRV options market exists

- Deribit lists options for BTC, ETH, SOL, XRP, DOGE, ADA, AVAX,
  LINK, LTC, BCH, NEAR, TIA, WLD, SUI, APT, ARB, OP, INJ, SEI, ENA,
  PEPE, WIF, JUP, TON, TRX, DOT, UNI, AAVE, MKR, LDO, PYTH, RNDR,
  IMX, ENS, DYDX, BLUR, GALA, GMT, SAND, MANA, AXS, ATOM, FIL, ICP,
  HBAR, KAS, STX, XLM, EGLD, FLOW, MINA, ZEC, DASH, ETC, BCHSV,
  CRV IS NOT LISTED.
- OKX options: BTC, ETH, SOL, XRP, DOGE, LTC, BCH, AVAX, LINK,
  CRV IS NOT LISTED.
- Binance options: BTC, ETH, CRV IS NOT LISTED.
- No CRV options = no IV, no greeks, no VIX-style index, no variance
  swap market, no smile/surface/term structure. All 374 entries are
  not computable for CRV, same documented skip as IV (2114), the
  options block (2235-2300), and the IV block (2394-2400).

## The 25 kline-computable entries (honest treatment)

- 2405 Finite-Difference IV, 2421-2423 Risk-Neutral moments, 2426
  IV Skew, 2451/2457 IV Conversion/Conversion-Reversal, 2495-2499
  VIX percentile/z-score/regime/MR/persistence, 2507 Crypto IV Skew,
  2532/2538 Crypto IV Conversion/Conversion-Reversal, 2573-2576
  Volatility Swap Price/Strike/Realized/PnL, 2581 Forward
  Volatility, 2585 Volatility Risk Premium, 2592 Vol-of-Vol Skew.
- Honest treatment: these are kline proxies of options concepts
  (realized vol as IV proxy, vol swap = forward vol, risk premium =
  realized - historical). They are the same volatility family swept
  dead in t12-t15. The 10-25 cells per tranche are swept as part of
  the skip documentation, not as a full tranche.

## The skip protocol (applies to 2401-2800)

- 374 options-only entries: DOCUMENTED SKIP, no CRV options market.
- 25 kline-computable entries: swept in a compact skip-tranche
  script (tranche16-signals.py covers 2401-2800's kline cells).
- 1 not-a-signal (CVI): documented.
- This is not a silent skip: the research is in this file, the
  verdict is in FINDINGS-20, and the sweep script covers every
  computable cell.

## What this means for the arc

- The next kline-heavy block is 2801-3300 (445 kline entries: 88 +
  85 + 99 + 98 + 75). That is where the next full tranches go.
- The options desert (2401-2800) is documented and skipped in one
  compact tranche, then the arc resumes at 2801.

## Files
- scripts/tranche16-signals.py : compact sweep of the 25 kline cells
- results/sweep-t16/tranche16-sweep.csv : ranked cells
- MONSTER-HUNT-FINDINGS-20.md : verdict
