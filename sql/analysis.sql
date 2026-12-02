-- =============================================================================
-- Finance360: HUL Financial Performance, Cash Flow & Working Capital Analytics
-- File: sql/analysis.sql
-- Purpose: Readable, interview-explainable PostgreSQL analytical queries
--          covering Profitability, Cash Flow, Liquidity, Working Capital,
--          Budget-vs-Actual Variance, and Multi-Year Summary Aggregates.
-- SQL Concepts Used: CTEs, Window Functions (LAG), JOIN, CASE WHEN, GROUP BY,
--                    NULLIF (zero-denominator protection), Aggregate Functions.
-- =============================================================================


-- -----------------------------------------------------------------------------
-- QUERY 1: Financial Performance & Profitability Trends (FY21–FY25)
-- Answers: Is financial performance improving? Where are expenses growing
--          faster than revenue?
-- -----------------------------------------------------------------------------
WITH base_pnl AS (
    SELECT
        p.fiscal_year,
        p.period_end_date,
        f.revenue_from_operations,
        f.total_expenses,
        f.depreciation_amortisation,
        f.finance_costs,
        -- Operating expenses excluding D&A and Finance Costs
        (f.total_expenses - f.depreciation_amortisation - f.finance_costs) AS operating_expenses,
        -- Consistently derived EBITDA (excludes Other Income & Exceptional Items)
        (f.revenue_from_operations - (f.total_expenses - f.depreciation_amortisation - f.finance_costs)) AS ebitda,
        f.profit_before_tax,
        f.profit_after_tax,
        LAG(f.revenue_from_operations) OVER (ORDER BY p.period_end_date) AS prev_revenue,
        LAG(f.total_expenses)          OVER (ORDER BY p.period_end_date) AS prev_total_expenses,
        LAG(f.profit_after_tax)        OVER (ORDER BY p.period_end_date) AS prev_pat
    FROM financial_actuals f
    JOIN reporting_periods p ON f.fiscal_year = p.fiscal_year
)
SELECT
    fiscal_year,
    revenue_from_operations,
    total_expenses,
    operating_expenses,
    ebitda,
    profit_after_tax,
    ROUND(
        (revenue_from_operations - prev_revenue) / NULLIF(prev_revenue, 0) * 100, 2
    ) AS revenue_growth_pct,
    ROUND(
        (total_expenses - prev_total_expenses) / NULLIF(prev_total_expenses, 0) * 100, 2
    ) AS expense_growth_pct,
    ROUND(
        ((revenue_from_operations - prev_revenue) / NULLIF(prev_revenue, 0) * 100)
        - ((total_expenses - prev_total_expenses) / NULLIF(prev_total_expenses, 0) * 100),
        2
    ) AS rev_vs_exp_growth_spread_pct,
    ROUND(
        (profit_after_tax - prev_pat) / NULLIF(prev_pat, 0) * 100, 2
    ) AS pat_growth_pct,
    ROUND(ebitda / NULLIF(revenue_from_operations, 0) * 100, 2) AS ebitda_margin_pct,
    ROUND(profit_after_tax / NULLIF(revenue_from_operations, 0) * 100, 2) AS net_profit_margin_pct,
    CASE
        WHEN prev_revenue IS NULL THEN 'Base Year'
        WHEN ((total_expenses - prev_total_expenses) / NULLIF(prev_total_expenses, 0))
           > ((revenue_from_operations - prev_revenue) / NULLIF(prev_revenue, 0))
        THEN 'Expenses Outpaced Revenue'
        ELSE 'Positive Operating Leverage'
    END AS cost_leverage_signal
FROM base_pnl
ORDER BY period_end_date;


