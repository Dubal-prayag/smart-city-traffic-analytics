"""
utils.py
--------
Data loading and helper functions for the Smart City dashboard.

All numbers shown in the dashboard are computed live from whatever dataset
is loaded (data/accidents.csv, falling back to data/sample_accidents.csv).
Nothing is hard-coded. The "Big Data Pipeline" section separately reads the
result files produced by the Spark job (spark/smart_city_analysis.py) and
the MapReduce jobs, if present, purely to display pipeline status/output —
it does not fabricate results when those files are missing.
"""

import os
import glob
import pandas as pd
import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")           # Spark output
MAPREDUCE_OUT_DIR = os.path.join(PROJECT_ROOT, "mapreduce_output")  # optional local copy of MR output


@st.cache_data(show_spinner="Loading accident dataset...")
def load_dataset():
    """
    Loads the accidents dataset. Prefers the full data/accidents.csv;
    falls back to the bundled small sample so the dashboard always has
    something to display even before the user runs the generator.
    Returns (dataframe, source_path).
    """
    full_path = os.path.join(DATA_DIR, "accidents.csv")
    sample_path = os.path.join(DATA_DIR, "sample_accidents.csv")

    if os.path.exists(full_path):
        path = full_path
    elif os.path.exists(sample_path):
        path = sample_path
    else:
        return pd.DataFrame(), None

    df = pd.read_csv(path)

    expected_cols = {
        "accident_id", "city", "district", "date", "time", "year", "month",
        "day", "hour", "latitude", "longitude", "weather", "road_condition",
        "vehicle_type", "accident_type", "severity", "vehicles_involved",
        "casualties", "traffic_density",
    }
    missing = expected_cols - set(df.columns)
    if missing:
        st.error(f"Dataset at {path} is missing expected columns: {sorted(missing)}")
        return pd.DataFrame(), path

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df, path


def filter_dataframe(df, city=None, district=None, severity=None, weather=None,
                      road_condition=None, vehicle_type=None, year=None):
    """Apply optional equality filters. `None` or 'All' means no filter on that column."""
    out = df
    filters = {
        "city": city, "district": district, "severity": severity,
        "weather": weather, "road_condition": road_condition,
        "vehicle_type": vehicle_type, "year": year,
    }
    for col, val in filters.items():
        if val and val != "All":
            out = out[out[col] == val]
    return out


def load_spark_result(name):
    """Load a single Spark analytics result CSV by base name, if it exists."""
    path = os.path.join(RESULTS_DIR, f"{name}.csv")
    if os.path.exists(path):
        try:
            return pd.read_csv(path)
        except Exception:
            return None
    return None


def get_pipeline_status(row_count):
    """
    Build a simple status dict for the Big Data Pipeline section of the
    dashboard: what has actually been produced on disk vs. what is
    still pending. Never fabricates a status.
    """
    status = {
        "dataset_records": row_count,
        "hdfs_path": "hdfs://namenode:9000/smartcity/accidents/accidents.csv",
        "spark_results_found": os.path.isdir(RESULTS_DIR) and len(glob.glob(os.path.join(RESULTS_DIR, "*.csv"))) > 0,
        "mapreduce_output_found": os.path.isdir(MAPREDUCE_OUT_DIR) and len(os.listdir(MAPREDUCE_OUT_DIR)) > 0,
    }
    return status
