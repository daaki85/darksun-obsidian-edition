"""Codex's #1046: in the manual's search, an edit and Enter within the input's 120 ms opened a result of the query
shown before the edit (the results not made again on Enter while the last ones were up). Now Enter makes them again
when they were made for another query, and keeps the result picked with the arrows when the query is the same. Run
in Chromium with Playwright's clock held (manual_search_enter.js); skipped where node or Playwright is missing. The
manual is the same for both games."""

import os
import shutil
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MANUAL = os.path.join(os.path.dirname(HERE), "manual")
SCRIPT = os.path.join(HERE, "manual_search_enter.js")


CHROMIUM = os.environ.get("CHROMIUM")  # (an installed Chromium to run in place of Playwright's own)
PROBE = ("const { chromium } = require('playwright');"
         "chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {})"
         ".then(b => b.close(), e => { console.error(String(e)); process.exit(2); })")


def missing() -> str:
    """Why the browser test can't run here ('' if it can): no node, no Playwright, or no browser of Playwright's own
    with CHROMIUM unset. Any other start-up failure is not a reason to skip: the test runs and fails with it, so a
    broken browser setup is seen (Codex's review)."""
    node = shutil.which("node")
    if not node:
        return "no node"
    if subprocess.run([node, "-e", "require('playwright')"], capture_output=True, timeout=60).returncode:
        return "no Playwright"
    if not CHROMIUM:
        probe = subprocess.run([node, "-e", PROBE], capture_output=True, text=True, timeout=120)
        if probe.returncode and "Executable doesn't exist" in probe.stderr:
            return "no Chromium of Playwright's own (set CHROMIUM to an installed one)"
    return ""


WHY = missing()


@unittest.skipIf(WHY, WHY)
class SearchEnterTests(unittest.TestCase):
    def test_enter_opens_the_query_typed(self):
        run = subprocess.run(["node", SCRIPT, MANUAL], capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)  # (a browser that won't start: its own words)
        out = run.stdout
        self.assertIn("gap 0 ms -> items.html?q=bracers of defense#bracers-of-defense", out)
        self.assertIn("gap 150 ms -> items.html?q=bracers of defense#bracers-of-defense", out)
        self.assertIn("arrow pick: second result opened", out)


if __name__ == "__main__":
    unittest.main()
