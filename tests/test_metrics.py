"""
Finance360 — Unit & Financial Validation Tests.

Verifies:
1. Data quality & accounting reconciliation on verified HUL FY21–FY25 actuals.
2. Exact financial formulas (Revenue Growth, EBITDA Margin, Net Margin,
   Current/Quick Ratios, Average-Balance Working Capital Days & CCC, FCF).
3. Zero-denominator and missing-value safety (no silent 0 replacement).
4. Favourable / Unfavourable budget variance sign logic (Revenue vs. Expense).
5. Early warning alert triggering on FY25 real-world cash/working-capital divergence.
"""

from __future__ import annotations

import json
import math
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
import pytest

from src.alerts import evaluate_early_warnings
from src.metrics import (
    compute_budget_variance,
    compute_financial_metrics,
    run_scenario_analysis,
    safe_divide,
)
from src.pipeline import (
    ACTUALS_NUMERIC_COLS,
    BUDGET_NUMERIC_COLS,
    DASHBOARD_JSON,
    REQUIRED_BUDGET_LABEL,
    load_and_clean_actuals,
    load_and_clean_budget,
    run_data_quality_checks,
)


@pytest.fixture(scope="module")
def datasets():
    actuals = load_and_clean_actuals()
    budget = load_and_clean_budget()
    metrics = compute_financial_metrics(actuals)
    variance = compute_budget_variance(metrics, budget)
    return actuals, budget, metrics, variance


def test_data_quality_and_reconciliation(datasets):
    actuals, budget, _, _ = datasets
    report = run_data_quality_checks(actuals, budget)
    assert report["passed"] is True, f"Data quality issues: {report['issues']}"
    assert report["actuals_row_count"] == 5
    assert report["budget_row_count"] == 4
    assert report["fiscal_years"] == ["FY21", "FY22", "FY23", "FY24", "FY25"]


def test_safe_divide_handles_zero_and_nan():
    assert math.isnan(safe_divide(100, 0))
    assert math.isnan(safe_divide(100, np.nan))
    assert safe_divide(50, 200) == pytest.approx(0.25)

    series_res = safe_divide(pd.Series([10, 20]), pd.Series([2, 0]))
    assert series_res.iloc[0] == pytest.approx(5.0)
    assert pd.isna(series_res.iloc[1])


def test_fy25_profitability_and_cash_flow_formulas(datasets):
    _, _, metrics, _ = datasets
    fy25 = metrics.loc[metrics["fiscal_year"] == "FY25"].iloc[0]
    fy24 = metrics.loc[metrics["fiscal_year"] == "FY24"].iloc[0]

    # Revenue growth: (63121 - 61896) / 61896 * 100 = 1.98%
    expected_rev_growth = round((63121 - 61896) / 61896 * 100, 2)
    assert fy25["revenue_growth_pct"] == pytest.approx(expected_rev_growth)

    # Derived EBITDA: 63121 - (50020 - 1355 - 395) = 14851
    assert fy25["ebitda"] == pytest.approx(14851.0)
    assert fy25["ebitda_margin_pct"] == pytest.approx(round(14851 / 63121 * 100, 2))

    # Net Profit Margin: 10671 / 63121 * 100 = 16.91%
    assert fy25["net_profit_margin_pct"] == pytest.approx(round(10671 / 63121 * 100, 2))

    # Free Cash Flow: 11886 - 1254 = 10632
    assert fy25["free_cash_flow"] == pytest.approx(10632.0)

    # OCF / PAT ratio drops from FY24 (1.50) to FY25 (1.11)
    assert fy24["ocf_to_pat_ratio"] == pytest.approx(1.50)
    assert fy25["ocf_to_pat_ratio"] == pytest.approx(1.11)


