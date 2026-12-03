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

## User registration, sign-in and database (new)
The project now includes a local Flask + SQLite account system.

### Start the full application (use this instead of `py -m http.server`)
Open the project folder in VS Code Terminal and run:

```powershell
py -m pip install -r requirements.txt
py server.py
```

Keep the terminal running, then open `http://127.0.0.1:8000`.

- Register / sign in: `http://127.0.0.1:8000/auth`
- Administrator login: `http://127.0.0.1:8000/admin/login`
- User database: after administrator login, the `/admin` page shows registered users and supports CSV export.
- SQLite database file: `database/gridinsight.db` (created automatically the first time the backend starts).

### Local demo administrator credentials
- Email: `admin@gridinsight.local`
- Password: `GridAdmin@2026`

Change these before sharing/deploying the project. In PowerShell, set custom values before starting the server:

```powershell
$env:GRIDINSIGHT_ADMIN_EMAIL="your-admin-email@example.com"
$env:GRIDINSIGHT_ADMIN_PASSWORD="use-a-strong-unique-password"
$env:GRIDINSIGHT_SECRET="use-a-long-random-secret"
py server.py
```

The administrator account is initialized/updated from these environment variables at server startup. Do not commit real credentials or share the SQLite database publicly. Passwords are stored as Werkzeug password hashes, not plaintext. The admin API excludes password hashes. This is an educational local prototype; production deployment needs HTTPS, stronger secret management, CSRF protection, rate limiting, backups and a formal privacy notice. Collect only user information you actually need.


## Single-site authentication-first workflow (updated)
The first page at `http://127.0.0.1:8000` is now an authentication gate:
1. A new visitor sees **Register** first.
2. After successful registration, the form switches to **Sign in**. Registration does not automatically sign the user in.
3. Returning users select **Sign in** and enter their existing email/password.
4. A signed-in user enters the analytics workspace. Dashboard and Research & Policy are sections/modules in this same site.
5. The **Admin** tab on the landing screen lets the administrator sign in. After admin login, the same site reveals the registered-users table.
6. Existing authenticated sessions skip the registration screen and go directly to the workspace on refresh.
7. Sign out returns to the authentication landing screen.

Start the backend from the folder that contains `server.py` and `requirements.txt` (in the extracted archive this is the inner `India_Capacity_Analytics` folder):

```powershell
py -m pip install -r requirements.txt
py server.py
```

Keep the terminal open and visit only `http://127.0.0.1:8000`. Do not use `py -m http.server`; that static server cannot process registration, login or SQLite operations. The database is created automatically at `database/gridinsight.db`. Admin access and the user table are part of this same website; the separate HTML files are legacy/reference pages and are not needed for the main workflow.
