<p align="center">
  <img src="assets/banner.png" alt="Marketing Campaign Performance Analytics" width="100%"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Pandas-Data%20Cleaning-150458?style=flat-square&logo=pandas&logoColor=white" alt="Pandas"/>
  <img src="https://img.shields.io/badge/SQL-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite"/>
  <img src="https://img.shields.io/badge/Excel-KPI%20Report-217346?style=flat-square&logo=microsoftexcel&logoColor=white" alt="Excel"/>
  <img src="https://img.shields.io/badge/Power%20BI-Ready-F2C811?style=flat-square&logo=powerbi&logoColor=black" alt="Power BI ready"/>
  <a href="../../actions/workflows/run-pipeline.yml"><img src="https://github.com/freelanceujala-data/campaign-analytics/actions/workflows/run-pipeline.yml/badge.svg" alt="Pipeline status"/></a>
</p>

<p align="center">
  <b>An end-to-end marketing analytics project:</b> six months of paid-media data from Facebook, Instagram, Google Ads and TikTok,<br/>
  taken from a messy ad-platform export to a clean database, SQL analysis, an Excel KPI report, a dashboard and budget recommendations.
</p>

<p align="center">
  <a href="#-the-business-question">Business question</a> •
  <a href="#-how-it-works">How it works</a> •
  <a href="#-key-results">Key results</a> •
  <a href="#-insights">Insights</a> •
  <a href="#-recommendations">Recommendations</a> •
  <a href="#-run-it-yourself">Run it</a>
</p>

---

## 📊 Dashboard

![Marketing Campaign Performance Dashboard](reports/dashboard.png)

> **About the data:** the dataset is simulated with a fixed random seed (`src/generate_data.py`), so the project can be shared publicly without exposing real client data. It is built to behave like a real platform export, including the usual problems.

---

## 🎯 The business question

A digital marketing team runs **six campaigns across four channels**. Before planning the next quarter, they want to know:

1. 💰 Which channels and campaigns actually return the money spent on them?
2. 🕳️ Where is budget being wasted?
3. 📅 Are there timing patterns (month, weekday) worth acting on?

---

## ⚙️ How it works

```mermaid
flowchart LR
    A["📥 Raw export<br/>3,698 rows<br/><i>messy CSV</i>"] --> B["🧹 Clean & validate<br/><b>Python + Pandas</b><br/>clean_data.py"]
    B --> C["🗄️ SQLite database<br/>3,563 clean rows<br/>+ KPI columns"]
    C --> D["🔎 SQL analysis<br/>analysis_queries.sql"]
    D --> E["📈 Charts<br/>Matplotlib"]
    D --> F["📗 Excel KPI report<br/>8 sheets"]
    C --> G["🖼️ Dashboard<br/>dashboard.png"]
    C -.-> H["📊 Power BI<br/>(optional)"]
```

### Step 1: Cleaning the data (Python + Pandas)

The raw export (`data/raw/ad_platform_export.csv`) had the same problems you see in real platform exports:

| Problem | Fix | Rows affected |
|---|---|---:|
| Dates in two formats (`2026-03-14` and `14/03/2026`) | Parsed both and merged them into one date column | 611 |
| 14 spellings of 4 channel names (`FB`, `IG`, `Tik Tok`, `GOOGLE ADS`…) | Mapped every variant to one label | — |
| Spend stored as text (`$1,234.50`) | Stripped symbols and converted to numbers | 368 |
| Exact duplicate rows | Removed | 120 |
| Impossible rows (clicks greater than impressions) | Removed | 15 |
| Missing clicks, spend and revenue | Estimated from each campaign's own median ratios | 40 each |

The clean table (**3,563 rows**) gets **CTR, CPC, conversion rate, CPA and ROAS** columns and is loaded into a SQLite database. Every step is logged in the **Data Cleaning Log** sheet of the Excel report.

### Step 2: Analysis (SQL)

All the analysis queries are in [`sql/analysis_queries.sql`](sql/analysis_queries.sql):

| Query | Answers |
|---|---|
| `channel_summary` | Which channel gives the best return on spend? |
| `campaign_summary` | How do the campaigns rank by ROAS and CPA? |
| `monthly_trend` | How do spend, revenue and ROAS move month by month? |
| `weekday_performance` | Do weekends convert better? |
| `lead_gen` | What does a lead cost on each channel? |
| `channel_campaign_matrix` | ROAS for every campaign × channel pair |

### Step 3: Reporting

- 📗 **[`reports/campaign_report.xlsx`](reports/campaign_report.xlsx)**: formatted KPI report with 8 sheets (KPI Overview, By Channel, By Campaign, Monthly Trend, By Weekday, Lead Gen, Channel x Campaign, Data Cleaning Log)
- 🖼️ **[`reports/dashboard.png`](reports/dashboard.png)**: one-page dashboard for stakeholders
- 📈 **[`reports/charts/`](reports/charts)**: individual charts for presentations and posts

