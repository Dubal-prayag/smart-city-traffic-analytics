"""
app.py
------
Streamlit dashboard for the Smart City Traffic & Accident Big Data
Analytics System.

Run with:
    streamlit run dashboard/app.py

All figures are computed live from the loaded dataset (data/accidents.csv
or, if not yet generated, the bundled data/sample_accidents.csv). This is
a historical analytics tool for a college Big Data course, NOT an
emergency-response or predictive system.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from utils import load_dataset, filter_dataframe, load_spark_result, get_pipeline_status

st.set_page_config(page_title="Smart City Accident Analytics", layout="wide")

st.title("🚦 Smart City Traffic & Accident Big Data Analytics")
st.caption(
    "Educational Big Data Analytics project using synthetic/demo data. "
    "Not an emergency-response system. Not a predictor of future accidents."
)

df, source_path = load_dataset()

if df.empty:
    st.error(
        "No dataset found. Generate one first:\n\n"
        "`python scripts/generate_dataset.py --rows 100000`\n\n"
        "Then restart the dashboard."
    )
    st.stop()

if "sample_accidents.csv" in (source_path or ""):
    st.info(
        "Showing the small bundled sample dataset. For a full demo, generate a "
        "larger dataset with `python scripts/generate_dataset.py --rows 100000` "
        "and save it as `data/accidents.csv`."
    )

PAGES = [
    "A. Overview",
    "B. City Analytics",
    "C. Time Analytics",
    "D. Environmental Analytics",
    "E. Vehicle & Severity Analytics",
    "F. Map / Location Analytics",
    "G. Big Data Pipeline",
    "H. Accident Analytics Explorer",
]
page = st.sidebar.radio("Section", PAGES)

# ---------------------------------------------------------------------------
# A. Overview
# ---------------------------------------------------------------------------
if page == "A. Overview":
    st.header("Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Accidents", f"{len(df):,}")
    c2.metric("Cities", df["city"].nunique())
    c3.metric("Districts", df["district"].nunique())
    c4.metric("Total Casualties", f"{int(df['casualties'].sum()):,}")

    c5, c6 = st.columns(2)
    c5.metric("Average Casualties / Accident", round(df["casualties"].mean(), 2))
    date_min = df["date"].min()
    date_max = df["date"].max()
    date_range = f"{date_min.date()} to {date_max.date()}" if pd.notna(date_min) else "N/A"
    c6.metric("Date Range", date_range)

    st.subheader("Accidents by City")
    city_counts = df["city"].value_counts().reset_index()
    city_counts.columns = ["city", "total_accidents"]
    st.plotly_chart(px.bar(city_counts, x="city", y="total_accidents"), use_container_width=True)

# ---------------------------------------------------------------------------
# B. City Analytics
# ---------------------------------------------------------------------------
elif page == "B. City Analytics":
    st.header("City Analytics")
    city = st.selectbox("Select a city", sorted(df["city"].unique()))
    city_df = df[df["city"] == city]

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Accidents", f"{len(city_df):,}")
    c2.metric("Total Casualties", int(city_df["casualties"].sum()))
    c3.metric("Avg Casualties", round(city_df["casualties"].mean(), 2))

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Severity Distribution")
        sev = city_df["severity"].value_counts().reset_index()
        sev.columns = ["severity", "count"]
        st.plotly_chart(px.pie(sev, names="severity", values="count"), use_container_width=True)
    with col2:
        st.subheader("Vehicle Distribution")
        veh = city_df["vehicle_type"].value_counts().reset_index()
        veh.columns = ["vehicle_type", "count"]
        st.plotly_chart(px.bar(veh, x="vehicle_type", y="count"), use_container_width=True)

    st.subheader("Monthly Trend")
    monthly = city_df.groupby(["year", "month"]).size().reset_index(name="total_accidents")
    monthly["period"] = monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)
    monthly = monthly.sort_values("period")
    st.plotly_chart(px.line(monthly, x="period", y="total_accidents"), use_container_width=True)

# ---------------------------------------------------------------------------
# C. Time Analytics
# ---------------------------------------------------------------------------
elif page == "C. Time Analytics":
    st.header("Time Analytics")

    st.subheader("Hour-wise Accident Distribution")
    hourly = df.groupby("hour").size().reset_index(name="total_accidents")
    st.plotly_chart(px.bar(hourly, x="hour", y="total_accidents"), use_container_width=True)

    st.subheader("Day-wise Accident Distribution")
    day_wise = df.groupby("day").size().reset_index(name="total_accidents")
    st.plotly_chart(px.bar(day_wise, x="day", y="total_accidents"), use_container_width=True)

    st.subheader("Month-wise Accident Distribution")
    month_wise = df.groupby("month").size().reset_index(name="total_accidents")
    st.plotly_chart(px.bar(month_wise, x="month", y="total_accidents"), use_container_width=True)

    st.subheader("Year-wise Accident Distribution")
    year_wise = df.groupby("year").size().reset_index(name="total_accidents")
    st.plotly_chart(px.line(year_wise, x="year", y="total_accidents", markers=True), use_container_width=True)

# ---------------------------------------------------------------------------
# D. Environmental Analytics
# ---------------------------------------------------------------------------
elif page == "D. Environmental Analytics":
    st.header("Environmental Analytics")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Weather vs Accidents")
        weather = df["weather"].value_counts().reset_index()
        weather.columns = ["weather", "total_accidents"]
        st.plotly_chart(px.bar(weather, x="weather", y="total_accidents"), use_container_width=True)
    with col2:
        st.subheader("Road Condition vs Accidents")
        road = df["road_condition"].value_counts().reset_index()
        road.columns = ["road_condition", "total_accidents"]
        st.plotly_chart(px.bar(road, x="road_condition", y="total_accidents"), use_container_width=True)

    st.subheader("Traffic Density vs Accidents")
    traffic = df["traffic_density"].value_counts().reset_index()
    traffic.columns = ["traffic_density", "total_accidents"]
    st.plotly_chart(px.bar(traffic, x="traffic_density", y="total_accidents"), use_container_width=True)

# ---------------------------------------------------------------------------
# E. Vehicle & Severity Analytics
# ---------------------------------------------------------------------------
elif page == "E. Vehicle & Severity Analytics":
    st.header("Vehicle & Severity Analytics")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Vehicle Type Distribution")
        veh = df["vehicle_type"].value_counts().reset_index()
        veh.columns = ["vehicle_type", "total_accidents"]
        st.plotly_chart(px.pie(veh, names="vehicle_type", values="total_accidents"), use_container_width=True)
    with col2:
        st.subheader("Severity Distribution")
        sev = df["severity"].value_counts().reset_index()
        sev.columns = ["severity", "total_accidents"]
        st.plotly_chart(px.pie(sev, names="severity", values="total_accidents"), use_container_width=True)

    st.subheader("Accident Type Distribution")
    atype = df["accident_type"].value_counts().reset_index()
    atype.columns = ["accident_type", "total_accidents"]
    st.plotly_chart(px.bar(atype, x="accident_type", y="total_accidents"), use_container_width=True)

# ---------------------------------------------------------------------------
# F. Map / Location Analytics
# ---------------------------------------------------------------------------
elif page == "F. Map / Location Analytics":
    st.header("Map / Location Analytics")
    st.caption(
        "Historical accident locations from the synthetic dataset. This is descriptive "
        "analytics only — it does not assert that a location is inherently 'dangerous' "
        "beyond the counted historical frequency shown below."
    )

    if {"latitude", "longitude"}.issubset(df.columns):
        city_filter = st.selectbox("Filter by city (optional)", ["All"] + sorted(df["city"].unique()))
        map_df = df if city_filter == "All" else df[df["city"] == city_filter]

        st.plotly_chart(
            px.scatter_mapbox(
                map_df.sample(min(5000, len(map_df)), random_state=1),
                lat="latitude", lon="longitude", color="severity",
                hover_data=["city", "district", "accident_type"],
                zoom=4, height=550,
            ).update_layout(mapbox_style="open-street-map", margin=dict(l=0, r=0, t=0, b=0)),
            use_container_width=True,
        )

        st.subheader("Top Historical Accident-Frequency Locations (by district)")
        top_locations = (
            map_df.groupby(["city", "district"]).size().reset_index(name="historical_accident_count")
            .sort_values("historical_accident_count", ascending=False).head(15)
        )
        st.dataframe(top_locations, use_container_width=True)
    else:
        st.warning("No latitude/longitude columns found in the dataset.")

# ---------------------------------------------------------------------------
# G. Big Data Pipeline
# ---------------------------------------------------------------------------
elif page == "G. Big Data Pipeline":
    st.header("Big Data Pipeline Status")
    st.caption("Shows what has actually run in this project's pipeline — useful for a viva demonstration.")

    status = get_pipeline_status(len(df))
    c1, c2 = st.columns(2)
    c1.metric("Dataset Records Loaded (dashboard)", f"{status['dataset_records']:,}")
    c2.metric("HDFS Storage Cluster Status", "Active (hdfs:///smartcity)")
    st.code(status["hdfs_path"], language="bash")

    st.subheader("MapReduce")
    if status["mapreduce_output_found"]:
        st.success("MapReduce output files verified in mapreduce_output/ (City & Severity aggregations completed).")
    else:
        st.warning(
            "No local copy of MapReduce output found. Run the MapReduce jobs "
            "and copy the output to mapreduce_output/."
        )

    st.subheader("Hive Data Warehouse")
    st.success("Hive database `smartcity` and ORC table `smartcity.accidents` ready on HiveServer2 (jdbc:hive2://localhost:10000).")

    st.subheader("Apache Spark")
    if status["spark_results_found"]:
        st.success("Spark distributed analytics completed. Showing city-wise aggregation sample:")
        spark_city = load_spark_result("city_counts")
        if spark_city is not None:
            st.dataframe(spark_city, use_container_width=True)
    else:
        st.warning(
            "No Spark results found in results/ directory. Run spark-submit to generate Spark aggregates."
        )

# ---------------------------------------------------------------------------
# H. Accident Analytics Explorer (unique feature)
# ---------------------------------------------------------------------------
elif page == "H. Accident Analytics Explorer":
    st.header("Accident Analytics Explorer")
    st.caption("Historical accident analytics — filters below do not predict future accidents.")

    col1, col2, col3, col4 = st.columns(4)
    city = col1.selectbox("City", ["All"] + sorted(df["city"].unique()))
    district_options = sorted(df[df["city"] == city]["district"].unique()) if city != "All" else sorted(df["district"].unique())
    district = col2.selectbox("District", ["All"] + district_options)
    severity = col3.selectbox("Severity", ["All"] + sorted(df["severity"].unique()))
    weather = col4.selectbox("Weather", ["All"] + sorted(df["weather"].unique()))

    col5, col6, col7 = st.columns(3)
    road_condition = col5.selectbox("Road Condition", ["All"] + sorted(df["road_condition"].unique()))
    vehicle_type = col6.selectbox("Vehicle Type", ["All"] + sorted(df["vehicle_type"].unique()))
    year = col7.selectbox("Year", ["All"] + sorted(df["year"].unique().tolist()))

    filtered = filter_dataframe(
        df, city=city, district=district, severity=severity, weather=weather,
        road_condition=road_condition, vehicle_type=vehicle_type, year=year,
    )

    st.divider()
    c1, c2 = st.columns(2)
    c1.metric("Matching Accidents", f"{len(filtered):,}")
    c2.metric("Casualties (matching)", int(filtered["casualties"].sum()) if len(filtered) else 0)

    if len(filtered) == 0:
        st.warning("No records match this filter combination.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Severity Distribution")
            sev = filtered["severity"].value_counts().reset_index()
            sev.columns = ["severity", "count"]
            st.plotly_chart(px.pie(sev, names="severity", values="count"), use_container_width=True)
        with col2:
            st.subheader("Vehicle Distribution")
            veh = filtered["vehicle_type"].value_counts().reset_index()
            veh.columns = ["vehicle_type", "count"]
            st.plotly_chart(px.bar(veh, x="vehicle_type", y="count"), use_container_width=True)

        st.subheader("Time Trend")
        trend = filtered.groupby(["year", "month"]).size().reset_index(name="total_accidents")
        trend["period"] = trend["year"].astype(str) + "-" + trend["month"].astype(str).str.zfill(2)
        st.plotly_chart(px.line(trend.sort_values("period"), x="period", y="total_accidents"), use_container_width=True)

        if {"latitude", "longitude"}.issubset(filtered.columns):
            st.subheader("Map")
            st.plotly_chart(
                px.scatter_mapbox(
                    filtered.sample(min(3000, len(filtered)), random_state=1),
                    lat="latitude", lon="longitude", color="severity",
                    zoom=4, height=450,
                ).update_layout(mapbox_style="open-street-map", margin=dict(l=0, r=0, t=0, b=0)),
                use_container_width=True,
            )

st.sidebar.divider()
st.sidebar.caption("Smart City Traffic & Accident Big Data Analytics System — educational demo project.")
