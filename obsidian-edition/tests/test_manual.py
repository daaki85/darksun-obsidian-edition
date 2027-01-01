"""The manual (manual.py): each page up to date with its Markdown, every link landing on a file of
the release zip and an anchor that page has, no two ids the same on a page, the Help button's page,
and the Markdown the pages use coming out as HTML."""

import ast
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import manual  # noqa: E402

HERE = manual.HERE
MADE = "the manual is behind its Markdown: run python -m dsloader.manual (in obsidian-edition)"


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def ids(page: str) -> list:
    return re.findall(r' id="([^"]+)"', page)


def shown(page: str) -> str:
    """The page's text as a reader sees it: no tags, no code."""
    body = page[page.index("<body>"):]
    body = re.sub(r"<pre>.*?</pre>|<code>.*?</code>", "", body, flags=re.S)
    return re.sub(r"<[^>]+>", " ", body)


@unittest.skipUnless(os.path.exists(os.path.join(manual.ROOT, "PATCH-NOTES.md")), "the patch notes (the repository's root)")
class ManualPagesTests(unittest.TestCase):
    def test_first_fight_and_fruit(self):
        for page, words in (("FIRST-EVENING.md", "bleeding"), ("PLAYING-WITH-THE-MOD.md", "eat a fruit")):
            with self.subTest(page=page), open(os.path.join(HERE, page), encoding="utf-8") as f:
                self.assertIn(words, f.read())

    @classmethod
    def setUpClass(cls):
        cls.made = manual.outputs()
        cls.pages = {os.path.basename(p): t for p, t in cls.made.items()
                     if p.endswith(".html") and not os.path.basename(p).startswith("help-")}  # (HelpPagesTests)

    def test_wake_starting_weapons_explain_new_items(self):
        with open(os.path.join(HERE, "WEAPON-SPECS.md"), encoding="utf-8") as f:
            wake = f.read().split("## In Wake of the Ravager", 1)[1]
        for phrase in ("New items", "switched off", "keeps the starting weapon", "Mind Warrior", "water Crusader"):
            self.assertIn(phrase, wake, phrase)

    def test_up_to_date(self):
        """Each page (and the style they share) is what its Markdown makes now."""
        for path, text in self.made.items():
            with self.subTest(page=os.path.basename(path)):
                self.assertTrue(os.path.exists(path), f"{path} is missing: {MADE}")
                self.assertEqual(read(path), text, f"{os.path.relpath(path, HERE)}: {MADE}")
        extra = set(os.listdir(manual.MANUAL)) - {os.path.basename(p) for p in self.made}
        self.assertEqual(extra, set(), "files in manual/ the manual doesn't make")

    def test_wake_lost_items_include_the_psionic_bracelets(self):
        """The features page counts ravgear.OWN: its items in a word, and the seven bracelets beside them."""
        from dsloader import ravgear

        bracelets = [key.removeprefix("bracelet of ") for items in ravgear.WHERE.values()
                     for key in items if key.startswith("bracelet of ")]
        self.assertEqual(len(set(bracelets)), 7)
        details = next(row.casefold() for row in re.findall(r"<tr>(.*?)</tr>", self.pages["items-ravager.html"], re.S)
                       if "Psionic bracelet" in row)
        for power in bracelets:
            self.assertIn(power, details)

        lines = re.findall(r"<tr>(.*?)</tr>", self.pages["features.html"], re.S)
        gear = next(line.casefold() for line in lines if 'href="items-ravager.html#wake-of-the-ravagers-items"' in line)
        self.assertEqual(len(ravgear.OWN), 20 + 7)  # (the words below go with these numbers)
        self.assertIn("twenty items and seven psionic bracelets", gear)

    def test_every_players_page_is_in_it(self):
        """Only the developer references and map editor guide sit outside the manual."""
        references = {"GAME-BUGS.md", "HOW-THE-GAME-WORKS.md", "AREA-EDITOR.md"}
        files = {name for name in os.listdir(HERE) if name.endswith(".md") and not name.startswith("DEVELOPMENT")}
        self.assertTrue(references <= files)
        self.assertEqual({source for _, source, _, _ in manual.PAGES},
                         {"obsidian-edition/" + name for name in files - references})

    def test_every_page(self):
        """The twenty-one pages, the start page first, each from its Markdown, each with the bar of all
        of them (itself marked) and its own index; the spoiler pages marked so in the bar."""
        self.assertEqual(manual.PAGES[0][0], "index.html")
        self.assertEqual(len(manual.PAGES), 21)
        for page, source, name, _ in manual.PAGES:
            self.assertTrue(os.path.exists(os.path.join(manual.ROOT, source)), source)
            html = self.pages[page]
            with self.subTest(page=page):
                bar = html[html.index('<nav class="manual"'):html.index("</nav>")]
                for other, _, _, _ in manual.PAGES:
                    self.assertIn(f'href="{other}"', bar)
                self.assertEqual(re.findall(r'href="([^"]+)" aria-current="page"', bar), [page])
                self.assertIn('<nav class="index" id="contents"', html)
                self.assertIn(f'<link rel="stylesheet" href="{manual.CSS}">', html)
        bar = self.pages["index.html"]
        for page in ("items.html", "items-ravager.html", "creatures.html", "people.html"):
            self.assertRegex(bar, re.escape(f'href="{page}"') + r'>[^<]+</a> <span class="spoil">\(spoilers\)')
        for page in ("items.html", "items-ravager.html"):  # (the pages' own warnings, at their top)
            intro = self.pages[page].split('<div class="intro">', 1)[1].split("</header>", 1)[0]
            self.assertIn("Spoilers:", intro)

    def test_menus_hold_every_page_once(self):
        """The bar's drop-down menus hold every page once, and the menu of the page on show is marked.
        The features' eight tables stand under their page, each with its link."""
        self.assertEqual(len({p for p, _, _, _ in manual.PAGES}), len(manual.PAGES))
        menus = {name: [p for p, _, _, _ in pages] for name, _, pages in manual.MENUS}
        self.assertEqual(len(menus), 6)
        for page, page_html in self.pages.items():
            with self.subTest(page=page):
                here = re.findall(r'<details class="menu here"><summary><span class="long">([^<]+)</span>', page_html)
                self.assertEqual(here, [next(g for g, ps in menus.items() if page in ps).replace("'", "&#x27;")])
                bar = page_html[page_html.index('<nav class="manual"'):page_html.index("</nav>")]
                self.assertEqual(re.findall(r'<li class="part"><a href="features.html#([^"]+)">', bar),
                                 re.findall(r'<h2 id="([^"]+)">', self.pages["features.html"]))
                self.assertEqual(bar.count('<li class="part">'), 8)

    def test_the_bar_stays_in_view(self):
        """The bar with the menus and the search stays at the window's top; the title and the releases' links
        are over it, and scroll away. A heading a link goes to stops under the bar, and every menu has a short
        name, for a narrow screen."""
        css = manual.style()
        self.assertRegex(css, r"nav\.manual \{[^}]*position: sticky; top: 0;")
        self.assertRegex(css, r"html \{[^}]*scroll-padding-top: calc\(var\(--bar\)")
        for _, short, _ in manual.MENUS:
            self.assertLessEqual(len(short), 8)
        for page, html in self.pages.items():
            with self.subTest(page=page):
                self.assertLess(html.index('<div class="masthead">'), html.index('<nav class="manual"'))
                self.assertNotIn("releases/latest", html[html.index('<nav class="manual"'):html.index("</nav>")])

    def test_links_land(self):
        """Every relative link and picture is a file of the release zip (inside obsidian-edition), a
        page's anchor is one that page has, no link is to a Markdown file of its own, and no page has
        two ids the same."""
        anchors = {page: set(ids(html)) for page, html in self.pages.items()}
        bad = []
        for page, html in self.pages.items():
            dup = sorted({i for i in ids(html) if ids(html).count(i) > 1})
            if dup:
                bad.append(f"{page}: ids twice: {dup}")
            for target in re.findall(r'(?:href|src)="([^"]+)"', html):
                target = target.replace("&amp;", "&")
                if re.match(r"^[a-z]+:", target):
                    continue
                name, _, frag = target.partition("#")
                if name.endswith(".md"):
                    bad.append(f"{page}: {target} (a Markdown file)")
                    continue
                dest = os.path.normpath(os.path.join(manual.MANUAL, name)) if name else os.path.join(manual.MANUAL, page)
                if not dest.startswith(HERE + os.sep):
                    bad.append(f"{page}: {target} (outside the zip)")
                elif not os.path.exists(dest) and not name.endswith(".html"):
                    bad.append(f"{page}: {target} (no file)")
                elif name.endswith(".html") and os.path.basename(dest) not in self.pages:
                    bad.append(f"{page}: {target} (no such page)")
                elif frag and frag not in anchors[os.path.basename(dest) if name else page]:
                    bad.append(f"{page}: {target} (no anchor)")
        self.assertEqual(bad, [])

    def test_links_between_pages(self):
        """A link to another of the pages goes to its HTML file, the anchor kept; to a development
        page, its GitHub address."""
        guide, start = self.pages["player-guide.html"], self.pages["index.html"]
        self.assertIn('href="kits.html#', guide)
        self.assertIn('href="index.html#running-it-windows"', guide)
        for name in ("AREA-EDITOR.md", "GAME-BUGS.md", "HOW-THE-GAME-WORKS.md"):
            self.assertIn(f'href="{manual.DOCS}{name}"', start)
        self.assertIn('href="player-guide.html#glossary"', start)
        self.assertIn('href="features.html"', start.split("</nav>", 1)[1])
        self.assertIn('href="items.html#the-mods-new-items"', self.pages["features.html"])
        self.assertNotIn("DEVELOPMENT", self.pages["features.html"])
        self.assertNotIn(">Notes</a>", self.pages["features.html"])
        # The feature notes moved. Check release-tag rewriting on their actual links.
        notes = read(os.path.join(HERE, "DEVELOPMENT.md")).split("### Feature notes\n")[1].split("\n## ")[0]
        rendered = manual.Page("## Notes\n" + notes, manual.linker("obsidian-edition/DEVELOPMENT.md"))
        self.assertIn(f'href="{manual.DOCS}DEVELOPMENT-RULES.md#', rendered.body)
        self.assertIn('src="../docs/creatures/', self.pages["creatures.html"])

    def test_spell_and_power_descriptions_stay_in_the_manual(self):
        from dsloader import game
        magic = self.pages["magic.html"].split("<main>")[1]
        for text in (magic, self.pages["player-guide.html"].split("<main>")[1]):
            self.assertNotIn("HOW-THE-GAME-WORKS", text)
        self.assertIn('href="#psionics"', magic)
        self.assertIn('href="magic.html#psionics"', self.pages["player-guide.html"])
        priests = magic.split('id="who-gets-which-priest-spells"')[1].split('id="turning-the-undead"')[0]
        for spell in ("Cure Light Wounds", "Summon Insects", "Protection from Fire", "Symbol of Pain"):
            self.assertIn(spell, priests)
        powers = magic.split('id="psionics"')[1].split('id="status-effects"')[0]
        # (every row but the one of Flesh Armor's small table, its AC by the roll)
        rows = [row for row in re.findall(r"<tr><td>(.*?)</td></tr>", powers) if not row.startswith("AC</td>")]
        self.assertEqual(len(rows), game.PSIONIC_COUNT)
        self.assertEqual(len({row.split("</td>")[0] for row in rows}), game.PSIONIC_COUNT)
        for row in rows:
            self.assertTrue(row.split("<td>")[-1].strip(), row)

    def test_editor_help_is_local(self):
        from dsloader import areaeditmenus
        page = areaeditmenus.GUIDE
        self.assertEqual(page.parent, type(page)(HERE))
        self.assertEqual(read(page), manual.editor_guide())
        self.assertNotIn(page.name, self.pages)
        self.assertIn("Your first map in ten minutes", read(page))
        resources = re.findall(r'(?:src|href)="([^"]+)"', read(page))
        self.assertNotRegex(read(page), r'(?:src|<link [^>]*href)="(?:https?:)?//')
        self.assertIn("manual/manual.css", resources)
        self.assertTrue(any(url.startswith("docs/area-editor/") for url in resources))
        for url in resources:
            if not url.startswith(("#", "https://")):
                self.assertTrue((page.parent / url.split("#")[0]).is_file(), url)
        with mock.patch.object(areaeditmenus.webbrowser, "open") as opened:
            help_menu = areaeditmenus.commands(mock.MagicMock())["Help"]
            [shortcut] = [command for command in help_menu if command and command.key == "F1"]
            self.assertEqual(shortcut.label, "The guide")
            shortcut.run()
            opened.assert_called_once_with(page.as_uri())

    def test_markdown_comes_out(self):
        """No Markdown left showing on any page: bold, links, table rows, headings, escapes."""
        for page, html in self.pages.items():
            text = shown(html)
            with self.subTest(page=page):
                for left in ("**", "](", "|---", "\x00", "\\*", "\\|", "&lt;http"):
                    self.assertNotIn(left, text)
                self.assertIsNone(re.search(r"^\s*#{1,6} ", text, re.M))
                self.assertIsNone(re.search(r"(^|\s)\|\s.*\s\|(\s|$)", text, re.M), "a table not made")

    def test_changes(self):
        """Players get one list. The full change history stays on the standalone page."""
        from dsloader import patchnotes
        notes = patchnotes.build()
        page = self.pages["features.html"]
        for tag in ('<span class="tag new">New</span>', '<span class="was">(was 10)</span>',
                    "<div class=\"dev\"><b>Developers' Notes</b>"):
            self.assertIn(tag, notes)
            self.assertNotIn(tag, page)
        self.assertNotIn("changes.html", self.pages)
        body = page.split("<main>")[1].split("</main>")[0]
        # Each feature is a row: what it does, what was there before it, the game, and whether it can be turned off.
        rows = [re.findall(r"<td>(.*?)</td>", row, re.S) for row in re.findall(r"<tr>(<td>.*?)</tr>", body, re.S)]
        self.assertGreater(len(rows), 120)
        names = [re.search(r"<strong>(.*?)</strong>", row[0]).group(1) for row in rows]
        self.assertEqual([n for n in names if names.count(n) > 1], [])
        for row in rows:
            with self.subTest(feature=row[0]):
                self.assertEqual(len(row), 5)
                self.assertTrue(all(row))
                self.assertIn(row[3], ("both", "Shattered Lands", "Wake"))
        self.assertNotIn("github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/KITS.md", page)


