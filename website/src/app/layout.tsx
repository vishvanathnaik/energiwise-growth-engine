import type { Metadata, Viewport } from "next";
import "./globals.css";
import { Header } from "@/components/Header";
import { Footer } from "@/components/Footer";
import { FictionalNotice } from "@/components/FictionalNotice";
import { ConsentBanner } from "@/components/ConsentBanner";
import { JsonLd } from "@/components/Blocks";
import { SITE } from "@/lib/site";

export const metadata: Metadata = {
  metadataBase: new URL(SITE.url),
  title: { default: "EnergiWise – Solaranlage & Speicher mit transparenten Zahlen", template: "%s | EnergiWise" },
  description: SITE.description,
  applicationName: "EnergiWise",
  openGraph: { type: "website", locale: "de_DE", siteName: "EnergiWise", images: ["/og.png"] },
  twitter: { card: "summary_large_image" },
  alternates: { canonical: "/" },
  robots: process.env.VERCEL ? { index: false, follow: false } : { index: true, follow: true },
};

export const viewport: Viewport = { themeColor: "#0B2A3C", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="de" className="h-full antialiased">
      <body className="flex min-h-full flex-col">
        <a href="#main" className="skip-link">Zum Inhalt springen</a>
        <FictionalNotice />
        <Header />
        <main id="main" className="flex-1">{children}</main>
        <Footer />
        <ConsentBanner />
        <JsonLd
          data={{
            "@context": "https://schema.org",
            "@type": "Organization",
            name: SITE.legalName,
            url: SITE.url,
            logo: `${SITE.url}/logo.svg`,
            areaServed: SITE.regions,
            description: SITE.description,
          }}
        />
      </body>
    </html>
  );
}
