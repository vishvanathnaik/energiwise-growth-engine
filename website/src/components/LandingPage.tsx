import { PageHero, Section, Cards, FaqList } from "./Blocks";
import { LeadForm } from "./LeadForm";
import { SavingsCalculator } from "./SavingsCalculator";
import { TrackPageView } from "./TrackPageView";
import { TrackedLink } from "./TrackedLink";
import type { LeadInput } from "@/lib/leads";

export type LandingProps = {
  segment: string;
  eyebrow: string;
  title: string;
  intro: string;
  art: React.ReactNode;
  pains: { title: string; text: string; icon?: string }[];
  proofTitle: string;
  proof: string[];
  honest: string;
  faq: { q: string; a: string }[];
  interest: LeadInput["interest"];
  showCalculator?: boolean;
};

export function LandingPage(p: LandingProps) {
  return (
    <>
      <TrackPageView event="landing_page_view" params={{ landing_segment: p.segment }} />
      <PageHero eyebrow={p.eyebrow} title={p.title} intro={p.intro} art={p.art}>
        <TrackedLink href="#anfrage" location={`lp_${p.segment}_hero`}>Kostenlos prüfen lassen</TrackedLink>
      </PageHero>
      <Section title="Wir verstehen Ihre Fragen">
        <Cards items={p.pains} />
      </Section>
      {p.showCalculator && (
        <Section tone="white">
          <SavingsCalculator compact />
        </Section>
      )}
      <Section tone="sky" title={p.proofTitle}>
        <ul className="grid gap-3 md:grid-cols-2">
          {p.proof.map((x) => (
            <li key={x} className="flex gap-3 rounded-xl bg-white p-4"><span aria-hidden="true" className="text-teal">✔</span><span>{x}</span></li>
          ))}
        </ul>
        <p className="mt-5 rounded-xl border-l-4 border-amber bg-white p-4 text-slate"><strong className="text-navy">Ehrlich gesagt: </strong>{p.honest}</p>
      </Section>
      <Section id="anfrage" title="Ihre unverbindliche Anfrage">
        <div className="grid gap-8 lg:grid-cols-[3fr_2fr]">
          <LeadForm source={`lp_${p.segment}`} defaultInterest={p.interest} />
          <div><FaqList items={p.faq} /></div>
        </div>
      </Section>
    </>
  );
}
