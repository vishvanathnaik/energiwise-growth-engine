# SEO Engine — Strategy, Architecture & Technical Checklist

## 1. Keyword research method (transparent)
No keyword tool with volume data was accessible in this environment. **We did not invent search volumes or keyword difficulty.** Instead:

1. **Seed generation** from persona questions (`research/personas.md`), customer-journey questions and the product taxonomy (PV, battery, EMS, retrofit, local).
2. **Modifier expansion**: cost (*kosten, preis, pro kwp*), evaluation (*lohnt sich, rechner, berechnen*), regulation (*einspeisevergütung, solarspitzengesetz, kfw 270*), local (*berlin, potsdam, münchen*).
3. **Intent & funnel classification** by query grammar (question → informational; *kosten/vergleich* → commercial; *+ city / beratung* → transactional).
4. **Analyst estimates** (`relative_demand_est`, `competition_est` = low/medium/high) based on topic breadth and the type of domains expected to rank (publishers like Verbraucherzentrale/ADAC, utilities, scaled installers). These are labelled **[EST]**.
5. **Priority score** = business fit (1–3) × intent value (2–3) × demand (1–3) ÷ competition (1–3), normalised 0–100 → P1/P2/P3. Formula in `build_keywords.py`.

Output: [`keyword-research.csv`](keyword-research.csv) — **60 keywords**, 7 clusters, each mapped to a landing page.

**Validation step before spending budget:** export the list into Google Keyword Planner (Germany, regions) and replace estimates; after launch, use Search Console impressions as ground truth.

## 2. Topical authority model (hub & spoke)

| Cluster | Pillar page (hub) | Spokes (planned) | Commercial target page |
|---|---|---|---|
| Wirtschaftlichkeit | `/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026` ✅ | KfW 270 guide · Einspeisevergütung 2027 explainer · 0 % MwSt · PV vs. Balkonkraftwerk | `/preise` |
| Stromspeicher | `/ratgeber/stromspeicher-lohnt-sich` ✅ | Speichergröße · Notstrom vs. Ersatzstrom · LFP safety · Ausgeförderte Anlagen | `/stromspeicher`, `/speicher-nachruesten` |
| Unabhängigkeit | `/ratgeber/energieunabhaengigkeit-eigenheim` ✅ | Überschussladen · PV + Wärmepumpe · Dynamische Tarife · Solarspitzengesetz | `/energiemanagement`, `/unabhaengigkeit` |
| Installation | `/ratgeber/photovoltaik-installation-ablauf` ✅ | Dach-Check · Zählerschrank · MaStR-Anleitung · Solarpflicht je Bundesland · Angebots-Checkliste | `/solaranlagen` |
| Energiesparen | `/ratgeber/stromkosten-senken-haushalt` ✅ | Verbrauch 4-Personen-Haushalt · Stand-by · Strompreis-Tracker | `/preise#rechner` |
| Lokal | — | City pages: Berlin-Außenbezirke, Potsdam, Falkensee, Hamburg, Landkreis München (only with genuinely local content: grid operator, solar obligation, local yield) | `/beratung` |

✅ = written in this project (`/seo/articles`, rendered live on the website).

## 3. Internal linking rules
1. Every spoke links **up** to its pillar (anchor = pillar primary keyword) and **across** to ≥1 sibling spoke.
2. Every pillar links **down** to all spokes and to **one** commercial page with a descriptive anchor (e.g. "Stromspeicher nachrüsten lassen", not "hier klicken").
3. Product pages link to the matching pillar ("Hintergrund: Lohnt sich ein Stromspeicher?").
4. Calculator (`/preise#rechner`) is linked from every economics-related article — it is the primary micro-conversion.
5. Max. 3 clicks from home to any article; breadcrumb on all articles (implemented).
6. Orphan check monthly (crawl with Screaming Frog or `scripts/qa_site.py` link report).

```
Home ─┬─ /preise (calculator) ◄──────── all economics content
      ├─ /solaranlagen ◄─► Installation pillar
      ├─ /stromspeicher ◄─► Speicher pillar ──► /speicher-nachruesten
      ├─ /energiemanagement ◄─► Unabhängigkeit pillar ──► /unabhaengigkeit
      ├─ /ratgeber (hub of hubs) ──► 5 pillars ──► spokes
      └─ /beratung ◄──────────────── every page (CTA band)
```

## 4. Technical SEO checklist

