"""
Interactive Dashboard Generator
Reads all 4 cleaned datasets and generates a self-contained, interactive HTML dashboard.

Run:  python generate_dashboard.py
Then: opens dashboard.html in your default browser automatically.
"""

import json
import webbrowser
from datetime import datetime
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).parent
DATA_CLEANED = PROJECT_ROOT / "data" / "cleaned"
OUTPUT_FILE = PROJECT_ROOT / "dashboard.html"


# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------

def load_all():
    sales = pd.read_csv(DATA_CLEANED / "sales_data_cleaned.csv", parse_dates=["OrderDate"])
    hr    = pd.read_csv(DATA_CLEANED / "hr_data_cleaned.csv",    parse_dates=["HireDate"])
    iot   = pd.read_csv(DATA_CLEANED / "iot_sensor_data_cleaned.csv")
    fin   = pd.read_csv(DATA_CLEANED / "financial_data_cleaned.csv", parse_dates=["Date"])

    # normalise boolean columns that may have been serialised as strings
    for df, col in [(sales, "IsValidEmail"), (sales, "IsOutlier"),
                    (hr,    "SalaryOutlier"),
                    (iot,   "TemperatureOutlier"), (iot, "HumidityOutlier"),
                    (iot,   "PressureOutlier"),    (iot, "AnomalyDetected"),
                    (fin,   "AmountOutlier")]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower().isin(["true", "1", "yes"])

    with open(DATA_CLEANED / "data_quality_metrics.json") as f:
        quality = json.load(f)

    return sales, hr, iot, fin, quality


# ---------------------------------------------------------------------------
# Aggregation helpers
# ---------------------------------------------------------------------------

def jstr(obj):
    """JSON-serialise with date / bool safety."""
    return json.dumps(obj, default=str)


def agg_sales(df):
    by_region  = df.groupby("Region", as_index=False)["Amount"].sum().rename(columns={"Amount": "Total"})
    by_product = df.groupby("Product", as_index=False)["Amount"].sum().rename(columns={"Amount": "Total"}).sort_values("Total", ascending=False)
    by_status  = df.groupby("Status",  as_index=False)["OrderID"].count().rename(columns={"OrderID": "Count"})
    by_date    = df.groupby(df["OrderDate"].dt.strftime("%Y-%m-%d"), as_index=False)["Amount"].sum().rename(columns={"OrderDate": "Date", "Amount": "Total"})
    return by_region, by_product, by_status, by_date


def agg_hr(df):
    by_dept = df.groupby("Department", as_index=False).agg(Count=("EmployeeID", "count"), AvgSalary=("Salary", "mean"))
    by_dept["AvgSalary"] = by_dept["AvgSalary"].round(0)
    by_status = df.groupby("Status", as_index=False)["EmployeeID"].count().rename(columns={"EmployeeID": "Count"})
    return by_dept, by_status


def agg_iot(df):
    by_loc  = df.groupby("Location", as_index=False).agg(
        AvgTemp=("Temperature", "mean"),
        AvgHumidity=("Humidity", "mean"),
        AvgPressure=("Pressure", "mean")
    ).round(2)
    by_qual = df.groupby("DataQuality", as_index=False).size().rename(columns={"size": "Count"})
    return by_loc, by_qual


def agg_fin(df):
    by_cat  = df.groupby("Category", as_index=False)["Amount"].sum().rename(columns={"Amount": "Total"}).sort_values("Total", ascending=False)
    by_pay  = df.groupby("PaymentMethod", as_index=False)["Amount"].sum().rename(columns={"Amount": "Total"}).sort_values("Total", ascending=False)
    by_type = df.groupby("TransactionType", as_index=False).size().rename(columns={"size": "Count"})
    return by_cat, by_pay, by_type


# ---------------------------------------------------------------------------
# HTML generation
# ---------------------------------------------------------------------------

def build_html(sales, hr, iot, fin, quality):
    # ---- Sales KPIs --------------------------------------------------------
    s_total   = sales["Amount"].sum()
    s_orders  = len(sales)
    s_avg     = sales["Amount"].mean()
    s_valid_email_pct = sales["IsValidEmail"].sum() / len(sales) * 100
    s_outliers = int(sales["IsOutlier"].sum())
    s_region, s_product, s_status, s_date = agg_sales(sales)

    # ---- HR KPIs -----------------------------------------------------------
    h_total   = len(hr)
    h_active  = int((hr["Status"] == "Active").sum())
    h_depts   = hr["Department"].nunique()
    h_avg_sal = hr["Salary"].mean()
    h_outliers = int(hr["SalaryOutlier"].sum())
    h_dept, h_status = agg_hr(hr)

    # ---- IoT KPIs ----------------------------------------------------------
    i_total    = len(iot)
    i_online   = int((iot["Status"] == "Online").sum())
    i_anomalies= int(iot["AnomalyDetected"].sum())
    i_avg_temp = iot["Temperature"].mean()
    i_loc, i_qual = agg_iot(iot)
    anomaly_rows = iot[iot["AnomalyDetected"]].copy()

    # ---- Financial KPIs ---------------------------------------------------
    f_total    = fin["Amount"].sum()
    f_count    = len(fin)
    f_avg      = fin["Amount"].mean()
    f_outliers = int(fin["AmountOutlier"].sum())
    f_cat, f_pay, f_type = agg_fin(fin)
    fin_outlier_rows = fin[fin["AmountOutlier"]].copy()

    # ---- Quality pipeline summary ----------------------------------------
    q = quality

    gen_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # =========================================================================
    # Begin HTML
    # =========================================================================
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Data Analytics Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{
  --bg:#07090f;--surface:#0e1117;--card:#141924;--border:#1e2535;
  --accent1:#4f8ef7;--accent2:#8b5cf6;--accent3:#06d6a0;--accent4:#f59e0b;
  --red:#ef4444;--text:#e2e8f0;--muted:#64748b;--font:'Inter',sans-serif;
}}
html{{scroll-behavior:smooth}}
body{{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh}}

