# Finance360 — HUL Financial Performance, Cash Flow & Working Capital Analytics

> *From reported financials to actionable business intelligence.*

**Live Interactive Web Dashboard:** https://anushka13102003.github.io/hul-financial-performance-working-capital-analytics/  
**Power BI Report:** [`powerbi/Finance360.pbix`](powerbi/Finance360.pbix) · **Notebook:** [`notebooks/Finance360_Analysis.ipynb`](notebooks/Finance360_Analysis.ipynb) · **Excel Workbook:** [`reports/Finance360_Financial_Analysis.xlsx`](reports/Finance360_Financial_Analysis.xlsx)

![Finance360 Executive Overview](powerbi/dashboard.png)

## Summary

Profitability on an income statement can mask cash-flow and working-capital strain. **Finance360** is an end-to-end financial analytics project built on five audited consolidated financial years (**FY21–FY25**, Ind AS, ₹ crore) of **Hindustan Unilever Limited (HUL)** from official HUL Integrated Annual Reports. It connects the Income Statement, Balance Sheet, and Cash Flow Statement across a **PostgreSQL** schema, a **Python** validation and KPI engine, an executed **Jupyter Notebook**, a 5-sheet live-formula **Excel** workbook, and a 5-page interactive **Power BI** report (`Finance360.pbix`) with 66 DAX measures and a 5-indicator rule-based monitoring engine.

**Tech Stack:** Power BI (`PBIX` / `PBIP`, 66 DAX measures, portable `ProjectRoot` Power Query parameter) | PostgreSQL & SQL (CTEs, `LAG`, `JOIN`, `CASE WHEN`, `NULLIF`) | Python (`pandas`, `numpy`, `matplotlib`, `openpyxl`, `pytest`) | Jupyter Notebook | Excel | Interactive Web Dashboard (HTML, CSS, Vanilla JS, Chart.js on GitHub Pages)

---

## Headline Findings (FY21–FY25 Verified Consolidated Actuals)

1. **Top-Line Scale & Slowing Growth:** Consolidated revenue reached **₹63,121 Cr** in FY25 (**+1.98% YoY** vs. ₹61,896 Cr in FY24), following faster expansion in FY22 (+11.52%) and FY23 (+15.51%). Five-year **FY21–FY25 Revenue CAGR is 7.64%**.
2. **FY25 Profit-to-Cash Divergence:** While FY25 Revenue (+1.98%) and Net Profit / PAT (**₹10,671 Cr**, +3.78%) grew, **Operating Cash Flow fell -23.16%** (₹15,469 Cr → **₹11,886 Cr**) and Free Cash Flow fell **-24.06%** (₹14,001 Cr → **₹10,632 Cr**), reducing OCF/PAT conversion from **1.50x to 1.11x**.
3. **Gradual Margin Moderation:** Total expenses (+2.54% in FY25) outpaced revenue growth (+1.98%), bringing **Derived EBITDA Margin** (Revenue minus operating expenses excluding D&A and finance costs) to **23.53%** (₹14,851 Cr; -119 bps vs. 24.72% in FY21) and **PAT Margin** to **16.91%**.
4. **Liquidity Tightening in FY25:** Current liabilities expanded **+28.4%** (₹12,879 Cr → ₹16,537 Cr) faster than current assets (+3.4% to ₹22,051 Cr), compressing the **Current Ratio from 1.66x (FY24) to 1.33x (FY25)** (Quick Ratio: 1.07x).
5. **Negative Cash Conversion Cycle (-60.1 Days) vs. Rising Receivables:** HUL's negative CCC (**-60.1 days** in FY25) reflects strong FMCG supplier terms (**130.1 Payable Days**) financing inventory (**50.4 days**) and receivables (**19.7 days**). However, **Receivable Days (DSO) lengthened every year from 13.9 days (FY22) to 19.7 days (FY25)** (+5.8 days; closing trade receivables +27.4% YoY in FY25), and closing inventories rose +9.8% YoY.
6. **Illustrative Budget Variance (Hypothetical Benchmark):** Against clearly labelled illustrative FP&A budget assumptions (not actual HUL internal budgets), FY25 operating expenses were **-₹930 Cr Favourable**, while Revenue (-₹1,879 Cr), Derived EBITDA (-₹949 Cr), and OCF (-₹1,614 Cr) were **Unfavourable**.

---

## Power BI Report — All 5 Pages

Packaged report: [`powerbi/Finance360.pbix`](powerbi/Finance360.pbix) | PDF export: [`powerbi/Finance360.pdf`](powerbi/Finance360.pdf) | Source project: [`powerbi/pbip/Finance360.pbip`](powerbi/pbip/Finance360.pbip)

