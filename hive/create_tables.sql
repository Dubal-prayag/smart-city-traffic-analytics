-- create_tables.sql
-- Run inside the Hive container / beeline shell:
--   docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000 -f /hive/create_tables.sql
--
-- Creates the smartcity database and the raw accidents table (external,
-- backed by the CSV file already uploaded to HDFS), plus a Parquet-backed
-- managed table used for faster analytics queries.

CREATE DATABASE IF NOT EXISTS smartcity;
USE smartcity;

-- Raw external table pointing directly at the CSV in HDFS.
DROP TABLE IF EXISTS accidents_raw;
CREATE EXTERNAL TABLE accidents_raw (
    accident_id        STRING,
    city                STRING,
    district            STRING,
    accident_date       STRING,
    accident_time       STRING,
    year                INT,
    month               INT,
    day                 INT,
    hour                INT,
    latitude            DOUBLE,
    longitude           DOUBLE,
    weather             STRING,
    road_condition      STRING,
    vehicle_type        STRING,
    accident_type       STRING,
    severity            STRING,
    vehicles_involved   INT,
    casualties          INT,
    traffic_density     STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/smartcity/accidents/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Managed table stored as ORC for faster repeated analytical queries.
DROP TABLE IF EXISTS accidents;
CREATE TABLE accidents (
    accident_id        STRING,
    city                STRING,
    district            STRING,
    accident_date       STRING,
    accident_time       STRING,
    year                INT,
    month               INT,
    day                 INT,
    hour                INT,
    latitude            DOUBLE,
    longitude           DOUBLE,
    weather             STRING,
    road_condition      STRING,
    vehicle_type        STRING,
    accident_type       STRING,
    severity            STRING,
    vehicles_involved   INT,
    casualties          INT,
    traffic_density     STRING
)
STORED AS ORC;

SHOW TABLES;
