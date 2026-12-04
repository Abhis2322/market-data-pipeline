"""Strict validation separate from the tutorial's inequality checks."""
import numpy as np
import pandas as pd
from loaders import validate_ohlcv

COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def invalid_rows(bars):
    if not isinstance(bars.index, pd.DatetimeIndex) or bars.index.hasnans:
        raise ValueError("A valid DatetimeIndex is required")
    if not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("Index must be sorted and unique")
    if not set(COLUMNS).issubset(bars.columns):
        raise ValueError("Missing OHLCV columns")
    x = bars[COLUMNS].apply(pd.to_numeric, errors="raise")
    p = x[COLUMNS[:4]]
    invalid = ((~np.isfinite(x)) & x.notna()).any(axis=1)
    invalid |= (p <= 0).any(axis=1) | (x.Volume < 0)
    invalid |= (x.Low > x.Open) | (x.Low > x.Close)
    invalid |= (x.Open > x.High) | (x.Close > x.High)
    return invalid
