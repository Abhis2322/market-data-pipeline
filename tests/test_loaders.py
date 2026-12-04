import numpy as np
import pandas as pd
import pytest

from loaders import (count_missing, build_price_dataframe, add_simple_returns,
                     add_log_returns, add_realized_vol, validate_ohlcv)


@pytest.fixture
def bars():
    return build_price_dataframe(['2024-01-02', '2024-01-03'],
                                 [100, 104], [102, 106], [99, 103],
                                 [100, 105], [1000, 1200])


@pytest.mark.parametrize('values,expected', [([1, np.nan, 2, np.nan], 2),
                                             ([1, 2], 0), ([np.nan]*3, 3)])
def test_missing(values, expected):
    assert count_missing(values) == expected


def test_structure(bars):
    assert list(bars.columns) == ['Open', 'High', 'Low', 'Close', 'Volume']
    assert bars.Close.iloc[1] == 105
    assert isinstance(bars.index, pd.DatetimeIndex)
    assert bars.index.name == 'Date'


@pytest.mark.parametrize('func,column,expected', [
    (add_simple_returns, 'simple_return', .05),
    (add_log_returns, 'log_return', np.log(1.05))])
def test_returns(bars, func, column, expected):
    result = func(bars)
    assert pd.isna(result[column].iloc[0])
    assert result[column].iloc[1] == pytest.approx(expected)
    assert column not in bars
    missing = pd.DataFrame({'Close': [100, np.nan, 105]})
    assert func(missing)[column].isna().all()


def test_volatility():
    returns = pd.Series([-.01, .01]*10)
    result = add_realized_vol(pd.DataFrame({'log_return': returns}))
    assert result.realized_vol_20d.iloc[:19].isna().all()
    assert result.realized_vol_20d.iloc[19] == pytest.approx(returns.std()*np.sqrt(252))


def test_valid(bars):
    assert validate_ohlcv(bars)['valid'] is True


def test_invalid(bars):
    bars.loc[bars.index[0], ['Low', 'Volume']] = [101, -1]
    report = validate_ohlcv(bars)
    assert report['valid'] is False
    assert report['n_violations'] == 1
    assert report['violations']['low_gt_open'] == 1
    assert report['violations']['negative_volume'] == 1
