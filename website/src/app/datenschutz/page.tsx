import type { Metadata } from "next";
import { PageHero, Section } from "@/components/Blocks";

export const metadata: Metadata = { title: "Datenschutz", description: "Datenschutzhinweise (Demo) der fiktiven EnergiWise GmbH.", alternates: { canonical: "/datenschutz" } };

export default function Page() {
  return (
    <>
      <PageHero title="Datenschutzhinweise (Demo)" intro="Musterstruktur für ein Portfolio-Projekt – kein Rechtsrat. Eine echte Datenschutzerklärung muss juristisch geprüft werden." />
      <Section>
        <div className="article max-w-3xl">
          <h2>1. Verantwortlicher</h2><p>EnergiWise GmbH (fiktiv), Musterstraße 1, 10115 Berlin.</p>
          <h2>2. Welche Daten wir erheben (Datenminimierung)</h2>
          <ul><li>Anfrage: Vorname, E-Mail, optional Telefon, PLZ, Angaben zu Immobilie, Verbrauch und Zeitrahmen.</li><li>Nicht erhoben: Nachname (bis zum Angebot), Adresse, Geburtsdatum, IP-Adresse im Lead-Datensatz.</li></ul>
          <h2>3. Zwecke & Rechtsgrundlagen</h2>
          <ul><li>Bearbeitung Ihrer Anfrage: Art. 6 Abs. 1 lit. b DSGVO (vorvertragliche Maßnahmen).</li><li>Ratgeber-Newsletter: Art. 6 Abs. 1 lit. a DSGVO (Einwilligung, Double-Opt-in, jederzeit widerrufbar).</li><li>Nutzungsstatistik: nur nach Einwilligung (§ 25 TDDDG, Art. 6 Abs. 1 lit. a DSGVO).</li></ul>
          <h2>4. Speicherdauer</h2><p>Anfragen ohne Vertrag: Löschung nach 24 Monaten. Inaktive Newsletter-Kontakte: Löschung nach 18 Monaten ohne Interaktion nach vorheriger Erinnerung.</p>
          <h2>5. Ihre Rechte</h2><p>Auskunft, Berichtigung, Löschung, Einschränkung, Datenübertragbarkeit, Widerspruch und Beschwerde bei einer Aufsichtsbehörde.</p>
          <h2>6. Demo-Hinweis</h2><p>In der Online-Demo werden Formulardaten nicht gespeichert; bei lokaler Ausführung nur in einer Datei auf dem eigenen Rechner; Tracking-Ereignisse verbleiben im Browser (localStorage).</p>
        </div>
      </Section>
    </>
  );
}
