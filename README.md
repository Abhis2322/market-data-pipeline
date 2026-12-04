# Live Market Data Pipeline

A daily OHLCV market data quality pipeline under development.

## Current status

- Sections 0–1: missing-value counting, OHLCV construction, simple and log returns, annualized rolling volatility, and basic structural validation.
- Planned: gap detection and imputation, robust outlier detection, corporate actions, independent market data retrieval, and quality reporting.

The structural validator currently checks the five price/volume inequalities, not full schema or data completeness. Validate prices before calculating derived metrics. The `realized_vol_20d` name follows the exercise contract even when the window argument is changed.

## Development setup (Windows PowerShell)

Use Python 3.11 or 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

No API credentials are required for the synthetic unit tests. Live data retrieval is not implemented yet.
