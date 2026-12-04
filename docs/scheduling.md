# Scheduling

Use an external scheduler (Windows Task Scheduler, cron, or a hosted job runner) to call the installed market-data CLI after the market closes. Specify an exclusive end date after the last completed session and a sufficient historical lookback for the rolling detector. Keep output on persistent storage and alert on nonzero exit codes. Do not treat an in-progress daily bar as complete. No recurring job is enabled by default.

Example manual run: `market-data AAPL MSFT --start 2024-01-01 --end 2025-01-01 --output runs`.
