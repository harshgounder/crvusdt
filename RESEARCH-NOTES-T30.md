# RESEARCH-NOTES-T30.md : deep research for tranche 30 (4101-4200) needs-other-data entries

> Status: COMPLETE (2026-08-14). Sources: catalog part-05 (candlestick
> patterns) definitions, t5/t6 precedents.

## The 71 needs-other-data entries

Split into 3 classes:

### Class A: duplicates of kline-computable entries (~40, swept once)
The catalog lists the same pattern twice: once as "X" (kline-
computable) and once as "CDLX" or "X (all variants)" (needs-other-
data). Examples: Engulfing (all variants) = Bullish/Bearish
Engulfing; Tweezer (all variants) = Tweezer Top/Bottom; Two Crows =
CDL2CROWS; Three Crows = CDL3BLACKCROWS; Three Advancing White
Soldiers = CDL3WHITESOLDIERS; Three Falling Black Crows =
CDL3BLACKCROWS; Stick Sandwich, Unique Three River Bottom, Tricky
Bottom, Deliberation, Advance Block, Ladder Bottom/Top, Counterattack
all appear twice (4104-4145 and 4163-4186).
These are swept once via the kline-computable implementation.

### Class B: real multi-candle patterns (swept as proxies)
Piercing Line, Dark Cloud Cover, Tweezer Top/Bottom, Meeting Lines,
Homing Pigeon, Descending Hawk, Thrusting Pattern, In-Neck, On-Neck,
Separating Lines, Two Crows, Counterattack, Ladder Bottom/Top,
Unique Three River Bottom, Tricky Bottom, Stick Sandwich, Three
Stars in the South, Deliberation, Advance Block, Three Inside
Up/Down, Three Outside Up/Down, Abandoned Baby, Tri-Star, Three
Line Strike, Rising/Falling Three Methods, Mat Hold, Breakaway,
CDL3STARSINSOUTH, CDLADVANCEBLOCK, CDLBELTHOLD, CDLBREAKAWAY,
CDLCLOSINGMARUBOZU, CDLCOUNTERATTACK.
All are 2-3 candle continuation/reversal patterns. The CDL family
was already swept dead in t5/t6 (4 artifacts killed: cdl_3black,
cdl_xsidegap3, cdl_tasuki_gap, cdl_tristar). Same class.

### Class C: not-a-signal (0)
None.

## The kline-computable entries

29 entries:
- Engulfing (2): bullish (c > o and prev_c < prev_o and body
  engulfs prev body), bearish (mirror).
- Harami (3): bullish (small body inside prev body, c > o),
  bearish (mirror), harami cross (doji inside prev body).
- Doji Star (2): doji after large body (bullish: prev body up,
  bearish: prev body down).
- Matching (2): matching low (two lows equal), matching high.
- Tasuki Gap (2): upside (gap up + inside bar), downside.
- Crows (3): two black gapping crows, upside gap two crows,
  downside gap two crows.
- Stars (4): morning star, evening star, morning doji star,
  evening doji star.
- Soldiers (2): three white soldiers, three black crows.
- Concealing Baby Swallow (2): 4-candle pattern.
- CDL3BLACKCROWS (1): three black crows (same as 4152).
- CDL3STARSINSOUTH (1): three stars in the south.
- CDLCONCEALBABYSWALL (1): concealing baby swallow (same as 4137).

## The protocol

- Sweep the 29 kline-computable + the Class B proxies (piercing,
  dark cloud, tweezer, meeting lines, homing pigeon, thrusting,
  neck, separating, counterattack, ladder, three methods, mat
  hold, abandoned baby, tri-star, line strike, inside/outside).
- Document the ~40 duplicates as swept-once.
- The CDL family was already swept dead in t5/t6. This tranche is
  a re-sweep of the same multi-candle geometry with different
  names.

## The expectation

Same as t5/t6/t29: dead families, 0 monsters. CRV is a range coin
(94-97.6% range bars at every TF), so multi-candle patterns are
structurally dead after fees.
