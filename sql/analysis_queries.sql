-- Marketing Campaign Performance Analysis
-- Table: campaign_daily (one row per campaign, channel and day)

-- name: channel_summary
-- Which channel gives the best return on spend?
SELECT
    channel,
    SUM(impressions)                                   AS impressions,
    SUM(clicks)                                        AS clicks,
    ROUND(SUM(spend), 2)                               AS spend,
    SUM(conversions)                                   AS conversions,
    ROUND(SUM(revenue), 2)                             AS revenue,
    ROUND(100.0 * SUM(clicks) / SUM(impressions), 2)   AS ctr_pct,
    ROUND(SUM(spend) / SUM(clicks), 2)                 AS cpc,
    ROUND(100.0 * SUM(conversions) / SUM(clicks), 2)   AS cvr_pct,
    ROUND(SUM(spend) / SUM(conversions), 2)            AS cpa,
    ROUND(SUM(revenue) / SUM(spend), 2)                AS roas
FROM campaign_daily
WHERE objective <> 'Leads'
GROUP BY channel
ORDER BY roas DESC;

-- name: campaign_summary
-- Ranking of campaigns by return on ad spend
SELECT
    campaign_name,
    objective,
    ROUND(SUM(spend), 2)                    AS spend,
    SUM(conversions)                        AS conversions,
    ROUND(SUM(revenue), 2)                  AS revenue,
    ROUND(SUM(spend) / SUM(conversions), 2) AS cpa,
    ROUND(SUM(revenue) / SUM(spend), 2)     AS roas
FROM campaign_daily
GROUP BY campaign_name, objective
ORDER BY roas DESC;

-- name: monthly_trend
-- Month-by-month spend, revenue and ROAS (revenue campaigns only)
SELECT
    SUBSTR(date, 1, 7)                   AS month,
    ROUND(SUM(spend), 2)                 AS spend,
    ROUND(SUM(revenue), 2)               AS revenue,
    SUM(conversions)                     AS conversions,
    ROUND(SUM(revenue) / SUM(spend), 2)  AS roas
FROM campaign_daily
WHERE objective <> 'Leads'
GROUP BY month
ORDER BY month;

-- name: weekday_performance
-- Do weekends convert better?
SELECT
    CASE CAST(STRFTIME('%w', date) AS INTEGER)
        WHEN 0 THEN '7 Sun' WHEN 1 THEN '1 Mon' WHEN 2 THEN '2 Tue'
        WHEN 3 THEN '3 Wed' WHEN 4 THEN '4 Thu' WHEN 5 THEN '5 Fri'
        ELSE '6 Sat' END                             AS weekday,
    ROUND(AVG(clicks), 1)                            AS avg_daily_clicks,
    ROUND(100.0 * SUM(conversions) / SUM(clicks), 2) AS cvr_pct,
    ROUND(SUM(revenue) / SUM(spend), 2)              AS roas
FROM campaign_daily
WHERE objective <> 'Leads'
GROUP BY weekday
ORDER BY weekday;

-- name: lead_gen
-- Lead campaign: cost per lead by channel
SELECT
    channel,
    ROUND(SUM(spend), 2)                    AS spend,
    SUM(conversions)                        AS leads,
    ROUND(SUM(spend) / SUM(conversions), 2) AS cost_per_lead
FROM campaign_daily
WHERE objective = 'Leads'
GROUP BY channel
ORDER BY cost_per_lead;

-- name: channel_campaign_matrix
-- ROAS for every channel and campaign pair (revenue campaigns only)
SELECT
    campaign_name,
    channel,
    ROUND(SUM(revenue) / SUM(spend), 2) AS roas
FROM campaign_daily
WHERE objective <> 'Leads'
GROUP BY campaign_name, channel
ORDER BY campaign_name, channel;
