import type { Metadata } from "next";
import { PageHero, Section } from "@/components/Blocks";

export const metadata: Metadata = { title: "Impressum", description: "Impressum (Demo) der fiktiven EnergiWise GmbH – Portfolio-Projekt ohne echte Geschäftstätigkeit.", alternates: { canonical: "/impressum" } };

export default function Page() {
  return (
    <>
      <PageHero title="Impressum (Demo)" intro="Fiktive Angaben für ein Portfolio-Projekt." />
      <Section>
        <div className="article max-w-3xl">
          <p><strong>EnergiWise GmbH (fiktiv)</strong><br />Musterstraße 1, 10115 Berlin</p>
          <p>Dieses Unternehmen existiert nicht. Es gibt keine Geschäftsführung, kein Registergericht und keine Umsatzsteuer-ID. Alle Inhalte dienen der Demonstration von Marketing- und Analysefähigkeiten.</p>
        </div>
      </Section>
    </>
  );
}