def test_liquidity_and_working_capital_days(datasets):
    _, _, metrics, _ = datasets
    fy21 = metrics.loc[metrics["fiscal_year"] == "FY21"].iloc[0]
    fy25 = metrics.loc[metrics["fiscal_year"] == "FY25"].iloc[0]

    # FY21 has no FY20 opening balance -> average-balance days must be NaN (never fabricated)
    assert pd.isna(fy21["inventory_days"])
    assert pd.isna(fy21["receivable_days"])
    assert pd.isna(fy21["payable_days"])
    assert pd.isna(fy21["cash_conversion_cycle_days"])

    # FY25 Working Capital, Current Ratio, Quick Ratio
    assert fy25["working_capital"] == pytest.approx(22051 - 16537)
    assert fy25["current_ratio"] == pytest.approx(round(22051 / 16537, 2))
    assert fy25["quick_ratio"] == pytest.approx(round((22051 - 4415) / 16537, 2))

    # FY25 Average-balance working-capital days (CCC computed from unrounded intermediates, matching SQL & DAX)
    fy25_cogs = 19458 + 11273 - 153  # 30,578
    inv_raw = ((4022 + 4415) / 2) / fy25_cogs * 365
    rec_raw = ((2997 + 3819) / 2) / 63121 * 365
    pay_raw = ((10486 + 11315) / 2) / fy25_cogs * 365
    expected_inv_days = round(inv_raw, 1)
    expected_rec_days = round(rec_raw, 1)
    expected_pay_days = round(pay_raw, 1)
    expected_ccc = round(inv_raw + rec_raw - pay_raw, 1)

    assert fy25["inventory_days"] == pytest.approx(expected_inv_days)
    assert fy25["receivable_days"] == pytest.approx(expected_rec_days)
    assert fy25["payable_days"] == pytest.approx(expected_pay_days)
    assert fy25["cash_conversion_cycle_days"] == pytest.approx(expected_ccc)


def test_budget_variance_classification(datasets):
    _, _, _, variance = datasets
    fy25_var = variance.loc[variance["fiscal_year"] == "FY25"].iloc[0]
    fy23_var = variance.loc[variance["fiscal_year"] == "FY23"].iloc[0]

    # FY25: Actual revenue (63,121) < Budget (65,000) -> Unfavourable
    assert fy25_var["revenue_var_abs"] == pytest.approx(-1879.0)
    assert fy25_var["revenue_var_status"] == "Unfavourable"

    # FY25: Actual OpEx (48,270) < Budget (49,200) -> Favourable (lower cost is favourable)
    assert fy25_var["opex_var_abs"] == pytest.approx(-930.0)
    assert fy25_var["opex_var_status"] == "Favourable"

    # FY23: Actual OpEx (46,432) > Budget (43,900) -> Unfavourable (higher cost is unfavourable)
    assert fy23_var["opex_var_abs"] == pytest.approx(2532.0)
    assert fy23_var["opex_var_status"] == "Unfavourable"


def test_early_warning_signals_fy25(datasets):
    _, _, metrics, variance = datasets
    alerts = evaluate_early_warnings(metrics, variance, target_year="FY25")
    titles = {a.alert_title for a in alerts}

    assert "Revenue vs. Operating Cash Flow Divergence" in titles
    assert "Expenses Growing Faster Than Revenue" in titles
    assert "Receivable Days (DSO) Deterioration" in titles
    assert "Current Ratio Compression" in titles

    # Verify every alert populates all required explainability fields
    for a in alerts:
        assert a.metric and a.threshold and a.source_period and a.business_interpretation and a.suggested_investigation

    # Ensure categories properly distinguish actual vs. illustrative budget alerts
    categories = {a.category for a in alerts}
    assert "Actual Financial Deterioration" in categories
    assert "Illustrative Budget Variance" in categories


def test_alerts_never_fire_on_missing_data(datasets):
    _, _, metrics, variance = datasets
    masked = metrics.copy()
    masked.loc[masked["fiscal_year"] == "FY25", ["ocf_growth_pct", "receivable_days", "inventory_days", "current_ratio", "rev_vs_exp_growth_spread_pct", "cash_conversion_cycle_days"]] = np.nan
    empty_var = variance.iloc[0:0]
    alerts = evaluate_early_warnings(masked, empty_var, target_year="FY25")
    assert alerts == []


