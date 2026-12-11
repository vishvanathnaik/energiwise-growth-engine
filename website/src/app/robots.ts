import type { MetadataRoute } from "next";
import { SITE } from "@/lib/site";

export default function robots(): MetadataRoute.Robots {
  if (process.env.VERCEL) {
    // Public demo of a fictional company: keep it out of search engines.
    return { rules: { userAgent: "*", disallow: "/" } };
  }
  return {
    rules: { userAgent: "*", allow: "/", disallow: ["/api/", "/danke", "/tracking-demo"] },
    sitemap: `${SITE.url}/sitemap.xml`,
  };
}
