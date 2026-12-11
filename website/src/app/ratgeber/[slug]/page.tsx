import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { CtaBand, FaqList, JsonLd } from "@/components/Blocks";
import { TrackPageView } from "@/components/TrackPageView";
import { getArticle, getArticles } from "@/lib/articles";
import { SITE } from "@/lib/site";

export async function generateStaticParams() {
  return (await getArticles()).map((a) => ({ slug: a.slug }));
}

export async function generateMetadata({ params }: PageProps<"/ratgeber/[slug]">): Promise<Metadata> {
  const { slug } = await params;
  const a = await getArticle(slug);
  if (!a) return {};
  return {
    title: { absolute: a.titleTag },
    description: a.metaDescription,
    alternates: { canonical: `/ratgeber/${a.slug}` },
    openGraph: { type: "article", title: a.titleTag, description: a.metaDescription },
  };
}

export default async function Page({ params }: PageProps<"/ratgeber/[slug]">) {
  const { slug } = await params;
  const a = await getArticle(slug);
  if (!a) notFound();
  const others = (await getArticles()).filter((x) => x.slug !== a.slug).slice(0, 3);
  return (
    <>
      <TrackPageView event="article_view" params={{ article_slug: a.slug, content_cluster: a.cluster }} />
      <article className="bg-white">
        <div className="mx-auto max-w-3xl px-4 py-12">
          <nav aria-label="Brotkrumen" className="mb-4 text-sm text-slate">
            <Link href="/" className="underline">Start</Link> / <Link href="/ratgeber" className="underline">Ratgeber</Link> / <span aria-current="page">{a.cluster}</span>
          </nav>
          <h1 className="text-4xl font-bold leading-tight text-navy">{a.h1}</h1>
          <p className="mt-3 text-sm text-slate">{a.readingMinutes} Min. Lesezeit · Stand {a.updated} · Redaktion EnergiWise (fiktiv)</p>
          <div className="article mt-8" dangerouslySetInnerHTML={{ __html: a.html }} />
        </div>
      </article>
      {a.faq.length > 0 && (
        <section className="bg-paper"><div className="mx-auto max-w-3xl px-4 py-10"><h2 className="mb-4 text-2xl font-bold text-navy">Kurz beantwortet</h2><FaqList items={a.faq} /></div></section>
      )}
      <section className="bg-sky">
        <div className="mx-auto max-w-3xl px-4 py-10">
          <h2 className="text-xl font-bold text-navy">Weiterlesen</h2>
          <ul className="mt-3 space-y-2">{others.map((o) => <li key={o.slug}><Link className="text-teal underline" href={`/ratgeber/${o.slug}`}>{o.title}</Link></li>)}</ul>
        </div>
      </section>
      <CtaBand title="Ihre Zahlen statt Durchschnittswerte" text="Wir rechnen Ihr Dach – offen und unverbindlich." location={`article_${a.slug}`} />
      <JsonLd data={{ "@context": "https://schema.org", "@type": "Article", headline: a.h1, description: a.metaDescription, dateModified: a.updated, author: { "@type": "Organization", name: SITE.legalName }, mainEntityOfPage: `${SITE.url}/ratgeber/${a.slug}` }} />
      {a.faq.length > 0 && <JsonLd data={{ "@context": "https://schema.org", "@type": "FAQPage", mainEntity: a.faq.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }} />}
    </>
  );
}
