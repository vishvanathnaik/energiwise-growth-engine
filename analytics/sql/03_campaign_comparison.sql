-- Paid campaign comparison, ranked by cost per consultation (the optimisation metric, not CPL).
SELECT
  channel, campaign,
  ROUND(SUM(spend_eur), 0) AS spend_eur, SUM(clicks) AS clicks, SUM(leads) AS leads,
  SUM(qualified_leads) AS qualified_leads, SUM(consultations_booked) AS consultations, SUM(contracts) AS contracts,
  ROUND(1.0 * SUM(clicks) / NULLIF(SUM(impressions), 0), 4) AS ctr,
  ROUND(SUM(spend_eur) / NULLIF(SUM(clicks), 0), 2) AS cpc_eur,
  ROUND(SUM(spend_eur) / NULLIF(SUM(leads), 0), 2) AS cpl_eur,
  ROUND(1.0 * SUM(qualified_leads) / NULLIF(SUM(leads), 0), 3) AS qualified_share,
  ROUND(SUM(spend_eur) / NULLIF(SUM(consultations_booked), 0), 2) AS cost_per_consultation_eur,
  ROUND(SUM(spend_eur) / NULLIF(SUM(contracts), 0), 0) AS media_cac_eur
FROM daily_marketing_performance
WHERE spend_eur IS NOT NULL
GROUP BY channel, campaign
ORDER BY cost_per_consultation_eur;
