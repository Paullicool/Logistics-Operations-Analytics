#!/usr/bin/env python3
"""Run non-destructive quality checks against logistics CSV extracts."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from logistics_analytics.quality_checks import inspect_dataset  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw",
        help="Directory containing the 14 source CSV files (default: data/raw).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "reports" / "data-quality-report.csv",
        help="CSV report path (default: reports/data-quality-report.csv).",
    )
    parser.add_argument(
        "--dayfirst",
        action="store_true",
        help="Parse date strings using DD/MM/YYYY ordering (default assumes month-first strings).",
    )
    parser.add_argument(
        "--fail-on-warnings",
        action="store_true",
        help="Return exit code 1 for WARN results as well as FAIL/MISSING/ERROR.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = inspect_dataset(args.data_dir, dayfirst=args.dayfirst)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.output, index=False)

    print("Logistics dataset quality summary")
    print("---------------------------------")
    print(report.groupby("status").size().to_string())
    print(f"\nDetailed report: {args.output}")

    failure_statuses = {"FAIL", "MISSING", "ERROR"}
    if args.fail_on_warnings:
        failure_statuses.add("WARN")
    return 1 if report["status"].isin(failure_statuses).any() else 0


if __name__ == "__main__":
    raise SystemExit(main())
