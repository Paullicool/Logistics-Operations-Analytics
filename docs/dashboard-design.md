# Dashboard design specification

## Report-wide experience

- Four primary report pages with a consistent header, page navigation and restrained colour palette.
- Synchronise the Year and Month slicers across the four pages where date semantics are acceptable.
- Keep entity-specific slicers local to the relevant page (Customer/Route, Truck, Driver/Facility).
- Add report tooltips for supporting denominators and definitions.
- Use Page Navigator for page navigation and drill-through for Customer, Route, Truck and Driver detail.
- Use single-select or multi-select slicers deliberately; make clear when a visual is filtered.
- Use visual-level Top N filters for ranked charts. “Top” means highest value; for lower-is-better measures use Bottom N or explicitly sort ascending.

## Page 1 — Executive Overview

**Question:** How is the logistics operation performing overall?

### KPI cards

- Total Loads
- Total Trips
- Total Deliveries
- On Time Delivery %
- Total Revenue
- Total Miles
- Fleet Utilisation %
- Total Safety Incidents

### Visuals

1. Monthly Revenue Trend — line chart, Year-Month versus Total Revenue.
2. On-Time Delivery Trend — line chart, Year-Month versus On Time Delivery %.
3. Fuel Cost per Mile Trend — line chart, Year-Month versus Fuel Cost per Mile (label as a spend-to-mile proxy unless fuel inventory timing is reconciled).
4. Monthly Operations Matrix — loads, trips, deliveries, on-time %, revenue, fuel spend, maintenance cost and incidents.

### Slicers

Year, Month, Facility. Optional: Customer or Route if they fit the intended executive use.

## Page 2 — Delivery & Route Performance

**Question:** Are deliveries reliable, and which routes need attention?

### KPI cards

- Total Deliveries
- On Time Delivery %
- Late Delivery %
- Average Late Delivery Delay Hours
- Detention Rate %
- Average Detention Minutes
- Total Miles
- Revenue per Mile

### Visuals

1. Monthly Deliveries — line chart.
2. On-Time vs Late Deliveries — stacked column chart by Year-Month.
3. Top Routes by Revenue — horizontal bar chart, Top 10.
4. Route On-Time Performance — horizontal bar chart, Top/Bottom N as appropriate.
5. Revenue per Mile vs On-Time % — scatter chart by route, bubble size = loads.
6. Route matrix — loads, trips, revenue, revenue/load, revenue/mile, on-time %, detention %, actual/typical distance and MPG.

### Slicers

Year, Month, Customer, Route, Facility, Origin/Destination State.

## Page 3 — Fleet, Fuel & Maintenance

**Question:** How effectively are trucks being used, fuelled and maintained?

### KPI cards

- Total Miles
- Total Trips
- Fleet Utilisation %
- Total Idle Hours
- Actual Fleet MPG
- Total Fuel Cost
- Fuel Cost per Mile
- Total Maintenance Cost

### Visuals

1. Fleet Utilisation Trend — line chart by Year-Month.
2. Fuel Purchase Spend Trend — line chart by purchase month.
3. Truck Fuel Efficiency — horizontal bar chart by truck.
4. Maintenance Cost by Truck — horizontal bar chart.
5. Utilisation vs Maintenance Cost per Mile — scatter chart by truck.
6. Truck matrix — trips, miles, utilisation, MPG, fuel spend/mile, maintenance cost, maintenance events and downtime.

### Slicers

Year, Month, Truck, Facility (where applicable).

## Page 4 — Driver & Safety

**Question:** How are drivers performing and what safety patterns require attention?

### KPI cards

- Driver Trips
- Driver Miles
- Driver Revenue
- Weighted Driver MPG
- Average Driver Idle Hours
- Total Safety Incidents
- Preventable Incidents
- Incidents per 1,000 Trips

### Visuals

1. Driver Revenue — horizontal bar chart by driver.
2. Driver Trips — horizontal bar chart by driver.
3. Safety Incidents by Driver — horizontal bar chart with incident count and supporting tooltips.
4. Driver Idle Hours vs MPG — scatter chart by driver.
5. Driver matrix — trips, miles, revenue, weighted MPG, idle hours, incidents, preventable incidents and injury incidents.

### Slicers

Year, Month, Driver, Truck.

## Visual design guidance

- Use 16:9 report canvas and align visuals to a consistent grid.
- Reserve the top band for title, navigator and primary slicers.
- Use a maximum of 6–8 KPI cards on a page; avoid overcrowding.
- Use line charts for chronological trends and horizontal bars for rankings.
- Display clear units: miles, gallons, hours, USD (or confirmed currency), MPG and percent.
- Format rates as percentages with one decimal place; currency with two decimals; counts without decimals.
- Add denominator tooltips to rates, particularly on-time %, detention %, incident rates and fuel cost/mile.
- Add a definition tooltip or subtitle for every non-obvious KPI.
- Never use an unexplained red/green status rule as a substitute for analysis.

## Drill-through pages (optional detail layer)

Add detail pages only if users need row-level exploration:

- Customer Detail — drill-through field `customers[customer_id]`.
- Route Detail — `routes[route_id]`.
- Truck Detail — `trucks[truck_id]`.
- Driver Detail — `drivers[driver_id]`.

Include a Back button on each drill-through page. Avoid adding these pages to the four-page primary navigator if they are intended as contextual details.
