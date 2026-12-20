-- analytics.sql
-- Run inside beeline:
--   docker compose exec hive-server beeline -u jdbc:hive2://localhost:10000 -f /hive/analytics.sql
--
-- All 15 required analytical queries against the `accidents` ORC table.
-- Tested against Hive 3.1.x syntax (bde2020/hive image used in docker-compose.yml).

USE smartcity;

-- 1. Total accidents by city
SELECT city, COUNT(*) AS total_accidents
FROM accidents
GROUP BY city
ORDER BY total_accidents DESC;

-- 2. Total accidents by district
SELECT district, COUNT(*) AS total_accidents
FROM accidents
GROUP BY district
ORDER BY total_accidents DESC;

-- 3. Total accidents by severity
SELECT severity, COUNT(*) AS total_accidents
FROM accidents
GROUP BY severity
ORDER BY total_accidents DESC;

-- 4. Total accidents by vehicle type
SELECT vehicle_type, COUNT(*) AS total_accidents
FROM accidents
GROUP BY vehicle_type
ORDER BY total_accidents DESC;

-- 5. Total accidents by weather
SELECT weather, COUNT(*) AS total_accidents
FROM accidents
GROUP BY weather
ORDER BY total_accidents DESC;

-- 6. Total accidents by road condition
SELECT road_condition, COUNT(*) AS total_accidents
FROM accidents
GROUP BY road_condition
ORDER BY total_accidents DESC;

-- 7. Total accidents by traffic density
SELECT traffic_density, COUNT(*) AS total_accidents
FROM accidents
GROUP BY traffic_density
ORDER BY total_accidents DESC;

-- 8. Total accidents by year
SELECT year, COUNT(*) AS total_accidents
FROM accidents
GROUP BY year
ORDER BY year;

-- 9. Total accidents by month
SELECT month, COUNT(*) AS total_accidents
FROM accidents
GROUP BY month
ORDER BY month;

-- 10. Total casualties by city
SELECT city, SUM(casualties) AS total_casualties
FROM accidents
GROUP BY city
ORDER BY total_casualties DESC;

-- 11. Average casualties by severity
SELECT severity, ROUND(AVG(casualties), 2) AS avg_casualties
FROM accidents
GROUP BY severity
ORDER BY avg_casualties DESC;

-- 12. Accident-type distribution
SELECT accident_type, COUNT(*) AS total_accidents,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total
FROM accidents
GROUP BY accident_type
ORDER BY total_accidents DESC;

-- 13. City and severity cross-analysis
SELECT city, severity, COUNT(*) AS total_accidents
FROM accidents
GROUP BY city, severity
ORDER BY city, total_accidents DESC;

-- 14. Weather and severity cross-analysis
SELECT weather, severity, COUNT(*) AS total_accidents
FROM accidents
GROUP BY weather, severity
ORDER BY weather, total_accidents DESC;

-- 15. Road-condition and severity cross-analysis
SELECT road_condition, severity, COUNT(*) AS total_accidents
FROM accidents
GROUP BY road_condition, severity
ORDER BY road_condition, total_accidents DESC;
