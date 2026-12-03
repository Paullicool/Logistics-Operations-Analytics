# Power BI setup and implementation

## 1. Load and name tables

Import the 14 operational tables. Keep stable, lower-case table names where possible:

`customers`, `delivery_events`, `driver_monthly_metrics`, `drivers`, `facilities`, `fuel_purchases`, `loads`, `maintenance_records`, `routes`, `safety_incidents`, `trailers`, `trips`, `truck_utilisation_metrics`, `trucks`.

Keep ID fields as Text. Do not remove leading zeros from identifiers.

## 2. Prepare date-only columns

Where possible, create these in Power Query using `Date.From`:

| Table | Source | Result column |
|---|---|---|
| `loads` | `load_date` | `Load Date` |
| `trips` | `dispatch_date` | `Trip Date` |
| `delivery_events` | `actual_datetime` | `Delivery Date` |
| `fuel_purchases` | `purchase_date` | `Fuel Date` |
| `maintenance_records` | `maintenance_date` | use source field if Date; otherwise convert |
| `safety_incidents` | `incident_date` | use source field if Date; otherwise convert |
| `driver_monthly_metrics` | `month` | `Metric Month` (month start) |
| `truck_utilisation_metrics` | `month` | `Utilisation Month` (month start) |

M examples are in `powerbi/power-query/date-columns.m`.

## 3. Create Date Table

Use `powerbi/dax/00_date_table.dax`. Create it with **Modeling → New table**, mark `Date Table[Date]` as the Date Table, and confirm the date range covers all operational records. Sort Month by Month Number and Year Month by Year Month Sort.

## 4. Build relationships

Follow `docs/data-model.md`. Use one-to-many and single-direction relationships. The Date dimension is on the `1` side. Ensure fact-side date keys are at the same Date data type and match the date grain.

Do not create active fact-to-fact relationships for `Loads ↔ Trips`, `Loads ↔ Delivery Events`, `Trips ↔ Safety Incidents` or `Fuel Purchases ↔ Trips` if they create alternate filter paths. Keep business IDs in each table and use conformed dimensions/derived keys instead.

## 5. Add derived Customer and Route keys

The DAX examples are in `powerbi/dax/01_date_and_derived_columns.dax`. For performance, prefer a Power Query merge from `loads` into `delivery_events` and `trips` on `load_id`, expanding only `customer_id` and/or `route_id`. Validate that `loads[load_id]` is unique before using `LOOKUPVALUE` or a merge that expects one row per key.

## 6. Import report theme

Power BI Desktop → **View → Themes → Browse for themes** → select `powerbi/theme/logistics-theme.json`.

## 7. Add measures

The DAX measure scripts are organised by domain under `powerbi/dax/`. Each expression is a separate measure; create each through **Modeling → New measure**. If your actual field names differ, update the formula to your imported schema.

## 8. Validate before dashboard styling

Create a validation table with Date Table Year and Year-Month, plus loads, trips, delivery events, deliveries, on-time deliveries, late deliveries, revenue, fuel cost, miles, maintenance cost and safety incidents. Check that each measure changes at the expected event date and entity grain. Use the data-quality script to confirm key uniqueness and orphan counts.

## 9. Save a source-controllable Power BI project

Where supported by your installed Power BI Desktop version, save as a Power BI Project (`.pbip`) and enable the PBIP project structure. Commit the text-based report/model source files after reviewing them for secrets and embedded data. Do not commit a PBIX file containing private source data. Keep local cache and settings out of Git.

## 10. Publish

Publish only to an approved Power BI workspace. Apply workspace permissions, row-level security and data-source credentials as required by the organisation. GitHub access and Power BI Service access are separate permissions.
