"""
Finance360 — Core Financial Analysis, Budget Variance & Scenario Engine.

Independently calculates and validates all financial KPIs computed in SQL:
- Profitability & Growth (Revenue growth, Expense growth, EBITDA & Net Margin)
- Cash Flow Quality (OCF, FCF, OCF/PAT conversion)
- Liquidity (Working Capital, Current Ratio, Quick Ratio)
- Working Capital Efficiency (Inventory Days, Receivable Days, Payable Days, CCC)
- Illustrative Budget vs. Actual Variance (Favourable / Unfavourable)
- Hypothetical Scenario Modelling (Base, Optimistic, Conservative)
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.pipeline import load_and_clean_actuals, load_and_clean_budget


def safe_divide(numerator: float | pd.Series, denominator: float | pd.Series) -> float | pd.Series:
    """Safely divide numerator by denominator, returning NaN when denominator is 0 or NaN."""
    if isinstance(numerator, pd.Series) or isinstance(denominator, pd.Series):
        denom = pd.Series(denominator, dtype="float64").replace(0, np.nan)
        num = pd.Series(numerator, dtype="float64")
        return num / denom
    if pd.isna(numerator) or pd.isna(denominator) or denominator == 0:
        return float("nan")
    return float(numerator) / float(denominator)


def compute_financial_metrics(actuals_df: pd.DataFrame) -> pd.DataFrame:
    """Compute profitability, cash flow, liquidity, and working-capital KPIs."""
    df = actuals_df.sort_values("period_end_date").reset_index(drop=True).copy()

    # --- A. Profitability & Growth ---
    df["operating_expenses"] = (
        df["total_expenses"]
        - df["depreciation_amortisation"]
        - df["finance_costs"]
    )
    # Consistently derived EBITDA (excludes Other Income & Exceptional Items)
    df["ebitda"] = df["revenue_from_operations"] - df["operating_expenses"]
    df["cogs"] = (
        df["cost_of_materials_consumed"]
        + df["purchases_of_stock_in_trade"]
        + df["changes_in_inventories"]
    )

    prev_rev = df["revenue_from_operations"].shift(1)
    prev_exp = df["total_expenses"].shift(1)
    prev_pat = df["profit_after_tax"].shift(1)

    df["revenue_growth_pct"] = (safe_divide(df["revenue_from_operations"] - prev_rev, prev_rev) * 100).round(2)
    df["expense_growth_pct"] = (safe_divide(df["total_expenses"] - prev_exp, prev_exp) * 100).round(2)
    df["rev_vs_exp_growth_spread_pct"] = (df["revenue_growth_pct"] - df["expense_growth_pct"]).round(2)
    df["pat_growth_pct"] = (safe_divide(df["profit_after_tax"] - prev_pat, prev_pat) * 100).round(2)
    df["ebitda_margin_pct"] = (safe_divide(df["ebitda"], df["revenue_from_operations"]) * 100).round(2)
    df["net_profit_margin_pct"] = (safe_divide(df["profit_after_tax"], df["revenue_from_operations"]) * 100).round(2)

    # --- B. Cash Flow Quality ---
    df["free_cash_flow"] = df["operating_cash_flow"] - df["capital_expenditure"]
    df["fcf_margin_pct"] = (safe_divide(df["free_cash_flow"], df["revenue_from_operations"]) * 100).round(2)
    df["ocf_to_pat_ratio"] = safe_divide(df["operating_cash_flow"], df["profit_after_tax"]).round(2)
    df["ocf_to_ebitda_ratio"] = safe_divide(df["operating_cash_flow"], df["ebitda"]).round(2)
    df["fcf_to_pat_ratio"] = safe_divide(df["free_cash_flow"], df["profit_after_tax"]).round(2)
    prev_ocf = df["operating_cash_flow"].shift(1)
    df["ocf_growth_pct"] = (safe_divide(df["operating_cash_flow"] - prev_ocf, prev_ocf) * 100).round(2)
    df["cash_divergence_flag"] = np.where(
        prev_rev.isna() | prev_ocf.isna(),
        "Base Year",
        np.where(
            (df["revenue_from_operations"] > prev_rev) & (df["operating_cash_flow"] < prev_ocf),
            "WARNING: Revenue Up, OCF Down",
            "Aligned",
        ),
    )

    # --- C. Liquidity ---
    df["working_capital"] = df["current_assets"] - df["current_liabilities"]
    df["working_capital_yoy_change"] = (df["working_capital"] - df["working_capital"].shift(1)).round(2)
    df["current_ratio"] = safe_divide(df["current_assets"], df["current_liabilities"]).round(2)
    df["quick_ratio"] = safe_divide(df["current_assets"] - df["inventories"], df["current_liabilities"]).round(2)

    # --- D. Working Capital Efficiency (2-point average balances) ---
    # Note: FY21 yields NaN because FY20 opening balance is not loaded (never fabricated).
    # Payable Days uses COGS as a documented proxy for Credit Purchases.
    avg_inventories = (df["inventories"].shift(1) + df["inventories"]) / 2.0
    avg_receivables = (df["trade_receivables"].shift(1) + df["trade_receivables"]) / 2.0
    avg_payables = (df["trade_payables"].shift(1) + df["trade_payables"]) / 2.0

    inv_days_raw = safe_divide(avg_inventories, df["cogs"]) * 365.0
    rec_days_raw = safe_divide(avg_receivables, df["revenue_from_operations"]) * 365.0
    pay_days_raw = safe_divide(avg_payables, df["cogs"]) * 365.0

    df["inventory_days"] = inv_days_raw.round(1)
    df["receivable_days"] = rec_days_raw.round(1)
    df["payable_days"] = pay_days_raw.round(1)
    # Compute CCC from unrounded components, then round to 1 decimal (matches SQL & Power BI DAX)
    df["cash_conversion_cycle_days"] = (inv_days_raw + rec_days_raw - pay_days_raw).round(1)

    return df


def compute_budget_variance(
    metrics_df: pd.DataFrame, budget_df: pd.DataFrame
) -> pd.DataFrame:
    """Compare verified HUL actuals against illustrative management budget assumptions."""
    merged = pd.merge(
        metrics_df[
            [
                "fiscal_year",
                "period_end_date",
                "revenue_from_operations",
                "operating_expenses",
                "ebitda",
                "operating_cash_flow",
            ]
        ],
        budget_df,
        on="fiscal_year",
        how="inner",
    ).sort_values("period_end_date").reset_index(drop=True)

    # Revenue variance: Actual >= Budget is Favourable
    merged["revenue_var_abs"] = (merged["revenue_from_operations"] - merged["budget_revenue"]).round(2)
    merged["revenue_var_pct"] = (safe_divide(merged["revenue_var_abs"], merged["budget_revenue"]) * 100).round(2)
    merged["revenue_var_status"] = np.where(
        merged["revenue_var_abs"] >= 0, "Favourable", "Unfavourable"
    )

    # Operating expense variance: Actual <= Budget is Favourable
    merged["opex_var_abs"] = (merged["operating_expenses"] - merged["budget_operating_expenses"]).round(2)
    merged["opex_var_pct"] = (safe_divide(merged["opex_var_abs"], merged["budget_operating_expenses"]) * 100).round(2)
    merged["opex_var_status"] = np.where(
        merged["opex_var_abs"] <= 0, "Favourable", "Unfavourable"
    )

    # EBITDA variance: Actual >= Budget is Favourable
    merged["ebitda_var_abs"] = (merged["ebitda"] - merged["budget_ebitda"]).round(2)
    merged["ebitda_var_pct"] = (safe_divide(merged["ebitda_var_abs"], merged["budget_ebitda"]) * 100).round(2)
    merged["ebitda_var_status"] = np.where(
        merged["ebitda_var_abs"] >= 0, "Favourable", "Unfavourable"
    )

    # Operating Cash Flow variance: Actual >= Budget is Favourable
    merged["ocf_var_abs"] = (merged["operating_cash_flow"] - merged["budget_operating_cash_flow"]).round(2)
    merged["ocf_var_pct"] = (safe_divide(merged["ocf_var_abs"], merged["budget_operating_cash_flow"]) * 100).round(2)
    merged["ocf_var_status"] = np.where(
        merged["ocf_var_abs"] >= 0, "Favourable", "Unfavourable"
    )

    return merged


def run_scenario_analysis(
    metrics_df: pd.DataFrame,
    scenarios: dict[str, dict[str, float]] | None = None,
) -> pd.DataFrame:
    """
    Build Base, Optimistic, and Conservative illustrative 1-year sensitivity scenarios
    anchored on the latest audited year (FY25).

    NOTE: Hypothetical FP&A sensitivity scenarios — NOT HUL management forecasts.
    """
    latest = metrics_df.sort_values("period_end_date").iloc[-1]
    base_rev = float(latest["revenue_from_operations"])
    base_ebitda_margin = float(latest["ebitda_margin_pct"]) / 100.0
    base_ocf_to_ebitda = float(latest["operating_cash_flow"]) / float(latest["ebitda"])
    base_capex_ratio = float(latest["capital_expenditure"]) / base_rev

    if scenarios is None:
        scenarios = {
            "Conservative": {
                "revenue_growth_pct": 2.0,
                "ebitda_margin_change_bps": -75,
                "ocf_conversion_change_pct": -5.0,
            },
            "Base": {
                "revenue_growth_pct": 5.0,
                "ebitda_margin_change_bps": 0,
                "ocf_conversion_change_pct": 0.0,
            },
            "Optimistic": {
                "revenue_growth_pct": 8.0,
                "ebitda_margin_change_bps": 60,
                "ocf_conversion_change_pct": 5.0,
            },
        }

    rows = []
    for name, params in scenarios.items():
        proj_rev = base_rev * (1.0 + params["revenue_growth_pct"] / 100.0)
        proj_margin = base_ebitda_margin + (params["ebitda_margin_change_bps"] / 10000.0)
        proj_ebitda = proj_rev * proj_margin
        proj_opex = proj_rev - proj_ebitda
        proj_ocf_ratio = base_ocf_to_ebitda * (1.0 + params["ocf_conversion_change_pct"] / 100.0)
        proj_ocf = proj_ebitda * proj_ocf_ratio
        proj_capex = proj_rev * base_capex_ratio
        proj_fcf = proj_ocf - proj_capex

        rows.append(
            {
                "scenario": name,
                "label": "Hypothetical FP&A scenario — not HUL management forecast",
                "base_year": latest["fiscal_year"],
                "assumed_rev_growth_pct": params["revenue_growth_pct"],
                "assumed_margin_change_bps": params["ebitda_margin_change_bps"],
                "projected_revenue": round(proj_rev, 2),
                "projected_opex": round(proj_opex, 2),
                "projected_ebitda": round(proj_ebitda, 2),
                "projected_ebitda_margin_pct": round(proj_margin * 100.0, 2),
                "projected_ocf": round(proj_ocf, 2),
                "projected_fcf": round(proj_fcf, 2),
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    actuals_df = load_and_clean_actuals()
    budget_df = load_and_clean_budget()

    metrics_df = compute_financial_metrics(actuals_df)
    variance_df = compute_budget_variance(metrics_df, budget_df)
    scenario_df = run_scenario_analysis(metrics_df)

    print("=== 1. Profitability & Cash Flow (FY21–FY25, ₹ Crore) ===")
    print(
        metrics_df[
            [
                "fiscal_year",
                "revenue_from_operations",
                "revenue_growth_pct",
                "expense_growth_pct",
                "ebitda_margin_pct",
                "net_profit_margin_pct",
                "operating_cash_flow",
                "free_cash_flow",
                "ocf_to_pat_ratio",
            ]
        ].to_string(index=False)
    )

    print("\n=== 2. Liquidity & Working Capital Efficiency (FY21–FY25) ===")
    print(
        metrics_df[
            [
                "fiscal_year",
                "working_capital",
                "current_ratio",
                "quick_ratio",
                "inventory_days",
                "receivable_days",
                "payable_days",
                "cash_conversion_cycle_days",
            ]
        ].to_string(index=False)
    )

    print("\n=== 3. Illustrative Budget vs. Actual Variance (FY22–FY25, ₹ Crore) ===")
    print(
        variance_df[
            [
                "fiscal_year",
                "revenue_var_abs",
                "revenue_var_status",
                "opex_var_abs",
                "opex_var_status",
                "ebitda_var_abs",
                "ebitda_var_status",
                "ocf_var_abs",
                "ocf_var_status",
            ]
        ].to_string(index=False)
    )

    print("\n=== 4. Hypothetical Sensitivity Scenarios (Anchored on FY25, ₹ Crore) ===")
    print(
        scenario_df[
            [
                "scenario",
                "assumed_rev_growth_pct",
                "projected_revenue",
                "projected_ebitda",
                "projected_ebitda_margin_pct",
                "projected_ocf",
                "projected_fcf",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