class HelpButtonTests(unittest.TestCase):
    def test_help_opens_the_start_page(self):
        """The Loader's Help button opens manual/index.html (viewer.HELP_PAGE, manual.START): read
        from viewer.py's source, so this runs without tkinter."""
        self.assertEqual(manual.START, os.path.join(HERE, "manual", "index.html"))
        self.assertTrue(os.path.isfile(manual.START))
        tree = ast.parse(read(os.path.join(HERE, "dsloader", "viewer.py")))
        assigned = {t.id: node.value for node in tree.body if isinstance(node, ast.Assign)
                    for t in node.targets if isinstance(t, ast.Name)}
        value = assigned.get("HELP_PAGE")
        self.assertIsInstance(value, ast.Attribute)
        self.assertEqual((value.value.id, value.attr), ("manual", "START"))
        self.assertFalse(os.path.exists(os.path.join(HERE, "player-guide.html")))  # (now in manual/)


class HelpPagesTests(unittest.TestCase):
    def test_each_leads_to_a_section_there_is(self):
        for where, target in manual.HELP.items():
            with self.subTest(where):
                page, anchor = target.split("#")
                self.assertIn(f'id="{anchor}"', read(os.path.join(manual.MANUAL, page)))
                self.assertIn(f"url={target}", read(manual.help_page(where)))
        self.assertEqual(manual.help_page("somewhere else"), manual.START)


