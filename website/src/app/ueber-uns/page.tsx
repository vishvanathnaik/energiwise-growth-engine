import type { Metadata } from "next";
import { PageHero, Section, Cards, CtaBand } from "@/components/Blocks";

export const metadata: Metadata = {
  title: "Über uns – warum wir offen rechnen",
  description: "EnergiWise (fiktiv) – ein Klimatech-Startup aus Berlin für Solar, Speicher und Energiemanagement mit transparenter Wirtschaftlichkeit.",
  alternates: { canonical: "/ueber-uns" },
};

export default function Page() {
  return (
    <>
      <PageHero eyebrow="Über EnergiWise" title="Wir glauben: Gute Energieentscheidungen brauchen klare Zahlen." intro="EnergiWise ist ein (fiktives) Berliner Startup. Unser Versprechen: Sie sehen jede Annahme, bevor Sie unterschreiben." />
      <Section title="Woran wir uns messen lassen">
        <Cards items={[
          { icon: "📐", title: "Offene Methodik", text: "Unser Rechner und unsere Quellen sind öffentlich. Wenn sich Marktdaten ändern, aktualisieren wir sie mit Datum." },
          { icon: "🔍", title: "Ist-gegen-Plan-Bericht", text: "Nach 12 Monaten vergleichen wir Ihren tatsächlichen Ertrag mit unserer Schätzung – auch wenn er darunter liegt." },
          { icon: "🚫", title: "Keine Druckverkäufe", text: "Keine Countdown-Angebote, keine unaufgeforderten Anrufe, keine vorausgewählten Häkchen." },
        ]} />
      </Section>
      <Section tone="white" title="Wie wir arbeiten">
        <div className="grid gap-6 md:grid-cols-2">
          <p className="text-slate">Wir planen, beraten und koordinieren. Die Installation übernehmen zertifizierte Elektro-Fachbetriebe aus Ihrer Region, mit denen wir feste Qualitätsstandards vereinbaren. So verbinden wir digitale Planung mit lokalem Handwerk.</p>
          <p className="text-slate">Zum Start sind wir in Berlin, im Berliner Umland (Brandenburg), in Hamburg und im Großraum München aktiv – Regionen mit vielen Eigenheimen und guter Erreichbarkeit für unsere Partner.</p>
        </div>
      </Section>
      <Section tone="sky">
        <p className="rounded-2xl bg-white p-6 text-slate"><strong className="text-navy">Transparenzhinweis:</strong> Dieses Unternehmen ist fiktiv und Teil eines Portfolio-Projekts. Deshalb zeigen wir bewusst keine Team-Fotos, Kundenstimmen, Bewertungen oder Siegel – wir würden sie sonst erfinden müssen.</p>
      </Section>
      <CtaBand title="Lernen Sie uns kennen" text="Ein Gespräch, ein Rechenweg, kein Druck." location="about_band" />
    </>
  );
}
