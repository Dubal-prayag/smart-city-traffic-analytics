"""
test_dashboard_data.py
-----------------------
Tests dashboard/utils.py data-loading and filtering logic directly
(without starting the Streamlit server).
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "dashboard"))

import utils  # noqa: E402


def _load_df():
    # Bypass st.cache_data wrapper for a direct unit test.
    load_fn = getattr(utils.load_dataset, "__wrapped__", utils.load_dataset)
    return load_fn()


def test_load_dataset_returns_dataframe():
    df, path = _load_df()
    assert path is not None
    assert len(df) > 0


def test_dataset_has_expected_columns():
    df, _ = _load_df()
    expected = {
        "accident_id", "city", "district", "date", "time", "year", "month",
        "day", "hour", "latitude", "longitude", "weather", "road_condition",
        "vehicle_type", "accident_type", "severity", "vehicles_involved",
        "casualties", "traffic_density",
    }
    assert expected.issubset(set(df.columns))


def test_filter_dataframe_by_city():
    df, _ = _load_df()
    some_city = df["city"].iloc[0]
    filtered = utils.filter_dataframe(df, city=some_city)
    assert (filtered["city"] == some_city).all()
    assert len(filtered) <= len(df)


def test_filter_dataframe_all_means_no_filter():
    df, _ = _load_df()
    filtered = utils.filter_dataframe(df, city="All", severity="All")
    assert len(filtered) == len(df)


def test_get_pipeline_status_shape():
    df, _ = _load_df()
    status = utils.get_pipeline_status(len(df))
    assert "dataset_records" in status
    assert status["dataset_records"] == len(df)
    assert "spark_results_found" in status
    assert "mapreduce_output_found" in status
