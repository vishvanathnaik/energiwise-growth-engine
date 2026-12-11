import type { Metadata } from "next";
import Link from "next/link";
import { PageHero, Section } from "@/components/Blocks";
import { getArticles } from "@/lib/articles";

export const metadata: Metadata = {
  title: "Ratgeber: Solar, Speicher & Energiekosten",
  description: "Fundierte Ratgeber zu Wirtschaftlichkeit, Stromspeicher, Unabhängigkeit, Installation und Energiesparen – mit Quellen.",
  alternates: { canonical: "/ratgeber" },
};

export default async function Page() {
  const articles = await getArticles();
  return (
    <>
      <PageHero eyebrow="Ratgeber" title="Wissen, das Entscheidungen leichter macht" intro="Unabhängig von unseren Produkten erklärt – mit Quellen und Rechenwegen." />
      <Section>
        <ul className="grid gap-5 md:grid-cols-2">
          {articles.map((a) => (
            <li key={a.slug}>
              <Link href={`/ratgeber/${a.slug}`} className="block h-full rounded-2xl border-2 border-sky bg-white p-6 hover:border-teal">
                <p className="text-xs font-semibold uppercase tracking-wide text-teal">{a.cluster}</p>
                <h2 className="mt-1 text-xl font-bold text-navy">{a.title}</h2>
                <p className="mt-2 text-slate">{a.metaDescription}</p>
                <p className="mt-3 text-sm text-slate">{a.readingMinutes} Min. Lesezeit · aktualisiert {a.updated}</p>
              </Link>
            </li>
          ))}
        </ul>
      </Section>
    </>
  );
}
