# ERRATUM 2026-09-04: M-01 evidence row vs committed gate CSV

> Standalone note. MONSTER-REGISTRY.md frozen rows are NOT edited here;
> correcting M-01 itself is the owner's call under the registry's locked
> rules. This file only documents the mismatch with reproductions.

## The mismatch

MONSTER-REGISTRY.md M-01 (candle3) evidence reads:
tw_net +8.9%, 631 trades, wr 70.8%, folds 1-8 +6.3% / 304.

The committed gate output results/oos-zoo/zoo-edge-oos.csv (row candle3)
reads: tw_net 0.149066 (+14.91%), 631 trades, wr 0.7084, folds 1-8
oos_tw 0.126973 (+12.70%), 438 trades.

Trades agree on the full window (631). Nothing else agrees.

## Likely provenance (guess, verify before acting)

The doc's folds 1-8 figure (+6.3% / 304) exactly matches the candle3&hi_vol
CSV row (oos_tw 0.062895, 304 trades). Best guess: a copy-paste across rows
when M-01 was written. The +8.9% full-window figure matches no committed
row (nearest: candle3&trend 0.08666, candle3&lo_vol 0.091017); it may come
from an older pre-FINDINGS-13 run (open-price o2c, 0.1% RT fee era).

## Independent reproduction (Ayush host, 09-04)

Ran the frozen scripts/zoo-edge-gate.py engine (loaded by path, unedited)
against data/multi-exchange/binanceusdm-1h.csv.gz (9600 bars, 2025-07-07
-> 2026-08-11, the registry window): all 16 gate cells reproduce the
committed CSV bit-exact (tw to 1e-6, trades exact), including candle3 at
+14.9066% / 631 and folds 1-8 +12.6973% / 438. The CSV is the evaluator's
true output; the M-01 doc row is the outlier. rsi_fade, zscore, wr14 doc
rows all agree with the CSV.

## Suggested resolution (owner picks)

(a) Correct M-01 to the CSV figures through the registry's own amendment
path, or (b) record M-01 as measured under a different (specified) run
and re-run the gate to confirm. Either way, class-A mutations should be
judged against the committed CSV numbers, not the +8.9% doc figure, until
this is resolved.
