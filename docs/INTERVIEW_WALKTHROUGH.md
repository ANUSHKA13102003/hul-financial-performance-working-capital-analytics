# Interview Walkthrough & Q&A — Finance360

## 60-Second Spoken Walkthrough

> "I built Finance360 to analyze five audited consolidated years of Hindustan Unilever — FY21 through FY25 in ₹ crore — using PostgreSQL, Python, Excel, and Power BI. My goal was to connect the Income Statement, Balance Sheet, and Cash Flow Statement instead of stopping at revenue and profit charts.
>
> One key finding stood out in FY25: revenue grew 1.98% to ₹63,121 Cr and net profit grew 3.78% to ₹10,671 Cr, yet Operating Cash Flow dropped 23.16% to ₹11,886 Cr. Looking at working capital helped explain the pressure: receivable days rose for the fourth straight year from 13.9 to 19.7 days, closing inventories rose 9.8%, and the Current Ratio tightened from 1.66x to 1.33x — even though HUL's headline Cash Conversion Cycle stayed negative at -60.1 days.
>
> Technically, I built a 3-table PostgreSQL schema, 5 analytical SQL queries, an independent Python KPI and early-warning engine, a 5-sheet Excel workbook with 104 formulas, and a 5-page Power BI report with 66 DAX measures. All three layers — DAX, SQL, and Python — reconcile to 1 decimal place and are verified by 9 automated `pytest` tests."

---

## 8 Likely Interview Questions & Grounded Answers

### 1. Walk me through the DAX filter-context bug you found and fixed.
When no fiscal year was selected in the Power BI slicer, my initial `Revenue Growth %` measure summed all 5 years of revenue (`₹285,071 Cr`) in the numerator while `[Previous Year Revenue]` stepped back one year from `MAX(period_end_date)` to FY24 alone (`₹61,896 Cr`). That produced `(285,071 − 61,896) / 61,896 = 360.56%`. I fixed it by anchoring the numerator to `MAX(reporting_periods[period_end_date])` as well, and audited all 66 measures so Executive Snapshot cards, balance-sheet stocks, and budget variances never pool multiple years when unfiltered. That brought FY25 YoY growth to the verified **1.98%**, while adding **FY21–FY25 Revenue CAGR (7.64%)** as a separate metric.

### 2. Why is HUL's Cash Conversion Cycle negative (-60.1 days), and does that mean working capital has no risk?
A negative CCC means HUL collects cash from customers (~19.7 days) and turns inventory (~50.4 days) much faster than it pays suppliers (~130.1 days), so suppliers effectively finance HUL's working capital. However, a negative headline CCC can hide underlying friction: Receivable Days climbed every year from 13.9d (FY22) to 19.7d (FY25), closing receivables jumped 27.4% in FY25, and the Current Ratio fell from 1.66x to 1.33x. Looking at component trends is essential.

### 3. How did you reconcile Power BI DAX, SQL, and Python?
I wrote an automated `pytest` test (`test_sql_vs_python_consistency`) that executes all 5 queries in `sql/analysis.sql` against an in-memory SQL engine and compares every column against `src/metrics.py`. I then queried the live Power BI Desktop Tabular engine directly via `Microsoft.PowerBI.AdomdClient.dll`. That caught a 0.1-day CCC rounding difference (DAX added unrounded DIO + DSO − DPO before rounding, while SQL/Python rounded intermediates first). Aligning SQL and Python to round at presentation gave an exact 1-decimal match across all 5 years (`FY22: -60.2`, `FY23: -44.4`, `FY24: -54.4`, `FY25: -60.1`).

### 4. Why did you stop at FY25 instead of including FY26?
In FY26, HUL demerged its Ice Cream business into Kwality Wall's (India) Limited under Ind AS 105 (Discontinued Operations). Including FY26 Continuing-only figures alongside pre-demerger FY21–FY24 Consolidated statements would mix incompatible accounting perimeters. Keeping FY21–FY25 ensures strict 5-year comparability, and this boundary is documented in `SOURCES.md`.

### 5. Why is FY21 blank for Inventory Days, Receivable Days, Payable Days, and CCC?
Working-capital days use 2-point average balances `(Opening + Closing) / 2` so the balance-sheet stock aligns with the 12-month P&L flow. Because FY20 closing balances are outside the 5-year dataset, leaving FY21 as `BLANK` / `NULL` / `NaN` is honest accounting practice — never fabricating opening balances or replacing missing values with zero.

### 6. What proxy did you use for Payable Days, and why?
Payable Days ideally divides Average Trade Payables by Credit Purchases. Since HUL's annual reports do not separately disclose credit purchases, I used **COGS** (`Cost of Materials Consumed + Purchases of Stock-in-Trade + Changes in Inventories`) as an industry-standard proxy and documented the limitation in `SOURCES.md`, `README.md`, and the Power BI report.

### 7. How did you handle Budget vs. Actual without having HUL's internal budgets?
I created a separate dataset (`data/illustrative_budget.csv`) explicitly labelled *"Illustrative budget assumptions — not actual HUL internal budgets"*, enforced by a PostgreSQL `CHECK` constraint in `sql/schema.sql`. I also verified directional variance logic: Actual below budget is **Favourable** for Operating Expenses (FY25: `-₹930 Cr`), while Actual below budget is **Unfavourable** for Revenue (`-₹1,879 Cr`), EBITDA (`-₹949 Cr`), and OCF (`-₹1,614 Cr`).

### 8. What would you do next if you extended this project?
First, once HUL publishes multi-year restated Continuing Operations schedules post-Ice Cream demerger, I would add a restated Continuing-only view for FY26+. Second, I would add quarterly revenue and margin seasonality from HUL's quarterly SEBI filings while keeping annual working-capital ratios strictly on audited balance sheets. Third, I would add segment-level margin breakdowns (Home Care, Beauty & Wellbeing, Personal Care, Foods) from annual report segment notes.
