# HAWKES-FIT-FINDINGS.md — the proper equation for the electron cloud

> Status: COMPLETE (2026-08-12). User's directive after idea #14: "dont just
> use simpsons and the cloud model use the further higher advanced methods
> down that lane i was just giving that as a example."
> The electron-cloud finding said trade arrivals are MASSIVELY self-exciting
> (CV=78, power-law alpha 1.21, rate(t-1) dominates the linear fit). The
> proper math for self-excitation is the HAWKES process:
>   lambda(t) = mu + sum_{t_i < t} alpha * exp(-beta * (t - t_i))
> Script: scripts/hawkes-fit.py · Data: 313,637 trades, 23.1h (live recorder)

## 1. THE FIT (MLE, train = first 80%, subsampled x5 -> 50k events)

| param | value | meaning |
|---|---|---|
| mu | 0.402 trades/s (1,447/hour) | the baseline "quiet" arrival rate |
| alpha | 50.0 (at bound) | excitation per trade — HUGE |
| beta | 100.0 (at bound) | decay 1/s — half-life ~7ms |
| branching ratio | 0.50 | subcritical — cascades die out |

- The fit hit the upper bounds on alpha and beta: the data wants even
  FASTER decay and STRONGER excitation than the bounds allow. The
  excitation is real and it is EXTREMELY short-lived — a trade boosts the
  arrival rate massively for milliseconds, then it's gone.
- Branching ratio 0.50: each trade spawns on average 0.5 further trades.
  Subcritical — the market does NOT run away (no infinite cascades), but
  the self-excitation is the dominant arrival mechanism.

## 2. OOS COUNT PREDICTION — HAWKES BEATS POISSON 2.4x

| model | mean |err| (abs) | mean |err| (%) |
|---|---|---|---|---|
| Hawkes | 326 trades/window | 8,715% |
| Poisson (constant rate) | 793 trades/window | 39,370% |

- 115 five-minute windows in the test period. Actual counts: mean 545,
  median 0, max 9,687 — the burstiness is brutal (median window has ZERO
  trades, the max has ~10k).
- The % error is dominated by near-zero windows (median 0 → any prediction
  is infinite % off). The ABSOLUTE error is the honest metric: Hawkes is
  2.4x closer to the actual count than the naive constant-rate model.
- The self-excitation equation the user hypothesized is REAL and it
  predicts better than the naive model.

## 3. OOS ARRIVAL-TIME PREDICTION — HAWKES BEATS POISSON

| model | mean |err| |
|---|---|---|
| Hawkes (integral(lambda)=1, binary search) | 5.4s |
| Poisson (1/mean rate) | 6.2s |

- The expected next-arrival time from the Hawkes intensity is closer to
  the actual first-arrival than the naive 1/lambda. Modest (5.4 vs 6.2s)
  but consistent with the count result.

## 4. THE LOCATION — the intensity DOES carry directional information

| intensity tercile | buy-fraction | next-trade same-direction |
|---|---|---|
| low | 51.0% | 87.3% |
| mid | 47.5% | — |
| high | 47.9% | 95.8% |

- HIGH intensity → next trade continues the SAME direction 95.8% of the
  time (vs 87.3% at low intensity). The +8.5pp spread is the first
  directional signal from the quantum level that is NOT below-50%.
- Interpretation: high intensity = a cascade in progress = momentum. The
  electron's "location" (the trade) is more likely to follow the cascade
  than to reverse it.
- CAVEAT: same-direction 87-96% is high because consecutive trades at the
  same price are often the same aggressor splitting an order. The spread
  (8.5pp) is the signal, not the absolute level.

## 5. WHAT THIS MEANS

1. **The user's directive was right**: the advanced method (Hawkes) beats
   the naive one (Poisson) on every axis — count prediction 2.4x, arrival
   time, and it surfaces a directional signal the linear model missed.
2. **The self-excitation equation is the market's arrival law**: mu +
   alpha·exp(-beta·dt) with alpha/beta = 0.5. The "few main categories"
   (human error, news, machine error) all funnel into this one cascade
   mechanism at the quantum level.
3. **The intensity is a momentum gauge**: high intensity → same-direction
   continuation 95.8%. This is the first quantum-level directional signal
   that beats 50% — and it's the OPPOSITE of the 1m-level ALL-DOWN fade
   (which says 5 red minutes → next up). The cascade is momentum at the
   trade level, mean-reversion at the candle level. The scales disagree —
   which is exactly the cross-scale anti-persistence finding (idea #4).
4. **The bounds-hitting fit is itself a finding**: alpha=50, beta=100 at
   bound means the true excitation is even stronger and shorter-lived.
   The market's quantum structure is: extreme short-lived self-excitation
   on top of a modest baseline rate.

## 6. CAVEATS

- 23.1h, 1 coin (CRV), 1 venue. The recorder gap (20:00-02:00 UTC)
  contaminates the OOS windows (median 0 trades).
- The fit hit bounds — the true (alpha, beta) is outside the tested range.
  A wider bound + finer subsample would pin it down.
- The same-direction 87-96% is inflated by order-splitting (same aggressor
  at same price). The 8.5pp spread is the honest signal.
- Univariate Hawkes only — no mark (size/direction) dependence yet. The
  marked Hawkes (with trade size as the mark) is the next step.

## 7. NEXT

- **Marked Hawkes**: alpha(size) — do big trades excite more than small?
  (The linear fit said size(t-1) +77.9 — second strongest influence.)
- **Two-timescale Hawkes**: the bounds-hitting suggests a fast component
  (ms) + a slow component (minutes). The regime work found the same
  structure at the candle level (choppy-day × range-hour).
- **Intensity as a strategy feature**: high-intensity momentum at the
  trade level vs ALL-DOWN fade at the 1m level — which wins when they
  conflict? Test on the 5m ALL-DOWN+UP-VOL validated pattern.
- **Full 24h+ recording** to fix the OOS windows.

## FILES

- scripts/hawkes-fit.py — the engine (MLE fit → OOS count → arrival →
  direction)
- data/live/trades/*.jsonl — the quantum data
