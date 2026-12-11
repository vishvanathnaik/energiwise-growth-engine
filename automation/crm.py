"""
EnergiWise local CRM & marketing-automation engine (demonstration).

A small, dependency-free (stdlib only) CRM on SQLite that implements:
  * lead capture with validation and data minimisation
  * consent records (privacy acknowledgement vs. marketing opt-in with double opt-in)
  * transparent lead scoring (fit + intent + behaviour) from automation/config/scoring_rules.json
  * segmentation and journey routing (3 journeys)
  * follow-up prioritisation queue with SLAs
  * a time-driven journey runner (5-email nurture, high-intent sales journey, inactive re-engagement)
  * one-click unsubscribe, suppression, and retention/deletion rules
  * exports: HubSpot-importable contacts CSV, Google Ads offline conversions CSV

It does NOT send real emails: messages are written to an `outbox` table (and CSV) for inspection.
All demo data is SYNTHETIC.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT / "automation/config/scoring_rules.json").read_text(encoding="utf-8"))
EMAILS = json.loads((ROOT / "automation/nurture/emails.json").read_text(encoding="utf-8"))

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
PLZ_RE = re.compile(r"^\d{5}$")
ALLOWED_FIELDS = {"interest", "ownership", "property_type", "postcode", "consumption_band", "has_pv", "timeline",
                  "first_name", "email", "phone", "contact_preference", "privacy_consent", "marketing_consent",
                  "landing_page", "utm_source", "utm_medium", "utm_campaign", "gclid"}
ENUMS = {
    "interest": {"pv_battery", "battery_retrofit", "ems", "unsure"}, "ownership": {"yes", "planned", "no"},
    "property_type": {"detached", "semi_terraced", "multi_family"}, "consumption_band": {"lt2500", "2500_4000", "4000_6000", "gt6000"},
    "has_pv": {"yes", "no"}, "timeline": {"0_3", "3_6", "6_12", "researching"}, "contact_preference": {"email", "phone", "video"},
}
RETENTION_DAYS_NO_CONTRACT = 730        # leads without contract: delete after 24 months
RETENTION_DAYS_DORMANT = 548            # paused (dormant) newsletter contacts: delete 18 months after last interaction (privacy notice §4)
INACTIVE_DAYS = 30                       # no engagement for 30 days -> inactive journey
DOI_WAIT_DAYS = 7                        # nurture steps wait this long for the double opt-in click, then are skipped
REENGAGE_PAUSE_AFTER_DAYS = 28           # no response to re-engagement -> pause marketing (data kept until retention limit)

SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts (
  contact_id TEXT PRIMARY KEY, first_name TEXT, email TEXT UNIQUE, phone TEXT, postcode TEXT, region TEXT,
  created_at TEXT, utm_source TEXT, utm_medium TEXT, utm_campaign TEXT, gclid TEXT, landing_page TEXT,
  unsubscribed_at TEXT, deleted_at TEXT, data_label TEXT DEFAULT 'SYNTHETIC');
CREATE TABLE IF NOT EXISTS consents (
  contact_id TEXT, purpose TEXT, granted INTEGER, recorded_at TEXT, double_opt_in_at TEXT, withdrawn_at TEXT,
  text_version TEXT, PRIMARY KEY (contact_id, purpose));
CREATE TABLE IF NOT EXISTS leads (
  lead_id TEXT PRIMARY KEY, contact_id TEXT, interest TEXT, ownership TEXT, property_type TEXT, consumption_band TEXT,
  has_pv TEXT, timeline TEXT, contact_preference TEXT, phone_provided INTEGER, in_service_area INTEGER,
  score INTEGER, grade TEXT, segment TEXT, status TEXT, journey TEXT, sla_due_at TEXT, created_at TEXT,
  last_activity_at TEXT, score_breakdown TEXT);
CREATE TABLE IF NOT EXISTS activities (
  id INTEGER PRIMARY KEY AUTOINCREMENT, contact_id TEXT, ts TEXT, type TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS journey_steps (
  id INTEGER PRIMARY KEY AUTOINCREMENT, contact_id TEXT, journey TEXT, step TEXT, due_at TEXT, status TEXT, done_at TEXT);
CREATE TABLE IF NOT EXISTS outbox (
  id INTEGER PRIMARY KEY AUTOINCREMENT, contact_id TEXT, ts TEXT, channel TEXT, message_id TEXT, subject TEXT,
  legal_basis TEXT, utm_campaign TEXT);
CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT, contact_id TEXT, created_at TEXT, due_at TEXT, type TEXT, priority TEXT, status TEXT, note TEXT);
"""


