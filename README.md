<div align="center">
  <img src="docs/assets/logo.svg" alt="Logistics Operations Analytics" width="170" />
  <h1>Logistics Operations Analytics</h1>
  <p><strong>Power BI · DAX · Data Quality · Operational Intelligence</strong></p>
  <p>
    <img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-reporting-F2C811?logo=powerbi&logoColor=111111" />
    <img alt="DAX" src="https://img.shields.io/badge/DAX-measures-5B8DEF" />
    <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" />
    <img alt="Tests" src="https://img.shields.io/badge/quality-checks-included-2E8B57" />
    <img alt="License" src="https://img.shields.io/badge/license-MIT-64748b.svg" />
  </p>
  <p><em>A portfolio-ready analytics project for understanding delivery service, route performance, fleet productivity, fuel expenditure, maintenance and driver safety.</em></p>
</div>

---

## Project overview

This repository contains the analytical design and supporting code for a logistics operations Power BI report built around 14 related operational tables. The project organises reusable DAX measures, model documentation, data-quality checks, a Power BI theme, dashboard specifications and screenshot-capture utilities in one version-controlled workspace.

The report is designed around four management views:

1. **Executive Overview** — activity, service, revenue, fleet and safety at a glance.
2. **Delivery & Route Performance** — delivery reliability, delay, detention, route volume and revenue yield.
3. **Fleet, Fuel & Maintenance** — mileage, utilisation, fuel efficiency, fuel spend, maintenance and downtime.
4. **Driver & Safety** — driver activity, productivity indicators and safety outcomes.

> **Data note:** The source dataset and the `.pbix` report file are deliberately not included in this repository (see `.gitignore`). The screenshots below show the finished report; place your own CSV extracts in `data/raw/` to run the quality checks.

## Dashboard preview

![Logistics operations dashboard – all four report pages](docs/screenshots/00-dashboard-overview.png)

### Report pages

| Report page | Screenshot |
|---|---|
| Executive Overview | ![Executive Overview](docs/screenshots/01-executive-overview.png) |
| Delivery & Route Performance | ![Delivery and Route Performance](docs/screenshots/02-delivery-route.png) |
| Fleet, Fuel & Maintenance | ![Fleet and Fuel Utilization](docs/screenshots/03-fleet-fuel-maintenance.png) |
| Driver & Safety | ![Drivers Operational Performance](docs/screenshots/04-driver-safety.png) |

## Data model

Model view from Power BI Desktop:

![Power BI data model](docs/screenshots/05-data-model.png)

The model follows a single-direction, dimension-to-fact filtering pattern. Avoid active bidirectional relationships and avoid direct active fact-to-fact relationships where they create alternate filter paths.

```mermaid
erDiagram
    DATE_TABLE ||--o{ LOADS : load_date
    DATE_TABLE ||--o{ TRIPS : dispatch_date
    DATE_TABLE ||--o{ DELIVERY_EVENTS : delivery_date
    DATE_TABLE ||--o{ FUEL_PURCHASES : purchase_date
    DATE_TABLE ||--o{ MAINTENANCE_RECORDS : maintenance_date
    DATE_TABLE ||--o{ SAFETY_INCIDENTS : incident_date
    DATE_TABLE ||--o{ DRIVER_MONTHLY_METRICS : metric_month
    DATE_TABLE ||--o{ TRUCK_UTILISATION_METRICS : utilisation_month

    CUSTOMERS ||--o{ LOADS : customer_id
    CUSTOMERS ||--o{ DELIVERY_EVENTS : customer_id
    ROUTES ||--o{ LOADS : route_id
    ROUTES ||--o{ TRIPS : route_id
    ROUTES ||--o{ DELIVERY_EVENTS : route_id
    FACILITIES ||--o{ DELIVERY_EVENTS : facility_id
    DRIVERS ||--o{ TRIPS : driver_id
    DRIVERS ||--o{ FUEL_PURCHASES : driver_id
    DRIVERS ||--o{ SAFETY_INCIDENTS : driver_id
    DRIVERS ||--o{ DRIVER_MONTHLY_METRICS : driver_id
    TRUCKS ||--o{ TRIPS : truck_id
    TRUCKS ||--o{ FUEL_PURCHASES : truck_id
    TRUCKS ||--o{ MAINTENANCE_RECORDS : truck_id
    TRUCKS ||--o{ SAFETY_INCIDENTS : truck_id
    TRUCKS ||--o{ TRUCK_UTILISATION_METRICS : truck_id
    TRAILERS ||--o{ TRIPS : trailer_id
```

The diagram represents the **intended analytical model**. In particular:

- `Date Table` filters each dated fact independently using a date-only key.
- `Customers` filters `loads` and, through a derived `Customer ID` column, `delivery_events`.
- `Routes` filters `loads`, `trips` and `delivery_events` through route keys.
- `Drivers`, `Trucks`, `Trailers` and `Facilities` filter the fact tables they describe.
- Do not reactivate `Loads ↔ Trips` or `Loads ↔ Delivery Events` as active fact-to-fact relationships if doing so recreates ambiguous paths. The `load_id` remains available as a business key in each table.

See [`docs/data-model.md`](docs/data-model.md) for relationship details and assumptions.

## Repository structure

