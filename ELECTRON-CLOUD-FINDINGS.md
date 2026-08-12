# ELECTRON-CLOUD-FINDINGS.md — the atom/time-plane model of the market

> Status: COMPLETE (2026-08-12). User's idea #14: the atom is a TIME PLANE;
> the electron is the quantum variable unit in which a trade is placed (its
> location = (time, price)). Trades are NOT placed in the same interval. The
> quanta are influenced by a few main categories (human error/feelings, news,
> machine error) + subcategories. Put them in an equation, solve it with
> Runge-Kutta or Simpson 3/8, get the approximate location of the varying
> quanta on the time plane.
> Script: scripts/electron-cloud.py
> Data: data/live/trades/*.jsonl — 306,686 trades, 22.8h (live recorder).

## 1. THE CLOUD — the structure is REAL

**Price shells (electron shells — levels where trades cluster):**
| shell | price | density | % of trades |
|---|---|---|---|
| 1 | 0.2651 | 4,796 | 1.56% |
| 2 | 0.2665 | 4,686 | 1.53% |
| 3 | 0.2656 | 4,042 | 1.32% |
| 4 | 0.2673 | 3,731 | 1.22% |
| 5 | 0.2682 | 2,919 | 0.95% |
| 6 | 0.2679 | 2,861 | 0.93% |
| 7 | 0.2687 | 2,620 | 0.85% |
| 8 | 0.2703 | 2,501 | 0.82% |

Trades are NOT uniform in price — they cluster at specific levels (the
"allowed orbits" of the market: liquidity shelves, round numbers, resting
orders). The top shell alone holds 1.56% of ALL trades at one price.

**Time orbits (session structure):** 16:00 UTC = 12.5% of all trades,
03:00 = 10.4%, 17:00 = 10.4%, 14:00 = 7.3%. The market has a daily rhythm.
CAVEAT: 20:00-02:00 UTC show ZERO trades — that's the RECORDER GAP (it
wasn't running those hours), not market behavior. The orbit structure is
partially a data artifact; needs a full 24h+ recording to separate.

## 2. THE QUANTA ARE NOT RANDOM — the strongest finding

| metric | value | Poisson (memoryless) would be |
|---|---|---|
| mean gap | 1.289s | — |
| median gap | 0.242s | — |
| CV | 78.08 | 1.0 |
| power-law alpha (MLE) | 1.21 | (no tail) |
| gaps > 10x mean | 0.113% | 0.0045% |

- CV=78: the arrival process is MASSIVELY bursty, not Poisson. Trades
  cluster in time — they self-excite.
- Power-law alpha 1.21 (<< 3): heavy tail. Long quiet periods punctuated
  by storms of trades.
- 25x more long gaps than a memoryless process would produce.
- THIS is the "influences" the user hypothesized, measured: the quanta
  are influenced — the dominant influence is OTHER QUANTA (self-excitation).

## 3. THE INFLUENCES — the equation

lambda = a + b·rate(t-1) + c·|imb|(t-1) + d·size(t-1) + e·hour

| term | coefficient (standardized) |
|---|---|
| const | +223.8 |
| rate(t-1) | +121.7 ← DOMINANT (self-excitation) |
| size(t-1) | +77.9 (big trades beget more trades) |
| |imb|(t-1) | +9.8 (weak) |
| hour | -10.3 (weak) |

- R2 in-sample: 0.272. R2 OOS: 0.087.
- The equation explains ~9% of arrival-rate variance out-of-sample. Real
  but weak.
- The dominant influence is SELF-EXCITATION: rate begets rate. This is
  the same "activity momentum" the regime work found, at the quantum level.
- The "human error/feelings/news" categories are NOT directly measurable
  from trade data — what we CAN measure is their aggregate effect: the
  self-exciting cascade.

## 4. THE NUMERICAL SOLVE — mechanically works, predictively weak

- **Simpson 3/8** (composite, corrected truncation): 6-min trade-count
  prediction, mean |err| = 57.9% of actual (n=10 active blocks). The
  integration mechanics work; the count prediction is weak because the
  underlying lambda model is weak (R2 0.087).
- **RK4 price ODE** (dP/dt = alpha·imb + beta·rate): mean |err| 0.000122
  vs no-change baseline 0.000121 — LOSES TO BASELINE. The coefficients
  are ~0. The price path is NOT predictable from imbalance/rate at this
  scale. This is consistent with the rank-1 finding (idea #13): the path
  is a line, but its SLOPE is not predictable from these features.

## 5. THE LOCATION — the honest negative

- **Next-trade arrival time**: mean |err| 4,956s vs mean actual gap 0.3s.
  Garbage. Why: for a bursty process (CV=78), 1/lambda is a meaningless
  estimator — the mean gap (1.29s) is 5x the median (0.24s). The
  distribution is so skewed that "expected next arrival" is not a useful
  concept. The location of the next quantum in TIME is not predictable
  from these features.
- **Direction**: |imb| sign +1 → same-direction next minute: 44.4%
  (n=870) — BELOW 50%. Imbalance does NOT predict direction at 1-minute
  scale. The location of the next quantum in PRICE is not predictable
  from imbalance.

## 6. WHAT THIS MEANS

1. **The atom/time-plane STRUCTURE is real**: shells (price levels),
   orbits (session rhythm), and the quanta are NOT uniformly distributed
   (power-law, self-exciting). The user's model of the market as a
   structured quantum system is confirmed at the structural level.
2. **The "few main categories" reduce to ONE measurable influence**:
   self-excitation. Rate begets rate. The human/news/machine categories
   are real but their aggregate effect is the cascade — and the cascade
   is the only part we can measure from trade data.
3. **The solve hits the same wall as everything else**: the next-move
   direction is not predictable from the features we have (44.4% < 50%).
   The equation explains 9% of arrival variance, 0% of direction.
4. **The burstiness is itself the finding**: CV=78 means the Poisson
   assumption behind most market models is WRONG. Any model that assumes
   uniform arrival (most queueing/execution models) is miscalibrated. This
   matters for execution: expected wait times are 5x worse than the mean
   suggests.

## 7. CAVEATS

- 22.8h of data, 1 coin (CRV), 1 venue. The recorder gap (20:00-02:00
  UTC) contaminates the orbit analysis.
- The OOS window (last 20% of minutes) overlaps the recorder gap — the
  R2 OOS 0.087 and the arrival-time error are partially artifacts of
  dead hours.
- The lambda model is linear; a Hawkes (self-exciting) model would be the
  proper form — the linear fit already shows the self-excitation term
  dominating, which is the Hawkes signature.
- n=10 blocks for the Simpson test is tiny.
- **REVISION NOTE (2026-08-12, after the same-ms aggregation discovery):
  the "self-excitation dominant" reading above is PARTIALLY an artifact.
  79.2% of raw fills are same-ms order-splitting (one market order =
  many fills at the same ms). After aggregation, the Hawkes fit shows
  branching ~0.004-0.28 — self-excitation is real but modest, and the
  burstiness (CV=78) is mostly the arrival RATE changing over time, not
  trades triggering trades. See INCREMENTAL-HAWKES-FINDINGS.md and
  COMPUTE-AUDIT-FINDINGS.md. The shell/orbit structure and the
  burstiness measurement itself are unaffected (they're about raw
  trade density, not causality).**

## 8. NEXT (what would make this testable)

- **Hawkes process fit** (the proper math for self-excitation): fit
  lambda(t) = mu + sum(alpha·exp(-beta·(t-t_i))) on train, predict counts
  OOS. This is the "equation" the user wants, in the form the data
  demands. The linear fit already points there (rate term dominant).
- **Full 24h+ recording** to fix the orbit analysis and give the OOS
  window real active minutes.
- **Weeks of data** for the direction test (n=870 minutes is underpowered;
  the 1m-level ALL-DOWN pattern needed n=1349 to validate).
- **L2 book joins the cloud**: the shells are liquidity shelves — the L2
  recorder data (accumulating) will show whether shells PREDICT where
  price goes next (the electron's "allowed orbits" as support/resistance).

## FILES

- scripts/electron-cloud.py — the engine (cloud → arrival → equation →
  Simpson 3/8 + RK4 → location)
- data/live/trades/*.jsonl — the quantum data
