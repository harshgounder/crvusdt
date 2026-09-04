#!/usr/bin/env python3
"""evo_candle3_rsi_exit.py : EVO-0002 (class A).

candle3 entries (3-red fade long / 3-green fade short on closes) with
RSI(7) cross-50 exits instead of the SMA20-cross exit. Self-contained:
indicator mirrors use the same pandas rolling semantics as the zoo
builders (no zoo import, no side effects).

masks(o, h, lo, c, v) -> (entry_long, entry_short, exit_long, exit_short).
"""

import numpy as np
import pandas as pd


def _sma(x, p):
    return pd.Series(np.asarray(x, dtype=float)).rolling(
        p, min_periods=p).mean().to_numpy()


def _rsi(c, period):
    c = np.asarray(c, dtype=float)
    d = np.diff(c, prepend=c[0])
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    au = pd.Series(up).rolling(period, min_periods=period).mean().to_numpy()
    ad = pd.Series(dn).rolling(period, min_periods=period).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = au / ad
        r = 100 - 100 / (1 + rs)
    r[ad == 0] = 100
    return r


def masks(o, h, lo, c, v):
    c = np.asarray(c, dtype=float)
    up3 = (c[2:] > c[1:-1]) & (c[1:-1] > c[:-2])
    dn3 = (c[2:] < c[1:-1]) & (c[1:-1] < c[:-2])
    el = np.concatenate([[False, False], dn3])
    es = np.concatenate([[False, False], up3])
    r = _rsi(c, 7)
    xl = (r > 50) & ~np.isnan(r)
    xs = (r < 50) & ~np.isnan(r)
    return el, es, xl, xs