```text
logistics-operations-analytics/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/                 # Automated Python quality checks
│   └── PULL_REQUEST_TEMPLATE.md
├── data/
│   ├── raw/                       # Private source CSVs; ignored by Git
│   └── processed/                 # Derived files; ignored by Git
├── docs/
│   ├── assets/                    # SVG logo
│   ├── screenshots/               # Power BI report and data-model screenshots
│   ├── dashboard-design.md
│   ├── data-dictionary.md
│   ├── data-model.md
│   ├── kpi-catalog.md
│   └── power-bi-setup.md
├── powerbi/
│   ├── dax/                       # Reusable DAX table, columns and measures
│   ├── power-query/               # M examples for date-key preparation
│   └── theme/                     # Importable report theme
├── reports/                       # Generated QA reports; ignored by Git
├── scripts/
│   └── validate_dataset.py
├── src/logistics_analytics/        # Reusable Python QA functions
├── tests/                          # Unit tests
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml
└── requirements.txt
```

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/logistics-operations-analytics.git
cd logistics-operations-analytics
```

### 2. Set up the Python quality-check environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Add your source files privately

Export the 14 source tables as CSV files and place them in `data/raw/` using these filenames:

```text
customers.csv
delivery_events.csv
driver_monthly_metrics.csv
drivers.csv
facilities.csv
fuel_purchases.csv
loads.csv
maintenance_records.csv
routes.csv
safety_incidents.csv
trailers.csv
trips.csv
truck_utilisation_metrics.csv
trucks.csv
```

Raw data folders are excluded from Git by `.gitignore`. Do not commit customer personal data, driver personal data, fuel-card identifiers, financial transactions or other confidential operational records. Exported CSV column names should match the documented schema or be mapped before running the checks.

### 4. Run the data-quality checks

```bash
python scripts/validate_dataset.py --data-dir data/raw --output reports/data-quality-report.csv
```

If your text dates use `DD/MM/YYYY` rather than month-first ordering, add `--dayfirst`. The script checks required columns, key uniqueness, missing keys, selected foreign-key orphans, date parsing and repeated delivery events per load. It does not alter source files. A report is written to `reports/`, which is also excluded from Git by default.

### 5. Build or update the Power BI report

1. Open Power BI Desktop and load the 14 source tables.
2. Apply consistent table and column names, or update the DAX references to match the imported names.
3. Create the Date Table using [`powerbi/dax/00_date_table.dax`](powerbi/dax/00_date_table.dax).
4. Prepare date-only and derived dimension keys using Power Query where practical; examples are in [`powerbi/power-query/`](powerbi/power-query/).
5. Create the dimension-to-fact relationships documented in [`docs/data-model.md`](docs/data-model.md), with single-direction filtering.
6. Import `powerbi/theme/logistics-theme.json` from **View → Themes → Browse for themes**.
7. Add the DAX measure files from `powerbi/dax/` using **Modeling → New measure**. DAX files contain separate expressions; create each expression as its own measure.
8. Build the four pages using [`docs/dashboard-design.md`](docs/dashboard-design.md).
9. Validate every measure by date and by the relevant entity dimension before publishing.

Detailed instructions: [`docs/power-bi-setup.md`](docs/power-bi-setup.md).

## KPI groups

| Domain | Representative KPIs |
|---|---|
| Executive | Loads, trips, deliveries, on-time delivery, revenue, miles, utilisation, incidents |
| Delivery | Completed delivery loads, on-time %, late %, average late delay, detention rate, detention hours |
| Commercial | Revenue, fuel surcharge, accessorial charges, revenue/load, revenue/mile |
| Route | Loads, trips, revenue, on-time %, detention, distance variance, trip MPG |
| Fuel | Gallons purchased, fuel spend, weighted price/gallon, trip MPG, gallons/100 miles, spend/mile |
| Fleet | Utilisation, miles, trips, idle hours, maintenance spend, downtime |
| Maintenance | Events, maintenance cost, cost/mile proxy, downtime hours |
| Driver & Safety | Driver-month trips/miles/revenue, weighted driver MPG, incidents, preventable incidents, injury incidents |

Full definitions, DAX and interpretation cautions are in [`docs/kpi-catalog.md`](docs/kpi-catalog.md).

## Publish to GitHub

Step-by-step instructions (Git, SSH/token authentication, `git push`) are in [`docs/publishing.md`](docs/publishing.md). Create the repository as **private** first and review the files before making it public.

## Data and interpretation cautions

- The dataset contains separate fact grains: one row per load, trip, event, fuel purchase, maintenance event, incident or truck/driver month. Do not add unlike-grain values together without a defined allocation or matching key.
- `Total Deliveries` counts distinct `load_id` values where `event_type = "Delivery"`. This is valid only if a load represents one delivery for the reporting definition. The QA script flags multiple delivery events per load.
- `on_time_flag` is treated as the source business classification. Validate its type and business definition; do not assume an early arrival is always considered on time.
- Fuel purchases are dated by purchase date; trip consumption is dated by dispatch date. Purchase spend per trip mile is a period-level proxy unless inventory timing and fuel allocation are reconciled.
- Maintenance is directly attributable to trucks, not automatically to routes. Route-level maintenance requires a documented allocation method.
- `utilization_rate` is averaged at the truck-month grain in the supplied measure. A weighted fleet rate requires a suitable exposure denominator such as available hours.
- The currency and unit conventions must be confirmed from source data. Several sample fields use miles, gallons and per-gallon rates; retain those units consistently.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Keep measures reusable, document assumptions, add tests for Python changes and never add confidential source data.

## License

The repository code and documentation are released under the MIT License. This does not grant rights to the underlying logistics dataset or any third-party Power BI content; see [`LICENSE`](LICENSE).
