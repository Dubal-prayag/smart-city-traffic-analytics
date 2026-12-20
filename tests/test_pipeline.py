"""
test_pipeline.py
------------------
- Runs the actual PySpark analytics script locally (local[*] master) against
  the small sample dataset and checks that result files are produced.
- Performs static validation of docker-compose.yml, Hive SQL files, and the
  MapReduce Maven project layout (no live Hadoop/Hive/Docker required).
"""
import os
import subprocess
import sys
import shutil

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_DATA = os.path.join(PROJECT_ROOT, "data", "sample_accidents.csv")
SPARK_SCRIPT = os.path.join(PROJECT_ROOT, "spark", "smart_city_analysis.py")


def test_spark_script_runs_locally_and_produces_results(tmp_path):
    pyspark = pytest.importorskip("pyspark", reason="pyspark not installed in this environment")

    out_dir = os.path.join(tmp_path, "results")
    result = subprocess.run(
        [sys.executable, SPARK_SCRIPT, "--input", SAMPLE_DATA, "--output", out_dir, "--local"],
        capture_output=True, text=True, timeout=300,
    )
    assert result.returncode == 0, f"Spark job failed:\nSTDOUT:{result.stdout}\nSTDERR:{result.stderr}"

    expected_files = [
        "city_counts.csv", "district_counts.csv", "severity_distribution.csv",
        "weather_distribution.csv", "road_condition_distribution.csv",
        "vehicle_distribution.csv", "accident_type_distribution.csv",
        "traffic_density_distribution.csv", "monthly_trend.csv", "hourly_trend.csv",
        "yearly_trend.csv", "casualty_stats.csv", "casualties_by_city.csv",
        "city_severity_crosstab.csv", "overview.csv",
    ]
    for fname in expected_files:
        fpath = os.path.join(out_dir, fname)
        assert os.path.exists(fpath), f"Missing Spark output: {fname}"
        assert os.path.getsize(fpath) > 0


def test_docker_compose_file_is_valid_yaml():
    yaml = pytest.importorskip("yaml", reason="pyyaml not installed")
    compose_path = os.path.join(PROJECT_ROOT, "docker-compose.yml")
    with open(compose_path) as f:
        parsed = yaml.safe_load(f)
    assert "services" in parsed
    for expected_service in ["namenode", "datanode", "hive-server", "spark-master", "dashboard"]:
        assert expected_service in parsed["services"], f"Missing service: {expected_service}"


def test_hive_sql_files_exist_and_are_nonempty():
    hive_dir = os.path.join(PROJECT_ROOT, "hive")
    for fname in ["create_tables.sql", "load_data.sql", "analytics.sql"]:
        fpath = os.path.join(hive_dir, fname)
        assert os.path.exists(fpath)
        with open(fpath) as f:
            content = f.read()
        assert len(content.strip()) > 0
        assert "smartcity" in content.lower() or "accidents" in content.lower()


def test_mapreduce_project_structure_exists():
    mr_dir = os.path.join(PROJECT_ROOT, "mapreduce")
    assert os.path.exists(os.path.join(mr_dir, "pom.xml"))
    java_dir = os.path.join(mr_dir, "src", "main", "java", "com", "smartcity", "mapreduce")
    expected_files = [
        "CityCountMapper.java", "CityCountReducer.java", "CityCountDriver.java",
        "SeverityCountMapper.java", "SeverityCountReducer.java", "SeverityCountDriver.java",
    ]
    for fname in expected_files:
        assert os.path.exists(os.path.join(java_dir, fname)), f"Missing MapReduce file: {fname}"
