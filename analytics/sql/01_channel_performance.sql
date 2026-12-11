-- Channel performance. Ratio metrics use NULLIF to avoid division by zero, and paid-media metrics
-- (CTR, CPC, CPM, CPL, ROAS) are only computed where the inputs exist (spend/impressions not NULL).
SELECT
  channel,
  ROUND(SUM(spend_eur), 2)                                               AS spend_eur,
  SUM(impressions)                                                       AS impressions,
  SUM(clicks)                                                            AS clicks,
  SUM(sessions)                                                          AS sessions,
  SUM(leads)                                                             AS leads,
  SUM(qualified_leads)                                                   AS qualified_leads,
  SUM(consultations_booked)                                              AS consultations,
  SUM(contracts)                                                         AS contracts,
  ROUND(SUM(revenue_eur), 0)                                             AS revenue_eur,
  ROUND(1.0 * SUM(clicks) / NULLIF(SUM(impressions), 0), 4)              AS ctr,
  ROUND(SUM(spend_eur) / NULLIF(SUM(clicks), 0), 2)                      AS cpc_eur,
  ROUND(1000.0 * SUM(spend_eur) / NULLIF(SUM(impressions), 0), 2)        AS cpm_eur,
  ROUND(1.0 * SUM(leads) / NULLIF(SUM(sessions), 0), 4)                  AS session_to_lead_cvr,
  ROUND(SUM(spend_eur) / NULLIF(SUM(leads), 0), 2)                       AS cpl_eur,
  ROUND(SUM(spend_eur) / NULLIF(SUM(qualified_leads), 0), 2)             AS cost_per_qualified_lead_eur,
  ROUND(SUM(spend_eur) / NULLIF(SUM(consultations_booked), 0), 2)        AS cost_per_consultation_eur,
  ROUND(SUM(spend_eur) / NULLIF(SUM(contracts), 0), 0)                   AS media_cac_eur,
  ROUND(SUM(revenue_eur) / NULLIF(SUM(spend_eur), 0), 2)                 AS roas_revenue
FROM daily_marketing_performance
GROUP BY channel
ORDER BY spend_eur DESC NULLS LAST, leads DESC;
