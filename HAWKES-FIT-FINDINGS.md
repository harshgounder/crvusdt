# HAWKES-FIT-FINDINGS.md — the proper equation for the electron cloud

> Status: REVISED (2026-08-12, after the same-ms aggregation patch). User's
> directive after idea #14: "dont just use simpsons and the cloud model use
> the further higher advanced methods down that lane i was just giving that
> as a example."
> The electron-cloud finding said trade arrivals are MASSIVELY bursty
> (CV=78, power-law alpha 1.21). The proper math for self-excitation is the
> HAWKES process:
>   lambda(t) = mu + sum_{t_i < t} alpha * exp(-beta * (t - t_i))
> Script: scripts/hawkes-fit.py · Data: 68,850 quanta, 23.8h (live recorder,
> same-ms aggregated — 79.3% of raw fills were order-splitting)

## 1. THE FIT (MLE, train = first 80%, after same-ms aggregation)

| param | value | meaning |
|---|---|---|
| mu | 0.758 trades/s (2,729/hour) | the baseline "quiet" arrival rate |
| alpha | 47.06 | excitation per trade |
| beta | 170.55 | decay 1/s — half-life ~4ms |
| branching ratio | 0.276 | subcritical — cascades die out |

- The fit NO LONGER hits the bounds (the old 50/100-at-bounds was the
  order-splitting artifact + bounds too tight; see COMPUTE-AUDIT-FINDINGS.md).
- Branching ratio 0.276: each trade spawns on average 0.28 further trades.
  Subcritical — the market does NOT run away. Self-excitation exists but
  is modest once order-splitting is removed.

## 2. OOS COUNT PREDICTION — POISSON BEATS HAWKES (after the fix)

| model | mean |err| (abs) | mean |err| (%) |
|---|---|---|---|---|
| Hawkes | 213 trades/window | 17,183% |
| Poisson (constant rate) | 187 trades/window | 9,427% |

- 110 five-minute windows in the test period. Actual counts: mean 121,
  median 0, max 1,543.
- HONEST READ: after removing order-splitting, the Hawkes count prediction
  is WORSE than the naive constant-rate model. The earlier "2.4x better"
  was an artifact of fitting the order-splitting. The self-excitation
  captured by a single exponential kernel does NOT improve count
  prediction on this data.

## 3. OOS ARRIVAL-TIME PREDICTION — HAWKES BEATS POISSON

| model | mean |err| |
|---|---|---|
| Hawkes (integral(lambda)=1, binary search) | 1.9s |
| Poisson (1/mean rate) | 3.2s |

- The expected next-arrival time from the Hawkes intensity is closer to
  the actual first-arrival than the naive 1/lambda. This survives the fix.

## 4. THE LOCATION — the intensity carries a WEAK directional signal

| intensity tercile | buy-fraction | next-trade same-direction |
|---|---|---|
| low | 51.8% | 62.2% |
| mid | 54.7% | — |
| high | 48.2% | 66.4% |

- HIGH intensity → next trade continues the SAME direction 66.4% of the
  time (vs 62.2% at low intensity). The +4.2pp spread is the signal.
- REVISED: the old +8.5pp (95.8% vs 87.3%) was inflated by order-splitting
  (same aggressor at same price). After aggregation the spread is +4.2pp
  at 62-66% absolute — still above 50%, still momentum-direction, but
  weaker than first reported.
- Interpretation: high intensity = a cascade in progress = momentum. The
  electron's "location" (the trade) is more likely to follow the cascade
  than to reverse it.

## 5. WHAT THIS MEANS (revised)

1. **The advanced method beats the naive one on arrival time, but NOT on
   count prediction** after the order-splitting fix. The honest verdict:
   the single-exponential Hawkes is a partial model — it captures the
   arrival-time structure but not the count structure.
2. **The self-excitation is real but modest**: branching 0.276, half-life
   ~4ms. The "few main categories" (human error, news, machine error) do
   NOT funnel into one cascade mechanism — the burstiness is mostly the
   arrival RATE changing over time (see INCREMENTAL-HAWKES-FINDINGS.md:
   the SGD trajectory DRIFTS — no single (alpha, beta) exists for the day).
3. **The intensity is a weak momentum gauge**: high intensity →
   same-direction continuation 66.4% vs 62.2% low (+4.2pp). Same
   direction as the old finding, weaker magnitude.
4. **The old numbers were wrong** (50/100 at bounds, 2.4x count win,
   +8.5pp): all artifacts of fitting raw fills with order-splitting.
   Corrected in this revision.

## 6. CAVEATS

- 23.8h, 1 coin (CRV), 1 venue. The recorder gap (20:00-02:00 UTC)
  contaminates the OOS windows (median 0 trades).
- Univariate Hawkes only — no mark (size/direction) dependence yet.
- The count-prediction failure suggests the kernel is wrong (single
  exponential) or the process is non-stationary (the SGD drift finding).

## 7. NEXT

- **Marked Hawkes**: alpha(size) — do big trades excite more than small?
  (The linear fit said size(t-1) +77.9 — second strongest influence.)
- **Two-timescale Hawkes**: a fast component (ms) + a slow component
  (minutes) — the single exponential is clearly insufficient.
- **Per-session fits**: the SGD drift says the parameters change through
  the day; fit per orbit (03:00/16:00/17:00 UTC).
- **Intensity as a strategy feature**: high-intensity momentum at the
  trade level vs ALL-DOWN fade at the 1m level — which wins when they
  conflict? Test on the 5m ALL-DOWN+UP-VOL validated pattern.
- **Full 24h+ recording** to fix the OOS windows.

## FILES

- scripts/hawkes-fit.py — the engine (MLE fit → OOS count → arrival →
  direction; same-ms aggregation + wider bounds since 2026-08-12)
- data/live/trades/*.jsonl — the quantum data
