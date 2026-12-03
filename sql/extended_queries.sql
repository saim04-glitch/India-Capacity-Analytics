-- Import analysis/monthly_clean.csv into SQLite as monthly_capacity.
-- Time-series trend preparation by calendar year
SELECT CAST(substr(Date,1,4) AS INTEGER) AS calendar_year,
       AVG([Total capacity]) AS avg_installed_capacity_mw,
       MAX([Total capacity]) AS year_end_capacity_mw,
       AVG(RES) AS avg_res_capacity_mw,
       AVG([RE share]) AS avg_re_share
FROM monthly_capacity
GROUP BY CAST(substr(Date,1,4) AS INTEGER)
ORDER BY calendar_year;

-- Source mix from the latest record (installed capacity, not generation)
SELECT Date, [Total capacity], Hydro, [Coal/Lignite], Gas, Diesel, Nuclear, RES
FROM monthly_capacity
ORDER BY Date DESC LIMIT 1;

-- Year-over-year capacity change (requires one row per month)
SELECT cur.Date, cur.[Total capacity] - prev.[Total capacity] AS yoy_change_mw
FROM monthly_capacity cur
JOIN monthly_capacity prev
  ON prev.Date = date(cur.Date, '-1 year')
ORDER BY cur.Date;