class ValidationError(ValueError):
    def __init__(self, errors: dict):
        super().__init__(json.dumps(errors, ensure_ascii=False))
        self.errors = errors


def iso(t: dt.datetime) -> str:
    return t.replace(microsecond=0).isoformat()


def parse(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s)


def add_business_days(t: dt.datetime, n: int) -> dt.datetime:
    d = t
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def region_for(postcode: str) -> str:
    if postcode[:2] in {"10", "12", "13"}:
        return "bb-ber"  # Berlin
    if postcode[:2] in {"14", "15", "16"}:
        return "bb-ber"  # Brandenburg belt
    if postcode[:2] in {"20", "21", "22"}:
        return "hh"
    if postcode[:2] in {"80", "81", "82", "85"}:
        return "muc"
    return "outside"


def in_service_area(postcode: str) -> bool:
    return any(postcode.startswith(p) for p in RULES["service_area_postcode_prefixes"])


# ----------------------------------------------------------------------------- scoring
@dataclass
class Score:
    total: int
    grade: str
    label: str
    action: str
    breakdown: list


def compute_score(lead: dict, activities: list[dict], now: dt.datetime) -> Score:
    """Fit + intent (from form) + behaviour (from activities). Every point is explained in `breakdown`."""
    f, i, b = RULES["fit"], RULES["intent"], RULES["behaviour"]
    bd = []

    def add(rule, pts):
        if pts:
            bd.append({"rule": rule, "points": pts})

    add(f"fit.ownership={lead['ownership']}", f["ownership"][lead["ownership"]])
    add(f"fit.property_type={lead['property_type']}", f["property_type"][lead["property_type"]])
    add(f"fit.in_service_area={bool(lead['in_service_area'])}", f["in_service_area"]["true" if lead["in_service_area"] else "false"])
    add(f"fit.consumption_band={lead['consumption_band']}", f["consumption_band"][lead["consumption_band"]])
    add(f"intent.timeline={lead['timeline']}", i["timeline"][lead["timeline"]])
    add(f"intent.interest={lead['interest']}", i["interest"][lead["interest"]])
    if lead.get("phone_provided"):
        add("intent.phone_provided", i["phone_provided"])
    types = [a["type"] for a in activities]
    if "consultation_booked" in types:
        add("behaviour.booked_consultation", b["booked_consultation"])
    if "calculator_complete" in types:
        add("behaviour.calculator_complete", b["calculator_complete"])
    if "pricing_page_view" in types:
        add("behaviour.pricing_page_view", b["pricing_page_view"])
    clicks = types.count("email_click")
    if clicks:
        add(f"behaviour.email_click x{clicks}", min(clicks * b["email_click"], b["email_click_max"]))
    engagement = [parse(a["ts"]) for a in activities if a["type"] in {"email_click", "calculator_complete", "pricing_page_view", "consultation_booked", "form_submit"}]
    # Booked leads are owned by sales: no inactivity penalty once a consultation exists.
    if engagement and "consultation_booked" not in types and (now - max(engagement)).days >= INACTIVE_DAYS:
        add(f"behaviour.inactive_{INACTIVE_DAYS}d", b["inactive_30d_penalty"])
    total = max(0, min(RULES["max_score"], sum(x["points"] for x in bd)))
    g = next(g for g in RULES["grades"] if total >= g["min"])
    return Score(total, g["grade"], g["label"], g["action"], bd)


