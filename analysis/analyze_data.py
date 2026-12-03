"""
India Power Capacity - Data Analyst workflow
Run from the project root: py analysis/analyze_data.py
Requires: pandas, numpy, openpyxl, matplotlib
"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "India_capacity_data_cleaned.xlsx"
OUT = ROOT / "analysis"
OUT.mkdir(exist_ok=True)

# Load source sheets; remove explanatory/footer rows, not genuine observations.
monthly = pd.read_excel(SOURCE, sheet_name="Clean_Monthly")
monthly["Date"] = pd.to_datetime(monthly["Date"], errors="coerce")
monthly = monthly[monthly["Date"].notna()].copy()
annual = pd.read_excel(SOURCE, sheet_name="Annual_FY")
annual = annual[pd.to_numeric(annual["Year (March snapshot)"], errors="coerce").notna()].copy()
historical = pd.read_excel(SOURCE, sheet_name="Historical_1947_2005")
historical["Date"] = pd.to_datetime(historical["Date"], errors="coerce")
historical = historical[historical["Date"].notna()].copy()

# Data quality checks
monthly = monthly.sort_values("Date")
duplicate_dates = monthly[monthly["Date"].duplicated(keep=False)]
missing = monthly.isna().sum().rename("missing_count").to_frame()
missing["missing_pct"] = (monthly.isna().mean() * 100).round(2)
numeric_cols = monthly.select_dtypes(include="number").columns
negative_counts = (monthly[numeric_cols] < 0).sum().rename("negative_count")
quality = missing.join(negative_counts, how="left").fillna({"negative_count": 0})
quality.to_csv(OUT / "data_quality_report.csv")
duplicate_dates.to_csv(OUT / "duplicate_date_records.csv", index=False)

# KPI / EDA summary
valid = monthly.dropna(subset=["Total capacity"])
first, last = valid.iloc[0], valid.iloc[-1]
summary = {
    "monthly_records": int(len(monthly)),
    "annual_records": int(len(annual)),
    "historical_snapshots": int(len(historical)),
    "date_start": str(first["Date"].date()),
    "date_end": str(last["Date"].date()),
    "latest_total_capacity_mw": float(last["Total capacity"]),
    "latest_re_share_pct": float(last["RE share"] * 100),
    "latest_non_fossil_share_pct": float(last["Non-fossil share"] * 100),
    "change_first_to_last_pct": float((last["Total capacity"] / first["Total capacity"] - 1) * 100),
    "duplicate_date_rows": int(len(duplicate_dates)),
}
pd.Series(summary, name="value").to_csv(OUT / "eda_summary.csv")

# Trend chart
plt.figure(figsize=(12, 5))
plt.plot(valid["Date"], valid["Total capacity"], linewidth=2)
plt.title("India - Total Installed Capacity Trend")
plt.xlabel("Date"); plt.ylabel("Capacity (MW)")
plt.tight_layout()
plt.savefig(OUT / "total_capacity_trend.png", dpi=160)
plt.close()

# Renewable share trend
plt.figure(figsize=(12, 5))
plt.plot(valid["Date"], valid["RE share"] * 100, label="Renewable share")
plt.plot(valid["Date"], valid["Non-fossil share"] * 100, label="Non-fossil share")
plt.title("Renewable and Non-fossil Share Trend")
plt.xlabel("Date"); plt.ylabel("Share (%)"); plt.legend()
plt.tight_layout()
plt.savefig(OUT / "renewable_share_trend.png", dpi=160)
plt.close()

# Latest source composition bar chart
components = ["Hydro", "Coal/Lignite", "Gas", "Diesel", "Nuclear", "RES"]
latest_values = last[components].dropna().sort_values()
plt.figure(figsize=(9, 5))
latest_values.plot(kind="barh")
plt.title(f"Installed Capacity by Major Source - {last['Date']:%b %Y}")
plt.xlabel("Capacity (MW)")
plt.tight_layout()
plt.savefig(OUT / "latest_source_mix.png", dpi=160)
plt.close()

# Export analysis-ready extracts
monthly.to_csv(OUT / "monthly_clean.csv", index=False)
annual.to_csv(OUT / "annual_fy.csv", index=False)
historical.to_csv(OUT / "historical_snapshots.csv", index=False)
print("Analysis complete. Outputs saved in:", OUT)
