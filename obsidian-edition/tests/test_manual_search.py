"""The manual's search (dsloader/manualsearch.py, manualsearch.js): its index holds every page and
section, each entry's anchor lands, and every page's bar has the box and loads the script."""

import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import manual, manualsearch  # noqa: E402


def ids(page_html):
    return set(re.findall(r'\bid="([^"]+)"', page_html))


@unittest.skipUnless(os.path.exists(os.path.join(manual.ROOT, "PATCH-NOTES.md")), "the patch notes (the repository's root)")
class ManualSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.made = manual.outputs()
        cls.pages = {os.path.basename(p): t for p, t in cls.made.items() if p.endswith(".html")}
        text = cls.made[os.path.join(manual.MANUAL, manualsearch.FILE)]
        data = re.search(r"^window\.MANUAL_SEARCH = (.*);$", text, re.M).group(1)
        cls.names, cls.entries = json.loads(data)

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

    def test_sections_of_a_small_page(self):
        found = manualsearch.sections('<main><p>Top &amp; tail</p><section id="s"><h2>One</h2><p>a <b>b</b></p>'
                                      '<h3 id="t">Two</h3><table><tr><td>c</td><td>d</td></tr></table>'
                                      '<h2 id="u">Three</h2><img alt="pic"><script>no()</script></section></main>')
        self.assertEqual(found, [("", [], "Top & tail"), ("s", ["One"], "a b"), ("t", ["One", "Two"], "c d"),
                                 ("u", ["Three"], "pic")])


if __name__ == "__main__":
    unittest.main()
