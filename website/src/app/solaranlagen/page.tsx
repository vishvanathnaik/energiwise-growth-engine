import type { Metadata } from "next";
import { ProductPage } from "@/components/ProductPage";
import { HouseSolar } from "@/components/Illustrations";

export const metadata: Metadata = {
  title: "Solaranlage fürs Einfamilienhaus – Planung & Kosten",
  description: "Photovoltaik fürs Eigenheim in Berlin, Brandenburg, Hamburg & München: Auslegung, Kosten pro kWp, Ertrag und Eigenverbrauch – transparent erklärt.",
  alternates: { canonical: "/solaranlagen" },
};

export default function Page() {
  return (
    <ProductPage
      slug="solaranlagen"
      schemaName="Planung und Installation von Photovoltaikanlagen"
      eyebrow="Photovoltaik"
      title="Solaranlagen, die zu Ihrem Verbrauch passen"
      intro="Nicht so groß wie möglich, sondern so sinnvoll wie möglich: Wir legen Ihre Anlage nach Dach, Verbrauch und Zukunftsplänen (E-Auto, Wärmepumpe) aus."
      art={<HouseSolar />}
      benefits={[
        { icon: "☀️", title: "Ertrag realistisch geplant", text: "Wir rechnen mit regionalen Erträgen (z. B. ~950 kWh/kWp in Berlin) statt Bestwerten." },
        { icon: "📄", title: "Angebot mit Einzelposten", text: "Module, Wechselrichter, Gerüst, Zählerschrank, Anmeldung – jeder Posten einzeln ausgewiesen." },
        { icon: "🛠️", title: "Zertifizierte Partner-Betriebe", text: "Installation durch geprüfte Elektro-Fachbetriebe aus Ihrer Region." },
      ]}
      specs={[
        ["Typische Größe", "6–12 kWp für Einfamilienhäuser"],
        ["Module", "Monokristallin, Glas-Glas oder Glas-Folie, ~420–450 Wp je Modul"],
        ["Wechselrichter", "Hybrid-Wechselrichter (speicherbereit)"],
        ["Leistungsgarantie", "Herstellerabhängig, typischerweise 25–30 Jahre (Angabe im Angebot)"],
        ["Steuer", "0 % MwSt. für Anlagen auf Wohngebäuden (§12 Abs. 3 UStG)"],
        ["Netz", "Anmeldung beim Netzbetreiber & Marktstammdatenregister inklusive"],
      ]}
      honestNote={{ title: "Ehrlich gesagt: Einspeisen allein lohnt kaum noch", text: "Mit 7,70 ct/kWh Einspeisevergütung (≤10 kWp, ab 08/2026) entsteht der Großteil des Nutzens durch Eigenverbrauch. Deshalb planen wir Ihre Anlage rund um Ihren Verbrauch – und sagen Ihnen auch, wenn eine kleinere Anlage reicht." }}
      faq={[
        { q: "Wie groß sollte meine Anlage sein?", a: "Faustregel: Dachfläche und Verbrauch bestimmen die Größe. Für 4.500 kWh Jahresverbrauch sind 7–9 kWp üblich; mit E-Auto oder Wärmepumpe mehr." },
        { q: "Was kostet eine Solaranlage pro kWp?", a: "Laut Verbraucherzentrale NRW (Auswertung ~70 Angebote, 2025–2026) etwa 1.010–2.090 € je kWp, abhängig von der Größe." },
        { q: "Funktioniert Photovoltaik auch bei Ost-West-Dächern?", a: "Ja. Der Ertrag ist etwas geringer, die Erzeugung verteilt sich aber besser über den Tag – gut für den Eigenverbrauch." },
      ]}
    />
  );
}
