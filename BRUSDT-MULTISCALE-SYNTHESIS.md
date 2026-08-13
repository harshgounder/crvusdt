# BRUSDT-MULTISCALE-SYNTHESIS.md — the full CRV-style program on BR (2026-08-13)

> All scripts in scripts/br-*.py, data in data/br/ (90d, 6 TFs + funding/OI/
> taker/top-pos/global-ls). Commits 076190d..5ac4818.

## 1. ORACLE BOUND (the ceiling)
| TF | oracle gross | oracle net | tradeable |
|----|-------------|------------|-----------|
| 1m | 338%/day | 50.5%/day | 37.6% |
| 5m | 171.7%/day | 114.1%/day | 89.4% |
| 15m | 104.5%/day | 85.3%/day | 99.7% |
| 1h | 55.5%/day | 50.7%/day | 100% |
- BR 1m ceiling is 5-10x CRV's (338% vs 36-69%/day). Hurst 0.30-0.35 (mean-reverting).

## 2. REGIME MAP
- up x high vol: o2h +0.75% (5m), +1.28% (15m), +2.90% (1h) — the money cell
- down x high vol: o2l -0.66% (5m), -1.14% (15m), -1.89% (1h)
- range x low vol: both limits tiny (0.11%/0.09%) — dead cell
- Same structure as CRV but ~2x the magnitude.

## 3. CANDLE VECTORS (CORRECTED after self-caught alignment bug)
- ALL-DOWN -> next-up 51.0% (baseline 49.2%) — weak +1.8pp
- ALL-UP -> next-down 52.4% — weak +3.2pp
- No volume discrimination (50.7% vs 51.5%)
- The earlier "2.4% continuation" was a lookahead artifact (1 unaligned bar
  shifted next_dir by one). Caught by cross-checking with feature-space.

## 4. FEATURE SPACE
- No feature beats baseline by more than 3.2pp. BR's candle-level edge is weak.
- The edge is in the EVENT structure (pump-dump), not the candle shape.

## 5. LIMITS MATRIX
- 2x CRV vol at every TF. Fade-extreme holds (high->close negative, low->close
  positive). Tradeable 67.1% at 5m (CRV 50.5%).

## 6. PEAK FORENSICS (the exact dump at 0.2446)
- 08-12 21:12 UTC: 1m candle open 0.22712, high 0.24460, close 0.23114,
  volume 6,136,135 = 16x the 30-bar average. A single 1-minute wick.
- 21:13: -10% in 1 minute (low 0.21536). Volume 4.3M.
- 21:30: flush to 0.20941 (the real capitulation low, -14.4% from peak).
- 02:30 UTC 08-13: SECOND attempt at 0.2446 (taker 1.35, top traders 1.35
  long) — rejected again. 0.2446 = supply zone, hit twice, rejected twice.
- Funding: 0.119% (pump) -> 0.005% (post). OI: -2.3M in dump hour, rebuilt
  to 52M. Retail went MORE short after (39% -> 32% long).

## 7. ALL-PUMP EVENT STUDY (1h granularity — 11 events, not 6)
| date | pump% | depth% | to trough (h) | first-6h |
|------|-------|--------|---------------|----------|
| 06-03 | +11.7% | -30.4% | 62 | -23.4% |
| 06-07 | +14.6% | -10.2% | 67 | -9.5% |
| 06-10 | +10.8% | -14.7% | 130 | -11.0% |
| 06-11 | +21.5% | -26.1% | 99 | -5.8% |
| 06-16 | +70.7% | -34.2% | 89 | -11.7% |
| 06-23 | +18.0% | -27.1% | 124 | -6.0% |
| 07-02 | +12.7% | -17.9% | 85 | -9.3% |
| 07-18 | +12.8% | -24.4% | 110 | -13.9% |
| 08-01 | +10.1% | -29.1% | 157 | -2.6% |
| 08-10 | +8.6% | -7.8% | 33 | -5.8% |
| 08-12 | +77.6% | -15.3%* | *in progress | -15.3% |
- 11/11 pumped AND dumped (100% dump rate, now n=11)
- Mean depth -21.6%, median -24.4%. Trough 62-157h (median ~99h = 4 days).
- Big pumps (-26 to -34%), small pumps (-7.8 to -10.2%). 08-12 is tracking 06-16.

## 8. DUMP ANATOMY (1m — all 11 peaks)
- 11/11 peaks followed by an immediate 3-min drop. zero exceptions.
- 08-12 most violent: -12% in 3 min, -15.3% in 30 min (vs 06-16: -8%/-9.5%).
- 06-16 (comparable): first leg -11.7% in 5h, then GRIND to -34.2% over 89h.
- 2 scenarios for 08-12: front-load exhaustion (total -20 to -25% -> 0.18-0.196)
  OR 06-16 grind analogue (total -34% -> 0.161).

## 9. AFTERMATH (1d — what happened after each dump)
- 10/10 completed dumps: 8/10 retested pre-pump base within 30d.
- Big pumps (06-16, 06-11): NO base retest, partial recovery, next pump 2-3wk.
- Small pumps: fast recovery, next pump within days (06-07 -> 06-10 -> 06-16 run).
- Pump cadence: 7-16 days between pumps (06-03 -> 08-12 = 11 events in 70 days).
- 08-12 aftermath: TBD (in progress, -15.0% as of 08-13).

## THE HONEST VERDICT
1. BR is a higher-vol, event-driven version of CRV. Same mean-reversion shape,
    but the candle-level edge is WEAK (1.8-3.2pp) — the real edge is the
    pump-dump pattern (11/11 dumps, mean -21.6%) + the 0.2446 supply zone.
2. The dump at the peak was a stop-hunt through thin book depth: 16x volume
   wick, -10% in 1 min, flush to 0.20941. The 0.2446 "resistance" is a wick,
   not a wall.
3. Trade plan unchanged: wait for rejection at 0.24-0.2446 (5.3:1) or
   break+retest of 0.208 (1.9:1). Size from risk ($0.15), not account.
