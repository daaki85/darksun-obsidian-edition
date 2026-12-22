// pagerec.js URL OUTDIR SECONDS: screenshots of a page scrolling down, 30 a second, at 1920x1080
const { chromium } = require('playwright');
(async () => {
  const [url, out, secs] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  await p.goto(url); await p.evaluate(() => document.fonts.ready);
  const start = await p.evaluate(() => { const h = document.querySelector('h2'); return h ? h.getBoundingClientRect().top + scrollY - 40 : 0; });
  const n = Math.round(secs * 30);
  for (let i = 0; i < n; i++) {
    await p.evaluate(y => window.scrollTo(0, y), start + i * 5);
    await p.screenshot({ path: `${out}/f${String(i).padStart(4, '0')}.png` });
  }
  await b.close();
})();
