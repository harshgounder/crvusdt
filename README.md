# CRVUSDT — trading research repo

Private repo for the CRVUSDT deep-dive: data, factor research, strategy
development, and validation.

## THE STRATEGIES (validated, both CRVUSDT 1h)

1. **Both-sides Williams %R(14) on 1h + funding gate** — full spec in
   [STRATEGY-SPEC.md](STRATEGY-SPEC.md).
   - LONG: WR < -80, exit WR > -50 · SHORT: WR > -20, exit WR < -50
   - VETO entries when |8h funding| > 0.02% (90d-window evidence only — see spec §3)
   - Walk-forward (11 folds, 400d): **+168.55% out-of-sample**, 729 trades, 66.9% wr
   - 1h ONLY — 5m is a fee killer (-57%)

2. **candle3 (3green→short / 3red→long, SMA20 exit)** — from the strategy
   zoo, OOS-validated. **+245.58% out-of-sample**, 631 trades, 70.2% wr.
   Simpler than WR14: no gate, no params.

3. **Zoo map (2026-08-11)**: 13 families × 4 timeframes × 21 coins = 1280
   cells. 9 positive in-sample, all mean-reversion. OOS: ALL 4 CRV 1h cells
   survive (candle3 +116%, rsi_fade +78%, zscore +84%, WR14 +5% on true OOS
   folds); ALL non-CRV cells die. **CRV 1h is the only validated venue.**

## REPO MAP

- [STRATEGY-SPEC.md](STRATEGY-SPEC.md) — the validated strategy (external-verification ready)
- [STRATEGY-ZOO-FINDINGS.md](STRATEGY-ZOO-FINDINGS.md) — the 1280-cell what-works-where map
- [ZOO-WALK-FORWARD-FINDINGS.md](ZOO-WALK-FORWARD-FINDINGS.md) — all 9 cells OOS-tested (4 survive)
- [PNL-DASHBOARD.md](PNL-DASHBOARD.md) — exhaustive daily/weekly/monthly/total PnL
- [GOAL-10PCT-DAY.md](GOAL-10PCT-DAY.md) — 10%/day feasibility verdict
- [CORRELATION-FINDINGS.md](CORRELATION-FINDINGS.md) — CRV vs 526 coins + 12 macro — full battery
- [CORRELATION-METHODS-MASTERLIST.md](CORRELATION-METHODS-MASTERLIST.md) — all dependence tests
- [EXTERNAL-REVIEW-20260811.md](EXTERNAL-REVIEW-20260811.md) — spec review (analysis pending)
- [CRV-DATA-MAP.md](CRV-DATA-MAP.md) — data coverage audit
- [SESSION-LOG-2026-08-11.md](SESSION-LOG-2026-08-11.md) — full session record
- [CONTINUATION-20260811.md](CONTINUATION-20260811.md) — next-window handoff
- [INDEX.md](INDEX.md) — everything, where it lives
- [data/](data/) — klines, funding, OI, holders, multi-exchange, live recorder, correlation/
- [scripts/](scripts/) — validation, gate sweeps, pattern mining, recorder, pullers, correlation/
- [results/](results/) — all CSVs (walk-forward, gate combos, patterns, correlation/)
- [research/](research/) — 6 factor-tree reports

## STATUS

- Coin: CRVUSDT (Curve DAO) — selected 2026-08-11
- Strategy: validated out-of-sample, spec awaiting external verification (review received)
- Correlation study: v1+v2 batteries DONE (526 coins + 12 macro) — v3 pending
- Recorder: LIVE (L2/trades/liqs/OI/funding → data/live/, gitignored)
- Next: user's new strategy (TBD) → sizing sim → testnet paper trade
