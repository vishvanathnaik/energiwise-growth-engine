import rules from "./scoring-rules.json";

export type LeadInput = {
  interest: "pv_battery" | "battery_retrofit" | "ems" | "unsure";
  ownership: "yes" | "planned" | "no";
  propertyType: "detached" | "semi_terraced" | "multi_family";
  postcode: string;
  consumptionBand: "lt2500" | "2500_4000" | "4000_6000" | "gt6000";
  hasPv: "yes" | "no";
  timeline: "0_3" | "3_6" | "6_12" | "researching";
  firstName: string;
  email: string;
  phone?: string;
  contactPreference: "email" | "phone" | "video";
  privacyConsent: boolean;
  marketingConsent: boolean;
  landingPage?: string;
  utm?: Record<string, string>;
};

export type FieldErrors = Partial<Record<keyof LeadInput, string>>;

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PLZ_RE = /^\d{5}$/;
const PHONE_RE = /^\+?[0-9 ()/-]{6,20}$/;

export function validateStep(step: number, d: Partial<LeadInput>): FieldErrors {
  const e: FieldErrors = {};
  if (step === 1) {
    if (!d.interest) e.interest = "Bitte wählen Sie, wofür Sie sich interessieren.";
    if (!d.ownership) e.ownership = "Bitte geben Sie an, ob Sie Eigentümer:in sind.";
    if (!d.propertyType) e.propertyType = "Bitte wählen Sie den Gebäudetyp.";
    if (!d.postcode || !PLZ_RE.test(d.postcode)) e.postcode = "Bitte geben Sie eine gültige 5-stellige Postleitzahl ein.";
  }
  if (step === 2) {
    if (!d.consumptionBand) e.consumptionBand = "Bitte wählen Sie Ihren ungefähren Verbrauch.";
    if (!d.hasPv) e.hasPv = "Bitte angeben, ob bereits eine Solaranlage vorhanden ist.";
    if (!d.timeline) e.timeline = "Bitte wählen Sie Ihren Zeitrahmen.";
  }
  if (step === 3) {
    if (!d.firstName || d.firstName.trim().length < 2) e.firstName = "Bitte geben Sie Ihren Vornamen ein (mind. 2 Zeichen).";
    if (!d.email || !EMAIL_RE.test(d.email)) e.email = "Bitte geben Sie eine gültige E-Mail-Adresse ein.";
    if (d.phone && !PHONE_RE.test(d.phone)) e.phone = "Bitte prüfen Sie die Telefonnummer (oder lassen Sie das Feld leer).";
    if (d.contactPreference === "phone" && !d.phone) e.phone = "Für einen Rückruf benötigen wir Ihre Telefonnummer.";
    if (!d.contactPreference) e.contactPreference = "Bitte wählen Sie, wie wir Sie erreichen dürfen.";
    if (!d.privacyConsent) e.privacyConsent = "Bitte bestätigen Sie die Datenschutzhinweise.";
  }
  return e;
}

export function validateLead(d: Partial<LeadInput>): FieldErrors {
  return { ...validateStep(1, d), ...validateStep(2, d), ...validateStep(3, d) };
}

export function inServiceArea(postcode: string): boolean {
  return rules.service_area_postcode_prefixes.some((p) => postcode.startsWith(p));
}

export type ScoreBreakdown = { rule: string; points: number }[];

export function scoreLead(d: LeadInput): { score: number; grade: string; label: string; action: string; breakdown: ScoreBreakdown; segment: string } {
  const b: ScoreBreakdown = [];
  const add = (rule: string, points: number) => points && b.push({ rule, points });
  add(`ownership=${d.ownership}`, rules.fit.ownership[d.ownership]);
  add(`property_type=${d.propertyType}`, rules.fit.property_type[d.propertyType]);
  const area = inServiceArea(d.postcode);
  add(`in_service_area=${area}`, rules.fit.in_service_area[String(area) as "true" | "false"]);
  add(`consumption_band=${d.consumptionBand}`, rules.fit.consumption_band[d.consumptionBand]);
  add(`timeline=${d.timeline}`, rules.intent.timeline[d.timeline]);
  add(`interest=${d.interest}`, rules.intent.interest[d.interest]);
  if (d.phone) add("phone_provided", rules.intent.phone_provided);
  const score = Math.min(rules.max_score, b.reduce((s, x) => s + x.points, 0));
  const g = rules.grades.find((x) => score >= x.min)!;
  const segment =
    d.hasPv === "yes" || d.interest === "battery_retrofit" ? "retrofit" : d.interest === "ems" || d.consumptionBand === "gt6000" ? "independence" : "new_pv_family";
  return { score, grade: g.grade, label: g.label, action: g.action, breakdown: b, segment };
}
