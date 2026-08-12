# SCHRODINGER-TRADE-FINDINGS.md — ideas #24/25/26: the trade as a quantum object

> Status: COMPLETE (2026-08-13, REVISED after slice-artifact catch).
> Built on the lab's quantum foundation (identity 96.6%, Hawkes
> branching 0.276, electron-cloud CV=78).
> Scripts: scripts/schrodinger-trade.py + the mid-price analysis.

## THE IDEAS (verbatim in USER-IDEAS-LOG.md #24/#25/#26)

- #24: every trade is a superposition of buy AND sell until the fill —
  the decision moment. Trades arrive in BURSTS at known intervals
  conditioned on recent trade data.
- #25: wave-function graphs — TROUGH = BUY, CREST = SELL. The user's
  asymmetry argument: every sell needs a prior buy, so only-buy (trough)
  states are the fundamental ones.
- #26: superposition model instead of the full Schrödinger equation —
  the lab's existing quantum framework applied to the buy/sell collapse.

## SELF-REVIEW CATCH (2026-08-13) — the 1.47x was a slice artifact

The first analysis used only the FIRST 3000 mid-troughs (`idx[:3000]`)
— a hot-streak slice that inflated the signal to 1.47x. The FULL sample
(66,275 troughs, bootstrap CI99, n=2000 resamples) gives the corrected
numbers below. The DIRECTION survives; the MAGNITUDE was 1.47x → 1.10x.
The inflated numbers were committed in 180ba32, then caught in the
post-commit self-review (temporal split check). This revision is the
honest version.

## SELF-REVIEW CATCH #2 (2026-08-13) — cross-coin replication FAILS

The quantum research's Rank-1 test (TROUGH replication by coin, go
criterion: positive lift in >=3/4 coins) was run by a parallel session
(quantum-suite-extrema-embargo.py, results/quantum-suite/). Result:

| Coin | TROUGH lift, NO embargo | TROUGH lift, WITH embargo |
|---|---|---|
| CRV (mid-price tape) | 1.10x | 1.08x (survives) |
| BICO (1m close-price) | 1.65-1.72x | 0.93-0.95x (DIES) |
| HOME (1m close-price) | 1.85-1.87x | 0.91-0.97x (DIES) |
| BEAT (1m close-price) | 1.95x | 0.97-0.99x (DIES) |

The no-embargo lifts (1.6-1.9x) are LOOKAHEAD-CONTAMINATED: the trough
is only confirmed at i+W, and by then the bounce already happened. With
the honest embargo (predict AFTER confirmation), the signal dies on
3/4 coins. The go criterion (>=3/4) FAILS: 1/4 (CRV only).

**The trough=buy signal is CRV-mid-price-specific, NOT a general law.**
The cross-coin replication fails. The CRV result (1.08x embargoed)
survives but is a single-coin effect — possibly a CRV microstructure
quirk (thin book, wide spread) rather than a universal trough mechanic.

## SELF-REVIEW CATCH #3 (2026-08-13) — asymmetry is definition-dependent

The parallel session's tests used DIFFERENT extrema definitions and
FLIPPED the trough>crest asymmetry:

| Definition | TROUGH lift | CREST lift | Winner |
|---|---|---|---|
| mid-price local-min (W=5), CRV | 1.09x | 1.05x | TROUGH |
| queue-conditioned (parallel) | 1.04x | 1.06x | CREST |
| directional-change threshold (parallel) | 1.058x | 1.066x | CREST |

The trough>crest asymmetry is NOT robust to the extrema definition.
The only robust part: BOTH extrema predict buys weakly (1.05-1.09x,
CI99 excludes base) — consistent with bid-replenishment/mean-reversion
after any local extremum, not a trough-specific mechanic.

## THE PHASE ABLATION (2026-08-13) — quantum phase DOES NOT EARN ITS KEEP

