# CRVUSDT — trading research repo

Private repo for the CRVUSDT deep-dive: data, factor research, strategy
development, and validation.

## THE STRATEGY (validated)

**Both-sides Williams %R(14) on 1h + funding gate** — full spec in
[STRATEGY-SPEC.md](STRATEGY-SPEC.md).

- LONG: WR < -80, exit WR > -50 · SHORT: WR > -20, exit WR < -50
- VETO entries when |8h funding| > 0.02% (90d-window evidence only — see spec §3)
- Walk-forward (11 folds, 400d): **+168.55% out-of-sample**, 729 trades, 67.4% wr
  (effectively the UNGATED strategy — funding data only covers the last 4 folds)
- 1h ONLY — 5m is a fee killer (-57%)

## REPO MAP

- [STRATEGY-SPEC.md](STRATEGY-SPEC.md) — the validated strategy (external-verification ready)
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
