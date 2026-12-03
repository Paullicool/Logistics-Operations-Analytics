# Data model and relationship design

## Modelling approach

Use a star-schema-oriented semantic model. Dimensions should filter facts through **single-direction, one-to-many** relationships. The Date dimension should connect directly to each dated fact using a date-only column.

Do not restore active fact-to-fact relationships simply to pass filters. The source keys (`load_id`, `trip_id`) can remain in the fact tables and be used for validation or DAX where appropriate.

## Table grain

| Table | Expected grain | Primary/business key |
|---|---|---|
| `customers` | One row per customer | `customer_id` |
| `drivers` | One row per driver | `driver_id` |
| `facilities` | One row per facility | `facility_id` |
| `routes` | One row per route | `route_id` |
| `trucks` | One row per truck | `truck_id` |
| `trailers` | One row per trailer | `trailer_id` |
| `loads` | One row per load | `load_id` |
| `trips` | One row per trip | `trip_id` |
| `delivery_events` | One row per delivery/event record | `event_id` |
| `fuel_purchases` | One row per fuel transaction | `fuel_purchase_id` |
| `maintenance_records` | One row per maintenance event | `id` |
| `safety_incidents` | One row per safety incident | `incident_id` |
| `driver_monthly_metrics` | One row per driver per month | `driver_id` + `month` (expected composite grain) |
| `truck_utilisation_metrics` | One row per truck per month | `truck_id` + `month` (expected composite grain) |

Confirm these grains with uniqueness tests. A field named `id` or `*_id` is not automatically unique without validation.

## Recommended relationships

All relationships below should use **Single** cross-filter direction and be active unless noted otherwise. The dimension key must be unique.

| One side (dimension) | Many side (fact) | Key on fact | Date/relationship note |
|---|---|---|---|
| `Date Table[Date]` | `loads` | `Load Date` | `load_date` converted to Date |
| `Date Table[Date]` | `trips` | `Trip Date` | `dispatch_date` converted to Date |
| `Date Table[Date]` | `delivery_events` | `Delivery Date` | `actual_datetime` converted to Date for delivery-event reporting |
| `Date Table[Date]` | `fuel_purchases` | `Fuel Date` | `purchase_date` converted to Date |
| `Date Table[Date]` | `maintenance_records` | `maintenance_date` | Date type |
| `Date Table[Date]` | `safety_incidents` | `incident_date` | Date type |
| `Date Table[Date]` | `driver_monthly_metrics` | `Metric Month` | First day of the reporting month |
| `Date Table[Date]` | `truck_utilisation_metrics` | `Utilisation Month` | First day of the reporting month |
| `customers[customer_id]` | `loads` | `customer_id` | Customer dimension |
| `customers[customer_id]` | `delivery_events` | `Customer ID` | Derived from matching `load_id`; validate lookup completeness |
| `routes[route_id]` | `loads` | `route_id` | Route dimension |
| `routes[route_id]` | `trips` | `Route ID` | Derived from matching trip `load_id` |
| `routes[route_id]` | `delivery_events` | `Route ID` | Derived from matching event `load_id` |
| `facilities[facility_id]` | `delivery_events` | `facility_id` | Facility dimension |
| `drivers[driver_id]` | `trips` | `driver_id` | Driver dimension |
| `drivers[driver_id]` | `fuel_purchases` | `driver_id` | Driver dimension |
| `drivers[driver_id]` | `safety_incidents` | `driver_id` | Driver dimension |
| `drivers[driver_id]` | `driver_monthly_metrics` | `driver_id` | Driver-month fact |
| `trucks[truck_id]` | `trips` | `truck_id` | Truck dimension |
| `trucks[truck_id]` | `fuel_purchases` | `truck_id` | Truck dimension |
| `trucks[truck_id]` | `maintenance_records` | `truck_id` | Truck dimension |
| `trucks[truck_id]` | `safety_incidents` | `truck_id` | Truck dimension |
| `trucks[truck_id]` | `truck_utilisation_metrics` | `truck_id` | Truck-month fact |
| `trailers[trailer_id]` | `trips` | `trailer_id` | Trailer dimension |

## Derived keys

These are examples based on the supplied column headers. Prefer Power Query transformations over DAX calculated columns for large models when practical.

```DAX
-- In delivery_events
Customer ID =
LOOKUPVALUE(
    'loads'[customer_id],
    'loads'[load_id], 'delivery_events'[load_id]
)

Route ID =
LOOKUPVALUE(
    'loads'[route_id],
    'loads'[load_id], 'delivery_events'[load_id]
)

-- In trips
Route ID =
LOOKUPVALUE(
    'loads'[route_id],
    'loads'[load_id], 'trips'[load_id]
)
```

`LOOKUPVALUE` expects one matching value. If `loads[load_id]` is not unique, resolve the duplicate grain in Power Query or create a proper bridge; do not suppress the error by arbitrarily choosing a route/customer.

## Why not connect facts directly?

The model should generally avoid active relationships such as:

- `loads[load_id]` → `trips[load_id]`
- `loads[load_id]` → `delivery_events[load_id]`
- `trips[trip_id]` → `safety_incidents[trip_id]`
- `fuel_purchases[trip_id]` → `trips[trip_id]`

The entities are related operationally, but active fact-to-fact joins can create multiple filter routes when Date, Driver, Truck, Customer or Route also filter both facts. Use conformed dimensions and derived keys. If trip-level incident drill-through is essential, consider a dedicated `DimTrip` dimension with one-to-many relationships to both `trips` and `safety_incidents`, and validate that it does not introduce another ambiguous route.

## Date semantics

The Date Table filters each fact according to its own event date:

- Loads: `load_date` (load-created/recorded date).
- Trips: `dispatch_date` (trip departure/dispatch date).
- Delivery Events: `actual_datetime` date (actual event date; filter event type to Delivery in delivery measures).
- Fuel Purchases: `purchase_date` (purchase transaction date).
- Maintenance: `maintenance_date`.
- Safety: `incident_date`.
- Monthly facts: first day of the reporting month.

Consequently, a month slicer can represent different operational events in each fact. For example, September revenue by load date and September deliveries by actual delivery date are not necessarily the same cohort. Document this in report tooltips or page notes.

## Monthly fact tables

`driver_monthly_metrics` and `truck_utilisation_metrics` are monthly-grain tables. Their date key should be the first day of each month (e.g. 2022-08-01). Use Year, Month or Year-Month slicers for monthly reporting. A daily Date slicer on any other day in the month will not match a month-start fact key.
