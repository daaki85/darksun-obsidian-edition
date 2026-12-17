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


def playwright_here() -> bool:
    node = shutil.which("node")
    if not node:
        return False
    try:
        # (a browser that starts, not only the module: Playwright without its bundled Chromium failed the test
        # rather than skipping it, Codex's review)
        return subprocess.run([node, "-e", "require('playwright').chromium.launch().then(b => b.close())"
                               ".catch(() => process.exit(1))"], capture_output=True, timeout=90).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


@unittest.skipUnless(playwright_here(), "needs node and Playwright with a Chromium that starts")
class SearchEnterTests(unittest.TestCase):
    def test_enter_opens_the_query_typed(self):
        out = subprocess.run(["node", SCRIPT, MANUAL], capture_output=True, text=True, timeout=120, check=True).stdout
        self.assertIn("gap 0 ms -> items.html?q=bracers of defense#bracers-of-defense", out)
        self.assertIn("gap 150 ms -> items.html?q=bracers of defense#bracers-of-defense", out)
        self.assertIn("arrow pick: second result opened", out)


if __name__ == "__main__":
    unittest.main()
