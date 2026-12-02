# Finance360
### HUL Financial Performance, Cash Flow & Working Capital Analytics

> **"From reported financials to actionable business intelligence."**

---

## 1. Business Problem & Project Objectives

Profitability metrics alone can mask cash-flow and working-capital stress. **Finance360** is an end-to-end financial analytics portfolio project built on **Hindustan Unilever Limited (HUL)** audited consolidated financial statements (**FY21–FY25**, ₹ crore) to connect the **Income Statement, Balance Sheet, and Cash Flow Statement** and answer five management questions:

1. **Is the company's financial performance improving?**
2. **Where are expenses growing faster than revenue?**
3. **Is reported profit supported by operating cash flow?**
4. **Is working capital becoming less efficient?**
5. **Which financial indicators deserve management attention?**

**Objectives:** Deliver a reproducible, interview-explainable workflow spanning verified raw filings → Python validation & PostgreSQL → dual SQL/Python KPI reconciliation → interactive Jupyter Notebook & Excel analysis → 5-page Power BI report & early-warning signals.

## 2. Power BI Executive Dashboard

![Finance360 Executive Overview](powerbi/dashboard.png)

*(Genuine Power BI Desktop Executive Overview exported from [`powerbi/Finance360.pbix`](powerbi/Finance360.pbix) / [`powerbi/Finance360.pdf`](powerbi/Finance360.pdf). All 5 interactive report pages are shown below.)*

<details>
<summary><strong>View All 5 Power BI Report Pages (Click to Expand)</strong></summary>

#### Page 1 — Executive Overview
![Executive Overview](powerbi/screenshots/01_executive_overview.png)

#### Page 2 — Profitability & Financial Performance
![Profitability](powerbi/screenshots/02_profitability.png)

#### Page 3 — Budget vs. Actual Variance (Illustrative Budget)
![Budget vs Actual](powerbi/screenshots/03_budget_vs_actual.png)

#### Page 4 — Working Capital & Cash Flow
![Working Capital & Cash Flow](powerbi/screenshots/04_working_capital_cash_flow.png)

#### Page 5 — Management Intelligence & Scenarios
![Management Intelligence](powerbi/screenshots/05_management_intelligence.png)

</details>

## 3. Technology Stack

- **Database & SQL:** PostgreSQL (`sql/schema.sql`, `sql/analysis.sql` — CTEs, `LAG`, `JOIN`, `CASE WHEN`, `GROUP BY`, `NULLIF`)
- **Python & Notebooks:** Python 3, Pandas, NumPy, Matplotlib, Jupyter (`notebooks/Finance360_Analysis.ipynb`), `pytest`
- **Excel & BI:** OpenPyXL live-formula workbook (`reports/Finance360_Financial_Analysis.xlsx`), Power BI Desktop PBIP + DAX (`powerbi/pbip/Finance360.pbip`, `powerbi/dax_measures.dax`)

## 4. Architecture

```mermaid
flowchart LR
    A["HUL Annual Reports<br/>(FY21–FY25 Consolidated, ₹ Cr)"] --> B["Raw Datasets<br/>data/hul_financials.csv<br/>data/illustrative_budget.csv"]
    B --> C["Python ETL & DQ<br/>src/pipeline.py"]
    C --> D["PostgreSQL Schema<br/>sql/schema.sql<br/>(3 Core Tables)"]
    D --> E["Analytical SQL<br/>sql/analysis.sql<br/>(5 KPI Queries)"]
    C --> F["Python Metrics & Alerts<br/>src/metrics.py<br/>src/alerts.py"]
    E <-->|"Verified by pytest (8/8)"| F
    F --> G["Jupyter Notebook & Excel<br/>notebooks/ & reports/"]
    D --> H["Power BI 5-Page Report<br/>powerbi/pbip/Finance360.pbip"]
```

## 5. Five-Year HUL Data Coverage & Audit Trail

- **Company & Basis:** Hindustan Unilever Limited (`NSE: HINDUNILVR` | `BSE: 500696`), **Consolidated Ind AS** financial statements, unit **₹ crore**.
- **Historical Period:** **FY21 (2020–21)** through **FY25 (2024–25)** — five complete audited financial years (historical comparison, not econometric forecasting).
- **FY26 Comparability Boundary:** In FY26, HUL demerged its Ice Cream business into Kwality Wall's (India) Limited (Ind AS 105 Discontinued Operations). Standardizing on **FY21–FY25** preserves a strictly comparable pre-demerger Consolidated perimeter.
- **Full Audit Trail:** Official HUL Investor Relations URLs, line-item mappings, and accounting treatments are documented in [SOURCES.md](SOURCES.md).

