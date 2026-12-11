"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

type Lead = { id: string; firstName: string; score: number; grade: string; label: string; action: string; segment: string; breakdown: { rule: string; points: number }[] };

export function ThankYou() {
  const [lead, setLead] = useState<Lead | null>(null);
  useEffect(() => {
    const raw = sessionStorage.getItem("ew_last_lead");
    const t = setTimeout(() => setLead(raw ? JSON.parse(raw) : null), 0);
    return () => clearTimeout(t);
  }, []);
  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="text-4xl font-bold text-navy">Vielen Dank{lead ? `, ${lead.firstName}` : ""}!</h1>
      <p className="mt-3 text-lg text-slate">Ihre Anfrage ist eingegangen. Wir melden uns innerhalb eines Werktags auf dem von Ihnen gewählten Weg.</p>
      <div className="mt-6 rounded-2xl bg-sky p-5">
        <h2 className="font-semibold text-navy">Bis dahin</h2>
        <ul className="mt-2 list-disc pl-5 text-slate">
          <li><Link className="text-teal underline" href="/preise#rechner">Rechnen Sie Varianten mit und ohne Speicher durch</Link></li>
          <li><Link className="text-teal underline" href="/ratgeber">Lesen Sie unseren Ratgeber</Link></li>
        </ul>
      </div>
      {lead && (
        <details className="mt-6 rounded-2xl border border-dashed border-slate p-5 text-sm">
          <summary className="cursor-pointer font-semibold text-navy">Portfolio-Demo: So wurde diese Anfrage im CRM bewertet</summary>
          <p className="mt-2">Lead-ID <code>{lead.id}</code> · Segment <strong>{lead.segment}</strong> · Score <strong>{lead.score}/100</strong> (Grade {lead.grade} – {lead.label})</p>
          <p className="mt-1">Nächster Schritt: {lead.action}</p>
          <ul className="mt-2 list-disc pl-5">
            {lead.breakdown.map((b) => <li key={b.rule}><code>{b.rule}</code>: +{b.points}</li>)}
          </ul>
        </details>
      )}
    </div>
  );
}
