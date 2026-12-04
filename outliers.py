"""Robust return anomaly detection using median absolute deviation."""
import numpy as np
import pandas as pd


def compute_mad(series):
    """Return unscaled median absolute deviation, ignoring missing values."""
    series = pd.Series(series, dtype=float)
    return float((series - series.median()).abs().median())


def modified_z_scores(series):
    """Return MAD-based scores, retaining the original index."""
    series = pd.Series(series, dtype=float)
    deviations = series - series.median()
    scaled_mad = 1.4826 * compute_mad(series)
    scores = deviations / scaled_mad
    return scores.mask((scaled_mad == 0) & (deviations == 0), 0.0)


def detect_outliers_mad(returns, window=63, threshold=3.5):
    """Score returns against the preceding window, never the current return."""
    if not isinstance(window, (int, np.integer)) or window < 1:
        raise ValueError("window must be a positive integer")
    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be finite and positive")
    returns = pd.Series(returns, dtype=float)
    historical = returns.shift(1)
    rolling_median = historical.rolling(window=window).median()
    rolling_mad = historical.rolling(window=window).apply(
        lambda x: np.median(np.abs(x - np.median(x))), raw=True
    )
    scaled_mad = 1.4826 * rolling_mad
    deviations = returns - rolling_median
    scale = scaled_mad.mask(scaled_mad <= 1e-10, historical.rolling(window=window).std()).clip(lower=1e-10)
    modified_z = deviations / scale
    is_outlier = modified_z.abs() > threshold
    return {"modified_z": modified_z, "is_outlier": is_outlier,
            "n_outliers": int(is_outlier.sum())}
