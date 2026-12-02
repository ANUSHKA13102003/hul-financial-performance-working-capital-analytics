# Finance360
### HUL Financial Performance, Cash Flow & Working Capital Analytics

> **"From reported financials to actionable business intelligence."**

---

## 1. Business Problem

Profitability metrics alone can mask cash-flow and working-capital stress. **Finance360** is an end-to-end financial decision-support system built on **Hindustan Unilever Limited (HUL)** audited consolidated financials (**FY21–FY25**, in ₹ crore) to answer five core management questions by connecting the **Income Statement, Balance Sheet, and Cash Flow Statement**:

1. **Is the company's financial performance improving?**
2. **Where are expenses growing faster than revenue?**
3. **Is reported profit supported by operating cash flow?**
4. **Is working capital becoming less efficient?**
5. **Which financial indicators deserve management attention?**

## 2. Tech Stack

- **Database & SQL:** PostgreSQL (`sql/schema.sql`, `sql/analysis.sql` — CTEs, `LAG` window functions, `JOIN`, `CASE WHEN`, `GROUP BY`, `NULLIF`)
- **Analytics & Validation:** Python 3, Pandas, NumPy, `pytest` (`src/pipeline.py`, `src/metrics.py`, `src/alerts.py`, `tests/test_metrics.py`)
- **BI & Reporting:** Power BI 5-page data model & DAX measures (`powerbi/dax_measures.dax`, `powerbi/dashboard.png`)

## 3. Executive Dashboard Preview

![Finance360 Executive Dashboard](powerbi/dashboard.png)

