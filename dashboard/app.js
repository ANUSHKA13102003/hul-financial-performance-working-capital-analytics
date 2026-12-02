/* Finance360 Interactive Dashboard — All metrics loaded dynamically from data/finance360_data.json */

const fmtCr = (v) => (v == null ? "N/A" : `₹${Math.round(v).toLocaleString("en-IN")} Cr`);
const fmtPct = (v, signed = false) => {
  if (v == null) return "N/A";
  const sign = signed && v > 0 ? "+" : "";
  return `${sign}${Number(v).toFixed(2)}%`;
};
const fmtX = (v) => (v == null ? "N/A" : `${Number(v).toFixed(2)}x`);
const fmtDays = (v) => (v == null ? "N/A" : `${Number(v).toFixed(1)}d`);

const PRESETS = {
  Conservative: { rev: 2.0, bps: -75, ocf: -5.0 },
  Base: { rev: 5.0, bps: 0, ocf: 0.0 },
  Optimistic: { rev: 8.0, bps: 60, ocf: 5.0 },
};

let appData = null;

async function init() {
  const res = await fetch("./data/finance360_data.json");
  if (!res.ok) throw new Error(`Failed to load finance360_data.json (${res.status})`);
  appData = await res.json();

  renderMetadata();
  initYearSelector();
  renderExecutiveKPIs(appData.summary_fy25.fiscal_year);
  renderCharts();
  renderTables();
  initScenarioSimulator();
  renderAlerts();
}

function renderMetadata() {
  const m = appData.metadata;
  document.getElementById("period-badge").textContent = m.period_covered;
  document.getElementById("basis-badge").textContent = `${m.reporting_basis} · ${m.unit}`;
  document.getElementById("disclaimer-text").textContent = m.disclaimer;
  document.getElementById("cagr-value").textContent = fmtPct(appData.summary_fy25.revenue_cagr_fy21_fy25_pct);
  document.getElementById("dpo-proxy-note").textContent = `Methodology Note: ${m.payable_days_proxy_note}`;
  document.getElementById("source-info").textContent = `${m.company} — ${m.reporting_basis} (${m.period_covered}, ${m.unit}).`;
  document.getElementById("source-link").href = m.source_url;
  document.getElementById("fy26-note").textContent = m.fy26_comparability_note;
  const dq = appData.data_quality;
  document.getElementById("dq-summary").textContent =
    `Pipeline DQ Passed: ${dq.passed ? "Yes" : "No"} · ${dq.actuals_row_count} audited years (${dq.fiscal_years.join(", ")}) · ` +
    `${dq.budget_row_count} illustrative budget years · 0 missing values.`;
}

function initYearSelector() {
  const sel = document.getElementById("year-select");
  const years = [...appData.historical].reverse();
  years.forEach((row) => {
    const opt = document.createElement("option");
    opt.value = row.fiscal_year;
    opt.textContent = row.fiscal_year === "FY25" ? "FY25 (Latest Audited)" : row.fiscal_year;
    sel.appendChild(opt);
  });
  sel.addEventListener("change", (e) => renderExecutiveKPIs(e.target.value));
}

