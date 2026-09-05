# The All-Green Bar Grid: An Honest Optimization Standard

## Executive Summary

- **The Correct Objective Is Utility Per Available Bar, Not Conditional Green Rate**: The project's identity, `all-bar green rate = play rate x hit rate`, is the right starting point. A selective classifier consists of a prediction rule and a selector that can abstain, with coverage equal to the selector's expected activation rate and selective risk equal to loss conditional on activation [14]. For this lane, maximize a lower confidence bound on net return per available bar, penalized for daily tail loss, while treating conditional hit rate as a diagnostic. Otherwise, five perfect plays among 96 daily bars look like 100% green even though they produce only `5 / 96 = 5.2083%` all-bar green coverage.

- **The 64.4% Figure Is a Candidate-Pool Bound, Not a Forecast**: The project reports that **64.4%** of CRVUSDT 15-minute bars have a high-low range of at least **0.6%**, with average range **0.849%** and median range **0.765%**. Those are project-supplied tape statistics, not independently audited figures. Even if every such bar were known in advance, there would be only `0.644 x 96 = 61.824` nominally winnable bars per day. More importantly, full high-low range is neither signed maximum favorable excursion from the open nor proof of an executable TP fill. Binance kline data contain open, high, low, close, volume, close time, trade count, and taker-volume fields, but not the within-bar event ordering or queue position needed to prove a fill [9]. Treat **64.4%** as an optimistic eligibility ceiling that still requires directional, path, and execution validation.

- **The Cost Floor Consumes Most of the Plausible Gross Edge**: The project models each side as `0.02% taker + 0.01% slippage = 0.03%`, so entry plus exit costs `2 x 0.03% = 0.06%` per played bar. At **$100 notional**, that is **$0.06 per play** and as much as `96 x $0.06 = $5.76/day` if every bar is played. A **0.02%** net target requires **0.08% gross**, of which costs consume `0.06 / 0.08 = 75.00%`; a **0.05%** net target requires **0.11% gross**, of which costs consume `0.06 / 0.11 = 54.55%`. Market orders are taker trades because they remove resting liquidity, and Binance states that maker and taker fees vary with VIP level [38]. The build should therefore store realized entry and exit prices and commissions, not subtract one constant only at report time.

- **The Supplied Oracle Numbers Need Reconciliation Before They Can Police the Simulator**: A day has `24 x 4 = 96` 15-minute bars. If the supplied **+49.6%/day** oracle return is additive across one trade per bar, its arithmetic mean is `49.6% / 96 = 0.5167% per bar`, not **0.345%**. If **0.345%** compounds for 96 bars, the daily return is `(1.00345^96 - 1) x 100 = 39.1845%`, not **49.6%**. Conversely, `49.6 / 0.345 = 143.768` bar-equivalents, more than the 96 bars in one lane. The simultaneous statements that the oracle is **0.345%** and that any per-bar claim above about **0.3%** is a bug also conflict literally. This does not prove the oracle is wrong; it proves that its denominator, aggregation rule, and compounding convention are not yet documented tightly enough to be an invariant.

- **Classical Adverse Selection Does Not Literally Mean Every Easy TP Reverses**: Limit-order research shows that a bid is more likely to fill when price moves down and an ask when price moves up, creating conditional post-fill drift adverse to a passive market maker [16]. For an existing long exiting at a sell TP, the classical ask-fill effect can instead mean that price continues upward after the exit, which is opportunity cost rather than a loss. The genuinely toxic errors for this lane are different: counting a high touch as a fill despite an unmodeled queue, conditioning strategy selection on favorable reconstructed paths, crossing the spread at the force close, and suffering a discontinuity between the sampled close and executable market price. Realistic fill models have produced materially worse results than optimistic queue assumptions [15].

- **Ninety-Nine Small Greens Do Not Immunize the Strategy Against One Loss**: At **0.02% net per winning play**, 99 greens earn `99 x 0.02% = 1.98%`; one loss worse than **-1.98%** erases the sequence. At **0.05%**, 99 greens earn **4.95%**, so one loss worse than **-4.95%** erases it. One **-5%** bar turns the low-edge sequence into `1.98% - 5.00% = -3.02%`, or **-0.0302% per play** over 100 plays. Force-closing at the bar boundary caps scheduled holding time, but it does not cap execution loss at the printed close. Binance's klines are identified by open time, while funding and account income are separate event streams [9][39]. CRV-specific close-to-next-execution and funding-boundary jump distributions remain unknown.

- **The Defensible Search Cap Is Eight Pre-Registered Independent Candidates, Not Eight Raw Grid Cells**: Under independent fair fold signs, the probability of at least 10 positive folds out of 11 is `(C(11,10) + C(11,11)) / 2^11 = 12 / 2,048 = 0.005859375`. Requiring family-wise false promotion probability at most 5% gives `1 - (1 - 0.005859375)^M <= 0.05`, hence `M <= 8.728`; the largest integer is **8**. This is a governance cap on independent hypotheses per promotion cycle. Correlated neighboring cells may be diagnostic rather than separate hypotheses only if they are fixed in advance and cannot become winners. The Deflated Sharpe Ratio explicitly needs the number of independent trials rather than the raw number of attempted variants [18].

- **The 14,408-Look 1-Hour Lane Is Research Debt, Not Confirmatory Evidence**: DSR requires observed Sharpe, sample length, return skewness and kurtosis, the variance of tested Sharpes, and an estimate of independent trials [18]. PBO requires the full synchronized performance matrix across candidate configurations so that the in-sample winner's complementary out-of-sample rank can be measured [17]. White's Reality Check and Hansen's SPA likewise evaluate the best candidate relative to a benchmark while accounting for data reuse [5][37]. If the old lane lacks the attempted configurations, aligned return vectors, chronology, and rejected results, no honest after-the-fact calculation can recover what was never recorded. Quarantine its **14,408** looks from confirmatory claims.

- **Nightly Re-Sweeps Cannot Manufacture Independent Evidence**: Re-running thousands or hundreds of thousands of parameter combinations against the same **38,400** 15-minute bars increases selection pressure, not information. Bitcoin evidence at 10-minute frequency finds short-horizon return dependence that dissipates or oscillates, but persistent absolute-return dependence beyond 200 minutes, consistent with volatility clustering [3]. The effective sample size must therefore be estimated separately for played net returns, hit indicators, ranges, and squared returns. The build should freeze no more than eight candidates, acquire genuinely new forward bars, and use nightly computation mainly for monitoring and pre-specified re-estimation rather than contestant generation.

- **Retirement Should Combine Opportunity, Execution, and PnL Alarms**: Monitor the **64.4%** opportunity process separately from policy hit rate. Use a lower-sided Bernoulli likelihood-ratio CUSUM with a frozen baseline, a net-return EWMA with `lambda = 0.20`, realized round-trip cost, rolling promotion gates, and PBO. Bernoulli CUSUMs are constructed from in-control and out-of-control success probabilities and signal when a recursive score crosses a threshold [30]; EWMA variance is `lambda / (2 - lambda)` times the raw variance in steady state [28]. Pause immediately for a simulator invariant breach, three consecutive daily cost EWMAs above **0.06%**, PBO above **5%**, fewer than **10 of 11** positive rolling folds, or a broken 20% plateau. Retire or redesign after two consecutive frozen monthly certifications fail or a calibrated degradation CUSUM signals.

- **$50 Per Day Is Not Identified at $100 Notional**: At the stated **0.02%-0.05%** net target, a $100 play earns only **$0.02-$0.05** in expectation. Even 96 plays produce only **$1.92-$4.80/day**; 61.824 plays produce **$1.2365-$3.0912/day**; five plays produce **$0.10-$0.25/day**. Reaching **$50/day** requires either 1,000-2,500 plays, which one 15-minute lane cannot supply, or approximately **$1,041.67-$2,604.17** notional on every one of 96 bars, with still larger notional at lower coverage. The historical tape alone cannot establish that scaled CRV orders retain the same slippage, latency, fill quality, margin safety, or tail behavior. Report $50 as a capacity scenario, not an achievable green-rate claim.

## 1. Contract: What the CRVUSDT Evidence Does and Does Not Prove

The object being optimized is unusually specific, which is an advantage. It is not a generic trend strategy and not a market-making book. It is one CRVUSDT perpetual-futures lane on **15-minute bars**. The project enters at the bar open, seeks an intrabar take-profit, force-exits at the bar close if the TP does not execute, and never intentionally carries a position across bars. Present sizing is **$100 notional per played bar**. The supplied history is approximately **400 days**, **38,400 15-minute bars**, and **576,000 one-minute bars**, with open-time anchoring and pessimistic within-minute tie-breaking. These are project inputs and should remain visibly separated from facts established by external literature.

The exchange-data contract is compatible with the bar count. Binance identifies each kline by its open time and publishes open, high, low, close, volume, close time, trade count, and taker-buy volume fields [9]. Four 15-minute intervals per hour times 24 hours gives exactly **96 bars per day**. Multiplying by 400 days gives `96 x 400 = 38,400` 15-minute observations. Fifteen one-minute observations per 15-minute bar gives `38,400 x 15 = 576,000` one-minute observations. Thus the two supplied sample sizes are internally consistent with each other and with the claimed 400-day horizon.

That consistency does not make a 1-minute reconstruction an event-level record. A minute bar can say that both a TP and an adverse level lay inside its high-low range, but it cannot reveal which event occurred first. The pessimistic tie-break is the right direction for preventing favorable path invention, but it still replaces unknown sequence with a convention. Nor does a high touching a sell price establish that the strategy's order reached the front of the queue or received enough opposing market volume to fill. Queue position is a central determinant of passive execution, and when market-by-order data are absent it must be modeled or estimated rather than assumed [34].

The statement "demo venue fills = taker reality" should also be decomposed. If both entry and exit are submitted as market orders, treating them as taker trades is correct because Binance defines market orders as takers that remove liquidity [38]. If the TP is a resting limit order, however, its execution may be maker, taker, or exchange-rule dependent, and its queue problem differs from the force-close market order. The project has wisely adopted the worse **0.02% taker** charge on both sides, but a conservative fee assumption does not by itself make the fill path conservative. Fee realism and execution realism are separate controls.

Demo observations are useful engineering evidence, not live-performance evidence. Binance describes demo trading as a virtual environment using virtual funds [40], states that demo performance is not a reliable indicator of future live returns [40], and notes that demo activity is separate from live investments [40]. The demo platform also lacks some futures features, including export functions, and uses mock assets without monetary value [40]. Therefore, the commission range observed by the project, **0.011%-0.02% per side**, can justify the chosen worst-case fee floor but cannot validate live latency, spread crossing, queue priority, liquidation handling, or capacity.

Three different truth levels should appear in every result table:

| Level | What belongs here | Current status | Promotion use |
|---|---|---:|---|
| Project-measured | 64.4% range eligibility, 0.849% mean range, 0.765% median range, 0.345% claimed oracle net/bar, 49.6% claimed oracle/day | Internally supplied, not externally audited | Hypothesis and invariant inputs after reconciliation |
| Exchange-defined | Kline fields, open-time identity, maker/taker treatment, funding accounting | Documented by Binance [9][38][41] | Hard implementation contract |
| Empirically unknown | Live CRV slippage, queue fill probability, boundary jumps, capacity, production hit rate | Not identified by current bar tape | Must remain unknown until forward measurement |

This separation prevents a common failure: treating an internally computed upper bound as if it were an externally validated live rate. It also prevents the opposite error of dismissing useful project measurements merely because they are not published. They are exactly the numbers the optimizer must use; they simply need lineage, definitions, and reproducible hashes.

