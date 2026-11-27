"""Builds a one-page dashboard image (reports/dashboard.png) for sharing."""
from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

ROOT = Path(__file__).resolve().parents[1]
with sqlite3.connect(ROOT / "data" / "processed" / "marketing.db") as con:
    d = pd.read_sql("SELECT * FROM campaign_daily", con, parse_dates=["date"])
rev = d[d["objective"] != "Leads"]

NAVY, TEAL, AMBER, GREY, BG = "#16324F", "#2A9D8F", "#E9A23B", "#8A99A8", "#F6F8FA"
COLORS = {"Facebook": "#3B5B92", "Instagram": "#C1447E", "Google Ads": TEAL, "TikTok": AMBER}
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold",
                     "axes.titlesize": 11, "axes.titlelocation": "left"})

fig = plt.figure(figsize=(16, 9), facecolor=BG)
fig.text(0.03, 0.94, "Marketing Campaign Performance Dashboard", fontsize=22,
         weight="bold", color=NAVY)
fig.text(0.03, 0.905, "Paid media across Facebook, Instagram, Google Ads and TikTok  ·  "
         "Jan–Jun 2026  ·  simulated data", fontsize=11, color=GREY)

kpis = [("Spend (sales)", f"${rev['spend'].sum()/1000:,.0f}k"),
        ("Revenue", f"${rev['revenue'].sum()/1000:,.0f}k"),
        ("ROAS", f"{rev['revenue'].sum()/rev['spend'].sum():.2f}x"),
        ("Conversions", f"{rev['conversions'].sum():,.0f}"),
        ("Avg CPA", f"${rev['spend'].sum()/rev['conversions'].sum():.2f}"),
        ("CTR", f"{d['clicks'].sum()/d['impressions'].sum():.2%}")]
for i, (label, value) in enumerate(kpis):
    ax = fig.add_axes([0.03 + i * 0.159, 0.74, 0.145, 0.13])
    ax.set_facecolor("white"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#DDE3E8")
    ax.text(0.08, 0.68, label.upper(), fontsize=9, color=GREY, weight="bold")
    ax.text(0.08, 0.22, value, fontsize=22, color=NAVY, weight="bold")

def panel(rect, title):
    ax = fig.add_axes(rect); ax.set_facecolor("white"); ax.set_title(title, pad=10)
    return ax

# monthly revenue vs spend
m = rev.groupby(rev["date"].dt.to_period("M"))[["spend", "revenue"]].sum()
ax = panel([0.10, 0.40, 0.38, 0.27], "Monthly spend vs revenue")
ax.plot(m.index.strftime("%b"), m["revenue"], marker="o", color=TEAL, lw=2.5, label="Revenue")
ax.plot(m.index.strftime("%b"), m["spend"], marker="o", color=GREY, lw=2.5, label="Spend")
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${v/1000:.0f}k"))
ax.set_ylim(0); ax.legend(frameon=False)

# ROAS by channel
c = rev.groupby("channel")[["spend", "revenue"]].sum()
c["roas"] = c["revenue"] / c["spend"]; c = c.sort_values("roas")
ax = panel([0.56, 0.40, 0.40, 0.27], "ROAS by channel")
b = ax.barh(c.index, c["roas"], color=[COLORS[i] for i in c.index])
ax.bar_label(b, labels=[f"{v:.2f}x" for v in c["roas"]], padding=4)
ax.set_xlim(0, c["roas"].max() * 1.2)

# ROAS by campaign
k = d.groupby("campaign_name")[["spend", "revenue"]].sum()
k = k[k["revenue"] > 0]; k["roas"] = k["revenue"] / k["spend"]; k = k.sort_values("roas")
ax = panel([0.10, 0.06, 0.38, 0.25], "ROAS by campaign")
b = ax.barh(k.index, k["roas"], color=[AMBER if v < 1 else NAVY for v in k["roas"]])
ax.bar_label(b, labels=[f"{v:.2f}x" for v in k["roas"]], padding=4)
ax.axvline(1, color=GREY, ls="--", lw=1); ax.set_xlim(0, k["roas"].max() * 1.2)

# spend share
s = rev.groupby("channel")["spend"].sum().sort_values()
ax = panel([0.56, 0.06, 0.40, 0.25], "Share of spend vs share of revenue (sales campaigns)")
rv = rev.groupby("channel")["revenue"].sum().reindex(s.index)
y = range(len(s))
ax.barh([i + 0.2 for i in y], s / s.sum(), 0.4, color=GREY, label="Spend share")
ax.barh([i - 0.2 for i in y], rv / rv.sum(), 0.4, color=TEAL, label="Revenue share")
ax.set_yticks(list(y), s.index)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.legend(frameon=False, loc="lower right")

out = ROOT / "reports" / "dashboard.png"
fig.savefig(out, dpi=120, facecolor=BG)
print(f"Saved {out.relative_to(ROOT)}")