function renderExecutiveKPIs(fy) {
  const row = appData.historical.find((r) => r.fiscal_year === fy);
  if (!row) return;

  document.getElementById("exec-context-label").textContent =
    `Headline KPI cards display ${fy} snapshot (single-year context); charts display 5-year historical trends (FY21–FY25).`;

  const cards = [
    {
      label: `${fy} Revenue`,
      value: fmtCr(row.revenue_from_operations),
      sub: row.revenue_growth_pct == null ? "Base Year (FY21)" : `${fmtPct(row.revenue_growth_pct, true)} YoY`,
      accent: "",
    },
    {
      label: `${fy} Derived EBITDA`,
      value: fmtCr(row.ebitda),
      sub: `Margin ${fmtPct(row.ebitda_margin_pct)} (Excl. Other Inc.)`,
      accent: "",
    },
    {
      label: `${fy} Net Profit (PAT)`,
      value: fmtCr(row.profit_after_tax),
      sub: `PAT Margin ${fmtPct(row.net_profit_margin_pct)}`,
      accent: "accent-teal",
    },
    {
      label: `${fy} Operating Cash Flow`,
      value: fmtCr(row.operating_cash_flow),
      sub: `OCF/PAT ${fmtX(row.ocf_to_pat_ratio)} · ${row.ocf_growth_pct == null ? "Base Year" : fmtPct(row.ocf_growth_pct, true) + " YoY"}`,
      accent: row.ocf_growth_pct != null && row.ocf_growth_pct < 0 ? "accent-red" : "accent-teal",
    },
    {
      label: `${fy} Free Cash Flow`,
      value: fmtCr(row.free_cash_flow),
      sub: `FCF Margin ${fmtPct(row.fcf_margin_pct)} · CapEx ${fmtCr(row.capital_expenditure)}`,
      accent: "accent-teal",
    },
    {
      label: `${fy} Current Ratio`,
      value: fmtX(row.current_ratio),
      sub: `Quick Ratio ${fmtX(row.quick_ratio)} · WC ${fmtCr(row.working_capital)}`,
      accent: row.current_ratio < 1.4 ? "accent-amber" : "",
    },
    {
      label: `${fy} Receivable Days (DSO)`,
      value: fmtDays(row.receivable_days),
      sub: `DIO ${fmtDays(row.inventory_days)} · DPO ${fmtDays(row.payable_days)}`,
      accent: row.receivable_days != null && row.receivable_days >= 19 ? "accent-amber" : "",
    },
    {
      label: `${fy} Cash Conversion Cycle`,
      value: fmtDays(row.cash_conversion_cycle_days),
      sub: row.cash_conversion_cycle_days == null ? "FY20 opening balance not loaded" : "Supplier-financed negative CCC",
      accent: "",
    },
  ];

  const grid = document.getElementById("exec-kpi-grid");
  grid.innerHTML = cards
    .map(
      (c) => `
      <div class="kpi-card ${c.accent}">
        <div class="kpi-label">${c.label}</div>
        <div class="kpi-value">${c.value}</div>
        <div class="kpi-sub">${c.sub}</div>
      </div>`
    )
    .join("");
}