The known negative results should be carried into the contract as exclusions, not buried in research notes. Raw order-flow imbalance at 15 minutes and above reportedly has forecast `R^2` near zero on this tape. The one-hour `wr14` Williams %R rule reportedly becomes **-14.64%** under honest next-open fills. Five-minute pattern families reportedly failed when charged **0.1% round trip** in August tests. None of these figures has an external source, so they are project evidence only. Operationally, the correct response is to register these families in a tombstone table and forbid their relabeling as new ideas without a materially new feature, execution model, or causal thesis.

**Decision-ready insight:** the lane is well enough specified to formalize, but not yet well enough specified to certify. The kline counts and no-carry rule are coherent. The unresolved oracle denominator, TP order type, exact executable force-close timestamp, and live fill mapping are blocking definitions rather than small documentation issues.

### Top three ways this section could be wrong

1. The project may already possess trade-level or order-book records not included in the prompt. If so, the criticism of 1-minute path ambiguity would apply only to the current reconstruction, not the future system.
2. The TP may always be implemented as a market-if-touched order, making the taker assumption more directly appropriate but increasing post-trigger slippage. The order specification was not provided.
3. The demo venue may closely reproduce the matching engine for this symbol during the tested period. Binance's warning still prevents treating that as guaranteed live equivalence [40], but the practical gap could be smaller than assumed.

## 2. Objective: Selective Classification With Asymmetric TP and Close Payoffs

### 2.1 State, action, path, and execution variables

Let bar `i` begin at open price `O_i` and end at close price `C_i`. Let `X_i` contain only information available before the entry decision. The strategy chooses an action

`A_i(theta) in {-1, 0, +1}`,

where `-1` is short, `0` abstains, and `+1` is long. Define the selector

`S_i(theta) = 1[A_i(theta) != 0]`.

The play rate, or selective-classification coverage, is

`pi(theta) = P(S_i = 1)`.

This is the same mathematical structure used in selective classification: a classifier makes a prediction, a selector decides whether to accept it, coverage is the probability of acceptance, and selective risk is expected loss conditional on acceptance [14]. A common selector activates when a confidence score exceeds a threshold [14]. That analogy is useful, but trading requires richer payoffs than a correct-versus-incorrect label.

For a played bar, define the signed close return before cost:

`Z_i = A_i x (C_i / O_i - 1)`.

Define signed maximum favorable excursion from entry over the path:

`M_i = max over u in bar i of A_i x (P_i(u) / O_i - 1)`.

Let `t > 0` be the TP return threshold. A price-path touch is

`H_i(t) = 1[M_i >= t]`.

An actual executable TP fill is different:

`Q_i(t) = 1[the TP order executes at the modeled quantity and price]`.

Always `Q_i(t) <= H_i(t)` under an honest model. Equality requires assumptions about trigger mechanics, spread, available volume, queue, and latency. Bar data alone do not establish those assumptions. Research on realistic limit-order simulation explicitly distinguishes adverse and non-adverse executions and shows that optimistic front-of-queue assumptions can create too many fills and materially inflate performance [15].

Let `c_TP,i` be entry plus TP-exit cost and `c_C,i` entry plus force-close cost. Let `f_i` be signed funding paid or received. The realized net return on a played bar is

`R_i(theta,t) = Q_i(t) x (t - c_TP,i - f_i) + (1 - Q_i(t)) x (Z_i - c_C,i - f_i)`.

If both paths use the project's constant round-trip floor `c = 0.0006` and funding is zero, this reduces to

`R_i = Q_i(t) x (t - 0.0006) + (1 - Q_i(t)) x (Z_i - 0.0006)`.

Funding is zero only if the position is not open at the funding timestamp. Binance states that a position closed before funding time neither pays nor receives funding and that an account with no position has no funding liability. When funding applies, Binance defines funding amount as nominal position value times the funding rate, with nominal value based on mark price and contract size [41]. This means a bar-open to bar-close policy can usually avoid funding on non-boundary bars but must explicitly define execution relative to a funding timestamp on boundary bars.

### 2.2 The requested closed forms

A single terminal-return CDF `F_Z(z)` is not enough to price this policy because TP execution depends on the intrabar maximum and because the close distribution after a failed TP differs from the unconditional close distribution. The minimum sufficient object is a joint distribution over maximum favorable excursion, close return, and execution:

`F(m, z, q | X, S = 1)`.

Define the TP execution probability among played bars:

`q_t = P(Q_i(t) = 1 | S_i = 1)`.

Define the close-return CDF conditional on no TP execution:

`F_0,t(z) = P(Z_i <= z | Q_i(t) = 0, S_i = 1)`.

Define its mean:

`mu_0,t = E[Z_i | Q_i(t) = 0, S_i = 1] = integral z dF_0,t(z)`.

With constant cost `c` and no funding, conditional hit rate is

`h(t) = P(R_i > 0 | S_i = 1)`

`= q_t x 1[t > c] + (1 - q_t) x P(Z_i > c | Q_i(t) = 0, S_i = 1)`

`= q_t x 1[t > c] + (1 - q_t) x (1 - F_0,t(c))`.

The project's all-bar green rate is then

`G(t) = P(S_i = 1 and R_i > 0)`

`= pi x h(t)`

`= pi x {q_t x 1[t > c] + (1 - q_t) x [1 - F_0,t(c)]}`.

This is the formal version of the project's required decomposition:

`all-bar green rate = play rate x conditional hit rate`.

Expected net return conditional on playing is

`E[R_i | S_i = 1]`

`= q_t x (t - c) + (1 - q_t) x (mu_0,t - c)`

`= q_t x t + (1 - q_t) x mu_0,t - c`.

Expected net return per available bar is

`m(t) = E[S_i R_i] = pi x E[R_i | S_i = 1]`.

Expected additive daily return for one lane is

`D(t) = 96 x m(t)`.

If cost and funding differ by exit path, retain their conditional expectations:

`E[R | played] = q_t {t - E[c_TP + f | Q=1,S=1]} + (1-q_t){mu_0,t - E[c_C + f | Q=0,S=1]}`.

This expanded form is the one the optimizer should actually estimate. It exposes where a strategy can fake quality: inflated `q_t`, an unconditional rather than failed-TP close mean, omitted force-close spread, or funding averaged over bars where no position exists.

If `F` is instead defined as the CDF of the already simulated net realized return `R`, the formulas become simpler but less diagnostic:

`h = 1 - F_R(0 | S=1)`,

`G = pi x [1 - F_R(0 | S=1)]`,

`E[R | played] = integral r dF_R(r | S=1)`.

That representation is valid only after the path, fill, cost, and funding engine has produced `R`. It cannot be used to design that engine.

### 2.3 Why 100% green collapses into abstention

Let `s(X)` be a calibrated score and let the strategy play only when `s(X) >= gamma`. Then

`pi(gamma) = P(s(X) >= gamma)`.

As `gamma` rises, coverage is non-increasing. If the score ranks opportunities correctly, conditional hit rate `h(gamma)` should tend to rise. But all-bar green rate remains

`G(gamma) = pi(gamma) x h(gamma) <= pi(gamma)`.

In the limiting policy that plays nothing, `pi -> 0`. Conditional hit rate can become undefined or can appear as 100% on a tiny surviving sample, while `G -> 0` and expected money per day also approaches zero. Selective-classification theory explicitly frames the problem as reducing selective risk while retaining coverage, rather than maximizing accepted-set accuracy without a coverage constraint [14].

Apply the arithmetic to the supplied "five sure bars per day" example:

1. There are `96` available 15-minute bars per day.
2. The selector plays `5`.
3. Play rate is `pi = 5 / 96 = 0.0520833 = 5.20833%`.
4. If every play is green, conditional hit rate is `h = 5 / 5 = 100%`.
5. All-bar green rate is `G = pi x h = 5.20833% x 100% = 5.20833%`.

Calling that policy "100% green" is mathematically correct only for the conditional played set and economically misleading if presented without coverage. The project is therefore right to report both components.

Now apply the **64.4%** range statistic:

1. Nominal winnable fraction is `w = 0.644`.
2. Nominal winnable bars per day are `96 x 0.644 = 61.824`.
3. Over 400 days, nominal winnable observations are `38,400 x 0.644 = 24,729.6`.
4. Even a perfect classifier restricted to this set has `pi <= 0.644`.
5. Because `h <= 1`, all-bar green rate has `G = pi h <= 0.644`, before direction, path, fill, cost, and prediction errors.

The decimal expected count **24,729.6** is not a literal bar count; it is the product implied by the rounded 64.4% statistic. The true integer count should be stored in the tape summary.

There is an important counterexample. A bar with a **0.849%** full range can move 0.40% above the open and 0.449% below it. It does not offer a 0.6% long TP or a 0.6% short TP from the open. Conversely, a bar with range below 0.6% may still produce a green force-close if its signed close exceeds the **0.06%** cost. Therefore, `range >= 0.6%` is neither a necessary condition for any positive outcome nor a sufficient condition for a directional 0.6% TP. Average range also does not identify expected extractable return; a few large bars can raise the mean, and the strategy observes neither future direction nor future extrema at entry.

### 2.4 TP level does not have a universal monotonic relationship with green rate

It is tempting to say that lowering `t` always raises green rate. TP touch probability `P(M >= t)` is indeed non-increasing in `t`. But realized green rate also includes bars that miss TP and close above cost. Changing `t` changes which paths exit early, which paths enter the failed-TP distribution, and possibly execution quality. A lower TP may convert a later large winner into a small winner, increase hit rate, and reduce mean return. It may also avoid a later reversal and raise both. A higher TP may lower TP fills but leave some missed bars green at the close. Without the joint `F(M,Z,Q)`, no universal monotonic theorem exists for either `h(t)` or `E[R|played](t)`.

The reliable monotonic trade-off is instead between confidence selectivity and coverage: raising the acceptance threshold cannot increase the number of played observations. This distinction matters because an optimizer that is rewarded primarily for hit rate will tend to lower TP, tighten selection, or both. Those changes can produce a visually smooth equity curve while concentrating the entire economic outcome in rare force-close losses.

### 2.5 Recommended formal optimization

For candidate `theta` and TP `t`, define daily return from non-overlapping bars as

`R_day(theta,t) = sum over the day's 96 bars of S_i(theta) R_i(theta,t)`.

Define `LCB_95` as a dependence-aware one-sided 95% lower confidence bound and `ES_99` as expected shortfall in the worst 1% of daily outcomes. The recommended primary score is

`J(theta,t) = LCB_95(E[R_day]) - lambda_tail x UCB_95(ES_99(-R_day))`.

Subject to:

1. `pi(theta) >= 0.10` as a governance floor, unless the strategy is explicitly classified as a sparse satellite rather than the all-green lane.
2. Baseline round-trip cost at least `0.0006`, with separate realized-cost and stress reports.
3. No position intentionally survives the bar.
4. At least 10 of 11 frozen walk-forward folds positive.
5. Paired `t > 2.228` at 10 degrees of freedom.
6. Immediate neighboring configurations remain within 20% of the center's score.
7. PBO estimate at most 5%.
8. DSR or SPA passes its pre-registered threshold using the complete trial ledger.
9. Simulator outputs satisfy reconciled oracle and execution invariants.

The proposed **10%** play-rate floor is a governance recommendation, not a fact discovered in the tape. It is `9.6` plays per day on average, nearly double the admitted **5.208%** collapse example, while still allowing selection. The project can choose another floor, but it must be fixed before a sweep and reported beside hit rate. Green rate should be a secondary lexicographic criterion only after utility, coverage, and tail constraints pass.

