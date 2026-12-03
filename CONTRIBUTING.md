# Contributing

Thank you for helping improve the Logistics Operations Analytics project.

## Development workflow

1. Create a feature branch from `main`.
2. Keep changes focused and explain the business question the change addresses.
3. For DAX changes, update the KPI catalog with grain, numerator, denominator, unit and known limitations.
4. For data-model changes, update the Mermaid model and relationship matrix.
5. For Python changes, add or update tests and run `pytest`.
6. Do not commit raw data, PBIX files containing embedded data, credentials, fuel-card numbers or personal information.
7. Add real report screenshots only after checking that they contain no confidential information.

## DAX conventions

- Use explicit measure names and table-qualified column references.
- Prefer measures over calculated columns for aggregations.
- Keep date relationships active and single-direction wherever possible.
- Avoid bidirectional fact-to-fact relationships.
- State whether a measure counts events, loads, trips, driver-months or truck-months.
- Do not label an allocation or proxy as an actual observed cost.

## Pull requests

Include the business purpose, affected tables/measures, validation performed and screenshots where visual layout changes are involved. Never include screenshots containing sensitive operational records.
