"""
test_dataset.py
----------------
Tests the dataset generator and validator. Runs fully offline/locally —
no Hadoop/Spark/Docker required.
"""
import csv
import os
import subprocess
import sys
import tempfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERATOR = os.path.join(PROJECT_ROOT, "scripts", "generate_dataset.py")

REQUIRED_COLUMNS = [
    "accident_id", "city", "district", "date", "time", "year", "month", "day",
    "hour", "latitude", "longitude", "weather", "road_condition", "vehicle_type",
    "accident_type", "severity", "vehicles_involved", "casualties", "traffic_density",
]


def _generate(rows, tmp_path, seed=1):
    out_file = os.path.join(tmp_path, "test_accidents.csv")
    result = subprocess.run(
        [sys.executable, GENERATOR, "--rows", str(rows), "--out", out_file, "--seed", str(seed)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, f"Generator failed: {result.stderr}"
    return out_file


def test_generator_runs_and_creates_file(tmp_path):
    out_file = _generate(500, tmp_path)
    assert os.path.exists(out_file)


def test_generated_csv_has_expected_row_count(tmp_path):
    out_file = _generate(500, tmp_path)
    with open(out_file, newline="") as f:
        rows = list(csv.reader(f))
    # header + 500 data rows
    assert len(rows) == 501


def test_generated_csv_has_all_required_columns(tmp_path):
    out_file = _generate(200, tmp_path)
    with open(out_file, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
    for col in REQUIRED_COLUMNS:
        assert col in header, f"Missing column: {col}"


def test_generated_csv_has_no_missing_required_fields(tmp_path):
    out_file = _generate(300, tmp_path)
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for col in REQUIRED_COLUMNS:
                assert row[col] != "", f"Empty value for {col} in row {row}"


def test_accident_ids_are_unique(tmp_path):
    out_file = _generate(1000, tmp_path)
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        ids = [row["accident_id"] for row in reader]
    assert len(ids) == len(set(ids))


def test_numeric_fields_are_numeric(tmp_path):
    out_file = _generate(300, tmp_path)
    numeric_cols = ["year", "month", "day", "hour", "latitude", "longitude",
                     "vehicles_involved", "casualties"]
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for col in numeric_cols:
                float(row[col])  # raises if not numeric
