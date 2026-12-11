import type { MetadataRoute } from "next";
import { SITE } from "@/lib/site";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: "*", allow: "/", disallow: ["/api/", "/danke", "/tracking-demo"] },
    sitemap: `${SITE.url}/sitemap.xml`,
  };
}
