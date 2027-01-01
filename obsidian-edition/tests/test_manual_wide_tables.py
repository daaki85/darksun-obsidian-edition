"""The manual's wide tables on a phone: a line over a table tells that more columns are out of sight, and goes when
the last one shows (manualsearch.js's end, Codex's review, issue #2058). On a wide window no table has it. The code
runs in Node with a page of two tables made here, so that GitHub runs it too (it has no Playwright)."""

import json
import pathlib
import subprocess
import unittest

from dsloader import manual

CODE = pathlib.Path(manual.__file__).with_name("manualsearch.js")
START = "// A table wider than its page scrolls sideways."

PAGE = """
const heard = {};
function table(width) {
  const own = {}, wrap = { scrollLeft: 0, clientWidth: 320, scrollWidth: width, previousSibling: null,
    addEventListener: (name, f) => { own[name] = f; }, hear: name => own[name]() };
  wrap.parentNode = { insertBefore: (cue, before) => { before.previousSibling = cue; } };
  return wrap;
}
const tables = [table(900), table(320)];
globalThis.document = { querySelectorAll: () => tables, createElement: tag => ({ tag }) };
globalThis.window = { addEventListener: (name, f) => { heard[name] = f; } };
eval(process.argv[1]);
const shown = () => tables.map(t => !t.previousSibling.hidden), seen = { words: tables[0].previousSibling.textContent, phone: shown() };
tables[0].scrollLeft = 580; tables[0].hear("scroll");
seen.scrolled = shown();
tables[0].scrollLeft = 0; tables[0].clientWidth = 900; heard.resize();
seen.wide = shown();
console.log(JSON.stringify(seen));
"""


class WideTableTests(unittest.TestCase):
    def test_the_line_over_a_wide_table(self):
        code = CODE.read_text(encoding="utf-8")
        self.assertEqual(code.count(START), 1)
        run = subprocess.run(["node", "-e", PAGE, code[code.index(START):]], capture_output=True, encoding="utf-8", timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        seen = json.loads(run.stdout)
        self.assertEqual(seen["words"], "Swipe for more columns \u2192")
        self.assertEqual(seen["phone"], [True, False])
        self.assertEqual(seen["scrolled"], [False, False])
        self.assertEqual(seen["wide"], [False, False])


if __name__ == "__main__":
    unittest.main()
