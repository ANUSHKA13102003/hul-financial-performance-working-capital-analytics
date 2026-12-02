# LinkedIn Project & Featured Post Copy — Finance360

## LinkedIn Project Description (138 words)

Built **Finance360**, an end-to-end financial analytics project analyzing five audited consolidated financial years (FY21–FY25, ₹ crore) of Hindustan Unilever Limited (HUL) using PostgreSQL, Python (pandas, numpy, pytest), Excel, Jupyter, and Power BI. Instead of looking at revenue and profit in isolation, the project connects the Income Statement, Balance Sheet, and Cash Flow Statement to evaluate cash conversion and working-capital efficiency. Analysis uncovered a FY25 profit-to-cash divergence: revenue grew +1.98% (₹63,121 Cr; 7.64% 5-year CAGR) and PAT rose +3.78% (₹10,671 Cr), while Operating Cash Flow fell -23.16% (₹11,886 Cr), Receivable Days lengthened for the fourth consecutive year (13.9d to 19.7d), and the Current Ratio tightened from 1.66x to 1.33x. Delivered a 5-page Power BI report with 66 DAX measures reconciled to 1 decimal place against SQL and Python via 9 automated tests.

---

## Short "Featured" Post Caption

Just published **Finance360** — an end-to-end financial analytics portfolio project built on 5 years of audited Hindustan Unilever Limited (HUL) consolidated financials (FY21–FY25) using **Power BI, PostgreSQL, Python, Jupyter, and Excel**.

What stood out in the numbers:
- FY25 Revenue reached ₹63,121 Cr (+1.98% YoY, 7.64% 5-year CAGR) and PAT hit ₹10,671 Cr (+3.78%), yet Operating Cash Flow dropped -23.16% to ₹11,886 Cr.
- Even with a negative Cash Conversion Cycle (-60.1 days), Receivable Days increased every year from 13.9d (FY22) to 19.7d (FY25) and Current Ratio compressed from 1.66x to 1.33x.
- Caught and fixed a real DAX filter-context bug where unfiltered Revenue Growth showed 360.56% instead of 1.98%, then reconciled all KPIs across Power BI DAX, SQL, and Python with 9 automated `pytest` tests.

Explore the full repo, `.pbix` report, SQL queries, notebook, and Excel workbook here:
https://github.com/ANUSHKA13102003/hul-financial-performance-working-capital-analytics
