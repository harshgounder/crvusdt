# MONSTER-REGISTRY.md : The monster registry (Phase 6)

> Status: INITIALIZED (2026-08-13). Registry of validated strategies
> ("monsters"): strategies with positive 11-fold walk-forward OOS
> evidence under the corrected trade-weighted gate. Each entry has
> frozen params, the evidence table, and a re-test cadence.
>
> Registry rules (locked):
> - Entry requires: 11-fold walk-forward, folds 1-8 (true OOS) tw_net
>   > 0 AND >= 20 trades (SURVIVES), under the zoo's own engine.
> - Params are FROZEN at entry. No per-fold refit, no tuning after.
> - Monthly re-test: re-run the gate on the rolling 400d window,
>   watch for fold-1-8 decay. Two consecutive monthly failures =
>   demotion to "watchlist".
> - New entries only from the hunt pipeline (screen -> sweep ->
>   funnel -> gate), never from in-sample ranking alone.

## ENTRIES

### M-01 : candle3 (CRV 1h)
- Signal: 3 consecutive red closes -> long, 3 consecutive green
  closes -> short (zoo candle3_masks, close-vs-close).
- Exit: SMA20 cross (zoo candle3_masks).
- Params: none (fixed definition).
- Evidence (11-fold, zoo engine, trade-weighted):
  tw_net +8.9%, 631 trades, wr 70.8%, folds 1-8 +6.3% / 304 SURVIVES.
- Regime variants: &trend +8.5%, &hi_vol +9.0%, &lo_vol +9.1% (all
  SURVIVES).
- Re-test: monthly via zoo-edge-gate.py.

### M-02 : rsi_fade (CRV 1h)
- Signal: RSI(7) < 25 -> long (oversold bounce), RSI(7) > 75 ->
  short (overbought fade).
- Exit: RSI(7) cross 50 (zoo rsi_masks).
- Params: period 7, lo 25, hi 75 (frozen).
- Evidence: tw_net +10.9%, 541 trades, wr 68.0%, folds 1-8 +10.6% /
  382 SURVIVES.
- Regime variants: &trend +10.4%, &hi_vol +8.2%, &lo_vol +4.6% (all
  SURVIVES).
- Re-test: monthly.

### M-03 : zscore (CRV 1h)
- Signal: z(50) < -2 -> long, z(50) > 2 -> short (mean reversion).
- Exit: z cross 0 (zoo zscore_masks).
- Params: period 50, threshold 2.0 (frozen).
- Evidence: tw_net +10.5%, 132 trades, wr 66.7%, folds 1-8 +11.4% /
  93 SURVIVES.
- Regime variants: &trend +11.0%, &hi_vol +9.3%, &lo_vol +4.7% (all
  SURVIVES).
- Re-test: monthly.

### M-04 : wr14 (CRV 1h)
- Signal: Williams %R(14) < -80 -> long, > -20 -> short.
- Exit: %R cross -50 (zoo williams_masks).
- Params: period 14, elo -80, ehi -20, emid -50 (frozen).
- Evidence: tw_net +12.1%, 530 trades, wr 67.4%, folds 1-8 +2.7% /
  381 SURVIVES.
- Regime variants: &trend +8.7% (NOT-PROVEN-OOS, folds 1-8 -0.5%),
  &hi_vol +8.0%, &lo_vol +8.3% (SURVIVES).
- Re-test: monthly.

## WATCHLIST (demoted or thin)

- apen_low&hi_vol (window-local): fold-product REAL was an artifact;
  trade-weighted tw_net -0.01% NOT-PROVEN. Not a monster.
- zscore&lo_vol (candidate funnel): +0.16% tw_net but 21 trades,
  below the 30 floor. Not a monster.
- vol_runz_low, doji3, apen_low (thin candidates): all dead at the
  gate under the deployment-honest definition.

## RE-TEST CADENCE

- Monthly: re-run zoo-edge-gate.py on the rolling 400d window.
- The ofi-nightly-extract cron (02:00 IST) already watches the OFI
  tape; the registry re-test is a separate monthly manual step
  (or a cron when the hunt is fully automated).
- Two consecutive monthly failures = demotion to watchlist.

## FILES

- scripts/zoo-edge-gate.py : the gate (zoo engine, trade-weighted)
- results/oos-zoo/zoo-edge-oos.csv : 16 verdicts
- MONSTER-HUNT-FINDINGS-14.md : the evidence doc
- This registry.
