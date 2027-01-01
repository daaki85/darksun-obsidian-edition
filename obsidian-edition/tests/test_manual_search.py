"""The manual's search (dsloader/manualsearch.py, manualsearch.js): its index holds every page and
section, each entry's anchor lands, and every page's bar has the box and loads the script. What it finds
is checked in Chromium, on the pages as they would be made now."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import manual, manualsearch  # noqa: E402
from test_codex_1046 import WHY  # noqa: E402  (why no browser test can run here, or "")

# The first results' [page#anchor, headings] and the line above them, for each query given, from the search in the
# folder of pages given.
SEARCH = """
const { chromium } = require('playwright');
(async () => {
  const [dir, queries] = [process.argv[1], JSON.parse(process.argv[2])], out = {};
  const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const page = await browser.newPage();
  await page.goto(require('url').pathToFileURL(dir + '/index.html').href);
  await page.clock.install();
  for (const q of queries) {
    await page.fill('form.search input', q);
    await page.clock.runFor(150);
    out[q] = await page.evaluate(() => ({ count: document.querySelector('.search-count').textContent,
      hits: [...document.querySelectorAll('.search-results li a')].map(a =>
        [a.getAttribute('href').replace(/[?]q=[^#]*/, ''), a.querySelector('b').textContent]) }));
  }
  await page.goto(require('url').pathToFileURL(dir + '/saves.html').href + '?q=how+do+I+uninstall#uninstalling');
  out.marked = await page.evaluate(() => [...document.querySelectorAll('mark.found')].map(m => m.textContent));
  console.log(JSON.stringify(out));
  await browser.close();
})();
"""


def ids(page_html):
    return set(re.findall(r'\bid="([^"]+)"', page_html))


@unittest.skipUnless(os.path.exists(os.path.join(manual.ROOT, "PATCH-NOTES.md")), "the patch notes (the repository's root)")
class ManualSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.made = manual.outputs()
        cls.pages = {os.path.basename(p): t for p, t in cls.made.items() if p.endswith(".html") and not os.path.basename(p).startswith("help-")}
        text = cls.made[os.path.join(manual.MANUAL, manualsearch.FILE)]
        data = re.search(r"^window\.MANUAL_SEARCH = (.*?\]);$", text, re.M | re.S).group(1)
        cls.names, cls.entries, cls.synonyms = json.loads(data)

    def test_every_page_has_the_box_and_the_script(self):
        for page, page_html in self.pages.items():
            with self.subTest(page=page):
                bar = page_html[page_html.index('<nav class="manual"'):page_html.index("</nav>")]
                self.assertIn('<form class="search" role="search" hidden>', bar)  # (shown by the script: no box without it)
                self.assertIn(f'<script src="{manualsearch.FILE}" defer></script>', page_html)

    def test_every_page_and_section_is_in_the_index(self):
        self.assertEqual([n[0] for n in self.names], [p for p, _, _, _ in manual.PAGES])
        for number, (page, _, _) in enumerate(self.names):
            anchors = {e[1] for e in self.entries if e[0] == number}
            heads = set(re.findall(r'<h[2-6] id="([^"]+)"', self.pages[page]))
            heads |= set(re.findall(r'<section id="([^"]+)">\s*<h2>', self.pages[page]))
            with self.subTest(page=page):
                self.assertTrue(heads)
                self.assertEqual(heads - anchors, set(), "sections the search can't find")

    def test_anchors_land(self):
        for number, anchor, trail, _ in self.entries:
            page = self.names[number][0]
            with self.subTest(page=page, trail=trail):
                if anchor:
                    self.assertIn(anchor, ids(self.pages[page]))
                else:
                    self.assertEqual(trail, [])  # (only a page's top, before its first heading, has none)

    def test_text_is_plain(self):
        """The index holds the pages' words, not their tags, scripts or Markdown."""
        for _, _, trail, text in self.entries:
            for words in trail + [text]:
                self.assertNotRegex(words, r"<(?:a|code|strong|em|td|li|p)\b|\*\*|\]\(")

    def test_finds_words_from_deep_in_a_page(self):
        """A word under a subsection is filed under that subsection, with the headings above it."""
        hits = [e for e in self.entries if self.names[e[0]][0] == "items.html" and e[1] == "bracers-of-defense"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][2][-1], "Bracers of Defense")
        self.assertGreater(len(hits[0][2]), 1)
        self.assertIn("preserver", hits[0][3])

    def test_synonyms_point_at_words_in_the_manual(self):
        text = " ".join(" ".join(trail + [words]) for _, _, trail, words in self.entries).lower()
        self.assertEqual(list(self.synonyms), list(manualsearch.SYNONYMS))
        for word, theirs in self.synonyms.items():
            self.assertRegex(word, r"^[a-z]+$")  # (one word, as the search looks it up)
            for one in theirs:
                with self.subTest(word=word, theirs=one):
                    self.assertRegex(text, rf"(?<![a-z0-9]){re.escape(one.lower())}(?![a-z0-9])")

    def test_each_glossary_row_is_an_entry(self):
        rows = re.search(r'<h2 id="glossary">.*?</table>', self.pages["player-guide.html"], re.S).group(0).count("<tr><td>")
        found = {e[2][-1]: e[3] for e in self.entries if e[1] == "glossary" and len(e[2]) > 1}
        self.assertGreater(rows, 10)
        self.assertEqual(len(found), rows)
        self.assertIn("d20", found["THAC0"])

    def test_each_feature_is_an_entry(self):
        """A feature's row in the tables is found by its name, and a result goes to the row."""
        rows = re.findall(r'<tr><td><a id="([^"]+)"', self.pages["features.html"])
        found = {e[1]: e for e in self.entries if self.names[e[0]][0] == "features.html" and len(e[2]) > 1}
        self.assertGreater(len(rows), 120)
        self.assertEqual(list(found), rows)
        self.assertEqual(found["cahulaks"][2], ["Fights and weapons", "Cahulaks"])
        self.assertIn("extra attack", found["cahulaks"][3])

    def test_named_rows_of_a_small_page(self):
        found = manualsearch.sections('<main><h2 id="u">Next</h2><p><a id="old"></a>In</p><table><tr><th>Name</th></tr>'
                                      '<tr><td><a id="x"></a><a id="y"></a><b>X</b> one</td><td><a id="z"></a>text</td></tr>'
                                      '<tr><td>plain</td></tr></table></main>')
        self.assertEqual(found, [("", [], ""), ("u", ["Next"], "In Name"), ("x", ["Next", "X one"], "text plain")])

    def test_glossary_rows_of_a_small_page(self):
        found = manualsearch.sections('<main><h2 id="glossary">Glossary</h2><table><tr><th>Term</th></tr><tr><td><b>AC</b></td>'
                                      '<td>Armour <i>class</i></td></tr><tr><td>HP</td><td>Hits</td></tr></table>'
                                      '<h2 id="u">Next</h2><table><tr><td>c</td></tr></table></main>')
        self.assertEqual(found, [("", [], ""), ("glossary", ["Glossary"], "Term"), ("glossary", ["Glossary", "AC"], "Armour class"),
                                 ("glossary", ["Glossary", "HP"], "Hits"), ("u", ["Next"], "c")])

    @unittest.skipIf(WHY, WHY)
    def test_what_the_search_finds(self):
        first = {"bracers of defense": "items.html#bracers-of-defense",  # (a heading, typed as it stands)
                 "where your saves are": "saves.html#where-your-saves-are",  # (though three of its words are left out)
                 "races": "characters.html#races",
                 "THAC0": "player-guide.html#glossary",  # (a glossary row)
                 "how do I rest": "magic.html#resting",  # (question words left out, and another form of the word)
                 "update": "saves.html#updating",
                 "quicksave": "features.html#quick-save-quick-load-and-autosave",  # (synonyms)
                 "hotkeys": "player-guide.html#the-games-keys",
                 "how to end a turn": "player-guide.html#how-to-end-a-turn"}
        queries = list(first) + ["charisma", "uninstall zzyzx", "zzyzx"]
        with tempfile.TemporaryDirectory() as folder:
            for path, text in self.made.items():
                with open(os.path.join(folder, os.path.basename(path)), "w", encoding="utf-8") as f:
                    f.write(text)
            run = subprocess.run(["node", "-e", SEARCH, folder, json.dumps(queries)], capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        out = json.loads(run.stdout)
        for query, place in first.items():
            with self.subTest(query=query):
                self.assertEqual(out[query]["hits"][0][0], place)
                self.assertRegex(out[query]["count"], r"^\d+ places? in the manual$")
        self.assertIn("characters.html#ability-scores", [h[0] for h in out["charisma"]["hits"]])  # (a synonym in capitals)
        self.assertEqual(out["THAC0"]["hits"][0][1], "Glossary › THAC0")
        self.assertIn("saves.html#uninstalling", [h[0] for h in out["uninstall zzyzx"]["hits"]])
        self.assertIn("No place has all of those words", out["uninstall zzyzx"]["count"])
        self.assertEqual(out["zzyzx"], {"count": "Nothing in the manual has that word", "hits": []})
        self.assertIn("Uninstalling", out["marked"])
        self.assertNotIn("how", [m.lower() for m in out["marked"]])

    def test_sections_of_a_small_page(self):
        found = manualsearch.sections('<main><p>Top &amp; tail</p><section id="s"><h2>One</h2><p>a <b>b</b></p>'
                                      '<h3 id="t">Two</h3><table><tr><td>c</td><td>d</td></tr></table>'
                                      '<h2 id="u">Three</h2><img alt="pic"><script>no()</script></section></main>')
        self.assertEqual(found, [("", [], "Top & tail"), ("s", ["One"], "a b"), ("t", ["One", "Two"], "c d"),
                                 ("u", ["Three"], "pic")])


if __name__ == "__main__":
    unittest.main()