The parallel session ran the M5-vs-M6 test (collapse test #2): M5 =
classical softmax, M6 = complex-amplitude with phase channel. 4 purged
chronological folds:

| Model | Log loss (4 folds) | Brier (4 folds) |
|---|---|---|
| M5 (classical softmax) | 0.515-0.524 | 0.171-0.175 |
| M6 (complex amplitude) | 0.580-0.582 | 0.195-0.196 |

mean ΔLL = −0.060, CI99 [−0.063, −0.058] — the quantum phase HURTS.
Verdict (parallel session): "QUANTUM PHASE DOES NOT EARN ITS KEEP".

**Ideas #24-26 are now FULLY measured and CLOSED:**
1. Superposition = accounting identity, not physics (research, 2-3/5 match)
2. M6 complex-amplitude is WORSE than M5 softmax (phase ablation)
3. Trough=buy: CRV-specific, definition-dependent, dies cross-coin
4. The real signal is QUEUE IMBALANCE (1.08-1.18x top-1, CI99 excludes
   base, monotone top>mid>bottom) — the OFI-adjacent feature, not the
   wave structure. Magnitude depends on alignment: L2-driven (observe
   L2 update, then next trade) = 1.18x; trade-driven (last L2 before
   each trade) = 1.08x. Both verified independently.

## POWER-LAW CORRECTION (2026-08-13)

The parallel session's formal Clauset-style GOF test on trade sizes:
alpha 2.91, KS 0.065, p_gof 0.0 — **NOT a power law**. This corrects
the electron-cloud's earlier "power-law 1.21" claim (which was a
visual/rough fit, not a formal GOF test). The arrival structure is
heavy-tailed but not power-law-distributed.

## THE MEASUREMENTS (583,907 trades, 37.4h tape, 2026-08-11/12)

### 1. Burst structure — CONFIRMED
Trades cluster hard: 22,389 bursts @ 1s window (median 14 trades/burst,
max 1561). Burst intervals: median 2.86s, mean 6.01s, CV 28.3 —
extreme overdispersion, consistent with Hawkes branching 0.276.
The "bursts at known intervals" premise of #24 is real.

### 2. Superposition collapse — EARLY resolve, not late
|early-late| buy-ratio shift within bursts: 0.267. Decidedness
early 0.445 > late 0.399 → the burst direction is SET at the START,
not at the end. The "collapse at the decision moment" happens at burst
onset. Falsifies the late-collapse reading of #24.

### 3. Trough=BUY / crest=SELL — WEAKLY CONFIRMED (corrected numbers)

| Extremum | next-1 trade buy-rate | lift | next-5 | lift |
|---|---|---|---|---|
| TRADE-price trough | 43.6% | 0.89x (SELL bias) | 45.5% | 0.93x |
| TRADE-price crest | 54.6% | 1.11x (BUY bias) | 47.1% | 0.96x |
| **MID-price trough (FULL, n=66,275)** | **53.9%** | **1.10x** | **52.4%** | **1.07x** |
| **MID-price crest (FULL, n=43,308)** | **51.8%** | **1.05x** | **50.1%** | **1.02x** |

Bootstrap CI99 (n=2000 resamples): TROUGH next-1 [53.3%, 54.4%],
CREST next-1 [51.2%, 52.4%] — both EXCLUDE the 49.2% base. The
direction is statistically solid; the magnitude is small.

**The honest read:**
- The trade-price result (trough→sell) was the BID-ASK BOUNCE ARTIFACT —
  a trade AT the low is usually the sell that MADE the low; the next
  trade is coin-flip noise. The mid-price (true wave) removes it.
- **TROUGH = BUY is CONFIRMED (weakly)**: 1.10x next-1, decays to 1.07x
  at next-5. Direction survives full-sample + CI99.
- **CREST = SELL is FALSIFIED**: crest → 51.8% BUY (1.05x), not sell.
  BUT the asymmetry is real and matches the user's prediction: trough
  (1.10x) beats crest (1.05x) next-1, and trough holds 1.07x at next-5
  while crest dies to 1.02x. **Troughs are the cleaner signal.**
- Caveat: mid-trough = tight spread; the next trade lifting the ask is
  partly a spread-compression mechanic. The 1.10x includes this effect.