## 6. Verified Financial Findings (FY21–FY25 Consolidated Actuals)

1. **FY25 Profit-to-Cash Divergence:** Consolidated Revenue grew **+1.98%** (₹61,896 Cr → ₹63,121 Cr) and Net Profit (PAT) grew **+3.78%** (₹10,282 Cr → ₹10,671 Cr), yet **Operating Cash Flow dropped -23.16%** (₹15,469 Cr → ₹11,886 Cr) and Free Cash Flow fell **-24.06%** (₹14,001 Cr → ₹10,632 Cr), reducing **OCF/PAT conversion from 1.50x to 1.11x**.
2. **Working Capital & Liquidity Stretch Behind a Negative CCC:** While HUL maintains a structurally negative Cash Conversion Cycle (**-60.1 days** in FY25, supported by 130.1 Payable Days), **Receivable Days (DSO) lengthened every consecutive year** from **13.9 days (FY22) → 19.7 days (FY25)** (+5.8 days; closing trade receivables +27.4% YoY in FY25), closing inventories grew **+9.8% YoY**, and **Current Ratio compressed from 1.66x (FY24) to 1.33x (FY25)**.
3. **Expense Growth Outpacing Revenue:** Total Expenses grew **+2.54%** in FY25 vs. Revenue growth of **+1.98%**, moderating **Derived EBITDA Margin** by **16 bps** (23.69% → 23.53%) and **-119 bps** across the 5-year window (24.72% in FY21 → 23.53% in FY25).

## 7. Key Financial KPIs & SQL/Python Methodology

All KPIs are computed independently in [`sql/analysis.sql`](sql/analysis.sql) and [`src/metrics.py`](src/metrics.py) and cross-verified automatically by `tests/test_metrics.py`:

| Metric | Formula | Notes / Accounting Treatment |
| :--- | :--- | :--- |
| **Revenue Growth %** | `(Current Rev − Previous Rev) / Previous Rev × 100` | `NULL` / `NaN` in FY21 (base year) |
| **Derived EBITDA** | `Revenue − (Total Expenses − D&A − Finance Costs)` | Derived consistently (excludes Other Income & Exceptional Items) |
| **EBITDA / PAT Margin %** | `Derived EBITDA / Revenue × 100` and `PAT / Revenue × 100` | Reported vs. derived clearly distinguished |
| **Free Cash Flow (FCF)** | `Operating Cash Flow − Capital Expenditure` | CapEx = Purchase of PPE (positive outflow magnitude) |
| **Current / Quick Ratio** | `CA / CL` and `(CA − Inventories) / CL` | Protected against zero denominators (`NULLIF` / `safe_divide`) |
| **Inventory Days (DIO)** | `Average Inventories / COGS × 365` | 2-point average `(Open + Close) / 2`; `NaN` in FY21 |
| **Receivable Days (DSO)** | `Average Trade Receivables / Revenue × 365` | 2-point average; `NaN` in FY21 |
| **Payable Days (DPO)** | `Average Trade Payables / COGS × 365` | **Proxy:** COGS proxies Credit Purchases (not separately disclosed) |
| **Cash Conversion Cycle** | `DIO + DSO − DPO` | Negative CCC reflects supplier-financed FMCG structure |
| **Budget Variance** | `Actual − Budget` and `(Actual − Budget) / Budget × 100` | Revenue/EBITDA/OCF `≥ 0` Favourable; OpEx `≤ 0` Favourable |

## 8. Illustrative Budget, Scenario Sensitivity & Early Warning System

- **Illustrative Budget (`data/illustrative_budget.csv`):** Explicitly labelled *"Illustrative budget assumptions — not actual HUL internal budgets."* Never mixed with actual HUL filings.
- **3-Scenario Sensitivity (`src/metrics.py`):** Conservative (+2% rev, -75 bps margin), Base (+5% rev, flat margin), and Optimistic (+8% rev, +60 bps margin) anchored on FY25 actuals — strictly hypothetical FP&A sensitivity models, not HUL management forecasts.
- **5-Indicator Early Warning Engine (`src/alerts.py`):** Monitors (1) Revenue up / OCF down divergence, (2) Receivable days deterioration, (3) Inventory days / closing build-up, (4) Operating expenses vs. illustrative budget, and (5) Current ratio / CCC deterioration. Alerts are **monitoring signals for management investigation**, never predictions of insolvency or proof of fraud.

