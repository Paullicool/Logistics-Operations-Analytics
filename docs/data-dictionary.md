# Data dictionary (observed column inventory)

This inventory is based on the table headers supplied during project setup. It is a working dictionary, not a substitute for inspecting the source data and confirming data types, nullability, unique keys and business definitions.

| Table | Fields used by this project | Intended use |
|---|---|---|
| `customers` | `customer_id`, `customer_name`, `customer_type`, `credit_terms_days`, `primary_freight_type`, `account_status`, `contract_start_date`, `annual_revenue_potential` | Customer dimension and customer portfolio analysis |
| `delivery_events` | `event_id`, `load_id`, `trip_id`, `event_type`, `facility_id`, `scheduled_datetime`, `actual_datetime`, `detention_minutes`, `on_time_flag`, `location_city`, `location_state` | Event-level delivery, delay, detention and service KPIs |
| `driver_monthly_metrics` | `driver_id`, `month`, `trips_completed`, `total_miles`, `total_revenue`, `average_mpg`, `total_fuel_gallons`, `on_time_delivery_rate`, `average_idle_hours` | Monthly driver performance snapshot |
| `drivers` | `driver_id` plus driver descriptive/employment fields | Driver dimension |
| `facilities` | `facility_id` plus facility descriptive/location fields | Facility dimension |
| `fuel_purchases` | `fuel_purchase_id`, `trip_id`, `truck_id`, `driver_id`, `purchase_date`, `location_city`, `location_state`, `gallons`, `price_per_gallon`, `total_cost`, `fuel_card_number` | Fuel purchase transactions and expenditure |
| `loads` | `load_id`, `customer_id`, `route_id`, `load_date`, `revenue`, `fuel_surcharge`, `accessorial_charges`, `weight_lbs`, `pieces` and load status/type fields | Load and commercial fact |
| `maintenance_records` | `id`, `truck_id`, `maintenance_date`, `maintenance_type`, `odometer_reading`, `labor_hours`, `labor_cost`, `parts_cost`, `total_cost`, `facility_location`, `downtime_hours`, `service_description` | Maintenance and downtime fact |
| `routes` | `route_id`, `origin_city`, `origin_state`, `destination_city`, `destination_state`, `typical_distance_miles`, `base_rate_per_mile`, `fuel_surcharge_rate`, `typical_transit_days` | Route dimension |
| `safety_incidents` | `incident_id`, `trip_id`, `truck_id`, `driver_id`, `incident_date`, `incident_type`, `location_city`, `location_state`, `at_fault_flag`, `injury_flag`, `vehicle_damage_cost`, `cargo_damage_cost`, `claim_amount`, `preventable_flag`, `description` | Safety incident and claim analysis |
| `trailers` | `trailer_id` plus trailer descriptive/status fields | Trailer dimension |
| `trips` | `trip_id`, `load_id`, `driver_id`, `truck_id`, `trailer_id`, `dispatch_date`, `actual_distance_miles`, `actual_duration_hours`, `fuel_gallons_used`, `average_mpg`, `idle_time_hours`, `trip_status` | Trip movement and consumption fact |
| `truck_utilisation_metrics` | `truck_id`, `month`, `trips_completed`, `total_miles`, `total_revenue`, `average_mpg`, `maintenance_events`, `maintenance_cost`, `downtime_hours`, `utilization_rate` | Monthly truck utilisation snapshot |
| `trucks` | `truck_id` plus vehicle/unit/status fields | Truck dimension |

## Data types to confirm

- Date/time: `actual_datetime`, `scheduled_datetime`, `purchase_date`, `load_date`, `dispatch_date`, `maintenance_date`, `incident_date`.
- Monthly date or text: `driver_monthly_metrics[month]`, `truck_utilisation_metrics[month]`.
- Boolean: `on_time_flag`, `at_fault_flag`, `injury_flag`, `preventable_flag`.
- Numeric: monetary fields, miles, gallons, hours, rates, weights and pieces.
- Keys: import IDs as Text to preserve leading zeros and prevent numeric coercion.

## Known semantic questions to resolve

1. Does one `load_id` represent one customer delivery, or can a load be split across deliveries?
2. Is there exactly one `event_type = "Delivery"` event per delivered load?
3. Does `on_time_flag` treat early arrivals as on-time, or does it follow a delivery appointment window?
4. Does `loads[revenue]` already include fuel surcharge and accessorial charges?
5. Is `utilization_rate` stored as a fraction (0–1) or percentage points (0–100)? What is its denominator?
6. Are trip fuel gallons consumed aligned to dispatch dates, and are fuel purchase records reconciled to fuel inventory?
7. Are the monthly fact tables one row per entity per month?
8. What currency is used for each monetary field?
