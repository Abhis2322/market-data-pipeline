"""Provider adapter. Yahoo OHLC is already split-adjusted."""
from dataclasses import dataclass
import pandas as pd


@dataclass
class Feed:
    bars: pd.DataFrame
    dividends: list
    provider: str = "yahoo"
    split_adjusted: bool = True


def fetch_yahoo(ticker, start, end):
    """Fetch daily bars; end is exclusive. No second split adjustment."""
    import yfinance as yf
    history = yf.Ticker(ticker).history(start=start, end=end, interval="1d",
                                       auto_adjust=False, actions=True, raise_errors=True)
    if history.empty:
        raise ValueError(f"No data returned for {ticker}")
    history.index = history.index.tz_localize(None).normalize()
    history.index.name = "Date"
    dividends = [{"ex_date": d.isoformat(), "amount": float(v)}
                 for d, v in history["Dividends"].items() if v > 0]
    return Feed(history[["Open", "High", "Low", "Close", "Volume"]].copy(), dividends)
