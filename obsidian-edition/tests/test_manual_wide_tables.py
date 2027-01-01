"""The manual's wide tables on a phone: a line over a table tells that more columns are out of sight, and goes when
the last one shows (manualsearch.js's end, Codex's review, issue #2058). On a wide window no table has it. Run in
Chromium with Playwright, skipped where test_codex_1046's is."""

import json
import os
import pathlib
import subprocess
import unittest

from tests.test_codex_1046 import MANUAL, WHY

LOOK = """
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const page = await browser.newPage({ viewport: { width: 360, height: 740 } });
  const cues = () => page.evaluate(() => [...document.querySelectorAll('.more-columns')].map(c => !c.hidden));
  await page.goto(process.argv[1]);
  const phone = await cues();
  await page.evaluate(() => { document.querySelector('.tablewrap').scrollLeft = 9999; });
  await page.waitForFunction(() => document.querySelector('.more-columns').hidden);
  const scrolled = await cues();
  await page.setViewportSize({ width: 1400, height: 800 });
  await page.waitForFunction(() => [...document.querySelectorAll('.more-columns')].every(c => c.hidden));
  console.log(JSON.stringify({ phone, scrolled }));
  await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
"""


@unittest.skipIf(WHY, WHY)
class WideTableTests(unittest.TestCase):
    def test_the_line_over_a_wide_table(self):
        page = pathlib.Path(MANUAL, "features.html").as_uri()
        run = subprocess.run(["node", "-e", LOOK, page], capture_output=True, text=True, timeout=120, env=dict(os.environ))
        self.assertEqual(run.returncode, 0, run.stderr)
        seen = json.loads(run.stdout)
        self.assertTrue(seen["phone"] and all(seen["phone"]), seen)
        self.assertEqual(seen["scrolled"], [False] + seen["phone"][1:])


if __name__ == "__main__":
    unittest.main()
