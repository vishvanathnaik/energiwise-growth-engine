import type { Metadata } from "next";
import { PageHero, Section } from "@/components/Blocks";
import { DEFAULTS, MAX_AUTARKY } from "@/lib/savings";

export const metadata: Metadata = {
  title: "Methodik & Quellen",
  description: "Wie der EnergiWise-Rechner rechnet: Formeln, Annahmen und Quellen (BDEW, Bundesnetzagentur, Verbraucherzentrale, BMF).",
  alternates: { canonical: "/methodik" },
};

const SOURCES = [
  ["Haushaltsstrompreis 2026 (Ø bis 08/2026): 37,0 ct/kWh", "BDEW Strompreisanalyse 08/2026", "https://www.bdew.de/media/documents/BDEW_Strompreisanalyse_082026.pdf"],
  ["Einspeisevergütung ≤10 kWp ab 01.08.2026: 7,70 ct/kWh (Teileinspeisung)", "ADAC", "https://www.adac.de/rund-ums-haus/energie/spartipps/einspeiseverguetung-pv-anlagen"],
  ["PV-Preise ~1.010–2.090 €/kWp; Speicher ~360–510 €/kWh", "Verbraucherzentrale NRW", "https://www.verbraucherzentrale.de/wissen/energie/erneuerbare-energien/was-kostet-eine-photovoltaikanlage-49155"],
  ["0 % MwSt. auf PV-Anlagen & Speicher (Wohngebäude)", "Bundesfinanzministerium FAQ", "https://www.bundesfinanzministerium.de/Content/DE/FAQ/foerderung-photovoltaikanlagen.html"],
  ["Solarspitzengesetz: 60 %-Begrenzung, keine Vergütung bei negativen Preisen", "Verbraucherzentrale", "https://www.verbraucherzentrale.de/wissen/energie/erneuerbare-energien/eeg-202324-was-heute-fuer-photovoltaikanlagen-gilt-und-was-geplant-ist-75401"],
  ["PV-Zubau 2025: 16,4 GW", "Bundesnetzagentur", "https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/EN/2026/20260108_EEG.html"],
];

export default function Page() {
  return (
    <>
      <PageHero eyebrow="Transparenz" title="Methodik & Quellen" intro="So rechnet unser Rechner – Schritt für Schritt. Stand der Daten: 10.12.2026. Alle Werte sind Schätzungen und ersetzen keine individuelle Planung." />
      <Section title="Formeln">
        <ol className="list-decimal space-y-2 pl-6 text-slate">
          <li><strong>Erzeugung</strong> = Anlagengröße (kWp) × spezifischer Ertrag (kWh/kWp). Annahmen: Berlin/Brandenburg 950, Hamburg 900, München 1.050.</li>
          <li><strong>Eigenverbrauchsanteil</strong> = 25 % + 1,5 Prozentpunkte je kWh Speicher, maximal 50 % der Erzeugung und maximal {MAX_AUTARKY * 100} % des Jahresverbrauchs. (Vereinfachte Planungsregel, ersetzt keine Lastprofil-Simulation.)</li>
          <li><strong>Vermiedene Stromkosten</strong> = Eigenverbrauch × Strompreis ({DEFAULTS.gridPriceCt.toLocaleString("de-DE")} ct Standard).</li>
          <li><strong>Einspeiseerlös</strong> = (Erzeugung − Eigenverbrauch) × {DEFAULTS.feedInCt.toLocaleString("de-DE")} ct.</li>
          <li><strong>Investition</strong> = kWp × {DEFAULTS.pvPricePerKwp} € + kWh Speicher × {DEFAULTS.batteryPricePerKwh} € (Mitte der Verbraucherzentrale-Spannen).</li>
          <li><strong>Einfache Amortisation</strong> = Investition ÷ jährlicher Nutzen. Nicht berücksichtigt: Degradation, Wartung, Wechselrichtertausch, Finanzierung, Preisentwicklung.</li>
        </ol>
      </Section>
      <Section tone="white" title="Quellen (abgerufen 10.12.2026)">
        <ul className="space-y-3">
          {SOURCES.map(([fact, name, url]) => (
            <li key={url} className="rounded-xl bg-sky p-4">
              <p className="font-medium text-navy">{fact}</p>
              <a href={url} className="break-all text-sm text-teal underline" rel="noopener noreferrer" target="_blank">{name}</a>
            </li>
          ))}
        </ul>
      </Section>
      <Section tone="sky">
        <p className="rounded-2xl bg-white p-6 text-slate">Umweltangaben machen wir nur konkret und messbar (z. B. erzeugte kWh) – keine pauschalen Aussagen wie „klimaneutral“ oder „100 % grün“. Hintergrund: EU-Richtlinie 2024/825 (EmpCo), anwendbar seit 27.09.2026.</p>
      </Section>
    </>
  );
}
