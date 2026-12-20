#!/usr/bin/env python3
"""
smart_city_analysis.py
-----------------------
PySpark analytics job for the Smart City Traffic & Accident Big Data
Analytics System.

Reads the accidents dataset (either directly from HDFS or from a local
path, controlled by --input), applies schema + cleaning with the Spark
DataFrame API, computes all required aggregations using Spark (NOT
Pandas), and writes the results as small CSV files that the Streamlit
dashboard reads.

Usage (inside the spark-submit / spark-master container):

    spark-submit spark/smart_city_analysis.py \
        --input hdfs://namenode:9000/smartcity/accidents/accidents.csv \
        --output /data/results

Local test run (no cluster, uses local[*] master):

    python spark/smart_city_analysis.py --input data/sample_accidents.csv --output results --local
"""

import argparse
import os

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, DoubleType
)

SCHEMA = StructType([
    StructField("accident_id", StringType(), True),
    StructField("city", StringType(), True),
    StructField("district", StringType(), True),
    StructField("date", StringType(), True),
    StructField("time", StringType(), True),
    StructField("year", IntegerType(), True),
    StructField("month", IntegerType(), True),
    StructField("day", IntegerType(), True),
    StructField("hour", IntegerType(), True),
    StructField("latitude", DoubleType(), True),
    StructField("longitude", DoubleType(), True),
    StructField("weather", StringType(), True),
    StructField("road_condition", StringType(), True),
    StructField("vehicle_type", StringType(), True),
    StructField("accident_type", StringType(), True),
    StructField("severity", StringType(), True),
    StructField("vehicles_involved", IntegerType(), True),
    StructField("casualties", IntegerType(), True),
    StructField("traffic_density", StringType(), True),
])


def build_spark(app_name="SmartCityAnalytics", local=False):
    builder = SparkSession.builder.appName(app_name)
    if local:
        builder = builder.master("local[*]")
    return builder.getOrCreate()


def load_and_clean(spark, input_path):
    df = (
        spark.read
        .option("header", True)
        .schema(SCHEMA)
        .csv(input_path)
    )

    # Clean: drop rows without an accident_id, coalesce nulls for numeric
    # fields used in aggregations, and parse a proper date column.
    df = df.filter(F.col("accident_id").isNotNull())
    df = df.withColumn("casualties", F.coalesce(F.col("casualties"), F.lit(0)))
    df = df.withColumn("vehicles_involved", F.coalesce(F.col("vehicles_involved"), F.lit(1)))
    df = df.withColumn("event_date", F.to_date(F.col("date"), "yyyy-MM-dd"))

    return df


def write_single_csv(df, out_dir, name):
    """Coalesce to one partition and write a single, dashboard-friendly CSV."""
    tmp_dir = os.path.join(out_dir, f"_tmp_{name}")
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(tmp_dir)

    # Find the part-* file Spark produced and rename it to <name>.csv
    part_file = None
    for fname in os.listdir(tmp_dir):
        if fname.startswith("part-") and fname.endswith(".csv"):
            part_file = os.path.join(tmp_dir, fname)
            break
    if part_file is None:
        raise RuntimeError(f"No output part file found for {name}")

    final_path = os.path.join(out_dir, f"{name}.csv")
    os.replace(part_file, final_path)

    # Clean up the temp Spark output directory (_SUCCESS marker, crc files, etc.)
    for fname in os.listdir(tmp_dir):
        os.remove(os.path.join(tmp_dir, fname))
    os.rmdir(tmp_dir)

    print(f"  wrote {final_path}")


