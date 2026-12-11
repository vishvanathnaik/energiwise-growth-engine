import type { Metadata } from "next";
import Link from "next/link";
import { PageHero, Section, Cards, CtaBand, FaqList, JsonLd } from "@/components/Blocks";
import { TrackedLink } from "@/components/TrackedLink";
import { HouseSolar } from "@/components/Illustrations";
import { SavingsCalculator } from "@/components/SavingsCalculator";
import { FAQ } from "@/content/faq";

export const metadata: Metadata = {
  title: { absolute: "Solaranlage mit Speicher – transparent berechnet | EnergiWise" },
  description: "Solaranlage, Stromspeicher & Energiemanagement für Eigenheime in Berlin, Brandenburg, Hamburg und München. Alle Annahmen sichtbar, Ersparnis selbst nachrechnen.",
  alternates: { canonical: "/" },
};

const STATS = [
  { v: "37,0 ct", l: "Ø Haushaltsstrompreis 2026 je kWh", s: "BDEW 08/2026" },
  { v: "7,70 ct", l: "Einspeisevergütung ≤10 kWp ab 08/2026", s: "EEG / ADAC" },
  { v: "≈ 29 ct", l: "Mehrwert je selbst genutzter statt eingespeister kWh", s: "eigene Berechnung" },
  { v: "0 %", l: "Mehrwertsteuer auf PV & Speicher (Wohngebäude)", s: "BMF, §12 Abs. 3 UStG" },
];

export default function Home() {
  return (
    <>
      <PageHero
        eyebrow="Solar · Speicher · Energiemanagement"
        title="Eigener Strom vom Dach. Mit Zahlen, die Sie nachrechnen können."
        intro="Wir planen Solaranlage und Speicher für Ihr Zuhause in Berlin, Brandenburg, Hamburg und München – mit offenen Preisspannen, sichtbaren Annahmen und ohne Verkaufsdruck."
        art={<HouseSolar />}
      >
        <TrackedLink href="/preise#rechner" location="home_hero">Ersparnis berechnen</TrackedLink>
        <TrackedLink href="/beratung" location="home_hero_secondary" variant="secondary">Beratung buchen</TrackedLink>
      </PageHero>

      <Section tone="sky" title="Warum Eigenverbrauch heute zählt" intro="Die Logik von Solarstrom hat sich verschoben: Selbst nutzen lohnt sich deutlich mehr als einspeisen.">
        <dl className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {STATS.map((s) => (
            <div key={s.l} className="rounded-2xl bg-white p-5">
              <dt className="text-sm text-slate">{s.l}</dt>
              <dd className="tabular mt-1 text-3xl font-bold text-navy">{s.v}</dd>
              <dd className="mt-1 text-xs text-slate">Quelle: {s.s}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-4 text-sm"><Link href="/methodik" className="text-teal underline">Alle Quellen und Berechnungen ansehen</Link></p>
      </Section>

      <Section title="Was EnergiWise anders macht">
        <Cards
          items={[
            { icon: "🔢", title: "Transparente Wirtschaftlichkeit", text: "Öffentliche Preisspannen, Einzelposten im Angebot und ein Rechner, in dem jede Annahme sichtbar ist – auch dort, wo sich etwas langsamer rechnet." },
            { icon: "🔋", title: "System statt Module", text: "Solaranlage, Speicher und Energiemanagement aufeinander abgestimmt – damit möglichst viel Sonnenstrom im eigenen Haus bleibt." },
            { icon: "🤝", title: "Verlässlich & ohne Druck", text: "Feste Ansprechpartner, schriftliche Zusagen, kein Anruf ohne Ihre Terminwahl. Sie entscheiden in Ihrem Tempo." },
          ]}
        />
      </Section>

      <Section tone="white" title="Für welche Situation suchen Sie eine Lösung?">
        <ul className="grid gap-5 md:grid-cols-3">
          {[
            { href: "/fuer-familien", t: "Familien mit Eigenheim", d: "Planbare Energiekosten mit nachvollziehbarer Rechnung." },
            { href: "/unabhaengigkeit", t: "Maximale Unabhängigkeit", d: "PV, Speicher, Wärmepumpe & E-Auto intelligent vernetzt." },
            { href: "/speicher-nachruesten", t: "Bestehende Anlage", d: "Speicher nachrüsten und mehr vom eigenen Strom behalten." },
          ].map((s) => (
            <li key={s.href}>
              <Link href={s.href} className="block h-full rounded-2xl border-2 border-sky bg-paper p-6 hover:border-teal">
                <h3 className="text-lg font-semibold text-navy">{s.t}</h3>
                <p className="mt-2 text-slate">{s.d}</p>
                <span className="mt-3 inline-block font-semibold text-teal">Mehr erfahren →</span>
              </Link>
            </li>
          ))}
        </ul>
      </Section>

      <Section id="rechner" title="Rechnen Sie selbst">
        <SavingsCalculator />
      </Section>

      <Section tone="white" title="So läuft es ab">
        <ol className="grid gap-5 md:grid-cols-4">
          {["Ersparnis online abschätzen", "30-min-Beratung (Video/Telefon)", "Schriftliches Angebot mit Einzelposten", "Installation & Monitoring"].map((s, i) => (
            <li key={s} className="rounded-2xl bg-sky p-5">
              <span className="tabular text-3xl font-bold text-teal">{i + 1}</span>
              <p className="mt-2 font-semibold text-navy">{s}</p>
            </li>
          ))}
        </ol>
      </Section>

      <Section title="Häufige Fragen">
        <FaqList items={FAQ.slice(0, 4)} />
        <p className="mt-4"><Link href="/faq" className="font-semibold text-teal underline">Alle Fragen ansehen</Link></p>
      </Section>

      <CtaBand title="Bereit für Ihre persönliche Rechnung?" text="Kostenlos und unverbindlich. Wir rechnen mit Ihren Daten – mit und ohne Speicher." location="home_footer_band" />
      <JsonLd data={{ "@context": "https://schema.org", "@type": "WebSite", name: "EnergiWise", url: "https://energiwise.example" }} />
    </>
  );
}
