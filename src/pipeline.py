"""
Finance360 — Data Cleaning, Validation & PostgreSQL Loading Pipeline.

Reads raw HUL consolidated financial actuals and illustrative management budgets,
validates schema, types, duplicates, missing values, and accounting identities,
and optionally loads verified tables into PostgreSQL via DATABASE_URL.
"""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ACTUALS_CSV = PROJECT_ROOT / "data" / "hul_financials.csv"
BUDGET_CSV = PROJECT_ROOT / "data" / "illustrative_budget.csv"
SCHEMA_SQL = PROJECT_ROOT / "sql" / "schema.sql"
DASHBOARD_JSON = PROJECT_ROOT / "dashboard" / "data" / "finance360_data.json"

ACTUALS_NUMERIC_COLS = [
    "revenue_from_operations",
    "other_income",
    "cost_of_materials_consumed",
    "purchases_of_stock_in_trade",
    "changes_in_inventories",
    "employee_benefits_expense",
    "depreciation_amortisation",
    "finance_costs",
    "total_expenses",
    "profit_before_tax",
    "profit_after_tax",
    "cash_and_cash_equivalents",
    "inventories",
    "trade_receivables",
    "trade_payables",
    "current_assets",
    "current_liabilities",
    "total_assets",
    "borrowings",
    "lease_liabilities",
    "total_equity",
    "operating_cash_flow",
    "investing_cash_flow",
    "financing_cash_flow",
    "capital_expenditure",
]

BUDGET_NUMERIC_COLS = [
    "budget_revenue",
    "budget_operating_expenses",
    "budget_ebitda",
    "budget_operating_cash_flow",
]

