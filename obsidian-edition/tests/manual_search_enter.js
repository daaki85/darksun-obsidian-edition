// Codex's #1046 in Chromium with its clock held (run by tests/test_codex_1046.py): argument 1 is the built manual folder.
const { chromium } = require('playwright');
const path = process.argv[2];
(async () => {
  // (CHROMIUM: an installed Chromium to use in place of Playwright's own, test_codex_1046.py)
  const b = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const out = [];
  for (const gap of [0, 150]) {
    const p = await b.newPage();
    await p.clock.install();
    await p.goto('file://' + path + '/index.html');
    const box = p.locator('form.search input');
    await box.fill('gythka');
    await p.clock.runFor(200);
    await box.selectText();
    await box.fill('bracers of defense');
    if (gap) await p.clock.runFor(gap);
    const nav = p.waitForURL(u => u.toString() !== 'file://' + path + '/index.html', { timeout: 5000 });
    await box.press('Enter');
    await nav;
    out.push(`gap ${gap} ms -> ${decodeURIComponent(p.url().replace('file://' + path + '/', ''))}`);
    await p.close();
  }
  // arrows kept: same query, pick the second result, Enter opens it
  const p = await b.newPage();
  await p.clock.install();
  await p.goto('file://' + path + '/index.html');
  const box = p.locator('form.search input');
  await box.fill('gythka'); await p.clock.runFor(200);
  const second = await p.locator('#search-hit-1').getAttribute('href');
  await box.press('ArrowDown'); await box.press('ArrowDown');
  const nav = p.waitForURL(u => !u.toString().endsWith('index.html'), { timeout: 5000 });
  await box.press('Enter'); await nav;
  out.push(`arrow pick: second result ${p.url().endsWith(second.replace(/^.*\//,'')) ? 'opened' : 'NOT opened: ' + p.url()}`);
  console.log(out.join('\n'));
  await b.close();
})();
