# Verification and release checklist

## Evidence

- CI run [#4](https://github.com/Abhis2322/market-data-pipeline/actions/runs/47308275297): successful.
- Local MSFT 2024 run: 252 sessions, 5 flagged returns, 188 evaluated returns, 98.01% score, grade B, accepted, no missing closes or invalid rows. Reviewed user-provided dashboard export.
- Dashboard upgrade: user confirmed local launch. Detailed new layout not independently inspected.
- Docker: deliberately excluded from runtime acceptance criteria.

## Source review scope

Reviewed provider, CLI, validation, adjustment, outlier, storage and quality gate source. No hardcoded credentials observed in reviewed files. Generated runs and environment files are gitignored. This is not an exhaustive history scan or dependency vulnerability audit.

Known limitations: imputation can bias derived statistics; the maximum gap is an acceptance gate, not a fill cap. The score denominator includes unevaluated returns; coverage is separately reported. Missing prior-session prices for dividend adjustment can fail a run rather than silently assume a price. Only Yahoo Finance is supported, and no point-in-time universe is maintained. Storage snapshots are not fully transactional across files and SQLite.

## Publication

Review third-party educational material and provider terms before publishing. Only original project code and independently authored documentation should be licensed for redistribution. Do not commit downloaded market data or private dashboard exports without checking rights. Create the GitHub release after final CI succeeds.
