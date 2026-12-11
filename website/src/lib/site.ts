export const SITE = {
  name: "EnergiWise",
  legalName: "EnergiWise GmbH (fiktiv)",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "https://energiwise.example",
  description:
    "Solaranlagen, Stromspeicher und Energiemanagement für Eigenheime in Berlin, Brandenburg, Hamburg und München – mit transparenten Zahlen.",
  regions: ["Berlin", "Brandenburg", "Hamburg", "München"],
  lastUpdated: "2026-12-10",
};

export const NAV = [
  { href: "/solaranlagen", label: "Solaranlagen" },
  { href: "/stromspeicher", label: "Stromspeicher" },
  { href: "/preise", label: "Preise & Ersparnis" },
  { href: "/ratgeber", label: "Ratgeber" },
  { href: "/faq", label: "FAQ" },
  { href: "/ueber-uns", label: "Über uns" },
];
