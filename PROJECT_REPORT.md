# Renewable Energy Transition Analytics — Project Report

## 1. Objective and scope
Analyse India's installed power-capacity transition using the supplied cleaned workbook, then supplement it with official generation, regulatory tariff-reference, capital-cost and policy material. The project distinguishes observed data from assumptions and qualitative research.

## 2. Data sources and coverage
### Primary dataset (provided workbook)
- `Clean_Monthly`: 250 valid monthly observations, Jan-2006 to Oct-2026.
- `Annual_FY`: 29 financial-year snapshots.
- `Historical_1947_2005`: 14 sparse historical snapshots.
- `Cleaning_Log`: source workbook's cleaning notes.

### Supplementary official extracts
- `research/generation_2025_26.csv`: monthly generation by thermal, nuclear, large hydro and RES, Apr-2025 to Mar-2026, from MNRE Table 5.3 (CEA source).
- `research/tariff_reference.csv`: CERC REC tariff reference bands (2022). They are not actual current auction prices and not a continuous tariff series.
- `research/cost_benchmarks.csv`: one CERC solar PV normative capital-cost benchmark for FY 2024-25 (₹308.03 lakh/MW), not a universal EPC quote or a historical cost curve.
- `research/grid_integration_challenges.csv`: qualitative grid-integration framework anchored to CEA's stated planning and storage functions.
- `research/policy_scenarios.csv`: explicitly illustrative assumptions, not government forecasts or scheme entitlements.

## 3. Analytical decisions
### KPI selected: Renewable share of installed capacity
Definition: RES installed capacity divided by total installed capacity, as defined by the source workbook. It directly communicates the scale of renewable assets in the installed fleet and is interpretable over time.
Alternatives considered: absolute RES capacity (MW), non-fossil share, annual RES additions, and generation share. Absolute MW measures scale but not mix; non-fossil share includes nuclear and large hydro according to the workbook's definition; additions measure yearly change but not accumulated fleet composition; generation share measures delivered electricity rather than installed assets and is therefore analysed separately using the supplementary MNRE series.

### Technology segmentation
A transparent rule-based grouping is used: fossil (coal/lignite, gas, diesel), renewable RES aggregate, large hydro, and nuclear (non-fossil but not grouped as RES). The RES aggregate must not be added to its sub-technologies if those are already included in RES.

## 4. Methods implemented
- EDA: descriptive statistics and missingness profiling.
- Time-series analysis: annual aggregation of monthly installed capacity and renewable share.
- Regression: ordinary least-squares linear trend against elapsed years for total capacity, RES capacity and RE share. These are descriptive trend coefficients, not causal estimates or reliable long-range forecasts.
- Segmentation: rule-based technology-family grouping for the latest observation.
- SQL: latest snapshot, annual aggregation and year-over-year comparison queries.
- Dashboard: dynamic date/source filters, KPIs, charts, table search, pagination, CSV export and auto-generated insights.
- Research dashboard: monthly generation mix, tariff reference bands, solar cost benchmark, grid integration issues and an interactive sensitivity calculator.

A GLM is not fitted: the provided capacity series does not, by itself, define a justified count/proportion response model with the required distribution and exposure structure. Forcing a GLM would add complexity without a defensible statistical question.

## 5. One inference the project does NOT support
Claim not supported: “More installed solar capacity caused a reduction in coal generation / tariffs.”
Why unsupported: capacity is not actual generation; the workbook does not include hourly dispatch, weather, demand, fuel prices, grid constraints, curtailment, PPA tariffs or a counterfactual. Correlation or coincident trends cannot establish causation.
Data/design needed: source-wise generation over a long consistent period, hourly/daily demand and dispatch, weather/irradiance/wind, fuel prices, plant availability, transmission congestion, curtailment, PPA/auction tariffs, policy dates and a defensible causal design (e.g., panel/event-study with suitable controls and robustness checks).

## 6. Investment scenario model
The web calculator adjusts the FY 2024-25 CERC solar benchmark by user-entered assumed capex reduction and subsidy percentage, then multiplies by project MW. It is a sensitivity illustration only. It is not IRR, NPV, LCOE or a bankability decision. A full model needs generation yield, degradation, tariff/offtake, O&M, financing, taxes, land, insurance, curtailment, project life and actual scheme eligibility.

## 7. AI use disclosure
ChatGPT was used as an assisting tool to help structure the dashboard, generate and explain portions of HTML/CSS/JavaScript/Python/SQL, draft analysis documentation and identify limitations/research sources. AI output was treated as a draft: data values and source references must be checked against the underlying workbook and official publications before academic submission. No AI-generated result is represented as a primary source.

## 8. Git change log
See `git log --oneline --decorate`. Commits represent actual project milestones saved in this repository. Dates are the dates the repository commits were created, not reconstructed historical dates.

## 9. Limitations and next data requirements
A full theme-level evaluation still needs consistent multi-year generation, actual tariff/auction/PPA time series, multi-year cost benchmarks, project-level financial cash flows, state-wise policy uptake, grid congestion/curtailment and storage deployment/operation data. The current project fulfils the available-data analysis and provides an honest research framework for these gaps; it does not fabricate missing observations.

## User registration and database module
A Flask backend and SQLite database were added for account registration and sign-in. The registration form stores full name, email, optional phone and optional institution; passwords are hashed before storage. The authenticated administrator page lists registered account details and offers CSV export. Password hashes are never returned by the admin listing endpoint. The local SQLite file is created at `database/gridinsight.db` on first server startup. The local demo administrator credentials are documented in README and must be changed before any deployment. This module is a local educational prototype, not a production identity service.