**Decision-ready insight:** optimize the lower-bound contribution of each available bar to daily net PnL. Do not optimize the fraction of selected bars that finish green. The latter is a conditional statistic that the selector can improve merely by disappearing.

### Top three ways this section could be wrong

1. The range-based winnability rule may use a directional excursion from the open rather than full bar range, despite the prompt's wording. If so, the **64.4%** bound is more meaningful than the conservative interpretation above.
2. A market-if-touched TP could make `Q` nearly equal to `H` for $100 notional in liquid conditions. That still requires live trigger-to-fill measurements; it cannot be inferred from kline highs.
3. The proposed 10% coverage floor may exclude a legitimately valuable sparse strategy. That is why it is a governance classification rule, not a universal economic optimum.

## 3. Arithmetic: Cost, Oracle, Coverage, and the $50/Day Envelope

### 3.1 Exact cost arithmetic

The project's cost floor is:

`per-side cost = taker fee + slippage`

`= 0.02% + 0.01%`

`= 0.03%`.

There are two sides:

`round-trip cost = 2 x 0.03% = 0.06%`.

In decimal return units:

`0.06% = 0.0006`.

At $100 notional:

`cost per played bar = $100 x 0.0006 = $0.06`.

At all 96 bars per day:

`daily cost = 96 x $0.06 = $5.76`.

At the nominal 64.4% eligibility rate:

`plays/day = 96 x 0.644 = 61.824`,

`cost/day = 61.824 x $0.06 = $3.70944`.

At five plays per day:

`cost/day = 5 x $0.06 = $0.30`.

These are turnover charges embedded in the net target, not additional deductions from a target already described as net. Binance says market orders are taker trades [38], while actual maker/taker rates vary by VIP level [38]. The project's worst observed demo commission of **0.02% per side** is therefore a plausible internal floor input, but production accounting should use Binance's recorded commission income entries rather than infer fees from a schedule. The account income endpoint identifies commission as a separate income type with symbol, amount, time, and trade ID [39].

### 3.2 Gross edge needed to produce the honest target

For the low end, **0.02% net**:

`required gross = net + cost`

`= 0.02% + 0.06%`

`= 0.08%`.

Cost's share of gross is

`0.06% / 0.08% = 0.75 = 75.00%`.

For the high end, **0.05% net**:

`required gross = 0.05% + 0.06% = 0.11%`.

Cost's share is

`0.06% / 0.11% = 0.5454545 = 54.55%`.

This is why the five-minute families' reported death under **0.1% round-trip** costs matters. At **0.1%**, a strategy that grosses 0.08% loses 0.02%, and one that grosses 0.11% retains only 0.01%. That earlier result should not be generalized automatically from five to 15 minutes, but it demonstrates that a few basis points of execution error can reverse the sign of this target family.

### 3.3 The oracle inconsistency

There are 96 15-minute bars per day:

`24 hours/day x 60 minutes/hour / 15 minutes/bar = 96 bars/day`.

If **49.6% per day** is the additive sum of 96 per-bar returns, then:

`49.6% / 96 = 0.5166667% per bar`.

If **0.345%** is compounded every bar, then:

`daily multiplier = 1.00345^96`,

`daily return = (1.00345^96 - 1) x 100`,

`= 39.1845%`.

If **49.6%** is a compounded daily result, its constant geometric per-bar rate is:

`r = 1.496^(1/96) - 1`,

`r x 100 = approximately 0.42046% per bar`.

If one simply divides the daily figure by the stated per-bar figure:

`49.6 / 0.345 = 143.768 bar-equivalents`.

That exceeds 96. Possible explanations include more than one directional oracle action per bar, a different played-bar denominator, arithmetic versus compounded summaries, leverage, averaging across multiple lanes, or a transcription error. Until the report specifies which explanation applies, neither figure should be used as the sole simulator checksum.

There is a second literal conflict. The project states both an oracle bound of approximately **0.345% net per bar** and that any claim above approximately **0.3% per bar** is a simulator bug. Since `0.345 > 0.3`, the oracle itself violates the rounded rule. A safe invariant would distinguish:

- strategy promotion ceiling: for example, no feasible model above 0.300% net per available bar;
- hindsight oracle ceiling: 0.345% under a precisely named denominator;
- daily aggregate: 49.6% under a precisely named arithmetic or compounding convention.

The project also says real systems land around **2% of oracle**. Applied to **0.345%**, that is:

`0.345% x 0.02 = 0.0069% net per bar`.

Applied to **49.6% per day**, it is:

`49.6% x 0.02 = 0.992% per day`.

But the honest target **0.02%-0.05% net per played bar** is:

`0.02 / 0.345 = 0.057971 = 5.80% of the per-bar oracle`,

through

`0.05 / 0.345 = 0.144928 = 14.49% of the per-bar oracle`.

Thus "2% of oracle" and the target family describe different ratios unless one uses different denominators. This is not a reason to reject the target; it is a reason to stop using the 2% aphorism until its numerator and denominator are made identical.

### 3.4 The $50/day scale table

At $100 notional, the dollar expectation per winning-average play is:

- Low target: `$100 x 0.0002 = $0.02`.
- High target: `$100 x 0.0005 = $0.05`.

| Coverage scenario | Plays/day | PnL/day at 0.02% net | PnL/day at 0.05% net | Cost/day at 0.06% |
|---|---:|---:|---:|---:|
| Every 15m bar | 96.000 | $1.9200 | $4.8000 | $5.7600 |
| 64.4% nominal eligibility | 61.824 | $1.23648 | $3.09120 | $3.70944 |
| Five sure bars | 5.000 | $0.1000 | $0.2500 | $0.3000 |

To earn $50 with $100 plays at the low target:

`required plays = $50 / $0.02 = 2,500 plays/day`.

At the high target:

`required plays = $50 / $0.05 = 1,000 plays/day`.

One 15-minute lane supplies at most 96 opportunities. Therefore $50/day cannot come from iteration count or green-rate optimization at current notional.

Required notional if every bar is played:

Low target:

`N = $50 / (96 x 0.0002) = $2,604.1667 per play`.

High target:

`N = $50 / (96 x 0.0005) = $1,041.6667 per play`.

At 64.4% nominal coverage:

Low target:

`N = $50 / (61.824 x 0.0002) = $4,043.7360`.

High target:

`N = $50 / (61.824 x 0.0005) = $1,617.4944`.

At five plays:

Low target:

`N = $50 / (5 x 0.0002) = $50,000`.

High target:

`N = $50 / (5 x 0.0005) = $20,000`.

| Coverage scenario | Required notional at 0.02% net | Required notional at 0.05% net |
|---|---:|---:|
| 96 plays/day | $2,604.17 | $1,041.67 |
| 61.824 plays/day | $4,043.74 | $1,617.49 |
| 5 plays/day | $50,000.00 | $20,000.00 |

These figures assume linear scaling, constant slippage, no compounding within the day, no losing dispersion around the mean, no margin constraints, and unlimited execution capacity. None of those assumptions is proven by the kline tape. Demo performance is explicitly not a reliable predictor of live performance [40]. The numbers are feasibility arithmetic, not a forecast.

**Decision-ready insight:** the $50 target is primarily a sizing and capacity question. At $100, even the most optimistic 96-play implementation falls short by a factor of `50 / 4.80 = 10.4167` at the high edge and `50 / 1.92 = 26.0417` at the low edge. No amount of grid searching changes that identity.

### Top three ways this section could be wrong

1. The project may define $100 as margin rather than notional, with leverage creating larger exposure. The prompt explicitly says "$100 notional/bar," so leverage was not assumed.
2. Multiple simultaneous symbols or sub-lanes could supply more than 96 daily plays. The requested system is one CRVUSDT 15-minute lane, so portfolio expansion lies outside the demonstrated data.
3. The 49.6% oracle may use a documented denominator absent from the prompt. If so, reconciliation may resolve rather than invalidate it.

## 4. The Toxicity Floor: Fill Conditioning, Reversals, Close Jumps, and Funding

### 4.1 What adverse selection actually says

Classical passive-fill adverse selection is conditional. A resting buy at the best bid is especially likely to execute when sell pressure drives price downward; a resting sell at the best ask is especially likely when buy pressure drives price upward. A fill is therefore not a random sample of market states. In one limit-order model, the buy fill probability is one when the midprice moves down, while less than one in other states, so the expected post-fill midprice move conditional on a buy is negative [16]. Empirical work in that study reports drift after fills in the direction adverse to the newly acquired inventory and estimates a negative effect around half a tick in its setting [16].

For a passive market maker, this is toxic because it buys before further weakness and sells before further strength. For the proposed TP exit, the sign needs care. A long position posts a sell TP. If that ask fills during upward information, continued upward movement after the fill means the strategy exited too early. That is an opportunity cost, not a realized loss. If the price reverses immediately after the sell fill, the TP was beneficial. Therefore, the statement "TP fills easily are disproportionately bars that reverse after your fill" is not a general implication of market-making adverse selection. The market-making evidence supports fill conditioning, but not that exact reversal sign for an inventory-reducing TP.

The lane still has a toxicity floor from four mechanisms:

1. **Touch-to-fill optimism**: a kline high reaches the TP, but the order was behind queue volume and did not fill.
2. **Trigger-to-market slippage**: a market-if-touched trigger activates, but the executable price is below the nominal TP for a long or above it for a short.
3. **Selection conditioning**: the optimizer discovers feature states in which reconstructed TP touches are common, but those states also have worse failed-TP closes.
4. **Force-close crossing**: after a failed TP, the strategy submits a market exit precisely when volatility or imbalance is elevated, paying more than the fixed 0.01% slippage assumption.

Realistic limit-order simulations distinguish fills caused by price moving through the quote from fills that occur without an adverse move. A benchmark assumption that places every simulated order at the front of the queue generates too many favorable fills; adding queue and adverse-selection logic can make simulated strategies perform much worse [15]. This is directly relevant even if the final implementation uses market-if-touched orders, because the simulator must model the actual order type rather than equate high-touch with fill.

### 4.2 Why force-closing helps, and what it cannot cap

The no-carry rule removes exposure to price evolution after the designated close. That limits time-at-risk to approximately 15 minutes and prevents a missed TP from becoming an indefinite hold. It also makes bars naturally separable for bookkeeping and keeps most positions away from future funding events.

It does not impose a hard price-loss floor. Suppose the sampled close is `C_i`, but the exit market order reaches the engine after the final trade used to calculate that close. The actual fill can occur at a worse price associated with the next bar's first trades. Binance klines are open-time anchored [9], but the schema does not promise that a strategy can execute at the printed close. A backtest that exits exactly at `C_i` with information that the bar has already completed risks one-bar lookahead in execution.

A robust implementation should define one of two honest contracts:

- Submit sufficiently before the boundary, accepting that the trade is not literally at the final close and that remaining-bar movement is forgone.
- Submit at or after the boundary, price the exit from the next executable quote or trade, and attribute the position's final milliseconds to execution slippage rather than pretend the printed close was attainable.

The user asks what happens if one bar "gaps through the close." Crypto perps trade continuously, so this is not the same as an equity exchange's overnight reopening gap. It is an adjacent-trade discontinuity, spread expansion, latency interval, or liquidity hole. The current 1-minute kline sample cannot estimate the executable distribution over that interval. No credible CRVUSDT-specific boundary-gap distribution was found in the available evidence. It must remain unknown until reconstructed from trade or book data.

### 4.3 Ninety-nine greens plus one bad bar

Let each green have net return `g` and the one bad bar have net return `-L`. The 100-play cumulative additive return is

`R_100 = 99g - L`.

The mean per play is

`R_bar = (99g - L) / 100`.

For `g = 0.02%`:

