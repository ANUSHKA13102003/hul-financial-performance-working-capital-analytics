"""
Finance360 — Explainable Rule-Based Financial Early Warning Framework.

Monitors transparent, configurable management investigation signals:
  1. Revenue increases while Operating Cash Flow declines (Actual)
  2. Operating expenses grow faster than revenue (Actual)
  3. Receivable days (DSO) lengthen YoY (Actual)
  4. Inventory days (DIO) lengthen or closing inventory surges vs. revenue (Actual)
  5. Current ratio or Cash Conversion Cycle deteriorates YoY (Actual)
  6. Actual revenue / OpEx / OCF deviates from Illustrative Budget (Illustrative)

NOTE: These are investigation signals for management review — NOT predictions of
insolvency or proof of causation/fraud. Alerts are NEVER generated from missing data.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd

from src.metrics import compute_budget_variance, compute_financial_metrics
from src.pipeline import load_and_clean_actuals, load_and_clean_budget


# Transparent, configurable monitoring thresholds (documented analytical assumptions)
THRESHOLDS = {
    "ocf_drop_high_pct": -15.0,           # HIGH if OCF falls <= -15% while revenue rises
    "exp_spread_warn_pct": 0.0,           # MEDIUM if Expense Growth > Revenue Growth (spread < 0%)
    "exp_spread_high_pct": -1.5,          # HIGH if Expense Growth exceeds Revenue Growth by >= 1.5%
    "receivable_days_warn": 1.0,          # MEDIUM if DSO worsens > +1.0 day YoY
    "receivable_days_high": 3.0,          # HIGH if DSO worsens >= +3.0 days YoY
    "inventory_days_warn": 1.5,           # MEDIUM if DIO worsens > +1.5 days YoY
    "inventory_days_high": 4.0,           # HIGH if DIO worsens >= +4.0 days YoY
    "closing_inv_surge_pct": 8.0,         # LOW watchlist if closing inventory grows > +8% YoY
    "budget_opex_overrun_warn_pct": 0.0,  # MEDIUM if Actual OpEx > Illustrative Budget
    "budget_opex_overrun_high_pct": 3.0,  # HIGH if Actual OpEx exceeds Budget by >= 3%
    "current_ratio_drop_warn": -0.15,     # MEDIUM if Current Ratio drops <= -0.15x YoY
    "current_ratio_drop_high": -0.30,     # HIGH if Current Ratio drops <= -0.30x YoY
    "ccc_worsen_warn_days": 3.0,          # MEDIUM if CCC lengthens >= +3.0 days YoY
    "ccc_worsen_high_days": 7.0,          # HIGH if CCC lengthens >= +7.0 days YoY
}


@dataclass
class FinancialAlert:
    alert_title: str
    metric: str
    category: str
    source_period: str
    current_value: str
    previous_value: str
    change: str
    threshold: str
    severity: str
    business_interpretation: str
    suggested_investigation: str

    @property
    def indicator(self) -> str:
        """Backwards-compatible alias for alert_title."""
        return self.alert_title

    @property
    def fiscal_year(self) -> str:
        """Backwards-compatible alias for source_period."""
        return self.source_period


def evaluate_early_warnings(
    metrics_df: pd.DataFrame,
    variance_df: pd.DataFrame,
    target_year: str | None = None,
    thresholds: dict[str, float] | None = None,
) -> list[FinancialAlert]:
    """
    Evaluate explainable rule-based financial early warning indicators.
    Never generates alerts when required current or comparative values are missing (NaN).
    """
    cfg = {**THRESHOLDS, **(thresholds or {})}
    df = metrics_df.sort_values("period_end_date").reset_index(drop=True)
    if len(df) < 2:
        return []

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
    period_label = f"{fy} vs. {prev_fy}"

    alerts: list[FinancialAlert] = []

    # -------------------------------------------------------------------------
    # 1. Revenue increases while Operating Cash Flow declines (Actual)
    # -------------------------------------------------------------------------
    if pd.notna(curr.get("revenue_growth_pct")) and pd.notna(curr.get("ocf_growth_pct")):
        rev_growth = float(curr["revenue_growth_pct"])
        ocf_growth = float(curr["ocf_growth_pct"])
        if rev_growth > 0 and ocf_growth < 0:
            sev = "HIGH" if ocf_growth <= cfg["ocf_drop_high_pct"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    alert_title="Revenue vs. Operating Cash Flow Divergence",
                    metric="Operating Cash Flow Growth vs. Revenue Growth",
                    category="Actual Financial Deterioration",
                    source_period=period_label,
                    current_value=f"Rev ₹{curr['revenue_from_operations']:,.0f} Cr | OCF ₹{curr['operating_cash_flow']:,.0f} Cr",
                    previous_value=f"{prev_fy}: Rev ₹{prev['revenue_from_operations']:,.0f} Cr | OCF ₹{prev['operating_cash_flow']:,.0f} Cr",
                    change=f"Rev {rev_growth:+.2f}% vs. OCF {ocf_growth:+.2f}%",
                    threshold=f"Rev Growth > 0% & OCF Growth < 0% (HIGH if OCF <= {cfg['ocf_drop_high_pct']:.0f}%)",
                    severity=sev,
                    business_interpretation=(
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
    # 2. Operating Expenses grow faster than Revenue (Negative Operating Leverage)
    # -------------------------------------------------------------------------
    if pd.notna(curr.get("rev_vs_exp_growth_spread_pct")):
        spread = float(curr["rev_vs_exp_growth_spread_pct"])
        if spread < cfg["exp_spread_warn_pct"]:
            sev = "HIGH" if spread <= cfg["exp_spread_high_pct"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    alert_title="Expenses Growing Faster Than Revenue",
                    metric="Revenue Growth − Expense Growth Spread",
                    category="Actual Financial Deterioration",
                    source_period=period_label,
                    current_value=f"Rev {curr['revenue_growth_pct']:+.2f}% | Exp {curr['expense_growth_pct']:+.2f}%",
                    previous_value=f"{prev_fy} EBITDA Margin: {prev['ebitda_margin_pct']:.2f}%",
                    change=f"Spread {spread:+.2f}% (EBITDA Margin {(curr['ebitda_margin_pct'] - prev['ebitda_margin_pct'])*100:+.0f} bps)",
                    threshold=f"Growth spread < {cfg['exp_spread_warn_pct']:.1f}% (HIGH if <= {cfg['exp_spread_high_pct']:.1f}%)",
                    severity=sev,
                    business_interpretation=(
                        f"Total expenses grew {curr['expense_growth_pct']:+.2f}% vs. revenue growth of "
                        f"{curr['revenue_growth_pct']:+.2f}%, compressing Derived EBITDA Margin to "
                        f"{curr['ebitda_margin_pct']:.2f}%."
                    ),
                    suggested_investigation=(
                        "Break down expense inflation across raw materials, purchases of stock-in-trade, "
                        "employee benefits, and depreciation from recent CapEx."
                    ),
                )
            )

    # -------------------------------------------------------------------------
    # 3. Receivable Days (DSO) deteriorate YoY
    # -------------------------------------------------------------------------
    if pd.notna(curr.get("receivable_days")) and pd.notna(prev.get("receivable_days")):
        dso_change = round(float(curr["receivable_days"] - prev["receivable_days"]), 1)
        if dso_change > cfg["receivable_days_warn"]:
            sev = "HIGH" if dso_change >= cfg["receivable_days_high"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    alert_title="Receivable Days (DSO) Deterioration",
                    metric="Receivable Days (2-Point Average)",
                    category="Possible Business Risk Requiring Investigation",
                    source_period=period_label,
                    current_value=f"{curr['receivable_days']:.1f} days",
                    previous_value=f"{prev_fy}: {prev['receivable_days']:.1f} days",
                    change=f"{dso_change:+.1f} days",
                    threshold=f"YoY DSO increase > +{cfg['receivable_days_warn']:.1f}d (HIGH if >= +{cfg['receivable_days_high']:.1f}d)",
                    severity=sev,
                    business_interpretation=(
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
    # 4. Inventory Days (DIO) deteriorate or Closing Inventory surges
    # -------------------------------------------------------------------------
    if pd.notna(curr.get("inventory_days")) and pd.notna(prev.get("inventory_days")):
        dio_change = round(float(curr["inventory_days"] - prev["inventory_days"]), 1)
        if dio_change > cfg["inventory_days_warn"]:
            sev = "HIGH" if dio_change >= cfg["inventory_days_high"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    alert_title="Inventory Days (DIO) Deterioration",
                    metric="Inventory Days (2-Point Average)",
                    category="Possible Business Risk Requiring Investigation",
                    source_period=period_label,
                    current_value=f"{curr['inventory_days']:.1f} days",
                    previous_value=f"{prev_fy}: {prev['inventory_days']:.1f} days",
                    change=f"{dio_change:+.1f} days",
                    threshold=f"YoY DIO increase > +{cfg['inventory_days_warn']:.1f}d (HIGH if >= +{cfg['inventory_days_high']:.1f}d)",
                    severity=sev,
                    business_interpretation=(
                        f"Average inventory holding period increased by {dio_change:+.1f} days "
                        f"(closing inventory ₹{prev['inventories']:,.0f} Cr → ₹{curr['inventories']:,.0f} Cr)."
                    ),
                    suggested_investigation=(
                        "Audit slow-moving SKUs, raw material pre-buying vs. demand slowdown, "
                        "and finished-goods buffer levels across key categories."
                    ),
                )
            )
        elif (
            pd.notna(curr.get("inventories"))
            and pd.notna(prev.get("inventories"))
            and prev["inventories"] > 0
        ):
            inv_pct = (curr["inventories"] - prev["inventories"]) / prev["inventories"] * 100
            if inv_pct > cfg["closing_inv_surge_pct"]:
                alerts.append(
                    FinancialAlert(
                        alert_title="Closing Inventory Surge (Watchlist)",
                        metric="Closing Inventories YoY %",
                        category="Possible Business Risk Requiring Investigation",
                        source_period=period_label,
                        current_value=f"₹{curr['inventories']:,.0f} Cr (Avg DIO {curr['inventory_days']:.1f}d)",
                        previous_value=f"{prev_fy}: ₹{prev['inventories']:,.0f} Cr (Avg DIO {prev['inventory_days']:.1f}d)",
                        change=f"+{inv_pct:.1f}% closing balance",
                        threshold=f"Closing inventory YoY > +{cfg['closing_inv_surge_pct']:.0f}%",
                        severity="LOW",
                        business_interpretation=(
                            f"While average DIO remained stable ({dio_change:+.1f}d), closing inventory "
                            f"grew +{inv_pct:.1f}% vs. revenue growth of {curr['revenue_growth_pct']:+.2f}%, "
                            "absorbing operating cash."
                        ),
                        suggested_investigation=(
                            "Verify whether closing inventory build-up is seasonal pre-stocking, "
                            "commodity price inflation, or softer Q4 off-take."
                        ),
                    )
                )

    # -------------------------------------------------------------------------
    # 5. Illustrative Budget Variance (Clearly separated from actuals)
    # -------------------------------------------------------------------------
    b_match = variance_df[variance_df["fiscal_year"] == fy]
    if not b_match.empty:
        b_row = b_match.iloc[0]
        if pd.notna(b_row.get("opex_var_pct")) and pd.notna(b_row.get("opex_var_abs")):
            opex_var_pct = float(b_row["opex_var_pct"])
            opex_var_abs = float(b_row["opex_var_abs"])
            if opex_var_pct > cfg["budget_opex_overrun_warn_pct"]:
                sev = "HIGH" if opex_var_pct >= cfg["budget_opex_overrun_high_pct"] else "MEDIUM"
                alerts.append(
                    FinancialAlert(
                        alert_title="Operating Expenses Exceed Illustrative Budget",
                        metric="OpEx Variance vs. Illustrative Budget",
                        category="Illustrative Budget Variance",
                        source_period=f"{fy} vs. Illustrative Budget",
                        current_value=f"₹{b_row['operating_expenses']:,.0f} Cr",
                        previous_value=f"Illustrative Budget: ₹{b_row['budget_operating_expenses']:,.0f} Cr",
                        change=f"+₹{opex_var_abs:,.0f} Cr ({opex_var_pct:+.2f}%)",
                        threshold=f"Actual OpEx > Illustrative Budget (HIGH if >= +{cfg['budget_opex_overrun_high_pct']:.0f}%)",
                        severity=sev,
                        business_interpretation=(
                            f"Actual operating expenses exceeded illustrative budget assumptions by "
                            f"₹{opex_var_abs:,.0f} Cr ({opex_var_pct:+.2f}%). Benchmark is hypothetical, "
                            "not HUL's internal budget."
                        ),
                        suggested_investigation=(
                            "Decompose cost variance into input material inflation, traded-goods mix, "
                            "and advertising/promotional spend."
                        ),
                    )
                )
            elif (
                pd.notna(b_row.get("revenue_var_abs"))
                and pd.notna(b_row.get("ocf_var_abs"))
                and (b_row["revenue_var_abs"] < 0 or b_row["ocf_var_abs"] < 0)
            ):
                alerts.append(
                    FinancialAlert(
                        alert_title="Revenue / OCF Below Illustrative Budget",
                        metric="Revenue & OCF Variance vs. Illustrative Budget",
                        category="Illustrative Budget Variance",
                        source_period=f"{fy} vs. Illustrative Budget",
                        current_value=f"Rev ₹{b_row['revenue_from_operations']:,.0f} Cr | OCF ₹{b_row['operating_cash_flow']:,.0f} Cr",
                        previous_value=f"Budget: Rev ₹{b_row['budget_revenue']:,.0f} Cr | OCF ₹{b_row['budget_operating_cash_flow']:,.0f} Cr",
                        change=f"Rev {b_row['revenue_var_pct']:+.2f}% | OCF {b_row['ocf_var_pct']:+.2f}%",
                        threshold="Actual Revenue or OCF < Illustrative Budget (Hypothetical benchmark)",
                        severity="MEDIUM",
                        business_interpretation=(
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
    # 6. Current Ratio or Cash Conversion Cycle deteriorates YoY
    # -------------------------------------------------------------------------
    if pd.notna(curr.get("current_ratio")) and pd.notna(prev.get("current_ratio")):
        cr_change = round(float(curr["current_ratio"] - prev["current_ratio"]), 2)
        if cr_change <= cfg["current_ratio_drop_warn"]:
            sev = "HIGH" if cr_change <= cfg["current_ratio_drop_high"] else "MEDIUM"
            cl_growth = (
                (curr["current_liabilities"] - prev["current_liabilities"])
                / prev["current_liabilities"]
                * 100
            )
            alerts.append(
                FinancialAlert(
                    alert_title="Current Ratio Compression",
                    metric="Current Ratio (CA / CL)",
                    category="Actual Financial Deterioration",
                    source_period=period_label,
                    current_value=f"{curr['current_ratio']:.2f}x",
                    previous_value=f"{prev_fy}: {prev['current_ratio']:.2f}x",
                    change=f"{cr_change:+.2f}x",
                    threshold=f"YoY Current Ratio change <= {cfg['current_ratio_drop_warn']:.2f}x (HIGH if <= {cfg['current_ratio_drop_high']:.2f}x)",
                    severity=sev,
                    business_interpretation=(
                        f"Current ratio declined from {prev['current_ratio']:.2f}x to {curr['current_ratio']:.2f}x "
                        f"as current liabilities expanded +{cl_growth:.1f}% "
                        f"(₹{prev['current_liabilities']:,.0f} Cr → ₹{curr['current_liabilities']:,.0f} Cr) "
                        "faster than current assets."
                    ),
                    suggested_investigation=(
                        "Inspect the breakdown of current liabilities (trade payables, unpaid dividends, "
                        "current lease obligations, and short-term provisions) to confirm whether "
                        "liquidity buffer remains comfortable."
                    ),
                )
            )

    if pd.notna(curr.get("cash_conversion_cycle_days")) and pd.notna(prev.get("cash_conversion_cycle_days")):
        ccc_change = round(
            float(curr["cash_conversion_cycle_days"] - prev["cash_conversion_cycle_days"]), 1
        )
        if ccc_change >= cfg["ccc_worsen_warn_days"]:
            sev = "HIGH" if ccc_change >= cfg["ccc_worsen_high_days"] else "MEDIUM"
            alerts.append(
                FinancialAlert(
                    alert_title="Cash Conversion Cycle Lengthening",
                    metric="Cash Conversion Cycle (Days)",
                    category="Actual Financial Deterioration",
                    source_period=period_label,
                    current_value=f"{curr['cash_conversion_cycle_days']:.1f} days",
                    previous_value=f"{prev_fy}: {prev['cash_conversion_cycle_days']:.1f} days",
                    change=f"{ccc_change:+.1f} days",
                    threshold=f"YoY CCC increase >= +{cfg['ccc_worsen_warn_days']:.1f}d (HIGH if >= +{cfg['ccc_worsen_high_days']:.1f}d)",
                    severity=sev,
                    business_interpretation=(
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
    """Convert FinancialAlert list to a clean DataFrame for reporting or JSON export."""
    cols = [
        "alert_title",
        "metric",
        "category",
        "source_period",
        "current_value",
        "previous_value",
        "change",
        "threshold",
        "severity",
        "business_interpretation",
        "suggested_investigation",
    ]
    if not alerts:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame([asdict(a) for a in alerts])


def main() -> None:
    actuals_df = load_and_clean_actuals()
    budget_df = load_and_clean_budget()
    metrics_df = compute_financial_metrics(actuals_df)
    variance_df = compute_budget_variance(metrics_df, budget_df)

    print("=== Finance360 Financial Early Warning Report (FY25 vs. FY24) ===")
    print("Disclaimer: Investigation signals for management review — not insolvency/fraud predictions.\n")
    alerts = evaluate_early_warnings(metrics_df, variance_df)
    for i, alert in enumerate(alerts, start=1):
        print(f"[{i}] [{alert.severity}] {alert.alert_title} ({alert.category} | {alert.source_period})")
        print(f"    Metric   : {alert.metric} | Threshold: {alert.threshold}")
        print(f"    Current  : {alert.current_value} | Previous: {alert.previous_value} | Change: {alert.change}")
        print(f"    Why      : {alert.business_interpretation}")
        print(f"    Next Step: {alert.suggested_investigation}\n")


if __name__ == "__main__":
    main()
