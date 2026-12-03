"""Extended analysis of the supplied installed-capacity workbook.
Runs with pandas, numpy, openpyxl and matplotlib. No external data is mixed
into the primary capacity time series; supplementary official extracts live in research/.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analysis'/'extended'
OUT.mkdir(exist_ok=True)
wb=ROOT/'India_capacity_data_cleaned.xlsx'
monthly=pd.read_excel(wb,sheet_name='Clean_Monthly')
monthly=monthly[pd.to_datetime(monthly['Date'],errors='coerce').notna()].copy()
monthly['Date']=pd.to_datetime(monthly['Date'])
monthly=monthly.sort_values('Date')
# EDA: descriptive statistics and data quality profile
num=monthly.select_dtypes(include='number')
quality=pd.DataFrame({'column':monthly.columns,'missing_count':[monthly[c].isna().sum() for c in monthly.columns], 'missing_pct':[monthly[c].isna().mean()*100 for c in monthly.columns]})
quality.to_csv(OUT/'eda_missingness.csv',index=False)
num.describe().T.to_csv(OUT/'eda_descriptive_statistics.csv')
# Time series: annual means and year-end capacity snapshots
monthly['CalendarYear']=monthly.Date.dt.year
annual=monthly.groupby('CalendarYear').agg(total_capacity_mean=('Total capacity','mean'), total_capacity_last=('Total capacity','last'), RES_mean=('RES','mean'), RE_share_mean=('RE share','mean'), non_fossil_share_mean=('Non-fossil share','mean')).reset_index()
annual.to_csv(OUT/'time_series_annual_summary.csv',index=False)
# OLS trend regression (descriptive association/time trend, not causal)
def trend(y, label):
    z=monthly[['Date',y]].dropna().copy(); x=(z.Date-z.Date.min()).dt.days.to_numpy()/365.25; vals=z[y].to_numpy(float)
    slope,intercept=np.polyfit(x,vals,1); pred=intercept+slope*x
    ssr=((vals-pred)**2).sum(); sst=((vals-vals.mean())**2).sum(); r2=1-ssr/sst if sst else None
    return {'metric':label,'observations':len(vals),'slope_per_year':float(slope),'intercept':float(intercept),'r_squared':float(r2) if r2 is not None else None,'interpretation':'Descriptive linear time trend only; does not establish causality or forecast structural breaks.'}
reg=[trend('Total capacity','Total installed capacity (MW)'),trend('RES','Renewable installed capacity (MW)'),trend('RE share','Renewable share of installed capacity')]
(OUT/'linear_trend_regression.json').write_text(json.dumps(reg,indent=2),encoding='utf-8')
# Segmentation by transparent technology family mapping on latest valid monthly record
last=monthly.iloc[-1]
cols=['Hydro','Coal/Lignite','Gas','Diesel','Nuclear','RES']
mapg={'Hydro':'Renewable (large hydro)','Coal/Lignite':'Fossil','Gas':'Fossil','Diesel':'Fossil','Nuclear':'Non-fossil, non-renewable','RES':'Renewable (RES aggregate)'}
seg=pd.DataFrame([{'source':c,'capacity_mw':float(last[c]) if pd.notna(last[c]) else None,'segment':mapg[c]} for c in cols])
seg.to_csv(OUT/'latest_source_segments.csv',index=False)
summary={'latest_date':str(last.Date.date()),'latest_total_capacity_mw':float(last['Total capacity']),'segments':seg.to_dict(orient='records'),'methods':['EDA and missingness profiling','Annual time-series aggregation','OLS linear trend regression on time','Rule-based technology segmentation'],'limitations':['Installed capacity is not generation or consumption.','Trend regression is descriptive and not causal.','RES is an aggregate in the source workbook; sub-technology totals should not be double-counted.','No GLM fitted because the current capacity workbook does not contain a justified response distribution/exposure structure.']}
(OUT/'extended_analysis_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('Extended analysis written to',OUT)
