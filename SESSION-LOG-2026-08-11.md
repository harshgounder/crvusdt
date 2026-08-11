# SESSION-LOG-2026-08-11.md — CRVUSDT deep-dive: data, factors, strategy validation

> Purpose: handoff record for the next window. Everything here is committed to
> this repo (see git log). This session: CRVUSDT selected → full data grab →
> factor research → pattern mining → strategy validation → STRATEGY-SPEC v1.0.

## 1. COIN SELECTION (the journey)

- User wanted: stable long-term anchor + short-term swings around it (know the
  mean point to long/short). NOT crazy pump-dump coins.
- Full-universe sweep: 722 trading perps × 90d × 5m (SMA cross + Hurst +
  recovery) — results/full-universe-90d.csv
- TRADIFI stocks (PYPL/GS/TTWO/EBAY) had the PERFECT price profile but $0.1-1.1M
  vol/day = untradeable at $5-20
- 36 compromise candidates (anchor<15%, vol>$10M, VR5<1.0, rec>70%)
- Deep-recheck all 700+ (age/spread/funding/volume-consistency): INJ cleanest
- Benchmarks (ultra8x): CRV 50.5/100 predictability — Williams %R(1h) fade
  101.6% net, 153 trades, 71.2% wr
- SELECTED: CRVUSDT (Curve DAO) — Binance USDⓈ-M perpetual
- COIN-SELECTION.md in cql repo (research/COIN-SELECTION.md)

## 2. DATA GRABBED (all keyless, all free)

- 400d klines: 1m (576K bars), 5m (115K), 15m (38K), 1h (9.6K) — gz CSVs
- Funding history: 500 entries (Feb 25 → Aug 11)
- OI history: 5m/1h/1d buckets (futures/data endpoints — the /fapi/v1 ones 404)
- Taker L/S ratio, global L/S, top-trader L/S (5m + 1d)
- Depth snapshot (1000 levels), aggTrades (1000 recent)
- Top-30 holders (Ethplorer): 69.1% cumulative, #1 = veCRV escrow 35.3% (locked)
- Multi-exchange via CCXT: binance spot+perp + bybit spot+perp FULL 400d
  (124,800 bars each); partials: kucoin/htx/coinex/phemex/whitebit/gate/mexc/okx-perp
- LIVE L2 recorder running (proc_68849a691289): depth 100ms + aggTrades +
  liquidations + OI/taker/funding snapshots → data/live/ (gitignored)
- CRV-DATA-MAP.md: full source reference with coverage audit (~25% owned)

## 3. FACTOR RESEARCH (6 ultra8x runs, all landed)

- crv-origin-story (96.1): Egorov (physics PhD, ex-NuCypher) sole founder;
  StableSwap paper Nov 2019; Curve Jan 2020; CRV Aug 13 2020; 1.303B premine,
  ZERO initial float; early VCs unverified
- crv-holder-analysis (93.7): top-10 = 57.8%, top-100 = 82.4%; #1 = veCRV escrow
  (locked, not sellable); exchanges 21.3% (Binance 8.5% = custody); Galaxy
  Digital only verified institution (3.5M CRV); HHI 1,341/10,000
- crv-influence-tree (87.1): 120+ factors; BTC explains 35% of hourly CRV;
  funding × OI × liquidation = the real signals; stablecoin depegs two-sided;
  macro = regime throttle not entry signal
- crv-cross-holdings (81.7): OIL IS NOT A CRV PREDICTOR (user's theory tested,
  rejected); the real cascade = Egorov's $140M CRV-collateralized liquidation
  (2024, Aave/Fraxlend/Inverse/UwU/LlamaLend); DWF case: bought 12.5M CRV from
  Egorov → Binance deposit → $875K loss (the sell-risk template)
- crv-factor-math (87.9): model RETURNS not levels; ARX → Lasso → spline/GAM →
  Kalman ladder; ML edge fragile; use factor model as GATE not signal
- paywalled-data-via-parallel (95.2): free stack = ~80% of value for $5-40
  positions; Nansen $0.01-0.05/call; Tardis first-day-of-month free; never bypass

## 4. STRATEGY DEVELOPMENT (the measured path)

### Pattern mining (54 patterns, p<0.05 gate)
REAL patterns (5m): anti-market (negfund+up→down 57.1%, p=0.022), overbought
fade (56.2%), 3green→down (55.7%), bigup→down (55.3%), highATR→down (55.7%)
1h: ALL noise. Hour-of-day: noise (n=7-8).

### BUG CAUGHT (own it)
pattern-miner mislabeled step=12 bars as "5m" — they're 1h. TRUE 5m both-sides
= -57% (fee killer). The +75.86% was always 1h. Fixed both scripts, re-ran.

