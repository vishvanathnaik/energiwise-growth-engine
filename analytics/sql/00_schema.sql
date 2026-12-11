-- EnergiWise analytics schema (SQLite dialect; portable to BigQuery/Postgres with minor changes).
-- All tables hold SYNTHETIC data (column data_label = 'SYNTHETIC').
CREATE TABLE IF NOT EXISTS daily_marketing_performance (
  date TEXT NOT NULL, week_start TEXT NOT NULL, channel TEXT NOT NULL, campaign TEXT NOT NULL, region TEXT NOT NULL,
  spend_eur REAL,            -- NULL for unpaid channels (organic, email, referral, direct)
  impressions INTEGER,       -- NULL for unpaid channels
  clicks INTEGER,            -- NULL for unpaid channels
  sessions INTEGER NOT NULL, calculator_starts INTEGER, calculator_completes INTEGER, lead_form_starts INTEGER,
  leads INTEGER NOT NULL, qualified_leads INTEGER, consultations_booked INTEGER, consultations_held INTEGER,
  contracts INTEGER, revenue_eur REAL, data_label TEXT
);
CREATE TABLE IF NOT EXISTS leads (
  lead_id TEXT PRIMARY KEY, lead_date TEXT, channel TEXT, campaign TEXT, region TEXT, postcode TEXT,
  ownership TEXT, property_type TEXT, consumption_band TEXT, has_pv TEXT, timeline TEXT, interest TEXT,
  contact_preference TEXT, marketing_consent INTEGER, phone_provided INTEGER, lead_score INTEGER, lead_grade TEXT,
  segment TEXT, qualified INTEGER, consultation_booked INTEGER, consultation_held INTEGER, contract_signed INTEGER,
  contract_value_eur REAL, days_to_contract INTEGER, data_label TEXT
);
CREATE TABLE IF NOT EXISTS non_media_costs (month TEXT, cost_type TEXT, channel TEXT, amount_eur REAL, data_label TEXT);
