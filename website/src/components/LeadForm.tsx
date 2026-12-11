"use client";
import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { FieldErrors, LeadInput, validateStep } from "@/lib/leads";
import { track } from "@/lib/track";

type Opt = [string, string];
const OPTIONS: Record<string, Opt[]> = {
  interest: [["pv_battery", "Solaranlage + Speicher"], ["battery_retrofit", "Speicher nachrüsten"], ["ems", "Energiemanagement (WP/E-Auto)"], ["unsure", "Noch unsicher"]],
  ownership: [["yes", "Ja, ich bin Eigentümer:in"], ["planned", "Kauf/Bau geplant"], ["no", "Nein, ich miete"]],
  propertyType: [["detached", "Einfamilienhaus"], ["semi_terraced", "Doppel-/Reihenhaus"], ["multi_family", "Mehrfamilienhaus"]],
  consumptionBand: [["lt2500", "unter 2.500 kWh"], ["2500_4000", "2.500–4.000 kWh"], ["4000_6000", "4.000–6.000 kWh"], ["gt6000", "über 6.000 kWh"]],
  hasPv: [["no", "Nein"], ["yes", "Ja, bereits vorhanden"]],
  timeline: [["0_3", "In 0–3 Monaten"], ["3_6", "In 3–6 Monaten"], ["6_12", "In 6–12 Monaten"], ["researching", "Ich informiere mich nur"]],
  contactPreference: [["email", "E-Mail"], ["phone", "Rückruf"], ["video", "Video-Termin"]],
};

const STEP_TITLES = ["Ihr Zuhause", "Ihr Energiebedarf", "Kontakt"];

function RadioGroup({ name, legend, value, error, onChange }: { name: keyof LeadInput; legend: string; value?: string; error?: string; onChange: (v: string) => void }) {
  return (
    <fieldset className="mb-5" aria-describedby={error ? `${name}-err` : undefined}>
      <legend className="mb-2 font-medium text-navy">{legend}</legend>
      <div className="grid gap-2 sm:grid-cols-2">
        {OPTIONS[name].map(([v, l]) => (
          <label key={v} className={`flex cursor-pointer items-center gap-2 rounded-lg border-2 px-3 py-2 ${value === v ? "border-teal bg-teal/5" : "border-sky bg-white"}`}>
            <input type="radio" name={name} value={v} checked={value === v} onChange={() => onChange(v)} className="accent-teal" />
            <span>{l}</span>
          </label>
        ))}
      </div>
      {error && <p id={`${name}-err`} role="alert" className="mt-1 text-sm text-red-700">{error}</p>}
    </fieldset>
  );
}

function TextField({ id, label, type = "text", value, error, onChange, autoComplete, hint, required = true, inputMode }: { id: keyof LeadInput; label: string; type?: string; value?: string; error?: string; onChange: (v: string) => void; autoComplete?: string; hint?: string; required?: boolean; inputMode?: "numeric" | "email" | "tel" | "text" }) {
  return (
    <div className="mb-5">
      <label htmlFor={id} className="block font-medium text-navy">{label}{!required && <span className="font-normal text-slate"> (optional)</span>}</label>
      <input
        id={id}
        type={type}
        value={value ?? ""}
        onChange={(e) => onChange(e.target.value)}
        autoComplete={autoComplete}
        inputMode={inputMode}
        aria-invalid={!!error}
        aria-describedby={[hint ? `${id}-hint` : "", error ? `${id}-err` : ""].join(" ").trim() || undefined}
        className={`mt-1 w-full rounded-lg border-2 bg-white px-3 py-2 ${error ? "border-red-600" : "border-sky focus:border-teal"}`}
      />
      {hint && <p id={`${id}-hint`} className="mt-1 text-xs text-slate">{hint}</p>}
      {error && <p id={`${id}-err`} role="alert" className="mt-1 text-sm text-red-700">{error}</p>}
    </div>
  );
}