-- -----------------------------------------------------------------------------
-- QUERY 2: Cash Flow Quality & Profit-to-Cash Conversion (FY21–FY25)
-- Answers: Is reported profit supported by operating cash flow?
-- -----------------------------------------------------------------------------
WITH cash_base AS (
    SELECT
        p.fiscal_year,
        p.period_end_date,
        f.revenue_from_operations,
        f.profit_after_tax,
        f.operating_cash_flow,
        f.capital_expenditure,
        (f.operating_cash_flow - f.capital_expenditure) AS free_cash_flow,
        (f.revenue_from_operations - (f.total_expenses - f.depreciation_amortisation - f.finance_costs)) AS ebitda,
        LAG(f.revenue_from_operations) OVER (ORDER BY p.period_end_date) AS prev_revenue,
        LAG(f.operating_cash_flow)     OVER (ORDER BY p.period_end_date) AS prev_ocf
    FROM financial_actuals f
    JOIN reporting_periods p ON f.fiscal_year = p.fiscal_year
)
SELECT
    fiscal_year,
    operating_cash_flow,
    capital_expenditure,
    free_cash_flow,
    ROUND(free_cash_flow / NULLIF(revenue_from_operations, 0) * 100, 2) AS fcf_margin_pct,
    profit_after_tax,
    ROUND(operating_cash_flow / NULLIF(profit_after_tax, 0), 2) AS ocf_to_pat_ratio,
    ROUND(operating_cash_flow / NULLIF(ebitda, 0), 2) AS ocf_to_ebitda_ratio,
    ROUND(free_cash_flow / NULLIF(profit_after_tax, 0), 2) AS fcf_to_pat_ratio,
    ROUND(
        (operating_cash_flow - prev_ocf) / NULLIF(prev_ocf, 0) * 100, 2
    ) AS ocf_growth_pct,
    CASE
        WHEN prev_revenue IS NULL THEN 'Base Year'
        WHEN revenue_from_operations > prev_revenue AND operating_cash_flow < prev_ocf
        THEN 'WARNING: Revenue Up, OCF Down'
        ELSE 'Aligned'
    END AS cash_divergence_flag
FROM cash_base
ORDER BY period_end_date;


-- -----------------------------------------------------------------------------
-- QUERY 3: Liquidity & Working Capital Efficiency (FY21–FY25)
-- Answers: Is working capital becoming less efficient?
-- Note: Uses 2-point average balances (Opening + Closing) / 2 for FY22–FY25.
--       FY21 returns NULL for average-balance days because FY20 opening
--       balances are not loaded (no fabricated opening balances).
--       COGS is used as a documented proxy for Credit Purchases in Payable Days.
-- -----------------------------------------------------------------------------
WITH wc_base AS (
    SELECT
        p.fiscal_year,
        p.period_end_date,
        f.revenue_from_operations,
        (f.cost_of_materials_consumed + f.purchases_of_stock_in_trade + f.changes_in_inventories) AS cogs,
        f.current_assets,
        f.current_liabilities,
        f.inventories,
        f.trade_receivables,
        f.trade_payables,
        LAG(f.inventories)       OVER (ORDER BY p.period_end_date) AS open_inventories,
        LAG(f.trade_receivables) OVER (ORDER BY p.period_end_date) AS open_receivables,
        LAG(f.trade_payables)    OVER (ORDER BY p.period_end_date) AS open_payables
    FROM financial_actuals f
    JOIN reporting_periods p ON f.fiscal_year = p.fiscal_year
),
wc_days AS (
    SELECT
        fiscal_year,
        period_end_date,
        cogs,
        (current_assets - current_liabilities) AS working_capital,
        ROUND(current_assets / NULLIF(current_liabilities, 0), 2) AS current_ratio,
        ROUND((current_assets - inventories) / NULLIF(current_liabilities, 0), 2) AS quick_ratio,
        (((open_inventories + inventories) / 2.0) / NULLIF(cogs, 0) * 365) AS inventory_days_raw,
        (((open_receivables + trade_receivables) / 2.0) / NULLIF(revenue_from_operations, 0) * 365) AS receivable_days_raw,
        (((open_payables + trade_payables) / 2.0) / NULLIF(cogs, 0) * 365) AS payable_days_raw
    FROM wc_base
)
SELECT
    fiscal_year,
    working_capital,
    (working_capital - LAG(working_capital) OVER (ORDER BY period_end_date)) AS working_capital_yoy_change,
    current_ratio,
    quick_ratio,
    ROUND(inventory_days_raw, 1) AS inventory_days,
    ROUND(receivable_days_raw, 1) AS receivable_days,
    ROUND(payable_days_raw, 1) AS payable_days,
    ROUND(inventory_days_raw + receivable_days_raw - payable_days_raw, 1) AS cash_conversion_cycle_days
FROM wc_days
ORDER BY period_end_date;


