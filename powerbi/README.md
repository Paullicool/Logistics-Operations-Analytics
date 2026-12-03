# Power BI assets

- `dax/` contains the Date Table, date/derived-key examples, reusable KPI measures and validation measures. Create each DAX expression separately in Power BI Desktop.
- `power-query/` contains M snippets for date-only fields and monthly date keys. Apply snippets as individual transformations and change `#"Previous Step"` to the actual preceding step in your query.
- `theme/` contains an importable Power BI JSON theme.

The report file itself is not included. Save a PBIP source project locally when supported, review its contents for sensitive metadata, and commit only approved text-based report assets. Do not commit private PBIX files.
