// Render all HTML creative/template sources to PNG with the pre-installed Playwright Chromium.
// Usage: node scripts/render_creatives.cjs
const { chromium } = require("playwright");
const { readdirSync, copyFileSync } = require("fs");
const { join, resolve } = require("path");

const root = resolve(__dirname, "..");
const jobs = [
  ["paid-media/creatives/src", "paid-media/creatives"],
  ["content/templates/src", "content/templates"],
];
(async () => {
const browser = await chromium.launch();
let n = 0;
for (const [src, out] of jobs) {
  for (const f of readdirSync(join(root, src)).filter((x) => x.endsWith(".html"))) {
    // Filename suffix is either pixel size (_1200x627) or aspect ratio (_1x1, _4x5, _9x16 -> 1080 wide).
    const m = f.match(/_(\d+)x(\d+)\.html$/);
    let [w, h] = m ? [Number(m[1]), Number(m[2])] : [1080, 1080];
    if (w < 100) [w, h] = [1080, Math.round((1080 * h) / w)];
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await page.goto("file://" + join(root, src, f));
    const png = join(root, out, f.replace(".html", ".png"));
    await page.screenshot({ path: png });
    await page.close();
    n++;
    console.log("rendered", png.replace(root + "/", ""));
  }
}
await browser.close();
copyFileSync(join(root, "content/templates/og-image_1200x630.png"), join(root, "website/public/og.png"));
console.log(`done: ${n} PNGs; og.png copied to website/public`);
})();
