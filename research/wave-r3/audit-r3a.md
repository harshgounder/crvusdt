# AUDIT r3a-intrabar-exit (muse, 2026-09-05): PASS+NOTE, fold-in, no refire

> Full audit of research/wave-r3/r3a-intrabar-exit.content.md
> (1,047 lines, read fully). Auditor: meta-muse-spark-1.3 via
> opencode; checklist: A1 our-numbers engagement, A2 citation
> reality (15 sampled), A3 independent math recompute, A4 verdict
> actionability, A5 contradictions, A6 maker/toxicity treatment.
> Line refs (L###) are into the content file.

## Verdict table
| Area | Verdict |
|---|---|
| A1 numbers | PASS (figures treated as Project Source P0, correct conversions; refuses to fake oracle reconciliation: 49.6/96=0.5167 vs compounding 0.345->39.18%/day both computed) |
| A2 citations | PASS+NOTE: no fabrications in 15-sample (arXiv 2502.18625 Binance maker counts 232,897/127,051 verified by live fetch; Cont 1210.1625, Moallemi queue-value, Zarattini SSRN 4729284, Nikkei OFI S0378426612001756 all real + claims match). FIX REQUIRED before quoting in plan: [33] bare-URL SSRN abstract_id=6350238 unverifiable as cited; [34] MAE ref is a pirate mirror (dokumen.pub) -> replace with Sweeney book cite; [16]/[26]/[31] need PDF spot-checks (arXiv:2604.27150 future-dated ID) |
| A3 math | PASS: every recomputed (0.08/0.849=9.4229, 96x0.644=61.824, 5/96=5.2083%, 1.00345^96=39.1845, 0.849/sqrt15=0.21921%, 0.08/0.21921=36.49 vs doc 36.50, stale-green $0.04 vs -$0.46 = $0.50 gap, wedge 0.012%/bar) all correct. One rounding NOTE: geometric per-bar 0.4209 -> 0.4205% |
| A4 actionability | PASS+NOTE: grids exact (below); only vague item = deadline reserve (L606, deferred to p99 measurement: honest, do not hard-code) |
| A5 contradictions | PASS: none. trailing consistently secondary/tick-replay; OFI consistently rejected (R2~0 honored); never claims >0.345%/bar; sweep capped at 0.30% per our bug-guard |
| A6 toxicity | 8/10: quantitative (4-event ledger L351-354, queue-ahead rule L625, markout def L375-377, front/back -0.058 vs -0.775bp L371, dual books A/B L623-625, TP-selection-sign analysis L364-377). Deduction: no CRV-specific fill curve (acknowledged unknown L861/868: live queue audit needed) |

## TOP 5 folded into the plan (L refs = content file)
1. FIXED TP GRID: gross levels {0.06,0.07,0.08,0.09,0.10,0.11,0.12,
   0.14,0.16,0.20,0.25,0.30}% (L649/L912); honest centre 0.08-0.11%
   gross (= +0.02..0.05% net at our 0.06% floor, L67).
2. DUAL BOOKS + fields: price_touched / venue_filled_qty /
   residual_qty / force_close_qty / final net (L886); Book A
   taker-at-touch, Book B queue-aware-maker, B=unknown when data
   missing (L623-625). Our bar-log + sim must carry these.
3. LIVE PILOT: reduce-only limit TP at 0.10% gross, model 0.06%,
   market-close ONLY confirmed residual, verify flat before next
   bar entry (L964-973).
4. PROMOTION = our bar verbatim (10/11, t>2.228, plateau 20%,
   PBO<=5%, complete trial ledger, L914-916) + tie-break
   invariance unit-test for fixed TP (L920/C4 L754).
5. ATR/trailing/decay scoping: g_t = clamp(k x ATRpct, 0.08,0.30),
   L_ATR={20,48,96}, K={0.10,0.15,0.20,0.25,0.35} (L674-688);
   trailing 6 pairs (L702-710) tick-replay only; decay D1-D3 only
   (L944).
PRE-REJECTS adopted: raw 15m OFI-triggered exits (L924-926);
GTX-only limit-at-close without market fallback (L930-932: can
leave position open = violates the defining contract).

## Audit positives worth keeping on record
- doc explicitly labels all illustrative numbers 'Example only'/
  'heuristic' (L547/L503-518) instead of blending them into ours
- within-minute ambiguity framed as IDENTIFICATION interval
  (pess <= actual <= fav, L541-545), not a fake point estimate
- 'report Book B as unknown rather than inventing precision'