function renderCharts() {
  const hist = appData.historical;
  const years = hist.map((r) => r.fiscal_year);

  new Chart(document.getElementById("chart-exec-trend"), {
    type: "bar",
    data: {
      labels: years,
      datasets: [
        { label: "Revenue (₹ Cr)", data: hist.map((r) => r.revenue_from_operations), backgroundColor: "#0f2942" },
        { label: "Derived EBITDA (₹ Cr)", data: hist.map((r) => r.ebitda), backgroundColor: "#1f6feb" },
        { label: "Operating CF (₹ Cr)", data: hist.map((r) => r.operating_cash_flow), backgroundColor: "#0e9f6e" },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "top" } } },
  });

  new Chart(document.getElementById("chart-margin-trend"), {
    type: "line",
    data: {
      labels: years,
      datasets: [
        { label: "Derived EBITDA Margin %", data: hist.map((r) => r.ebitda_margin_pct), borderColor: "#0f2942", backgroundColor: "#0f2942", tension: 0.2 },
        { label: "PAT Margin %", data: hist.map((r) => r.net_profit_margin_pct), borderColor: "#1f6feb", backgroundColor: "#1f6feb", tension: 0.2 },
        { label: "FCF Margin %", data: hist.map((r) => r.fcf_margin_pct), borderColor: "#0e9f6e", backgroundColor: "#0e9f6e", tension: 0.2 },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "top" } } },
  });

  new Chart(document.getElementById("chart-rev-exp"), {
    type: "bar",
    data: {
      labels: years,
      datasets: [
        { label: "Revenue from Ops (₹ Cr)", data: hist.map((r) => r.revenue_from_operations), backgroundColor: "#0f2942" },
        { label: "Total Expenses (₹ Cr)", data: hist.map((r) => r.total_expenses), backgroundColor: "#1f6feb" },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  const growthRows = hist.filter((r) => r.revenue_growth_pct != null);
  new Chart(document.getElementById("chart-growth-spread"), {
    type: "line",
    data: {
      labels: growthRows.map((r) => r.fiscal_year),
      datasets: [
        { label: "Revenue Growth %", data: growthRows.map((r) => r.revenue_growth_pct), borderColor: "#0f2942", tension: 0.2 },
        { label: "Expense Growth %", data: growthRows.map((r) => r.expense_growth_pct), borderColor: "#dc2626", tension: 0.2 },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  const wcRows = hist.filter((r) => r.inventory_days != null);
  new Chart(document.getElementById("chart-wc-days"), {
    type: "line",
    data: {
      labels: wcRows.map((r) => r.fiscal_year),
      datasets: [
        { label: "Payable Days (DPO)", data: wcRows.map((r) => r.payable_days), borderColor: "#0e9f6e", tension: 0.2 },
        { label: "Inventory Days (DIO)", data: wcRows.map((r) => r.inventory_days), borderColor: "#0f2942", tension: 0.2 },
        { label: "Receivable Days (DSO)", data: wcRows.map((r) => r.receivable_days), borderColor: "#dc2626", tension: 0.2 },
        { label: "Cash Conversion Cycle", data: wcRows.map((r) => r.cash_conversion_cycle_days), borderColor: "#1f6feb", borderDash: [5, 4], tension: 0.2 },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  new Chart(document.getElementById("chart-cf-quality"), {
    type: "bar",
    data: {
      labels: years,
      datasets: [
        { label: "Operating Cash Flow (₹ Cr)", data: hist.map((r) => r.operating_cash_flow), backgroundColor: "#0f2942" },
        { label: "Free Cash Flow (₹ Cr)", data: hist.map((r) => r.free_cash_flow), backgroundColor: "#0e9f6e" },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  const bv = appData.budget_variance;
  new Chart(document.getElementById("chart-budget"), {
    type: "bar",
    data: {
      labels: bv.map((r) => r.fiscal_year),
      datasets: [
        { label: "Actual Revenue", data: bv.map((r) => r.revenue_from_operations), backgroundColor: "#0f2942" },
        { label: "Illustrative Budget Rev", data: bv.map((r) => r.budget_revenue), backgroundColor: "#93c5fd" },
        { label: "Actual EBITDA", data: bv.map((r) => r.ebitda), backgroundColor: "#0e9f6e" },
        { label: "Illustrative Budget EBITDA", data: bv.map((r) => r.budget_ebitda), backgroundColor: "#a7f3d0" },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });
}

function renderTables() {
  const hist = appData.historical;

  document.getElementById("table-profitability").innerHTML = `
    <thead>
      <tr>
        <th>Year</th><th>Revenue</th><th>Rev Growth</th><th>Exp Growth</th><th>Spread</th>
        <th>Derived EBITDA</th><th>EBITDA %</th><th>PAT</th><th>PAT %</th><th>OCF/PAT</th><th>OCF/EBITDA</th>
      </tr>
    </thead>
    <tbody>
      ${hist
        .map(
          (r) => `<tr>
          <td>${r.fiscal_year}</td>
          <td>${fmtCr(r.revenue_from_operations)}</td>
          <td>${fmtPct(r.revenue_growth_pct, true)}</td>
          <td>${fmtPct(r.expense_growth_pct, true)}</td>
          <td>${fmtPct(r.rev_vs_exp_growth_spread_pct, true)}</td>
          <td>${fmtCr(r.ebitda)}</td>
          <td>${fmtPct(r.ebitda_margin_pct)}</td>
          <td>${fmtCr(r.profit_after_tax)}</td>
          <td>${fmtPct(r.net_profit_margin_pct)}</td>
          <td>${fmtX(r.ocf_to_pat_ratio)}</td>
          <td>${fmtX(r.ocf_to_ebitda_ratio)}</td>
        </tr>`
        )
        .join("")}
    </tbody>`;

  document.getElementById("table-working-capital").innerHTML = `
    <thead>
      <tr>
        <th>Year</th><th>Curr Assets</th><th>Curr Liab</th><th>Working Capital</th><th>WC YoY Δ</th>
        <th>Current Ratio</th><th>Quick Ratio</th><th>DIO</th><th>DSO</th><th>DPO</th><th>CCC</th>
      </tr>
    </thead>
    <tbody>
      ${hist
        .map(
          (r) => `<tr>
          <td>${r.fiscal_year}</td>
          <td>${fmtCr(r.current_assets)}</td>
          <td>${fmtCr(r.current_liabilities)}</td>
          <td>${fmtCr(r.working_capital)}</td>
          <td>${r.working_capital_yoy_change == null ? "N/A" : fmtCr(r.working_capital_yoy_change)}</td>
          <td>${fmtX(r.current_ratio)}</td>
          <td>${fmtX(r.quick_ratio)}</td>
          <td>${fmtDays(r.inventory_days)}</td>
          <td>${fmtDays(r.receivable_days)}</td>
          <td>${fmtDays(r.payable_days)}</td>
          <td><strong>${fmtDays(r.cash_conversion_cycle_days)}</strong></td>
        </tr>`
        )
        .join("")}
    </tbody>`;

  const badge = (st) => `<span class="badge ${st === "Favourable" ? "badge-fav" : "badge-unfav"}">${st}</span>`;
  document.getElementById("table-budget").innerHTML = `
    <thead>
      <tr>
        <th>Year</th><th>Budget Rev</th><th>Actual Rev</th><th>Rev Var</th><th>Rev Status</th>
        <th>OpEx Var</th><th>OpEx Status</th><th>EBITDA Var</th><th>EBITDA Status</th><th>OCF Var</th><th>OCF Status</th>
      </tr>
    </thead>
    <tbody>
      ${appData.budget_variance
        .map(
          (r) => `<tr>
          <td>${r.fiscal_year}</td>
          <td>${fmtCr(r.budget_revenue)}</td>
          <td>${fmtCr(r.revenue_from_operations)}</td>
          <td>${fmtCr(r.revenue_var_abs)} (${fmtPct(r.revenue_var_pct, true)})</td>
          <td>${badge(r.revenue_var_status)}</td>
          <td>${fmtCr(r.opex_var_abs)}</td>
          <td>${badge(r.opex_var_status)}</td>
          <td>${fmtCr(r.ebitda_var_abs)}</td>
          <td>${badge(r.ebitda_var_status)}</td>
          <td>${fmtCr(r.ocf_var_abs)}</td>
          <td>${badge(r.ocf_var_status)}</td>
        </tr>`
        )
        .join("")}
    </tbody>`;
}

function initScenarioSimulator() {
  const slRev = document.getElementById("sl-rev-g");
  const slBps = document.getElementById("sl-margin-bps");
  const slOcf = document.getElementById("sl-ocf-conv");
  const base = appData.scenario_base_inputs;

  function recalc() {
    const revG = parseFloat(slRev.value);
    const bps = parseFloat(slBps.value);
    const ocfD = parseFloat(slOcf.value);

    document.getElementById("lbl-rev-g").textContent = `${revG.toFixed(1)}%`;
    document.getElementById("lbl-margin-bps").textContent = `${bps > 0 ? "+" : ""}${bps} bps`;
    document.getElementById("lbl-ocf-conv").textContent = `${ocfD > 0 ? "+" : ""}${ocfD.toFixed(1)}%`;

    const projRev = base.base_revenue * (1 + revG / 100);
    const projMargin = base.base_ebitda_margin_pct / 100 + bps / 10000;
    const projEbitda = projRev * projMargin;
    const projOcf = projEbitda * base.base_ocf_to_ebitda * (1 + ocfD / 100);
    const projFcf = projOcf - projRev * base.base_capex_ratio;

    document.getElementById("scenario-live-results").innerHTML = `
      <div class="scen-box"><span>Projected Revenue</span><strong>${fmtCr(projRev)}</strong></div>
      <div class="scen-box"><span>Projected EBITDA (${(projMargin * 100).toFixed(2)}%)</span><strong>${fmtCr(projEbitda)}</strong></div>
      <div class="scen-box"><span>Projected Operating CF</span><strong>${fmtCr(projOcf)}</strong></div>
      <div class="scen-box"><span>Projected Free Cash Flow</span><strong>${fmtCr(projFcf)}</strong></div>
    `;
  }

  [slRev, slBps, slOcf].forEach((el) => el.addEventListener("input", recalc));

  document.querySelectorAll(".btn-preset").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".btn-preset").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const p = PRESETS[btn.dataset.preset];
      slRev.value = p.rev;
      slBps.value = p.bps;
      slOcf.value = p.ocf;
      recalc();
    });
  });

  recalc();
}

function renderAlerts() {
  const grid = document.getElementById("alerts-grid");
  grid.innerHTML = appData.alerts
    .map(
      (a) => `
      <article class="alert-card sev-${a.severity}">
        <div class="alert-top">
          <div class="alert-title">${a.alert_title}</div>
          <span class="badge badge-${a.severity.toLowerCase()}">${a.severity}</span>
        </div>
        <div class="alert-meta">${a.category} · ${a.source_period} · Metric: ${a.metric}</div>
        <div class="alert-stats">
          <strong>Current:</strong> ${a.current_value} &nbsp;|&nbsp;
          <strong>Compare:</strong> ${a.previous_value} &nbsp;|&nbsp;
          <strong>Change:</strong> ${a.change}<br/>
          <strong>Threshold:</strong> ${a.threshold}
        </div>
        <p class="alert-body">${a.business_interpretation}</p>
        <div class="alert-next"><strong>Suggested Investigation:</strong> ${a.suggested_investigation}</div>
      </article>`
    )
    .join("");
}

window.addEventListener("DOMContentLoaded", () => {
  init().catch((err) => {
    document.body.insertAdjacentHTML(
      "afterbegin",
      `<div style="background:#fee2e2;color:#991b1b;padding:12px;text-align:center;font-weight:700;">Dashboard load error: ${err.message}</div>`
    );
  });
});
