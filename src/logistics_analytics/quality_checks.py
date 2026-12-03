"""Reusable, non-destructive data-quality checks for the logistics CSV extracts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

TABLE_RULES: dict[str, dict[str, Any]] = {
    "customers": {"required": ["customer_id"], "primary_key": ["customer_id"]},
    "drivers": {"required": ["driver_id"], "primary_key": ["driver_id"]},
    "facilities": {"required": ["facility_id"], "primary_key": ["facility_id"]},
    "routes": {"required": ["route_id"], "primary_key": ["route_id"]},
    "trucks": {"required": ["truck_id"], "primary_key": ["truck_id"]},
    "trailers": {"required": ["trailer_id"], "primary_key": ["trailer_id"]},
    "loads": {
        "required": ["load_id", "customer_id", "route_id", "load_date"],
        "primary_key": ["load_id"],
        "dates": ["load_date"],
    },
    "trips": {
        "required": ["trip_id", "load_id", "driver_id", "truck_id", "dispatch_date"],
        "primary_key": ["trip_id"],
        "dates": ["dispatch_date"],
    },
    "delivery_events": {
        "required": ["event_id", "load_id", "event_type", "actual_datetime"],
        "primary_key": ["event_id"],
        "dates": ["actual_datetime", "scheduled_datetime"],
    },
    "fuel_purchases": {
        "required": ["fuel_purchase_id", "truck_id", "purchase_date", "gallons", "total_cost"],
        "primary_key": ["fuel_purchase_id"],
        "dates": ["purchase_date"],
    },
    "maintenance_records": {
        "required": ["id", "truck_id", "maintenance_date", "total_cost"],
        "primary_key": ["id"],
        "dates": ["maintenance_date"],
    },
    "safety_incidents": {
        "required": ["incident_id", "incident_date", "truck_id"],
        "primary_key": ["incident_id"],
        "dates": ["incident_date"],
    },
    "driver_monthly_metrics": {
        "required": ["driver_id", "month", "trips_completed"],
        "primary_key": ["driver_id", "month"],
        "dates": ["month"],
    },
    "truck_utilisation_metrics": {
        "required": ["truck_id", "month", "utilization_rate"],
        "primary_key": ["truck_id", "month"],
        "dates": ["month"],
    },
}

# child table, child key, parent table, parent key
FOREIGN_KEYS = [
    ("loads", "customer_id", "customers", "customer_id"),
    ("loads", "route_id", "routes", "route_id"),
    ("trips", "load_id", "loads", "load_id"),
    ("trips", "driver_id", "drivers", "driver_id"),
    ("trips", "truck_id", "trucks", "truck_id"),
    ("trips", "trailer_id", "trailers", "trailer_id"),
    ("delivery_events", "load_id", "loads", "load_id"),
    ("delivery_events", "trip_id", "trips", "trip_id"),
    ("delivery_events", "facility_id", "facilities", "facility_id"),
    ("fuel_purchases", "trip_id", "trips", "trip_id"),
    ("fuel_purchases", "truck_id", "trucks", "truck_id"),
    ("fuel_purchases", "driver_id", "drivers", "driver_id"),
    ("maintenance_records", "truck_id", "trucks", "truck_id"),
    ("safety_incidents", "trip_id", "trips", "trip_id"),
    ("safety_incidents", "truck_id", "trucks", "truck_id"),
    ("safety_incidents", "driver_id", "drivers", "driver_id"),
    ("driver_monthly_metrics", "driver_id", "drivers", "driver_id"),
    ("truck_utilisation_metrics", "truck_id", "trucks", "truck_id"),
]


def _normalise_key(values: pd.Series) -> pd.Series:
    """Normalise identifier values for comparisons without changing source files."""
    return values.astype("string").str.strip().replace("", pd.NA)


def duplicate_key_count(frame: pd.DataFrame, keys: list[str]) -> int:
    """Return the number of rows participating in duplicate key combinations."""
    if not keys or any(key not in frame.columns for key in keys):
        return 0
    key_frame = frame[keys].copy()
    for key in keys:
        key_frame[key] = _normalise_key(key_frame[key])
    valid = key_frame.notna().all(axis=1)
    duplicated = key_frame.loc[valid].duplicated(keep=False)
    return int(duplicated.sum())


def blank_key_count(frame: pd.DataFrame, keys: list[str]) -> int:
    """Return rows with one or more blank key components."""
    if not keys or any(key not in frame.columns for key in keys):
        return 0
    normalised = pd.DataFrame({key: _normalise_key(frame[key]) for key in keys})
    return int(normalised.isna().any(axis=1).sum())


def foreign_key_orphan_count(
    child: pd.DataFrame, child_key: str, parent: pd.DataFrame, parent_key: str
) -> int:
    """Count nonblank child keys without a matching parent key."""
    if child_key not in child.columns or parent_key not in parent.columns:
        return 0
    child_values = _normalise_key(child[child_key]).dropna()
    parent_values = set(_normalise_key(parent[parent_key]).dropna().tolist())
    return int((~child_values.isin(parent_values)).sum())


def multiple_delivery_load_count(events: pd.DataFrame) -> int:
    """Count load IDs with more than one event_type=Delivery row."""
    required = {"load_id", "event_type"}
    if not required.issubset(events.columns):
        return 0
    event_type = events["event_type"].astype("string").str.strip().str.casefold()
    delivery_rows = events.loc[event_type.eq("delivery")].copy()
    delivery_rows["load_id"] = _normalise_key(delivery_rows["load_id"])
    counts = delivery_rows.dropna(subset=["load_id"]).groupby("load_id").size()
    return int((counts > 1).sum())


def _result(
    table: str,
    check: str,
    status: str,
    row_count: int,
    issue_count: int,
    details: str,
) -> dict[str, Any]:
    return {
        "table": table,
        "check": check,
        "status": status,
        "row_count": row_count,
        "issue_count": issue_count,
        "details": details,
    }


def inspect_dataset(data_dir: str | Path, *, dayfirst: bool = False) -> pd.DataFrame:
    """Inspect known CSV extracts and return one row per quality check.

    Set ``dayfirst=True`` when source text dates use DD/MM/YYYY ordering.
    """
    root = Path(data_dir)
    tables: dict[str, pd.DataFrame] = {}
    results: list[dict[str, Any]] = []

    for table_name, rules in TABLE_RULES.items():
        file_path = root / f"{table_name}.csv"
        if not file_path.exists():
            results.append(
                _result(table_name, "file_present", "MISSING", 0, 1, f"Not found: {file_path.name}")
            )
            continue
        try:
            frame = pd.read_csv(file_path, low_memory=False)
        except Exception as exc:  # Preserve the error in the report; continue with other extracts.
            results.append(
                _result(table_name, "file_readable", "ERROR", 0, 1, f"Could not read CSV: {exc}")
            )
            continue

        tables[table_name] = frame
        rows = len(frame)
        missing_columns = [col for col in rules["required"] if col not in frame.columns]
        results.append(
            _result(
                table_name,
                "required_columns",
                "FAIL" if missing_columns else "PASS",
                rows,
                len(missing_columns),
                "Missing: " + ", ".join(missing_columns) if missing_columns else "All required columns present.",
            )
        )
        if missing_columns:
            continue

        key_columns = rules["primary_key"]
        blank_count = blank_key_count(frame, key_columns)
        duplicate_count = duplicate_key_count(frame, key_columns)
        results.append(
            _result(
                table_name,
                "blank_primary_key",
                "FAIL" if blank_count else "PASS",
                rows,
                blank_count,
                f"Key columns: {key_columns}",
            )
        )
        results.append(
            _result(
                table_name,
                "duplicate_primary_key",
                "FAIL" if duplicate_count else "PASS",
                rows,
                duplicate_count,
                f"Rows involved in duplicate key combinations: {duplicate_count}",
            )
        )

        for date_column in rules.get("dates", []):
            if date_column not in frame.columns:
                continue
            raw = frame[date_column]
            nonblank = raw.notna() & raw.astype("string").str.strip().ne("")
            parsed = pd.to_datetime(raw, errors="coerce", dayfirst=dayfirst)
            invalid_count = int((nonblank & parsed.isna()).sum())
            results.append(
                _result(
                    table_name,
                    f"date_parse:{date_column}",
                    "FAIL" if invalid_count else "PASS",
                    rows,
                    invalid_count,
                    f"Nonblank values that could not be parsed: {invalid_count}",
                )
            )

    for child_name, child_key, parent_name, parent_key in FOREIGN_KEYS:
        if child_name not in tables or parent_name not in tables:
            continue
        child = tables[child_name]
        parent = tables[parent_name]
        if child_key not in child.columns or parent_key not in parent.columns:
            continue
        orphan_count = foreign_key_orphan_count(child, child_key, parent, parent_key)
        results.append(
            _result(
                child_name,
                f"foreign_key:{child_key}->{parent_name}.{parent_key}",
                "FAIL" if orphan_count else "PASS",
                len(child),
                orphan_count,
                f"Nonblank child keys without parent match: {orphan_count}",
            )
        )

    if "delivery_events" in tables:
        event_frame = tables["delivery_events"]
        if {"load_id", "event_type"}.issubset(event_frame.columns):
            repeated = multiple_delivery_load_count(event_frame)
            results.append(
                _result(
                    "delivery_events",
                    "multiple_delivery_events_per_load",
                    "WARN" if repeated else "PASS",
                    len(event_frame),
                    repeated,
                    "Loads with more than one event_type=Delivery row. Confirm whether split/multi-stop deliveries are valid.",
                )
            )
            event_type = event_frame["event_type"].astype("string").str.strip().str.casefold()
            delivery_rows = int(event_type.eq("delivery").sum())
            unique_loads = int(event_frame.loc[event_type.eq("delivery"), "load_id"].nunique(dropna=True))
            results.append(
                _result(
                    "delivery_events",
                    "delivery_event_grain",
                    "INFO",
                    len(event_frame),
                    max(delivery_rows - unique_loads, 0),
                    f"Delivery event rows={delivery_rows}; distinct delivery load IDs={unique_loads}.",
                )
            )

    if not results:
        results.append(_result("dataset", "files_found", "MISSING", 0, 1, "No expected CSV extracts were found."))

    return pd.DataFrame(results)