---

## 🏆 Key results

<table>
  <tr>
    <td align="center"><b>Spend</b><br/><sub>sales campaigns</sub><br/><h3>$374k</h3></td>
    <td align="center"><b>Revenue</b><br/><sub>&nbsp;</sub><br/><h3>$1.01M</h3></td>
    <td align="center"><b>ROAS</b><br/><sub>revenue per $1</sub><br/><h3>2.70x</h3></td>
    <td align="center"><b>Conversions</b><br/><sub>&nbsp;</sub><br/><h3>21,128</h3></td>
    <td align="center"><b>Avg CPA</b><br/><sub>cost per sale</sub><br/><h3>$17.72</h3></td>
    <td align="center"><b>Cost per lead</b><br/><sub>webinar campaign</sub><br/><h3>$18.60</h3></td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%"><img src="reports/charts/roas_by_channel.png" alt="ROAS by channel"/></td>
    <td width="50%"><img src="reports/charts/roas_by_campaign.png" alt="ROAS by campaign"/></td>
  </tr>
  <tr>
    <td width="50%"><img src="reports/charts/monthly_trend.png" alt="Monthly trend"/></td>
    <td width="50%"><img src="reports/charts/roas_heatmap.png" alt="ROAS heatmap"/></td>
  </tr>
</table>

---

## 💡 Insights

| | Finding |
|:-:|---|
| 🥇 | **Retargeting is the strongest campaign by far:** 4.73x ROAS and a $10.20 CPA, about half the cost per sale of the prospecting campaigns (Spring Sale and New Arrivals, around $19). |
| 📘 | **Facebook gives the best return per dollar** (2.85x ROAS, $13.31 CPA). Google Ads is close behind (2.78x) and drives most of the volume, taking 73% of sales spend. |
| 🎵 | **TikTok has the cheapest clicks ($0.29) but the weakest conversion rate (1.80%)**, so it comes last on ROAS at 2.05x. Cheap traffic isn't cheap sales. |
| 📢 | **Brand Awareness returns 0.89x.** That's expected for an awareness campaign, so it should be judged on reach and the lift it gives later campaigns, not on direct sales. |
| 🌙 | **March was the best month for revenue**, up 55% on February with the highest monthly ROAS (2.79x). The Eid Collection, which ran only in March, returned 3.43x. |
| 📅 | **Weekends bring about 13% more clicks but no better conversion rate.** Raising weekend bids would buy more traffic, not more sales. Tuesday has the best conversion rate (4.10%). |
| 🎓 | **For lead generation, Facebook delivers leads at $13.56 each**, against about $19–20 on Google Ads and Instagram. |

---

## ✅ Recommendations

1. **Shift part of the prospecting budget into retargeting**, as far as audience size allows.
2. **Test a larger share of budget on Facebook** for both sales and lead campaigns.
3. **Keep TikTok for top-of-funnel reach, but optimise it for conversions** or cap its spend until the conversion rate improves.
4. **Report Brand Awareness on reach and assisted conversions**, not ROAS.
5. **Plan seasonal pushes like Eid in advance.** They produced the best returns of the period.

---

## 📁 Project structure

```
campaign-analytics/
├── data/
│   ├── raw/ad_platform_export.csv      messy export (input)
│   └── processed/                      clean CSV, SQLite DB, cleaning log
├── sql/analysis_queries.sql            all analysis queries
├── src/
│   ├── generate_data.py                builds the simulated export
│   ├── clean_data.py                   cleaning + KPI columns + SQLite load
│   ├── analyze.py                      runs SQL, charts, Excel report
│   ├── dashboard.py                    one-page dashboard image
│   └── make_banner.py                  README banner
├── reports/
│   ├── campaign_report.xlsx            KPI report (8 sheets)
│   ├── dashboard.png
│   └── charts/
├── assets/banner.png
├── .github/workflows/run-pipeline.yml  runs the pipeline on every push and saves the outputs
├── requirements.txt
└── run_all.sh
```

---

## 🚀 Run it yourself

```bash
git clone https://github.com/freelanceujala-data/campaign-analytics.git
cd campaign-analytics
pip install -r requirements.txt
bash run_all.sh
```

The whole pipeline runs in a few seconds and rebuilds every file in `data/processed/` and `reports/`. Because the data generator uses a fixed seed, the results are identical on every run. The same pipeline also runs automatically on GitHub Actions on every push (see the badge at the top).

**Power BI:** connect to `data/processed/campaigns_clean.csv`. The KPI columns (CTR, CPC, CVR, CPA, ROAS) are ready to use.

---

## 👩‍💻 Author

**Ujala Gul**, Data Analyst · Marketing & Business Analytics

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Ujala%20Gul-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/ujalagul/)
[![GitHub](https://img.shields.io/badge/GitHub-freelanceujala--data-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/freelanceujala-data)

<sub>⭐ If you found this project useful, consider giving it a star.</sub>