export function LeadForm({ source = "beratung", defaultInterest }: { source?: string; defaultInterest?: LeadInput["interest"] }) {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [data, setData] = useState<Partial<LeadInput>>({ interest: defaultInterest, privacyConsent: false, marketingConsent: false });
  const [errors, setErrors] = useState<FieldErrors>({});
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState("");
  const started = useRef(false);
  const headingRef = useRef<HTMLHeadingElement>(null);

  const set = <K extends keyof LeadInput>(k: K, v: LeadInput[K]) => {
    if (!started.current) {
      started.current = true;
      track("lead_form_start", { form_id: "lead_main", form_source: source });
    }
    setData((d) => ({ ...d, [k]: v }));
    setErrors((e) => ({ ...e, [k]: undefined }));
  };

  const next = () => {
    const e = validateStep(step, data);
    setErrors(e);
    if (Object.keys(e).length) {
      track("form_validation_error", { form_id: "lead_main", form_step: step, error_fields: Object.keys(e).join(",") });
      return;
    }
    track("lead_form_step", { form_id: "lead_main", form_step: step + 1 });
    setStep((s) => s + 1);
    setTimeout(() => headingRef.current?.focus(), 0);
  };

  const submit = async (ev: React.FormEvent) => {
    ev.preventDefault();
    if (step < 3) return next();
    const e = validateStep(3, data);
    setErrors(e);
    if (Object.keys(e).length) return;
    setSubmitting(true);
    setServerError("");
    try {
      const utm = JSON.parse(sessionStorage.getItem("ew_utm") ?? "{}");
      const res = await fetch("/api/leads", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...data, landingPage: source, utm }),
      });
      const json = await res.json();
      if (!res.ok) {
        setErrors(json.errors ?? {});
        setServerError(json.message ?? "Bitte prüfen Sie Ihre Angaben.");
        return;
      }
      track("generate_lead", { form_id: "lead_main", form_source: source, lead_segment: json.segment, lead_grade: json.grade, value: 1, currency: "EUR" });
      sessionStorage.setItem("ew_last_lead", JSON.stringify(json));
      router.push("/danke");
    } catch {
      setServerError("Verbindung fehlgeschlagen. Bitte versuchen Sie es erneut.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={submit} noValidate className="rounded-2xl border border-sky bg-white p-5 shadow-sm md:p-8" aria-labelledby="lf-title">
      <div className="mb-4">
        <p className="text-sm text-slate">Schritt {step} von 3</p>
        <div className="mt-2 flex gap-2" aria-hidden="true">
          {[1, 2, 3].map((i) => <span key={i} className={`h-2 flex-1 rounded-full ${i <= step ? "bg-teal" : "bg-sky"}`} />)}
        </div>
        <h2 id="lf-title" ref={headingRef} tabIndex={-1} className="mt-4 text-2xl font-bold text-navy">{STEP_TITLES[step - 1]}</h2>
      </div>

      {step === 1 && (
        <>
          <RadioGroup name="interest" legend="Wofür interessieren Sie sich?" value={data.interest} error={errors.interest} onChange={(v) => set("interest", v as LeadInput["interest"])} />
          <RadioGroup name="ownership" legend="Sind Sie Eigentümer:in der Immobilie?" value={data.ownership} error={errors.ownership} onChange={(v) => set("ownership", v as LeadInput["ownership"])} />
          {data.ownership === "no" && (
            <p className="mb-4 rounded-lg bg-sky p-3 text-sm">Als Mieter:in ist ein Balkonkraftwerk oft die passende Option – <Link className="text-teal underline" href="/ratgeber">siehe Ratgeber</Link>. Sie können trotzdem fortfahren.</p>
          )}
          <RadioGroup name="propertyType" legend="Gebäudetyp" value={data.propertyType} error={errors.propertyType} onChange={(v) => set("propertyType", v as LeadInput["propertyType"])} />
          <TextField id="postcode" label="Postleitzahl" inputMode="numeric" autoComplete="postal-code" value={data.postcode} error={errors.postcode} onChange={(v) => set("postcode", v.replace(/\D/g, "").slice(0, 5))} hint="Wir sind aktuell in Berlin, Brandenburg, Hamburg und München tätig." />
        </>
      )}
      {step === 2 && (
        <>
          <RadioGroup name="consumptionBand" legend="Ungefährer Stromverbrauch pro Jahr" value={data.consumptionBand} error={errors.consumptionBand} onChange={(v) => set("consumptionBand", v as LeadInput["consumptionBand"])} />
          <RadioGroup name="hasPv" legend="Haben Sie bereits eine Solaranlage?" value={data.hasPv} error={errors.hasPv} onChange={(v) => set("hasPv", v as LeadInput["hasPv"])} />
          <RadioGroup name="timeline" legend="Wann möchten Sie umsetzen?" value={data.timeline} error={errors.timeline} onChange={(v) => set("timeline", v as LeadInput["timeline"])} />
        </>
      )}
      {step === 3 && (
        <>
          <TextField id="firstName" label="Vorname" autoComplete="given-name" value={data.firstName} error={errors.firstName} onChange={(v) => set("firstName", v)} />
          <TextField id="email" label="E-Mail" type="email" inputMode="email" autoComplete="email" value={data.email} error={errors.email} onChange={(v) => set("email", v.trim())} />
          <RadioGroup name="contactPreference" legend="Wie dürfen wir Sie kontaktieren?" value={data.contactPreference} error={errors.contactPreference} onChange={(v) => set("contactPreference", v as LeadInput["contactPreference"])} />
          <TextField id="phone" label="Telefon" type="tel" inputMode="tel" autoComplete="tel" required={data.contactPreference === "phone"} value={data.phone} error={errors.phone} onChange={(v) => set("phone", v)} hint="Nur nötig, wenn Sie einen Rückruf wünschen. Kein Anruf ohne Ihre Terminwahl." />
          <div className="mb-3">
            <label className="flex items-start gap-2">
              <input type="checkbox" checked={!!data.privacyConsent} onChange={(e) => set("privacyConsent", e.target.checked)} className="mt-1 accent-teal" aria-invalid={!!errors.privacyConsent} aria-describedby={errors.privacyConsent ? "privacyConsent-err" : undefined} />
              <span className="text-sm">Ich habe die <Link href="/datenschutz" className="text-teal underline">Datenschutzhinweise</Link> gelesen. Meine Angaben werden nur zur Bearbeitung meiner Anfrage genutzt und nach 24 Monaten ohne Vertrag gelöscht.</span>
            </label>
            {errors.privacyConsent && <p id="privacyConsent-err" role="alert" className="mt-1 text-sm text-red-700">{errors.privacyConsent}</p>}
          </div>
          <label className="mb-5 flex items-start gap-2">
            <input type="checkbox" checked={!!data.marketingConsent} onChange={(e) => set("marketingConsent", e.target.checked)} className="mt-1 accent-teal" />
            <span className="text-sm">Optional: Ich möchte den EnergiWise-Ratgeber per E-Mail erhalten (max. 2× pro Monat, jederzeit abbestellbar).</span>
          </label>
        </>
      )}

      {serverError && <p role="alert" className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-800">{serverError}</p>}

      <div className="flex flex-wrap items-center justify-between gap-3">
        {step > 1 ? (
          <button type="button" onClick={() => setStep((s) => s - 1)} className="rounded-lg border-2 border-navy px-4 py-2 font-semibold text-navy">Zurück</button>
        ) : <span />}
        <button type="submit" disabled={submitting} className="rounded-lg bg-teal px-6 py-3 font-semibold text-white hover:bg-teal-dark disabled:opacity-60">
          {step < 3 ? "Weiter" : submitting ? "Wird gesendet…" : "Kostenlose Beratung anfragen"}
        </button>
      </div>
      <p className="mt-4 text-xs text-slate">Unverbindlich. Kein Verkaufsdruck. Demo: In der Online-Demo werden keine Daten gespeichert; lokal nur in <code>website/data/leads.jsonl</code>.</p>
    </form>
  );
}
