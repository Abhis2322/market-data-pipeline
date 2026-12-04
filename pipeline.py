"""Compose daily market data quality checks and summarize results."""
from loaders import validate_ohlcv, count_missing, add_simple_returns, add_log_returns, add_realized_vol
from gaps import forward_fill_prices, build_fill_report
from corporate_actions import adjust_for_splits, adjust_for_dividends
from outliers import detect_outliers_mad


def run_quality_pipeline(df, splits=None, dividends=None, outlier_window=63, outlier_threshold=3.5):
    """Process raw, session-aligned daily bars; flag rather than delete anomalies."""
    df = df.copy()
    n_rows = len(df)
    validation = validate_ohlcv(df)
    report = {"violations": validation["violations"],
              "total_violations": validation["n_violations"]}
    if splits:
        df = adjust_for_splits(df, splits)
    if dividends:
        df = adjust_for_dividends(df, dividends)
    missing = count_missing(df["Close"])
    before = df
    df = forward_fill_prices(df)
    report["gaps_filled"] = missing - count_missing(df["Close"])
    report["fill_report"] = build_fill_report(before, df)
    report["missing_closes_before"] = missing
    report["missing_closes_after"] = count_missing(df["Close"])
    report["post_validation"] = validate_ohlcv(df)
    df = add_realized_vol(add_log_returns(add_simple_returns(df)))
    returns = df["log_return"].dropna()
    result = detect_outliers_mad(returns, window=outlier_window, threshold=outlier_threshold)
    df["is_outlier"] = result["is_outlier"].reindex(df.index, fill_value=False)
    df["modified_z"] = result["modified_z"].reindex(df.index)
    report["outliers_detected"] = result["n_outliers"]
    report["outlier_evaluated"] = int(result["modified_z"].notna().sum())
    report["validity_score"] = 1 - validation["n_violations"] / n_rows if n_rows else 0.0
    report["completeness_score"] = 1 - missing / n_rows if n_rows else 0.0
    report["outlier_score"] = 1 - result["n_outliers"] / len(returns) if len(returns) else 1.0
    score = round(report["validity_score"] * report["completeness_score"] * report["outlier_score"], 4)
    return {"clean_data": df, "quality_score": float(score), "report": report}


def generate_quality_summary(pipeline_result):
    """Translate quality metrics into a grade and audit summary."""
    score = float(pipeline_result["quality_score"])
    report = pipeline_result.get("report", {})
    grade = "A" if score >= .99 else "B" if score >= .95 else "C" if score >= .90 else "F"
    issues, actions = [], []
    violations = report.get("total_violations", 0)
    gaps = report.get("gaps_filled", 0)
    outliers = report.get("outliers_detected", 0)
    if violations:
        issues.append(f"{violations} structural violations detected")
        actions.append("Structural violations flagged for investigation")
    if gaps:
        issues.append(f"{gaps} missing closing prices detected and filled")
        actions.append(f"Forward-filled {gaps} missing closing prices")
    if outliers:
        issues.append(f"{outliers} anomalous returns detected")
        actions.append("Outliers flagged using rolling MAD detection")
    if report.get("missing_closes_after", 0):
        issues.append(f'{report["missing_closes_after"]} closing prices remain missing')
    return {"overall_grade": grade, "quality_score": score, "issues": issues, "actions_taken": actions}
