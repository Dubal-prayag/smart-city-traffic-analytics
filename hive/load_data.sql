-- load_data.sql
-- Run inside beeline:
--   docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000 -f /hive/load_data.sql
--
-- Populates the ORC-backed `accidents` table from the external CSV table
-- `accidents_raw`. This gives much faster analytics queries than querying
-- the raw CSV directly.

USE smartcity;

INSERT OVERWRITE TABLE accidents
SELECT
    accident_id, city, district, accident_date, accident_time,
    year, month, day, hour, latitude, longitude, weather, road_condition,
    vehicle_type, accident_type, severity, vehicles_involved, casualties,
    traffic_density
FROM accidents_raw
WHERE accident_id IS NOT NULL AND accident_id != '';

SELECT COUNT(*) AS total_rows_loaded FROM accidents;
