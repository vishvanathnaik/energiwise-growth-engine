import { promises as fs } from "fs";
import path from "path";
import { marked } from "marked";

/** Articles are authored once in /seo/articles/*.md (single source) and rendered here at build time. */
const ARTICLES_DIR = path.join(process.cwd(), "..", "seo", "articles");

export type Article = {
  slug: string;
  title: string;
  titleTag: string;
  metaDescription: string;
  h1: string;
  cluster: string;
  primaryKeyword: string;
  readingMinutes: number;
  updated: string;
  html: string;
  faq: { q: string; a: string }[];
};

function parseFrontMatter(raw: string): { meta: Record<string, string>; body: string } {
  const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) return { meta: {}, body: raw };
  const meta: Record<string, string> = {};
  for (const line of m[1].split("\n")) {
    const i = line.indexOf(":");
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim().replace(/^"|"$/g, "");
  }
  return { meta, body: m[2] };
}

function extractFaq(body: string): { q: string; a: string }[] {
  const sec = body.split(/\n## /).find((s) => s.startsWith("Häufige Fragen"));
  if (!sec) return [];
  const out: { q: string; a: string }[] = [];
  const parts = sec.split(/\n### /).slice(1);
  for (const p of parts) {
    const [q, ...rest] = p.split("\n");
    out.push({ q: q.trim(), a: rest.join(" ").replace(/\s+/g, " ").trim() });
  }
  return out;
}

export async function getArticles(): Promise<Article[]> {
  "use cache";
  const files = (await fs.readdir(ARTICLES_DIR)).filter((f) => f.endsWith(".md")).sort();
  return Promise.all(
    files.map(async (f) => {
      const raw = await fs.readFile(path.join(ARTICLES_DIR, f), "utf8");
      const { meta, body } = parseFrontMatter(raw);
      // Strip the H1 (rendered by the page) and the editor-only SEO brief block.
      const content = body.replace(/^# .*\n/m, "").replace(/<!-- SEO-BRIEF[\s\S]*?-->/g, "");
      const words = content.split(/\s+/).length;
      return {
        slug: meta.slug,
        title: meta.h1,
        titleTag: meta.title_tag,
        metaDescription: meta.meta_description,
        h1: meta.h1,
        cluster: meta.cluster,
        primaryKeyword: meta.primary_keyword,
        updated: meta.updated,
        readingMinutes: Math.max(1, Math.round(words / 200)),
        // GFM task lists render as disabled, unlabeled checkboxes (axe "label" violation) -> decorative box glyph instead
        html: (await marked.parse(content)).replace(/<input (?:checked="" )?disabled="" type="checkbox">\s*/g, '<span class="task-box" aria-hidden="true">☐</span>'),
        faq: extractFaq(content),
      };
    }),
  );
}

export async function getArticle(slug: string) {
  "use cache";
  return (await getArticles()).find((a) => a.slug === slug);
}
