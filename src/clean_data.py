"""
Cleans the raw ad-platform export and loads it into SQLite.

Steps
1. Standardise dates written in two formats
2. Map channel name variants to one label
3. Turn "$1,234.50" style text into numbers
4. Drop exact duplicates and rows where clicks > impressions
5. Fill missing clicks/spend/revenue with sensible estimates
6. Add CTR, CPC, CVR, CPA and ROAS columns
"""
from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ad_platform_export.csv"
CLEAN = ROOT / "data" / "processed" / "campaigns_clean.csv"
DB = ROOT / "data" / "processed" / "marketing.db"

log = []
df = pd.read_csv(RAW)
log.append(("Rows in raw export", len(df)))

# 1. dates
iso = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
dmy = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
df["date"] = iso.fillna(dmy)
log.append(("Dates converted from dd/mm/yyyy", int(iso.isna().sum())))

# 2. channels
channel_map = {"facebook": "Facebook", "fb": "Facebook",
               "instagram": "Instagram", "ig": "Instagram",
               "google ads": "Google Ads", "google": "Google Ads",
               "tiktok": "TikTok", "tik tok": "TikTok"}
before = df["channel"].nunique()
df["channel"] = df["channel"].str.strip().str.lower().map(channel_map)
log.append(("Channel spellings merged", f"{before} -> {df['channel'].nunique()}"))

# 3. currency text
df["spend"] = pd.to_numeric(df["spend"].astype(str)
                            .str.replace(r"[$,]", "", regex=True), errors="coerce")

# 4. duplicates and impossible rows
dupes = df.duplicated().sum()
df = df.drop_duplicates()
log.append(("Exact duplicate rows removed", int(dupes)))
bad = (df["clicks"] > df["impressions"]).sum()
df = df[~(df["clicks"] > df["impressions"])]
log.append(("Rows removed (clicks > impressions)", int(bad)))

# 5. missing values: estimate from the campaign's own median ratios
for col in ["clicks", "spend", "revenue"]:
    log.append((f"Missing {col} filled", int(df[col].isna().sum())))
ctr = (df["clicks"] / df["impressions"]).groupby(df["campaign"]).transform("median")
df["clicks"] = df["clicks"].fillna((df["impressions"] * ctr).round())
cpc = (df["spend"] / df["clicks"]).groupby(df["campaign"]).transform("median")
df["spend"] = df["spend"].fillna((df["clicks"] * cpc).round(2))
rpc = (df["revenue"] / df["conversions"].replace(0, np.nan)).groupby(df["campaign"]).transform("median")
df["revenue"] = df["revenue"].fillna((df["conversions"] * rpc.fillna(0)).round(2))

df["clicks"] = df["clicks"].astype(int)
df["campaign_name"] = df["campaign"].str.split(" - ").str[0]

# 6. KPIs
df["ctr"] = df["clicks"] / df["impressions"]
df["cpc"] = df["spend"] / df["clicks"].replace(0, np.nan)
df["cvr"] = df["conversions"] / df["clicks"].replace(0, np.nan)
df["cpa"] = df["spend"] / df["conversions"].replace(0, np.nan)
df["roas"] = df["revenue"] / df["spend"].replace(0, np.nan)

df = df.sort_values(["date", "channel", "campaign"]).reset_index(drop=True)
log.append(("Rows in clean dataset", len(df)))

CLEAN.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(CLEAN, index=False)
with sqlite3.connect(DB) as con:
    df.assign(date=df["date"].dt.strftime("%Y-%m-%d")).to_sql(
        "campaign_daily", con, if_exists="replace", index=False)

pd.DataFrame(log, columns=["step", "result"]).to_csv(
    ROOT / "data" / "processed" / "cleaning_log.csv", index=False)
for step, result in log:
    print(f"{step:<40} {result}")