| # | Item | Status in this build |
|---|---|---|
| 1 | Unique `<title>` and meta description per page | ✅ Next.js Metadata API on every route |
| 2 | Canonical URLs | ✅ `alternates.canonical` per page |
| 3 | `sitemap.xml` (incl. articles, `lastmod`) | ✅ `src/app/sitemap.ts` |
| 4 | `robots.txt` (block `/api/`, `/danke`, `/tracking-demo`) | ✅ `src/app/robots.ts` |
| 5 | `noindex` on thank-you & demo pages | ✅ |
| 6 | Structured data: Organization, WebSite, Service, FAQPage, Article, OfferCatalog | ✅ JSON-LD |
| 7 | `lang="de"`, semantic HTML, one H1 per page | ✅ (checked in QA) |
| 8 | Static prerendering / fast TTFB | ✅ 28 of 29 routes prerendered |
| 9 | Mobile responsive | ✅ (screenshots at 390 px & 1440 px) |
| 10 | Accessible forms (labels, errors, focus) | ✅ |
| 11 | Image alt text / SVG `<title>` | ✅ |
| 12 | Breadcrumbs on articles | ✅ (schema BreadcrumbList = next step) |
| 13 | Open Graph image | ✅ `/og.png` |
| 14 | hreflang (DE only at launch) | n/a — add when EN version exists |
| 15 | Core Web Vitals monitoring | ☐ Production: Search Console + CrUX |
| 16 | 404 page with navigation | ✅ |
| 17 | Redirect map for future URL changes | ☐ Define at launch |
| 18 | Search Console & Bing Webmaster verification | ☐ Requires real domain |

## 5. Content calendar (SEO, first 12 weeks)

| Week | Article | Cluster | Type | Primary keyword | Status |
|---|---|---|---|---|---|
| 2 | Lohnt sich eine Solaranlage 2026? | Wirtschaftlichkeit | Pillar | lohnt sich photovoltaik 2026 | ✅ Written |
| 2 | Lohnt sich ein Stromspeicher? | Stromspeicher | Pillar | lohnt sich ein stromspeicher | ✅ Written |
| 4 | Stromkosten senken im Eigenheim | Energiesparen | Pillar | stromkosten senken haushalt | ✅ Written |
| 5 | Energieunabhängigkeit im Eigenheim | Unabhängigkeit | Pillar | autarkie eigenheim photovoltaik | ✅ Written |
| 6 | Photovoltaik-Installation: Ablauf & Checkliste | Installation | Pillar | photovoltaik installation ablauf | ✅ Written |
| 7 | Speicher nachrüsten: DC vs. AC | Stromspeicher | Spoke | stromspeicher nachrüsten | Brief |
| 8 | EEG-Vergütung ausgelaufen – was jetzt? | Stromspeicher | Spoke | eeg vergütung ausgelaufen was tun | Brief |
| 9 | KfW 270 Schritt für Schritt | Wirtschaftlichkeit | Spoke | kfw 270 photovoltaik | Brief |
| 10 | PV-Überschussladen fürs E-Auto | Unabhängigkeit | Spoke | pv überschussladen wallbox | Brief |
| 11 | Einspeisevergütung ab 2027 – was bekannt ist | Wirtschaftlichkeit | Spoke (update when law passes) | einspeisevergütung abschaffung 2027 | Brief |
| 12 | Photovoltaik in Potsdam & Umland | Lokal | Local | photovoltaik potsdam | Brief |
| 12 | Solarpflicht Hamburg erklärt | Installation | Spoke | solarpflicht hamburg | Brief (verify law) |

## 6. Editorial quality rules
- Each article: sources section with URLs + access date; "Stand" date; reviewed every 6 months or when regulation changes (EEG reform 2027 is a known trigger).
- E-E-A-T: methodology page, named (real) expert reviewer in production, transparent company info.
- No AI-generated text published without expert review and fact check against sources.

## 7. SEO KPIs
| KPI | Tool | Month-6 target [ASSUMPTION] |
|---|---|---|
| Indexed pages | Search Console | 100 % of sitemap |
| Non-brand impressions | Search Console | Growth trend MoM |
| P1 keywords in top 20 | Rank tracker | 15 of 29 |
| Organic → calculator completion rate | GA4 | ≥ 8 % of organic sessions on economics pages |
| Organic leads | GA4 + CRM | ≥ 20 % of all leads |
