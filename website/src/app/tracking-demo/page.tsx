import type { Metadata } from "next";
import { PageHero, Section } from "@/components/Blocks";
import { EventLog } from "./EventLog";

export const metadata: Metadata = { title: "Tracking-Demo (GA4-Events)", robots: { index: false, follow: false }, alternates: { canonical: "/tracking-demo" } };

export default function Page() {
  return (
    <>
      <PageHero eyebrow="Portfolio-Demo" title="Event-Tracking live ansehen" intro="Jede Interaktion (CTA-Klick, Rechner, Formularschritte, Lead, Terminwahl) erzeugt ein GA4-kompatibles Event. Mit Einwilligung wird es in window.dataLayer geschrieben – hier sehen Sie das lokale Protokoll. Es wird nichts an Google gesendet." />
      <Section><EventLog /></Section>
    </>
  );
}