`99g = 99 x 0.02% = 1.98%`.

Break-even loss:

`1.98% - L = 0`, so `L = 1.98%`.

For `g = 0.05%`:

`99g = 99 x 0.05% = 4.95%`.

Break-even loss is `L = 4.95%`.

| One bad-bar loss | Total after 99 x 0.02% greens | Mean/play | Total after 99 x 0.05% greens | Mean/play |
|---:|---:|---:|---:|---:|
| -1% | +0.98% | +0.0098% | +3.95% | +0.0395% |
| -2% | -0.02% | -0.0002% | +2.95% | +0.0295% |
| -5% | -3.02% | -0.0302% | -0.05% | -0.0005% |
| -10% | -8.02% | -0.0802% | -5.05% | -0.0505% |
| -20% | -18.02% | -0.1802% | -15.05% | -0.1505% |

This table shows why maximizing hit rate is unsafe. A policy can be 99% green and have negative expectation. The necessary loss bound is not "one red bar" but the distribution of force-close losses and execution shortfall. The proper diagnostics are maximum adverse excursion, failed-TP close return, trigger-to-fill slippage, close-to-fill slippage, and daily expected shortfall.

The table uses additive simple returns. At fixed notional per bar, additive arithmetic is the relevant first-order PnL identity. If notional compounds with equity, path ordering matters and a large loss creates an additional geometric drag.

### 4.4 Funding-boundary risk

Binance's default description says the interest-rate component is **0.03% daily**, or **0.01% per eight-hour interval**, but the actual funding rate includes market components and can change [41]. Funding amount equals nominal value times funding rate [41], and Binance's funding-history endpoint returns symbol, funding rate, funding time, and associated mark price [12]. Binance also states that closing before funding time avoids the payment or receipt [41].

For this lane, the backtest must use event-time logic:

`funding_i = position_notional_at_funding_time x funding_rate_i`.

Do not allocate an average daily funding charge equally over all bars. Most bars do not span a funding timestamp. A boundary bar may owe funding if the position remains open at the exact event time, and the amount is based on nominal value and the relevant mark price. Binance does not add a fee to the funding payment itself [41], but funding remains a transfer that can change the bar's sign.

The prompt asks about "funding compressions" and microstructure shifts during 2024-2026. The exchange can alter funding intervals for particular contracts, and Binance has announced dynamic interval changes for perpetual contracts [4]. That establishes mechanism risk, not a verified market-wide compression in CRV funding. No source in the gathered evidence quantifies a 2024-2026 CRVUSDT funding compression or a CRV funding-time jump distribution. Those claims must stay unknown rather than be filled with a market narrative.

### 4.5 Required toxicity audit

Each candidate should produce this decomposition by fold and by live month:

| Diagnostic | Definition | Failure signal |
|---|---|---|
| Touch rate | `P(H_t=1 | played)` | Informational only |
| Execution rate | `P(Q_t=1 | H_t=1, played)` | Falls below backtest assumption |
| TP success | `P(Q_t=1 | played)` | Drifts below certified range |
| Failed-TP close mean | `E[Z-c | Q_t=0, played]` | Turns more negative |
| Post-touch no-fill loss | Return after a touch that did not execute | Large left tail indicates queue optimism |
| Entry slippage | Fill versus decision-time executable mid/quote | EWMA above assumption |
| Close slippage | Force-close fill versus honest boundary reference | Tail exceeds stress model |
| MFE/MAE joint map | Favorable and adverse excursions by path | Same MFE with worsening MAE signals toxicity |
| Funding-event return | Net return for bars spanning funding | Sign or variance breaks baseline |

The key comparison is not TP bars versus all bars. It is executable TP fills, non-executed touches, no-touch force closes, and funding-boundary bars. Pooling them destroys the mechanism.

**Decision-ready insight:** retain the force-close rule because it limits duration and simplifies attribution, but stop describing it as a hard tail cap. Its tail is the executable boundary-price distribution, not the kline close. Also reject any general assertion that classical ask-fill adverse selection predicts post-TP reversal; the evidence supports conditional fills and simulation bias, not that sign claim.

### Top three ways this section could be wrong

1. The $100 order may be so small relative to CRV depth that queue and impact are negligible. Even then, latency and order-type mechanics remain, and size scaling toward $50/day can invalidate the small-order result.
2. Pessimistic 1-minute tie-breaking may materially overstate rather than understate losses if most same-minute TPs actually occur first. Trade-level timestamps can resolve this.
3. A production system may guarantee a market exit before the boundary and accept a different reference price, reducing close-jump risk. The current "at bar close" wording does not specify that protocol.

## 5. Overfit Budget: Effective Sample Size, Eleven Folds, Grid Capacity, and the Trial Ledger

### 5.1 Raw observations are not independent evidence

The sample contains **38,400** non-overlapping 15-minute timestamps, but non-overlap does not guarantee statistical independence. The project's prior direction result, **361/1111 versus 418/1111 with chi-square 2.78, not significant**, suggests that one particular direction contingency has little detectable dependence. It does not establish independence of returns, hit indicators, played observations, ranges, squared returns, or strategy residuals.

High-frequency Bitcoin evidence provides a useful counterpoint. Ten-minute raw returns show short-term negative autocorrelation associated with microstructure effects and then oscillate around zero over longer short lags [3]. Absolute returns retain significant dependence beyond 200 minutes, a signature of volatility clustering [3]. The same study finds heavy-tailed, non-Gaussian returns with estimated tail exponents around 3.95 and 4.04 in two periods [3]. CRV need not match Bitcoin, but this evidence makes an independence assumption for payoff magnitude indefensible without measurement.

For a stationary series `Y_i` with lag autocorrelations `rho_k`, a common finite-sample effective-size approximation is

`N_eff = N / [1 + 2 sum from k=1 to N-1 of (1 - k/N) rho_k]`.

For large `N`, this is often approximated by

`N_eff approximately N / [1 + 2 sum rho_k]`.

Effective-sample calculations must account for autocorrelation because the variance of an average depends on the full autocorrelation structure [11]. For an AR(1) illustration with lag-one correlation `rho`,

`N_eff approximately N x (1-rho)/(1+rho)`.

These scenarios are not estimates of CRV; they show sensitivity:

| Assumed AR(1) rho | Arithmetic | Approximate N_eff from 38,400 |
|---:|---|---:|
| 0.00 | `38,400 x 1/1` | 38,400 |
| 0.05 | `38,400 x 0.95/1.05` | 34,742.86 |
| 0.10 | `38,400 x 0.90/1.10` | 31,418.18 |
| 0.20 | `38,400 x 0.80/1.20` | 25,600.00 |
| 0.50 | `38,400 x 0.50/1.50` | 12,800.00 |

The build should calculate separate `N_eff` values for:

- the opportunity indicator `1[range >= 0.6%]`;
- the play indicator `S`;
- the conditional green indicator among played bars;
- net return `S R` per available bar;
- net return `R` per played bar;
- absolute and squared returns;
- daily aggregated returns.

A strategy playing five bars per day has only `5 x 400 = 2,000` raw played observations. Dividing across 11 folds gives

`2,000 / 11 = 181.818` raw plays per fold.

At the nominal 64.4% candidate share:

`38,400 x 0.644 / 11 = 2,248.145` nominal eligible bars per fold.

At all bars:

`38,400 / 11 = 3,490.909` observations per fold.

The sparse policy therefore has almost 20 times fewer observations per fold than the all-bar raw count suggests. Volatility clustering can reduce the information further.

### 5.2 Exact strength of the 10-of-11 sign gate

Under a null in which each fold is independently positive with probability 0.5, let `X ~ Binomial(11, 0.5)`. Then

`P(X >= 10) = P(X=10) + P(X=11)`

`= [C(11,10) + C(11,11)] x 0.5^11`

`= (11 + 1) / 2,048`

`= 12 / 2,048`

`= 0.005859375`

`= 0.5859375%`.

Thus **10/11** is much stricter than a one-sided 5% sign test if the fold signs are independent. For comparison, nine or more positives gives

`P(X >= 9) = [C(11,9)+C(11,10)+C(11,11)]/2,048`

`= (55+11+1)/2,048`

`= 67/2,048`

`= 0.0327148`

`= 3.27148%`.

The caveat is crucial: walk-forward folds share a strategy-development history, can share overlapping training data, and can experience the same volatility regime. Their signs are not automatically independent coin flips. The exact binomial calculation is therefore a reference strength, not a complete false-discovery probability.

The paired threshold `t > 2.228` at 10 degrees of freedom corresponds to the familiar two-sided 5% critical magnitude, or an upper-tail probability near 2.5% for a pre-specified positive direction. It tests the mean fold difference scaled by fold dispersion. It does not protect against choosing the candidate after examining many alternatives, and it can be distorted if fold differences are serially dependent or heavily non-normal.

The 20% neighbor plateau asks a different question: does performance persist under nearby parameters, or is the winner a needle? It is useful robustness evidence but has no universal p-value. If neighbors are inspected after the winner is selected and a favorable neighborhood definition is chosen afterward, the plateau itself becomes another optimized statistic.

### 5.3 Deriving the independent grid cap

Let the single-candidate false pass probability for the 10-of-11 sign gate be

`p = 0.005859375`.

For `M` independent candidate hypotheses, the probability that at least one passes by chance is

`FWER(M) = 1 - (1-p)^M`.

Require `FWER(M) <= 0.05`:

`1 - (1-p)^M <= 0.05`,

`(1-p)^M >= 0.95`,

`M ln(1-p) >= ln(0.95)`.

Because `ln(1-p)` is negative,

`M <= ln(0.95) / ln(1-p)`

`= ln(0.95) / ln(0.994140625)`

`= approximately 8.728`.

The largest integer is **8 independent candidates**.

Check the boundary:

For `M=8`:

`FWER = 1 - 0.994140625^8`

`= approximately 0.045925`

`= 4.5925%`.

For `M=9`:

`FWER = 1 - 0.994140625^9`

`= approximately 0.051515`

`= 5.1515%`.

For `M=100`:

`FWER = 1 - 0.994140625^100`

`= approximately 44.44%`.

For `M=1,000`:

`FWER = 1 - 0.994140625^1000`

`= approximately 99.72%`.

At **14,408** independent looks, the chance is effectively 100%. The actual old trials were surely correlated, so 14,408 is not the DSR independent-trial count. But correlation does not license pretending there was one trial. It creates an estimation problem that can be solved only with the candidate-return matrix.

The paired `t` gate by itself is even less permissive. If the pre-specified positive-tail false pass probability is 0.025, then

`M <= ln(0.95) / ln(0.975)`

`= approximately 2.026`.

So only **2 independent candidates** keep that gate's family-wise positive false-pass probability below 5% if used alone. The combined pipeline is not obtained by multiplying `0.005859 x 0.025`, because sign and t statistics use the same fold outcomes and are strongly dependent. Plateau, PBO, DSR, and SPA are also dependent selection controls, not independent lottery tickets whose p-values can simply be multiplied.

The recommended operational cap is therefore:

- **8 pre-registered independent candidate centers per promotion cycle**.
- Up to a fixed `3 x 3` local plateau around each center, or **72 total evaluated cells**, only if the eight centers are specified before results and neighbors are strictly diagnostic.
- If any neighbor can replace the center as the promoted winner, it is a contestant and must enter the trial family or effective independent-trial calculation.
- Feature families, label variants, cost variants, directional variants, TP variants, and data filters count as trials when results influence selection, even if code calls them "diagnostics."

This cap follows the sign gate and 5% family-wise budget. It is a governance rule, not a theorem that 72 correlated cells are always safe. DSR should still estimate the effective independent trial count from the trial correlation structure.

