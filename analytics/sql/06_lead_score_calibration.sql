-- Does the lead score predict outcomes? (Validates the scoring model; strict subset conversions.)
SELECT lead_grade, COUNT(*) AS leads, ROUND(AVG(lead_score), 1) AS avg_score,
       ROUND(AVG(consultation_booked), 3) AS lead_to_consultation,
       ROUND(1.0 * SUM(contract_signed) / NULLIF(SUM(consultation_held), 0), 3) AS held_to_contract,
       ROUND(AVG(contract_signed), 3) AS lead_to_contract,
       ROUND(AVG(CASE WHEN contract_signed = 1 THEN contract_value_eur END), 0) AS avg_contract_value_eur
FROM leads GROUP BY lead_grade ORDER BY lead_grade;
