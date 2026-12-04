import numpy as np
import pandas as pd
import pytest
from gaps import detect_gaps, forward_fill_prices, build_fill_report
from outliers import detect_outliers_mad, compute_mad
from corporate_actions import adjust_for_splits, adjust_for_dividends
from pipeline import run_quality_pipeline, generate_quality_summary
from market_data.engine import process


def bars():
    dates = pd.bdate_range("2024-01-01", periods=80)
    close = 100 * np.exp(np.cumsum(np.tile([.005, -.003], 40)))
    return pd.DataFrame(dict(Open=close, High=close, Low=close, Close=close, Volume=1000), index=dates)


def test_gaps():
    assert detect_gaps(pd.to_datetime(["2024-01-03", "2024-01-10"]))[0]["calendar_days"] == 7
    x = pd.DataFrame({"Close": [np.nan, 100, np.nan], "Volume": [1, 2, np.nan]})
    y = forward_fill_prices(x)
    assert build_fill_report(x, y)["total_filled"] == 2
    assert pd.isna(y.Close.iloc[0])


def test_mad():
    assert compute_mad([1, 2, 3, 4, 5]) == 1
    returns = pd.Series(np.tile([.005, -.003], 40))
    assert detect_outliers_mad(returns)["n_outliers"] == 0
    returns.iloc[-1] = .5
    assert detect_outliers_mad(returns)["is_outlier"].iloc[-1]


def test_split_pipeline():
    x = bars()
    raw = x.copy()
    date = x.index[60]
    raw.loc[raw.index < date, ["Open", "High", "Low", "Close"]] *= 2
    raw.loc[raw.index < date, "Volume"] = 500
    result = run_quality_pipeline(raw, splits=[{"date": str(date.date()), "ratio": 2}])
    np.testing.assert_allclose(result["clean_data"].Close, x.Close)
    assert result["report"]["outliers_detected"] == 0
    assert generate_quality_summary(result)["overall_grade"] == "A"


def test_dividend():
    x = pd.DataFrame({"Close": [100, 98], "Volume": [10, 20]}, index=pd.date_range("2024-01-01", periods=2))
    y = adjust_for_dividends(x, [{"ex_date": "2024-01-02", "amount": 2}])
    assert y.Close.tolist() == [98, 98]
    assert y.Volume.tolist() == [10, 20]


def test_gate():
    x = bars()
    assert process(x)["accepted"]
    x.iloc[5, x.columns.get_loc("Close")] = -1
    result = process(x)
    assert not result["accepted"]
    assert result["report"]["raw_invalid_rows"] == 1
    with pytest.raises(ValueError):
        process(x, split_adjusted=True, splits=[{"date": "2024-01-02", "ratio": 2}])