/* ---- Header ---- */
.header{{
  background:linear-gradient(135deg,#0f172a 0%,#1e1b4b 50%,#0f172a 100%);
  border-bottom:1px solid var(--border);
  padding:24px 40px;
  display:flex;align-items:center;justify-content:space-between;
  position:sticky;top:0;z-index:100;
  backdrop-filter:blur(20px);
}}
.header-left h1{{font-size:22px;font-weight:700;
  background:linear-gradient(90deg,#4f8ef7,#8b5cf6);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent}}
.header-left p{{color:var(--muted);font-size:13px;margin-top:2px}}
.header-badge{{background:rgba(6,214,160,.15);border:1px solid rgba(6,214,160,.3);
  color:var(--accent3);padding:4px 12px;border-radius:99px;font-size:12px;font-weight:600}}

/* ---- Tabs ---- */
.tabs{{display:flex;gap:4px;padding:20px 40px 0;background:var(--surface);
  border-bottom:1px solid var(--border);overflow-x:auto}}
.tab-btn{{padding:12px 24px;border-radius:8px 8px 0 0;border:none;cursor:pointer;
  font-family:var(--font);font-size:14px;font-weight:500;
  background:transparent;color:var(--muted);transition:all .2s;white-space:nowrap}}
.tab-btn:hover{{color:var(--text);background:rgba(255,255,255,.04)}}
.tab-btn.active{{color:var(--accent1);background:var(--card);
  border-top:2px solid var(--accent1)}}

/* ---- Main ---- */
main{{padding:32px 40px;max-width:1600px;margin:0 auto}}
.tab-content{{display:none}}
.tab-content.active{{display:block}}

/* ---- Section title ---- */
.section-title{{font-size:18px;font-weight:700;margin-bottom:20px;
  display:flex;align-items:center;gap:10px}}
.section-title::after{{content:'';flex:1;height:1px;background:var(--border)}}
.dot{{width:10px;height:10px;border-radius:50%;display:inline-block}}

/* ---- KPI row ---- */
.kpi-row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:32px}}
.kpi{{background:var(--card);border:1px solid var(--border);border-radius:14px;
  padding:20px 24px;position:relative;overflow:hidden;transition:transform .2s;}}
.kpi:hover{{transform:translateY(-3px)}}
.kpi::before{{content:'';position:absolute;top:0;left:0;width:4px;height:100%;
  background:var(--kpi-color,var(--accent1))}}
.kpi-label{{font-size:12px;font-weight:500;color:var(--muted);text-transform:uppercase;
  letter-spacing:.08em;margin-bottom:8px}}
.kpi-value{{font-size:28px;font-weight:800;line-height:1;
  color:var(--kpi-color,var(--text))}}
.kpi-sub{{font-size:12px;color:var(--muted);margin-top:6px}}

/* ---- Chart grid ---- */
.chart-row{{display:grid;gap:20px;margin-bottom:24px}}
.chart-row.cols-2{{grid-template-columns:1fr 1fr}}
.chart-row.cols-3{{grid-template-columns:1fr 1fr 1fr}}
.chart-row.cols-1{{grid-template-columns:1fr}}
.chart-card{{background:var(--card);border:1px solid var(--border);border-radius:14px;
  padding:20px;overflow:hidden}}
.chart-card h3{{font-size:14px;font-weight:600;color:var(--muted);
  text-transform:uppercase;letter-spacing:.06em;margin-bottom:16px}}
.plotly-graph-div{{width:100%!important}}

/* ---- Table ---- */
.table-wrap{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
thead tr{{background:rgba(255,255,255,.04)}}
th{{padding:10px 14px;text-align:left;font-weight:600;color:var(--muted);
  font-size:11px;text-transform:uppercase;letter-spacing:.06em;white-space:nowrap}}
td{{padding:10px 14px;border-top:1px solid var(--border);color:var(--text)}}
tr:hover td{{background:rgba(255,255,255,.03)}}
.badge{{display:inline-block;padding:2px 10px;border-radius:99px;font-size:11px;font-weight:600}}
.badge.yes{{background:rgba(239,68,68,.15);color:#ef4444;border:1px solid rgba(239,68,68,.3)}}
.badge.no{{background:rgba(6,214,160,.12);color:#06d6a0;border:1px solid rgba(6,214,160,.25)}}
.badge.valid{{background:rgba(6,214,160,.12);color:#06d6a0;border:1px solid rgba(6,214,160,.25)}}
.badge.anomaly{{background:rgba(239,68,68,.15);color:#ef4444;border:1px solid rgba(239,68,68,.3)}}
.badge.incomplete{{background:rgba(245,158,11,.12);color:#f59e0b;border:1px solid rgba(245,158,11,.3)}}
.badge.online{{background:rgba(6,214,160,.12);color:#06d6a0;border:1px solid rgba(6,214,160,.25)}}
.badge.offline{{background:rgba(245,158,11,.12);color:#f59e0b;border:1px solid rgba(245,158,11,.3)}}

/* ---- Quality Summary ---- */
.quality-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-bottom:32px}}
.quality-card{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:20px}}
.quality-card h4{{font-size:13px;font-weight:700;margin-bottom:12px;color:var(--text)}}
.q-row{{display:flex;justify-content:space-between;align-items:center;
  font-size:12px;padding:5px 0;border-bottom:1px solid var(--border)}}
.q-row:last-child{{border-bottom:none}}
.q-row .q-label{{color:var(--muted)}}
.q-row .q-val{{font-weight:600;color:var(--text)}}
.q-row .q-val.up{{color:var(--accent3)}}
.q-row .q-val.warn{{color:var(--accent4)}}

/* ---- Progress bar ---- */
.prog-wrap{{margin-top:8px}}
.prog-label{{display:flex;justify-content:space-between;font-size:11px;
  color:var(--muted);margin-bottom:4px}}
.prog{{height:6px;background:rgba(255,255,255,.08);border-radius:3px;overflow:hidden}}
.prog-fill{{height:100%;border-radius:3px;
  background:linear-gradient(90deg,var(--accent1),var(--accent2))}}

/* ---- Footer ---- */
footer{{text-align:center;padding:24px;color:var(--muted);font-size:12px;
  border-top:1px solid var(--border);margin-top:40px}}

@media(max-width:768px){{
  .header,.tabs,main{{padding-left:16px;padding-right:16px}}
  .chart-row.cols-2,.chart-row.cols-3{{grid-template-columns:1fr}}
}}
</style>
</head>
<body>

<!-- HEADER -->
<header class="header">
  <div class="header-left">
    <h1>&#9678; Data Analytics Dashboard</h1>
    <p>4 datasets &nbsp;&#183;&nbsp; Automated ETL pipeline &nbsp;&#183;&nbsp; Generated {gen_time}</p>
  </div>
  <span class="header-badge">&#10003; Pipeline Complete</span>
</header>

<!-- TABS -->
<div class="tabs">
  <button class="tab-btn active" onclick="switchTab('sales',this)">&#128200; Sales</button>
  <button class="tab-btn"        onclick="switchTab('hr',this)">&#128101; HR</button>
  <button class="tab-btn"        onclick="switchTab('iot',this)">&#128268; IoT Sensors</button>
  <button class="tab-btn"        onclick="switchTab('fin',this)">&#128184; Financial</button>
  <button class="tab-btn"        onclick="switchTab('quality',this)">&#9989; Data Quality</button>
</div>

<!-- =====================================================================
     SALES TAB
====================================================================== -->
<main>
<div id="tab-sales" class="tab-content active">

  <div class="kpi-row">
    <div class="kpi" style="--kpi-color:#4f8ef7">
      <div class="kpi-label">Total Revenue</div>
      <div class="kpi-value">${s_total:,.0f}</div>
      <div class="kpi-sub">{s_orders} orders</div>
    </div>
    <div class="kpi" style="--kpi-color:#8b5cf6">
      <div class="kpi-label">Avg Order Value</div>
      <div class="kpi-value">${s_avg:,.0f}</div>
      <div class="kpi-sub">across all products</div>
    </div>
    <div class="kpi" style="--kpi-color:#06d6a0">
      <div class="kpi-label">Valid Email Rate</div>
      <div class="kpi-value">{s_valid_email_pct:.0f}%</div>
      <div class="kpi-sub">{int(sales['IsValidEmail'].sum())} of {s_orders} records</div>
    </div>
    <div class="kpi" style="--kpi-color:#f59e0b">
      <div class="kpi-label">High-Value Outliers</div>
      <div class="kpi-value">{s_outliers}</div>
      <div class="kpi-sub">Amount &gt; $10,000</div>
    </div>
    <div class="kpi" style="--kpi-color:#ef4444">
      <div class="kpi-label">Duplicates Removed</div>
      <div class="kpi-value">{q['sales']['rows_removed']}</div>
      <div class="kpi-sub">20 &rarr; {q['sales']['rows_after']} records</div>
    </div>
  </div>

  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Revenue by Region</h3><div id="s-region"></div></div>
    <div class="chart-card"><h3>Revenue by Product</h3><div id="s-product"></div></div>
  </div>
  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Orders by Status</h3><div id="s-status"></div></div>
    <div class="chart-card"><h3>Revenue Timeline</h3><div id="s-timeline"></div></div>
  </div>

  <div class="section-title"><span class="dot" style="background:#4f8ef7"></span>Order Detail</div>
  <div class="chart-card"><div class="table-wrap" id="s-table-wrap"></div></div>
</div>

<!-- =====================================================================
     HR TAB
====================================================================== -->
<div id="tab-hr" class="tab-content">

  <div class="kpi-row">
    <div class="kpi" style="--kpi-color:#4f8ef7">
      <div class="kpi-label">Total Employees</div>
      <div class="kpi-value">{h_total}</div>
      <div class="kpi-sub">{q['hr']['rows_removed']} duplicates removed</div>
    </div>
    <div class="kpi" style="--kpi-color:#06d6a0">
      <div class="kpi-label">Active Employees</div>
      <div class="kpi-value">{h_active}</div>
      <div class="kpi-sub">{h_active/h_total*100:.0f}% of workforce</div>
    </div>
    <div class="kpi" style="--kpi-color:#8b5cf6">
      <div class="kpi-label">Departments</div>
      <div class="kpi-value">{h_depts}</div>
      <div class="kpi-sub">unique departments</div>
    </div>
    <div class="kpi" style="--kpi-color:#f59e0b">
      <div class="kpi-label">Avg Salary</div>
      <div class="kpi-value">${h_avg_sal:,.0f}</div>
      <div class="kpi-sub">across all depts</div>
    </div>
    <div class="kpi" style="--kpi-color:#ef4444">
      <div class="kpi-label">Salary Outliers</div>
      <div class="kpi-value">{h_outliers}</div>
      <div class="kpi-sub">&lt;$30K or &gt;$120K</div>
    </div>
  </div>

  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Headcount by Department</h3><div id="h-dept-count"></div></div>
    <div class="chart-card"><h3>Avg Salary by Department</h3><div id="h-dept-salary"></div></div>
  </div>
  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Workforce Status</h3><div id="h-status"></div></div>
    <div class="chart-card"><h3>Salary vs Years of Service</h3><div id="h-scatter"></div></div>
  </div>

  <div class="section-title"><span class="dot" style="background:#8b5cf6"></span>Employee Detail</div>
  <div class="chart-card"><div class="table-wrap" id="h-table-wrap"></div></div>
</div>

<!-- =====================================================================
     IoT TAB
====================================================================== -->
<div id="tab-iot" class="tab-content">

  <div class="kpi-row">
    <div class="kpi" style="--kpi-color:#4f8ef7">
      <div class="kpi-label">Total Readings</div>
      <div class="kpi-value">{i_total}</div>
      <div class="kpi-sub">{q['iot_sensor']['rows_removed']} duplicate removed</div>
    </div>
    <div class="kpi" style="--kpi-color:#06d6a0">
      <div class="kpi-label">Online Sensors</div>
      <div class="kpi-value">{i_online}</div>
      <div class="kpi-sub">{i_online/i_total*100:.0f}% system uptime</div>
    </div>
    <div class="kpi" style="--kpi-color:#ef4444">
      <div class="kpi-label">Active Anomalies</div>
      <div class="kpi-value">{i_anomalies}</div>
      <div class="kpi-sub">out-of-range readings</div>
    </div>
    <div class="kpi" style="--kpi-color:#f59e0b">
      <div class="kpi-label">Avg Temperature</div>
      <div class="kpi-value">{i_avg_temp:.1f}°C</div>
      <div class="kpi-sub">across all sensors</div>
    </div>
  </div>

  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Temperature by Location</h3><div id="i-temp"></div></div>
    <div class="chart-card"><h3>Humidity by Location</h3><div id="i-humid"></div></div>
  </div>
  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Data Quality Distribution</h3><div id="i-qual"></div></div>
    <div class="chart-card"><h3>Pressure by Location</h3><div id="i-pressure"></div></div>
  </div>

  <div class="section-title"><span class="dot" style="background:#ef4444"></span>Anomaly Events</div>
  <div class="chart-card"><div class="table-wrap" id="i-table-wrap"></div></div>
</div>

<!-- =====================================================================
     FINANCIAL TAB
====================================================================== -->
<div id="tab-fin" class="tab-content">

  <div class="kpi-row">
    <div class="kpi" style="--kpi-color:#4f8ef7">
      <div class="kpi-label">Total Spending</div>
      <div class="kpi-value">${f_total:,.0f}</div>
      <div class="kpi-sub">{f_count} transactions</div>
    </div>
    <div class="kpi" style="--kpi-color:#8b5cf6">
      <div class="kpi-label">Avg Transaction</div>
      <div class="kpi-value">${f_avg:,.0f}</div>
      <div class="kpi-sub">per record</div>
    </div>
    <div class="kpi" style="--kpi-color:#ef4444">
      <div class="kpi-label">High-Value Outliers</div>
      <div class="kpi-value">{f_outliers}</div>
      <div class="kpi-sub">Amount &gt; $100,000</div>
    </div>
    <div class="kpi" style="--kpi-color:#f59e0b">
      <div class="kpi-label">Duplicates Removed</div>
      <div class="kpi-value">{q['financial']['rows_removed']}</div>
      <div class="kpi-sub">20 &rarr; {q['financial']['rows_after']} records</div>
    </div>
  </div>

  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Spending by Category</h3><div id="f-cat"></div></div>
    <div class="chart-card"><h3>Spending by Payment Method</h3><div id="f-pay"></div></div>
  </div>
  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Transaction Volume by Type</h3><div id="f-type"></div></div>
    <div class="chart-card"><h3>Cumulative Spend Timeline</h3><div id="f-timeline"></div></div>
  </div>

  <div class="section-title"><span class="dot" style="background:#4f8ef7"></span>Transaction Detail</div>
  <div class="chart-card"><div class="table-wrap" id="f-table-wrap"></div></div>
</div>

<!-- =====================================================================
     DATA QUALITY TAB
====================================================================== -->
<div id="tab-quality" class="tab-content">

  <div class="section-title"><span class="dot" style="background:#06d6a0"></span>Pipeline Summary — Before vs After</div>

  <div class="quality-grid">
    {_quality_card("Sales", q["sales"], "#4f8ef7")}
    {_quality_card("HR", q["hr"], "#8b5cf6")}
    {_quality_card("IoT Sensor", q["iot_sensor"], "#06d6a0")}
    {_quality_card("Financial", q["financial"], "#f59e0b")}
  </div>

  <div class="chart-row cols-2">
    <div class="chart-card"><h3>Completeness Before vs After (%)</h3><div id="q-completeness"></div></div>
    <div class="chart-card"><h3>Duplicates Removed per Dataset</h3><div id="q-dupes"></div></div>
  </div>

  <div class="chart-row cols-1">
    <div class="chart-card"><h3>Row Count: Before vs After Cleaning</h3><div id="q-rows"></div></div>
  </div>
</div>

</main>

<footer>
  Data Analytics Dashboard &nbsp;&#183;&nbsp; Generated {gen_time} &nbsp;&#183;&nbsp; Powered by Plotly.js
</footer>

<!-- =====================================================================
     DATA & CHARTS
====================================================================== -->
<script>
// ---- Tab switching --------------------------------------------------------
function switchTab(name, btn) {{
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  btn.classList.add('active');
  window.dispatchEvent(new Event('resize'));  // trigger Plotly relayout
}}

// ---- Shared Plotly config -------------------------------------------------
const cfg = {{responsive:true, displayModeBar:false}};
const dark = {{
  plot_bgcolor:'#141924', paper_bgcolor:'#141924',
  font:{{family:'Inter',color:'#94a3b8',size:12}},
  xaxis:{{gridcolor:'#1e2535',zerolinecolor:'#1e2535',linecolor:'#1e2535'}},
  yaxis:{{gridcolor:'#1e2535',zerolinecolor:'#1e2535',linecolor:'#1e2535'}},
  margin:{{l:50,r:20,t:20,b:60}},
  legend:{{bgcolor:'rgba(0,0,0,0)',bordercolor:'rgba(0,0,0,0)'}},
  colorway:['#4f8ef7','#8b5cf6','#06d6a0','#f59e0b','#ef4444','#38bdf8','#a78bfa']
}};

// =========================================================================
// SALES CHARTS
// =========================================================================
const sRegion  = {jstr(s_region.to_dict(orient='records'))};
const sProduct = {jstr(s_product.to_dict(orient='records'))};
const sStatus  = {jstr(s_status.to_dict(orient='records'))};
const sDate    = {jstr(s_date.to_dict(orient='records'))};
const sRows    = {jstr(sales.head(20).to_dict(orient='records'))};

Plotly.newPlot('s-region',
  [{{ type:'pie', labels:sRegion.map(r=>r.Region), values:sRegion.map(r=>r.Total),
     hole:.45, textinfo:'label+percent',
     marker:{{colors:['#4f8ef7','#8b5cf6','#06d6a0','#f59e0b','#ef4444','#38bdf8']}} }}],
  {{...dark, showlegend:true, margin:{{l:10,r:10,t:10,b:10}} }}, cfg);

Plotly.newPlot('s-product',
  [{{ type:'bar', x:sProduct.map(r=>r.Product), y:sProduct.map(r=>r.Total),
     marker:{{color:'#4f8ef7'}}, text:sProduct.map(r=>'$'+r.Total.toLocaleString()),
     textposition:'outside' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Revenue ($)'}}}}, cfg);

Plotly.newPlot('s-status',
  [{{ type:'bar', x:sStatus.map(r=>r.Status), y:sStatus.map(r=>r.Count),
     marker:{{color:['#06d6a0','#4f8ef7','#f59e0b','#ef4444','#8b5cf6']}},
     text:sStatus.map(r=>r.Count), textposition:'outside' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Order Count'}}}}, cfg);

Plotly.newPlot('s-timeline',
  [{{ type:'scatter', mode:'lines+markers',
     x:sDate.map(r=>r.Date), y:sDate.map(r=>r.Total),
     line:{{color:'#4f8ef7',width:2}},
     fill:'tozeroy', fillcolor:'rgba(79,142,247,.12)',
     marker:{{color:'#4f8ef7',size:6}} }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Revenue ($)'}}, xaxis:{{...dark.xaxis, title:'Order Date'}}}}, cfg);

// Sales table
(function(){{
  const cols=['OrderID','CustomerName','Amount','Product','Status','Region','IsOutlier'];
  let h='<table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>';
  sRows.forEach(r=>{{
    h+='<tr>'+cols.map(c=>{{
      if(c==='IsOutlier') return '<td><span class="badge '+(r[c]?'yes':'no')+'">'+(r[c]?'Yes':'No')+'</span></td>';
      if(c==='Amount') return '<td>$'+Number(r[c]).toLocaleString(undefined,{{minimumFractionDigits:2}})+'</td>';
      return '<td>'+(r[c]??'—')+'</td>';
    }}).join('')+'</tr>';
  }});
  h+='</tbody></table>';
  document.getElementById('s-table-wrap').innerHTML=h;
}})();

// =========================================================================
// HR CHARTS
// =========================================================================
const hDept   = {jstr(h_dept.to_dict(orient='records'))};
const hStatus = {jstr(h_status.to_dict(orient='records'))};
const hRows   = {jstr(hr.to_dict(orient='records'))};

Plotly.newPlot('h-dept-count',
  [{{ type:'bar', orientation:'h',
     y:hDept.map(r=>r.Department), x:hDept.map(r=>r.Count),
     marker:{{color:'#8b5cf6'}}, text:hDept.map(r=>r.Count), textposition:'outside' }}],
  {{...dark, xaxis:{{...dark.xaxis, title:'Employees'}}, margin:{{l:100,r:40,t:20,b:50}}}}, cfg);

Plotly.newPlot('h-dept-salary',
  [{{ type:'bar', orientation:'h',
     y:hDept.map(r=>r.Department), x:hDept.map(r=>r.AvgSalary),
     marker:{{color:'#4f8ef7'}},
     text:hDept.map(r=>'$'+r.AvgSalary.toLocaleString()), textposition:'outside' }}],
  {{...dark, xaxis:{{...dark.xaxis, title:'Avg Salary ($)'}}, margin:{{l:100,r:80,t:20,b:50}}}}, cfg);

Plotly.newPlot('h-status',
  [{{ type:'pie', labels:hStatus.map(r=>r.Status), values:hStatus.map(r=>r.Count),
     hole:.5, textinfo:'label+value',
     marker:{{colors:['#06d6a0','#f59e0b','#ef4444']}} }}],
  {{...dark, showlegend:true, margin:{{l:10,r:10,t:10,b:10}}}}, cfg);

Plotly.newPlot('h-scatter',
  [{{ type:'scatter', mode:'markers',
     x:hRows.filter(r=>r.YearsOfService!=null).map(r=>r.YearsOfService),
     y:hRows.filter(r=>r.YearsOfService!=null).map(r=>r.Salary),
     text:hRows.filter(r=>r.YearsOfService!=null).map(r=>r.FullName),
     mode:'markers+text', textposition:'top center',
     marker:{{
       color:hRows.filter(r=>r.YearsOfService!=null).map(r=>r.SalaryOutlier?'#ef4444':'#4f8ef7'),
       size:10
     }}
  }}],
  {{...dark,
    xaxis:{{...dark.xaxis, title:'Years of Service'}},
    yaxis:{{...dark.yaxis, title:'Salary ($)'}}}}, cfg);

// HR table
(function(){{
  const cols=['EmployeeID','FullName','Department','Salary','Status','YearsOfService','SalaryOutlier'];
  let h='<table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>';
  hRows.forEach(r=>{{
    h+='<tr>'+cols.map(c=>{{
      if(c==='SalaryOutlier') return '<td><span class="badge '+(r[c]?'yes':'no')+'">'+(r[c]?'Yes':'No')+'</span></td>';
      if(c==='Salary') return '<td>$'+Number(r[c]).toLocaleString()+'</td>';
      if(c==='YearsOfService') return '<td>'+(r[c]!=null?Number(r[c]).toFixed(1):'—')+'</td>';
      return '<td>'+(r[c]??'—')+'</td>';
    }}).join('')+'</tr>';
  }});
  h+='</tbody></table>';
  document.getElementById('h-table-wrap').innerHTML=h;
}})();

// =========================================================================
// IoT CHARTS
// =========================================================================
const iLoc   = {jstr(i_loc.to_dict(orient='records'))};
const iQual  = {jstr(i_qual.to_dict(orient='records'))};
const iAnoms = {jstr(anomaly_rows.to_dict(orient='records'))};
const iRows  = {jstr(iot.to_dict(orient='records'))};

const qualColors = {{'Valid':'#06d6a0','Anomaly':'#ef4444','Incomplete':'#f59e0b'}};

Plotly.newPlot('i-temp',
  [{{ type:'bar',
     x:iLoc.map(r=>r.Location.replace('Warehouse_','')),
     y:iLoc.map(r=>r.AvgTemp),
     marker:{{color:iLoc.map(r=>r.AvgTemp>60||r.AvgTemp<-40?'#ef4444':'#06d6a0')}},
     text:iLoc.map(r=>(r.AvgTemp!=null?r.AvgTemp.toFixed(1)+'°C':'N/A')),
     textposition:'outside' }}],
  {{...dark,
    yaxis:{{...dark.yaxis, title:'Temperature (°C)'}},
    shapes:[
      {{type:'line',x0:-0.5,x1:iLoc.length-0.5,y0:60,y1:60,line:{{color:'#ef4444',dash:'dot',width:1}}}},
      {{type:'line',x0:-0.5,x1:iLoc.length-0.5,y0:-40,y1:-40,line:{{color:'#ef4444',dash:'dot',width:1}}}}
    ]}}, cfg);

Plotly.newPlot('i-humid',
  [{{ type:'bar',
     x:iLoc.map(r=>r.Location.replace('Warehouse_','')),
     y:iLoc.map(r=>r.AvgHumidity),
     marker:{{color:'#4f8ef7'}},
     text:iLoc.map(r=>(r.AvgHumidity!=null?r.AvgHumidity.toFixed(1)+'%':'N/A')),
     textposition:'outside' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Humidity (%)'}}}}, cfg);

Plotly.newPlot('i-qual',
  [{{ type:'pie', labels:iQual.map(r=>r.DataQuality), values:iQual.map(r=>r.Count),
     hole:.5, textinfo:'label+value',
     marker:{{colors:iQual.map(r=>qualColors[r.DataQuality]||'#64748b')}} }}],
  {{...dark, showlegend:true, margin:{{l:10,r:10,t:10,b:10}}}}, cfg);

Plotly.newPlot('i-pressure',
  [{{ type:'bar',
     x:iLoc.map(r=>r.Location.replace('Warehouse_','')),
     y:iLoc.map(r=>r.AvgPressure),
     marker:{{color:iLoc.map(r=>r.AvgPressure!=null&&(r.AvgPressure<950||r.AvgPressure>1050)?'#ef4444':'#8b5cf6')}},
     text:iLoc.map(r=>(r.AvgPressure!=null?r.AvgPressure.toFixed(1)+' hPa':'N/A')),
     textposition:'outside' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Pressure (hPa)'}},
    shapes:[
      {{type:'line',x0:-0.5,x1:iLoc.length-0.5,y0:1050,y1:1050,line:{{color:'#ef4444',dash:'dot',width:1}}}},
      {{type:'line',x0:-0.5,x1:iLoc.length-0.5,y0:950,y1:950,line:{{color:'#ef4444',dash:'dot',width:1}}}}
    ]}}, cfg);

// IoT anomaly table
(function(){{
  const cols=['SensorID','Location','Temperature','Humidity','Pressure','DataQuality','AnomalyDetected'];
  const src = iAnoms.length>0 ? iAnoms : iRows;
  let h='<table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>';
  if(src.length===0) h+='<tr><td colspan="'+cols.length+'" style="text-align:center;color:#64748b">No anomalies detected</td></tr>';
  src.forEach(r=>{{
    h+='<tr>'+cols.map(c=>{{
      if(c==='AnomalyDetected') return '<td><span class="badge '+(r[c]?'anomaly':'valid')+'">'+(r[c]?'Yes':'No')+'</span></td>';
      if(c==='DataQuality') {{const cls=c==='' ? 'valid' : r[c].toLowerCase(); return '<td><span class="badge '+cls+'">'+r[c]+'</span></td>';}}
      const v=r[c]; return '<td>'+(v!=null&&v!==''?v:'—')+'</td>';
    }}).join('')+'</tr>';
  }});
  h+='</tbody></table>';
  document.getElementById('i-table-wrap').innerHTML=h;
}})();

// =========================================================================
// FINANCIAL CHARTS
// =========================================================================
const fCat      = {jstr(f_cat.to_dict(orient='records'))};
const fPay      = {jstr(f_pay.to_dict(orient='records'))};
const fType     = {jstr(f_type.to_dict(orient='records'))};
const fRows     = {jstr(fin.to_dict(orient='records'))};
const fOutliers = {jstr(fin_outlier_rows.to_dict(orient='records'))};

Plotly.newPlot('f-cat',
  [{{ type:'pie', labels:fCat.map(r=>r.Category), values:fCat.map(r=>r.Total),
     hole:.45, textinfo:'label+percent',
     marker:{{colors:['#4f8ef7','#8b5cf6','#06d6a0','#f59e0b','#ef4444','#38bdf8','#a78bfa']}} }}],
  {{...dark, showlegend:true, margin:{{l:10,r:10,t:10,b:10}}}}, cfg);

Plotly.newPlot('f-pay',
  [{{ type:'bar', orientation:'h',
     y:fPay.map(r=>r.PaymentMethod), x:fPay.map(r=>r.Total),
     marker:{{color:'#4f8ef7'}},
     text:fPay.map(r=>'$'+r.Total.toLocaleString(undefined,{{maximumFractionDigits:0}})),
     textposition:'outside' }}],
  {{...dark, xaxis:{{...dark.xaxis, title:'Total Spend ($)'}}, margin:{{l:120,r:100,t:20,b:50}}}}, cfg);

Plotly.newPlot('f-type',
  [{{ type:'bar',
     x:fType.map(r=>r.TransactionType), y:fType.map(r=>r.Count),
     marker:{{color:['#06d6a0','#f59e0b','#ef4444']}},
     text:fType.map(r=>r.Count), textposition:'outside' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Transaction Count'}}}}, cfg);

// Cumulative spend timeline
const fSorted = [...fRows].filter(r=>r.Date&&r.Amount!=null).sort((a,b)=>a.Date.localeCompare(b.Date));
let cum=0; const cumVals=fSorted.map(r=>{{cum+=r.Amount; return cum;}});
Plotly.newPlot('f-timeline',
  [{{ type:'scatter', mode:'lines',
     x:fSorted.map(r=>r.Date), y:cumVals,
     line:{{color:'#06d6a0',width:2}},
     fill:'tozeroy', fillcolor:'rgba(6,214,160,.1)' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Cumulative Spend ($)'}}, xaxis:{{...dark.xaxis, title:'Date'}}}}, cfg);

// Financial table
(function(){{
  const cols=['TransactionID','Date','Amount','Category','TransactionType','Status','AmountOutlier'];
  let h='<table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>';
  fRows.forEach(r=>{{
    h+='<tr>'+cols.map(c=>{{
      if(c==='AmountOutlier') return '<td><span class="badge '+(r[c]?'yes':'no')+'">'+(r[c]?'Yes':'No')+'</span></td>';
      if(c==='Amount') return '<td>$'+Number(r[c]).toLocaleString(undefined,{{minimumFractionDigits:2}})+'</td>';
      return '<td>'+(r[c]??'—')+'</td>';
    }}).join('')+'</tr>';
  }});
  h+='</tbody></table>';
  document.getElementById('f-table-wrap').innerHTML=h;
}})();

// =========================================================================
// DATA QUALITY CHARTS
// =========================================================================
const datasets   = ['Sales','HR','IoT Sensor','Financial'];
const qBefore    = [{q['sales']['completeness_before']:.1f}, {q['hr']['completeness_before']:.1f}, {q['iot_sensor']['completeness_before']:.1f}, {q['financial']['completeness_before']:.1f}];
const qAfter     = [{q['sales']['completeness_after']:.1f},  {q['hr']['completeness_after']:.1f},  {q['iot_sensor']['completeness_after']:.1f},  {q['financial']['completeness_after']:.1f}];
const qDupes     = [{q['sales']['rows_removed']}, {q['hr']['rows_removed']}, {q['iot_sensor']['rows_removed']}, {q['financial']['rows_removed']}];
const qRowBefore = [{q['sales']['rows_before']}, {q['hr']['rows_before']}, {q['iot_sensor']['rows_before']}, {q['financial']['rows_before']}];
const qRowAfter  = [{q['sales']['rows_after']},  {q['hr']['rows_after']},  {q['iot_sensor']['rows_after']},  {q['financial']['rows_after']}];

Plotly.newPlot('q-completeness',
  [
    {{ type:'bar', name:'Before', x:datasets, y:qBefore, marker:{{color:'rgba(239,68,68,.7)'}}, text:qBefore.map(v=>v.toFixed(1)+'%'), textposition:'outside' }},
    {{ type:'bar', name:'After',  x:datasets, y:qAfter,  marker:{{color:'rgba(6,214,160,.8)'}}, text:qAfter.map(v=>v.toFixed(1)+'%'),  textposition:'outside' }}
  ],
  {{...dark, barmode:'group', yaxis:{{...dark.yaxis, title:'Completeness (%)', range:[0,110]}}}}, cfg);

Plotly.newPlot('q-dupes',
  [{{ type:'bar', x:datasets, y:qDupes,
     marker:{{color:['#4f8ef7','#8b5cf6','#06d6a0','#f59e0b']}},
     text:qDupes, textposition:'outside' }}],
  {{...dark, yaxis:{{...dark.yaxis, title:'Duplicate Rows Removed'}}}}, cfg);

Plotly.newPlot('q-rows',
  [
    {{ type:'bar', name:'Before Cleaning', x:datasets, y:qRowBefore, marker:{{color:'rgba(79,142,247,.6)'}}, text:qRowBefore, textposition:'outside' }},
    {{ type:'bar', name:'After Cleaning',  x:datasets, y:qRowAfter,  marker:{{color:'rgba(6,214,160,.8)'}}, text:qRowAfter,  textposition:'outside' }}
  ],
  {{...dark, barmode:'group', yaxis:{{...dark.yaxis, title:'Row Count', range:[0,25]}}}}, cfg);

</script>
</body>
</html>"""


def _quality_card(name, q, color):
    before = q["completeness_before"]
    after  = q["completeness_after"]
    gain   = after - before
    pct    = min(after, 100)
    return f"""<div class="quality-card">
  <h4 style="color:{color}">{name}</h4>
  <div class="q-row"><span class="q-label">Rows Before</span><span class="q-val">{q['rows_before']}</span></div>
  <div class="q-row"><span class="q-label">Rows After</span><span class="q-val">{q['rows_after']}</span></div>
  <div class="q-row"><span class="q-label">Duplicates Removed</span><span class="q-val warn">{q['rows_removed']}</span></div>
  <div class="q-row"><span class="q-label">Null Fields Before</span><span class="q-val warn">{q['null_before']}</span></div>
  <div class="q-row"><span class="q-label">Null Fields After</span><span class="q-val {'up' if q['null_after']==0 else 'warn'}">{q['null_after']}</span></div>
  <div class="q-row"><span class="q-label">Completeness Gain</span><span class="q-val up">+{gain:.1f}%</span></div>
  <div class="prog-wrap">
    <div class="prog-label"><span>Completeness</span><span>{after:.1f}%</span></div>
    <div class="prog"><div class="prog-fill" style="width:{pct}%;background:{color}"></div></div>
  </div>
</div>"""


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    print("Loading cleaned datasets...")
    sales, hr, iot, fin, quality = load_all()
    print(f"  Sales: {len(sales)} records | HR: {len(hr)} | IoT: {len(iot)} | Financial: {len(fin)}")

    print("Generating dashboard HTML...")
    html = build_html(sales, hr, iot, fin, quality)

    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"Dashboard saved: {OUTPUT_FILE}")

    print("Opening in browser...")
    webbrowser.open(OUTPUT_FILE.as_uri())
    print("Done.")


if __name__ == "__main__":
    main()