def test_required_columns_types_and_source_consistency(datasets):
    actuals, budget, _, _ = datasets
    for col in ACTUALS_NUMERIC_COLS:
        assert col in actuals.columns
        assert pd.api.types.is_numeric_dtype(actuals[col])
    for col in BUDGET_NUMERIC_COLS:
        assert col in budget.columns
        assert pd.api.types.is_numeric_dtype(budget[col])
    assert actuals["source_url"].str.startswith("https://www.hul.co.in/").all()
    assert (budget["budget_label"] == REQUIRED_BUDGET_LABEL).all()


def test_new_analytical_ratios(datasets):
    _, _, metrics, _ = datasets
    fy25 = metrics.loc[metrics["fiscal_year"] == "FY25"].iloc[0]
    assert fy25["fcf_margin_pct"] == pytest.approx(round(10632 / 63121 * 100, 2))
    assert fy25["ocf_to_ebitda_ratio"] == pytest.approx(round(11886 / 14851, 2))
    assert fy25["rev_vs_exp_growth_spread_pct"] == pytest.approx(round(1.98 - 2.54, 2))
    assert fy25["working_capital_yoy_change"] == pytest.approx(5514 - 8445)
    assert fy25["cash_divergence_flag"] == "WARNING: Revenue Up, OCF Down"


def test_dashboard_json_consistency(datasets):
    _, _, metrics, variance = datasets
    assert DASHBOARD_JSON.exists(), "dashboard/data/finance360_data.json must exist"
    data = json.loads(DASHBOARD_JSON.read_text(encoding="utf-8"))
    s = data["summary_fy25"]
    fy25 = metrics.loc[metrics["fiscal_year"] == "FY25"].iloc[0]
    assert s["revenue_from_operations"] == pytest.approx(fy25["revenue_from_operations"])
    assert s["revenue_growth_pct"] == pytest.approx(1.98)
    assert s["revenue_cagr_fy21_fy25_pct"] == pytest.approx(7.64)
    assert s["ebitda"] == pytest.approx(14851.0)
    assert s["profit_after_tax"] == pytest.approx(10671.0)
    assert s["operating_cash_flow"] == pytest.approx(11886.0)
    assert s["free_cash_flow"] == pytest.approx(10632.0)
    assert s["current_ratio"] == pytest.approx(1.33)
    assert s["cash_conversion_cycle_days"] == pytest.approx(-60.1)
    assert len(data["historical"]) == 5
    assert len(data["budget_variance"]) == len(variance)
    assert len(data["scenarios"]) == 3
    assert len(data["alerts"]) >= 4


def test_no_local_absolute_paths_in_pbip():
    pbip_dir = Path(__file__).resolve().parent.parent / "powerbi" / "pbip"
    for p in pbip_dir.rglob("*.bim"):
        text = p.read_text(encoding="utf-8")
        assert "E:\\\\FINANCE360" not in text
        assert "E:\\FINANCE360" not in text
        assert "C:\\\\Users" not in text
        assert "ProjectRoot" in text


def test_scenario_analysis_ordering(datasets):
    _, _, metrics, _ = datasets
    scenarios = run_scenario_analysis(metrics).set_index("scenario")
    assert scenarios.loc["Conservative", "projected_ebitda"] < scenarios.loc["Base", "projected_ebitda"]
    assert scenarios.loc["Base", "projected_ebitda"] < scenarios.loc["Optimistic", "projected_ebitda"]


