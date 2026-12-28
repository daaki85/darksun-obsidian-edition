"""The patch notes' web page (patchnotes.py): up to date with PATCH-NOTES.md, every tagged line of
the notes on it, every link within the page has its target, and the Markdown comes out as HTML."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import patchnotes  # noqa: E402


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


class BodyTests(unittest.TestCase):
    def test_a_plain_quote_is_text(self):
        """A "> " line that isn't a developer's note is a paragraph, not a line never taken (a hang)."""
        html, _, _ = patchnotes.body("# T: x\n\n## S\n\n> quote without colon\n")
        self.assertIn("quote without colon", html)

    def test_the_status_is_kept(self):
        """The italic notes after the subtitle (that the notes can hold changes not yet released)
        reach the page's header; a plain paragraph after the lede (the Markdown's note on the page
        itself) does not."""
        _, _, head = patchnotes.body("# T: x\n\n*Current version 1.0.0*\n\nThe lede.\n\n"
                                     "*Not yet *released* changes.*\n\nAlso a web page.\n\n## S\n")
        self.assertEqual(head["subtitle"], "Current version 1.0.0")
        self.assertEqual(head["lede"], "The lede.")
        self.assertEqual(len(head["status"]), 1)
        self.assertIn("Not yet", head["status"][0])

    def test_the_paragraphs_after_the_lede_are_kept(self):
        """Codex #1073: a plain paragraph after the lede (the Ravager save warning) reaches the
        header; only the note on the patch-notes.html page itself is left out."""
        _, _, head = patchnotes.body("# T: x\n\n*Current version 1.0.0*\n\nThe lede.\n\n"
                                     "Saves are converted, after a backup.\n\n"
                                     "Also a web page, [`patch-notes.html`](x/patch-notes.html).\n\n## S\n")
        self.assertEqual(head["more"], ["Saves are converted, after a backup."])

    def test_bold_subheadings_have_their_own_anchors(self):
        """Codex #1166: a bold line's heading gets an anchor of its own under its section's, so a search
        result lands on it; the same words under two sections, or twice in one, never share one."""
        html, sections, _ = patchnotes.body("# T: x\n\n## Wake of the Ravager\n\n**Rules**\n\ntext\n\n"
                                            "**Quality of life**\n\nmore\n\n**Rules**\n\nagain\n\n## Other\n\n**Rules**\n\n")
        self.assertEqual(sections[0][0], "wake-of-the-ravager")
        ids = re.findall(r'<h4 id="([^"]+)">', html)
        self.assertEqual(ids, ["wake-of-the-ravager-rules", "wake-of-the-ravager-quality-of-life",
                               "wake-of-the-ravager-rules-2", "other-rules"])
        for text in ("## Wake\n\n**Rules**\n\n## Wake Rules\n", "## Wake Rules\n\n## Wake\n\n**Rules**\n"):
            with self.subTest(text=text):  # (a heading's own anchor kept, whichever comes first)
                page, _, _ = patchnotes.body("# T: x\n\n" + text)
                found = re.findall(r'id="([^"]+)"', page)
                self.assertEqual(len(found), len(set(found)), found)
                self.assertIn('<section id="wake-rules">', page)
        from dsloader import manualsearch
        entries = [anchor for anchor, *_ in manualsearch.sections(f"<main>{html}</main>")]
        self.assertIn("wake-of-the-ravager-quality-of-life", entries)

    def test_the_built_pages_carry_the_warning(self):
        """Codex #1073: the release notes and manual warn players about save conversion."""
        import re
        from dsloader import manual
        warning = "converted in place, after a backup"
        for page in (patchnotes.build(), manual.build("features.html")):
            shown = re.sub(r"<script.*?</script>", "", page, flags=re.S)
            self.assertIn(warning, shown)


@unittest.skipUnless(os.path.exists(patchnotes.NOTES), "the patch notes (the repository's root)")
class PatchNotesTests(unittest.TestCase):
    def test_up_to_date(self):
        self.assertEqual(read(patchnotes.PAGE), patchnotes.build(),
                         "patch-notes.html is behind PATCH-NOTES.md: run python -m dsloader.patchnotes")

    def test_every_tagged_line(self):
        tagged = re.findall(r"^- \*\*\[(New|Changed|Fixed)\]\*\* ", read(patchnotes.NOTES), re.M)
        shown = re.findall(r'<li><span class="tag (new|chg|fix)">', patchnotes.build())
        self.assertGreater(len(tagged), 50)
        self.assertEqual([patchnotes.TAGS[t] for t in tagged], shown)

    def test_page(self):
        page = patchnotes.build()
        shown = re.sub(r'<script type="text/markdown".*?</script>', "", page, flags=re.S)
        self.assertTrue(page.startswith("<!doctype html>"))
        self.assertIn('<meta charset="utf-8">', page)
        ids = set(re.findall(r' id="([^"]+)"', page))
        self.assertEqual(set(re.findall(r'href="#([^"]+)"', page)) - ids, set())
        self.assertNotIn("**", shown)
        self.assertNotIn("](", shown)
        self.assertIn('<span class="was">(was 10)</span>', page)
        self.assertIn('<div class="dev"><b>Developers\' Notes</b>', page)
        self.assertIn(read(patchnotes.NOTES), page)  # (the Markdown the copy button gives)
        banner = page.split('<header class="banner">', 1)[1].split("</header>", 1)[0]
        self.assertIn("not yet in a release", banner)  # (the notes' caveat, with the version)


if __name__ == "__main__":
    unittest.main()
