import { PageHero, Section, Cards, CtaBand, FaqList, JsonLd } from "./Blocks";
import { TrackedLink } from "./TrackedLink";
import { TrackPageView } from "./TrackPageView";

export type ProductProps = {
  slug: string;
  eyebrow: string;
  title: string;
  intro: string;
  art: React.ReactNode;
  benefits: { title: string; text: string; icon?: string }[];
  specs: [string, string][];
  honestNote: { title: string; text: string };
  faq: { q: string; a: string }[];
  schemaName: string;
};

export function ProductPage(p: ProductProps) {
  return (
    <>
      <TrackPageView event="view_item" params={{ item_id: p.slug, item_category: "product" }} />
      <PageHero eyebrow={p.eyebrow} title={p.title} intro={p.intro} art={p.art}>
        <TrackedLink href="/beratung" location={`${p.slug}_hero`}>Beratung buchen</TrackedLink>
        <TrackedLink href="/preise#rechner" location={`${p.slug}_hero_calc`} variant="secondary">Ersparnis berechnen</TrackedLink>
      </PageHero>
      <Section title="Ihre Vorteile">
        <Cards items={p.benefits} />
      </Section>
      <Section tone="white" title="Technik im Überblick" intro="Typische Spezifikationen unserer Partner-Komponenten. Die genaue Auslegung erfolgt individuell.">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[480px] border-collapse text-left">
            <caption className="sr-only">Technische Eckdaten</caption>
            <tbody>
              {p.specs.map(([k, v]) => (
                <tr key={k} className="border-b border-sky">
                  <th scope="row" className="w-1/3 py-3 pr-4 font-medium text-navy">{k}</th>
                  <td className="py-3 text-slate">{v}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
      <Section tone="sky">
        <div className="rounded-2xl border-l-4 border-amber bg-white p-6">
          <h2 className="text-xl font-bold text-navy">{p.honestNote.title}</h2>
          <p className="mt-2 text-slate">{p.honestNote.text}</p>
        </div>
      </Section>
      <Section title="Fragen zu diesem Produkt">
        <FaqList items={p.faq} />
      </Section>
      <CtaBand title="Passt das zu Ihrem Haus?" text="Wir prüfen Dach, Verbrauch und Ziele – und rechnen offen mit Ihnen." location={`${p.slug}_band`} />
      <JsonLd data={{ "@context": "https://schema.org", "@type": "Service", name: p.schemaName, provider: { "@type": "Organization", name: "EnergiWise GmbH (fiktiv)" }, areaServed: ["Berlin", "Brandenburg", "Hamburg", "München"] }} />
      <JsonLd data={{ "@context": "https://schema.org", "@type": "FAQPage", mainEntity: p.faq.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }} />
    </>
  );
}