def test_revenue_growth_and_cagr_definitions(datasets):
    """Verify FY21 YoY is NaN (never fabricated), FY25 YoY is 1.98%, no-slicer snapshot = FY25, and 5-yr CAGR = 7.64%."""
    _, _, metrics, _ = datasets
    fy21 = metrics.loc[metrics["fiscal_year"] == "FY21"].iloc[0]
    fy25 = metrics.loc[metrics["fiscal_year"] == "FY25"].iloc[0]

    assert pd.isna(fy21["revenue_growth_pct"])
    assert fy25["revenue_growth_pct"] == pytest.approx(1.98, abs=0.01)

    # Latest-year snapshot (equivalent to unfiltered Executive Overview card) must match FY25, not 5-yr sum
    latest = metrics.sort_values("period_end_date").iloc[-1]
    assert latest["fiscal_year"] == "FY25"
    assert latest["revenue_from_operations"] == pytest.approx(63121.0)
    assert latest["revenue_growth_pct"] == pytest.approx(1.98, abs=0.01)

    # FY21–FY25 4-interval CAGR: (63121 / 47028)^(1/4) - 1 = 7.64%
    cagr_pct = round(((fy25["revenue_from_operations"] / fy21["revenue_from_operations"]) ** (1 / 4) - 1) * 100, 2)
    assert cagr_pct == pytest.approx(7.64, abs=0.01)


def test_sql_vs_python_consistency(datasets):
    """Verify sql/analysis.sql formulas produce identical results to Python metrics.py."""
    actuals, budget, metrics, variance = datasets
    sql_text = (Path(__file__).resolve().parent.parent / "sql" / "analysis.sql").read_text(
        encoding="utf-8"
    )
    queries = [q.strip() for q in sql_text.split(";") if q.strip() and "SELECT" in q.upper()]
    assert len(queries) == 5, f"Expected 5 analytical SQL queries, found {len(queries)}"

    conn = sqlite3.connect(":memory:")
    try:
        actuals[
            [
                "fiscal_year",
                "period_end_date",
                "reporting_basis",
                "unit",
                "source_document",
                "source_url",
            ]
        ].assign(period_end_date=lambda d: d["period_end_date"].dt.strftime("%Y-%m-%d")).to_sql(
            "reporting_periods", conn, index=False
        )
        actuals_sql = actuals.drop(
            columns=["period_end_date", "reporting_basis", "unit", "source_document", "source_url"]
        ).copy()
        for col in actuals_sql.columns:
            if col != "fiscal_year":
                actuals_sql[col] = actuals_sql[col].astype(float)
        actuals_sql.to_sql("financial_actuals", conn, index=False)

        budget_sql = budget.copy()
        for col in [
            "budget_revenue",
            "budget_operating_expenses",
            "budget_ebitda",
            "budget_operating_cash_flow",
        ]:
            budget_sql[col] = budget_sql[col].astype(float)
        budget_sql.to_sql("illustrative_budgets", conn, index=False)

        # Query 1: Profitability
        q1 = pd.read_sql_query(queries[0], conn)
        for col in ["ebitda", "revenue_growth_pct", "expense_growth_pct", "ebitda_margin_pct", "net_profit_margin_pct"]:
            pd.testing.assert_series_equal(
                q1[col].astype(float),
                metrics[col].astype(float),
                check_names=False,
                atol=0.02,
            )

        # Query 2: Cash Flow
        q2 = pd.read_sql_query(queries[1], conn)
        for col in ["free_cash_flow", "ocf_to_pat_ratio", "ocf_growth_pct"]:
            pd.testing.assert_series_equal(
                q2[col].astype(float),
                metrics[col].astype(float),
                check_names=False,
                atol=0.02,
            )

        # Query 3: Liquidity & Working Capital
        q3 = pd.read_sql_query(queries[2], conn)
        for col in ["working_capital", "current_ratio", "quick_ratio", "inventory_days", "receivable_days", "payable_days", "cash_conversion_cycle_days"]:
            pd.testing.assert_series_equal(
                q3[col].astype(float),
                metrics[col].astype(float),
                check_names=False,
                atol=0.11,
            )

        # Query 4: Budget vs Actual
        q4 = pd.read_sql_query(queries[3], conn)
        assert q4["revenue_variance_status"].tolist() == variance["revenue_var_status"].tolist()
        assert q4["opex_variance_status"].tolist() == variance["opex_var_status"].tolist()
        assert q4["ebitda_variance_status"].tolist() == variance["ebitda_var_status"].tolist()
        assert q4["ocf_variance_status"].tolist() == variance["ocf_var_status"].tolist()
    finally:
        conn.close()