## 9. Installation & Execution Instructions

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run data cleaning & accounting reconciliation checks
python src/pipeline.py

# 3. (Optional) Load verified tables into PostgreSQL (never hardcode credentials)
$env:DATABASE_URL = "postgresql://postgres:<password>@localhost:5432/finance360"
python src/pipeline.py --load-db

# 4. Run financial analysis, budget variance & 3-scenario sensitivity
python -m src.metrics

# 5. Run the 5-indicator rule-based Early Warning System
python -m src.alerts

# 6. Execute automated unit & SQL-vs-Python consistency tests (8/8)
pytest -v

# 7. Open the executed Jupyter Notebook or Excel workbook
#    notebooks/Finance360_Analysis.ipynb
#    reports/Finance360_Financial_Analysis.xlsx
```

## 10. Power BI Report Access & Setup

- **Packaged Interactive Report:** Open [`powerbi/Finance360.pbix`](powerbi/Finance360.pbix) directly in **Power BI Desktop** (data embedded; all 5 pages and 66 DAX measures ready to explore).
- **PDF Export & Page Screenshots:** [`powerbi/Finance360.pdf`](powerbi/Finance360.pdf) and 200-DPI PNG captures in `powerbi/screenshots/`.
- **Source PBIP Project & DAX:** [`powerbi/pbip/Finance360.pbip`](powerbi/pbip/Finance360.pbip) and [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) (66 synced measures including FY25 Executive Snapshot KPIs across Pages 1–4 and FY21–FY25 Revenue CAGR of 7.64%). *(Note: Power Query CSV paths default to `E:\FINANCE360\data\`; update the path in Power Query Editor if refreshing from a different directory.)*

## 11. Analytical Limitations

- **Historical Comparison Only:** Five annual observations support historical trend analysis and sensitivity modelling, not statistical forecasting.
- **FY26 Perimeter Exclusion:** Excludes FY26 to avoid mixing post-demerger Continuing Operations with pre-demerger Consolidated statements.
- **Payable Days Proxy:** Uses COGS as a documented proxy for Credit Purchases.
- **FY21 Average-Balance Working Capital Days:** Left `NULL` / `NaN` because FY20 opening balances are outside the 5-year window.
- **Hypothetical Budgets & Scenarios:** Clearly separated from verified HUL actuals.

## 12. Repository Structure

```text
FINANCE360/
├── README.md                                  # Recruiter overview, findings, formulas & setup
├── SOURCES.md                                 # Official HUL URLs, line-item mapping & audit trail
├── requirements.txt                           # Python dependencies
├── .gitignore                                 # Excludes cache, credentials, PDFs, dumps & venvs
├── data/
│   ├── hul_financials.csv                     # Verified HUL Consolidated Actuals (FY21–FY25, ₹ Cr)
│   └── illustrative_budget.csv                # Hypothetical FP&A budget (clearly labelled)
├── notebooks/
│   └── Finance360_Analysis.ipynb              # Executed 17-section financial analysis notebook
├── reports/
│   └── Finance360_Financial_Analysis.xlsx     # 5-sheet live-formula Excel analysis workbook
├── sql/
│   ├── schema.sql                             # 3-table PostgreSQL schema with CHECK constraints
│   └── analysis.sql                           # 5 analytical SQL queries (CTEs, LAG, JOIN, CASE)
├── src/
│   ├── pipeline.py                            # Data cleaning, DQ checks & PostgreSQL loader
│   ├── metrics.py                             # Independent KPI, variance & scenario engine
│   └── alerts.py                              # 5-indicator rule-based Early Warning System
├── powerbi/
│   ├── Finance360.pbix                        # Packaged 5-page Power BI Desktop report (~135 KB)
│   ├── Finance360.pdf                         # 5-page PDF export from Power BI Desktop
│   ├── pbip/Finance360.pbip                   # Source Power BI Project (model + report)
│   ├── dax_measures.dax                       # 66 synced DAX measures for all 5 pages
│   ├── dashboard.png                          # Executive Overview screenshot
│   └── screenshots/                           # 200-DPI PNG captures of all 5 report pages
└── tests/
    └── test_metrics.py                        # 8 unit & SQL-vs-Python consistency tests
```
