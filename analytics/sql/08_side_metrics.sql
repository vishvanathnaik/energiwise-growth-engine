-- Side metrics that are NOT part of the strict funnel chain.
SELECT ROUND(1.0*SUM(qualified_leads)/SUM(leads),4) AS qualified_share_of_leads,
       ROUND(1.0*SUM(calculator_starts)/SUM(sessions),4) AS calculator_start_rate,
       ROUND(1.0*SUM(calculator_completes)/NULLIF(SUM(calculator_starts),0),4) AS calculator_completion_rate
FROM daily_marketing_performance;