*(Rendered directly from verified FY21–FY25 HUL consolidated outputs. See [Power BI 5-Page Manual Setup](#power-bi-5-page-setup--dax-guide) below for exact Power BI Desktop build steps; no fake `.pbix` file is included.)*

## 4. Three Verified Financial Findings (FY21–FY25 Consolidated Actuals)

1. **FY25 Profit-to-Cash Divergence:** While FY25 Revenue grew **+1.98%** (₹61,896 Cr → ₹63,121 Cr) and Net Profit (PAT) grew **+3.78%** (₹10,282 Cr → ₹10,671 Cr), **Operating Cash Flow dropped -23.16%** (₹15,469 Cr → ₹11,886 Cr), pulling OCF/PAT conversion down from **1.50x** (FY24) to **1.11x** (FY25).
2. **Working Capital & Liquidity Tightening Behind the Headline CCC:** Although HUL retains a structurally negative Cash Conversion Cycle (**-60.0 days** in FY25, supported by 130.1 Payable Days), **Receivable Days (DSO) lengthened every consecutive year** from **13.9 days (FY22) → 19.7 days (FY25)** (+5.8 days; closing trade receivables +27.4% YoY in FY25), closing inventories rose **+9.8% YoY**, and **Current Ratio compressed from 1.66x (FY24) to 1.33x (FY25)**.
3. **Expense Growth Outpacing Revenue:** Total Expenses grew **+2.54%** in FY25 vs. Revenue growth of **+1.98%**, moderating derived EBITDA Margin by **16 bps** (23.69% → 23.53%) and **-119 bps** over the 5-year window (24.72% in FY21 → 23.53% in FY25).

## 5. Key Management Insights & Suggested Investigations

- **Reconcile FY25 OCF Drop:** Investigate indirect cash-flow working-capital absorption (₹822 Cr increase in closing trade receivables and ₹393 Cr increase in closing inventories) alongside direct tax payment timing.
- **Monitor Channel Credit Mix:** Four consecutive years of rising DSO warrant reviewing modern-trade and quick-commerce credit terms vs. traditional general trade.
- **Review Current Liability Composition:** Current liabilities rose +28.4% YoY in FY25 (₹12,879 Cr → ₹16,537 Cr); verify the split between trade payables, dividends, lease liabilities, and short-term provisions to confirm liquidity comfort.

---

## Architecture

```mermaid
flowchart LR
    A["HUL Annual Reports<br/>(FY21–FY25 Consolidated, ₹ Cr)"] --> B["Raw Datasets<br/>data/hul_financials.csv<br/>data/illustrative_budget.csv"]
    B --> C["Python ETL & DQ<br/>src/pipeline.py"]
    C --> D["PostgreSQL Schema<br/>sql/schema.sql<br/>(3 Core Tables)"]
    D --> E["Analytical SQL<br/>sql/analysis.sql<br/>(5 KPI Queries)"]
    C --> F["Python Metrics & Alerts<br/>src/metrics.py<br/>src/alerts.py"]
    E <-->|"Validated by pytest"| F
    D --> G["Power BI 5-Page Model<br/>powerbi/dax_measures.dax"]
```

---

## Data Period, Source Attribution & Methodology

- **Company & Basis:** Hindustan Unilever Limited (HUL), **Consolidated Ind AS** financial statements, unit **₹ crore**.
- **Period:** **FY21 (2020–21) to FY25 (2024–25)** — five complete audited financial years (historical comparison, not forecasting).
- **FY26 Comparability Note:** In FY26, HUL demerged its Ice Cream business into Kwality Wall's (India) Limited (Ind AS 105 Discontinued Operations). To avoid mixing Continuing-only and pre-demerger Consolidated perimeters, this repository standardizes on the 5-year pre-demerger comparable series (FY21–FY25). Full URLs, statement mappings, and limitations are documented in [SOURCES.md](SOURCES.md).
- **Illustrative Budget Disclaimer:** `data/illustrative_budget.csv` contains **illustrative budget assumptions — not actual HUL internal budgets**, created strictly to demonstrate FP&A budget-vs-actual variance and Base / Optimistic / Conservative scenario analysis.

---

## Core Financial Formulas & Documented Approximations

| Metric | Formula | Notes / Accounting Treatment |
| :--- | :--- | :--- |
| **Revenue Growth %** | `(Current Rev − Previous Rev) / Previous Rev × 100` | `NULL` / `NaN` for FY21 (base year) |
| **Derived EBITDA** | `Revenue − (Total Expenses − D&A − Finance Costs)` | Consistently excludes Other Income & Exceptional Items |
| **EBITDA Margin %** | `Derived EBITDA / Revenue × 100` | Core operating profitability |
| **Net Profit Margin %** | `Profit After Tax / Revenue × 100` | Bottom-line conversion |
| **Free Cash Flow (FCF)** | `Operating Cash Flow − Capital Expenditure` | CapEx = Purchase of PPE (positive outflow magnitude) |
| **Working Capital** | `Current Assets − Current Liabilities` | Measured at 31st March closing balance |
| **Current / Quick Ratio** | `CA / CL` and `(CA − Inventories) / CL` | Zero-denominator protected (`NULLIF` / `safe_divide`) |
| **Inventory Days (DIO)** | `Average Inventory / COGS × 365` | 2-point average balance `(Open + Close) / 2`; `NaN` in FY21 |
| **Receivable Days (DSO)** | `Average Trade Receivables / Revenue × 365` | 2-point average balance; `NaN` in FY21 |
| **Payable Days (DPO)** | `Average Trade Payables / COGS × 365` | **Limitation:** COGS proxies Credit Purchases (not separately disclosed) |
| **Cash Conversion Cycle** | `Inventory Days + Receivable Days − Payable Days` | Negative CCC reflects supplier-financed FMCG model |
| **Budget Variance** | `Actual − Budget` and `(Actual − Budget) / Budget × 100` | Revenue/EBITDA/OCF: `≥ 0` Favourable; OpEx: `≤ 0` Favourable |

---

## Power BI 5-Page Setup & DAX Guide

Because Power BI Desktop is not installed in the build environment, a genuine `.pbix` binary is intentionally omitted (never fabricated). All DAX measures are ready in [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax).

### Data Model (3 Tables)
1. Connect Power BI Desktop to PostgreSQL (`reporting_periods`, `financial_actuals`, `illustrative_budgets`) or import `data/hul_financials.csv` and `data/illustrative_budget.csv`.
2. Create relationships on `fiscal_year`:
   - `reporting_periods[fiscal_year]` (1) → `financial_actuals[fiscal_year]` (1)
   - `reporting_periods[fiscal_year]` (1) → `illustrative_budgets[fiscal_year]` (0..1)
3. Sort `reporting_periods[fiscal_year]` by `reporting_periods[period_end_date]`.
4. Paste the measures from [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) into a dedicated `_Measures` table.

### 5 Focused Report Pages
- **Page 1 — Executive Overview:** KPI cards (`Total Revenue`, `Revenue Growth %`, `Net Profit Margin %`, `Operating Cash Flow`, `Free Cash Flow`) + Clustered Column/Line trend (`FY21–FY25`).
- **Page 2 — Profitability:** Revenue vs. Total Expenses trend, Derived EBITDA bar chart, EBITDA Margin % vs. Net Profit Margin % line comparison, and `Cost Leverage Signal` table.
- **Page 3 — Budget vs. Actual:** Clearly titled *"Illustrative Budget Assumptions — Not Actual HUL Internal Budgets"*; clustered Actual vs. Budget bars for Revenue, OpEx, EBITDA, and OCF + conditional-formatted `Favourable`/`Unfavourable` variance table.
- **Page 4 — Working Capital & Cash Flow:** Multi-year `DIO`, `DSO`, `DPO`, and `Cash Conversion Cycle` trend, `Current Ratio` vs. `Quick Ratio` line chart, and `OCF to PAT Ratio` visual.
- **Page 5 — Management Intelligence:** Alert summary table (`Cash Flow Divergence Flag`, `Cost Leverage Signal`, largest unfavourable variances, and recommended management investigations).

---

## How to Run Locally

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run data cleaning & accounting reconciliation checks
python src/pipeline.py

# 3. (Optional) Load verified tables into PostgreSQL (never hardcode credentials)
$env:DATABASE_URL = "postgresql://postgres:<password>@localhost:5432/finance360"
python src/pipeline.py --load-db

# 4. Run financial analysis, budget variance & hypothetical scenario models
python -m src.metrics

# 5. Run the 5-indicator rule-based Early Warning System
python -m src.alerts

# 6. Run automated unit & SQL-vs-Python consistency tests
pytest -v
```

---

## Repository Structure

```text
finance360/
├── README.md                  # Recruiter overview, formulas, architecture & Power BI guide
├── SOURCES.md                 # Official HUL URLs, source-to-metric mapping & limitations
├── requirements.txt           # Minimal Python dependencies
├── .gitignore                 # Excludes cache, credentials, PDFs, dumps & venvs
├── data/
│   ├── hul_financials.csv     # Verified HUL Consolidated Actuals (FY21–FY25, ₹ Cr)
│   └── illustrative_budget.csv# Hypothetical FP&A budget (clearly labelled)
├── sql/
│   ├── schema.sql             # 3-table PostgreSQL schema with integrity constraints
│   └── analysis.sql           # 5 commented analytical queries (CTEs, LAG, JOIN, CASE)
├── src/
│   ├── pipeline.py            # Cleaning, validation, reconciliation & PostgreSQL loader
│   ├── metrics.py             # Independent KPI, variance & 3-scenario sensitivity engine
│   └── alerts.py              # 5-indicator rule-based Financial Early Warning System
├── powerbi/
│   ├── dax_measures.dax       # Complete DAX measure definitions for all 5 pages
│   └── dashboard.png          # Executive dashboard visual generated from verified outputs
└── tests/
    └── test_metrics.py        # 8 unit & SQL-vs-Python consistency tests
```
