import type { Metadata } from "next";
import { ProductPage } from "@/components/ProductPage";
import { DashboardArt } from "@/components/Illustrations";

export const metadata: Metadata = {
  title: "Energiemanagement für PV, Wärmepumpe & E-Auto",
  description: "Intelligentes Energiemanagement (EMS) verteilt Solarstrom auf Speicher, Wärmepumpe und Wallbox – messbar im Dashboard.",
  alternates: { canonical: "/energiemanagement" },
};

export default function Page() {
  return (
    <ProductPage
      slug="energiemanagement"
      schemaName="Energiemanagementsystem für Eigenheime"
      eyebrow="Energiemanagement (EMS)"
      title="Ihr Haus als steuerbares Kraftwerk"
      intro="Das EMS entscheidet, wohin Ihr Solarstrom fließt: in den Speicher, die Wärmepumpe oder das E-Auto. Sie sehen alle Werte im Dashboard."
      art={<DashboardArt />}
      benefits={[
        { icon: "🚗", title: "Überschussladen fürs E-Auto", text: "Laden, wenn die Sonne scheint – statt teuren Netzstrom am Abend." },
        { icon: "♨️", title: "Wärmepumpe einbinden", text: "Warmwasser und Heizung bevorzugt mit eigenem Strom betreiben." },
        { icon: "📊", title: "Messbar statt behauptet", text: "Erzeugung, Eigenverbrauch und Netzbezug in kWh – transparent im Dashboard." },
      ]}
      specs={[
        ["Funktionen", "PV-Überschusssteuerung, Speicher, Wallbox, Wärmepumpe (SG-Ready / Schnittstelle)"],
        ["Tarife", "Vorbereitet für dynamische Stromtarife (Smart Meter erforderlich)"],
        ["Datenzugang", "Export Ihrer Daten (CSV); Schnittstellen herstellerabhängig"],
        ["Regelwerk", "Berücksichtigt Einspeisebegrenzung nach Solarspitzengesetz"],
      ]}
      honestNote={{ title: "Ehrlich gesagt: Der Nutzen hängt von Ihren Verbrauchern ab", text: "Ohne E-Auto, Wärmepumpe oder dynamischen Tarif ist der Zusatznutzen eines EMS begrenzt. Wir empfehlen es nur, wenn es in Ihrem Haus messbar etwas verschiebt." }}
      faq={[
        { q: "Brauche ich ein Smart Meter?", a: "Für dynamische Tarife und volle Einspeiseleistung neuer Anlagen in der Regel ja. Wir klären das mit Ihrem Messstellenbetreiber." },
        { q: "Funktioniert das EMS mit meiner vorhandenen Wärmepumpe?", a: "Viele Wärmepumpen haben eine SG-Ready-Schnittstelle. Wir prüfen Ihr Modell vorab." },
      ]}
    />
  );
}