REQUIRED_BUDGET_LABEL = (
    "Illustrative budget assumptions — not actual HUL internal budgets"
)


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names to lowercase snake_case without leading/trailing spaces."""
    cleaned = df.copy()
    cleaned.columns = [
        col.strip().lower().replace(" ", "_").replace("-", "_")
        for col in cleaned.columns
    ]
    return cleaned


def load_and_clean_actuals(csv_path: Path = ACTUALS_CSV) -> pd.DataFrame:
    """Load raw HUL actuals CSV, validate types, and keep missing values as NaN (never 0)."""
    df = pd.read_csv(csv_path)
    df = standardize_column_names(df)

    df["fiscal_year"] = df["fiscal_year"].astype(str).str.strip().str.upper()
    df["period_end_date"] = pd.to_datetime(df["period_end_date"], errors="raise")
    df["unit"] = df["unit"].astype(str).str.strip()

    for col in ACTUALS_NUMERIC_COLS:
        if col not in df.columns:
            raise ValueError(f"Missing required column in actuals dataset: {col}")
        # Preserve missing values as NaN; never coerce NaN to 0 silently.
        df[col] = pd.to_numeric(df[col], errors="raise")

    df = df.sort_values("period_end_date").reset_index(drop=True)
    return df


def load_and_clean_budget(csv_path: Path = BUDGET_CSV) -> pd.DataFrame:
    """Load illustrative budget CSV, enforce clear labelling, and validate numeric types."""
    df = pd.read_csv(csv_path)
    df = standardize_column_names(df)

    df["fiscal_year"] = df["fiscal_year"].astype(str).str.strip().str.upper()
    df["budget_label"] = df["budget_label"].astype(str).str.strip()
    df["unit"] = df["unit"].astype(str).str.strip()

    for col in BUDGET_NUMERIC_COLS:
        if col not in df.columns:
            raise ValueError(f"Missing required column in budget dataset: {col}")
        df[col] = pd.to_numeric(df[col], errors="raise")

    return df.sort_values("fiscal_year").reset_index(drop=True)


def run_data_quality_checks(
    actuals_df: pd.DataFrame, budget_df: pd.DataFrame
) -> dict[str, Any]:
    """Run transparent data quality and financial reconciliation checks."""
    issues: list[str] = []

    # 1. Duplicate period checks
    dup_actuals = actuals_df["fiscal_year"].duplicated().sum()
    dup_budget = budget_df["fiscal_year"].duplicated().sum()
    if dup_actuals > 0:
        issues.append(f"Duplicate fiscal_year rows in actuals: {dup_actuals}")
    if dup_budget > 0:
        issues.append(f"Duplicate fiscal_year rows in budget: {dup_budget}")

    # 2. Unit & reporting basis consistency
    if actuals_df["unit"].nunique() != 1 or actuals_df["unit"].iloc[0] != "INR Crore":
        issues.append(f"Inconsistent units in actuals: {actuals_df['unit'].unique().tolist()}")
    if budget_df["unit"].nunique() != 1 or budget_df["unit"].iloc[0] != "INR Crore":
        issues.append(f"Inconsistent units in budget: {budget_df['unit'].unique().tolist()}")
    if actuals_df["reporting_basis"].nunique() != 1:
        issues.append("Mixed reporting bases detected (Standalone/Consolidated mismatch).")

    # 3. Illustrative budget labelling check
    invalid_labels = budget_df[budget_df["budget_label"] != REQUIRED_BUDGET_LABEL]
    if not invalid_labels.empty:
        issues.append("Illustrative budget rows missing mandatory disclaimer label.")

    # 4. Missing-value transparency report (never silently filled with zero)
    missing_actuals = {
        col: int(cnt)
        for col, cnt in actuals_df[ACTUALS_NUMERIC_COLS].isna().sum().items()
        if cnt > 0
    }
    missing_budget = {
        col: int(cnt)
        for col, cnt in budget_df[BUDGET_NUMERIC_COLS].isna().sum().items()
        if cnt > 0
    }

    # 5. Period alignment: every budget fiscal year must exist in actuals
    unmatched_budget_years = sorted(
        set(budget_df["fiscal_year"]) - set(actuals_df["fiscal_year"])
    )
    if unmatched_budget_years:
        issues.append(f"Budget years not found in actuals: {unmatched_budget_years}")

    # 6. Accounting sanity & reconciliation checks
    for _, row in actuals_df.iterrows():
        fy = row["fiscal_year"]
        if row["revenue_from_operations"] <= 0:
            issues.append(f"{fy}: Non-positive revenue_from_operations.")
        if row["total_assets"] < row["total_equity"]:
            issues.append(f"{fy}: Total assets lower than total equity.")
        if row["current_assets"] < row["inventories"]:
            issues.append(f"{fy}: Current assets lower than inventories.")
        if row["profit_after_tax"] > row["profit_before_tax"]:
            issues.append(f"{fy}: PAT exceeds PBT (check tax credit/sign).")

        # Budget internal consistency check (only if year is in budget)
        b_match = budget_df[budget_df["fiscal_year"] == fy]
        if not b_match.empty:
            b_row = b_match.iloc[0]
            expected_ebitda = b_row["budget_revenue"] - b_row["budget_operating_expenses"]
            if abs(expected_ebitda - b_row["budget_ebitda"]) > 1.0:
                issues.append(
                    f"{fy}: Illustrative budget EBITDA ({b_row['budget_ebitda']}) "
                    f"does not match Revenue - OpEx ({expected_ebitda})."
                )

    return {
        "passed": len(issues) == 0,
        "actuals_row_count": len(actuals_df),
        "budget_row_count": len(budget_df),
        "fiscal_years": actuals_df["fiscal_year"].tolist(),
        "missing_actuals": missing_actuals,
        "missing_budget": missing_budget,
        "issues": issues,
    }


def load_into_postgresql(
    actuals_df: pd.DataFrame,
    budget_df: pd.DataFrame,
    database_url: str,
    schema_path: Path = SCHEMA_SQL,
) -> None:
    """Create tables from schema.sql and load verified actuals & budget into PostgreSQL."""
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError(
            "psycopg is not installed. Run `pip install psycopg[binary]` to load PostgreSQL."
        ) from exc

    schema_sql = schema_path.read_text(encoding="utf-8")

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(schema_sql)

            # 1. Insert reporting_periods
            period_rows = [
                (
                    row["fiscal_year"],
                    row["period_end_date"].date(),
                    row["reporting_basis"],
                    row["unit"],
                    row["source_document"],
                    row["source_url"],
                )
                for _, row in actuals_df.iterrows()
            ]
            cur.executemany(
                """
                INSERT INTO reporting_periods (
                    fiscal_year, period_end_date, reporting_basis, unit, source_document, source_url
                ) VALUES (%s, %s, %s, %s, %s, %s)
                """,
                period_rows,
            )

            # 2. Insert financial_actuals
            actual_cols = ["fiscal_year"] + ACTUALS_NUMERIC_COLS
            placeholders = ", ".join(["%s"] * len(actual_cols))
            col_list = ", ".join(actual_cols)
            actual_rows = [
                tuple(None if pd.isna(row[c]) else row[c] for c in actual_cols)
                for _, row in actuals_df.iterrows()
            ]
            cur.executemany(
                f"INSERT INTO financial_actuals ({col_list}) VALUES ({placeholders})",
                actual_rows,
            )

            # 3. Insert illustrative_budgets
            budget_cols = [
                "fiscal_year",
                "budget_label",
                "unit",
                "budget_revenue",
                "budget_operating_expenses",
                "budget_ebitda",
                "budget_operating_cash_flow",
                "assumption_notes",
            ]
            b_placeholders = ", ".join(["%s"] * len(budget_cols))
            b_col_list = ", ".join(budget_cols)
            budget_rows = [
                tuple(None if pd.isna(row[c]) else row[c] for c in budget_cols)
                for _, row in budget_df.iterrows()
            ]
            cur.executemany(
                f"INSERT INTO illustrative_budgets ({b_col_list}) VALUES ({b_placeholders})",
                budget_rows,
            )
        conn.commit()


def _clean_record(record: dict[str, Any]) -> dict[str, Any]:
    """Convert pandas/numpy NaN and Timestamp values into JSON-safe native Python types."""
    out: dict[str, Any] = {}
    for k, v in record.items():
        if pd.isna(v):
            out[k] = None
        elif isinstance(v, pd.Timestamp):
            out[k] = v.strftime("%Y-%m-%d")
        elif hasattr(v, "item"):
            out[k] = v.item()
        else:
            out[k] = v
    return out


def export_dashboard_data(
    actuals_df: pd.DataFrame,
    budget_df: pd.DataFrame,
    dq_report: dict[str, Any],
    output_path: Path = DASHBOARD_JSON,
) -> Path:
    """Export validated financial KPIs, budget variance, scenarios, and alerts to JSON for the web dashboard."""
    from src.alerts import evaluate_early_warnings
    from src.metrics import (
        compute_budget_variance,
        compute_financial_metrics,
        run_scenario_analysis,
    )

    metrics_df = compute_financial_metrics(actuals_df)
    variance_df = compute_budget_variance(metrics_df, budget_df)
    scenario_df = run_scenario_analysis(metrics_df)
    alerts = evaluate_early_warnings(metrics_df, variance_df)

    fy21 = metrics_df.loc[metrics_df["fiscal_year"] == "FY21"].iloc[0]
    fy25 = metrics_df.loc[metrics_df["fiscal_year"] == "FY25"].iloc[0]
    cagr_pct = round(
        ((float(fy25["revenue_from_operations"]) / float(fy21["revenue_from_operations"])) ** 0.25 - 1.0)
        * 100.0,
        2,
    )

    payload = {
        "metadata": {
            "project": "Finance360 — HUL Financial Performance, Cash Flow & Working Capital Analytics",
            "company": "Hindustan Unilever Limited (HUL)",
            "reporting_basis": "Consolidated Ind AS",
            "unit": "INR Crore",
            "period_covered": "FY21–FY25 (Ended 31st March)",
            "fy26_comparability_note": (
                "FY26 is excluded from the 5-year series due to the demerger of HUL's Ice Cream business "
                "into Kwality Wall's (India) Limited (Ind AS 105 Discontinued Operations)."
            ),
            "disclaimer": (
                "Independent educational analysis using publicly reported HUL financial information. "
                "Illustrative budgets and scenario outputs are not actual HUL internal management data."
            ),
            "payable_days_proxy_note": (
                "Credit purchases are not separately disclosed in HUL Annual Reports; "
                "COGS is used as a documented proxy in Payable Days = Average Trade Payables / COGS × 365."
            ),
            "source_url": "https://www.hul.co.in/investors/annual-reports-and-performance-highlights/annual-reports/",
        },
        "summary_fy25": {
            "fiscal_year": "FY25",
            "revenue_from_operations": float(fy25["revenue_from_operations"]),
            "revenue_growth_pct": float(fy25["revenue_growth_pct"]),
            "revenue_cagr_fy21_fy25_pct": cagr_pct,
            "ebitda": float(fy25["ebitda"]),
            "ebitda_margin_pct": float(fy25["ebitda_margin_pct"]),
            "profit_after_tax": float(fy25["profit_after_tax"]),
            "net_profit_margin_pct": float(fy25["net_profit_margin_pct"]),
            "operating_cash_flow": float(fy25["operating_cash_flow"]),
            "ocf_growth_pct": float(fy25["ocf_growth_pct"]),
            "free_cash_flow": float(fy25["free_cash_flow"]),
            "fcf_margin_pct": float(fy25["fcf_margin_pct"]),
            "ocf_to_pat_ratio": float(fy25["ocf_to_pat_ratio"]),
            "ocf_to_ebitda_ratio": float(fy25["ocf_to_ebitda_ratio"]),
            "current_ratio": float(fy25["current_ratio"]),
            "quick_ratio": float(fy25["quick_ratio"]),
            "inventory_days": float(fy25["inventory_days"]),
            "receivable_days": float(fy25["receivable_days"]),
            "payable_days": float(fy25["payable_days"]),
            "cash_conversion_cycle_days": float(fy25["cash_conversion_cycle_days"]),
        },
        "scenario_base_inputs": {
            "base_year": "FY25",
            "base_revenue": float(fy25["revenue_from_operations"]),
            "base_ebitda_margin_pct": float(fy25["ebitda_margin_pct"]),
            "base_ocf_to_ebitda": round(float(fy25["operating_cash_flow"]) / float(fy25["ebitda"]), 4),
            "base_capex_ratio": round(float(fy25["capital_expenditure"]) / float(fy25["revenue_from_operations"]), 4),
        },
        "historical": [_clean_record(r) for r in metrics_df.to_dict(orient="records")],
        "budget_variance": [_clean_record(r) for r in variance_df.to_dict(orient="records")],
        "scenarios": [_clean_record(r) for r in scenario_df.to_dict(orient="records")],
        "alerts": [asdict(a) for a in alerts],
        "data_quality": dq_report,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Finance360 ETL & Validation Pipeline")
    parser.add_argument(
        "--load-db",
        action="store_true",
        help="Load validated datasets into PostgreSQL using DATABASE_URL env var.",
    )
    parser.add_argument(
        "--export-dashboard",
        action="store_true",
        help="Export validated JSON data to dashboard/data/finance360_data.json.",
    )
    args = parser.parse_args()

    actuals_df = load_and_clean_actuals()
    budget_df = load_and_clean_budget()
    report = run_data_quality_checks(actuals_df, budget_df)

    print("=== Finance360 Data Quality Report ===")
    print(f"Actuals rows : {report['actuals_row_count']} ({', '.join(report['fiscal_years'])})")
    print(f"Budget rows  : {report['budget_row_count']}")
    print(f"Missing cols : actuals={report['missing_actuals']}, budget={report['missing_budget']}")
    print(f"Checks passed: {report['passed']}")

    if not report["passed"]:
        for issue in report["issues"]:
            print(f"  [FAIL] {issue}")
        raise SystemExit(1)

    if args.export_dashboard:
        out_path = export_dashboard_data(actuals_df, budget_df, report)
        print(f"Dashboard JSON exported to: {out_path}")

    if args.load_db:
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            raise SystemExit(
                "DATABASE_URL environment variable is not set. "
                "Example: postgresql://postgres@localhost:5432/finance360"
            )
        load_into_postgresql(actuals_df, budget_df, database_url)
        print("PostgreSQL load completed successfully.")


if __name__ == "__main__":
    main()