<details>
<summary><strong>Click to view all 5 Power BI report pages</strong></summary>

### 1. Executive Overview
![Executive Overview](powerbi/screenshots/01_executive_overview.png)

### 2. Profitability & Financial Performance
![Profitability](powerbi/screenshots/02_profitability.png)

### 3. Budget vs. Actual Variance (Illustrative Assumptions)
![Budget vs Actual](powerbi/screenshots/03_budget_vs_actual.png)

### 4. Working Capital & Cash Flow
![Working Capital & Cash Flow](powerbi/screenshots/04_working_capital_cash_flow.png)

### 5. Management Intelligence & Scenarios
![Management Intelligence](powerbi/screenshots/05_management_intelligence.png)

</details>

---

## Data Quality & 3-Way Reconciliation (DAX = SQL = Python)

Every KPI is computed independently in **PostgreSQL SQL** ([`sql/analysis.sql`](sql/analysis.sql)), **Python** ([`src/metrics.py`](src/metrics.py)), and **Power BI DAX** ([`powerbi/dax_measures.dax`](powerbi/dax_measures.dax)), and cross-verified by **14 automated `pytest` tests** ([`tests/test_metrics.py`](tests/test_metrics.py)) plus live ADOMD queries against Power BI Desktop:

| Fiscal Year | Revenue (₹ Cr) | Rev Growth % (DAX / SQL / Py) | Derived EBITDA (₹ Cr) | PAT (₹ Cr) | OCF (₹ Cr) | Current Ratio | CCC Days (DAX / SQL / Py) |
| :---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |
| **FY21** | 47,028 | BLANK / NULL / NaN | 11,626 | 7,999 | 9,163 | 1.40x | BLANK / NULL / NaN |
| **FY22** | 52,446 | 11.52% / 11.52% / 11.52% | 12,857 | 8,892 | 9,048 | 1.42x | -60.2 / -60.2 / -60.2 |
| **FY23** | 60,580 | 15.51% / 15.51% / 15.51% | 14,148 | 10,143 | 9,991 | 1.41x | -44.4 / -44.4 / -44.4 |
| **FY24** | 61,896 | 2.17% / 2.17% / 2.17% | 14,663 | 10,282 | 15,469 | 1.66x | -54.4 / -54.4 / -54.4 |
| **FY25** | 63,121 | 1.98% / 1.98% / 1.98% | 14,851 | 10,671 | 11,886 | 1.33x | -60.1 / -60.1 / -60.1 |

- **Data quality checks (`src/pipeline.py`):** Verifies unique fiscal periods, consistent `INR Crore` and `Consolidated Ind AS` basis, zero silent `NaN → 0` replacement, mandatory illustrative budget disclaimer labels, and balance-sheet/P&L sanity checks.
- **Full source audit trail:** Official HUL Annual Report URLs and line-item definitions are documented in [`SOURCES.md`](SOURCES.md).

---

## Lessons & Bug Fixed: 360.56% → 1.98% DAX Filter Context

During Power BI validation, the unfiltered Executive Overview card initially displayed **Revenue Growth % = `360.56%`** instead of **`1.98%`**.

- **Root cause:** With no year selected in the slicer, `[Total Revenue (₹ Cr)]` summed all 5 years (`₹285,071 Cr`), while `[Previous Year Revenue (₹ Cr)]` resolved `MAX(period_end_date)` (FY25) and stepped back one year to **FY24 only** (`₹61,896 Cr`), producing `(285,071 − 61,896) / 61,896 = 360.56%`. A full 66-measure audit also caught multi-year stock summation on Page 4 balance-sheet cards and unbudgeted FY21 actuals leaking into unfiltered Page 3 budget variance cards.
- **Fix:** Anchored YoY growth numerators, Executive Snapshot KPI cards, balance-sheet stock measures, and variance cards to `MAX(reporting_periods[period_end_date])` (defaulting cleanly to the FY25 snapshot when unfiltered, while still responding dynamically when any single year is selected), added `FY21–FY25 Revenue CAGR %` (`7.64%`) as a separate metric, and added a regression test in `tests/test_metrics.py`.
- **Rounding alignment:** Aligned `CCC` in SQL and Python to compute from unrounded `DIO + DSO − DPO` before rounding to 1 decimal, eliminating a 0.1-day discrepancy against Power BI DAX.

---

## How to Run

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run data cleaning, reconciliation checks & export dashboard JSON
python -m src.pipeline --export-dashboard

# 3. Run Python KPI engine, budget variance & 3-scenario sensitivity
python -m src.metrics

# 4. Run 6-indicator explainable Early Warning System
python -m src.alerts

