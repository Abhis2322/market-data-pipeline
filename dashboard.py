"""Inspect saved market data quality runs: streamlit run dashboard.py."""
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Market Data Observatory", layout="wide")
st.title("Market Data Observatory")
st.caption("Daily equity data | ingestion, validation and anomaly monitoring")

root = Path(st.sidebar.text_input("Run directory", "runs"))
records = []
for path in root.glob("*/quality.json"):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if (path.parent / "processed.parquet").is_file():
            records.append((path, report))
    except (OSError, ValueError, KeyError):
        st.sidebar.warning(f"Unreadable report: {path.parent.name}")
if not records:
    st.info("No completed runs found. Run the batch CLI first.")
    st.stop()
records.sort(key=lambda item: item[1]["created_at"], reverse=True)
tickers = sorted({r["ticker"] for _, r in records})
ticker = st.sidebar.selectbox("Instrument", tickers)
options = [(p, r) for p, r in records if r["ticker"] == ticker]
selected = st.sidebar.selectbox(
    "Run", range(len(options)),
    format_func=lambda i: f'{options[i][1]["created_at"][:19].replace("T", " ")} UTC | {options[i][1]["quality_score"]:.2%} | {options[i][0].parent.name[:8]}',
)
path, report = options[selected]
bars = pd.read_parquet(path.parent / "processed.parquet")
metrics = report["report"]
meta = report["metadata"]

with st.expander("Latest run by instrument", expanded=True):
    latest = {}
    for _, r in records:
        latest.setdefault(r["ticker"], r)
    overview = pd.DataFrame([
        {"Ticker": r["ticker"], "Quality": r["quality_score"],
         "Grade": r["summary"]["overall_grade"],
         "Status": "Accepted" if r["accepted"] else "Review",
         "Flagged": r["report"]["outliers_detected"],
         "Coverage": r["report"]["outlier_coverage"]}
        for r in latest.values()
    ]).sort_values("Ticker")
    st.dataframe(overview, hide_index=True, use_container_width=True,
                 column_config={"Quality": st.column_config.NumberColumn(format="percent"),
                                "Coverage": st.column_config.NumberColumn(format="percent")})

st.subheader(f"{ticker} | Run detail")
st.caption(f'{meta["start"]} to {meta["end"]} (exclusive) | {meta["provider"]} | {meta["calendar"]}')
if report["accepted"]:
    st.success("Accepted by configured quality gate")
else:
    st.warning("Rejected by configured quality gate — review before downstream use")

cols = st.columns(5)
for col, (label, value) in zip(cols, [
    ("Quality score", f'{report["quality_score"]:.2%}'),
    ("Grade", report["summary"]["overall_grade"]),
    ("Completeness", f'{metrics["completeness_score"]:.2%}'),
    ("Validity", f'{metrics["validity_score"]:.2%}'),
    ("Flagged returns", metrics["outliers_detected"]),
]):
    col.metric(label, value)
cols = st.columns(4)
for col, (label, value) in zip(cols, [
    ("Sessions", len(bars)),
    ("Imputed sessions", int(bars.imputed.sum())),
    ("Evaluated returns", metrics["outlier_evaluated"]),
    ("Evaluation coverage", f'{metrics["outlier_coverage"]:.2%}'),
]):
    col.metric(label, value)

prices, exceptions, audit = st.tabs(["Market data", "Exceptions", "Audit report"])
plot = bars.rename_axis("Date").reset_index()
with prices:
    st.subheader("Adjusted closing price")
    base = alt.Chart(plot).encode(x=alt.X("Date:T", title="Session"))
    close = base.mark_line(color="#4F9BD9").encode(
        y=alt.Y("Close:Q", scale=alt.Scale(zero=False), title="Adjusted close"),
        tooltip=[alt.Tooltip("Date:T"), alt.Tooltip("Close:Q", format=".2f")])
    points = base.transform_filter(alt.datum.is_outlier == True).mark_circle(
        color="#E76F51", size=65).encode(
        y="Close:Q", tooltip=["Date:T", alt.Tooltip("log_return:Q", format=".2%"),
                              alt.Tooltip("modified_z:Q", format=".2f")])
    st.altair_chart((close + points).properties(height=310).interactive(), use_container_width=True)
    st.caption("Orange markers indicate unusual returns, not necessarily erroneous prices.")
    left, right = st.columns(2)
    with left:
        st.subheader("Annualised realised volatility")
        st.altair_chart(base.mark_line(color="#4F9BD9").encode(
            y=alt.Y("realized_vol_20d:Q", axis=alt.Axis(format="%"), title="20-session volatility"),
            tooltip=["Date:T", alt.Tooltip("realized_vol_20d:Q", format=".2%")]
        ).properties(height=240), use_container_width=True)
    with right:
        st.subheader("Daily log returns")
        st.altair_chart(base.mark_bar().encode(
            y=alt.Y("log_return:Q", axis=alt.Axis(format="%"), title="Log return"),
            color=alt.condition(alt.datum.is_outlier == True, alt.value("#E76F51"), alt.value("#4F9BD9")),
            tooltip=["Date:T", alt.Tooltip("log_return:Q", format=".2%")]
        ).properties(height=240), use_container_width=True)

with exceptions:
    flagged = bars.loc[bars.is_outlier | bars.imputed | bars.raw_invalid]
    st.subheader("Flagged and imputed observations")
    st.caption("Flags identify observations for investigation. Imputed values are not original market observations.")
    if flagged.empty:
        st.success("No flagged or imputed observations in this run.")
    else:
        st.dataframe(flagged, use_container_width=True)
    st.subheader("Quality findings")
    for issue in report["summary"]["issues"]:
        st.write(issue)
    if not report["summary"]["issues"]:
        st.write("No issues reported.")
    for action in report["summary"]["actions_taken"]:
        st.caption(action)

with audit:
    st.subheader("Processing policy")
    st.write({"provider": meta["provider"], "calendar": meta["calendar"],
              "acceptance_threshold": meta["threshold"], "outlier_window": meta["outlier_window"],
              "outlier_threshold": meta["outlier_threshold"], "max_gap": meta["max_gap"],
              "split_adjusted_source": meta["split_adjusted"]})
    st.caption("Run ID: " + report["run_id"])
    st.download_button("Download quality report", path.read_bytes(), "quality.json", "application/json")
    csv = path.parent / "processed.csv"
    if csv.is_file():
        st.download_button("Download processed CSV", csv.read_bytes(), "processed.csv", "text/csv")
    with st.expander("Full technical report"):
        st.json(report)
