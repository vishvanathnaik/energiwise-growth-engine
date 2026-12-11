import type { Metadata } from "next";
import { PageHero, Section, CtaBand, JsonLd } from "@/components/Blocks";
import { SavingsCalculator } from "@/components/SavingsCalculator";
import { TrackedLink } from "@/components/TrackedLink";
import { TrackPageView } from "@/components/TrackPageView";
import { calculateSavings, DEFAULTS, eur, num } from "@/lib/savings";

export const metadata: Metadata = {
  title: "Preise & Ersparnis – Solaranlage mit Speicher",
  description: "Was kostet eine Solaranlage mit Speicher? Öffentliche Preisspannen, drei Beispielpakete und ein Rechner mit allen Annahmen.",
  alternates: { canonical: "/preise" },
};

const PACKAGES = [
  { id: "kompakt", name: "Kompakt", kwp: 6, kwh: 6, consumption: 3200, for: "Kleinere Haushalte, 2 Personen" },
  { id: "familie", name: "Familie", kwp: 8, kwh: 10, consumption: 4500, for: "4-Personen-Haushalt", recommended: "Häufigste Ausgangslage – passt zu 4.000–5.000 kWh Verbrauch" },
  { id: "unabhaengig", name: "Unabhängig", kwp: 12, kwh: 15, consumption: 8000, for: "Mit Wärmepumpe und/oder E-Auto (inkl. EMS)" },
];

export default function Page() {
  return (
    <>
      <TrackPageView event="pricing_page_view" />
      <PageHero eyebrow="Preise & Ersparnis" title="Was kostet es – und was bringt es?" intro="Wir veröffentlichen Preisspannen statt Lockangeboten. Ihr Angebot zeigt jeden Posten einzeln. Alle Beispiele inkl. 0 % MwSt." />
      <Section title="Drei Beispielpakete" intro="Richtwerte auf Basis der Preisspannen der Verbraucherzentrale NRW (Mitte: 1.450 €/kWp, 450 €/kWh) ±15 %. Ihr Haus kann abweichen.">
        <ul className="grid gap-5 md:grid-cols-3">
          {PACKAGES.map((p) => {
            const r = calculateSavings({ ...DEFAULTS, systemKwp: p.kwp, batteryKwh: p.kwh, annualConsumptionKwh: p.consumption });
            return (
              <li key={p.id} className={`relative flex flex-col rounded-2xl border-2 bg-white p-6 ${p.recommended ? "border-teal" : "border-sky"}`}>
                {p.recommended && <p className="mb-2 inline-block self-start rounded-full bg-teal px-3 py-1 text-xs font-semibold text-white">Empfohlen: {p.recommended}</p>}
                <h3 className="text-2xl font-bold text-navy">{p.name}</h3>
                <p className="text-slate">{p.for}</p>
                <p className="tabular mt-4 text-sm text-slate">{p.kwp} kWp + {p.kwh} kWh Speicher</p>
                <p className="tabular text-2xl font-bold text-navy">{eur(r.investment * 0.85)} – {eur(r.investment * 1.15)}</p>
                <dl className="tabular mt-4 space-y-1 text-sm">
                  <div className="flex justify-between"><dt>Erzeugung/Jahr</dt><dd>{num(r.generationKwh)} kWh</dd></div>
                  <div className="flex justify-between"><dt>Eigenversorgung</dt><dd>~{Math.round(r.selfSufficiency * 100)} %</dd></div>
                  <div className="flex justify-between"><dt>Nutzen/Jahr (Schätzung)</dt><dd>~{eur(r.annualBenefit)}</dd></div>
                  <div className="flex justify-between"><dt>Einfache Amortisation</dt><dd>~{r.simplePaybackYears.toLocaleString("de-DE")} J.</dd></div>
                </dl>
                <div className="mt-auto pt-5">
                  <TrackedLink href="/beratung" location={`pricing_${p.id}`} variant={p.recommended ? "primary" : "secondary"} className="w-full">Dieses Paket prüfen lassen</TrackedLink>
                </div>
              </li>
            );
          })}
        </ul>
      </Section>
      <Section tone="white" title="Was im Preis steckt">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[560px] text-left">
            <thead><tr className="border-b-2 border-navy"><th className="py-2">Posten</th><th>Im Angebot ausgewiesen</th><th>Hinweis</th></tr></thead>
            <tbody className="text-slate">
              {[
                ["Module & Unterkonstruktion", "Ja, einzeln", "Hersteller & Leistungsgarantie benannt"],
                ["Wechselrichter", "Ja, einzeln", "Hybrid = speicherbereit"],
                ["Speicher", "Ja, einzeln", "Nutzbare kWh, Garantie-Zyklen"],
                ["Gerüst", "Ja, einzeln", "Häufig „versteckter“ Posten bei anderen Angeboten"],
                ["Zählerschrank", "Ja, falls nötig", "Altbauten oft betroffen"],
                ["Netzanmeldung & MaStR", "Inklusive", "—"],
                ["Energiemanagement", "Optional", "Nur wenn messbarer Nutzen"],
              ].map((r) => <tr key={r[0]} className="border-b border-sky"><th scope="row" className="py-2 font-medium text-navy">{r[0]}</th><td>{r[1]}</td><td>{r[2]}</td></tr>)}
            </tbody>
          </table>
        </div>
      </Section>
      <Section id="rechner" title="Ihr persönlicher Rechner">
        <SavingsCalculator />
      </Section>
      <Section tone="sky" title="Finanzierung">
        <p className="max-w-3xl text-slate">Die KfW bietet mit dem Programm 270 einen zinsgünstigen Kredit für PV-Anlagen und Speicher – <strong>keinen Zuschuss</strong>. Der Antrag muss vor Projektbeginn über Ihre Hausbank gestellt werden. Wir zeigen Ihnen in der Beratung, wie sich eine Finanzierung auf die Monatsrechnung auswirkt.</p>
        <div className="mt-4"><TrackedLink href="/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026" location="pricing_financing" variant="secondary">Ratgeber: Kosten & Wirtschaftlichkeit</TrackedLink></div>
      </Section>
      <CtaBand title="Ihr Angebot – Posten für Posten" text="In 30 Minuten zur ehrlichen Einschätzung für Ihr Dach." location="pricing_band" />
      <JsonLd data={{ "@context": "https://schema.org", "@type": "OfferCatalog", name: "EnergiWise Beispielpakete (fiktiv)", itemListElement: PACKAGES.map((p) => ({ "@type": "Offer", name: p.name, description: `${p.kwp} kWp + ${p.kwh} kWh` })) }} />
    </>
  );
}
