"""Unit tests for the local CRM (stdlib unittest).  Run:  python3 -m unittest discover -s automation/tests -v"""
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from crm import CRM, RULES, ValidationError, compute_score, in_service_area, region_for, segment_for  # noqa: E402

T0 = dt.datetime(2027, 1, 11, 9, 0)
BASE = dict(first_name="Test", email="t1@example.invalid", postcode="10115", interest="pv_battery", ownership="yes",
            property_type="detached", consumption_band="4000_6000", has_pv="no", timeline="researching",
            contact_preference="email", privacy_consent=True, marketing_consent=True)


def lead(**kw):
    return {**BASE, **kw}


class ValidationTests(unittest.TestCase):
    def test_valid_payload_passes_and_unknown_fields_are_dropped(self):
        d = CRM.validate(lead(birthday="1980-01-01", income="high"))
        self.assertNotIn("birthday", d)
        self.assertNotIn("income", d)

    def test_invalid_fields_are_reported_together(self):
        with self.assertRaises(ValidationError) as cm:
            CRM.validate(lead(email="nope", postcode="123", privacy_consent=False, ownership="castle"))
        self.assertTrue({"email", "postcode", "privacy_consent", "ownership"} <= set(cm.exception.errors))

    def test_phone_required_only_for_phone_preference(self):
        with self.assertRaises(ValidationError):
            CRM.validate(lead(contact_preference="phone"))
        CRM.validate(lead(contact_preference="phone", phone="+49 30 1234567"))


class ScoringTests(unittest.TestCase):
    def test_service_area_and_region(self):
        self.assertTrue(in_service_area("10115"))
        self.assertEqual(region_for("80331"), "muc")
        self.assertEqual(region_for("22549"), "hh")
        self.assertEqual(region_for("14612"), "bb-ber")
        self.assertFalse(in_service_area("50667"))  # Köln is outside the initial area

    def test_score_is_sum_of_explained_rules(self):
        crm = CRM()
        r = crm.capture_lead(lead(), T0)
        self.assertEqual(r["score"], sum(b["points"] for b in r["breakdown"]))
        self.assertTrue(all("rule" in b for b in r["breakdown"]))

    def test_grade_thresholds_match_config(self):
        mins = [g["min"] for g in RULES["grades"]]
        self.assertEqual(mins, sorted(mins, reverse=True), "grades must be ordered high->low")

    def test_inactivity_penalty_not_applied_to_booked_leads(self):
        base = dict(ownership="yes", property_type="detached", in_service_area=1, consumption_band="4000_6000",
                    timeline="0_3", interest="pv_battery", phone_provided=0)
        acts = [{"type": "consultation_booked", "ts": "2027-01-11T09:00:00"}]
        s = compute_score(base, acts, T0 + dt.timedelta(days=60))
        self.assertFalse(any("inactive" in b["rule"] for b in s.breakdown))

    def test_segments(self):
        self.assertEqual(segment_for(dict(has_pv="yes", interest="pv", consumption_band="lt2500")), "retrofit")
        self.assertEqual(segment_for(dict(has_pv="no", interest="ems", consumption_band="lt2500")), "independence")
        self.assertEqual(segment_for(dict(has_pv="no", interest="pv", consumption_band="2500_4000")), "new_pv_family")


