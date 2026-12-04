# Live Market Data Pipeline

A daily US equity batch ingestion and data-quality application. It retrieves Yahoo Finance daily bars, aligns them to exchange sessions, applies corporate-action and missing-data processing, computes returns and volatility, flags anomalies and records a quality verdict.

![CI](https://github.com/Abhis2322/market-data-pipeline/actions/workflows/ci.yml/badge.svg)

## Verified demonstration

A local run for MSFT covering 2024-01-01 through 2025-01-01 (exclusive) produced the following results on December 4, 2026:

| Metric | Observed result |
|---|---:|
| Sessions | 252 |
| Quality score | 98.01% (B) |
| Gate | Accepted |
| Completeness / validity | 100% / 100% |
| Flagged returns | 5 |
| Evaluated returns | 188 |
| Evaluation coverage | 74.60% |
| Missing closes / invalid rows | 0 / 0 |

These are observed historical run metrics, not guarantees about future data. The dashboard offers instrument selection, run comparisons, price and return charts, exceptions and downloadable audit reports. Raw market data is not distributed with this repository.

## Quick start

Python 3.11 or 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,dashboard,research]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m market_data.cli AAPL MSFT --start 2024-01-01 --end 2025-01-01
.\.venv\Scripts\python.exe -m streamlit run dashboard.py
```

On Linux/macOS use `.venv/bin/python`. The end date is exclusive. Choose the correct exchange calendar and only request periods when the instrument was listed. Use completed sessions, not an in-progress trading day. The CLI returns nonzero if any instrument fails or is rejected.

## Architecture

```mermaid
flowchart TD
    A[Yahoo Finance daily bars] --> B[Exchange session alignment]
    B --> C[Structural checks]
    C --> D[Corporate actions]
    D --> E[Gap filling]
    E --> F[Returns and volatility]
    F --> G[Trailing MAD anomaly detection]
    G --> H[Quality score and acceptance gate]
    H --> I[CSV / Parquet / JSON]
    H --> J[SQLite run history]
    I --> K[Streamlit dashboard]
```

## Outputs

Each run has a unique ID and directory under `runs/` containing original provider bars, processed CSV and Parquet files, and JSON metrics, verdict and configuration. The SQLite database indexes completed run snapshots. A rejected run is retained for inspection, not certified for model consumption.

## Quality policy

The score multiplies completeness, validity and the fraction of available returns not flagged. The acceptance gate additionally requires no raw or post-processing invalid rows, no unresolved OHLCV cells, a missing streak within the configured limit, and at least one evaluated return. Outlier coverage is reported separately. A score of 1 is not evidence of perfect data.

Yahoo OHLC bars are already split-adjusted; the adapter applies dividend adjustments only. The raw split engine is available for genuinely unadjusted input. Never mix dividend and price units. The core exercise functions retain their original contracts; the application wraps them in additional validation and reporting.

## Docker (optional; runtime unverified)

```sh
docker build -t market-data .
docker run --rm -v "$(pwd)/runs:/app/runs" market-data AAPL --start 2024-01-01 --end 2025-01-01
```

## Limitations

This is a research/portfolio project, not an institutional-grade data service. Yahoo availability and data rights are external constraints; review provider terms before redistribution or commercial use. No real-time streaming, independent vendor reconciliation, historical constituent database or delisting recovery is provided. Synthetic volume is not evidence of no trades. Forward filling can distort returns; imputed rows are flagged and long gaps are rejected. Historical corporate action metadata may be incomplete. MAD uses historical standard deviation when its robust scale degenerates. The calendar identifies expected sessions, not instrument-specific halts. CI tests use synthetic fixtures; live provider access requires a separate network-enabled smoke test.

## Release and verification

Python 3.11 and 3.12 CI passed for the dashboard upgrade; the live MSFT run and original dashboard were reviewed from local output. The upgraded dashboard was reported running locally. Docker execution is out of scope. See [release notes](CHANGELOG.md) and [verification details](docs/verification.md).

See [design notes](docs/design.md) and [research notebook](notebooks/analysis.ipynb).
