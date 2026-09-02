# CONTINUATION-20260814.md: resume point for the crvusdt research program

> Read this first, then get started. Repo: /home/liebert511/crvusdt (private,
> github.com/harshgounder/crvusdt). HEAD: a50577e (before this doc), pushed.

## WHERE WE ARE (2026-08-14, monster-hunt tranche arc)

The 11,312-indicator catalog sweep is IN PROGRESS, tranche 30 done.
The 4 registry edges + OFI phase + paper-trade decision remain from
the 1-year arc.

## THE VALIDATED EDGE (what survived every gate, unchanged)

1. **ALL-DOWN+UP-VOL 55.3% OOS** (n=608, 3/3 fresh coins BICO/HOME/BEAT,
   never touched in discovery): the lab's ONLY 5m pattern that survived
   true OOS. Baseline was 50.0% (coin flip). +10.6% relative edge at 1:1.
2. **Venue-selected**: Lighter 0/0 +0.086%/tr (55.5%), USDC-M maker-taker
   +0.046% (54.5%), HL maker-taker +0.026% (53.5%). USDT-M taker DEAD
   (−0.014%). MEXC OUT (no-KYC rule).
3. **Sub-second (CRV-only, tape is CRV-only)**: queue imbalance top-1
   1.08-1.18x next-trade (CI99 excludes base, monotone; L2-driven 1.18x,
   trade-driven 1.08x), TROUGH×QI interaction 1.09x when imb>med.
   NOT tradeable at 5m: execution-timing features.
4. **Monster registry (4 entries)**: candle3 +14.9%, rsi_fade +10.9%,
   zscore +10.5%, wr14 +12.1% tw_net (all CRV 1h, 11-fold evidence,
   zoo-edge-gate 16/16 REAL, 15/16 SURVIVES). Monthly re-test cadence.

## MONSTER-HUNT ARC: STATUS (tranche 30 done, 2026-08-14)

### The ground-truth cumulative (audited 2026-08-14)

- Baseline: 673 cells (t1-t10) + 197 cells (wave-2: t11 185 + needs-data 12) = 870
- Tranches 12-30: 2004 cells (19 sweep CSVs, row counts byte-verified)
- GRAND TOTAL: **2874 cells swept**, 0 monsters, 74 thin artifact-adjacent
  positives (all killed). Every positive re-derived independently to the
  digit; every one is a sign flip on a dead family, a z-of-binary, or a
  100% subset of a dead family. ZERO survive naive-baseline + thickness.

### Tranche log (t12-t30, all hostile-verified, all committed+pushed)

| tranche | range | cells | positives | verdict |
|---------|-------|-------|-----------|---------|
| t12 | 2001-2100 ATR/Boll/Kelt/Donch | 224 | 0 | clean |
| t13 | 2101-2200 vol stats | 115 | 2 | artifacts |
| t14 | 2201-2300 vol running + activation | 59 | 1 | artifact |
| t15 | 2301-2400 realized vol | 161 | 1 | artifact |
| t16 | 2401-2800 options/IV | 76 | 2 | artifacts |
| t17 | 2801-2900 vol metrics | 108 | 1 | artifact |
| t18 | 2901-3000 vol running/DFA/Hurst | 60 | 2 | artifacts |
| t19 | 3001-3100 volume | 44 | 3 | artifacts |
| t20 | 3101-3200 OBV + up/down vol | 28 | 0 | clean |
| t21 | 3201-3300 volume profile | 56 | 0 | clean |
| t22 | 3301-3400 volume profile variants | 0 | 0 | documented skip |
| t23 | 3401-3500 VWAP/MFI/CMF | 117 | 2 | artifacts |
| t24 | 3501-3600 Chaikin/A-D/NVI/PVI/EOM | 134 | 5 | artifacts |
| t25 | 3601-3700 Force/VPT/PVT/VWMACD/VWRSI | 162 | 8 | artifacts |
| t26 | 3701-3800 VWRSI/VWStoch/VWCCI/VWATR | 250 | 25 | artifacts |
| t27 | 3801-3900 VWBoll/VWKelt/VWDon/VWST/VWPSAR | 199 | 6 | artifacts |
| t28 | 3901-4000 order flow CVD/OFI/VPIN | 107 | 7 | artifacts |
| t29 | 4001-4100 candle patterns | 68 | 1 | artifact |
| t30 | 4101-4200 multi-candle | 36 | 2 | artifacts |

### The statistical story (why 0 monsters)

- 2874 cells swept, 74 positives (2.6% hit rate), 0 survivors.
- Under the null at 5%, ~144 positives expected; found 74. The catalog
  sweep finds FEWER positives than chance, not more.
- Every positive shows the same artifact signature: sign flip on a dead
  family at the strictest threshold (z>2.0 flips from negative nets at
  z>1.0/z>1.5), z-of-binary, or 100% subset of a dead family.
