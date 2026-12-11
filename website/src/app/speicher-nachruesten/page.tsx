import type { Metadata } from "next";
import { LandingPage } from "@/components/LandingPage";
import { BatteryArt } from "@/components/Illustrations";

export const metadata: Metadata = {
  title: "Stromspeicher nachrüsten – kostenloser Kompatibilitäts-Check",
  description: "Sie haben schon eine Solaranlage? Speicher nachrüsten und mehr eigenen Strom nutzen. Kostenloser Check Ihrer bestehenden Anlage, ohne Verkaufsdruck.",
  alternates: { canonical: "/speicher-nachruesten" },
};

export default function Page() {
  return (
    <LandingPage
      segment="retrofit"
      interest="battery_retrofit"
      eyebrow="Für bestehende Solaranlagen"
      title="Mehr von dem Strom behalten, den Ihr Dach schon erzeugt."
      intro="Wir prüfen kostenlos, ob und wie sich ein Speicher an Ihre Anlage anschließen lässt – verständlich erklärt, schriftlich und ohne Zeitdruck."
      art={<BatteryArt />}
      pains={[
        { icon: "🔧", title: "„Passt das zu meinem alten Wechselrichter?“", text: "Wir prüfen Wechselrichter, Zählerschrank und Platz anhand Ihrer Unterlagen." },
        { icon: "🧯", title: "„Ist ein Speicher im Haus sicher?“", text: "Wir setzen auf LFP-Zellchemie und Installation durch Fachbetriebe nach Herstellervorgaben." },
        { icon: "📅", title: "„Meine Einspeisevergütung läuft bald aus.“", text: "Nach 20 Jahren endet die feste Vergütung. Dann wird Eigenverbrauch besonders wertvoll." },
      ]}
      proofTitle="So einfach wie möglich"
      proof={[
        "Kostenloser Kompatibilitäts-Check",
        "Angebot in verständlicher Sprache, schriftlich",
        "Rückruf nur zu Ihrem Wunschtermin",
        "Angehörige können gern an der Beratung teilnehmen",
      ]}
      honest="Ein nachgerüsteter Speicher rechnet sich allein meist langsam (in unserem Beispiel rund 13–14 Jahre). Er lohnt sich vor allem, wenn Ihre Einspeisevergütung endet oder Ihnen Unabhängigkeit wichtig ist."
      faq={[
        { q: "Was kostet ein Speicher zum Nachrüsten?", a: "Laut Verbraucherzentrale NRW etwa 360–510 € je kWh installiert, abhängig von der Größe. Bei AC-Kopplung kann ein eigener Wechselrichter hinzukommen." },
        { q: "Was passiert, wenn meine EEG-Vergütung endet?", a: "Nach Ablauf der 20 Jahre (plus Inbetriebnahmejahr) erhalten Sie nur noch einen marktbasierten Wert. Selbst genutzter Strom wird dann deutlich wertvoller." },
      ]}
    />
  );
}
