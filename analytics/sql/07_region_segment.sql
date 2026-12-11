-- Region x segment view from lead-level data.
SELECT region, segment, COUNT(*) AS leads, SUM(qualified) AS qualified, SUM(consultation_booked) AS consultations,
       SUM(contract_signed) AS contracts, ROUND(SUM(contract_value_eur), 0) AS revenue_eur,
       ROUND(AVG(contract_signed), 3) AS lead_to_contract
FROM leads GROUP BY region, segment ORDER BY region, segment;
