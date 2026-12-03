# Data Dictionary

## Clean_Monthly / monthly_capacity
- Date: month observation date.
- Year, Month: calendar time dimensions.
- FY (Apr-Mar): Indian financial year identifier.
- Hydro, Coal/Lignite, Gas, Diesel, Nuclear, RES: generation technology installed capacity fields.
- Small hydro, Wind, Biomass, Waste, Solar: RES sub-technology fields.
- Sub-tech source: provenance/status for sub-technology values.
- Total capacity: total installed capacity.
- Fossil / Non-fossil: calculated source group totals.
- RE share / Non-fossil share: ratios (0–1; multiply by 100 for percentage display).
- Solar share of RES / Solar YoY growth: solar metrics.
- RES check (RES - sum of parts): reconciliation check; near-zero indicates sub-parts sum to RES.

## Annual_FY
Annual March snapshot by Indian financial year. Includes net additions, YoY growth and renewable/non-fossil shares.

## Historical_1947_2005
Sparse historical capacity snapshots. Do not treat the records as a continuous monthly series.

## Analytical cautions
- Blank sub-technology values are not automatically zero.
- The monthly sheet includes explanatory footer rows; exclude rows without a valid Date.
- Some sub-technology values are estimated/interpolated according to the workbook's cleaning log. Retain provenance and disclose this in analysis.
- Installed capacity is not electricity generation, demand, or consumption.
