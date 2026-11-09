#!/usr/bin/env python3
"""evo_zscore_tight.py : EVO-0003 (class A).

zscore mean-reversion with a tunable threshold (default 1.5) instead of
the frozen 2.0. Dose knob: masks(..., threshold) runs at 1.5 / 2.0 / 2.5;
the 2.0 control must reproduce M-03 exactly (parity anchor).
Self-contained: same pandas rolling semantics as the zoo builders.

masks(o, h, lo, c, v, threshold=1.5) -> (el, es, xl, xs).
"""

import numpy as np
import pandas as pd


def _sma(x, p):
    return pd.Series(np.asarray(x, dtype=float)).rolling(
        p, min_periods=p).mean().to_numpy()


def _roll_std(x, p):
    return pd.Series(np.asarray(x, dtype=float)).rolling(
        p, min_periods=p).std().to_numpy()


def masks(o, h, lo, c, v, threshold=1.5):
    c = np.asarray(c, dtype=float)
    mid = _sma(c, 50)
    sd = _roll_std(c, 50)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = (c - mid) / sd
    el = (z < -threshold) & ~np.isnan(z)
    es = (z > threshold) & ~np.isnan(z)
    xl = (z > 0) & ~np.isnan(z)
    xs = (z < 0) & ~np.isnan(z)
    return el, es, xl, xs