### 5.4 PBO, DSR, Reality Check, and SPA have different jobs

PBO starts with a synchronized `T x N` matrix of performance outcomes for `N` strategy configurations over `T` observations. It partitions observations into an even number of groups, creates complementary in-sample and out-of-sample combinations, selects the in-sample winner, and records that winner's rank out of sample [17]. The logit of the relative OOS rank is negative when the selected in-sample winner falls below the OOS median; PBO estimates the frequency of that event [17]. It asks whether the search procedure tends to select configurations that disappoint out of sample.

DSR asks whether an observed Sharpe exceeds the expected maximum created by multiple trials, after considering sample length and non-normal returns. Its statistic uses the observed Sharpe, a benchmark Sharpe based on the expected maximum across trials, sample length, skewness, and kurtosis [18]. The method also requires the variance of tested Sharpe ratios and the number of independent trials [18]. The underlying literature emphasizes that DSR is a probabilistic Sharpe calculation with a multiplicity-adjusted rejection threshold [18].

White's Reality Check defines performance differentials between each candidate and a benchmark and evaluates the maximum candidate statistic under a null that none outperforms [5]. Its bootstrap preserves dependence through blocks or a stationary bootstrap rather than shuffling observations independently [5]. Hansen's SPA similarly tests the null that all expected excess-performance differentials are non-positive, studentizes the maximum, and uses recentering and a stationary bootstrap to obtain the p-value [37].

These methods are complementary:

| Control | Primary question | Minimum indispensable data |
|---|---|---|
| 10/11 sign gate | Is fold direction consistently positive? | Frozen fold outcomes |
| Paired t | Is mean fold improvement large relative to fold variation? | Paired fold differences |
| Plateau | Is the winner locally stable? | Predefined neighbor results |
| PBO | Does in-sample selection produce below-median OOS ranks? | Full candidate x observation matrix and split definitions |
| DSR | Is Sharpe exceptional after multiplicity and non-normality? | All trial Sharpes, moments, T, and independent-trial estimate |
| Reality Check | Does the best candidate beat the benchmark after snooping? | Candidate-benchmark differential time series and bootstrap plan |
| SPA | Does any candidate have positive expected excess performance? | Studentized differential series, recentering rule, bootstrap plan |

No single method rescues an undocumented search. White notes that repeatedly reusing data creates data-snooping bias [5]. SPA's standard formulation also does not automatically accommodate every recursively re-estimated model, so the re-estimation protocol must match the test design [37].

### 5.5 Exact trial-ledger fields

To make DSR, PBO, Reality Check, and SPA reproducible from birth, record one immutable row per attempted configuration and one aligned return vector per row. The minimum fields are:

**Identity and chronology**

- `trial_id`, `parent_trial_id`, timestamp, researcher/process identity.
- Code commit, dependency/environment version, random seed.
- Pre-registered, exploratory, diagnostic, or post-selection status.
- Reason for creation and what earlier result motivated it.

**Data lineage**

- Data snapshot hash, symbol, venue, contract, sample start and end.
- Bar interval, open-time anchoring, timezone, missing-bar treatment.
- Raw trade/kline source and correction version.
- Training, validation, and test indices; purge or embargo definitions.

**Signal and action**

- Exact feature names, transformations, lags, normalization windows.
- Label definition and information-availability timestamp.
- Long, short, or both; abstention rule; confidence threshold.
- TP, force-close, stop, sizing, and no-carry mechanics.

**Execution and cost**

- Entry order type and reference price.
- TP order type, trigger, queue/fill model, partial-fill treatment.
- Close order protocol and executable reference.
- Maker/taker fees by side, slippage model, spread, impact, funding.
- Within-minute tie rule and any latency assumption.

**Per-observation output**

- Available-bar timestamp, play indicator, direction, decision score.
- Entry, TP touch, TP execution, exit reason, exit price.
- Gross return, each cost component, funding, net return.
- MFE, MAE, failed-TP close return, and daily grouping key.

**Evaluation output**

- Per-fold play rate, hit rate, all-bar green rate, mean net, variance, Sharpe, expected shortfall, maximum drawdown.
- Aggregate sample length, mean, standard deviation, skewness, kurtosis, observed Sharpe.
- Benchmark series and candidate-minus-benchmark differential.
- Neighbor definitions and plateau values.
- Candidate family, full set of contemporaneous trials, return correlations, effective independent-trial estimate.
- PBO partitions, each in-sample winner, complementary OOS rank, relative rank, and logit.
- Bootstrap type, block or stationary-bootstrap parameter, repetitions, seed, recentering rule, and p-value.
- Promotion decision, decision date, and immutable reason.

### 5.6 Can 14,408 old looks be repaired retroactively?

Only partially. If the repository can reconstruct every attempted configuration, its exact aligned return series, the data version visible at the time, and the chronology of adaptive decisions, then the ledger can be rebuilt. DSR can estimate trial-Sharpe variance and effective independent count; PBO can reconstruct selection ranks; Reality Check and SPA can rebuild performance differentials.

If only the winning summaries remain, DSR is not retrospectively computable in a defensible way. The missing losers determine both multiplicity and the variance across trials. If candidate return vectors are missing, their correlation structure and effective number are unknowable. If adaptive chronology is missing, one cannot distinguish a pre-specified test from a feature invented after observing a failure.

The minimum honest retroactive discipline is:

1. Inventory every recoverable parameter file, log, commit, notebook, and artifact.
2. Re-run only configurations whose exact code and data can be reproduced.
3. Mark reconstructed versus contemporaneously logged fields.
4. Calculate sensitivity over plausible independent-trial counts, including the conservative raw upper bound of 14,408.
5. Never label the result confirmatory, because reconstruction itself used knowledge of the research history.
6. Freeze the old lane and require a new untouched forward sample for any promotion claim.

**Decision-ready insight:** **8** is the maximum number of independent candidate centers justified by the project's own 10-of-11 sign rule under a 5% family-wise budget. The old **14,408** looks cannot be made clean by adding one spreadsheet column now. Search history is part of the statistical sample.

### Top three ways this section could be wrong

1. The fold signs may be negatively dependent, making the independent-binomial calculation conservative, or positively dependent, making it anti-conservative. Their joint dependence must be measured or block-resampled.
2. Thousands of raw parameter cells may collapse to far fewer than eight effective independent strategies. That can be recognized only from full return-vector correlations and does not excuse unlogged adaptive search.
3. `N_eff` can be larger or smaller than the AR(1) examples because real autocorrelation changes sign across lags. The table is a sensitivity illustration, not a CRV estimate.

## 6. Regime Rot: Metrics That Say Retire the Policy Now

### 6.1 Monitor three processes, not one headline hit rate

The policy can decay because opportunities disappear, because classification worsens, or because execution costs rise. A single green-rate line conflates all three. Maintain separate streams:

1. **Opportunity stream**: `W_i = 1[the predefined directional winnability condition holds]`. If the project retains full range as the condition, baseline `p_W,0 = 0.644`.
2. **Policy stream**: `Y_j = 1[net return of played trade j > 0]`, indexed by plays. Its baseline must be the frozen walk-forward hit rate, not 64.4%.
3. **Economic stream**: net return per available bar `S_i R_i`, realized round-trip cost, and daily tail loss.

A decline in `W` says the market no longer supplies the same physical movement. Stable `W` with falling `Y` says selection or execution has weakened. Stable `Y` with negative net return says loss severity or cost has worsened. This is why a policy can remain visually "green" while becoming unprofitable.

### 6.2 Lower-sided Bernoulli CUSUM

For a Bernoulli observation `x in {0,1}`, frozen in-control success probability `p0`, and material degraded probability `p1 < p0`, the log-likelihood increment favoring degradation is

`z(x) = x ln(p1/p0) + (1-x) ln[(1-p1)/(1-p0)]`.

The one-sided recursion is

`C_n = max(0, C_(n-1) + z(x_n))`.

Signal when

`C_n >= h`.

Bernoulli CUSUM design explicitly specifies an in-control success or defect probability and one or more out-of-control alternatives, then accumulates a recursive statistic until a control limit is crossed [30]. If the binary observations are autocorrelated, a Markov or otherwise dependence-aware CUSUM is required rather than using independent Bernoulli calibration [30].

For an interpretable initial threshold, set

`h = ln(100) = 4.60517`,

which corresponds to accumulated likelihood odds of about 100:1 for the specified degraded model versus baseline. This is a design heuristic, not a guaranteed 1% false-alarm probability under repeated looks. Calibrate the actual average run length and false-alarm rate by stationary or moving-block bootstrap from the frozen baseline.

### 6.3 Early-warning lead-time arithmetic

For an ideal independent stream generated at the degraded probability `p1`, the expected log-likelihood growth per observation equals the Bernoulli Kullback-Leibler divergence

`D(p1 || p0) = p1 ln(p1/p0) + (1-p1) ln[(1-p1)/(1-p0)]`.

An idealized detection delay is approximately

`delay = h / D(p1 || p0)`.

Use the project opportunity baseline `p0 = 0.644`.

For a 5 percentage-point decline, `p1 = 0.594`:

`D = 0.594 ln(0.594/0.644) + 0.406 ln(0.406/0.356)`

`= approximately 0.00535078`.

`delay = 4.60517 / 0.00535078`

`= approximately 860.65 observed bars`.

At 96 opportunity observations per day:

`860.65 / 96 = 8.965 days`.

If the same information rate applied only to five played trades per day:

`860.65 / 5 = 172.13 days`.

For a 10 percentage-point decline, `p1 = 0.544`:

`D = 0.544 ln(0.544/0.644) + 0.456 ln(0.456/0.356)`

`= approximately 0.0210886`.

`delay = 4.60517 / 0.0210886`

`= approximately 218.37 observations`.

At 96 observations/day:

`218.37 / 96 = 2.275 days`.

At five plays/day:

`218.37 / 5 = 43.67 days`.

| Degradation from 64.4% | KL information/observation | Ideal bars to h=4.605 | At 96/day | At 5 plays/day |
|---|---:|---:|---:|---:|
| To 59.4% | 0.00535078 | 860.65 | 8.97 days | 172.13 days |
| To 54.4% | 0.0210886 | 218.37 | 2.27 days | 43.67 days |

These are not promised lead times. They assume independent observations, an immediate permanent shift, exact `p0` and `p1`, and no reset complications. Volatility clustering can lengthen or destabilize them. They nevertheless expose an unavoidable fact: a five-play-per-day policy cannot detect moderate hit-rate decay quickly from hits alone. Opportunity and execution streams observed every bar can warn sooner.

### 6.4 EWMA for net return and cost

For observation `y_n`, an EWMA is

`E_n = lambda y_n + (1-lambda) E_(n-1)`.

Under independent observations with variance `sigma^2`, its long-run variance is

`Var(E) = [lambda/(2-lambda)] sigma^2` [28].

Choose `lambda = 0.20` as the initial project standard. Then

`lambda/(2-lambda) = 0.20/1.80 = 0.111111`,

so

`SD(E) = sigma sqrt(0.111111) = sigma/3`.

Traditional references often choose lambda around 0.2-0.3, although the exact value remains a design choice [28]. Build three EWMAs:

- net return per available bar;
- net return per played bar;
- realized round-trip cost per played bar.

Use dependence-aware, block-bootstrap control limits rather than assuming the raw `sigma/3` formula is exact. Initialize only from a representative frozen baseline; EWMA limits are not meaningful if the baseline itself mixes development and deployment regimes [28].

### 6.5 Exact pause and retirement policy

**Immediate hard stop, before statistical confirmation:**

