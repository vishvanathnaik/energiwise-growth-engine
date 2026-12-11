// Render a local HTML file to PNG: node scripts/render_html_png.cjs <in.html> <out.png> [width] [colorScheme light|dark] [scale]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [inp, out, w = '1010', scheme = 'light', scale = '2'] = process.argv.slice(2);
  if (!inp || !out) { console.error('usage: render_html_png.cjs in.html out.png [width] [light|dark] [scale]'); process.exit(2); }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: 400 }, deviceScaleFactor: +scale, colorScheme: scheme });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('file://' + path.resolve(inp));
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
  if (errors.length) { console.error(errors); process.exit(1); }
  console.log('wrote', out);
})();