# 5. Run automated unit, JSON, PBIP portability & SQL-vs-Python tests (14/14)
pytest -v

# 6. (Optional) Load verified tables into PostgreSQL via DATABASE_URL
$env:DATABASE_URL = "postgresql://postgres:<password>@localhost:5432/finance360"
python src/pipeline.py --load-db
```

- **Open Power BI:** Double-click [`powerbi/Finance360.pbix`](powerbi/Finance360.pbix) in Power BI Desktop (data embedded, ready to interact). To refresh from the portable source project, open [`powerbi/pbip/Finance360.pbip`](powerbi/pbip/Finance360.pbip), go to **Transform Data → Edit Parameters**, set `ProjectRoot` to your local clone folder, and click **Refresh**.
- **Interactive Web Dashboard:** Open the live GitHub Pages dashboard at https://anushka13102003.github.io/hul-financial-performance-working-capital-analytics/ (powered by pipeline-generated [`dashboard/data/finance360_data.json`](dashboard/data/finance360_data.json) — distinct from Power BI Desktop).
- **Open Notebook & Excel:** [`notebooks/Finance360_Analysis.ipynb`](notebooks/Finance360_Analysis.ipynb) (executed end-to-end with 4 charts) and [`reports/Finance360_Financial_Analysis.xlsx`](reports/Finance360_Financial_Analysis.xlsx) (5 sheets, 104 live formulas).

---

## Known Limitations & Disclaimers

- **Historical comparison only:** Five annual data points support historical trend analysis and sensitivity modelling, not econometric forecasting.
- **FY26 comparability boundary:** FY26 is excluded because HUL demerged its Ice Cream business into Kwality Wall's (India) Limited (Ind AS 105 Discontinued Operations); FY21–FY25 maintains a strictly comparable pre-demerger Consolidated perimeter.
- **Payable Days proxy:** Annual reports do not separately disclose credit purchases, so **COGS** is used as a documented proxy in `Payable Days = Average Trade Payables / COGS × 365`.
- **FY21 average balances:** Left `BLANK` / `NULL` / `NaN` (never fabricated) because FY20 opening balances are outside the 5-year dataset.
- **Illustrative budgets & scenarios:** `data/illustrative_budget.csv` and the 3-scenario model are clearly labelled hypothetical FP&A assumptions, not actual HUL internal budgets or forecasts. Early warning signals are monitoring prompts for investigation, not insolvency or fraud predictions.

---

## Repository Structure

```text
hul-financial-performance-working-capital-analytics/
├── README.md                                  # Project overview, findings, reconciliation & usage
├── SOURCES.md                                 # Official HUL Annual Report URLs & metric mapping
├── requirements.txt                           # Python dependencies
├── .gitignore                                 # Excludes caches, venvs, secrets & raw PDFs
├── data/
│   ├── hul_financials.csv                     # Verified HUL Consolidated Actuals (FY21–FY25, ₹ Cr)
│   └── illustrative_budget.csv                # Hypothetical FP&A budget (clearly labelled)
├── docs/
│   ├── PROJECT_SUMMARY.md                     # One-page project summary
│   ├── RESUME_BULLETS.md                      # ATS-ready resume bullets
│   ├── LINKEDIN_PROJECT.md                    # LinkedIn project description & Featured caption
│   └── INTERVIEW_WALKTHROUGH.md               # 60-sec walkthrough & 8 grounded interview Q&As
├── notebooks/
│   └── Finance360_Analysis.ipynb              # Executed 17-section notebook with 4 charts
├── reports/
│   └── Finance360_Financial_Analysis.xlsx     # 5-sheet live-formula Excel workbook (104 formulas)
├── sql/
│   ├── schema.sql                             # 3-table PostgreSQL schema with CHECK constraints
│   └── analysis.sql                           # 5 analytical SQL queries (CTEs, LAG, JOIN, CASE)
├── src/
│   ├── pipeline.py                            # Data cleaning, DQ checks & PostgreSQL loader
│   ├── metrics.py                             # Independent KPI, variance & scenario engine
│   └── alerts.py                              # 5-indicator rule-based Early Warning System
├── powerbi/
│   ├── Finance360.pbix                        # Packaged 5-page Power BI Desktop report (135 KB)
│   ├── Finance360.pdf                         # 5-page Power BI Desktop PDF export
│   ├── dashboard.png                          # Executive Overview screenshot
│   ├── dax_measures.dax                       # 66 synced DAX measures
│   ├── pbip/Finance360.pbip                   # Source Power BI Project (model + report)
│   └── screenshots/                           # 200-DPI PNG captures of all 5 report pages
└── tests/
    └── test_metrics.py                        # 9 unit & SQL-vs-Python reconciliation tests
```
