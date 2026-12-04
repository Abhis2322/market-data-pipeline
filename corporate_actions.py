"""Backward price adjustments for splits and cash dividends."""
import numpy as np
import pandas as pd


def adjust_for_splits(df, splits):
    """Divide pre-split prices and multiply pre-split volume."""
    df = df.copy()
    prices = [c for c in ("Open", "High", "Low", "Close") if c in df]
    numeric = prices + (["Volume"] if "Volume" in df else [])
    df = df.astype({c: float for c in numeric})
    for split in splits:
        date = pd.Timestamp(split["date"])
        ratio = float(split["ratio"])
        if not np.isfinite(ratio) or ratio <= 0:
            raise ValueError("Split ratio must be finite and positive")
        mask = df.index < date
        df.loc[mask, prices] /= ratio
        if "Volume" in df:
            df.loc[mask, "Volume"] *= ratio
    return df


def adjust_for_dividends(df, dividends):
    """Multiply pre-dividend prices by the cash dividend adjustment factor."""
    df = df.copy()
    prices = [c for c in ("Open", "High", "Low", "Close") if c in df]
    df = df.astype({c: float for c in prices})
    if not df.index.is_monotonic_increasing or not df.index.is_unique:
        raise ValueError("Dividend adjustment requires a sorted, unique index")
    for dividend in sorted(dividends, key=lambda d: pd.Timestamp(d["ex_date"])):
        date = pd.Timestamp(dividend["ex_date"])
        amount = float(dividend["amount"])
        if not np.isfinite(amount) or amount < 0:
            raise ValueError("Invalid dividend amount")
        mask = df.index < date
        if not mask.any():
            continue
        previous_close = df.loc[mask, "Close"].iloc[-1]
        if not np.isfinite(previous_close) or previous_close <= 0:
            raise ValueError("Invalid previous closing price")
        factor = 1 - amount / previous_close
        if factor <= 0:
            raise ValueError("Invalid dividend adjustment factor")
        df.loc[mask, prices] *= factor
    return df
