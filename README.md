# GRIDINSIGHT — Renewable Energy Transition Analytics

An interactive Data Analyst project built around the supplied India installed-capacity workbook and supplemented with limited official generation, tariff-reference, cost and policy material.

## Open the project
1. Extract the ZIP.
2. Open the folder in VS Code.
3. In the terminal run `py -m http.server 8000`.
4. Keep the terminal running and open `http://localhost:8000`.
5. `index.html` is the capacity dashboard. Use **Research & Policy** in the top bar or open `http://localhost:8000/research.html` for the supplementary theme requirements.

## Main modules
- `index.html`: dynamic installed-capacity dashboard.
- `research.html`: generation mix, tariff reference, cost benchmark, grid integration, policy context and interactive investment sensitivity model.
- `app.js`, `research.js`: dashboard logic and research visualizations/calculator.
- `data.json`: data extracted from the provided cleaned workbook.
- `analysis/`: reproducible Python EDA, time-series and regression analysis, CSV exports, data dictionary and quality report.
- `analysis/extended_analysis.py`: additional EDA, annual time-series aggregation, descriptive OLS trends and rule-based technology segmentation.
- `sql/`: SQL analysis query packs.
- `research/`: supplementary official data extracts, scenario assumptions and source register.
- `PROJECT_REPORT.md`: methods, KPI decision, inference limitation, AI-use disclosure and data requirements.

## Python analysis
Install: `py -m pip install pandas numpy openpyxl matplotlib`

Run primary workflow: `py analysis/analyze_data.py`

Run extended workflow: `py analysis/extended_analysis.py`

## Data boundaries — read before interpreting
- The supplied workbook is an installed-capacity dataset (MW), not generation (MU), demand or consumption.
- Supplementary generation observations cover only Apr-2025 to Mar-2026 from MNRE Table 5.3 (CEA source).
- Tariff values are CERC REC regulatory reference bands from 2022, not a time series of actual auction/PPA prices.
- Solar capital cost is a single CERC normative benchmark for FY 2024-25, not a multi-year cost trajectory.
- Scenario model inputs are illustrative user assumptions, not a forecast, actual subsidy entitlement or investment recommendation.
- The project does not infer causation from correlated trends. It does not claim a complete investment bankability assessment.
- Missing values remain missing; sparse historical snapshots are kept separate from monthly observations.

## Course concepts demonstrated
EDA, time-series aggregation/trend analysis, linear regression (descriptive trend only), rule-based segmentation, KPI design, visualization, SQL aggregation and data-quality profiling. GLM is intentionally not forced because the present dataset does not support a well-specified GLM response/exposure design.

## Sources
See `research/source_register.md` for official source references and scope notes.
