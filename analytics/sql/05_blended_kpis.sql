-- Blended KPIs including NON-MEDIA marketing costs (content, tooling, testing, referral rewards).
-- Blended CAC = (media spend + non-media marketing cost) / contracts. Media-only CAC is shown for comparison.
WITH m AS (SELECT SUM(spend_eur) media, SUM(leads) leads, SUM(qualified_leads) q, SUM(consultations_booked) cons,
                  SUM(contracts) contracts, SUM(revenue_eur) revenue FROM daily_marketing_performance),
     n AS (SELECT SUM(amount_eur) nonmedia FROM non_media_costs)
SELECT ROUND(media, 0) AS media_spend_eur, ROUND(nonmedia, 0) AS non_media_cost_eur, ROUND(media + nonmedia, 0) AS total_marketing_cost_eur,
       leads, q AS qualified_leads, cons AS consultations, contracts, ROUND(revenue, 0) AS revenue_eur,
       ROUND((media + nonmedia) / NULLIF(leads, 0), 2) AS blended_cpl_eur,
       ROUND((media + nonmedia) / NULLIF(cons, 0), 2) AS blended_cost_per_consultation_eur,
       ROUND(media / NULLIF(contracts, 0), 0) AS media_cac_eur,
       ROUND((media + nonmedia) / NULLIF(contracts, 0), 0) AS blended_cac_eur,
       ROUND(revenue / NULLIF(media + nonmedia, 0), 2) AS revenue_to_marketing_cost,
       ROUND(revenue / NULLIF(contracts, 0), 0) AS avg_contract_value_eur
FROM m, n;
