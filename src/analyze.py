"""
Runs the SQL in sql/analysis_queries.sql, then builds:
- reports/charts/*.png        charts for the README and LinkedIn
- reports/campaign_report.xlsx a KPI report with one sheet per question
"""
from pathlib import Path
import re
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "marketing.db"
SQL = (ROOT / "sql" / "analysis_queries.sql").read_text()
CHARTS = ROOT / "reports" / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# split the SQL file on "-- name: x" markers
queries = dict(re.findall(r"-- name: (\w+)\n(.*?);", SQL, flags=re.S))
with sqlite3.connect(DB) as con:
    results = {name: pd.read_sql(q, con) for name, q in queries.items()}
    daily = pd.read_sql("SELECT * FROM campaign_daily", con, parse_dates=["date"])

# ---------------------------------------------------------------- charts
NAVY, TEAL, AMBER, GREY = "#16324F", "#2A9D8F", "#E9A23B", "#8A99A8"
COLORS = {"Facebook": "#3B5B92", "Instagram": "#C1447E",
          "Google Ads": TEAL, "TikTok": AMBER}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlesize": 12})

ch = results["channel_summary"]
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.barh(ch["channel"], ch["roas"], color=[COLORS[c] for c in ch["channel"]])
ax.invert_yaxis()
ax.bar_label(bars, labels=[f"{v:.2f}x" for v in ch["roas"]], padding=4)
ax.axvline(1, color=GREY, ls="--", lw=1)
ax.set_title("Return on ad spend by channel")
ax.set_xlabel("Revenue per $1 spent")
fig.tight_layout(); fig.savefig(CHARTS / "roas_by_channel.png", dpi=160); plt.close(fig)

m = results["monthly_trend"]
fig, ax = plt.subplots(figsize=(7, 4))
x = range(len(m))
ax.bar([i - 0.2 for i in x], m["spend"], 0.4, label="Spend", color=GREY)
ax.bar([i + 0.2 for i in x], m["revenue"], 0.4, label="Revenue", color=TEAL)
ax.set_xticks(list(x), pd.to_datetime(m["month"]).dt.strftime("%b"))
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${v/1000:.0f}k"))
ax2 = ax.twinx()
ax2.plot(list(x), m["roas"], color=NAVY, marker="o", label="ROAS")
ax2.set_ylabel("ROAS"); ax2.spines["top"].set_visible(False)
ax2.set_ylim(0, 4)
for i, v in zip(x, m["roas"]):
    ax2.annotate(f"{v:.2f}x", (i, v), textcoords="offset points",
                 xytext=(0, 7), ha="center", fontsize=8, color=NAVY)
ax.set_title("Monthly spend, revenue and ROAS (Jan–Jun 2026)")
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig(CHARTS / "monthly_trend.png", dpi=160); plt.close(fig)

cs = results["campaign_summary"]
cs_rev = cs[cs["objective"] != "Leads"]
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.barh(cs_rev["campaign_name"], cs_rev["roas"], color=NAVY)
ax.invert_yaxis()
ax.bar_label(bars, labels=[f"{v:.2f}x" for v in cs_rev["roas"]], padding=4)
ax.axvline(1, color=GREY, ls="--", lw=1)
ax.set_title("ROAS by campaign")
fig.tight_layout(); fig.savefig(CHARTS / "roas_by_campaign.png", dpi=160); plt.close(fig)

mat = results["channel_campaign_matrix"].pivot(index="campaign_name",
                                               columns="channel", values="roas")
fig, ax = plt.subplots(figsize=(7, 3.8))
im = ax.imshow(mat.values, cmap="BuGn", aspect="auto")
ax.set_xticks(range(len(mat.columns)), mat.columns)
ax.set_yticks(range(len(mat.index)), mat.index)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        v = mat.values[i, j]
        if pd.notna(v):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    color="white" if v > mat.values[~pd.isna(mat.values)].mean() else NAVY)
ax.set_title("ROAS heatmap: campaign × channel")
ax.spines[:].set_visible(False)
fig.tight_layout(); fig.savefig(CHARTS / "roas_heatmap.png", dpi=160); plt.close(fig)

# ---------------------------------------------------------------- KPIs
rev = daily[daily["objective"] != "Leads"]
lead = daily[daily["objective"] == "Leads"]
kpis = pd.DataFrame({
    "KPI": ["Spend (sales campaigns)", "Revenue", "ROAS", "Conversions",
            "Average CPA", "Click-through rate (all)", "Conversion rate",
            "Lead gen spend", "Leads", "Cost per lead"],
    "Value": [rev["spend"].sum(), rev["revenue"].sum(),
              rev["revenue"].sum() / rev["spend"].sum(),
              int(rev["conversions"].sum()),
              rev["spend"].sum() / rev["conversions"].sum(),
              daily["clicks"].sum() / daily["impressions"].sum(),
              rev["conversions"].sum() / rev["clicks"].sum(),
              lead["spend"].sum(), int(lead["conversions"].sum()),
              lead["spend"].sum() / lead["conversions"].sum()],
})
results = {"kpi_overview": kpis, **results}

# ---------------------------------------------------------------- Excel
out = ROOT / "reports" / "campaign_report.xlsx"
sheet_names = {"kpi_overview": "KPI Overview", "channel_summary": "By Channel",
               "campaign_summary": "By Campaign", "monthly_trend": "Monthly Trend",
               "weekday_performance": "By Weekday", "lead_gen": "Lead Gen",
               "channel_campaign_matrix": "Channel x Campaign"}
cleaning = pd.read_csv(ROOT / "data" / "processed" / "cleaning_log.csv")
with pd.ExcelWriter(out, engine="openpyxl") as xw:
    for key, sheet in sheet_names.items():
        results[key].to_excel(xw, sheet_name=sheet, index=False)
    cleaning.to_excel(xw, sheet_name="Data Cleaning Log", index=False)

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
wb = load_workbook(out)
for ws in wb.worksheets:
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="16324F")
        cell.alignment = Alignment(horizontal="center")
    for col in ws.columns:
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(width + 2, 12), 40)
    ws.freeze_panes = "A2"
ws = wb["KPI Overview"]
fmt = ["$#,##0", "$#,##0", '0.00"x"', "#,##0", "$#,##0.00", "0.00%", "0.00%",
       "$#,##0", "#,##0", "$#,##0.00"]
for row, f in zip(ws.iter_rows(min_row=2, min_col=2, max_col=2), fmt):
    row[0].number_format = f
wb.save(out)

for name, df in results.items():
    print(f"\n== {name} ==\n{df.to_string(index=False)}")