- CRV is a range coin (94-97.6% range bars at every TF). The zoo's 4
  mean-reversion edges (candle3, rsi_fade, zscore, wr14) are the ONLY
  things that survive fees on CRV.
- The fee floor (0.1% RT) kills everything with net < +0.1%. The best
  catalog positive ever found was vwcci_low +0.316% (n=35, 100% subset
  of dead cci<-100).

### The pipeline (locked, do not change)

- evaluate(): signal at open of bar N from data up to N-1 (np.roll(sig,1),
  sig_prev[0]=False), outcome = bar N o2c, FEE 0.001, MIN_TRIG 30.
- Registry wraps every primitive with _thr_high/_thr_low (zscore > 2.0
  or < -2.0). Some primitives z-score internally too → double-z is the
  wiring, not a bug (verified exact every time).
- Data: CRV 5m 90d + 1h 400d klines, taker-1h (20.8d), funding-8h (400d).
- opencode (deepseek-v4-flash:0731) writes the sweep scripts from briefs
  in /tmp/tNN-brief.md; I hostile-verify every one (fresh re-run
  byte-identical + independent re-derivation of every positive to the
  digit + family sweeps). opencode has self-fixed 3 bugs (t13 vol_lm
  negative index, t15 HAR OLS slicing, t30 _geom unpacking); I caught
  1 semantic bug (t18 seasonality used stride subsample, not timestamps)
  and 1 perf issue (t18 DFA/Lyapunov vectorized 73s→8s per signal).
- Docs: MONSTER-HUNT-FINDINGS-NN.md (verdict + evidence + honest read),
  RESEARCH-NOTES-TNN.md (deep research per data class), sweep CSVs in
  results/sweep-tNN/.

### Deep-research verdicts per data class (documented skips)

- OPTIONS/IV (2401-2800): no CRV options market (Deribit/OKX/Binance
  don't list CRV). 374 entries skipped. IV proxies (vov, rn, vix)
  swept as kline transforms: dead.
- L2 ORDER BOOK (3901-4000): no L2 snapshot stream for CRV. 13 entries
  skipped (large order, iceberg, microprice, fair value, book
  imbalance/depth/slope). The OFI recorder collects trade tape, not L2.
- NEWS/SENTIMENT: not yet reached in the catalog order (the catalog
  classifies them as needs-other-data; the news block is expected
  around 7000+). The user directive "also the news ones" is still
  outstanding: the arc will reach them in priority order.
- NAMING SPAM: ~200 entries across t8/t22/t29 are pure naming variants
  (Tail/Nose/Head/Shoulder.../Architrave Candle) of dead primitives.
  Documented skip, zero new primitives.

## PHASE 3 OFI: IN PROGRESS (unchanged from 2026-08-13)

- Recorder: u/U seq ids + 60s full-book snaps + on_open anchor per
  reconnect. EXACT OFI computable on fresh tape only.
- Pre-registered ALL_DOWN*zOFI60 interaction spec FROZEN (60s accum,
  1d z-hist, 6bp cost, 5m embargo, 4-fold gate). Runner:
  scripts/ofi-interaction.py: fires at 20h anchored tape.
- Tape state (last check 08-13): 748 snaps, 12.79h anchored span.
  20h gate passed ~19:45 IST 08-13. 2-week verdict gate ~328h out.
- Nightly cron `ofi-nightly-extract` 02:00 IST → telegram DM.

## NEXT STEPS (priority order)

1. **Continue the catalog arc**: tranche 31 (4201-4300) next. Same
   loop: map → research notes → opencode brief → sweep → hostile
   verify → FINDINGS → commit → push → telegram.
2. **Monthly re-test** of the 4 registry edges (next: ~2026-09-13).
3. **OFI 2-week verdict** when tape matures (~2026-08-27).
4. **Paper-trade decision** on ALL-DOWN+UP-VOL 55.3% OOS (user holds).
5. **News/sentiment block** when the catalog order reaches it.

## PARALLEL SESSION NOTE (updated 2026-09-02)

BRUSDT material (data/br, research/brusdt, br-*.py scripts, 3 BRUSDT
docs) was REMOVED from this repo on 2026-09-02: CRVUSDT is the main
character, BR was scope creep. Everything remains recoverable in git
history (commit before the removal). If BR work resumes, it goes in
its OWN repo per the project rule.

## AUDIT LOG (2026-08-14 hostile recheck)

- Cumulative claims in FINDINGS-16..34 were off by exactly 197 (the
  wave-2 bucket was dropped from the running total). All 19 docs
  patched to the ground-truth series (870 → 2874). The positive
  counts were correct throughout (74 = 68 t12-30 + 6 wave-2).
- 9 banned-word violations fixed (resilient/outlier-proof replacements x6, recorder/trade-tape system x3). 0 em dashes confirmed
  across all new files.
- All 19 sweep CSVs row-count byte-verified against their FINDINGS.
- Audit scripts in /tmp deleted after use.
