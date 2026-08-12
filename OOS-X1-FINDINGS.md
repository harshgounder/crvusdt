# OOS-X1-FINDINGS.md — X1 composite out-of-sample verdict

> Status: COMPLETE (2026-08-12). OOS validation of the X1 composite
> (ALL-DOWN + high down_grad + LOW H1-persistence), discovered in-sample
> in idea #19 (TOPOLOGY-SYLLABUS-SWEEP-FINDINGS.md). Plan: TOPOLOGY-NEXT-PLAN.md
> Phase 0b. Script: scripts/oos-validate-x1.py.

## THE COMPOSITE (as discovered)

ALL-DOWN bars (n_crit==0, down_grad>0) with:
- down_grad in TOP tertile (deep monotone drop)
- h1max in BOTTOM tertile (no topological holes in the P,Q cloud)

In-sample (discovery coins, 90d): CRV 50.8% (1.16x), BEAT 56.8% (1.14x),
HOME 53.0% (1.13x), BICO mid 49.7% (1.11x).

## THE OOS DESIGN (same gate as idea #12)

1. CROSS-COIN (TRUE OOS): WLD, JST, RONIN — 1m+5m 90d freshly pulled
   (scripts/fetch-oos-coins.py), NEVER touched during discovery.
2. CRV TEMPORAL SPLIT: tertile thresholds from first 60d, evaluate on
   last 30d (weak OOS — discovery used full 90d).
3. VERDICT GATE: composite >= base + 3pp on >=2/3 fresh coins AND
   CRV temporal split >= +2pp.

## THE RESULTS

### Cross-coin (fresh)

| Coin | Base | X1 n | X1 next-up | Lift | Delta |
|---|---|---|---|---|---|
| WLDUSDT | 47.7% | 241 | 55.6% | 1.17x | **+7.9pp** |
| JSTUSDT | 48.4% | 244 | 44.7% | 0.92x | **-3.8pp** |
| RONINUSDT | 44.6% | 255 | 45.5% | 1.02x | **+0.9pp** |

Verdict: 1/3 coins with +3pp → **FAIL** (need >=2/3).

### CRV temporal split

| Split | Base | X1 n | X1 next-up | Delta |
|---|---|---|---|---|
| test-30d | 42.7% | 69 | 39.1% | **-3.5pp** |

Verdict: **FAIL** (need +2pp).

### Sanity check (script correctness)

Discovery coins through the SAME OOS script path:

| Coin | Base | X1 n | X1 next-up | Lift | Delta |
|---|---|---|---|---|---|
| CRVUSDT | 43.7% | 215 | 50.7% | 1.16x | +7.0pp |
| BICOUSDT | 44.8% | 222 | 50.5% | 1.13x | +5.6pp |
| HOMEUSDT | 46.7% | 261 | 53.3% | 1.14x | +6.6pp |
| BEATUSDT | 49.8% | 297 | 55.9% | 1.12x | +6.1pp |

The in-sample signal reproduces exactly through the OOS code path →
the OOS failure is REAL, not a script bug.

## THE VERDICT

**X1 is DEAD as a standalone composite.** The in-sample signal (1.12-1.16x)
does not generalize: 1/3 fresh coins passed, the temporal split went
NEGATIVE (-3.5pp). This matches the plan's prior (45% confidence — in-sample
splits of this strength typically halve OOS, and the H1-low leg was 1 of 17
features tested, so multiplicity was a real risk).

Per TOPOLOGY-NEXT-PLAN.md kill criteria:
- Phase 1 (fee engine on X1) is SKIPPED — no point fee-checking a dead signal.
- Baseline reverts to ALL-DOWN+UP-VOL (55.3% OOS, the lab's validated pattern).
- The H1-persistence leg is NOT resurrected as a standalone feature either
  (it was the weakest leg of the composite).

## WHAT SURVIVES

- ALL-DOWN (54.6% OOS) and ALL-DOWN+UP-VOL (55.3% OOS) remain the lab's
  validated patterns — unchanged by this result.
- Morse depth (down_grad) remains in-sample-only; its OOS gate is still
  pending (it was NOT part of this test — only the X1 composite was).
- The plan continues at Phase 2 (feature batch #3-6) and Phase 3 (OFI).

## FILES

- scripts/oos-validate-x1.py — the OOS engine (imports sweep helpers)
- scripts/fetch-oos-coins.py — fresh-coin puller (WLD/JST/RONIN)
- data/oos/klines-{1m,5m}-90d-{WLD,JST,RONIN}USDT.csv.gz — the fresh data
