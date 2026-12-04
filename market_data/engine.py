"""Quality gate and auditable processing for session-aligned data."""
import numpy as np
from pipeline import run_quality_pipeline, generate_quality_summary
from market_data.validation import invalid_rows, COLUMNS


def process(bars, *, splits=None, dividends=None, split_adjusted=False,
            threshold=.95, outlier_window=63, outlier_threshold=3.5, max_gap=5):
    if not 0 <= threshold <= 1 or max_gap < 0:
        raise ValueError("Invalid quality policy")
    if split_adjusted and splits:
        raise ValueError("Refusing to double-adjust splits")
    bad = invalid_rows(bars)
    working = bars.copy()
    working.loc[bad, COLUMNS] = np.nan
    result = run_quality_pipeline(working, splits=splits, dividends=dividends,
                                  outlier_window=outlier_window,
                                  outlier_threshold=outlier_threshold)
    clean = result["clean_data"]
    report = result["report"]
    missing = working[COLUMNS].isna()
    filled = missing & clean[COLUMNS].notna()
    clean["imputed"] = filled.any(axis=1)
    clean["raw_invalid"] = bad
    clean["outlier_evaluated"] = clean.modified_z.notna()
    report["imputed_dates"] = [d.isoformat() for d in clean.index[clean.imputed]]
    report["raw_invalid_rows"] = int(bad.sum())
    report["post_invalid_rows"] = int(invalid_rows(clean).sum())
    report["validity_score"] = 1 - bad.mean() if len(bars) else 0.0
    report["completeness_score"] = float(bars[COLUMNS].notna().all(axis=1).mean()) if len(bars) else 0.0
    run = missing.any(axis=1)
    streak = run.groupby((~run).cumsum()).cumsum()
    report["max_missing_streak"] = int(streak.max()) if len(streak) else 0
    report["unresolved_cells"] = int(clean[COLUMNS].isna().sum().sum())
    report["outlier_coverage"] = float(clean.outlier_evaluated.mean()) if len(clean) else 0.0
    result["quality_score"] = round(float(report["validity_score"] * report["completeness_score"] * report["outlier_score"]), 4)
    result["accepted"] = bool(len(clean) and result["quality_score"] >= threshold
        and not bad.any() and not report["post_invalid_rows"]
        and not report["unresolved_cells"] and report["max_missing_streak"] <= max_gap
        and report["outlier_evaluated"] > 0)
    result["summary"] = generate_quality_summary(result)
    return result