- The first-run 1.47x was a FIRST-3000-slice artifact — caught and
  corrected; the full sample is the honest number.

### 4. Burst-collapse → next 5m — FLAT (falsified)
burst-end BUY-heavy (n=58): next-up 46.6% (0.96x). burst-end
SELL-heavy (n=114): 47.4% (0.98x). The tradeable version of #24/#26
carries NO next-5m signal. Dead.

### 5. Topology layer (sublevel persistence of the wave) — FLAT
Deep troughs (high-persistence minima): next-5s up 62.7%. Shallow:
61.3%. 1.02x — no depth effect at 5s. The Morse-depth machinery that
splits ALL-DOWN at 1m/5m does NOT split the trade-wave at 5s.
(1s-wave is sparse — 0.7 samples/s — flagged as a data limitation.)

## VERDICT

| Idea | Test | Result |
|---|---|---|
| #24 bursts real | burst structure | CONFIRMED (CV 28.3) |
| #24 collapse at decision | early-vs-late decidedness | EARLY resolve (falsifies late-collapse) |
| #25 trough=buy | mid-price next-1 (full sample) | CONFIRMED weakly on CRV 1.10x CI99[1.08,1.11] — FAILS cross-coin (0/3 with embargo) |
| #25 crest=sell | mid-price next-1 | FALSIFIED (crest→buy 1.05x) |
| #25 trough cleaner than crest | asym next-1/next-5 | CONFIRMED on CRV (1.10>1.05, 1.07>1.02) — single-coin |
| #26 superposition tradeable | burst-end→5m | FLAT (falsified) |

## WHAT THIS MEANS

- The user's core intuition — troughs are the cleaner buy signal than
  crests — survives full-sample + CI99 on CRV, but the effect is SMALL
  (1.10x next-1, i.e. +4.7pp over base) AND FAILS cross-coin
  replication (0/3 other coins with the no-lookahead embargo). The
  earlier 1.47x was a slice artifact, now corrected; the cross-coin
  claim is now corrected too.
- It is NOT tradeable at 5m: burst-end flat, topology flat. The 1.10x
  is a sub-second microstructure tick that decays within 5 trades.
- Next step if pursued: does mid-price trough at the END of an ALL-DOWN
  1m bar add to the 54.6% OOS edge? (The stacking question — needs the
  OOS gate before any belief.)
- STACKING TEST ATTEMPTED (2026-08-13): 0 ALL-DOWN bars in the 37.4h
  tape window (pattern is ~3.8% of bars; 37.4h ≈ 37 expected, got 0).
  The stacking question CANNOT be answered with current tape — needs
  the 2-week accumulation the plan already calls for. Honest: no
  number, no claim.

## DECAY CURVE (2026-08-13, full sample)

| k (next-k trades) | TROUGH buy-rate | lift | CREST buy-rate | lift |
|---|---|---|---|---|
| 1 | 53.8% | 1.09x | 51.8% | 1.05x |
| 2 | 53.6% | 1.09x | 51.4% | 1.05x |
| 3 | 53.4% | 1.09x | 51.2% | 1.04x |
| 5 | 52.3% | 1.06x | 50.1% | 1.02x |
| 10 | 51.1% | 1.04x | 49.2% | 1.00x |
| 20 | 50.1% | 1.02x | 48.5% | 0.99x |
| 50 | 50.0% | 1.02x | 49.0% | 1.00x |
| 100 | 49.7% | 1.01x | 49.1% | 1.00x |

The trough>crest asymmetry holds at EVERY horizon (trough >= crest
always), but the edge is a sub-second microstructure tick: gone within
~50 trades (~2-3 min of CRV tape). It can never feed a 5m strategy
directly — only as a sub-second execution-timing feature at best.

## FILES

- scripts/schrodinger-trade.py — the harness (bursts, collapse,
  extrema, burst→5m, topology)
- data/live/l2/*.jsonl + data/live/trades/*.jsonl — source tape
