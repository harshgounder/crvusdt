# FEE-ENGINE-VENUES-FINDINGS.md — Phase 1a: does the survivor edge survive the no-KYC venue set?

> Status: COMPLETE (2026-08-12). TOPOLOGY-NEXT-PLAN Phase 1a. The survivor
> pattern (ALL-DOWN+UP-VOL, 55.3% OOS) tested across the no-KYC venue set
> (MEXC skipped per user). Script: scripts/fee-engine-venues.py (imports
> fee-aware-backtest.py engine — no drift).

## THE VENUE SET (verified 2026-08-12)

| Venue | Maker/Taker | RT taker-taker | RT maker-taker | KYC | CRV |
|---|---|---|---|---|---|
| Binance USDT-M | 2.0/5.0 bps | 0.10% | 0.07% | user has | yes |
| Binance USDC-M | 0.0/4.0 bps | 0.08% | 0.04% | user has | yes |
| Hyperliquid | 1.5/4.5 bps | 0.09% | 0.06% | NO (wallet) | yes (live-verified) |
| Lighter Standard | 0/0 | 0.00% | 0.00% | NO | UNVERIFIED |

Execution modes: TAKER-TAKER (market in/out — realistic floor),
MAKER-TAKER (limit in at open, market out — optimistic, assumes fill).

## THE RESULTS (pooled CRV+BICO+HOME+BEAT, per-coin nets combined)

### ALL-DOWN+UP-VOL (the survivor, n=690)

| Scenario | RT cost | Win | Mean/tr | Cum | Verdict |
|---|---|---|---|---|---|
| LIGHTER taker-taker | 0.00% | 55.5% | +0.086% | +59.2% | **ALIVE** |
| BIN-USDC-M maker-taker | 0.04% | 54.5% | +0.046% | +31.6% | **ALIVE** |
| HL maker-taker | 0.06% | 53.5% | +0.026% | +17.8% | **ALIVE** |
| BIN-USDT-M maker-taker | 0.07% | 52.8% | +0.016% | +10.9% | ALIVE (marginal) |
| BIN-USDC-M taker-taker | 0.08% | 52.2% | +0.006% | +4.0% | ALIVE (razor-thin) |
| HL taker-taker | 0.09% | 52.2% | -0.004% | -2.9% | **DEAD** |
| BIN-USDT-M taker-taker | 0.10% | 51.3% | -0.014% | -9.8% | **DEAD** |

### ALL-DOWN (n=1547)

| Scenario | RT cost | Win | Mean/tr | Cum | Verdict |
|---|---|---|---|---|---|
| LIGHTER taker-taker | 0.00% | 54.4% | +0.073% | +112.9% | **ALIVE** |
| BIN-USDC-M maker-taker | 0.04% | 52.9% | +0.033% | +51.0% | **ALIVE** |
| HL maker-taker | 0.06% | 50.7% | +0.013% | +20.1% | ALIVE (thin) |
| BIN-USDT-M maker-taker | 0.07% | 50.0% | +0.003% | +4.6% | ALIVE (marginal) |
| BIN-USDC-M taker-taker | 0.08% | 49.1% | -0.007% | -10.9% | **DEAD** |
| HL taker-taker | 0.09% | 48.6% | -0.017% | -26.4% | **DEAD** |
| BIN-USDT-M taker-taker | 0.10% | 47.3% | -0.027% | -41.8% | **DEAD** |

### BEAT alone (the star — ALL-DOWN+UP-VOL, n=281)

| Scenario | RT cost | Win | Mean/tr | Cum | Verdict |
|---|---|---|---|---|---|
| LIGHTER taker-taker | 0.00% | 59.4% | +0.249% | +69.9% | **ALIVE** |
| BIN-USDC-M maker-taker | 0.04% | 58.4% | +0.209% | +58.6% | **ALIVE** |
| HL maker-taker | 0.06% | 57.7% | +0.189% | +53.0% | **ALIVE** |
| BIN-USDT-M maker-taker | 0.07% | 57.3% | +0.179% | +50.2% | **ALIVE** |
| BIN-USDC-M taker-taker | 0.08% | 56.9% | +0.169% | +47.4% | **ALIVE** |
| HL taker-taker | 0.09% | 56.9% | +0.159% | +44.6% | **ALIVE** |
| BIN-USDT-M taker-taker | 0.10% | 56.6% | +0.149% | +41.8% | **ALIVE** |

BEAT's moves are big enough to clear even the worst fee schedule — the
only pattern×venue cell that survives EVERYTHING.

## THE AVG-MOVE CHECK (why the edge lives or dies)

| Pattern | n | Mean gross | p25 | p75 | Clears RT up to |
|---|---|---|---|---|---|
| ALL-DOWN+UP-VOL | 690 | +0.086% | -0.446% | +0.649% | 0.08% (not 0.09%) |
| ALL-DOWN | 1547 | +0.073% | -0.250% | +0.443% | 0.07% (not 0.08%) |
| ALL-BARS baseline | 103674 | +0.003% | -0.217% | +0.217% | 0.00% only |

The edge is real but THIN: mean gross +0.086%/tr clears 0.04/0.06/0.07/0.08%
but not 0.09/0.10%. It lives or dies on the fee schedule + fill quality.

## PER-COIN REALITY (why the pool is carried by BEAT)

| Coin | ALL-DOWN+UP-VOL @ LIGHTER | Verdict |
|---|---|---|
| CRV | +0.051%/tr (n=82) | ALIVE |
| HOME | +0.003%/tr (n=203) | flat |
| BEAT | +0.249%/tr (n=281) | **ALIVE (star)** |
| BICO | -0.125%/tr (n=124) | **DEAD even at 0/0** |

BICO is dead weight in the pool — negative even fee-free. The pooled
+0.086%/tr is carried by BEAT.

## THE VERDICT (plan gate: +EV on ≥1 venue)

**PASS — the edge survives on 5 of 7 scenarios.** The unconditional win is
Lighter 0/0 (+0.086%/tr). The realistic conditional wins are Binance USDC-M
maker-taker (0.04% RT, +0.046%/tr) and Hyperliquid maker-taker (0.06% RT,
+0.026%/tr) — both require LIMIT fills at the open (optimistic assumption;
taker-taker at those venues is DEAD or razor-thin).

**Honest caveats:**
1. MAKER-TAKER assumes a limit fill at open T+1 — may not fill, or fills
   at a worse price. The taker-taker numbers are the realistic floor.
2. Lighter 0/0 is the only unconditional win — but CRV availability there
   is UNVERIFIED (t23 report flagged it).
3. BICO is negative even fee-free — the pool would be better without it.
4. BEAT alone survives EVERYTHING including Binance USDT-M taker-taker
   (+0.149%/tr) — the strongest single cell in the lab.

## WHAT THIS MEANS FOR THE PLAN

- Phase 1a gate: **PASS** (≥1 venue +EV).
- S3 paper-trade candidate: **BEAT ALL-DOWN+UP-VOL** — survives every
  venue×mode cell; the only question is Lighter CRV availability vs
  Hyperliquid/Binance USDC-M maker-taker execution.
- Phase 2 (feature batch) proceeds — the fee engine now has a calibrated
  venue matrix to test any new feature against.
- BICO should be dropped from future pooled tests (dead weight).

## FILES

- scripts/fee-engine-venues.py — the venue fee engine (imports fab engine)
- Data: /home/liebert511/crypto-quant-lab/data/crv/klines-{1m,5m}-90d{-SYM}.csv.gz
