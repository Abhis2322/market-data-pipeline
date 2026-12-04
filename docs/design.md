# Design decisions

- Daily batch processing, one instrument per run snapshot.
- Preserve original provider bars separately from aligned/processed bars.
- Use exchange session labels rather than weekdays to find missing sessions.
- Keep the original educational modules importable; package adapters and application logic in market_data.
- Reject duplicate or unordered timestamps rather than silently choosing a record.
- Quarantine structurally invalid runs; never equate anomaly flags with confirmed erroneous prints.
- Compute returns after corporate actions and imputation; report outlier evaluation coverage.
- Keep one provider and local persistence; extend only when a real requirement warrants it.
- No claim of survivorship-bias elimination: point-in-time instrument membership is unavailable.
- CLI options are the configuration interface. Scheduling is delegated to an external scheduler.
