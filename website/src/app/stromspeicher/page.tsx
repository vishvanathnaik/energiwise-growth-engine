import type { Metadata } from "next";
import { ProductPage } from "@/components/ProductPage";
import { BatteryArt } from "@/components/Illustrations";

export const metadata: Metadata = {
  title: "Stromspeicher für Photovoltaik – lohnt sich das?",
  description: "Batteriespeicher fürs Eigenheim: Eigenversorgung, Kosten pro kWh, Amortisation und ehrliche Einordnung. Auch zum Nachrüsten bestehender Anlagen.",
  alternates: { canonical: "/stromspeicher" },
};

export default function Page() {
  return (
    <ProductPage
      slug="stromspeicher"
      schemaName="Batteriespeicher für Photovoltaikanlagen"
      eyebrow="Batteriespeicher"
      title="Sonnenstrom für den Abend speichern"
      intro="Ein Speicher hebt Ihre Eigenversorgung typischerweise deutlich an. Wir zeigen Ihnen offen, was er bringt – und was nicht."
      art={<BatteryArt />}
      benefits={[
        { icon: "🌙", title: "Mehr Eigenversorgung", text: "Im Beispiel (8 kWp, 10 kWh, 4.500 kWh Verbrauch) steigt die Eigenversorgung von ca. 42 % auf ca. 68 %." },
        { icon: "🧯", title: "Sichere LFP-Technik", text: "Lithium-Eisenphosphat-Zellen mit hoher Zyklenfestigkeit; Garantiebedingungen stehen im Angebot." },
        { icon: "📈", title: "Bereit für dynamische Tarife", text: "Mit Energiemanagement kann der Speicher künftig auch günstige Netzstunden nutzen." },
      ]}
      specs={[
        ["Typische Kapazität", "5–15 kWh nutzbar"],
        ["Zellchemie", "LFP (Lithium-Eisenphosphat)"],
        ["Kopplung", "DC (Neuanlage) oder AC (Nachrüstung)"],
        ["Preisspanne", "ca. 360–510 € je kWh installiert (Verbraucherzentrale NRW)"],
        ["Notstrom/Ersatzstrom", "Optional, abhängig vom Wechselrichter"],
        ["Garantie", "Herstellerabhängig, häufig 10 Jahre (Angabe im Angebot)"],
      ]}
      honestNote={{ title: "Ehrlich gesagt: Der Speicher allein rechnet sich langsamer", text: "In unserem Rechenbeispiel amortisiert sich der Speicher-Anteil nach rund 13–14 Jahren – langsamer als die Module. Er lohnt sich vor allem, wenn Ihnen Unabhängigkeit wichtig ist, Sie abends viel Strom verbrauchen, die Einspeisevergütung künftig sinkt oder Sie dynamische Tarife nutzen wollen." }}
      faq={[
        { q: "Wie groß sollte der Speicher sein?", a: "Als Orientierung ca. 1 kWh Speicher je 1.000 kWh Jahresverbrauch bzw. je kWp – größer bringt oft wenig Zusatznutzen." },
        { q: "Kann ich einen Speicher nachrüsten?", a: "In den meisten Fällen ja, entweder über einen Hybrid-Wechselrichter oder AC-gekoppelt. Wir prüfen das kostenlos." },
        { q: "Ist ein Speicher im Keller sicher?", a: "LFP-Speicher gelten als thermisch stabil. Installation nach Herstellervorgaben und gültigen Normen durch Fachbetriebe ist Pflicht." },
      ]}
    />
  );
}
