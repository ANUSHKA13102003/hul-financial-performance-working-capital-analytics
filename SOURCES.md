# Data Sources & Audit Trail — Finance360 (HUL)

## Entity & Reporting Basis

- **Company:** Hindustan Unilever Limited (HUL) (NSE: `HINDUNILVR` | BSE: `500696`)
- **Accounting Basis:** Consolidated Financial Statements prepared under Indian Accounting Standards (Ind AS)
- **Reporting Currency & Unit:** Indian Rupees in Crores (`₹ crore`)
- **Reporting Period Covered:** Five complete comparable financial years — **FY21 (2020–21)** through **FY25 (2024–25)**, each ended **31st March**.
- **Consistency Rule:** Standalone figures are never mixed with Consolidated figures. All figures are sourced from HUL's audited Consolidated Statement of Profit & Loss, Consolidated Balance Sheet, and Consolidated Statement of Cash Flows.

---

## Scope & Restatement / Comparability Note (FY26 Demerger)

HUL completed the demerger of its Ice Cream business into Kwality Wall's (India) Limited in **FY26 (2025–26)**, presenting FY26 and restated FY25 comparative income-statement figures on a *Continuing Operations* vs. *Discontinued Operations* basis under Ind AS 105.

To avoid comparing inconsistent accounting perimeters across the 5-year historical series (pre-demerger FY21–FY24 vs. post-demerger Continuing-only FY26), this project uses **FY21–FY25 as originally audited on a consistent pre-demerger Consolidated basis**. Any future extension to FY26+ should rebase prior years to Continuing Operations once comparable multi-year restated schedules are available.

---

## Official Primary Sources

| Period | Primary Document | Official Source URL | Reference Sections |
| :--- | :--- | :--- | :--- |
| **FY25 (2024–25)** | HUL Integrated Annual Report 2024–25 | https://www.hul.co.in/investors/annual-reports-and-performance-highlights/annual-reports/ | Consolidated Balance Sheet, Consolidated Statement of Profit & Loss, Consolidated Statement of Cash Flows |
| **FY24 (2023–24)** | HUL Integrated Annual Report 2024–25 (comparative column) & 2023–24 | https://www.hul.co.in/investors/annual-reports-and-performance-highlights/annual-reports/ | Consolidated Financial Statements (FY24 audited comparatives in FY25 IAR) |
| **FY23 (2022–23)** | HUL Integrated Annual Report 2023–24 (comparative column) & 2022–23 | https://www.hul.co.in/investors/annual-reports-and-performance-highlights/annual-reports/ | Consolidated Financial Statements (FY23 audited comparatives in FY24 IAR) |
| **FY22 (2021–22)** | HUL Integrated Annual Report 2022–23 (comparative column) & 2021–22 | https://www.hul.co.in/investors/annual-reports-and-performance-highlights/annual-reports/ | Consolidated Financial Statements (FY22 audited comparatives in FY23 IAR) |
| **FY21 (2020–21)** | HUL Integrated Annual Report 2021–22 (comparative column) & 2020–21 | https://www.hul.co.in/investors/annual-reports-and-performance-highlights/annual-reports/ | Consolidated Financial Statements (FY21 audited comparatives in FY22 IAR) |

Cross-verification of line-item totals was performed against HUL's BSE/NSE statutory filings and Screener.in consolidated schedules (`https://www.screener.in/company/HINDUNILVR/consolidated/`).

---

## Source-to-Metric Mapping

