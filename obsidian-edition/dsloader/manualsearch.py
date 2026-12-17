"""The manual's search: the search box in every page's bar finds words anywhere in the manual.

manual.py makes the pages; this reads them back, section by section (each heading with its anchor and
the text under it up to the next heading), and writes them into manual/search.js with the script that
searches them (manualsearch.js, beside this file). The index is a script, not a JSON file the page
fetches, so the search works where the Loader's Help button opens the manual: from the disk, where a
browser fetches nothing. Nothing is sent anywhere; the search runs in the page."""

import html
import json
import os
import re
from html.parser import HTMLParser
from typing import List, Tuple

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "manualsearch.js")
FILE = "search.js"  # (beside the pages)
HEADINGS = ("h2", "h3", "h4", "h5", "h6")
SKIP = ("script", "style")


class _Sections(HTMLParser):
    """A page's <main> as [(anchor, [heading trail], text)]: a heading's anchor is its own id, or the
    id of the <section> it opens (the patch notes' way)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: List[Tuple[str, List[str], List[str]]] = []
        self.depth = 0  # (inside <main> when above 0)
        self.section_id = ""
        self.heading = None  # (level, anchor, [text]) while inside a heading
        self.trail: List[Tuple[int, str]] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.depth += 1
            self.out.append(("", [], []))  # (the text before the first heading)
            return
        if not self.depth:
            return
        if tag in SKIP:
            self.skip += 1
        elif tag == "section":
            self.section_id = a.get("id") or ""
        elif tag in HEADINGS:
            self.heading = (int(tag[1]), a.get("id") or self.section_id, [])
        elif tag in ("p", "li", "tr", "td", "th", "br", "div", "pre", "blockquote"):
            self._text(" ")
        elif tag == "img" and a.get("alt"):
            self._text(" " + a["alt"] + " ")

    def handle_endtag(self, tag):
        if tag == "main":
            self.depth -= 1
        elif not self.depth:
            return
        elif tag in SKIP:
            self.skip -= 1
        elif tag in HEADINGS and self.heading:
            level, anchor, words = self.heading
            title = " ".join("".join(words).split())
            self.trail = [t for t in self.trail if t[0] < level] + [(level, title)]
            self.out.append((anchor, [t for _, t in self.trail], []))
            self.heading = None

    def handle_data(self, data):
        if self.depth and not self.skip:
            self._text(data)

    def _text(self, data):
        if self.heading:
            self.heading[2].append(data)
        elif self.out:
            self.out[-1][2].append(data)


def sections(page_html: str) -> List[Tuple[str, List[str], str]]:
    """The page's sections: (anchor, [its heading and those above it], its text in one line)."""
    parser = _Sections()
    parser.feed(page_html)
    return [(anchor, trail, " ".join("".join(words).split())) for anchor, trail, words in parser.out]


def index(pages) -> list:
    """The search's index from the manual's pages [(file, its name in the bar, its HTML)]: one entry
    for each section with text or a heading, [page number, anchor, heading trail, text], and the pages
    [(file, name, title)] the numbers stand for."""
    names, entries = [], []
    for number, (page, name, page_html) in enumerate(pages):
        found = re.search(r"<h1>(.*?)</h1>", page_html, re.S)
        title = html.unescape(re.sub(r"<[^>]+>", "", found.group(1))).strip() if found else name
        names.append([page, name, title])
        for anchor, trail, text in sections(page_html):
            if text or trail:
                entries.append([number, anchor, trail, text])
    return [names, entries]


def script(pages) -> str:
    """manual/search.js: the index and the script that searches it."""
    with open(SCRIPT, encoding="utf-8") as f:
        code = f.read()
    data = json.dumps(index(pages), ensure_ascii=False, separators=(",", ":"))
    return ("/* Made by obsidian-edition/dsloader/manualsearch.py from the manual's pages and manualsearch.js: "
            "run python -m dsloader.manual */\n"
            f"window.MANUAL_SEARCH = {data};\n{code}")
