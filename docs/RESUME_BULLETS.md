# Resume Bullets — Finance360

**Project Title:** Finance360 — HUL Financial Performance, Cash Flow & Working Capital Analytics  
**Subtitle:** End-to-end 5-year consolidated financial analysis, SQL/Python validation, and 5-page Power BI dashboard on Hindustan Unilever Limited (FY21–FY25).

- Built an end-to-end financial analytics pipeline on 5 years of audited Hindustan Unilever Limited (HUL) consolidated financials (FY21–FY25, ₹ crore) using **PostgreSQL, Python (pandas, numpy), Excel, and Power BI**, connecting profitability, operating cash flow, and working capital efficiency.
- Designed a 3-table **PostgreSQL** schema and 5 analytical SQL queries (CTEs, `LAG` window functions, `JOIN`, `CASE WHEN`, `NULLIF`) and cross-validated every KPI against an independent **Python** engine via 9 automated `pytest` tests, achieving exact 1-decimal reconciliation across DAX, SQL, and Python.
- Identified a verified **FY25 profit-to-cash divergence** where revenue grew +1.98% (₹63,121 Cr; 7.64% 5-year CAGR) and PAT grew +3.78% (₹10,671 Cr) while Operating Cash Flow dropped -23.16% (₹15,469 Cr to ₹11,886 Cr), alongside 4 consecutive years of rising Receivable Days (13.9d to 19.7d) and Current Ratio compression (1.66x to 1.33x).
- Developed a 5-page interactive **Power BI** report (`Finance360.pbix`) with **66 DAX measures** covering Executive Overview, Profitability, Illustrative Budget vs. Actual variance, Working Capital & Cash Flow, and Management Intelligence; diagnosed and fixed a multi-year DAX filter-context bug that inflated unfiltered Revenue Growth from 1.98% to 360.56%.
- Engineered a 5-indicator rule-based **Python** early-warning script (`src/alerts.py`), a 17-section executed **Jupyter Notebook**, and a 5-sheet live-formula **Excel** workbook (104 formulas) with documented accounting limitations and clearly separated illustrative budget assumptions.
