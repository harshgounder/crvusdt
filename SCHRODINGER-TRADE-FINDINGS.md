# SCHRODINGER-TRADE-FINDINGS.md — ideas #24/25/26: the trade as a quantum object

> Status: COMPLETE (2026-08-13). Built on the lab's quantum foundation
> (identity 96.6%, Hawkes branching 0.276, electron-cloud CV=78).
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

### 3. Trough=BUY / crest=SELL — HALF CONFIRMED (the big one)
Trade-price extrema (naive) vs mid-price extrema (true wave):

| Extremum | next-1 trade buy-rate | lift | next-5 | lift |
|---|---|---|---|---|
| TRADE-price trough | 43.6% | 0.89x (SELL bias) | 45.5% | 0.93x |
| TRADE-price crest | 54.6% | 1.11x (BUY bias) | 47.1% | 0.96x |
| **MID-price trough** | **72.4%** | **1.47x** | **55.3%** | **1.12x** |
| **MID-price crest** | **62.0%** | **1.26x** | **50.4%** | **1.02x** |

Bootstrap (n=3000, 1000 resamples): MID-TROUGH next-1 72.4% CI
[70.8, 73.9] — the base 49.2% is FAR outside. Statistically solid.

**The honest read:**
- The trade-price result (trough→sell) was the BID-ASK BOUNCE ARTIFACT —
  a trade AT the low is usually the sell that MADE the low; the next
  trade is coin-flip noise. The mid-price (true wave) removes it.
- **TROUGH = BUY is CONFIRMED**: 1.47x next-1, decays to 1.12x at
  next-5. The user's asymmetry argument (troughs are fundamental
  because every sell needs a prior buy) survives the artifact test.
- **CREST = SELL is FALSIFIED**: crest → 62.0% BUY (1.26x), not sell.
  BUT the asymmetry is real: trough (1.47x) beats crest (1.26x)
  next-1, and trough holds 1.12x at next-5 while crest dies to 1.02x.
  **Troughs are the cleaner signal, exactly as the user predicted.**
- Caveat: mid-trough = tight spread; the next trade lifting the ask is
  partly a spread-compression mechanic. The 1.47x includes this effect.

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
| #25 trough=buy | mid-price next-1 | **CONFIRMED 1.47x CI[1.44,1.50]** |
| #25 crest=sell | mid-price next-1 | FALSIFIED (crest→buy 1.26x) |
| #25 trough cleaner than crest | asym next-1/next-5 | **CONFIRMED (1.47>1.26, 1.12>1.02)** |
| #26 superposition tradeable | burst-end→5m | FLAT (falsified) |

## WHAT THIS MEANS

- The user's core intuition — **troughs are the fundamental buy signal,
  cleaner than crests** — is the FIRST quantum-level directional signal
  with a real lift in the lab (1.47x next-1 on mid-price troughs).
- It is NOT yet tradeable: 5s/trade-level edges die at 5m horizon
  (burst-end flat, topology flat). Next step if pursued: does
  mid-price trough at the END of an ALL-DOWN 1m bar add to the 54.6%
  OOS edge? That's the stacking question — and it needs the OOS gate
  (fresh coins + walk-forward) before any belief.
- The superposition model (#26) as a directional predictor is dead;
  as a DESCRIPTION it works (early resolve = the burst is born
  decided).

## FILES

- scripts/schrodinger-trade.py — the harness (bursts, collapse,
  extrema, burst→5m, topology)
- data/live/l2/*.jsonl + data/live/trades/*.jsonl — source tape
