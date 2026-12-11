"use client";
import { useEffect, useState } from "react";
import { track } from "@/lib/track";

/** Demo slot picker. Production: Calendly / HubSpot Meetings embed (see documentation/integrations.md). */
export function BookingSlots() {
  const [days, setDays] = useState<{ key: string; label: string; slots: string[] }[]>([]);
  const [picked, setPicked] = useState<string | null>(null);
  useEffect(() => {
    const out: { key: string; label: string; slots: string[] }[] = [];
    const d = new Date();
    while (out.length < 5) {
      d.setDate(d.getDate() + 1);
      const wd = d.getDay();
      if (wd === 0 || wd === 6) continue;
      out.push({
        key: d.toISOString().slice(0, 10),
        label: d.toLocaleDateString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit" }),
        slots: wd % 2 ? ["09:00", "11:30", "16:00", "18:30"] : ["10:00", "14:00", "17:30"],
      });
    }
    const t = setTimeout(() => setDays(out), 0);
    return () => clearTimeout(t);
  }, []);
  return (
    <div className="rounded-2xl border border-sky bg-white p-5">
      <h2 className="text-xl font-bold text-navy">Wunschtermin wählen (Demo)</h2>
      <p className="mt-1 text-sm text-slate">30-minütige Video- oder Telefonberatung. In dieser Demo wird kein echter Termin gebucht.</p>
      <div className="mt-4 grid gap-3 sm:grid-cols-5">
        {days.map((d) => (
          <div key={d.key}>
            <p className="mb-2 text-sm font-semibold text-navy">{d.label}</p>
            <ul className="space-y-2">
              {d.slots.map((s) => {
                const id = `${d.key} ${s}`;
                return (
                  <li key={s}>
                    <button
                      type="button"
                      aria-pressed={picked === id}
                      onClick={() => {
                        setPicked(id);
                        track("book_consultation", { booking_slot: id, consultation_type: "video", value: 1, currency: "EUR" });
                      }}
                      className={`tabular w-full rounded-lg border-2 px-2 py-1.5 text-sm ${picked === id ? "border-teal bg-teal text-white" : "border-sky hover:border-teal"}`}
                    >
                      {s}
                    </button>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </div>
      <p aria-live="polite" className="mt-4 text-sm font-medium text-teal">{picked ? `Ausgewählt: ${picked} Uhr – Bestätigung würde per E-Mail folgen (Demo).` : ""}</p>
    </div>
  );
}
