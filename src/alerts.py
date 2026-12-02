"""
Finance360 — Rule-Based Financial Early Warning System.

Monitors five core management risk indicators using documented historical
comparison rules and clearly labelled analytical assumptions:
  1. Revenue increases while Operating Cash Flow declines (Actual)
  2. Receivable days deteriorate YoY (Actual)
  3. Inventory days deteriorate YoY (Actual)
  4. Operating expenses exceed Illustrative Budget (Illustrative Budget Variance)
  5. Current ratio or Cash Conversion Cycle deteriorates YoY (Actual)

NOTE: Alerts are early-warning monitoring signals for management investigation —
NOT predictions of insolvency or proof of fraud.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd

from src.metrics import compute_budget_variance, compute_financial_metrics
from src.pipeline import load_and_clean_actuals, load_and_clean_budget


# Documented analytical monitoring thresholds (clearly labelled assumptions)
THRESHOLDS = {
    "ocf_drop_high_pct": -15.0,           # HIGH if OCF falls >= 15% while revenue rises
    "receivable_days_warn": 1.0,          # MEDIUM if DSO worsens > +1.0 day YoY
    "receivable_days_high": 3.0,          # HIGH if DSO worsens >= +3.0 days YoY
    "inventory_days_warn": 1.5,           # MEDIUM if DIO worsens > +1.5 days YoY
    "inventory_days_high": 4.0,           # HIGH if DIO worsens >= +4.0 days YoY
    "budget_opex_overrun_warn_pct": 0.0,  # MEDIUM if Actual OpEx > Illustrative Budget
    "budget_opex_overrun_high_pct": 3.0,  # HIGH if Actual OpEx exceeds Budget by >= 3%
    "current_ratio_drop_warn": -0.15,     # MEDIUM if Current Ratio drops >= 0.15x YoY
    "current_ratio_drop_high": -0.30,     # HIGH if Current Ratio drops >= 0.30x YoY
    "ccc_worsen_warn_days": 3.0,          # MEDIUM if CCC lengthens (worsens) >= +3 days YoY
    "ccc_worsen_high_days": 7.0,          # HIGH if CCC lengthens (worsens) >= +7 days YoY
}


@dataclass
class FinancialAlert:
    fiscal_year: str
    indicator: str
    category: str
    current_value: str
    previous_comparable_value: str
    change: str
    severity: str
    explanation: str
    suggested_investigation: str


def evaluate_early_warnings(
    metrics_df: pd.DataFrame,
    variance_df: pd.DataFrame,
    target_year: str | None = None,
) -> list[FinancialAlert]:
    """
    Evaluate all five rule-based financial early warning indicators.
    Defaults to the latest fiscal year in metrics_df when target_year is None.
    """
    df = metrics_df.sort_values("period_end_date").reset_index(drop=True)
    if len(df) < 2:
        raise ValueError("At least two reporting periods are required for YoY monitoring.")

    if target_year is None:
        idx = len(df) - 1
    else:
        matches = df.index[df["fiscal_year"] == target_year].tolist()
        if not matches or matches[0] == 0:
            raise ValueError(
                f"Target year '{target_year}' not found or lacks a prior comparative year."
            )
        idx = matches[0]

    curr = df.iloc[idx]
    prev = df.iloc[idx - 1]
    fy = str(curr["fiscal_year"])
    prev_fy = str(prev["fiscal_year"])

    alerts: list[FinancialAlert] = []

    # -------------------------------------------------------------------------
    # Indicator 1: Revenue increases while Operating Cash Flow declines
    # -------------------------------------------------------------------------
    rev_growth = float(curr["revenue_growth_pct"])
    ocf_growth = float(curr["ocf_growth_pct"])
    if rev_growth > 0 and ocf_growth < 0:
        sev = "HIGH" if ocf_growth <= THRESHOLDS["ocf_drop_high_pct"] else "MEDIUM"
        alerts.append(
            FinancialAlert(
                fiscal_year=fy,
                indicator="Revenue vs. Operating Cash Flow Divergence",
                category="Actual Financial Deterioration",
                current_value=f"Rev ₹{curr['revenue_from_operations']:,.0f} Cr | OCF ₹{curr['operating_cash_flow']:,.0f} Cr",
                previous_comparable_value=f"{prev_fy}: Rev ₹{prev['revenue_from_operations']:,.0f} Cr | OCF ₹{prev['operating_cash_flow']:,.0f} Cr",
                change=f"Rev {rev_growth:+.2f}% vs. OCF {ocf_growth:+.2f}%",
                severity=sev,
                explanation=(
                    f"Reported revenue rose {rev_growth:+.2f}% YoY while operating cash flow fell "
                    f"{ocf_growth:+.2f}%, lowering OCF/PAT conversion from {prev['ocf_to_pat_ratio']:.2f}x "
                    f"to {curr['ocf_to_pat_ratio']:.2f}x."
                ),
                suggested_investigation=(
                    "Reconcile indirect cash flow working-capital adjustments (trade receivables "
                    "and inventory build-up), timing of direct tax payments, and channel credit terms."
                ),
            )
        )

    # -------------------------------------------------------------------------
    # Indicator 2: Receivable Days (DSO) deteriorate YoY
    # -------------------------------------------------------------------------
    if pd.notna(curr["receivable_days"]) and pd.notna(prev["receivable_days"]):
        dso_change = round(float(curr["receivable_days"] - prev["receivable_days"]), 1)
        if dso_change > THRESHOLDS["receivable_days_warn"]:
            sev = "HIGH" if dso_change >= THRESHOLDS["receivable_days_high"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    fiscal_year=fy,
                    indicator="Receivable Days (DSO) Deterioration",
                    category="Possible Business Risk Requiring Investigation",
                    current_value=f"{curr['receivable_days']:.1f} days",
                    previous_comparable_value=f"{prev_fy}: {prev['receivable_days']:.1f} days",
                    change=f"{dso_change:+.1f} days",
                    severity=sev,
                    explanation=(
                        f"Average receivable collection period lengthened by {dso_change:+.1f} days "
                        f"as closing trade receivables rose from ₹{prev['trade_receivables']:,.0f} Cr "
                        f"to ₹{curr['trade_receivables']:,.0f} Cr."
                    ),
                    suggested_investigation=(
                        "Review customer aging buckets, modern-trade / quick-commerce credit terms, "
                        "and year-end distributor billing concentration."
                    ),
                )
            )

    # -------------------------------------------------------------------------
    # Indicator 3: Inventory Days (DIO) deteriorate YoY
    # -------------------------------------------------------------------------
    if pd.notna(curr["inventory_days"]) and pd.notna(prev["inventory_days"]):
        dio_change = round(float(curr["inventory_days"] - prev["inventory_days"]), 1)
        if dio_change > THRESHOLDS["inventory_days_warn"]:
            sev = "HIGH" if dio_change >= THRESHOLDS["inventory_days_high"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    fiscal_year=fy,
                    indicator="Inventory Days (DIO) Deterioration",
                    category="Possible Business Risk Requiring Investigation",
                    current_value=f"{curr['inventory_days']:.1f} days",
                    previous_comparable_value=f"{prev_fy}: {prev['inventory_days']:.1f} days",
                    change=f"{dio_change:+.1f} days",
                    severity=sev,
                    explanation=(
                        f"Average inventory holding period increased by {dio_change:+.1f} days "
                        f"(closing inventory ₹{prev['inventories']:,.0f} Cr → ₹{curr['inventories']:,.0f} Cr)."
                    ),
                    suggested_investigation=(
                        "Audit slow-moving SKUs, raw material pre-buying vs. demand slowdown, "
                        "and finished-goods buffer levels across key categories."
                    ),
                )
            )
        elif curr["inventories"] > prev["inventories"] * 1.08:
            # Closing inventory surge signal even when 2-point average DIO stays stable
            inv_pct = (curr["inventories"] - prev["inventories"]) / prev["inventories"] * 100
            alerts.append(
                FinancialAlert(
                    fiscal_year=fy,
                    indicator="Closing Inventory Surge (Watchlist)",
                    category="Possible Business Risk Requiring Investigation",
                    current_value=f"₹{curr['inventories']:,.0f} Cr (Avg DIO {curr['inventory_days']:.1f}d)",
                    previous_comparable_value=f"{prev_fy}: ₹{prev['inventories']:,.0f} Cr (Avg DIO {prev['inventory_days']:.1f}d)",
                    change=f"+{inv_pct:.1f}% closing balance",
                    severity="LOW",
                    explanation=(
                        f"While average DIO remained stable ({dio_change:+.1f}d), closing inventory "
                        f"grew +{inv_pct:.1f}% vs. revenue growth of {rev_growth:+.2f}%, absorbing operating cash."
                    ),
                    suggested_investigation=(
                        "Verify whether closing inventory build-up is seasonal pre-stocking, "
                        "commodity price inflation, or softer off-take in Q4."
                    ),
                )
            )

    # -------------------------------------------------------------------------
    # Indicator 4: Operating Expenses exceed Illustrative Budget
    # -------------------------------------------------------------------------
    b_match = variance_df[variance_df["fiscal_year"] == fy]
    if not b_match.empty:
        b_row = b_match.iloc[0]
        opex_var_pct = float(b_row["opex_var_pct"])
        opex_var_abs = float(b_row["opex_var_abs"])
        if opex_var_pct > THRESHOLDS["budget_opex_overrun_warn_pct"]:
            sev = (
                "HIGH"
                if opex_var_pct >= THRESHOLDS["budget_opex_overrun_high_pct"]
                else "MEDIUM"
            )
            alerts.append(
                FinancialAlert(
                    fiscal_year=fy,
                    indicator="Operating Expenses Exceed Illustrative Budget",
                    category="Illustrative Budget Variance",
                    current_value=f"₹{b_row['operating_expenses']:,.0f} Cr",
                    previous_comparable_value=f"Illustrative Budget: ₹{b_row['budget_operating_expenses']:,.0f} Cr",
                    change=f"+₹{opex_var_abs:,.0f} Cr ({opex_var_pct:+.2f}%)",
                    severity=sev,
                    explanation=(
                        f"Actual operating expenses exceeded illustrative budget assumptions by "
                        f"₹{opex_var_abs:,.0f} Cr ({opex_var_pct:+.2f}%). Note: benchmark is an "
                        "illustrative FP&A assumption, not HUL's internal budget."
                    ),
                    suggested_investigation=(
                        "Decompose cost variance into input material inflation, traded-goods mix, "
                        "and advertising/promotional spend."
                    ),
                )
            )
        elif b_row["revenue_var_abs"] < 0 or b_row["ocf_var_abs"] < 0:
            # Surface unfavourable revenue/OCF budget variance if OpEx stayed within budget
            alerts.append(
                FinancialAlert(
                    fiscal_year=fy,
                    indicator="Revenue / OCF Below Illustrative Budget",
                    category="Illustrative Budget Variance",
                    current_value=f"Rev ₹{b_row['revenue_from_operations']:,.0f} Cr | OCF ₹{b_row['operating_cash_flow']:,.0f} Cr",
                    previous_comparable_value=f"Budget: Rev ₹{b_row['budget_revenue']:,.0f} Cr | OCF ₹{b_row['budget_operating_cash_flow']:,.0f} Cr",
                    change=f"Rev {b_row['revenue_var_pct']:+.2f}% | OCF {b_row['ocf_var_pct']:+.2f}%",
                    severity="MEDIUM",
                    explanation=(
                        "Operating expenses stayed below the illustrative budget, but actual revenue "
                        f"({b_row['revenue_var_pct']:+.2f}%) and operating cash flow "
                        f"({b_row['ocf_var_pct']:+.2f}%) missed illustrative targets."
                    ),
                    suggested_investigation=(
                        "Review volume vs. price-mix shortfall and working-capital drag on OCF "
                        "relative to planning assumptions."
                    ),
                )
            )

    # -------------------------------------------------------------------------
    # Indicator 5: Current Ratio or Cash Conversion Cycle deteriorates YoY
    # -------------------------------------------------------------------------
    cr_change = round(float(curr["current_ratio"] - prev["current_ratio"]), 2)
    ccc_change = (
        round(
            float(
                curr["cash_conversion_cycle_days"] - prev["cash_conversion_cycle_days"]
            ),
            1,
        )
        if pd.notna(curr["cash_conversion_cycle_days"])
        and pd.notna(prev["cash_conversion_cycle_days"])
        else None
    )

    if cr_change <= THRESHOLDS["current_ratio_drop_warn"]:
        sev = "HIGH" if cr_change <= THRESHOLDS["current_ratio_drop_high"] else "MEDIUM"
        alerts.append(
            FinancialAlert(
                fiscal_year=fy,
                indicator="Current Ratio Compression",
                category="Actual Financial Deterioration",
                current_value=f"{curr['current_ratio']:.2f}x",
                previous_comparable_value=f"{prev_fy}: {prev['current_ratio']:.2f}x",
                change=f"{cr_change:+.2f}x",
                severity=sev,
                explanation=(
                    f"Current ratio declined from {prev['current_ratio']:.2f}x to {curr['current_ratio']:.2f}x "
                    f"as current liabilities expanded +{((curr['current_liabilities'] - prev['current_liabilities']) / prev['current_liabilities'] * 100):.1f}% "
                    f"(₹{prev['current_liabilities']:,.0f} Cr → ₹{curr['current_liabilities']:,.0f} Cr) faster than current assets."
                ),
                suggested_investigation=(
                    "Inspect the breakdown of current liabilities (trade payables, unpaid dividends, "
                    "current lease obligations, and short-term provisions) to confirm whether "
                    "liquidity buffer remains comfortable."
                ),
            )
        )

    if ccc_change is not None and ccc_change >= THRESHOLDS["ccc_worsen_warn_days"]:
        sev = "HIGH" if ccc_change >= THRESHOLDS["ccc_worsen_high_days"] else "MEDIUM"
        alerts.append(
            FinancialAlert(
                fiscal_year=fy,
                indicator="Cash Conversion Cycle Lengthening",
                category="Actual Financial Deterioration",
                current_value=f"{curr['cash_conversion_cycle_days']:.1f} days",
                previous_comparable_value=f"{prev_fy}: {prev['cash_conversion_cycle_days']:.1f} days",
                change=f"{ccc_change:+.1f} days",
                severity=sev,
                explanation=(
                    f"Cash conversion cycle lengthened (worsened) by {ccc_change:+.1f} days YoY."
                ),
                suggested_investigation=(
                    "Identify whether higher receivable/inventory days or faster supplier payments "
                    "drove the working-capital cycle stretch."
                ),
            )
        )

    return alerts


def alerts_to_dataframe(alerts: list[FinancialAlert]) -> pd.DataFrame:
    """Convert FinancialAlert list to a clean DataFrame for reporting or Power BI export."""
    if not alerts:
        return pd.DataFrame(
            columns=[
                "fiscal_year",
                "indicator",
                "category",
                "current_value",
                "previous_comparable_value",
                "change",
                "severity",
                "explanation",
                "suggested_investigation",
            ]
        )
    return pd.DataFrame([asdict(a) for a in alerts])


def main() -> None:
    actuals_df = load_and_clean_actuals()
    budget_df = load_and_clean_budget()
    metrics_df = compute_financial_metrics(actuals_df)
    variance_df = compute_budget_variance(metrics_df, budget_df)

    print("=== Finance360 Financial Early Warning Report (FY25 vs. FY24) ===")
    print("Disclaimer: Monitoring signals for management review — not insolvency/fraud predictions.\n")
    alerts = evaluate_early_warnings(metrics_df, variance_df)
    for i, alert in enumerate(alerts, start=1):
        print(f"[{i}] [{alert.severity}] {alert.indicator} ({alert.category})")
        print(f"    Current  : {alert.current_value}")
        print(f"    Compare  : {alert.previous_comparable_value}")
        print(f"    Change   : {alert.change}")
        print(f"    Why      : {alert.explanation}")
        print(f"    Next Step: {alert.suggested_investigation}\n")


if __name__ == "__main__":
    main()
