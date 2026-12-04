import json
import sqlite3

import numpy as np
import pandas as pd

from market_data.calendars import align_sessions
from market_data.engine import process
from market_data.storage import persist


def test_calendar_storage_roundtrip(tmp_path):
    import exchange_calendars as xc
    index = xc.get_calendar("XNYS").sessions_in_range("2024-01-02", "2024-06-28")
    index = pd.DatetimeIndex(index).tz_localize(None)
    index.name = "Date"
    close = 100 * np.exp(np.cumsum(np.resize([.005, -.003], len(index))))
    raw = pd.DataFrame(dict(Open=close, High=close, Low=close, Close=close, Volume=1000), index=index)
    raw = raw.drop(index[10])
    aligned = align_sessions(raw, "2024-01-01", "2024-07-01")
    assert len(aligned) == len(index)
    assert aligned.Close.isna().sum() == 1
    result = process(aligned)
    folder = persist(tmp_path, "TEST", raw, result, {"provider": "fixture"})
    pd.testing.assert_frame_equal(pd.read_parquet(folder / "raw.parquet"), raw)
    clean = pd.read_parquet(folder / "processed.parquet")
    assert clean.imputed.sum() == 1
    assert (folder / "processed.csv").exists()
    report = json.loads((folder / "quality.json").read_text())
    assert report["ticker"] == "TEST"
    assert report["quality_score"] == result["quality_score"]
    with sqlite3.connect(tmp_path / "runs.sqlite") as db:
        assert db.execute("SELECT ticker FROM runs").fetchone() == ("TEST",)
