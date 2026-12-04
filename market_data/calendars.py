"""Align daily observations to an explicit exchange calendar."""
import pandas as pd


def align_sessions(bars, start, end, calendar="XNYS"):
    import exchange_calendars as xc
    index = xc.get_calendar(calendar).sessions_in_range(
        pd.Timestamp(start), pd.Timestamp(end) - pd.Timedelta(days=1))
    index = pd.DatetimeIndex(index).tz_localize(None).normalize()
    index.name = "Date"
    if not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("Duplicate or unordered observations")
    if len(bars.index.difference(index)):
        raise ValueError("Observed dates outside expected exchange sessions")
    return bars.reindex(index)