def run_analytics(df, out_dir):
    os.makedirs(out_dir, exist_ok=True)

    print("Computing: city-wise accident counts")
    city_counts = df.groupBy("city").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(city_counts, out_dir, "city_counts")

    print("Computing: district-wise accident counts")
    district_counts = df.groupBy("city", "district").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(district_counts, out_dir, "district_counts")

    print("Computing: severity distribution")
    severity_dist = df.groupBy("severity").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(severity_dist, out_dir, "severity_distribution")

    print("Computing: weather distribution")
    weather_dist = df.groupBy("weather").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(weather_dist, out_dir, "weather_distribution")

    print("Computing: road condition distribution")
    road_dist = df.groupBy("road_condition").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(road_dist, out_dir, "road_condition_distribution")

    print("Computing: vehicle type distribution")
    vehicle_dist = df.groupBy("vehicle_type").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(vehicle_dist, out_dir, "vehicle_distribution")

    print("Computing: accident type distribution")
    type_dist = df.groupBy("accident_type").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(type_dist, out_dir, "accident_type_distribution")

    print("Computing: traffic density distribution")
    traffic_dist = df.groupBy("traffic_density").agg(F.count("*").alias("total_accidents")) \
        .orderBy(F.desc("total_accidents"))
    write_single_csv(traffic_dist, out_dir, "traffic_density_distribution")

    print("Computing: monthly trend (year, month)")
    monthly_trend = df.groupBy("year", "month").agg(F.count("*").alias("total_accidents")) \
        .orderBy("year", "month")
    write_single_csv(monthly_trend, out_dir, "monthly_trend")

    print("Computing: hourly trend")
    hourly_trend = df.groupBy("hour").agg(F.count("*").alias("total_accidents")) \
        .orderBy("hour")
    write_single_csv(hourly_trend, out_dir, "hourly_trend")

    print("Computing: day-of-week style yearly trend")
    yearly_trend = df.groupBy("year").agg(F.count("*").alias("total_accidents")) \
        .orderBy("year")
    write_single_csv(yearly_trend, out_dir, "yearly_trend")

    print("Computing: casualty statistics")
    casualty_stats = df.agg(
        F.sum("casualties").alias("total_casualties"),
        F.round(F.avg("casualties"), 3).alias("avg_casualties"),
        F.max("casualties").alias("max_casualties"),
    )
    write_single_csv(casualty_stats, out_dir, "casualty_stats")

    print("Computing: casualties by city")
    casualties_by_city = df.groupBy("city").agg(
        F.sum("casualties").alias("total_casualties"),
        F.round(F.avg("casualties"), 3).alias("avg_casualties"),
    ).orderBy(F.desc("total_casualties"))
    write_single_csv(casualties_by_city, out_dir, "casualties_by_city")

    print("Computing: city x severity cross-tab")
    city_severity = df.groupBy("city", "severity").agg(F.count("*").alias("total_accidents"))
    write_single_csv(city_severity, out_dir, "city_severity_crosstab")

    print("Computing: overview summary")
    overview = df.agg(
        F.count("*").alias("total_accidents"),
        F.countDistinct("city").alias("num_cities"),
        F.countDistinct("district").alias("num_districts"),
        F.sum("casualties").alias("total_casualties"),
        F.round(F.avg("casualties"), 3).alias("avg_casualties"),
        F.min("event_date").alias("earliest_date"),
        F.max("event_date").alias("latest_date"),
    )
    write_single_csv(overview, out_dir, "overview")

    print(f"All Spark analytics results written to: {out_dir}")


def main():
    parser = argparse.ArgumentParser(description="Run Spark analytics for Smart City accidents dataset.")
    parser.add_argument("--input", required=True, help="Path to accidents CSV (local path or hdfs://...)")
    parser.add_argument("--output", required=True, help="Local directory to write result CSVs to")
    parser.add_argument("--local", action="store_true", help="Force local[*] Spark master (for quick testing)")
    args = parser.parse_args()

    spark = build_spark(local=args.local)
    spark.sparkContext.setLogLevel("WARN")

    try:
        df = load_and_clean(spark, args.input)
        df.cache()
        total = df.count()
        print(f"Loaded {total:,} valid records from {args.input}")
        run_analytics(df, args.output)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