class MarkdownTests(unittest.TestCase):
    def test_inline(self):
        self.assertEqual(manual.inline("**A** *b* `c*d` [e](#f) \\* x"),
                         '<strong>A</strong> <em>b</em> <code>c*d</code> <a href="#f">e</a> * x')
        self.assertEqual(manual.inline("***T*** and <https://a.b/c>"),
                         '<strong><em>T</em></strong> and <a href="https://a.b/c">https://a.b/c</a>')
        self.assertEqual(manual.inline("a < b & `<v>`"), "a &lt; b &amp; <code>&lt;v&gt;</code>")
        self.assertEqual(manual.inline('<a id="x-1"></a>**X** <b>'), '<a id="x-1"></a><strong>X</strong> &lt;b&gt;')

    def test_title_escaped_once(self):
        """A heading's "&" is "&amp;" once in the page's <title>, not "&amp;amp;"."""
        page = manual._page("index.html", "README.md", manual.inline("AD&D rules"), "", "", "", "x")
        self.assertIn("<title>AD&amp;D rules ·", page)
        self.assertEqual(manual.slug("Kits' spell slots"), "kits-spell-slots")
        self.assertEqual(manual.slug("AD&D's [table](x.md)"), "adds-table")

    def test_lists(self):
        listed, _ = manual._list(["1. one", "   more", "", "   ![p](q.png)", "", "2. two", "  - sub"], 0)
        self.assertEqual(listed, '<ol><li><p>one more</p><p><a class="enlarge" href="q.png" '
                                 'aria-label="Enlarge the picture: p"><img src="q.png" alt="p"></a></p></li>'
                                 '<li>two<ul><li>sub</li></ul></li></ol>')
        listed, _ = manual._list(["- a:", "", "  | x | y |", "  |---|---|", "  | 1 | 2 |", "",
                                  "  after", "- b", "lazy"], 0)
        self.assertEqual(listed, '<ul><li><p>a:</p><div class="tablewrap"><table><thead><tr><th>x</th><th>y</th>'
                                 '</tr></thead><tbody><tr><td>1</td><td>2</td></tr></tbody></table></div>'
                                 '<p>after</p></li><li>b lazy</li></ul>')
        listed, _ = manual._list(["3. c", "4. d"], 0)
        self.assertTrue(listed.startswith('<ol start="3">'))

    def test_blocks(self):
        self.assertEqual(manual._blocks(["```", "# not a heading", "a <b>", "```"]),
                         ["<pre><code># not a heading\na &lt;b&gt;</code></pre>"])
        self.assertEqual(manual._blocks(["> one", ">", "> *two*"]),
                         ["<blockquote><p>one</p><p><em>two</em></p></blockquote>"])
        self.assertEqual(manual._blocks(["text", "1993. on"]), ["<p>text 1993. on</p>"])
        self.assertEqual(manual._blocks(["| a | `b\\|c` |", "|---|:-:|", "| 1 | 2 |"]),
                         ['<div class="tablewrap"><table><thead><tr><th>a</th><th style="text-align: center">'
                          '<code>b|c</code></th></tr></thead><tbody><tr><td>1</td><td style="text-align: center">2</td>'
                          '</tr></tbody></table></div>'])

    def test_page(self):
        """GitHub's anchors, a repeated heading's with -1; the Contents section left out (the index is
        that); a heading inside code isn't one."""
        page = manual.Page("# T\n\nOpening.\n\n## Contents\n\n- [A](#a)\n\n## A\n\n### Same\n\n## B\n\n"
                           "### Same\n\n```\n## code\n```\n")
        self.assertEqual(page.title, "T")
        self.assertEqual(page.opening, "<p>Opening.</p>")
        self.assertEqual(page.sections, [("a", "A", [("same", "Same")]), ("b", "B", [("same-1", "Same")])])
        self.assertNotIn("Contents", page.body)
        self.assertIn("<pre><code>## code</code></pre>", page.body)

    def test_links(self):
        to = manual.linker("obsidian-edition/PLAYER-GUIDE.md")
        self.assertEqual(to("KITS.md#thief-kits"), "kits.html#thief-kits")
        self.assertEqual(to("README.md"), "index.html")
        self.assertEqual(to("PLAYER-GUIDE.md#glossary"), "#glossary")
        self.assertEqual(to("../PATCH-NOTES.md#combat"), manual.BLOB + "PATCH-NOTES.md#combat")
        self.assertEqual(to(manual.BLOB + "PATCH-NOTES.md"), manual.BLOB + "PATCH-NOTES.md")
        self.assertEqual(to(manual.DOCS + "ITEMS.md#x"), "items.html#x")
        self.assertEqual(to("docs/combat-log.png"), "../docs/combat-log.png")
        self.assertEqual(to("DEVELOPMENT.md#build"), manual.DOCS + "DEVELOPMENT.md#build")
        self.assertEqual(to("../CHANGELOG.md"), manual.BLOB + "CHANGELOG.md")
        self.assertEqual(to("https://example.org/x.md"), "https://example.org/x.md")
        self.assertEqual(to("#a"), "#a")
        notes = manual.linker("PATCH-NOTES.md")
        self.assertEqual(notes("patch-notes.html"), manual.BLOB + "PATCH-NOTES.md")
        self.assertEqual(notes("obsidian-edition/KITS.md"), "kits.html")
        self.assertEqual(to(manual.MAIN + "PATCH-NOTES.md"), manual.BLOB + "PATCH-NOTES.md")  # (the Markdown's own addresses)
        self.assertEqual(to(manual.MAIN + "obsidian-edition/DEVELOPMENT.md#x"), manual.DOCS + "DEVELOPMENT.md#x")
        self.assertEqual(to(manual.MAIN + "CHANGELOG.md"), manual.BLOB + "CHANGELOG.md")
        # (the online manual's pages, as the patch notes link them: this manual's own copies)
        self.assertEqual(notes(manual.ONLINE + "kits.html#x"), "kits.html#x")
        self.assertEqual(notes(manual.ONLINE), "index.html")
        self.assertEqual(to(manual.ONLINE + "player-guide.html#x"), "#x")
        # (the root's patch-notes.html links the branch the work is on)
        self.assertEqual(manual.href("KITS.md#x"), manual.DEV + "obsidian-edition/KITS.md#x")
        self.assertEqual(to(manual.DEV + "obsidian-edition/ITEMS.md#x"), "items.html#x")
        self.assertEqual(to(manual.DEV + "CHANGELOG.md"), manual.BLOB + "CHANGELOG.md")

    def test_github_links_at_the_release(self):
        """The manual's GitHub links are to its release's tag (blob/v and __version__), so a zip's
        manual links the files as they were in that version; none is to main."""
        from dsloader import __version__
        self.assertEqual(manual.BLOB, f"{manual.REPO}/blob/v{__version__}/")
        self.assertEqual(manual.MAIN, f"{manual.REPO}/blob/main/")
        for page, _, _, _ in manual.PAGES:
            with open(os.path.join(manual.MANUAL, page), encoding="utf-8") as f:
                self.assertNotIn(manual.MAIN, f.read(), page)


if __name__ == "__main__":
    unittest.main()
