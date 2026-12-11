import type { Metadata } from "next";
import { PageHero, Section } from "@/components/Blocks";
import { LeadForm } from "@/components/LeadForm";
import { BookingSlots } from "@/components/BookingSlots";

export const metadata: Metadata = {
  title: "Kostenlose Beratung buchen",
  description: "30-minütige Video- oder Telefonberatung zu Solaranlage, Speicher und Energiemanagement – unverbindlich und ohne Verkaufsdruck.",
  alternates: { canonical: "/beratung" },
};

export default function Page() {
  return (
    <>
      <PageHero eyebrow="Beratung" title="Ihre kostenlose Energie-Beratung" intro="In drei kurzen Schritten zur Anfrage. Sie bestimmen Kanal und Zeitpunkt – wir melden uns innerhalb eines Werktags, nur auf dem gewünschten Weg." />
      <Section>
        <div className="grid gap-8 lg:grid-cols-[3fr_2fr]">
          <LeadForm source="beratung" />
          <aside className="space-y-4">
            <BookingSlots />
            <div className="rounded-2xl bg-sky p-5 text-sm">
              <h2 className="font-semibold text-navy">Was Sie erwartet</h2>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-slate">
                <li>Prüfung von Dach, Verbrauch und Zielen</li>
                <li>Vergleich mit und ohne Speicher</li>
                <li>Schriftliches Angebot mit Einzelposten</li>
                <li>Keine Verpflichtung, kein Zeitdruck</li>
              </ul>
            </div>
          </aside>
        </div>
      </Section>
    </>
  );
}
