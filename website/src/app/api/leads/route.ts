import { NextResponse } from "next/server";
import { promises as fs } from "fs";
import path from "path";
import { LeadInput, scoreLead, validateLead } from "@/lib/leads";

/**
 * Local lead-capture endpoint (demo).
 * - Server-side validation mirrors client validation.
 * - Data minimisation: only fields needed for qualification; no IP address, no user agent stored.
 * - Stores to website/data/leads.jsonl. In production this would POST to the CRM (see automation/integrations).
 */
const ALLOWED: (keyof LeadInput)[] = [
  "interest", "ownership", "propertyType", "postcode", "consumptionBand", "hasPv", "timeline",
  "firstName", "email", "phone", "contactPreference", "privacyConsent", "marketingConsent", "landingPage", "utm",
];

export async function POST(req: Request) {
  let body: Record<string, unknown>;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ message: "Ungültige Anfrage." }, { status: 400 });
  }
  // Valid JSON that is not an object (string, number, null, array) must not reach the `in` checks below.
  if (typeof body !== "object" || body === null || Array.isArray(body)) {
    return NextResponse.json({ message: "Ungültige Anfrage." }, { status: 400 });
  }
  const lead = Object.fromEntries(ALLOWED.filter((k) => k in body).map((k) => [k, body[k]])) as Partial<LeadInput>;
  const errors = validateLead(lead);
  if (Object.keys(errors).length) {
    return NextResponse.json({ message: "Bitte prüfen Sie Ihre Angaben.", errors }, { status: 422 });
  }
  const full = lead as LeadInput;
  const scored = scoreLead(full);
  const id = `L-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
  const record = {
    id,
    created_at: new Date().toISOString(),
    ...full,
    email: full.email.toLowerCase(),
    lead_score: scored.score,
    lead_grade: scored.grade,
    segment: scored.segment,
    score_breakdown: scored.breakdown,
    consent: { privacy: true, marketing: !!full.marketingConsent, recorded_at: new Date().toISOString(), text_version: "privacy-v1.0" },
    retention_delete_after_days: 730,
  };
  // Hosted demo (e.g. Vercel): never store submissions from the public internet.
  if (process.env.VERCEL || process.env.EW_DEMO_NO_STORE === "1") {
    return NextResponse.json({ id, stored: false, score: scored.score, grade: scored.grade, label: scored.label, action: scored.action, segment: scored.segment, breakdown: scored.breakdown, firstName: full.firstName });
  }
  try {
    const dir = path.join(process.cwd(), "data");
    await fs.mkdir(dir, { recursive: true });
    await fs.appendFile(path.join(dir, "leads.jsonl"), JSON.stringify(record) + "\n", "utf8");
  } catch {
    return NextResponse.json({ message: "Speichern fehlgeschlagen." }, { status: 500 });
  }
  return NextResponse.json({ id, score: scored.score, grade: scored.grade, label: scored.label, action: scored.action, segment: scored.segment, breakdown: scored.breakdown, firstName: full.firstName });
}