### Gate combos (144 combos, TRUE 1h)
- F1 funding gate: +80.50% (best) vs +75.86% base
- F6 RSI: neutral · F5 ATR: hurts (-12%) · F7 trend: DISASTER (-73%)
- 42h window (F2/F3/F4): noise (too little data — recorder building history)

### Walk-forward validation (400d 1h, 11 folds, train 60d/test 30d/roll 30d)
- AGGREGATE out-of-sample: +165.45% over 330 test days, 730 trades, 67.3% wr
- 9/11 folds positive; worst -27.7%, best +42.5%
- per-trade edge +0.134% (geometric, after 0.05% fees); ~2.2 trades/day
- annualized ~+194% IF edge holds; time to double ~234 days at full notional
- SIZING REALITY: 10% sizing = +16.5%/330d; 25% = +41.4%; t31 survival rule
  (0.5% risk, $0.80/day cap) puts you at 10-25% end

## 5. THE STRATEGY (STRATEGY-SPEC v1.1 — the deliverable)

Both-sides Williams %R(14) on 1h + funding gate:
- LONG: WR < -80, exit WR > -50
- SHORT: WR > -20, exit WR < -50
- VETO: |8h funding| > 0.02% in prior 8h (90d-window evidence only)
- 1x notional, one position, no leverage in backtest, 0.05% fee/side
- File: STRATEGY-SPEC.md (complete, self-contained, for external verification)

## 5a. AUDIT FIXES (2026-08-11, second pass — deep read found 9 issues)

1. FUNDING GATE NEVER FIRED IN WALK-FORWARD: klines-1h-400d.csv.gz had NO
   timestamps; bar_ts() was anchored to a fixed END constant → 0 vetoes across
   all 11 folds. The +165.45% was the UNGATED strategy. FIXED: re-pulled
   klines WITH openTime (fetch-klines-1h-ts.py → klines-1h-400d-ts.csv.gz),
   AND fixed a second bug — run_both_sides indexed the GLOBAL bar_ts with the
   slice-local i, so test windows read timestamps from the wrong bars. Re-ran
   → +168.55% (729 trades, 67.4% wr). Gate fired 11 vetoes in exactly one fold
   (fold 7) and made it slightly WORSE (-8.84% vs -8.45%). The gate's only
   real evidence is the 90d window (+80.50% vs +75.86%, 2 skipped trades).
2. SPEC CAVEAT #5 WAS WRONG: claimed 0.02% "survived walk-forward" — the grid
   picked 0.0001 in ALL folds (tie-break artifact; gate never fired). Corrected.
3. GATE BENEFIT = n=2: +4.64pp from skipping exactly 2 trades (both losers).
   Spec now says "insurance, not edge."
4. pattern-miner.py STILL MISLABELED: step=12 (1h) was "5m", step=144 (12h) was
   "1h". Session log claimed fixed — only both-sides-gate-combos.py was. FIXED:
   labels corrected, hour-of-day now runs on TRUE 1h. NEW FINDING: hour 18 UTC
   down-bias (37.8% up, p=0.020, n=90) — the only real hour edge. The 5 "5m"
   patterns are actually 1h patterns (supports the 1h edge).
5. FILL-PRICE INCONSISTENCY: walk-forward reads OPEN column; 90d sweep reads
   CLOSE. Two headline numbers not directly comparable. Spec now states basis
   per window (open = conservative, close = optimistic).
6. TIMESTAMP ANCHOR SHIFT: fixed by real openTime (issue 1).
7. RECORDER BROKEN: @aggTrade stream delivers NOTHING on fstream (verified vs
   BTCUSDT control — 0 msgs). No trades/ or liqs/ files ever written. FIXED:
   switched to @trade (delivers instantly), restarted → trades flowing
   (357 lines in ~2 min). New proc: proc_02caf0450aba.
8. CRV-DATA-MAP SUMMARY STALE: said multi-exchange "0% — 1 script away" but
   binance+bybit full 400d + 7 partials already landed. Corrected (~30% owned).
9. WR period wanders per fold (7/14/21) — "WR(14)" is the 90d pick, not the
   walk-forward convergence. Spec now frames it as the WR family.

## 5b. OPEN ITEMS / NEXT

1. USER VERIFYING STRATEGY-SPEC EXTERNALLY (in progress — review received,
   saved to EXTERNAL-REVIEW-20260811.md, analysis pending)