- Any position survives beyond the permitted bar because of system failure.
- An exit is priced at the printed close when the order was submitted after that price became known.
- A claimed strategy return breaches the reconciled oracle invariant.
- Missing or duplicate klines, timestamp misalignment, funding misallocation, or an impossible fill is detected.
- Realized loss exceeds the pre-funded operational loss limit or margin safety rule.

**Immediate research pause:**

- Round-trip cost EWMA exceeds **0.06%** for three consecutive daily batches.
- Rolling PBO exceeds **5%**.
- Fewer than **10 of 11** current frozen walk-forward folds are positive.
- Paired t falls to `<= 2.228`.
- Any required local neighbor falls more than **20%** below the center under the predefined plateau metric.
- DSR or SPA falls below the pre-registered 95% evidence threshold.
- Lower-success CUSUM crosses `h = 4.605`, after block-bootstrap calibration confirms the desired false-alarm run length.

**Retire or redesign, rather than automatically retune:**

- Two consecutive monthly frozen re-certifications fail any promotion gate.
- The 99% upper confidence bound for expected net return per available bar is `<= 0` over the designated retirement window.
- The force-close expected-shortfall limit is breached twice in a rolling quarter.
- Execution-rate or close-slippage drift explains the failure and cannot be corrected without changing the certified strategy.
- A strategy is repeatedly rescued only by changing feature, threshold, TP, or sample window. That is a new candidate and must re-enter the eight-hypothesis budget.

"Retire now" cannot mean wait for all eleven folds to accumulate another full history. The hard-stop and CUSUM layers act sequentially. The fold and PBO layers determine whether a paused policy can return.

### 6.6 Crowding and microstructure shift evidence

Cross-market evidence shows that published return predictors weaken outside their original samples and weaken further after publication. A study of 97 stock-return predictors reports average returns **26% lower out of sample** and **58% lower after publication**, with an estimated **32%** publication effect associated with trading [2]. Those are equity anomalies rather than this CRV lane, but they support treating crowding and learning as mechanisms that can erode a discovered edge.

High-frequency cryptocurrency structure is also regime dependent. Ten-minute Bitcoin evidence finds an abrupt volatility break and materially different volatility behavior across periods [3]. Another Binance study using five cryptocurrencies and one-minute observations from 2021 to 2023 reports only modest directional classification AUCs around **0.54-0.61**, with Roll and VPIN-type microstructure measures among important features [21]. These findings do not establish what changed in CRV during 2024-2026. They do establish that microstructure signal strength is modest and regime-sensitive enough that a permanent parameter assumption is unsafe.

**Decision-ready insight:** opportunity drift can be detected in days because every bar contributes an observation; policy hit drift may take months at five plays/day. Therefore, a sparse all-green policy needs execution and opportunity sentinels in addition to its own realized wins.

### Top three ways this section could be wrong

1. The proposed `h=4.605` threshold may have an unacceptable false-alarm rate under CRV dependence. It must be calibrated, not installed as a universal chart constant.
2. A gradual drift or recurring regime can evade a CUSUM tuned to a permanent 5- or 10-point step. Parallel alternatives and change-point diagnostics may be needed.
3. Monthly re-certification may be too slow in a sharp break and too noisy in a sparse strategy. Hard execution stops and daily opportunity monitoring are intended to cover the first problem, but the cadence remains a governance choice.

## 7. The Iteration Question: What Nightly Re-Sweeps Can and Cannot Learn

### 7.1 A computation is not a new observation

Suppose the optimizer evaluates 100,000 parameter combinations tonight on the same 38,400 bars. It has created 100,000 dependent statistics, not 100,000 experiments. White's data-snooping framework was designed for exactly this situation: the best observed model is selected from many candidate-benchmark differentials, so its apparent superiority must be evaluated against the maximum generated by the entire search [5]. DSR makes the same point through the expected maximum Sharpe across independent trials [18].

A nightly sweep can improve software coverage, locate sensitivity, or implement a pre-specified estimator. It cannot increase the historical sample's time span, add a new volatility regime, observe live queue behavior, or repair information leakage. The data grow by only 96 new 15-minute bars per day:

- One night: `96` new raw bars, or `96 / 38,400 = 0.25%` sample growth.
- One week: `672` bars, or `1.75%` growth.
- Thirty days: `2,880` bars, or `7.50%` growth.
- Ninety days: `8,640` bars, or `22.50%` growth.

At five plays/day, thirty days add only **150 played observations**. A hundred thousand sweep iterations over those 150 new plays remain 150 new plays.

### 7.2 Three distinct kinds of nightly activity

**Monitoring** applies a frozen policy to new data and updates CUSUM, EWMA, cost, fill, and risk statistics. This is the cleanest activity because it does not alter the contestant.

**Pre-specified re-estimation** updates model coefficients or normalizers according to a rule fixed before seeing the new outcomes. Examples include a rolling training window of fixed length or a scheduled monthly refit. This can be statistically legitimate, but the entire recursive procedure is the candidate. Its backtest must reproduce every historical refit using only then-available data. SPA does not automatically cover arbitrary recursive parameter estimation, so the resampling and test design must match the procedure [37].

**Adaptive discovery** changes features, thresholds, TPs, windows, costs, labels, or objectives in response to results. That is a new trial. Calling it "maintenance" does not remove its multiplicity. It belongs in the eight-candidate budget and needs a new forward certification period.

### 7.3 Parameter drift versus regime rot

Parameter drift is a change in the best setting within a mechanism that remains valid. Regime rot is failure of the mechanism itself. Nightly sweeping can confuse the two. If the best TP moves from 0.60% to 0.55% while the neighborhood remains broad, costs remain stable, and new OOS utility stays positive, a scheduled refit may be reasonable. If the best cell jumps across the grid, the plateau disappears, and every old candidate turns negative, the optimizer is fitting noise or chasing a new regime.

Use a parameter-stability table:

| Pattern | Interpretation | Action |
|---|---|---|
| Center drifts slowly inside same plateau | Possible parameter drift | Allow only pre-specified refit |
| Center jumps but old and new plateaus overlap | Ambiguous | Pause, collect forward data |
| New isolated spike replaces broad old plateau | Likely selection noise | Reject |
| All neighbors and old center deteriorate | Regime rot or execution change | Retire mechanism pending diagnosis |
| Hit rate stable, net falls | Loss severity or cost shift | Investigate force-close and fills |
| Opportunity stable, play rate collapses | Score calibration or threshold drift | Recalibrate only under frozen protocol |

The criterion is not whether a new parameter looks better. It is whether a pre-specified adaptation rule preserves out-of-sample utility without spending an undeclared trial.

### 7.4 What months of honest iteration can achieve

After one month, the project can improve estimates of realized cost, close slippage, and operational error frequency. It cannot obtain many observations of rare 1% daily-tail events. After several months, it can compare frozen candidate cohorts across changing volatility, but a five-play policy still accumulates slowly. After a year, approximately 35,040 new bars arrive, nearly the current raw sample, but they represent only one additional calendar year and may still lack some regimes.

An honest program over months should therefore run two clocks:

- **Production clock**: one frozen champion, or no champion, monitored continuously.
- **Research clock**: at most eight pre-registered challengers per promotion cycle, evaluated on common new data without replacing failures mid-cycle.

At cycle end, all candidates, including failures, remain in the ledger. The next cycle may contain new ideas, but its evidence begins after their definitions freeze. This prevents hundreds of nightly losers from vanishing while one winner is advertised as a single test.

### 7.5 What the sweep can never establish from these data alone

No amount of resampling can establish:

- live fill probability from kline touches;
- scale capacity from $100 demo orders;
- a CRV boundary-gap distribution absent tick-level execution records;
- robustness to regimes not present in the 400 days;
- causal persistence of the feature mechanism;
- a $50/day expectation at larger notional;
- an independent confirmation sample after the same data influenced model design.

Bootstrap methods can approximate sampling uncertainty under dependence and stationarity assumptions, but White explicitly discusses mixing and stationarity limitations [5]. Resampling the same regime is not observation of a new regime.

**Decision-ready insight:** thousands to hundreds of thousands of iterations are useful for engineering verification and fixed-procedure sensitivity maps. They are harmful when they create contestants faster than genuinely new evidence arrives. Put a hard rate limit on hypotheses, not on CPU jobs.

### Top three ways this section could be wrong

1. A strongly regularized hierarchical search could share information across many raw cells and have far fewer effective degrees of freedom than its cell count. It still needs a pre-specified model and full ledger.
2. Rapid adaptive methods can outperform frozen rules in genuinely changing markets. Their adaptation law must itself be tested as one recursive strategy rather than justified by each night's best hindsight setting.
3. New order-book data may deliver far more informational value per day than 96 bar outcomes. That would improve execution estimation, though not necessarily directional effective sample size.

## 8. Case Studies: Re-Certification, Apparent Survival, and Silent Decay

### 8.1 Sullivan, Timmermann, and White: a century of strength that did not survive the later holdout

A canonical technical-rule study expanded a small set of familiar rules into **7,846** variants and evaluated long histories with a bootstrap reality check [36]. In the long historical sample, the best rule showed a reported annualized return of **17.17%** and a Sharpe around **0.82**, with strong in-sample reality-check evidence [36]. That looks like durable survival.

The later 1987-1996 period changed the conclusion. The best hindsight rule in that period had **14.41%** return but weak reality-check significance, while the rule selected through 1986 produced only about **2.8%** in the later period with an insignificant result [36]. The authors' broader conclusion was that historical technical-rule evidence did not translate into significant superiority in the later out-of-sample period [36].

For the CRV grid, the mechanism is selection across many correlated rules. A long backtest and a smooth parameter family can coexist with failure after the selection date. The implication is not that all technical signals die. It is that the champion's post-selection behavior is the evidence that matters. Recommendation: preserve one forward holdout that no nightly sweep can enter, and use Reality Check or SPA on the complete eight-candidate cohort.

### 8.2 McLean and Pontiff: publication as a measurable decay event

McLean and Pontiff assembled **97** predictors from **79** studies and separated original-sample, out-of-sample but pre-publication, and post-publication returns [2]. They report returns roughly **26% lower out of sample** and **58% lower after publication**, attributing an estimated **32%** reduction to publication-informed trading [2]. Their average monthly figures declined from about **0.582%** in sample to **0.402%** out of sample before publication and **0.264%** after publication [2].

This is not a crypto-perp case and does not prove CRV crowding. It provides a clean mechanism: a signal can decay because its discovery was partly sampling error and because trading capital responds to its dissemination. The corresponding internal "publication" event for this project may be deployment itself. Once the policy interacts with a thin market at larger size, fill and impact can change even if the underlying pattern persists.

Recommendation: stamp three eras in the ledger: pre-selection history, frozen shadow deployment, and funded deployment. Never pool them without era indicators. A policy that passes on the first two but decays only after sizing has a capacity problem; one that decays before funding has a statistical or regime problem.

### 8.3 Currency technical rules: an edge that faded toward zero

Evidence on technical trading in currency markets reports that average Sharpe fell from about **0.66 in sample to 0.06 out of sample**, with modest transaction costs sufficient to eliminate much of the residual result [20]. Separate adaptive-markets evidence reports that moving-average and filter-rule profitability present in earlier decades largely disappeared by the mid-1990s, with other rules also declining, a pattern interpreted through the Adaptive Markets Hypothesis [35].

The named framework matters. The Adaptive Markets Hypothesis treats efficiency as changing with competition, participants, and environment rather than as a permanent binary property. For this lane, it predicts that a broad plateau can migrate or vanish as volatility, fees, participant composition, and exchange rules change. It does not justify chasing the latest winner; it justifies scheduled re-certification and the willingness to retire.

