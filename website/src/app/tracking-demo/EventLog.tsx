"use client";
import { useEffect, useState } from "react";
import { clearEventLog, CONSENT_KEY, hasAnalyticsConsent, readEventLog, track } from "@/lib/track";

export function EventLog() {
  const [events, setEvents] = useState<Record<string, unknown>[]>([]);
  const [consent, setConsent] = useState(false);
  useEffect(() => {
    const load = () => { setEvents(readEventLog()); setConsent(hasAnalyticsConsent()); };
    const t = setTimeout(load, 0);
    window.addEventListener("ew-track", load);
    return () => { clearTimeout(t); window.removeEventListener("ew-track", load); };
  }, []);
  const toggle = () => {
    localStorage.setItem(CONSENT_KEY, JSON.stringify({ analytics: !consent, ts: new Date().toISOString() }));
    track("consent_update", { analytics_storage: !consent ? "granted" : "denied" });
  };
  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <p>Analytics-Einwilligung: <strong className={consent ? "text-teal" : "text-red-700"}>{consent ? "erteilt" : "nicht erteilt"}</strong></p>
        <button onClick={toggle} className="rounded-lg border-2 border-navy px-3 py-1 font-semibold text-navy">{consent ? "Widerrufen" : "Erteilen"}</button>
        <button onClick={clearEventLog} className="rounded-lg border-2 border-slate px-3 py-1 text-slate">Protokoll leeren</button>
      </div>
      <p className="mb-4 text-sm text-slate">Spalte „dataLayer“: ✔ = an dataLayer übergeben (Einwilligung vorhanden), ✖ = nur lokal protokolliert.</p>
      <div className="overflow-x-auto rounded-xl border border-sky bg-white">
        <table className="w-full min-w-[640px] text-left text-sm">
          <thead className="bg-sky"><tr><th className="p-2">Zeit</th><th className="p-2">Event</th><th className="p-2">dataLayer</th><th className="p-2">Parameter</th></tr></thead>
          <tbody>
            {events.length === 0 && <tr><td colSpan={4} className="p-4 text-slate">Noch keine Events. Klicken Sie sich durch die Website und kehren Sie zurück.</td></tr>}
            {events.map((e, i) => {
              const { ts, event, consented, ...rest } = e as { ts: string; event: string; consented: boolean };
              return (
                <tr key={i} className="border-t border-sky align-top">
                  <td className="tabular p-2 whitespace-nowrap">{new Date(ts).toLocaleTimeString("de-DE")}</td>
                  <td className="p-2 font-mono font-semibold text-navy">{event}</td>
                  <td className="p-2">{consented ? "✔" : "✖"}</td>
                  <td className="p-2 font-mono text-xs break-all">{JSON.stringify(rest)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
