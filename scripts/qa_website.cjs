// End-to-end QA of the running website.
//   BASE=http://localhost:3100 AXE=/path/to/axe.min.js node scripts/qa_website.cjs
// Writes reports/qa/website-qa-results.json and screenshots to assets/screenshots/website/.
// Exit code 1 if any hard check fails. AXE is optional (accessibility audit is skipped without it).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.BASE || 'http://localhost:3100';
const AXE = process.env.AXE;
const ROOT = path.resolve(__dirname, '..');
const SHOTS = path.join(ROOT, 'assets/screenshots/website');
const OUT = path.join(ROOT, 'reports/qa');
fs.mkdirSync(SHOTS, { recursive: true });
fs.mkdirSync(OUT, { recursive: true });

const results = { base: BASE, ranAt: new Date().toISOString(), checks: [], pages: [], axe: {}, brokenLinks: [] };
const check = (name, ok, detail = '') => { results.checks.push({ name, ok: !!ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + detail : ''}`); };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();

  // ---- route list from sitemap + non-indexed pages
  const sm = await (await page.request.get(`${BASE}/sitemap.xml`)).text();
  const routes = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => new URL(m[1]).pathname);
  check('sitemap lists ≥ 20 URLs', routes.length >= 20, `${routes.length} URLs`);
  const robots = await (await page.request.get(`${BASE}/robots.txt`)).text();
  check('robots.txt disallows /api/ and /danke', /Disallow: \/api\//.test(robots) && /Disallow: \/danke/.test(robots));
  const all = [...new Set([...routes, '/danke', '/tracking-demo', '/impressum', '/datenschutz'])];

  // ---- page sweep (desktop)
  const internal = new Set();
  for (const r of all) {
    const errors = [];
    page.removeAllListeners('console'); page.removeAllListeners('pageerror');
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(e.message));
    const resp = await page.goto(BASE + r, { waitUntil: 'networkidle' });
    const info = await page.evaluate(() => ({
      title: document.title,
      lang: document.documentElement.lang,
      h1: document.querySelectorAll('h1').length,
      desc: document.querySelector('meta[name="description"]')?.content || '',
      canonical: document.querySelector('link[rel="canonical"]')?.href || '',
      imgsNoAlt: [...document.querySelectorAll('img')].filter((i) => !i.hasAttribute('alt')).length,
      links: [...document.querySelectorAll('a[href]')].map((a) => a.getAttribute('href')),
      jsonld: document.querySelectorAll('script[type="application/ld+json"]').length,
    }));
    info.links.filter((h) => h.startsWith('/')).forEach((h) => internal.add(h.split('#')[0] || '/'));
    let axeV = null;
    if (AXE) {
      await page.addScriptTag({ path: AXE });
      axeV = await page.evaluate(async () => {
        const r = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } });
        return r.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help, sample: v.nodes[0]?.target?.join(' ') }));
      });
      results.axe[r] = axeV;
    }
    const p = { route: r, status: resp.status(), consoleErrors: errors, ...info, links: undefined, axeViolations: axeV ? axeV.length : null };
    results.pages.push(p);
  }
  const bad = results.pages.filter((p) => p.status !== 200);
  check('all routes return 200', !bad.length, bad.map((p) => `${p.route}:${p.status}`).join(', '));
  check('no console/page errors', results.pages.every((p) => !p.consoleErrors.length), results.pages.filter((p) => p.consoleErrors.length).map((p) => p.route + ': ' + p.consoleErrors[0]).join(' | '));
  check('exactly one h1 per page', results.pages.every((p) => p.h1 === 1), results.pages.filter((p) => p.h1 !== 1).map((p) => `${p.route}:${p.h1}`).join(', '));
  check('title + meta description on every page', results.pages.every((p) => p.title && p.desc.length >= 50));
  check('unique titles', new Set(results.pages.map((p) => p.title)).size === results.pages.length);
  check('html lang="de"', results.pages.every((p) => p.lang === 'de'));
  check('all images have alt', results.pages.every((p) => p.imgsNoAlt === 0));
  check('canonical on indexable pages', results.pages.filter((p) => routes.includes(p.route)).every((p) => p.canonical));
  if (AXE) {
    const serious = Object.entries(results.axe).flatMap(([r, v]) => v.filter((x) => ['serious', 'critical'].includes(x.impact)).map((x) => `${r}:${x.id}(${x.nodes})`));
    check('axe: no serious/critical WCAG 2.1 A/AA violations', !serious.length, serious.join(', '));
  }
  const nf = await page.request.get(`${BASE}/gibt-es-nicht`);
  check('unknown route returns 404', nf.status() === 404);

  // ---- internal link check
  for (const h of internal) {
    const s = (await page.request.get(BASE + h)).status();
    if (s >= 400) results.brokenLinks.push(`${h} → ${s}`);
  }
  check('no broken internal links', !results.brokenLinks.length, `${internal.size} unique links checked ${results.brokenLinks.join(', ')}`);

  // ---- mobile: overflow + menu
  const m = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
  const mp = await m.newPage();
  const overflow = [];
  for (const r of all) {
    await mp.goto(BASE + r, { waitUntil: 'networkidle' });
    const w = await mp.evaluate(() => document.documentElement.scrollWidth);
    if (w > 391) overflow.push(`${r}:${w}px`);
  }
  check('no horizontal overflow at 390 px', !overflow.length, overflow.join(', '));
  await mp.goto(BASE + '/', { waitUntil: 'networkidle' });
  await mp.getByRole('button', { name: 'Menü öffnen' }).click();
  const navVisible = await mp.locator('#mobile-nav').isVisible();
  await mp.locator('#mobile-nav a[href="/preise"]').click();
  await mp.waitForURL('**/preise');
  check('mobile menu opens and navigates', navVisible && mp.url().endsWith('/preise'));

  // ---- consent gating
  async function dl(acceptOrReject) {
    const c = await browser.newContext(); const p2 = await c.newPage();
    await p2.goto(BASE + '/', { waitUntil: 'networkidle' });
    const before = await p2.evaluate(() => (window.dataLayer || []).filter((e) => e.event && e.event !== 'consent_update').length);
    if (acceptOrReject) await p2.getByRole('button', { name: acceptOrReject }).click();
    await p2.locator('a[href="/preise#rechner"]').first().click();
    await p2.waitForURL('**/preise**');
    const evs = await p2.evaluate(() => (window.dataLayer || []).map((e) => e.event).filter(Boolean));
    await c.close();
    return { before, evs };
  }
  const rej = await dl('Ablehnen');
  const acc = await dl('Akzeptieren');
  check('no analytics events before consent', rej.before === 0 && acc.before === 0);
  check('rejecting consent → no events pushed', !rej.evs.some((e) => e !== 'consent_update'), rej.evs.join(','));
  check('accepting consent → cta_click pushed', acc.evs.includes('cta_click'), acc.evs.join(','));

  // ---- calculator
  await page.goto(BASE + '/preise', { waitUntil: 'load' });
  await page.locator('#batteryKwh').waitFor();
  const calc = page.locator('section[aria-labelledby="calc-title"]');
  const t0 = await calc.innerText();
  await page.locator('#batteryKwh').focus(); await page.keyboard.press('Home');
  const t1 = await calc.innerText();
  check('calculator recalculates on input', t0 !== t1 && /1\.142|1 142|1142/.test(t1), 'battery → 0 kWh shows PV-only benefit €1,142');

  // ---- lead form
  await page.goto(BASE + '/beratung', { waitUntil: 'load' });
  await page.locator('input[name="interest"]').first().waitFor();
  await page.getByRole('button', { name: 'Weiter' }).click();
  const errs1 = await page.locator('form [role="alert"]').count();
  check('form: empty step 1 shows field errors', errs1 >= 2, `${errs1} errors`);
  await page.locator('input[name="interest"][value="pv_battery"]').check();
  await page.locator('input[name="ownership"][value="yes"]').check();
  await page.locator('input[name="propertyType"][value="detached"]').check();
  await page.fill('#postcode', '10115');
  await page.getByRole('button', { name: 'Weiter' }).click();
  await page.locator('input[name="consumptionBand"][value="4000_6000"]').check();
  await page.locator('input[name="hasPv"][value="no"]').check();
  await page.locator('input[name="timeline"][value="0_3"]').check();
  await page.getByRole('button', { name: 'Weiter' }).click();
  await page.fill('#firstName', 'QA');
  await page.fill('#email', 'kein-email');
  await page.locator('input[name="contactPreference"][value="email"]').check();
  await page.getByRole('button', { name: 'Kostenlose Beratung anfragen' }).click();
  const errs3 = await page.locator('form [role="alert"]').count();
  check('form: invalid email + missing privacy consent blocked', errs3 >= 2, `${errs3} errors`);
  await page.fill('#email', 'qa@example.invalid');
  await page.locator('label:has-text("Datenschutz") input[type="checkbox"]').first().check();
  await page.getByRole('button', { name: 'Kostenlose Beratung anfragen' }).click();
  await page.waitForURL('**/danke', { timeout: 10000 });
  await page.getByText('Portfolio-Demo: So wurde diese Anfrage im CRM bewertet').click();
  await page.getByText('Lead-ID').waitFor({ timeout: 10000 });
  const thanks = await page.locator('main').innerText();
  check('form: valid submission → /danke with score', /Punkte|Score|Lead-Score/i.test(thanks));
  const stored = fs.readFileSync(path.join(ROOT, 'website/data/leads.jsonl'), 'utf8').trim().split('\n').map(JSON.parse).pop();
  check('lead stored with data minimisation', stored && stored.email === 'qa@example.invalid' && !('income' in stored));
  await page.screenshot({ path: path.join(SHOTS, 'danke_1440.png') });

  // ---- API negative tests
  const r1 = await page.request.post(`${BASE}/api/leads`, { data: 'not json', headers: { 'content-type': 'application/json' } });
  check('API: malformed body → 400', r1.status() === 400, `${r1.status()}`);
  for (const raw of ['null', '[1,2]', '42']) {
    const rr = await page.request.fetch(`${BASE}/api/leads`, { method: 'POST', headers: { 'content-type': 'application/json' }, data: Buffer.from(raw) });
    check(`API: non-object JSON (${raw}) → 400`, rr.status() === 400, `${rr.status()}`);
  }
  const r2 = await page.request.post(`${BASE}/api/leads`, { data: { email: 'x' } });
  check('API: invalid lead → 422', r2.status() === 422, `${r2.status()}`);
  const r3 = await page.request.post(`${BASE}/api/leads`, { data: { firstName: 'Api', email: 'api@example.invalid', postcode: '22549', interest: 'battery_retrofit', ownership: 'yes', propertyType: 'semi_terraced', consumptionBand: '2500_4000', hasPv: 'yes', timeline: '3_6', contactPreference: 'email', privacyConsent: true, marketingConsent: false, income: 'high', birthday: '1970-01-01' } });
  const last = fs.readFileSync(path.join(ROOT, 'website/data/leads.jsonl'), 'utf8').trim().split('\n').map(JSON.parse).pop();
  check('API: unknown fields dropped before storage', r3.status() === 200 && !('income' in last) && !('birthday' in last), `${r3.status()}`);

  // ---- screenshots for the portfolio (viewport only, DSF 2)
  const shotPages = ['/', '/preise', '/beratung', '/fuer-familien', '/stromspeicher', '/ratgeber/stromspeicher-lohnt-sich', '/tracking-demo'];
  for (const [w, h, tag] of [[1440, 900, 'desktop'], [390, 844, 'mobile']]) {
    const c = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await c.addInitScript(() => localStorage.setItem('ew_consent', 'denied'));
    const p3 = await c.newPage();
    for (const r of shotPages) {
      await p3.goto(BASE + r, { waitUntil: 'networkidle' });
      const name = (r === '/' ? 'home' : r.slice(1).replace(/\//g, '_')) + `_${tag}.png`;
      await p3.screenshot({ path: path.join(SHOTS, name) });
    }
    await c.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'website-qa-results.json'), JSON.stringify(results, null, 2));
  const failed = results.checks.filter((c) => !c.ok);
  console.log(`\n${results.checks.length - failed.length}/${results.checks.length} checks passed`);
  process.exit(failed.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