Recommendation: retain a mechanism only while its frozen candidates pass under current costs. Do not preserve a beloved feature by repeatedly changing windows. The prompt's raw OFI, Williams %R, and five-minute failures are exactly the kinds of tombstones an adaptive program should keep visible.

### 8.4 A 12-year intraday pattern: persistence is not the same as live survival

A KOSPI 200 study uses one-minute data from **January 2004 through June 2016**, covering **3,087 trading days** and more than **1.1 million observations** [22]. It reports that the first 30 minutes helped predict the last 30 minutes and constructs a timing strategy [22]. Reported joint-strategy performance exceeded an always-long benchmark in its sample, but the strategy was exposed only a fraction of the time and transaction spreads materially affect implementation [22].

This is evidence that some intraday structure can remain visible over many years. It is not evidence that a production strategy survived through continuous independent re-certification, because a long retrospective sample can still contain a final model chosen with hindsight. It also concerns a scheduled equity index market with opening and closing periods, not a continuous crypto perpetual.

The lesson is methodological: long span helps, mechanism-specific market structure matters, and costs must be embedded. The CRV lane has 400 days, not 12 years. It should not borrow the KOSPI persistence claim, but it can borrow the discipline of specifying an economically interpretable timing relation and testing after costs.

### 8.5 Crypto intraday predictability: real structure with changing conditions

Published crypto evidence reports both intraday momentum and reversal, with patterns changing around large jumps, FOMC announcements, liquidity, and the COVID period [42]. Another technical-rule study examined **14,919** rules across several classes and found significant predictability and profitability in its sample [43]. The large rule count is itself a warning: the more variants examined, the more essential multiplicity correction and truly later testing become.

This case cuts both ways. It rejects the claim that intraday crypto returns are necessarily unpredictable. It also rejects the claim that one discovered relation should be expected to persist without regime controls. Recommendation: allow new CRV hypotheses only when they state a path mechanism, cost channel, and expected failure regime. A generic indicator sweep is not a mechanism.

### 8.6 No verified example meets the strongest requested standard

The available evidence contains long historical studies, post-publication decay, formal re-testing, and changing high-frequency effects. It does not establish a named live intraday system that survived for years specifically because it ran thousands of nightly parameter sweeps and repeatedly passed an untouched certification protocol. Claiming such an example would exceed the sources.

That absence is itself informative. Published backtests tend to document the final method, not every failed nightly trial, production outage, and retirement decision. The CRV build can exceed the literature's auditability by preserving its complete ledger from birth.

**Decision-ready insight:** the best documented contrast is not "adaptive survivor versus static loser." It is "historically convincing winner versus genuinely later disappointment." Re-certification helps only when later data remain insulated from the search that created the candidate.

### Top three ways this section could be wrong

1. The cited markets differ materially from CRV perpetuals in trading hours, participant mix, and execution. They support methodology and failure mechanisms, not a CRV effect size.
2. Publication decay may reflect changing risk exposures rather than crowding alone. The cited study separates components statistically, but causal attribution remains imperfect [2].
3. Proprietary firms may operate long-lived re-certified systems that are never published. The conclusion is limited to publicly verifiable evidence.

## 9. Synthesis: Coverage, Toxicity, Multiplicity, and Time Horizon

The all-green problem contains four optimization layers that cannot be collapsed into one metric.

| Dimension | Coverage layer | Execution/toxicity layer | Statistical-selection layer | Regime layer |
|---|---|---|---|---|
| Core question | When should the system play? | What return is executable after the decision? | Was the candidate selected by luck? | Does the certified mechanism still operate? |
| Main variable | `pi = P(play)` | `F(M,Z,Q,c,f)` | Trial family and fold outcomes | Time-varying opportunity, hit, cost, and loss |
| Failure if ignored | 100% conditional green at near-zero play | High-touch fantasy, queue error, close slippage | Lucky winner from a huge grid | Stale policy kept alive by old averages |
| Primary control | Coverage floor and all-bar utility | Trade/book reconstruction and realized cost | 8-center cap, 10/11, t, plateau, PBO, DSR/SPA | CUSUM, EWMA, frozen monthly certification |
| Evidence horizon | Every available bar | Every order and funding event | Complete research history | Genuinely new forward time |
| Trade-off | Accuracy versus participation | Fill probability versus price/tail | Exploration versus false discovery | Adaptation versus repeated snooping |

The first non-obvious tension is that the supplied **64.4%** winnable fraction is simultaneously optimistic and insufficient. It is optimistic because high-low range is not directional executable MFE. It is insufficient because even perfect identification of 61.824 nominal opportunities per day does not determine expected return: failed-TP losses and costs can dominate. The average **0.849%** range is therefore a movement-budget statistic, not an edge statistic.

The second tension is that adverse selection has different signs for entry inventory and exit inventory. A passive market maker's ask fill before further price strength is adverse because the seller loses upside [16]. For a pre-existing long taking profit, that same continuation does not make the realized trade red. The build should borrow the literature's conditional-fill discipline without copying its PnL interpretation blindly. The dominant threat is optimistic execution and the loss distribution of non-fills.

The third tension is between raw data volume and effective decision evidence. **38,400** bars sound large, but only 11 fold outcomes feed the promotion t-statistic, only around 2,000 raw plays exist over 400 days at five per day, and volatility states cluster. Direction can be nearly independent while opportunity and magnitude remain dependent, as crypto evidence on raw versus absolute-return autocorrelation illustrates [3]. This is why neither the 361/1111 versus 418/1111 direction result nor the raw bar count settles effective sample size.

The fourth tension is between grid breadth and local plateau evidence. A broad local neighborhood is desirable after a center is pre-registered. But searching all neighborhoods and choosing the broadest one is still multiple testing. The recommendation of eight centers plus fixed diagnostic neighbors reconciles those goals: broad enough to compare mechanisms, narrow enough to keep the exact sign-gate family-wise calculation below 5%.

The fifth tension is adaptation versus independence. A nightly optimizer can react to regime change, but every result-driven alteration spends trial budget and contaminates future claims if tested on the same outcomes. The solution is not permanent parameters. It is a pre-specified adaptation rule, plus a slower challenger process whose candidates remain frozen while new evidence accumulates.

Finally, $50/day and all-green optimization are only loosely connected. Dollar PnL equals notional times net return times plays, while green rate omits magnitude. A sparse 100% hit policy at $100 produces at most cents per trade. A lower hit-rate policy with controlled losses and more coverage may produce more utility. Conversely, scaling notional to reach $50 can change the execution distribution that generated the backtest. The target must be certified again at each material size tier.

**Integrated recommendation:** treat the system as a selective decision policy followed by an execution kernel, evaluated through a multiplicity-aware research process and governed by sequential regime monitors. Each layer owns a different source of error. Passing one cannot compensate for failing another.

### Top three ways this synthesis could be wrong

1. A sufficiently liquid market and market-order-only design could make the execution kernel nearly deterministic at current size, reducing one layer's importance. Scaling and boundary timing would still require measurement.
2. A Bayesian hierarchical optimizer could integrate multiplicity and parameter uncertainty more efficiently than the proposed eight-center frequentist governance. It would still need priors fixed before outcomes and a full search record.
3. The business objective may rationally favor sparse high-confidence trades for operational reasons unrelated to PnL. That should be declared as a constraint, not disguised as superior all-bar green performance.

## 10. VERDICT

### 10.1 Adopt

**Adopt a utility-weighted, per-available-bar objective. High confidence.**

Use

`J(theta,t) = LCB_95(E[R_day]) - lambda_tail x UCB_95(ES_99(-R_day))`,

where

`R_day = sum over 96 bars of S_i R_i`.

Report alongside it:

- play rate `pi`;
- conditional hit rate `h`;
- all-bar green rate `G = pi h`;
- net return per played bar;
- net return per available bar;
- realized round-trip cost;
- force-close expected shortfall.

Do not make green rate the primary optimization target. Selective-classification theory explicitly requires a coverage-risk trade-off [14], and the 99-plus-1 arithmetic shows that hit rate alone does not identify expectation.

**Adopt the 0.06% baseline cost floor, but implement it event by event. High confidence.**

The arithmetic is exact under the project assumptions: `2 x (0.02% + 0.01%) = 0.06%`. Store actual entry commission, exit commission, entry slippage, exit slippage, and funding separately. Market exits are taker trades [38], actual fee tiers vary [38], and funding is tied to event time and nominal position [41]. Add **0.08%** and **0.10%** round-trip stress scenarios as governance tests, because the edge target is only 0.02%-0.05% net and the project already observed five-minute failure at 0.10%.

**Adopt an eight-center independent hypothesis cap per promotion cycle. Medium-high confidence.**

The cap follows directly from the project's 10-of-11 sign gate under independent null fold signs:

`P(false pass) = 12/2,048 = 0.005859375`,

`1-(1-p)^8 = 4.5925%`,

`1-(1-p)^9 = 5.1515%`.

Allow fixed `3 x 3` neighbors for plateau diagnosis, producing at most **72 evaluated cells**, only if neighbors cannot replace centers as winners. Otherwise count them as contestants. Continue to apply paired `t > 2.228`, 20% plateau, PBO `<=5%`, and DSR/SPA. Confidence is not "high" because fold dependence can change the family-wise calculation.

**Adopt a complete immutable trial ledger from the first CRV run. High confidence.**

At minimum preserve chronology, code and data hashes, exact features and labels, all parameters, all costs and fill rules, every aligned per-bar return vector, all fold outcomes, moments, candidate correlations, PBO split ranks, DSR inputs, and SPA/Reality Check bootstrap settings. DSR needs independent-trial information and non-normal moments [18]; PBO needs the full candidate-performance matrix [17].

**Adopt separate opportunity, policy, and execution monitors. Medium-high confidence.**

- Opportunity CUSUM baseline: project-supplied `p0 = 0.644`, after replacing full range with a directional executable definition if necessary.
- Policy CUSUM baseline: frozen OOS hit rate, never 64.4% by default.
- CUSUM design shift: both 5- and 10-percentage-point degradations.
- Initial likelihood threshold: `h = ln(100) = 4.605`, then calibrate by block bootstrap.
- Net and cost EWMA: `lambda = 0.20` with dependence-aware three-sigma-equivalent limits.
- Hard pause: three consecutive daily cost EWMAs above **0.06%**, PBO above **5%**, fewer than **10/11** positive folds, `t <= 2.228`, or a failed 20% plateau.
- Retirement: two consecutive frozen monthly certification failures or a calibrated lower-success CUSUM signal, unless the cause is a correctable operational fault that does not alter the policy.

**Adopt the force-close rule as a duration control, not a guaranteed loss cap. High confidence.**

Price the exit from the first executable event under the stated submission protocol, not automatically at the printed close. Preserve the no-across-bar invariant, but report close-to-fill shortfall and adjacent-bar discontinuity separately.

**Adopt the known-dead-family tombstone. High confidence.**

Do not resell raw 15-minute-plus OFI, the one-hour `wr14` Williams %R rule, or the five-minute pattern families under cosmetic renaming. A revival requires a stated new mechanism, new information set, and new trial ID. The project-supplied failures are valuable negative evidence even though they are not externally published.

### 10.2 Reject

**Reject conditional green rate as the optimizer's objective. High confidence.**

Five sure greens per day produce 100% conditional hit rate but only `5/96 = 5.2083%` all-bar green rate and only **$0.10-$0.25/day** at $100 and the supplied net target. This is precisely the degenerate abstention solution.

**Reject the statement that 64.4% is an achievable production green rate. High confidence.**

