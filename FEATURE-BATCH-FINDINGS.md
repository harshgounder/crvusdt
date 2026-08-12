# FEATURE-BATCH-FINDINGS.md — Phase 2: the 4-family feature batch, all killed

> Status: COMPLETE (2026-08-12). TOPOLOGY-NEXT-PLAN Phase 2. The Morse
> report's ranked menu (0D persistence, directional-change overshoot,
> recovery fraction, Betti/Euler curves) tested in ONE harness with a
> 3-gate chain. Script: scripts/feature-batch.py.

## THE GATE CHAIN (per feature, honest)

1. IN-SAMPLE screen: tertile lifts on ALL-DOWN bars, monotone >=3/4 coins
2. WALK-FORWARD: thresholds from first 60d, evaluate last 30d, delta >= +2pp
   on >=2/4 coins (stable sign)
3. FRESH-COIN: same on WLD/JST/RONIN (never touched), delta >= +2pp on
   >=2/3 coins
PASS = all three. Anything less = KILL (per-feature, no sunk cost).

## THE VERDICT — 12/12 KILLED

| Feature | Family | Mono 3/4 | WF 2/4 | Fresh 2/3 | Verdict |
|---|---|---|---|---|---|
| pers_sum | 0D persistence | 2/4 | 0/4 | 1/3 | KILL |
| pers_max | 0D persistence | 2/4 | 0/4 | 3/3 | KILL |
| pers_ent | 0D persistence | 2/4 | 0/4 | 0/3 | KILL |
| merges | 0D persistence | 3/4 | 0/4 | 0/3 | KILL |
| overshoot | DC overshoot | 0/4 | 1/4 | 1/3 | KILL |
| dc_count | DC overshoot | 3/4 | 0/4 | 1/3 | KILL |
| recovery | recovery fraction | 2/4 | 0/4 | 1/3 | KILL |
| bar_pos | recovery fraction | 1/4 | 0/4 | 1/3 | KILL |
| beta1_max | Betti/Euler | 1/4 | 0/4 | 1/3 | KILL |
| beta1_area | Betti/Euler | 2/4 | 1/4 | 1/3 | KILL |
| beta0_mid | Betti/Euler | 0/4 | 0/4 | 1/3 | KILL |
| chi_slope | Betti/Euler | 2/4 | 0/4 | 1/3 | KILL |

## THE PATTERN OF FAILURE (the honest read)

- **Walk-forward is the killer gate: 0/4 on 10 of 12 features.** Every
  family's in-sample lift evaporates in the 30d test window. The features
  are describing the TRAINING period's microstructure, not a stable law.
- **Fresh coins are noisy but not hopeless**: pers_max passed 3/3 fresh
  (+4.0/+2.8/+2.2pp) and beta1_max showed +9.2pp on WLD — but each failed
  walk-forward, so the fresh-coin pass is not trustworthy (a feature that
  can't hold its own time split has no business being believed cross-coin).
- **The one consistent signal remains the baseline**: ALL-DOWN+UP-VOL
  (55.3% OOS) is still the only pattern that survived every gate in the
  lab. None of the 12 new features stack on it.

## WHAT THIS MEANS FOR THE PLAN

- Phase 2 gate: **FAIL — no feature adds +0.5pp OOS.** The Morse report's
  ranked menu (24/18/14/12% budgets) produced zero survivors. The
  literature-backed families don't transfer to 5m crypto-perp next-bar
  prediction at this scale.
- The plan's per-feature kill design worked exactly as intended: 12
  features tested, 12 killed, no sunk cost, no false hope.
- Phase 3 (OFI) is now the ONLY remaining feature-family bet with a real
  prior (R²=65% quote-level in Cont-Kukanov-Stoikov). The tape is
  accumulating; the extractor is the next build.
- Phase 4 (roughness upgrades) and Phase 5 (braid) have LOWER priors than
  the batch that just died — they should be deprioritized or skipped
  unless Phase 3 changes the picture.

## FILES

- scripts/feature-batch.py — the 4-family harness (imports sweep engine)
- Data: discovery coins + data/oos/ fresh coins (WLD/JST/RONIN)
