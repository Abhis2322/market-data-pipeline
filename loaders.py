"""Daily OHLCV construction, derived metrics and structural checks."""
import numpy as np
import pandas as pd


def count_missing(closes) -> int:
    """Count missing closing prices."""
    return int(pd.isna(closes).sum())


def build_price_dataframe(dates, open_prices, high_prices, low_prices, close_prices, volume):
    """Construct daily OHLCV bars without silently changing observations."""
    return pd.DataFrame(
        {"Open": open_prices, "High": high_prices, "Low": low_prices,
         "Close": close_prices, "Volume": volume},
        index=pd.DatetimeIndex(pd.to_datetime(dates), name="Date"),
    )


def add_simple_returns(df):
    """Add simple returns without implicitly filling missing prices."""
    df = df.copy()
    df["simple_return"] = df["Close"].pct_change(fill_method=None)
    return df


def add_log_returns(df):
    """Add logarithmic close-to-close returns."""
    df = df.copy()
    df["log_return"] = np.log(df["Close"] / df["Close"].shift(1))
    return df


def add_realized_vol(df, window=20):
    """Add annualized rolling sample volatility (252 sessions per year)."""
    df = df.copy()
    df["realized_vol_20d"] = df["log_return"].rolling(window=window).std() * np.sqrt(252)
    return df


def validate_ohlcv(df):
    """Report the five OHLCV constraints and count unique invalid rows."""
    checks = {
        "low_gt_open": df["Low"] > df["Open"],
        "low_gt_close": df["Low"] > df["Close"],
        "open_gt_high": df["Open"] > df["High"],
        "close_gt_high": df["Close"] > df["High"],
        "negative_volume": df["Volume"] < 0,
    }
    violations = {name: int(mask.sum()) for name, mask in checks.items()}
    n_violations = int(pd.DataFrame(checks).any(axis=1).sum())
    return {"valid": n_violations == 0, "n_violations": n_violations,
            "violations": violations}