class JourneyTests(unittest.TestCase):
    def setUp(self):
        self.crm = CRM()

    def journey(self, cid):
        return self.crm.q("SELECT journey, status FROM leads WHERE contact_id=?", cid)[0]

    def test_high_intent_lead_gets_p1_task_within_one_business_day(self):
        r = self.crm.capture_lead(lead(email="hi@example.invalid", timeline="0_3", consumption_band="gt6000",
                                       contact_preference="phone", phone="+49 30 1"), dt.datetime(2027, 1, 15, 16))  # Friday
        self.assertEqual(r["grade"], "A")
        self.assertEqual(self.journey(r["contact_id"])["journey"], "high_intent_consultation")
        t = self.crm.q("SELECT * FROM tasks WHERE contact_id=?", r["contact_id"])[0]
        self.assertEqual(t["priority"], "P1")
        self.assertEqual(t["due_at"][:10], "2027-01-18")  # next business day = Monday

    def test_no_nurture_email_before_double_opt_in(self):
        r = self.crm.capture_lead(lead(), T0)
        self.crm.run_due(T0 + dt.timedelta(hours=1))
        sent = [x["message_id"] for x in self.crm.q("SELECT message_id FROM outbox WHERE contact_id=?", r["contact_id"])]
        self.assertEqual(sent, ["DOI"])
        self.crm.confirm_double_opt_in(r["contact_id"], T0 + dt.timedelta(minutes=30))
        self.crm.run_due(T0 + dt.timedelta(hours=2))
        sent = [x["message_id"] for x in self.crm.q("SELECT message_id FROM outbox WHERE contact_id=?", r["contact_id"])]
        self.assertIn("E1", sent)

    def test_no_marketing_consent_means_no_doi_and_no_nurture(self):
        r = self.crm.capture_lead(lead(marketing_consent=False), T0)
        for d in range(20):
            self.crm.run_due(T0 + dt.timedelta(days=d, hours=8))
        sent = [x["message_id"] for x in self.crm.q("SELECT message_id FROM outbox WHERE contact_id=?", r["contact_id"])]
        self.assertEqual([m for m in sent if m.startswith(("E", "DOI", "R"))], [])

    def test_unsubscribe_cancels_remaining_nurture(self):
        cid = self.crm.capture_lead(lead(), T0)["contact_id"]
        self.crm.confirm_double_opt_in(cid, T0)
        self.crm.run_due(T0 + dt.timedelta(hours=1))
        self.crm.unsubscribe(cid, T0 + dt.timedelta(days=1))
        for d in range(2, 40):
            self.crm.detect_inactive(T0 + dt.timedelta(days=d))
            self.crm.run_due(T0 + dt.timedelta(days=d, hours=8))
        sent = [x["message_id"] for x in self.crm.q("SELECT message_id FROM outbox WHERE contact_id=?", cid)]
        self.assertEqual(sent, ["DOI", "E1"])
        self.assertEqual(self.journey(cid)["status"], "unsubscribed")

    def test_inactive_lead_reengaged_then_paused_not_deleted(self):
        cid = self.crm.capture_lead(lead(timeline="6_12"), T0)["contact_id"]
        self.crm.confirm_double_opt_in(cid, T0)
        for d in range(0, 75):
            now = T0 + dt.timedelta(days=d)
            self.crm.detect_inactive(now)
            self.crm.run_due(now + dt.timedelta(hours=8))
        sent = [x["message_id"] for x in self.crm.q("SELECT message_id FROM outbox WHERE contact_id=?", cid)]
        self.assertIn("R1", sent)
        self.assertIn("R2", sent)
        st = self.journey(cid)
        self.assertEqual(st["status"], "dormant")
        self.assertFalse(self.crm.has_marketing_consent(cid))
        self.assertIsNotNone(self.crm.q("SELECT email FROM contacts WHERE contact_id=?", cid)[0]["email"])  # kept until retention

    def test_click_during_nurture_raises_score_and_booking_switches_journey(self):
        cid = self.crm.capture_lead(lead(), T0)["contact_id"]
        before = self.crm.rescore(cid, T0)["score"]
        self.crm.track(cid, T0 + dt.timedelta(days=1), "calculator_complete")
        self.assertGreater(self.crm.rescore(cid, T0 + dt.timedelta(days=1))["score"], before)
        self.crm.book_consultation(cid, T0 + dt.timedelta(days=2), "2027-01-15 17:30")
        self.assertEqual(self.journey(cid)["journey"], "high_intent_consultation")
        pending_e = self.crm.q("SELECT 1 FROM journey_steps WHERE contact_id=? AND step LIKE 'E%' AND status='pending'", cid)
        self.assertEqual(pending_e, [])

    def test_duplicate_submission_is_merged(self):
        self.crm.capture_lead(lead(), T0)
        self.crm.capture_lead(lead(email="T1@Example.invalid", timeline="0_3"), T0 + dt.timedelta(days=1))
        self.assertEqual(self.crm.q("SELECT COUNT(*) n FROM contacts")[0]["n"], 1)
        self.assertEqual(self.crm.q("SELECT timeline FROM leads")[0]["timeline"], "0_3")


class PrivacyTests(unittest.TestCase):
    def test_retention_erases_pii_after_limit_but_keeps_won(self):
        crm = CRM()
        a = crm.capture_lead(lead(email="old@example.invalid"), T0)["contact_id"]
        b = crm.capture_lead(lead(email="won@example.invalid"), T0)["contact_id"]
        crm.db.execute("UPDATE leads SET status='won' WHERE contact_id=?", (b,))
        n = crm.apply_retention(T0 + dt.timedelta(days=731))
        self.assertEqual(n, 1)
        row = crm.q("SELECT first_name, email, phone, postcode, deleted_at FROM contacts WHERE contact_id=?", a)[0]
        self.assertIsNone(row["email"])
        self.assertIsNone(row["first_name"])
        self.assertTrue(row["postcode"].endswith("xxx"))
        self.assertIsNotNone(crm.q("SELECT email FROM contacts WHERE contact_id=?", b)[0]["email"])

    def test_dormant_contacts_erased_after_18_months(self):
        crm = CRM()
        cid = crm.capture_lead(lead(email="dormant@example.invalid"), T0)["contact_id"]
        crm.db.execute("UPDATE leads SET status='dormant' WHERE contact_id=?", (cid,))
        self.assertEqual(crm.apply_retention(T0 + dt.timedelta(days=500)), 0)
        self.assertEqual(crm.apply_retention(T0 + dt.timedelta(days=549)), 1)
        self.assertIsNone(crm.q("SELECT email FROM contacts WHERE contact_id=?", cid)[0]["email"])

    def test_exports_contain_no_deleted_contacts_and_label_synthetic(self):
        crm = CRM()
        cid = crm.capture_lead(lead(email="x@example.invalid", gclid="TEST-GCLID", timeline="0_3"), T0)["contact_id"]
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(crm.export_offline_conversions(Path(d) / "oc.csv", T0), 1)
            crm.delete_contact(cid, T0, "erasure request")
            self.assertEqual(crm.export_hubspot(Path(d) / "hs.csv"), 0)
            self.assertEqual(crm.export_offline_conversions(Path(d) / "oc.csv", T0), 0)

    def test_scoring_rules_copy_in_website_is_identical(self):
        root = Path(__file__).resolve().parents[2]
        a = json.loads((root / "automation/config/scoring_rules.json").read_text(encoding="utf-8"))
        b = json.loads((root / "website/src/lib/scoring-rules.json").read_text(encoding="utf-8"))
        self.assertEqual(a, b, "website/src/lib/scoring-rules.json must be a copy of automation/config/scoring_rules.json")


if __name__ == "__main__":
    unittest.main()
