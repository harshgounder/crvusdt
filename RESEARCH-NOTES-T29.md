# RESEARCH-NOTES-T29.md : deep research for tranche 29 (4001-4100) needs-other-data entries

> Status: COMPLETE (2026-08-14). Sources: catalog part-05 (candlestick
> patterns) definitions, t5/t6 precedents.

## The 67 needs-other-data entries

Split into 3 classes:

### Class A: naming spam (50 entries, documented skip)
Tail, Nose, Head, Shoulder, Neck, Waist, Hip, Knee, Ankle, Toe,
Heel, Sole, Instep, Arch, Bridge, Span, Truss, Girder, Beam, Column,
Pillar, Post, Stake, Picket, Rail, Fence, Gate, Door, Panel, Screen,
Wall, Roof, Floor, Ceiling, Foundation, Base, Pedestal, Plinth,
Socle, Dado, Wainscot, Molding, Cornice, Frieze, Architrave Candle
(45) + Doji (all variants) + Marubozu (all variants) + Belt Hold
(all variants) + Candle with/without Gap variants.
These are naming variants of the same candle-shape primitives
(body/shadow/range geometry). Zero new primitives. Same class as
t8's skipped bucket and t22's volume-profile naming spam.

### Class B: real candle patterns, already swept dead (t5/t6)
- Marubozu, White/Black Marubozu, Opening/Closing Marubozu:
  body-dominant candles. t5 swept cdl_3black (dead, -0.069% n=842),
  cdl_xsidegap3 (dead), cdl_tasuki_gap (dead). The marubozu family
  is the same body-geometry class.
- Hammer, Hanging Man, Shooting Star, Inverted Hammer: single-candle
  reversal patterns. t5/t6 swept the CDL family (cdl_3black,
  cdl_tristar +0.098% died at OOS gate). Same class.
- Spinning Top, High Wave: small-body candles. Same class.
- Belt Hold (bullish/bearish): opening-range patterns. Same class.
- Long/Short/White/Black/Neutral Candle: body-size classes. Same
  class.
- Inside/Outside Candle: range-nesting patterns. Same class.
- Tail Candle: lower-shadow-dominant. Same class as shadow
  primitives.

### Class C: kline-computable (33 entries, swept)
Doji, Long-Legged Doji, Dragonfly Doji, Gravestone Doji, Four-Price
Doji, Doji Star, Opening Marubozu, Hammer, Shooting Star, Inverted
Hammer, High Wave, Opening Price Marubozu, Bodyless Candle,
Shadowless Candle, Upper/Lower Shadow Candle, Long/Short Upper/
Lower Shadow, No Upper/Lower Shadow, Full/Small/Large/Tiny Body,
Candle with/without Gap, Range Candle, Body Candle, Shadow Candle,
Wick Candle, Window Candle.

## The protocol

- Sweep the 33 kline-computable + the real needs-other-data
  proxies (marubozu variants, belt hold, spinning top, long/short
  candles, inside/outside, tail).
- Document the ~50 naming-spam entries as skip (zero new
  primitives).
- The CDL family was already swept dead in t5/t6 (4 artifacts
  killed: cdl_3black, cdl_xsidegap3, cdl_tasuki_gap, cdl_tristar).
  This tranche is a re-sweep of the same body/shadow geometry
  with different names.

## The expectation

Same as t5/t6: dead families, 0 monsters. CRV is a range coin
(94-97.6% range bars at every TF), so single-candle patterns are
structurally dead after fees.
