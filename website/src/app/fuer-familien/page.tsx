import type { Metadata } from "next";
import { LandingPage } from "@/components/LandingPage";
import { HouseSolar } from "@/components/Illustrations";

export const metadata: Metadata = {
  title: "Solaranlage für Familien – planbare Energiekosten",
  description: "Für Familien mit Eigenheim in Berlin & Brandenburg: Solaranlage mit Speicher, offen gerechnet. Jede Annahme sichtbar, Angebot mit Einzelposten.",
  alternates: { canonical: "/fuer-familien" },
};

export default function Page() {
  return (
    <LandingPage
      segment="family"
      interest="pv_battery"
      showCalculator
      eyebrow="Für Familien mit Eigenheim"
      title="Planen Sie Ihre Energiekosten wie den Rest Ihres Budgets."
      intro="Mit Zahlen, die Sie nachrechnen können: Ertrag, Eigenverbrauch und Amortisation – mit und ohne Speicher, mit konservativen Standardwerten."
      art={<HouseSolar />}
      pains={[
        { icon: "🧾", title: "„Stimmen die Ersparnisse wirklich?“", text: "Unser Rechner zeigt jede Annahme und ihre Quelle. Sie können jeden Wert ändern." },
        { icon: "🫥", title: "„Was sind die versteckten Kosten?“", text: "Gerüst, Zählerschrank, Anmeldung – alles einzeln im Angebot." },
        { icon: "⏳", title: "„Sollten wir lieber warten?“", text: "Wir zeigen ehrlich, was Warten kostet – und wann es sinnvoll sein kann." },
      ]}
      proofTitle="Worauf Sie sich verlassen können"
      proof={[
        "Öffentliche Preisspannen nach Verbraucherzentrale-Daten",
        "Vergleich mit und ohne Speicher in jedem Angebot",
        "Hinweise zur KfW-270-Finanzierung (Kredit, vor Projektbeginn beantragen)",
        "Kein Anruf ohne Ihre Terminwahl",
      ]}
      honest="Im Rechenbeispiel (8 kWp, 10 kWh, 4.500 kWh) liegt die einfache Amortisation bei rund 11 Jahren – ohne Speicher etwas kürzer. Der Speicher bringt vor allem Unabhängigkeit."
      faq={[
        { q: "Was kostet eine Anlage für eine Familie?", a: "Für 8 kWp mit 10 kWh Speicher ergeben die Verbraucherzentrale-Spannen grob 14.000–18.500 € (inkl. 0 % MwSt.)." },
        { q: "Wir planen ein E-Auto – sollten wir größer bauen?", a: "Oft ja. Ein E-Auto kann den Eigenverbrauch deutlich erhöhen. Wir rechnen beide Varianten." },
      ]}
    />
  );
}