-- -----------------------------------------------------------------------------
-- QUERY 4: Budget vs. Actual Variance Analysis (FY22–FY25)
-- Note: Compares verified HUL actuals against ILLUSTRATIVE management budgets
--       (hypothetical assumptions — NOT actual HUL internal budgets).
-- -----------------------------------------------------------------------------
SELECT
    p.fiscal_year,
    b.budget_label,

    -- Revenue Variance (Higher Actual = Favourable)
    b.budget_revenue,
    f.revenue_from_operations AS actual_revenue,
    (f.revenue_from_operations - b.budget_revenue) AS revenue_variance_abs,
    ROUND((f.revenue_from_operations - b.budget_revenue) / NULLIF(b.budget_revenue, 0) * 100, 2) AS revenue_variance_pct,
    CASE
        WHEN f.revenue_from_operations >= b.budget_revenue THEN 'Favourable'
        ELSE 'Unfavourable'
    END AS revenue_variance_status,

    -- Operating Expense Variance (Lower Actual = Favourable)
    b.budget_operating_expenses,
    (f.total_expenses - f.depreciation_amortisation - f.finance_costs) AS actual_operating_expenses,
    ((f.total_expenses - f.depreciation_amortisation - f.finance_costs) - b.budget_operating_expenses) AS opex_variance_abs,
    ROUND(
        ((f.total_expenses - f.depreciation_amortisation - f.finance_costs) - b.budget_operating_expenses)
        / NULLIF(b.budget_operating_expenses, 0) * 100, 2
    ) AS opex_variance_pct,
    CASE
        WHEN (f.total_expenses - f.depreciation_amortisation - f.finance_costs) <= b.budget_operating_expenses
        THEN 'Favourable'
        ELSE 'Unfavourable'
    END AS opex_variance_status,

    -- EBITDA Variance (Higher Actual = Favourable)
    b.budget_ebitda,
    (f.revenue_from_operations - (f.total_expenses - f.depreciation_amortisation - f.finance_costs)) AS actual_ebitda,
    ((f.revenue_from_operations - (f.total_expenses - f.depreciation_amortisation - f.finance_costs)) - b.budget_ebitda) AS ebitda_variance_abs,
    ROUND(
        ((f.revenue_from_operations - (f.total_expenses - f.depreciation_amortisation - f.finance_costs)) - b.budget_ebitda)
        / NULLIF(b.budget_ebitda, 0) * 100, 2
    ) AS ebitda_variance_pct,
    CASE
        WHEN (f.revenue_from_operations - (f.total_expenses - f.depreciation_amortisation - f.finance_costs)) >= b.budget_ebitda
        THEN 'Favourable'
        ELSE 'Unfavourable'
    END AS ebitda_variance_status,

    -- Operating Cash Flow Variance (Higher Actual = Favourable)
    b.budget_operating_cash_flow,
    f.operating_cash_flow AS actual_ocf,
    (f.operating_cash_flow - b.budget_operating_cash_flow) AS ocf_variance_abs,
    ROUND(
        (f.operating_cash_flow - b.budget_operating_cash_flow) / NULLIF(b.budget_operating_cash_flow, 0) * 100, 2
    ) AS ocf_variance_pct,
    CASE
        WHEN f.operating_cash_flow >= b.budget_operating_cash_flow THEN 'Favourable'
        ELSE 'Unfavourable'
    END AS ocf_variance_status
FROM financial_actuals f
JOIN illustrative_budgets b ON f.fiscal_year = b.fiscal_year
JOIN reporting_periods p ON f.fiscal_year = p.fiscal_year
ORDER BY p.period_end_date;


-- -----------------------------------------------------------------------------
-- QUERY 5: Five-Year Multi-Period Summary (GROUP BY & Aggregate Functions)
-- Answers: Executive multi-year baseline across FY21–FY25.
-- -----------------------------------------------------------------------------
SELECT
    p.reporting_basis,
    p.unit,
    COUNT(*) AS years_covered,
    SUM(f.revenue_from_operations) AS cumulative_revenue,
    SUM(f.profit_after_tax) AS cumulative_pat,
    SUM(f.operating_cash_flow) AS cumulative_ocf,
    SUM(f.operating_cash_flow - f.capital_expenditure) AS cumulative_fcf,
    ROUND(AVG(f.profit_after_tax / NULLIF(f.revenue_from_operations, 0) * 100), 2) AS avg_net_margin_pct,
    ROUND(SUM(f.operating_cash_flow) / NULLIF(SUM(f.profit_after_tax), 0), 2) AS cumulative_ocf_to_pat_ratio
FROM financial_actuals f
JOIN reporting_periods p ON f.fiscal_year = p.fiscal_year
GROUP BY p.reporting_basis, p.unit;
