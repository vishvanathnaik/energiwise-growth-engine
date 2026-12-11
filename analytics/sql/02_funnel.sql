-- Website + sales funnel (all channels). Strict chain: every step is a subset of the previous one,
-- so each step_rate = step / previous step uses a compatible denominator.
-- Lead qualification is NOT a chain step (consultations can come from non-qualified leads);
-- it is reported separately as qualified_share_of_leads. Calculator usage is a parallel micro-conversion.
WITH t AS (
  SELECT SUM(sessions) s, SUM(lead_form_starts) fs, SUM(leads) l, SUM(qualified_leads) q,
         SUM(consultations_booked) cb, SUM(consultations_held) ch, SUM(contracts) c,
         SUM(calculator_starts) cs, SUM(calculator_completes) cc
  FROM daily_marketing_performance
)
SELECT 1 AS step_no, 'Sessions' AS step, s AS volume, NULL AS step_rate, 1.0 AS rate_from_sessions FROM t
UNION ALL SELECT 2, 'Lead form starts', fs, ROUND(1.0*fs/s,4), ROUND(1.0*fs/s,4) FROM t
UNION ALL SELECT 3, 'Leads (form submitted)', l, ROUND(1.0*l/fs,4), ROUND(1.0*l/s,4) FROM t
UNION ALL SELECT 4, 'Consultations booked', cb, ROUND(1.0*cb/l,4), ROUND(1.0*cb/s,5) FROM t
UNION ALL SELECT 5, 'Consultations held', ch, ROUND(1.0*ch/cb,4), ROUND(1.0*ch/s,5) FROM t
UNION ALL SELECT 6, 'Contracts signed', c, ROUND(1.0*c/ch,4), ROUND(1.0*c/s,6) FROM t
ORDER BY step_no;
