// Render presentation/interview-deck.html to a PDF and one PNG per slide.
//   node scripts/render_deck.cjs
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const src = path.resolve(__dirname, '../presentation/interview-deck.html');
  const outDir = path.resolve(__dirname, '../presentation/slides');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('requestfailed', (r) => errors.push('failed: ' + r.url()));
  await page.goto('file://' + src, { waitUntil: 'networkidle' });
  const broken = await page.evaluate(() => [...document.images].filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.src));
  if (broken.length) errors.push('broken images: ' + broken.join(', '));
  const slides = await page.$$('section.slide');
  for (let i = 0; i < slides.length; i++) await slides[i].screenshot({ path: path.join(outDir, `slide-${i + 1}.png`) });
  await page.pdf({ path: path.resolve(__dirname, '../presentation/interview-deck.pdf'), width: '1280px', height: '720px', printBackground: true });
  await browser.close();
  if (errors.length) { console.error(errors); process.exit(1); }
  console.log(`rendered ${slides.length} slides + PDF`);
})();
