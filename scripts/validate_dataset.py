#!/usr/bin/env python3
"""
validate_dataset.py
--------------------
Validates that a generated accidents CSV has the expected schema and
sane values. Run this after generate_dataset.py and before loading
data into HDFS / Hive.

Usage:
    python scripts/validate_dataset.py --file data/accidents.csv
"""
import argparse
import csv
import sys

REQUIRED_COLUMNS = [
    "accident_id", "city", "district", "date", "time", "year", "month", "day",
    "hour", "latitude", "longitude", "weather", "road_condition", "vehicle_type",
    "accident_type", "severity", "vehicles_involved", "casualties", "traffic_density",
]

NUMERIC_COLUMNS = ["year", "month", "day", "hour", "latitude", "longitude",
                    "vehicles_involved", "casualties"]


def validate(path):
    errors = []
    warnings = []
    row_count = 0

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []

        missing = [c for c in REQUIRED_COLUMNS if c not in header]
        if missing:
            errors.append(f"Missing required columns: {missing}")
            return errors, warnings, 0

        extra = [c for c in header if c not in REQUIRED_COLUMNS]
        if extra:
            warnings.append(f"Extra columns present (not necessarily a problem): {extra}")

        seen_ids = set()
        for row in reader:
            row_count += 1
            aid = row.get("accident_id", "")
            if aid in seen_ids:
                errors.append(f"Duplicate accident_id found: {aid}")
            seen_ids.add(aid)

            for col in NUMERIC_COLUMNS:
                val = row.get(col, "")
                try:
                    float(val)
                except (ValueError, TypeError):
                    errors.append(f"Row {row_count}: column '{col}' is not numeric ('{val}')")
                    if len(errors) > 50:
                        errors.append("Too many errors — stopping early.")
                        return errors, warnings, row_count

            for col in REQUIRED_COLUMNS:
                if row.get(col, "") in (None, ""):
                    warnings.append(f"Row {row_count}: column '{col}' is empty")
                    break

    return errors, warnings, row_count


def main():
    parser = argparse.ArgumentParser(description="Validate accidents dataset schema/content.")
    parser.add_argument("--file", type=str, default="data/accidents.csv")
    args = parser.parse_args()

    print(f"Validating: {args.file}")
    try:
        errors, warnings, row_count = validate(args.file)
    except FileNotFoundError:
        print(f"ERROR: file not found: {args.file}")
        sys.exit(1)

    print(f"Rows checked: {row_count:,}")
    print(f"Warnings: {len(warnings)}")
    for w in warnings[:10]:
        print(f"  - {w}")
    if len(warnings) > 10:
        print(f"  ... and {len(warnings) - 10} more warnings")

    print(f"Errors: {len(errors)}")
    for e in errors[:20]:
        print(f"  - {e}")

    if errors:
        print("VALIDATION FAILED")
        sys.exit(1)
    else:
        print("VALIDATION PASSED")


if __name__ == "__main__":
    main()
