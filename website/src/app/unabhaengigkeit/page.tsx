import type { Metadata } from "next";
import { LandingPage } from "@/components/LandingPage";
import { DashboardArt } from "@/components/Illustrations";

export const metadata: Metadata = {
  title: "Energie-Unabhängigkeit: PV, Speicher, Wärmepumpe & E-Auto",
  description: "Ihr Haus als steuerbares Kraftwerk: Photovoltaik, Speicher und Energiemanagement für Wärmepumpe und Wallbox – technisch sauber geplant.",
  alternates: { canonical: "/unabhaengigkeit" },
};

export default function Page() {
  return (
    <LandingPage
      segment="independence"
      interest="ems"
      eyebrow="Für Technik-Interessierte"
      title="Ihr Haus als Kraftwerk – Sie behalten die Kontrolle."
      intro="PV, Speicher, Wärmepumpe und Wallbox als ein System geplant. Mit Datenzugang, offenen Spezifikationen und zertifizierten Fachbetrieben."
      art={<DashboardArt />}
      pains={[
        { icon: "🔌", title: "„Versteht der Installateur Systemintegration?“", text: "Wir planen Schnittstellen (SG-Ready, Wallbox, Smart Meter) vor der Installation." },
        { icon: "🔒", title: "„Bin ich in einem geschlossenen System gefangen?“", text: "Wir nennen Hersteller und Schnittstellen im Angebot und bieten Datenexport." },
        { icon: "⚡", title: "„Was ist mit Notstrom?“", text: "Ersatzstrom ist optional möglich – wir erklären, was er leistet und was nicht." },
      ]}
      proofTitle="Technische Transparenz"
      proof={[
        "Datenblätter aller Komponenten vor Vertragsabschluss",
        "Berücksichtigung des Solarspitzengesetzes (60 %-Einspeisebegrenzung ohne Smart Meter)",
        "Vorbereitung für dynamische Stromtarife",
        "Monitoring in kWh statt Marketing-Prozenten",
      ]}
      honest="Ein EMS lohnt sich vor allem mit großen steuerbaren Verbrauchern wie Wärmepumpe oder E-Auto. Ohne diese empfehlen wir es nicht."
      faq={[
        { q: "Wie groß wird eine Anlage mit Wärmepumpe und E-Auto?", a: "Häufig 10–15 kWp und 10–15 kWh Speicher, abhängig von Dach und Verbrauch (oft 7.000–10.000 kWh)." },
        { q: "Kann ich meine Daten exportieren?", a: "Ja, mindestens als CSV. Weitere Schnittstellen sind herstellerabhängig und stehen im Angebot." },
      ]}
    />
  );
}
