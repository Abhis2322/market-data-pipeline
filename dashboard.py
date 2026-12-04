"""Inspect persisted quality runs locally: streamlit run dashboard.py."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Market data quality", layout="wide")
st.title("Market data quality")
root = Path(st.text_input("Run directory", "runs"))
reports = sorted(root.glob("*/quality.json"))
if not reports:
    st.info("Run the batch CLI first.")
    st.stop()
path = st.selectbox("Run", reports, format_func=lambda p: p.parent.name)
report = json.loads(path.read_text())
bars = pd.read_parquet(path.parent / "processed.parquet")
st.metric("Quality score", report["quality_score"])
st.write("Accepted:", report["accepted"])
st.line_chart(bars[["Close"]])
st.line_chart(bars[["realized_vol_20d"]])
st.dataframe(bars.loc[bars.is_outlier | bars.imputed | bars.raw_invalid])
st.json(report)
