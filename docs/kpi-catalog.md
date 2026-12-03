# KPI catalogue and DAX reference

All expressions below are intended as **measures** unless explicitly described as calculated columns. Create each expression separately through **Modeling → New measure**. Update table/column names if the imported model differs.

## Definitions and grains

| KPI | Definition | Fact grain | Unit / interpretation |
|---|---|---|---|
| Total Loads | Distinct `loads[load_id]` | Load | Count of loads in current filter context |
| Total Trips | Distinct `trips[trip_id]` | Trip | Count of trips |
| Total Delivery Events | Distinct `delivery_events[event_id]` | Event | All event types, not just completed deliveries |
| Total Deliveries | Distinct load IDs for event type Delivery | Delivery event/load | Count of delivered loads; validate one Delivery event per load |
| On-Time Delivery % | On-time delivered loads / delivered loads | Delivery event/load | Uses source `on_time_flag` business definition |
| Average Late Delivery Delay | Average positive actual-minus-scheduled time for Delivery events | Delivery event | Hours; positive delays only |
| Detention Rate % | Delivered loads with detention > 0 / delivered loads | Delivery event/load | Share of delivered loads with positive detention |
| Revenue | Sum of `loads[revenue]` | Load | Source currency; verify whether other charges are included |
| Revenue per Load | Revenue / distinct loads | Load | Source currency per load |
| Revenue per Mile | Revenue / trip miles | Load + trip | Cross-fact ratio; interpret only with aligned date/route scope |
| Total Fuel Cost | Sum of purchase transaction cost | Fuel purchase | Source currency, purchase-date basis |
| Weighted Fuel Price | Fuel cost / purchased gallons | Fuel purchase | Currency per gallon |
| Actual Fleet MPG | Trip miles / trip fuel gallons used | Trip | Miles per gallon, consumption basis |
| Fuel Spend per Trip Mile | Fuel purchase spend / trip miles | Purchase + trip | Period-level proxy; purchase and dispatch dates may differ |
| Maintenance Cost | Sum of maintenance total cost | Maintenance event | Source currency |
| Maintenance Cost per Mile | Maintenance cost / trip miles | Maintenance + trip | Period-level proxy; cost and mileage dates may differ |
| Fleet Utilisation % | Average truck-month utilisation rate | Truck-month | Equal-weight average unless a valid weighting denominator is supplied |
| Incidents per 1,000 Trips | Incidents × 1,000 / trips | Incident + trip | Exposure-normalised safety indicator |
| Weighted Driver MPG | Driver-month miles / driver-month fuel gallons | Driver-month | Weighted across driver-month rows |

## Core operational measures

```DAX
Total Loads =
DISTINCTCOUNT('loads'[load_id])

Total Trips =
DISTINCTCOUNT('trips'[trip_id])

Total Delivery Events =
DISTINCTCOUNT('delivery_events'[event_id])

Total Deliveries =
CALCULATE(
    DISTINCTCOUNT('delivery_events'[load_id]),
    'delivery_events'[event_type] = "Delivery"
)

On Time Deliveries =
CALCULATE(
    DISTINCTCOUNT('delivery_events'[load_id]),
    'delivery_events'[event_type] = "Delivery",
    'delivery_events'[on_time_flag] = TRUE()
)

Late Deliveries =
CALCULATE(
    DISTINCTCOUNT('delivery_events'[load_id]),
    'delivery_events'[event_type] = "Delivery",
    'delivery_events'[on_time_flag] = FALSE()
)

On Time Delivery % =
DIVIDE([On Time Deliveries], [Total Deliveries], 0)

Late Delivery % =
DIVIDE([Late Deliveries], [Total Deliveries], 0)

Total Miles =
SUM('trips'[actual_distance_miles])

Total Trip Hours =
SUM('trips'[actual_duration_hours])

Total Idle Hours =
SUM('trips'[idle_time_hours])
```

## Delivery and detention measures

```DAX
Average Delivery Delay Hours =
AVERAGEX(
    FILTER(
        'delivery_events',
        'delivery_events'[event_type] = "Delivery"
            && NOT ISBLANK('delivery_events'[scheduled_datetime])
            && NOT ISBLANK('delivery_events'[actual_datetime])
    ),
    DATEDIFF(
        'delivery_events'[scheduled_datetime],
        'delivery_events'[actual_datetime],
        MINUTE
    ) / 60
)

Average Late Delivery Delay Hours =
AVERAGEX(
    FILTER(
        'delivery_events',
        'delivery_events'[event_type] = "Delivery"
            && NOT ISBLANK('delivery_events'[scheduled_datetime])
            && NOT ISBLANK('delivery_events'[actual_datetime])
            && 'delivery_events'[actual_datetime] > 'delivery_events'[scheduled_datetime]
    ),
    DATEDIFF(
        'delivery_events'[scheduled_datetime],
        'delivery_events'[actual_datetime],
        MINUTE
    ) / 60
)

Total Detention Minutes =
CALCULATE(
    SUM('delivery_events'[detention_minutes]),
    'delivery_events'[event_type] = "Delivery"
)

Total Detention Hours =
DIVIDE([Total Detention Minutes], 60, 0)

Deliveries with Detention =
CALCULATE(
    DISTINCTCOUNT('delivery_events'[load_id]),
    'delivery_events'[event_type] = "Delivery",
    'delivery_events'[detention_minutes] > 0
)

Detention Rate % =
DIVIDE([Deliveries with Detention], [Total Deliveries], 0)

Average Detention Minutes =
CALCULATE(
    AVERAGE('delivery_events'[detention_minutes]),
    'delivery_events'[event_type] = "Delivery"
)
```