| CSV / Database Column | Reported Financial Statement Line Item | Statement | Unit | Notes / Accounting Treatment |
| :--- | :--- | :--- | :--- | :--- |
| `revenue_from_operations` | Revenue from operations (Sale of products + Other operating revenue) | Consolidated P&L | ₹ crore | Core operating top line; excludes Other Income |
| `other_income` | Other income | Consolidated P&L | ₹ crore | Interest income, dividend income, fair value gains |
| `cost_of_materials_consumed` | Cost of materials consumed | Consolidated P&L | ₹ crore | Raw and packing materials consumed |
| `purchases_of_stock_in_trade` | Purchases of stock-in-trade | Consolidated P&L | ₹ crore | Traded goods purchased for resale |
| `changes_in_inventories` | Changes in inventories of finished goods, WIP & stock-in-trade | Consolidated P&L | ₹ crore | Negative value indicates inventory build-up (reduces COGS) |
| `employee_benefits_expense` | Employee benefits expense | Consolidated P&L | ₹ crore | Salaries, wages, welfare, ESOPs |
| `depreciation_amortisation` | Depreciation and amortisation expense | Consolidated P&L | ₹ crore | Includes Ind AS 116 right-of-use asset depreciation |
| `finance_costs` | Finance costs | Consolidated P&L | ₹ crore | Primarily interest on lease liabilities & unwinding of discounts |
| `total_expenses` | Total expenses | Consolidated P&L | ₹ crore | Reconciles: `Revenue + Other Income - Total Expenses = Profit before exceptional items` |
| `profit_before_tax` | Profit before tax | Consolidated P&L | ₹ crore | After exceptional items and share of equity-accounted investees |
| `profit_after_tax` | Profit for the year (PAT) | Consolidated P&L | ₹ crore | Total consolidated net profit (including non-controlling interest) |
| `cash_and_cash_equivalents` | Cash and cash equivalents | Consolidated BS | ₹ crore | Excludes bank balances other than cash equivalents & current investments |
| `inventories` | Inventories | Consolidated BS | ₹ crore | Raw materials, WIP, finished goods, stock-in-trade |
| `trade_receivables` | Trade receivables | Consolidated BS | ₹ crore | Current trade receivables net of allowance |
| `trade_payables` | Trade payables | Consolidated BS | ₹ crore | Sum of MSME + non-MSME current trade payables |
| `current_assets` | Total current assets | Consolidated BS | ₹ crore | As reported on Consolidated Balance Sheet |
| `current_liabilities` | Total current liabilities | Consolidated BS | ₹ crore | As reported on Consolidated Balance Sheet |
| `total_assets` | Total assets | Consolidated BS | ₹ crore | Non-current assets + Current assets |
| `borrowings` | Traditional debt borrowings (Current + Non-current) | Consolidated BS | ₹ crore | HUL operates virtually debt-free (`0` crore hard debt); lease obligations tracked in `lease_liabilities` |
| `lease_liabilities` | Total lease liabilities (Current + Non-current) | Consolidated BS | ₹ crore | Ind AS 116 lease obligations disclosed separately from borrowings |
| `total_equity` | Total equity (Equity share capital + Other equity + NCI) | Consolidated BS | ₹ crore | Consolidated shareholders' equity |
| `operating_cash_flow` | Net cash flows generated from operating activities [A] | Consolidated CF | ₹ crore | Indirect method (Ind AS 7), after direct taxes paid |
| `investing_cash_flow` | Net cash flows generated from / (used in) investing activities [B] | Consolidated CF | ₹ crore | Includes CapEx and net term deposit / investment movements |
| `financing_cash_flow` | Net cash flows used in financing activities [C] | Consolidated CF | ₹ crore | Primarily equity dividends paid and lease principal/interest |
| `capital_expenditure` | Purchase of property, plant and equipment | Consolidated CF | ₹ crore | Stored as positive outflow magnitude for `FCF = OCF - CapEx` |

---

## Derived Metric Definitions & Approximations

1. **Derived EBITDA (Operating Profit before D&A):**
   $$\text{EBITDA} = \text{Revenue from Operations} - (\text{Total Expenses} - \text{Depreciation \& Amortisation} - \text{Finance Costs})$$
   - Excludes Other Income and Exceptional Items so core operating profitability is measured consistently across all 5 years.
2. **Cost of Goods Sold (COGS):**
   $$\text{COGS} = \text{Cost of Materials Consumed} + \text{Purchases of Stock-in-Trade} + \text{Changes in Inventories}$$
3. **Payable Days Denominator Limitation:**
   - Exact annual *Credit Purchases* are not separately disclosed in HUL's published annual reports. Therefore, **COGS** is used as a documented, industry-standard proxy for credit purchases in `Payable Days = (Average Trade Payables / COGS) * 365`.
4. **Average vs. Closing Balances:**
   - For FY22–FY25, working-capital days use **2-point average balances** (`(Opening + Closing) / 2`) using the prior year's audited closing balance as opening balance.
   - For FY21 (first year in the dataset), no FY20 opening balance is loaded; therefore working-capital days for FY21 are left `NULL` (not fabricated) in average-balance calculations, and noted transparently.
5. **Illustrative Management Budget (`data/illustrative_budget.csv`):**
   - Explicitly labelled **"Illustrative budget assumptions — not actual HUL internal budgets."**
   - Constructed for FY22–FY25 using transparent FP&A planning rules (e.g., modest revenue growth target over prior year actual, target operating expense ratio, and target OCF conversion) strictly to demonstrate Budget-vs-Actual variance analysis and scenario modelling.
