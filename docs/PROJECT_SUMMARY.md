# Finance360 — One-Page Project Summary

## Business Problem
Headline revenue and net profit figures do not show whether earnings convert into cash or whether working capital is tightening. **Finance360** analyzes five audited consolidated financial years (**FY21–FY25**, Ind AS, ₹ crore) of **Hindustan Unilever Limited (HUL)** to answer five management questions:
1. Is financial performance improving?
2. Where are expenses growing faster than revenue?
3. Is reported profit backed by operating cash flow?
4. Is working capital becoming less efficient?
5. Which indicators require management investigation?

## Approach & Architecture
- **Data & Audit Trail:** Verified HUL Consolidated actuals (`data/hul_financials.csv`) separated from clearly labelled illustrative budget assumptions (`data/illustrative_budget.csv`), with full Annual Report URLs and metric definitions in [`SOURCES.md`](../SOURCES.md).
- **Database & Pipeline:** 3-table PostgreSQL schema (`sql/schema.sql`), Python ETL and data-quality validation (`src/pipeline.py`), and 5 analytical SQL queries (`sql/analysis.sql`).
- **Analytics & Monitoring:** Independent Python KPI, variance, and 3-scenario sensitivity engine (`src/metrics.py`), 5-indicator rule-based early-warning script (`src/alerts.py`), 17-section executed Jupyter Notebook (`notebooks/Finance360_Analysis.ipynb`), and 5-sheet live-formula Excel workbook (`reports/Finance360_Financial_Analysis.xlsx`, 104 formulas).
- **BI & Verification:** 5-page Power BI Desktop report (`powerbi/Finance360.pbix`, 66 DAX measures) reconciled to 1 decimal place against SQL and Python via 9 automated `pytest` tests.

## Key Verified Numbers (FY25 Snapshot & 5-Year Context)

| Indicator | FY24 | FY25 | Change / Note |
| :--- | ---: | ---: | :--- |
| **Revenue from Operations** | ₹61,896 Cr | ₹63,121 Cr | +1.98% YoY · **7.64% FY21–FY25 CAGR** |
| **Derived EBITDA (Margin)** | ₹14,663 Cr (23.69%) | ₹14,851 Cr (23.53%) | -16 bps YoY (-119 bps vs. FY21) |
| **Net Profit / PAT (Margin)** | ₹10,282 Cr (16.61%) | ₹10,671 Cr (16.91%) | +3.78% YoY |
| **Operating Cash Flow** | ₹15,469 Cr | ₹11,886 Cr | **-23.16% YoY** (OCF/PAT: 1.50x → 1.11x) |
| **Free Cash Flow (OCF − CapEx)** | ₹14,001 Cr | ₹10,632 Cr | -24.06% YoY |
| **Current Ratio / Quick Ratio** | 1.66x / 1.34x | 1.33x / 1.07x | -0.33x YoY (Current Liabilities +28.4%) |
| **Inventory / Receivable / Payable Days** | 50.7d / 17.9d / 123.0d | 50.4d / 19.7d / 130.1d | DSO up +5.8d since FY22 (13.9d → 19.7d) |
| **Cash Conversion Cycle** | -54.4 days | -60.1 days | Structurally negative; exact DAX = SQL = Python |

## Power BI Report Screenshots
- [Page 1 — Executive Overview](../powerbi/screenshots/01_executive_overview.png)
- [Page 2 — Profitability & Financial Performance](../powerbi/screenshots/02_profitability.png)
- [Page 3 — Budget vs. Actual Variance (Illustrative)](../powerbi/screenshots/03_budget_vs_actual.png)
- [Page 4 — Working Capital & Cash Flow](../powerbi/screenshots/04_working_capital_cash_flow.png)
- [Page 5 — Management Intelligence & Scenarios](../powerbi/screenshots/05_management_intelligence.png)
