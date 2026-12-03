-- India Power Capacity Analytics: SQL starter pack
-- Compatible with SQLite after importing analysis/monthly_clean.csv as monthly_capacity
-- and analysis/annual_fy.csv as annual_capacity.

-- 1. Preview and row count
SELECT COUNT(*) AS monthly_records FROM monthly_capacity;
SELECT * FROM monthly_capacity ORDER BY Date LIMIT 10;

-- 2. Latest capacity KPIs
SELECT Date, [Total capacity], [RE share], [Non-fossil share]
FROM monthly_capacity
WHERE [Total capacity] IS NOT NULL
ORDER BY Date DESC LIMIT 1;

-- 3. Year-wise average and maximum total capacity
SELECT Year,
       ROUND(AVG([Total capacity]), 2) AS avg_capacity_mw,
       ROUND(MAX([Total capacity]), 2) AS max_capacity_mw
FROM monthly_capacity
GROUP BY Year
ORDER BY Year;

-- 4. Renewable share trend
SELECT Date, ROUND([RE share] * 100, 2) AS renewable_share_pct
FROM monthly_capacity
WHERE [RE share] IS NOT NULL
ORDER BY Date;

-- 5. Find missing values (example for key measures)
SELECT
  SUM(CASE WHEN Hydro IS NULL THEN 1 ELSE 0 END) AS missing_hydro,
  SUM(CASE WHEN RES IS NULL THEN 1 ELSE 0 END) AS missing_res,
  SUM(CASE WHEN Solar IS NULL THEN 1 ELSE 0 END) AS missing_solar
FROM monthly_capacity;

-- 6. Find duplicate dates
SELECT Date, COUNT(*) AS row_count
FROM monthly_capacity
GROUP BY Date
HAVING COUNT(*) > 1;

-- 7. Year-over-year capacity growth using LAG (SQLite window function)
WITH yearly AS (
  SELECT Year, MAX([Total capacity]) AS year_end_capacity
  FROM monthly_capacity
  GROUP BY Year
),
growth AS (
  SELECT Year, year_end_capacity,
         LAG(year_end_capacity) OVER (ORDER BY Year) AS previous_year_capacity
  FROM yearly
)
SELECT Year, year_end_capacity, previous_year_capacity,
       ROUND(100.0 * (year_end_capacity - previous_year_capacity)
             / NULLIF(previous_year_capacity, 0), 2) AS yoy_growth_pct
FROM growth
ORDER BY Year;

-- 8. Energy source contribution in latest monthly record
SELECT Date, Hydro, [Coal/Lignite], Gas, Diesel, Nuclear, RES
FROM monthly_capacity
WHERE Date = (SELECT MAX(Date) FROM monthly_capacity WHERE [Total capacity] IS NOT NULL);
