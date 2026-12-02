-- =============================================================================
-- Finance360: HUL Financial Performance, Cash Flow & Working Capital Analytics
-- File: sql/schema.sql
-- Purpose: Minimal, clean PostgreSQL schema for verified HUL consolidated
--          actuals, reporting period metadata, and illustrative budgets.
-- Unit: INR Crore (₹ crore) | Basis: Consolidated Ind AS
-- =============================================================================

DROP TABLE IF EXISTS illustrative_budgets;
DROP TABLE IF EXISTS financial_actuals;
DROP TABLE IF EXISTS reporting_periods;

-- 1. Reporting periods and source attribution
CREATE TABLE reporting_periods (
    fiscal_year         VARCHAR(10) PRIMARY KEY,
    period_end_date     DATE NOT NULL UNIQUE,
    reporting_basis     VARCHAR(50) NOT NULL DEFAULT 'Consolidated Ind AS',
    unit                VARCHAR(20) NOT NULL DEFAULT 'INR Crore',
    source_document     TEXT NOT NULL,
    source_url          TEXT NOT NULL,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Verified HUL Consolidated Financial Actuals (₹ crore)
CREATE TABLE financial_actuals (
    fiscal_year                 VARCHAR(10) PRIMARY KEY REFERENCES reporting_periods(fiscal_year),

    -- Income Statement
    revenue_from_operations     NUMERIC(14, 2) NOT NULL CHECK (revenue_from_operations > 0),
    other_income                NUMERIC(14, 2),
    cost_of_materials_consumed  NUMERIC(14, 2),
    purchases_of_stock_in_trade NUMERIC(14, 2),
    changes_in_inventories      NUMERIC(14, 2),
    employee_benefits_expense   NUMERIC(14, 2),
    depreciation_amortisation   NUMERIC(14, 2) CHECK (depreciation_amortisation >= 0),
    finance_costs               NUMERIC(14, 2) CHECK (finance_costs >= 0),
    total_expenses              NUMERIC(14, 2) NOT NULL CHECK (total_expenses >= 0),
    profit_before_tax           NUMERIC(14, 2) NOT NULL,
    profit_after_tax            NUMERIC(14, 2) NOT NULL,

    -- Balance Sheet (Closing balances as of 31st March)
    cash_and_cash_equivalents   NUMERIC(14, 2) CHECK (cash_and_cash_equivalents >= 0),
    inventories                 NUMERIC(14, 2) CHECK (inventories >= 0),
    trade_receivables           NUMERIC(14, 2) CHECK (trade_receivables >= 0),
    trade_payables              NUMERIC(14, 2) CHECK (trade_payables >= 0),
    current_assets              NUMERIC(14, 2) NOT NULL CHECK (current_assets >= 0),
    current_liabilities         NUMERIC(14, 2) NOT NULL CHECK (current_liabilities >= 0),
    total_assets                NUMERIC(14, 2) NOT NULL CHECK (total_assets > 0),
    borrowings                  NUMERIC(14, 2) CHECK (borrowings >= 0),
    lease_liabilities           NUMERIC(14, 2) CHECK (lease_liabilities >= 0),
    total_equity                NUMERIC(14, 2) NOT NULL,

    -- Cash Flow Statement
    operating_cash_flow         NUMERIC(14, 2) NOT NULL,
    investing_cash_flow         NUMERIC(14, 2),
    financing_cash_flow         NUMERIC(14, 2),
    capital_expenditure         NUMERIC(14, 2) CHECK (capital_expenditure >= 0)
);

-- 3. Illustrative Management Budget (Hypothetical — NOT actual HUL budgets)
CREATE TABLE illustrative_budgets (
    fiscal_year                 VARCHAR(10) PRIMARY KEY REFERENCES reporting_periods(fiscal_year),
    budget_label                TEXT NOT NULL CHECK (
                                    budget_label = 'Illustrative budget assumptions — not actual HUL internal budgets'
                                ),
    unit                        VARCHAR(20) NOT NULL DEFAULT 'INR Crore',
    budget_revenue              NUMERIC(14, 2) NOT NULL CHECK (budget_revenue > 0),
    budget_operating_expenses   NUMERIC(14, 2) NOT NULL CHECK (budget_operating_expenses >= 0),
    budget_ebitda               NUMERIC(14, 2) NOT NULL,
    budget_operating_cash_flow  NUMERIC(14, 2) NOT NULL,
    assumption_notes            TEXT
);