def segment_for(lead: dict) -> str:
    if lead["has_pv"] == "yes" or lead["interest"] == "battery_retrofit":
        return "retrofit"
    if lead["interest"] == "ems" or lead["consumption_band"] == "gt6000":
        return "independence"
    return "new_pv_family"


# ----------------------------------------------------------------------------- CRM
class CRM:
    def __init__(self, path: str | Path = ":memory:"):
        self.db = sqlite3.connect(str(path))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    # -- helpers
    def q(self, sql, *args):
        return [dict(r) for r in self.db.execute(sql, args).fetchall()]

    def log(self, contact_id, ts, type_, detail=""):
        self.db.execute("INSERT INTO activities (contact_id, ts, type, detail) VALUES (?,?,?,?)", (contact_id, iso(ts), type_, detail))
        if type_ in {"email_click", "calculator_complete", "pricing_page_view", "consultation_booked", "form_submit"}:
            self.db.execute("UPDATE leads SET last_activity_at=? WHERE contact_id=?", (iso(ts), contact_id))

    # -- capture
    @staticmethod
    def validate(payload: dict) -> dict:
        data = {k: v for k, v in payload.items() if k in ALLOWED_FIELDS}  # data minimisation: drop unknown fields
        e = {}
        for k, allowed in ENUMS.items():
            if data.get(k) not in allowed:
                e[k] = f"must be one of {sorted(allowed)}"
        if not PLZ_RE.match(str(data.get("postcode", ""))):
            e["postcode"] = "5-digit German postcode required"
        if not EMAIL_RE.match(str(data.get("email", ""))):
            e["email"] = "valid email required"
        if len(str(data.get("first_name", "")).strip()) < 2:
            e["first_name"] = "min. 2 characters"
        if data.get("contact_preference") == "phone" and not data.get("phone"):
            e["phone"] = "required for phone contact preference"
        if data.get("privacy_consent") is not True:
            e["privacy_consent"] = "privacy notice must be acknowledged"
        if e:
            raise ValidationError(e)
        return data

    def capture_lead(self, payload: dict, now: dt.datetime) -> dict:
        d = self.validate(payload)
        email = d["email"].strip().lower()
        cid = "C-" + hashlib.sha256(email.encode()).hexdigest()[:10]
        if self.q("SELECT 1 FROM contacts WHERE contact_id=? AND deleted_at IS NULL", cid):
            # Duplicate submission: update intent fields, keep one record (dedupe by email)
            self.log(cid, now, "form_submit", "duplicate submission merged")
            self.db.execute("UPDATE leads SET timeline=?, interest=? WHERE contact_id=?", (d["timeline"], d["interest"], cid))
            return self.rescore(cid, now)
        self.db.execute("INSERT OR REPLACE INTO contacts (contact_id, first_name, email, phone, postcode, region, created_at, utm_source, utm_medium, utm_campaign, gclid, landing_page) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (cid, d["first_name"].strip(), email, d.get("phone") or None, d["postcode"], region_for(d["postcode"]), iso(now),
                         d.get("utm_source"), d.get("utm_medium"), d.get("utm_campaign"), d.get("gclid"), d.get("landing_page")))
        self.db.execute("INSERT OR REPLACE INTO consents VALUES (?,?,?,?,?,?,?)", (cid, "privacy_notice", 1, iso(now), None, None, "privacy-v1.0"))
        # Marketing consent is recorded as PENDING until double opt-in is confirmed.
        self.db.execute("INSERT OR REPLACE INTO consents VALUES (?,?,?,?,?,?,?)", (cid, "marketing_email", 1 if d.get("marketing_consent") else 0, iso(now), None, None, "newsletter-v1.0"))
        lead = dict(lead_id="L-" + cid[2:], contact_id=cid, interest=d["interest"], ownership=d["ownership"], property_type=d["property_type"],
                    consumption_band=d["consumption_band"], has_pv=d["has_pv"], timeline=d["timeline"], contact_preference=d["contact_preference"],
                    phone_provided=int(bool(d.get("phone"))), in_service_area=int(in_service_area(d["postcode"])))
        lead["segment"] = segment_for(lead)
        self.db.execute("""INSERT INTO leads (lead_id, contact_id, interest, ownership, property_type, consumption_band, has_pv, timeline,
                           contact_preference, phone_provided, in_service_area, segment, status, created_at, last_activity_at)
                           VALUES (:lead_id,:contact_id,:interest,:ownership,:property_type,:consumption_band,:has_pv,:timeline,
                           :contact_preference,:phone_provided,:in_service_area,:segment,'new',:now,:now)""", {**lead, "now": iso(now)})
        self.log(cid, now, "form_submit", d.get("landing_page", ""))
        if d.get("marketing_consent"):
            self.send(cid, now, "DOI", "Bitte bestätigen Sie Ihre Anmeldung", "Art. 6(1)(a) GDPR – double opt-in request", None)
        res = self.rescore(cid, now)
        self.route(cid, now)
        return res

    def confirm_double_opt_in(self, cid, now):
        self.db.execute("UPDATE consents SET double_opt_in_at=? WHERE contact_id=? AND purpose='marketing_email' AND granted=1", (iso(now), cid))
        self.log(cid, now, "double_opt_in_confirmed")

    def has_marketing_consent(self, cid) -> bool:
        r = self.q("SELECT granted, double_opt_in_at, withdrawn_at FROM consents WHERE contact_id=? AND purpose='marketing_email'", cid)
        c = self.q("SELECT unsubscribed_at, deleted_at FROM contacts WHERE contact_id=?", cid)
        dormant = self.q("SELECT 1 FROM leads WHERE contact_id=? AND status='dormant'", cid)
        return bool(r and r[0]["granted"] and r[0]["double_opt_in_at"] and not r[0]["withdrawn_at"] and c and not c[0]["unsubscribed_at"] and not c[0]["deleted_at"] and not dormant)

    def doi_pending(self, cid, now) -> bool:
        """Marketing consent ticked but DOI link not yet clicked, and still inside the DOI_WAIT_DAYS window."""
        r = self.q("SELECT granted, recorded_at, double_opt_in_at, withdrawn_at FROM consents WHERE contact_id=? AND purpose='marketing_email'", cid)
        return bool(r and r[0]["granted"] and not r[0]["double_opt_in_at"] and not r[0]["withdrawn_at"]
                    and now - parse(r[0]["recorded_at"]) < dt.timedelta(days=DOI_WAIT_DAYS))

    # -- scoring & routing
    def rescore(self, cid, now) -> dict:
        lead = self.q("SELECT * FROM leads WHERE contact_id=?", cid)[0]
        acts = self.q("SELECT * FROM activities WHERE contact_id=?", cid)
        s = compute_score(lead, acts, now)
        self.db.execute("UPDATE leads SET score=?, grade=?, score_breakdown=? WHERE contact_id=?", (s.total, s.grade, json.dumps(s.breakdown), cid))
        return {"contact_id": cid, "score": s.total, "grade": s.grade, "label": s.label, "action": s.action, "breakdown": s.breakdown, "segment": lead["segment"]}

    def route(self, cid, now):
        """Journey routing rules (documented in automation/README.md):
        high_intent_consultation : grade A, or consultation booked
        new_educational          : everything else (nurture emails only if marketing consent confirmed)
        """
        lead = self.q("SELECT * FROM leads WHERE contact_id=?", cid)[0]
        booked = bool(self.q("SELECT 1 FROM activities WHERE contact_id=? AND type='consultation_booked'", cid))
        journey = "high_intent_consultation" if lead["grade"] == "A" or booked else "new_educational"
        if journey == lead["journey"]:
            return journey
        # Leaving a journey cancels its pending steps (no double messaging).
        self.db.execute("UPDATE journey_steps SET status='cancelled' WHERE contact_id=? AND status='pending'", (cid,))
        self.db.execute("UPDATE leads SET journey=? WHERE contact_id=?", (journey, cid))
        if journey == "high_intent_consultation":
            due = add_business_days(now, 1)
            self.db.execute("UPDATE leads SET status='sales_ready', sla_due_at=? WHERE contact_id=?", (iso(due), cid))
            self.db.execute("INSERT INTO tasks (contact_id, created_at, due_at, type, priority, status, note) VALUES (?,?,?,?,?,?,?)",
                            (cid, iso(now), iso(due), f"contact_via_{lead['contact_preference']}", "P1", "open",
                             "Grade A / booked: contact on preferred channel only; prepare PV vs PV+battery comparison"))
            for step, days in [("T2_reminder_if_booked", 1), ("sales_followup_check", 3), ("T3_offer_followup", 10)]:
                self.db.execute("INSERT INTO journey_steps (contact_id, journey, step, due_at, status) VALUES (?,?,?,?,?)", (cid, journey, step, iso(now + dt.timedelta(days=days)), "pending"))
        else:
            self.db.execute("UPDATE leads SET status='nurturing' WHERE contact_id=?", (cid,))
            if lead["grade"] == "B":
                due = add_business_days(now, 3)
                self.db.execute("INSERT INTO tasks (contact_id, created_at, due_at, type, priority, status, note) VALUES (?,?,?,?,?,?,?)",
                                (cid, iso(now), iso(due), "advisor_review", "P2", "open", "Grade B: review & offer consultation on preferred channel"))
            for e in EMAILS["emails"]:
                self.db.execute("INSERT INTO journey_steps (contact_id, journey, step, due_at, status) VALUES (?,?,?,?,?)", (cid, journey, e["id"], iso(now + dt.timedelta(days=e["day"])), "pending"))
        self.log(cid, now, "journey_enter", journey)
        return journey

    # -- events
    def book_consultation(self, cid, now, slot: str):
        self.log(cid, now, "consultation_booked", slot)
        self.db.execute("UPDATE leads SET status='consultation_booked' WHERE contact_id=?", (cid,))
        self.send(cid, now, "T1", EMAILS["transactional"][0]["subject"].replace("{{slot}}", slot), EMAILS["transactional"][0]["legal_basis"], None)
        self.rescore(cid, now)
        self.route(cid, now)

    def track(self, cid, now, type_, detail=""):
        self.log(cid, now, type_, detail)
        self.rescore(cid, now)

    def unsubscribe(self, cid, now):
        """One-click unsubscribe: withdraw marketing consent, cancel nurture, keep transactional only."""
        self.db.execute("UPDATE contacts SET unsubscribed_at=? WHERE contact_id=?", (iso(now), cid))
        self.db.execute("UPDATE consents SET withdrawn_at=? WHERE contact_id=? AND purpose='marketing_email'", (iso(now), cid))
        self.db.execute("UPDATE journey_steps SET status='cancelled_unsubscribed' WHERE contact_id=? AND status='pending' AND (step LIKE 'E%' OR step IN ('R1','R2'))", (cid,))
        self.db.execute("UPDATE leads SET status='unsubscribed' WHERE contact_id=? AND status IN ('new','nurturing','inactive')", (cid,))
        self.log(cid, now, "unsubscribe")

    def send(self, cid, now, message_id, subject, legal_basis, utm_campaign):
        self.db.execute("INSERT INTO outbox (contact_id, ts, channel, message_id, subject, legal_basis, utm_campaign) VALUES (?,?,?,?,?,?,?)",
                        (cid, iso(now), "email", message_id, subject, legal_basis, utm_campaign))
        self.log(cid, now, "email_sent", message_id)

    # -- journey runner
    def run_due(self, now) -> int:
        n = 0
        for s in self.q("SELECT * FROM journey_steps WHERE status='pending' AND due_at<=? ORDER BY due_at", iso(now)):
            cid, step = s["contact_id"], s["step"]
            contact = self.q("SELECT * FROM contacts WHERE contact_id=?", cid)[0]
            if contact["deleted_at"]:
                status = "skipped_deleted"
            elif step == "R_pause":
                engaged = self.q("SELECT 1 FROM activities WHERE contact_id=? AND type IN ('email_click','consultation_booked','form_submit') AND ts>?", cid, s["due_at"][:10] + "T00:00:00")
                if engaged:
                    status = "done_reengaged"
                else:
                    self.db.execute("UPDATE leads SET status='dormant' WHERE contact_id=?", (cid,))
                    self.log(cid, now, "marketing_paused", "no response to re-engagement; data kept until retention limit")
                    status = "paused"
            elif step in {"R1", "R2"} or step.startswith("E"):
                if self.doi_pending(cid, now):
                    continue  # wait for the double opt-in click (max DOI_WAIT_DAYS), do not skip the step yet
                if not self.has_marketing_consent(cid):
                    status = "skipped_no_marketing_consent"
                else:
                    msg = next((e for e in EMAILS["emails"] + EMAILS["reengagement"] if e["id"] == step), None)
                    subject = msg["subject"].replace("{{first_name}}", contact["first_name"])
                    self.send(cid, now, step, subject, "Art. 6(1)(a) GDPR – consent (DOI)", "nurture_pv-speicher_all_202701")
                    status = "sent"
            elif step == "T2_reminder_if_booked":
                if self.q("SELECT 1 FROM activities WHERE contact_id=? AND type='consultation_booked'", cid):
                    self.send(cid, now, "T2", EMAILS["transactional"][1]["subject"], EMAILS["transactional"][1]["legal_basis"], None)
                    status = "sent"
                else:
                    status = "skipped_not_booked"
            elif step == "sales_followup_check":
                lead = self.q("SELECT status FROM leads WHERE contact_id=?", cid)[0]
                if lead["status"] == "sales_ready":  # not yet booked after 3 days -> escalate
                    self.db.execute("INSERT INTO tasks (contact_id, created_at, due_at, type, priority, status, note) VALUES (?,?,?,?,?,?,?)",
                                    (cid, iso(now), iso(add_business_days(now, 1)), "second_attempt_preferred_channel", "P1", "open", "No booking after 3 days; one more attempt, then nurture"))
                status = "done"
            elif step == "T3_offer_followup" and not self.q("SELECT 1 FROM activities WHERE contact_id=? AND type='consultation_booked'", cid):
                status = "skipped_not_booked"
            elif step == "T3_offer_followup":
                self.send(cid, now, "T3", EMAILS["transactional"][2]["subject"], EMAILS["transactional"][2]["legal_basis"], None)
                status = "sent"
            else:
                status = "done"
            self.db.execute("UPDATE journey_steps SET status=?, done_at=? WHERE id=?", (status, iso(now), s["id"]))
            n += 1
        return n

    def detect_inactive(self, now) -> list[str]:
        """Leads with no engagement for INACTIVE_DAYS enter the re-engagement journey (once)."""
        cutoff = iso(now - dt.timedelta(days=INACTIVE_DAYS))
        rows = self.q("""SELECT l.contact_id FROM leads l JOIN contacts c USING(contact_id)
                         WHERE c.deleted_at IS NULL AND l.status IN ('nurturing','new') AND l.last_activity_at<=?
                         AND l.journey!='inactive_reengagement'""", cutoff)
        out = []
        for r in rows:
            cid = r["contact_id"]
            if not self.has_marketing_consent(cid):
                continue  # re-engagement is marketing: no confirmed consent -> no email; sales tasks are unaffected
            self.db.execute("UPDATE journey_steps SET status='cancelled' WHERE contact_id=? AND status='pending'", (cid,))
            self.db.execute("UPDATE leads SET journey='inactive_reengagement', status='inactive' WHERE contact_id=?", (cid,))
            for step, days in [("R1", 0), ("R2", 14), ("R_pause", REENGAGE_PAUSE_AFTER_DAYS)]:
                self.db.execute("INSERT INTO journey_steps (contact_id, journey, step, due_at, status) VALUES (?,?,?,?,?)", (cid, "inactive_reengagement", step, iso(now + dt.timedelta(days=days)), "pending"))
            self.log(cid, now, "journey_enter", "inactive_reengagement")
            self.rescore(cid, now)
            out.append(cid)
        return out

    def delete_contact(self, cid, now, reason) -> str:
        """Erasure: remove personal data, keep a pseudonymous, aggregated-stats stub (no PII)."""
        self.db.execute("UPDATE contacts SET first_name=NULL, email=NULL, phone=NULL, postcode=substr(postcode,1,2)||'xxx', gclid=NULL, deleted_at=? WHERE contact_id=?", (iso(now), cid))
        self.db.execute("DELETE FROM outbox WHERE contact_id=?", (cid,))
        self.db.execute("UPDATE journey_steps SET status='cancelled_deleted' WHERE contact_id=? AND status='pending'", (cid,))
        self.db.execute("UPDATE leads SET status='deleted' WHERE contact_id=?", (cid,))
        self.log(cid, now, "erased", reason)
        return "deleted"

    def apply_retention(self, now) -> int:
        cutoff = iso(now - dt.timedelta(days=RETENTION_DAYS_NO_CONTRACT))
        rows = self.q("SELECT l.contact_id FROM leads l JOIN contacts c USING(contact_id) WHERE c.deleted_at IS NULL AND l.status!='won' AND l.created_at<=?", cutoff)
        for r in rows:
            self.delete_contact(r["contact_id"], now, f"retention {RETENTION_DAYS_NO_CONTRACT}d without contract")
        dormant = self.q("""SELECT l.contact_id FROM leads l JOIN contacts c USING(contact_id) WHERE c.deleted_at IS NULL
                            AND l.status='dormant' AND l.last_activity_at<=?""", iso(now - dt.timedelta(days=RETENTION_DAYS_DORMANT)))
        for r in dormant:
            self.delete_contact(r["contact_id"], now, f"retention {RETENTION_DAYS_DORMANT}d dormant without interaction")
        return len(rows) + len(dormant)

    # -- views & exports
    def priority_queue(self) -> list[dict]:
        return self.q("""SELECT t.priority, t.due_at, t.type, l.grade, l.score, l.segment, c.first_name, c.region, l.contact_preference, t.note, t.contact_id
                         FROM tasks t JOIN leads l USING(contact_id) JOIN contacts c USING(contact_id)
                         WHERE t.status='open' AND c.deleted_at IS NULL ORDER BY t.priority, l.score DESC, t.due_at""")

    def export_hubspot(self, path: Path):
        rows = self.q("""SELECT c.email AS "Email", c.first_name AS "First Name", c.phone AS "Phone Number", c.postcode AS "Postal Code",
                         l.segment AS "ew_segment", l.score AS "ew_lead_score", l.grade AS "ew_lead_grade", l.status AS "Lead Status",
                         l.interest AS "ew_interest", l.timeline AS "ew_timeline", c.utm_source AS "ew_utm_source", c.utm_campaign AS "ew_utm_campaign",
                         CASE WHEN co.granted=1 AND co.double_opt_in_at IS NOT NULL AND co.withdrawn_at IS NULL THEN 'true' ELSE 'false' END AS "ew_marketing_consent",
                         'SYNTHETIC' AS "ew_data_label"
                         FROM contacts c JOIN leads l USING(contact_id) LEFT JOIN consents co ON co.contact_id=c.contact_id AND co.purpose='marketing_email'
                         WHERE c.deleted_at IS NULL""")
        write_csv(path, rows)
        return len(rows)

    def export_offline_conversions(self, path: Path, now):
        rows = [{"Google Click ID": r["gclid"], "Conversion Name": "qualified_lead", "Conversion Time": r["created_at"].replace("T", " ") + "+01:00",
                 "Conversion Value": 1, "Conversion Currency": "EUR"}
                for r in self.q("SELECT c.gclid, l.created_at FROM leads l JOIN contacts c USING(contact_id) WHERE c.gclid IS NOT NULL AND l.score>=60 AND c.deleted_at IS NULL")]
        write_csv(path, rows, header=["Google Click ID", "Conversion Name", "Conversion Time", "Conversion Value", "Conversion Currency"])
        return len(rows)


def write_csv(path: Path, rows: list[dict], header=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header or (list(rows[0].keys()) if rows else ["empty"]))
        w.writeheader()
        w.writerows(rows)