It is at most a project-measured candidate-pool ceiling. Full high-low range does not prove directional MFE, executable TP, net profitability, or predictability from pre-open features. Binance kline fields do not contain within-bar sequence or queue position [9].

**Reject any backtest that equates TP touch with fill without naming the order model. High confidence.**

Realistic queue and adverse/non-adverse fill assumptions can materially reduce simulated performance [15]. Pessimistic within-minute tie-breaking is necessary but insufficient.

**Reject unrestricted nightly re-sweeps. High confidence.**

Thousands to hundreds of thousands of iterations on the same data create selection pressure. They do not create observations. Nightly jobs may monitor, execute a frozen recursive estimator, or map fixed diagnostics. New result-driven contestants must wait for a new eight-candidate cycle.

**Reject retroactive confirmatory claims from the 14,408-look lane. High confidence.**

If the exact trials and return vectors cannot be reconstructed, DSR's independent trial count, trial-Sharpe variance, PBO rankings, and SPA differentials are unavailable. Label the old lane exploratory and require new forward evidence.

**Reject the unreconciled oracle invariant. High confidence.**

Do not use **49.6%/day**, **0.345%/bar**, and a **0.3% bug ceiling** simultaneously until the denominator and aggregation convention reconcile. The arithmetic shows they cannot all describe the same one-trade-per-15-minute additive process.

**Reject $50/day as a tape-derived expectation at current size. High confidence.**

At $100, 96 plays generate only **$1.92-$4.80/day** at the stated net edge. $50 requires larger notional or more lanes. Historical klines cannot certify the execution invariance of that scaling.

### 10.3 What stays unknown

**Achievable green rate: unknown, with a bounded envelope. High confidence in the uncertainty statement.**

Using the supplied definition, the only honest all-bar envelope from current inputs is:

- lower logical bound: **0%**;
- perfect nominal range-classifier ceiling: **64.4%**;
- five-perfect-play example: **5.2083%** all-bar green and **100%** conditional hit;
- production expectation: not identified.

The honest target of **0.02%-0.05% net per played bar** does not imply any particular green rate because expectation also depends on win size and loss distribution.

**Effective independent observation count: unknown. High confidence.**

The raw count is **38,400**, but direction near-independence does not establish payoff independence. Measure autocorrelation and block-bootstrap uncertainty separately for opportunity, play, hit, return, and volatility processes. Bitcoin evidence supports expecting weak raw-return dependence but persistent volatility dependence [3].

**CRV boundary-gap and funding-jump tails: unknown. High confidence.**

Continuous trading removes the scheduled overnight closure, not latency or liquidity discontinuities. Current klines do not identify executable boundary prices. Funding mechanics are documented [41], but the CRV-specific joint distribution is not.

**Live fill quality and scale capacity: unknown. High confidence.**

Demo warnings preclude treating paper performance as future live performance. Measure shadow and then minimally funded fills before scaling from $100 toward the **$1,041.67-$50,000** per-play scenarios implied by the $50 target.

**Whether nightly adaptive re-estimation adds value: unknown. Medium confidence.**

It may help if a pre-specified recursive rule tracks a stable mechanism. It may accelerate overfit if parameters chase noise. Certify the adaptation law itself rather than each nightly optimum.

### 10.4 Final build specification

The recommended first production-quality experiment is:

1. Reconcile the oracle's daily and per-bar denominators and set separate feasible-strategy and hindsight-oracle invariants.
2. Replace `range >= 0.6%` with directional MFE-from-open and executable-fill labels while retaining the original range metric as an opportunity monitor.
3. Freeze no more than **8** independent candidate centers, each with a fixed diagnostic `3 x 3` neighborhood.
4. Optimize dependence-aware lower-confidence daily net utility with a 99% expected-shortfall penalty.
5. Enforce a predeclared **10%** coverage floor for the main lane; classify anything sparser as a separate satellite strategy.
6. Charge at least **0.06%** round trip and publish **0.08%** and **0.10%** stress results.
7. Reconstruct TP paths from one-minute data only as an interim conservative model; obtain trade or book data before making live fill claims.
8. Price the force close at an executable boundary protocol, not the known bar close.
9. Apply the full promotion stack: **10/11**, `t > 2.228`, neighbors within **20%**, PBO `<=5%`, and pre-registered DSR/SPA.
10. Shadow the frozen champion, record every order event, and run separate opportunity, hit, cost, and return monitors.
11. Pause on any hard invariant failure or statistical threshold breach; retire after two consecutive frozen monthly failures unless a non-policy operational defect is proven.
12. Report $50/day only as a notional-and-capacity scenario. Do not forecast it until live scaling tests preserve cost and tail assumptions.

### Final confidence statement

- **High confidence**: green rate alone is the wrong objective; coverage must be explicit; 99 small wins can be erased by one loss; unrestricted re-sweeps spend multiplicity; the old unledgered search cannot support clean confirmatory claims; $50/day is impossible at $100 notional under the stated one-lane target arithmetic.
- **Medium-high confidence**: eight independent centers is the right initial cap under the project's sign-gate family-wise budget; separate CUSUM/EWMA monitors and two failed monthly certifications are practical retirement governance.
- **Medium confidence**: a 10% main-lane coverage floor, `lambda=0.20`, `h=4.605`, and 5- and 10-point degradation alternatives are sensible initial settings, but they require CRV-specific false-alarm and utility calibration.
- **Low confidence, and therefore explicitly unknown**: the production green rate, live boundary tail, capacity at the notional required for $50/day, and whether any adaptive nightly estimator will outperform a frozen policy.

The final verdict is therefore: **build the selective utility optimizer and its ledger; reject all-green hit-rate maximization; cap discovery at eight independent centers; instrument execution before scaling; and treat achievable green rate and $50/day as unknown until frozen forward and live-fill evidence exists.**

## References

1. *An Introduction to the Bernoulli CUSUM - OSTI.GOV*. https://www.osti.gov/servlets/purl/1374023
2. *Does Academic Research Destroy Stock Return Predictability?*. https://gwern.net/doc/economics/2016-mclean.pdf
3. *Stylized Facts of High-Frequency Bitcoin Time Series*. https://arxiv.org/html/2402.11930v2
4. *Important Updates on Funding Rate Settlement ... - Binance*. https://www.binance.com/en/support/announcement/detail/3243c81a35bd4f0c86a37315c3dc96cc
5. *A REALITY CHECK FOR DATA SNOOPING*. https://users.ssc.wisc.edu/~behansen/718/White2000.pdf
6. *Reconciling open interest with traded volume in perpetual swaps*. https://arxiv.org/pdf/2310.14973
7. *Battle Quants*. https://www.davidhbailey.com/dhbtalks/battle-quants.pdf
8. *A Test for Superior Predictive Ability - JSTOR*. https://www.jstor.org/stable/27638834
9. *Kline Candlestick Data | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data
10. *6.3.2.4. EWMA Control Charts*. http://itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm
11. *Effective Sample Size With Autocorrelated Observations, Explained | Quant Memo*. https://quantmemo.com/concepts/effective-sample-size-with-autocorrelated-observations
12. *Get Funding Rate History | Binance Open Platform*. https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History
13. *CUSUM and EWMA Control Charts | Statistics Knowledge Portal | JMP*. https://www.jmp.com/en/statistics-knowledge-portal/quality-and-reliability-methods/control-charts/cusum-and-ewma-control-charts
14. *Know When to Abstain: Optimal Selective Classification with Likelihood Ratios*. https://arxiv.org/pdf/2505.15008
15. *Market Simulation under Adverse Selection*. https://arxiv.org/html/2409.12721v2
16. *The Negative Drift of a Limit Order Fill*. https://arxiv.org/html/2407.16527v1
17. *THE PROBABILITY OF BACKTEST OVERFITTING*. https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
18. *THE DEFLATED SHARPE RATIO: CORRECTING FOR SELECTION BIAS, BACKTEST OVERFITTING AND NON-NORMALITY*. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
19. *Interpretable Hypothesis-Driven Trading: A Rigorous Walk ...*. https://arxiv.org/html/2512.12924v1
20. *Technical trading rule profitability in currencies: It’s all ...*. https://www.sciencedirect.com/science/article/pii/S0275531922001659
21. *Microstructure and Market Dynamics in Crypto Markets David ...*. https://stoye.economics.cornell.edu/docs/Easley_ssrn-4814346.pdf
22. *Market Intraday Momentum with New Measures for Trading Cost ...*. https://www.mdpi.com/1911-8074/15/11/523
23. *Replicating Anomalies | The Review of Financial Studies*. https://academic.oup.com/rfs/advance-article/doi/10.1093/rfs/hhy131/5236964?guestAccessKey=7fd97e02-18ad-4e38-aec9-44cac1b9f75a
24. *Fill Probabilities in a Limit Order Book with State-Dependent ...*. https://arxiv.org/pdf/2403.02572
25. *Intraday Return Predictability in the Cryptocurrency Markets ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4080253
26. *A Test for Superior Predictive Ability by Peter Reinhard Hansen :: SSRN*. https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=264569
27. *Perpetual Futures Pricing*. https://fnce.wharton.upenn.edu/wp-content/uploads/2024/02/UrbanJermann2_29_24-1.pdf
28. *6.3.1.4. EWMA Control Charts*. https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc314.htm
29. *Updates on Leverage, Margin Tiers, and Funding Rate Settlement Frequency of USDⓈ-M BNXUSDT Perpetual Contract (2025-02-09) | Binance announcement,Binance news,Binance Futures*. https://www.binance.com/en/support/faq/detail/f271df557b024c8cb44e2e3395b7a6d8
30. *A two-sided Bernoulli-based CUSUM control chart with autocorrelated observations*. https://link.springer.com/content/pdf/10.1007/s40092-018-0290-6.pdf
31. *Intraday Time Series Momentum: International Evidence*. http://wp.lancs.ac.uk/fofi2020/files/2020/04/FoFI-2020-092-Zeming-Li.pdf
32. *Technical Trading-Rule Profitability, Data Snooping, and ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=788013
33. *Market intraday momentum*. https://www.sciencedirect.com/science/article/abs/pii/S0304405X18301351
34. *Order Fill — hftbacktest*. https://hftbacktest.readthedocs.io/en/latest/order_fill.html
35. *The Adaptive Markets Hypothesis: Evidence from the Foreign ...*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=922345
36. *Data-Snooping, Technical Trading Rule Performance, and the Bootstrap*. https://www.kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf
37. *A Test For Superior Predictive Ability 1Fbgz05Jht*. https://www.scispace.com/pdf/a-test-for-superior-predictive-ability-1fbgz05jht.pdf
38. *http://binance.com/en/support/faq/detail/360033544231*. http://binance.com/en/support/faq/detail/360033544231
39. *http://developers.binance.com/docs/derivatives/usds-margined-futures/account/rest-api/Get-Income-History*. http://developers.binance.com/docs/derivatives/usds-margined-futures/account/rest-api/Get-Income-History
40. *http://binance.com/en/support/faq/detail/9be58f73e5e14338809e3b705b9687dd*. http://binance.com/en/support/faq/detail/9be58f73e5e14338809e3b705b9687dd
41. *http://binance.com/en/support/faq/detail/360033525031*. http://binance.com/en/support/faq/detail/360033525031
42. *http://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4135239_code2537556.pdf?abstractid=4080253&mirid=1*. http://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID4135239_code2537556.pdf?abstractid=4080253&mirid=1
43. *http://centaur.reading.ac.uk/85715/8/Hudson-Urquhart2019_Article_TechnicalTradingAndCryptocurre.pdf*. http://centaur.reading.ac.uk/85715/8/Hudson-Urquhart2019_Article_TechnicalTradingAndCryptocurre.pdf
