import type { Metadata } from "next";
import { PageHero, Section, FaqList, CtaBand, JsonLd } from "@/components/Blocks";
import { FAQ } from "@/content/faq";

export const metadata: Metadata = {
  title: "FAQ – Solaranlage, Speicher & Förderung",
  description: "Antworten zu Kosten, Speicher, Einspeisevergütung, Förderung und Ablauf – mit Quellen.",
  alternates: { canonical: "/faq" },
};

export default function Page() {
  return (
    <>
      <PageHero eyebrow="FAQ" title="Häufige Fragen" intro="Kurz, ehrlich und mit Quellen. Fehlt Ihre Frage? Fragen Sie uns in der Beratung." />
      <Section><FaqList items={FAQ} /></Section>
      <CtaBand title="Noch Fragen?" text="Wir beantworten sie gern persönlich – ohne Verkaufsdruck." location="faq_band" />
      <JsonLd data={{ "@context": "https://schema.org", "@type": "FAQPage", mainEntity: FAQ.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }} />
    </>
  );
}
