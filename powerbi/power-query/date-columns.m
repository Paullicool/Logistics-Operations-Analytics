// Power Query M examples. Apply as separate steps to the relevant query.
// Prefer creating these date-only keys in Power Query over DAX calculated columns.

// 1) delivery_events: Date.From removes the time component.
= Table.AddColumn(
    #"Previous Step",
    "Delivery Date",
    each Date.From([actual_datetime]),
    type date
)

// 2) fuel_purchases
= Table.AddColumn(
    #"Previous Step",
    "Fuel Date",
    each Date.From([purchase_date]),
    type date
)

// 3) trips
= Table.AddColumn(
    #"Previous Step",
    "Trip Date",
    each Date.From([dispatch_date]),
    type date
)

// 4) loads
= Table.AddColumn(
    #"Previous Step",
    "Load Date",
    each Date.From([load_date]),
    type date
)

// 5) monthly fact tables: normalise to first day of month.
= Table.AddColumn(
    #"Previous Step",
    "Metric Month",
    each Date.StartOfMonth(Date.From([month])),
    type date
)

// For truck_utilisation_metrics, use the same expression but name the result
// "Utilisation Month". For maintenance_records and safety_incidents, use
// Date.From([maintenance_date]) and Date.From([incident_date]) respectively.
