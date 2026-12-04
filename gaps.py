"""Calendar gap detection and missing-value accounting."""
import pandas as pd


def detect_gaps(dates):
    """Report consecutive dates separated by at least five calendar days."""
    dates = pd.DatetimeIndex(dates)
    gaps = []
    for start, end in zip(dates[:-1], dates[1:]):
        calendar_days = (end.date() - start.date()).days
        if calendar_days >= 5:
            gaps.append({"start": start, "end": end, "calendar_days": calendar_days})
    return gaps


def forward_fill_prices(df):
    """Forward-fill available price columns and zero-fill missing volume."""
    df = df.copy()
    for col in ("Open", "High", "Low", "Close"):
        if col in df.columns:
            df[col] = df[col].ffill()
    if "Volume" in df.columns:
        df["Volume"] = df["Volume"].fillna(0)
    return df


def build_fill_report(df_before, df_after):
    """Count missing cells that became non-missing."""
    if not df_before.index.equals(df_after.index) or not df_before.columns.equals(df_after.columns):
        raise ValueError("Before and after frames must have identical indexes and columns")
    filled = df_before.isna() & df_after.notna()
    counts = {col: int(count) for col, count in filled.sum().items()}
    return {"total_filled": sum(counts.values()), "filled_per_column": counts}