## Commercial and customer measures

```DAX
Total Revenue =
SUM('loads'[revenue])

Total Fuel Surcharge =
SUM('loads'[fuel_surcharge])

Total Accessorial Charges =
SUM('loads'[accessorial_charges])

Revenue per Load =
DIVIDE([Total Revenue], [Total Loads], 0)

Customer Revenue % =
DIVIDE(
    [Total Revenue],
    CALCULATE([Total Revenue], REMOVEFILTERS('customers')),
    0
)

Customer Revenue Rank =
RANKX(ALL('customers'[customer_name]), [Total Revenue], , DESC, DENSE)
```

Do not calculate a combined freight revenue by adding `revenue`, `fuel_surcharge` and `accessorial_charges` until it is confirmed whether `revenue` already includes those components.

## Route measures

```DAX
Total Routes =
DISTINCTCOUNT('routes'[route_id])

Average Typical Distance Miles =
AVERAGE('routes'[typical_distance_miles])

Average Actual Distance Miles =
AVERAGE('trips'[actual_distance_miles])

Distance Variance % =
DIVIDE(
    [Average Actual Distance Miles] - [Average Typical Distance Miles],
    [Average Typical Distance Miles],
    0
)

Typical Transit Hours =
AVERAGE('routes'[typical_transit_days]) * 24

Average Actual Trip Hours =
AVERAGE('trips'[actual_duration_hours])

Transit Time Variance % =
DIVIDE(
    [Average Actual Trip Hours] - [Typical Transit Hours],
    [Typical Transit Hours],
    0
)

Revenue per Mile =
DIVIDE([Total Revenue], [Total Miles], 0)
```

## Fuel and fleet measures

```DAX
Total Fuel Gallons Purchased =
SUM('fuel_purchases'[gallons])

Total Fuel Cost =
SUM('fuel_purchases'[total_cost])

Weighted Average Fuel Price per Gallon =
DIVIDE([Total Fuel Cost], [Total Fuel Gallons Purchased], 0)

Total Trip Fuel Used Gallons =
SUM('trips'[fuel_gallons_used])

Actual Fleet MPG =
DIVIDE([Total Miles], [Total Trip Fuel Used Gallons], 0)

Gallons per 100 Miles =
DIVIDE([Total Trip Fuel Used Gallons] * 100, [Total Miles], 0)

Fuel Spend per Trip Mile =
DIVIDE([Total Fuel Cost], [Total Miles], 0)

Fleet Utilisation % =
AVERAGE('truck_utilisation_metrics'[utilization_rate])

Fleet Downtime Hours =
SUM('truck_utilisation_metrics'[downtime_hours])
```

Use trip consumption (`fuel_gallons_used`) for MPG. Use fuel purchase records for expenditure and weighted purchase price. These are different processes and should not be silently combined.

## Maintenance and safety measures

```DAX
Total Maintenance Cost =
SUM('maintenance_records'[total_cost])

Maintenance Events =
DISTINCTCOUNT('maintenance_records'[id])

Maintenance Downtime Hours =
SUM('maintenance_records'[downtime_hours])

Maintenance Cost per Mile (Period Proxy) =
DIVIDE([Total Maintenance Cost], [Total Miles], 0)

Total Safety Incidents =
DISTINCTCOUNT('safety_incidents'[incident_id])

Preventable Incidents =
CALCULATE(
    [Total Safety Incidents],
    'safety_incidents'[preventable_flag] = TRUE()
)

At Fault Incidents =
CALCULATE(
    [Total Safety Incidents],
    'safety_incidents'[at_fault_flag] = TRUE()
)

Injury Incidents =
CALCULATE(
    [Total Safety Incidents],
    'safety_incidents'[injury_flag] = TRUE()
)

Incidents per 1000 Trips =
DIVIDE([Total Safety Incidents] * 1000, [Total Trips], 0)
```

## Driver monthly measures

```DAX
Driver Trips =
SUM('driver_monthly_metrics'[trips_completed])

Driver Miles =
SUM('driver_monthly_metrics'[total_miles])

Driver Revenue =
SUM('driver_monthly_metrics'[total_revenue])

Driver Fuel Gallons =
SUM('driver_monthly_metrics'[total_fuel_gallons])

Weighted Driver MPG =
DIVIDE([Driver Miles], [Driver Fuel Gallons], 0)

Average Driver Idle Hours =
AVERAGE('driver_monthly_metrics'[average_idle_hours])
```

## Validation rules

- If Loads, Trips and Deliveries are equal, validate their keys and row grain; equality may reflect one load/one trip/one delivery but should not be assumed.
- If a measure repeats across Customer/Route/Truck rows, inspect whether the relevant dimension actually filters the fact table.
- If a monthly measure is blank or repeated, inspect the month-start date key, relationship activity, data type and matching date values.
- Check that `On Time Deliveries + Late Deliveries` reconciles to Total Deliveries only if all delivery flags are nonblank and mutually exclusive.
- Do not interpret maintenance cost by route unless it has been allocated through a documented method; maintenance is directly attributed to trucks in the supplied schema.
