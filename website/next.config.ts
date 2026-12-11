import path from "node:path";
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  // Articles live in ../seo/articles (outside this app). Bundle them with server functions
  // so revalidation also works on hosts such as Vercel.
  outputFileTracingRoot: path.join(__dirname, ".."),
  outputFileTracingIncludes: { "/*": ["../seo/articles/*.md"], "/ratgeber/*": ["../seo/articles/*.md"] },
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