2. NEW STRATEGY (user said "we do a different strat" — TBD, user's call)
3. Sizing simulation: 0.5% risk rule applied to actual fold sequence
4. L2 recorder building F2/F3/F4 history (running, ~2.2 trades/day data)
5. Paper-trade on Binance testnet (needs testnet key from user)
6. Multi-exchange: okx spot geo-blocked, krakenfutures no CRV/USD (known)
7. cql repo: SYNTHESIS.md still blocked (census angles 3/16/17 sub-DEEP)

## 6. CORRELATION STUDY (2026-08-11, third pass — committed 42e868f)

User's ask: we only ever tested LINEAR correlation — test powers, quadratics,
polynomials, mod, trig, and everything else, across other coins AND other
entities (metals, macro). Also: don't be adamant on one indicator — try all
combinations.

### Method universe (CORRELATION-METHODS-MASTERLIST.md)
- v1 RUNNING (12): L1 pearson, L2 spearman, L3 kendall, P1 quad, P2 cubic,
  T1 trig (sin/cos fit), G1 lag (lead/lag), R1 rolling, V1 vol-vol, plus
  bonferroni-corrected p-values
- v2 RUNNING (20): A5 dCor, A7 MIC, A8 MI-kNN, A9 Chatterjee xi, B4 poly
  sweep (deg 2-5), B11 piecewise-linear, B12 spline, C2 FFT dominant
  period, C8 coherence, D2 Granger, D3 transfer entropy (BROKEN — 0.000 for
  all pairs, flagged, NOT cited), D6 partial-vs-BTC, E2 HMM regime corr,
  E4 tail dependence, E5 copula fit, E6 quantile bands, E8 up/down
  asymmetry, G5 KS conditional, H1 MLP, H2 kernel ridge, I1 cointegration
  (ADF), I2 OU half-life of spread
- v3 PENDING (15): wavelets, CCM, symbolic regression, regime-split,
  lead-lag networks, etc. — see masterlist

### Data pulled (data/correlation/, all keyless)
- Yahoo: gold/silver/platinum/palladium futures, dollar index, US10Y, VIX,
  SPY, QQQ, crude (277 daily rows each, 2025-07 → 2026-08)
- Binance: PAXG (crypto gold, 503 1h), BTC (1000 1h)
- Coins: 719-symbol 90d 5m sweep (526 with enough data)

### Findings (CORRELATION-FINDINGS.md)
1. LINEAR: CRV is a mid-tier alt — SOL r=0.636, DOT 0.613, ZEN 0.606 (5m);
   top-20 1h r=0.53-0.66. All p_bonf=0.000.
2. NONLINEAR-ONLY (the user's point, PROVEN): 39 coins have significant
   QUADRATIC dependence with linear r≈0 — ASTR (quad ΔR²=0.00396, p_bonf=0,
   L1=+0.023), WOO, ETH, BTC, NEO, LTC, IOTA, XTZ, ONT, ETC, VET, LINK,
   ZRX, XVS, QTUM. Linear correlation MISSES these entirely.
3. TAIL COUPLING: corr in extreme tails (0.75-0.78) >> center (0.2-0.3) —
   co-movement concentrates in crashes/pumps.
4. ASYMMETRY: downside corr > upside corr for ALL 20 pairs (e.g. SOL
   down=0.576 up=0.494) — CRV falls WITH the market more than it rises.
5. NO COINTEGRATION anywhere (all ADF > -1.7, coint p > 0.05) — no
   pairs-trading spread with CRV. EXCEPTION: VIX coint p=0.002 (suggestive,
   needs 400d re-test).
6. MACRO: all weak linear (|r|<0.33). VIX r=+0.173, SPY r=+0.004, gold
   r=-0.135, silver r=-0.200, crude r=+0.266. Gold quad p=0.063 borderline.
   PAXG (crypto gold) r=-0.075 — no gold hedge signal.
7. LAG: CRVUSDC lag=-3 r=0.974 (same asset, different quote — sanity
   check), LINK +1 bar r=0.660, DOGE +1 r=0.636 — CRV does NOT lead the
   market; it follows.
8. OU half-life of spreads: 95-593h — no fast mean-reverting pair.
9. Copulas: gumbel 19/20 (upper-tail dependence), frank 1/20.

### Bugs caught & fixed during the study (own it)
- 400d-vs-90d WINDOW MISMATCH: 1h phase compared CRV 400d (2025-07→) against
  coins 90d (2026-05→) — corr read 0.01. Fixed → 0.66. The 5m phase was
  always same-window.
- YAHOO SECONDS-vs-MS: macro timestamps in seconds, CRV in ms — searchsorted
  mapped everything to index 0 → NaN. Fixed with ×1000 normalization.
- QUANTILE BANDS: [q,q] bands empty for q=0.5/0.95 → NaN. Fixed to
  central-90/central-50/tails.
- COPULA BOUNDS: gumbel theta diverged to -1129. Fixed with bounds.
- OU HALF-LIFE: was CRV's own (constant 95.7) — now the pair SPREAD.
- TRANSFER ENTROPY: broken (0.000 for all) — flagged, NOT cited.

## 7. REPOS & STATE

- crvusdt (NEW, private): github.com/harshgounder/crvusdt — data, scripts,
  results, STRATEGY-SPEC.md, CRV-DATA-MAP.md, research/ (6 reports),
  correlation/ (batteries + findings + masterlist)
- crypto-quant-lab (private): sweep data, COIN-SELECTION.md, SESSION-LOGs
- parallel-ai-stack: run ledger, test-results, watcher (startup-snapshot bug:
  fetch-hermes-batch.py auto-discovers now)
- Keys: 25 TASK_ALIVE (72-86 range), launcher KEY_LINES = 72-86
- Recorder: proc_02caf0450aba running (L2/trades/liqs/OI/funding → data/live/)
  — old handle proc_68849a691289 is DEAD (restarted after @trade fix)

## 8. STRATEGY ZOO + FULL OOS MAP (afternoon session)

### The ask
User: "a strat only works in a specific scenario — run every strat on every
small timeframe and find what works where, THEN use that for 10%/day."

### What was built
- scripts/strategy-zoo.py — 13 strategy families × 24 param sets × 4
  timeframes (1m/5m/15m/1h) × 21 coins (CRV + top-20 correlated) = 1280 cells.
  90d window, 0.05% taker fee/side, +10% TP cap, -100% liq floor.
- scripts/fetch-klines-any.py — generic Binance klines puller WITH openTime.
- scripts/fetch-top20-ohlc.py — top-20 coins full OHLC (90d 5m).
- scripts/fetch-crv-sub1h-90d.py — clean CRV sub-1h (the 400d sub-1h files
  were GARBAGE: median close 36,313 for a 0.27 coin — corrupted at fetch
  time; ANY prior sub-1h analysis on the 400d files is INVALID).

### Zoo results (STRATEGY-ZOO-FINDINGS.md)
- 9/1280 cells positive (0.7%): 1m 0/20, 15m 0/420, 5m 3/420 (TRB×2,
  1INCH), 1h 6/420 (CRV×4, RSR×2). Mean-reversion ONLY (9/9); momentum
  0/320; polynomial 0/128; stochastic/donchian 0.
- Best in-sample: RSR 1h WR21 +0.243%/trade, CRV candle3 +0.144%, TRB 5m
  bollinger +0.073%.

### OOS walk-forward (ZOO-WALK-FORWARD-FINDINGS.md, all 9 cells tested)
- FROZEN params (zoo params = hypothesis; no per-fold refit).
- SURVIVORS (folds 1-8, data the zoo never saw):
  CRV 1h candle3 +116.25% (438t) | CRV 1h rsi_fade +78.43% (382t) |
  CRV 1h zscore +84.33% (93t) | CRV 1h WR14 +5.26% (381t)
- DEAD (negative on true OOS): RSR WR21 -16.81%, RSR candle3 -38.85%,
  TRB bollinger -7.14%, TRB zscore -34.42%, 1INCH bollinger -16.47%.
- CONCLUSION: CRV 1h is the ONLY validated venue — 4/4 cells survive;
  every non-CRV cell died. The edge is CRV-1h-specific.

### PnL dashboard (PNL-DASHBOARD.md)
- scripts/pnl-dashboard.py: both validated strategies sliced into
  daily/weekly/monthly/total PnL from timestamped trade logs.
- WR14+gate: +168.55% total (330d OOS), +198.2% annualized, 729t, 66.9% wr,
  daily mean +0.402%, weekly +2.658%, monthly +10.63%, max DD -47.1%.
- candle3: +245.58% total, +294.1% annualized, 631t, 70.2% wr, daily mean
  +0.508%, weekly +3.049%, monthly +12.24%, max DD -47.1%.
- NO fixed SL/TP in either — signal exits only; payoff ratio 0.56-0.61
  (avg loss > avg win; edge comes from winrate).
- BUG CAUGHT: running-sum SMA vs pandas rolling → float error at
  price==SMA boundary bar → ONE phantom trade (+252.24% vs +245.58%).
  Fixed with pandas rolling — aggregates now match validated exactly.

### The 10%/day verdict (unchanged)
Daily mean +0.4-0.5% at full notional; even stacking all 4 CRV 1h
strategies ≈ +0.5-0.6%/day. 10%/day = ~20-25x the edge. Not reachable.
