import type { MetadataRoute } from "next";
import { SITE } from "@/lib/site";
import { getArticles } from "@/lib/articles";

const STATIC: [string, number, MetadataRoute.Sitemap[number]["changeFrequency"]][] = [
  ["", 1, "weekly"], ["/solaranlagen", 0.9, "monthly"], ["/stromspeicher", 0.9, "monthly"], ["/energiemanagement", 0.7, "monthly"],
  ["/preise", 0.9, "monthly"], ["/beratung", 0.8, "monthly"], ["/fuer-familien", 0.8, "monthly"], ["/unabhaengigkeit", 0.8, "monthly"],
  ["/speicher-nachruesten", 0.8, "monthly"], ["/ratgeber", 0.8, "weekly"], ["/faq", 0.6, "monthly"], ["/ueber-uns", 0.5, "yearly"],
  ["/methodik", 0.5, "monthly"], ["/datenschutz", 0.2, "yearly"], ["/impressum", 0.2, "yearly"],
];

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const articles = await getArticles();
  return [
    ...STATIC.map(([p, priority, changeFrequency]) => ({ url: `${SITE.url}${p}`, lastModified: SITE.lastUpdated, changeFrequency, priority })),
    ...articles.map((a) => ({ url: `${SITE.url}/ratgeber/${a.slug}`, lastModified: a.updated, changeFrequency: "monthly" as const, priority: 0.7 })),
  ];
}
