-- Weekly trend by channel (for time-series charts).
SELECT week_start, channel, ROUND(SUM(spend_eur), 2) AS spend_eur, SUM(sessions) AS sessions, SUM(leads) AS leads,
       SUM(qualified_leads) AS qualified_leads, SUM(consultations_booked) AS consultations, SUM(contracts) AS contracts
FROM daily_marketing_performance
GROUP BY week_start, channel
ORDER BY week_start, channel;
