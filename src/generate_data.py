"""
Creates a synthetic, deliberately messy export of paid-media campaign data.

The numbers are simulated (fixed random seed) so the project can be shared
publicly without exposing any real client data.
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "ad_platform_export.csv"

# channel -> (ctr, conversion rate, cost per click, avg order value)
CHANNELS = {
    "Facebook":   (0.012, 0.031, 0.42, 38),
    "Instagram":  (0.010, 0.026, 0.48, 41),
    "Google Ads": (0.034, 0.048, 0.95, 52),
    "TikTok":     (0.009, 0.017, 0.29, 33),
}
CAMPAIGNS = [
    ("Spring Sale", "Conversions"), ("New Arrivals", "Conversions"),
    ("Brand Awareness", "Awareness"), ("Retargeting", "Conversions"),
    ("Eid Collection", "Conversions"), ("Lead Gen Webinar", "Leads"),
]
dates = pd.date_range("2026-01-01", "2026-06-30", freq="D")

rows = []
for channel, (ctr, cvr, cpc, aov) in CHANNELS.items():
    for name, objective in CAMPAIGNS:
        if name == "Lead Gen Webinar" and channel == "TikTok":
            continue
        boost = {"Retargeting": 1.8, "Brand Awareness": 0.35,
                 "Eid Collection": 1.3}.get(name, 1.0)
        for d in dates:
            # Eid Collection only runs in March
            if name == "Eid Collection" and d.month != 3:
                continue
            season = 1 + 0.25 * np.sin(d.dayofyear / 365 * 2 * np.pi)
            weekend = 1.15 if d.dayofweek >= 5 else 1.0
            impressions = int(rng.normal(9000, 1800) * season * weekend)
            impressions = max(impressions, 500)
            clicks = rng.binomial(impressions, ctr * rng.uniform(0.8, 1.2))
            conversions = rng.binomial(max(clicks, 1),
                                       min(cvr * boost * rng.uniform(0.7, 1.3), 0.5))
            spend = round(clicks * cpc * rng.uniform(0.85, 1.15), 2)
            revenue = round(conversions * aov * rng.uniform(0.8, 1.2), 2)
            if objective == "Leads":
                revenue = 0.0
            rows.append([d, channel, f"{name} - {channel}", objective,
                         impressions, clicks, spend, conversions, revenue])

df = pd.DataFrame(rows, columns=["date", "channel", "campaign", "objective",
                                 "impressions", "clicks", "spend",
                                 "conversions", "revenue"])

# --- make it look like a real, messy export -------------------------------
n = len(df)
df["date"] = df["date"].dt.strftime("%Y-%m-%d")
idx = rng.choice(n, n // 6, replace=False)
df.loc[idx, "date"] = pd.to_datetime(df.loc[idx, "date"]).dt.strftime("%d/%m/%Y")

channel_variants = {"Facebook": ["facebook", "FB", "Facebook "],
                    "Google Ads": ["google ads", "Google", "GOOGLE ADS"],
                    "Instagram": ["instagram", "IG"], "TikTok": ["tiktok", "Tik Tok"]}
for ch, variants in channel_variants.items():
    mask = df["channel"].eq(ch) & (rng.random(n) < 0.12)
    df.loc[mask, "channel"] = rng.choice(variants, mask.sum())

df["spend"] = df["spend"].astype(object)
idx = rng.choice(n, n // 10, replace=False)
df.loc[idx, "spend"] = df.loc[idx, "spend"].map(lambda v: f"${v:,.2f}")

for col in ["clicks", "spend", "revenue"]:
    df.loc[rng.choice(n, 40, replace=False), col] = np.nan

df = pd.concat([df, df.sample(120, random_state=1)])           # duplicates
bad = df.sample(15, random_state=2).copy()
bad["clicks"] = bad["impressions"] * 3                          # impossible rows
df = pd.concat([df, bad]).sample(frac=1, random_state=3)

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Wrote {len(df):,} rows to {OUT.relative_to(ROOT)}")
