import Link from "next/link";
import { Logo } from "./Logo";

const cols = [
  { title: "Produkte", links: [["/solaranlagen", "Solaranlagen"], ["/stromspeicher", "Stromspeicher"], ["/energiemanagement", "Energiemanagement"], ["/preise", "Preise & Ersparnis"]] },
  { title: "Für Sie", links: [["/fuer-familien", "Für Familien"], ["/unabhaengigkeit", "Energie-Unabhängigkeit"], ["/speicher-nachruesten", "Speicher nachrüsten"], ["/beratung", "Beratung buchen"]] },
  { title: "Wissen", links: [["/ratgeber", "Ratgeber"], ["/faq", "FAQ"], ["/methodik", "Methodik & Quellen"], ["/ueber-uns", "Über uns"]] },
  { title: "Rechtliches", links: [["/impressum", "Impressum"], ["/datenschutz", "Datenschutz"], ["/tracking-demo", "Tracking-Demo"]] },
];

export function Footer() {
  return (
    <footer className="on-dark mt-auto bg-navy text-sky">
      <div className="mx-auto grid max-w-6xl gap-8 px-4 py-12 md:grid-cols-5">
        <div className="md:col-span-1">
          <Logo dark />
          <p className="mt-3 text-sm text-sky/80">Klare Zahlen. Eigene Energie.</p>
        </div>
        {cols.map((c) => (
          <div key={c.title}>
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-amber">{c.title}</h2>
            <ul className="space-y-2 text-sm">
              {c.links.map(([href, label]) => (
                <li key={href}>
                  <Link href={href} className="hover:text-white hover:underline">{label}</Link>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      <div className="border-t border-white/10">
        <p className="mx-auto max-w-6xl px-4 py-4 text-xs text-sky/70">
          Portfolio-Projekt: EnergiWise GmbH ist ein <strong>fiktives Unternehmen</strong>. Keine echten Angebote, Kunden oder Leistungsdaten.
          Marktzahlen mit Quellen auf der Seite <Link href="/methodik" className="underline">Methodik</Link>.
        </p>
      </div>
    </footer>
  );
}
