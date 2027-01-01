"""The manual: the player's pages as web pages that link to each other, in obsidian-edition/manual/,
for the release zip. Each page is made from its Markdown, which stays the source (and reads the
same on GitHub). MENUS lists the sources, menu by menu. The Loader's Help button opens the start page
(index.html), made from README.md.

Every page shares the manual's bar of pages (the one on show marked, the spoiler pages marked so)
and the patch notes' look (pagestyle.css, with the fonts from pagefonts.py, in one manual.css the
pages share), and has its own index of its sections and their subsections. A link to another of
these pages goes to its HTML file with the same anchor (KITS.md#x is kits.html#x; the README is
index.html). A picture goes to ../docs/. A link to anything else in the repository goes to
its GitHub address at the release's tag (blob/v and __version__, so a zip's links match its version;
the Markdown's own blob/obsidian-edition (or blob/main) addresses are read as the repository's files too, and its links to the online
manual's pages, ONLINE, as this manual's own). Headings have GitHub's anchors, a repeated one with -1, -2..., so the
Markdown's own links keep working.

Every page's bar has the manual's search box, which searches all the pages (manualsearch.py: the
index and its script, manual/search.js).

`python -m dsloader.manual` writes the whole manual; tests/test_manual.py checks each page is up to
date and that its links all land.

The Markdown the pages use: headings, paragraphs, lists (nested, numbered, loose, with tables,
pictures, code and paragraphs inside, and lazy continuation lines), tables (with pictures, and \\|
in a cell), fenced code, block quotes, pictures, links and <https://...> addresses, code, bold,
italic and both at once, backslash escapes, and <a id="..."></a>, an anchor in the text or at a table row's start."""

import collections
import html
import os
import re
from typing import Callable, Dict, List, Optional, Tuple

from . import __version__, manualsearch, pagefonts

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # obsidian-edition
ROOT = os.path.dirname(HERE)  # the repository
MANUAL = os.path.join(HERE, "manual")
START = os.path.join(MANUAL, "index.html")  # (what the Loader's Help button opens)
# ... and from a tab or a section of its Options tab (viewer._where), the section on it, through a page that only leads
# there (help_page): Windows opens a file's address without the #part, so the Loader can't name it itself
HELP = {
    "dice": "loader.html#the-dice-log",
    "journal": "loader.html#the-journal-tab",
    "options": "loader.html#the-options-tab-at-a-glance",
    "runs": "loader.html#what-runs-the-game",
    "in_game": "loader.html#in-fights",
    "map": "loader.html#on-the-map",
    "rules": "loader.html#rules-and-characters",
    "new_content": "loader.html#new-content",
    "engine": "loader.html#dosbox-speed-picture-and-music",
    "recompiled": "loader.html#dark-sun-recompiled-wide-view-and-music",
    "ravager": "loader.html#wake-of-the-ravager",
    "saves": "loader.html#saves",
    "developer": "loader.html#for-developers",
}
CSS = "manual.css"  # (the pages' shared style and fonts, beside them)
STYLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagestyle.css")
REPO = "https://github.com/daaki85/darksun-obsidian-edition"
RECOMPILED = "https://github.com/daaki85/darksun-recompiled"  # (Dark Sun Recompiled: its latest release, in the bar)
MAIN = REPO + "/blob/main/"  # (the release's branch: a link there is read as the repository's file too)
DEV = REPO + "/blob/obsidian-edition/"  # (the Markdown's own GitHub links, and the root's patch-notes.html: the
# branch the work is on, never behind as main is between releases)
BLOB = REPO + f"/blob/v{__version__}/"  # (the manual's: its release's tag, so a zip's links match its version)
DOCS = BLOB + "obsidian-edition/"
ONLINE = "https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/"  # (the online manual, built from obsidian-edition:
# the patch notes link its pages, which are never behind the work as main's copies are between releases)

# The bar's drop-down menus: [(its name, its name on a narrow screen, a phone among them,
# [(page, its Markdown in obsidian-edition/, its name in the bar, its spoiler mark)])]
MENUS = (
    ("Getting started", "Start", (
        ("index.html", "README.md", "Start here", ""),
        ("first-evening.html", "FIRST-EVENING.md", "Quick start guide", ""),
        ("recompiled.html", "RECOMPILED.md", "Dark Sun Recompiled", ""),
        ("loader.html", "LOADER.md", "The Loader", ""),
        ("saves.html", "SAVES.md", "Saves, updating and trouble", ""),
        ("engines.html", "ENGINES.md", "DOSBox: picture and music", ""))),
    ("How to play", "Play", (
        ("player-guide.html", "PLAYER-GUIDE.md", "Player's guide", ""),
        ("playing-with-the-mod.html", "PLAYING-WITH-THE-MOD.md", "Playing with the mod", ""),
        ("dice-log.html", "DICE-LOG.md", "The dice log", ""))),
    ("Your characters", "Party", (
        ("characters.html", "CHARACTERS.md", "Characters", ""),
        ("magic.html", "MAGIC.md", "Magic", ""),
        ("kits.html", "KITS.md", "Kits", ""),
        ("weapon-specs.html", "WEAPON-SPECS.md", "Weapon specs", ""),
        ("outfits.html", "OUTFITS.md", "Outfits and portraits", ""))),
    ("Mod features", "Features", (
        ("features.html", "FEATURES.md", "All the features", ""),
        ("isles-and-draj.html", "ISLES-AND-DRAJ.md", "The Grey Isles and Draj", ""))),
    ("Wake of the Ravager", "Wake", (
        ("ravager.html", "RAVAGER.md", "Wake of the Ravager", ""),
        ("items-ravager.html", "ITEMS-RAVAGER.md", "Wake of the Ravager's items", "spoilers"))),
    ("Spoilers", "Spoilers", (
        ("items.html", "ITEMS.md", "Items", "spoilers"),
        ("creatures.html", "CREATURES.md", "Creatures", "spoilers"),
        ("people.html", "PEOPLE.md", "People", "spoilers"))),
)
# The pages whose sections stand under them in their menu, each a link of its own (the user's choice, 2027-01-01)
OPENED = ("features.html",)
# Every page, in the menus' order: (page, its Markdown from the repository's root, its name, its spoiler mark)
PAGES = tuple((page, "obsidian-edition/" + source, name, mark) for _, _, pages in MENUS for page, source, name, mark in pages)
BY_SOURCE = {source: page for page, source, _, _ in PAGES}

EXTRA_STYLE = """
main { max-width: 80ch; }
ol { padding-left: 24px; margin: 6px 0; }
li > p { margin: 6px 0; }
main img { max-width: 100%; height: auto; image-rendering: pixelated; vertical-align: middle; }
main p > img, main li > img, .enlarge { display: block; margin: 12px 0; border: 1px solid var(--line); }
.enlarge { width: fit-content; max-width: 100%; box-sizing: border-box; cursor: zoom-in; }
.enlarge img { display: block; }
td img { image-rendering: pixelated; }
main a[id] { scroll-margin-top: 64px; }  /* (an anchor in a line: what stands over it shows too) */
main tr:has(:target) td { background: color-mix(in srgb, var(--sun) 14%, transparent); }
h5 { font: 700 15px var(--font-body); margin: 14px 0 4px; }
.banner .intro > p { max-width: 64ch; font-size: 19px; margin: 18px 0; }
.banner .intro > p.meta { font-size: 14px; margin: 6px 0; }
.banner .intro em { color: var(--muted); }
.banner .intro ul { max-width: 64ch; }
pre { background: var(--panel); border: 1px solid var(--line); border-radius: 3px; padding: 10px 14px;
      overflow-x: auto; font-size: 14px; line-height: 1.45; margin: 12px 0; }
pre code { font-size: inherit; white-space: pre; }
blockquote { margin: 14px 0; padding: 4px 18px; border-left: 3px solid var(--sun-deep); background: var(--panel); }
blockquote p { margin: 8px 0; }
/* The bar stays at the window's top while the page scrolls; the masthead over it scrolls away. --bar is the bar's
   height and --room the window's height under it: manualsearch.js measures both, these are for before it has. */
html { --bar: 54px; --room: calc(100vh - 120px); scroll-padding-top: calc(var(--bar) + 12px); }
.masthead { max-width: 1080px; margin: 0 auto; padding-top: 14px; display: flex; flex-wrap: wrap; align-items: baseline;
            gap: 6px 16px; font-size: 14px; color: var(--muted); }
.masthead .home { font-family: var(--font-display); font-size: 18px; color: var(--fg); text-decoration: none; }
.masthead .home:hover { color: var(--sun); }
.masthead .get { margin: 0; }
nav.manual { max-width: 1080px; margin: 0 auto; padding-block: 9px; border-bottom: 1px solid var(--line);
             display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 15px;
             position: sticky; top: 0; z-index: 30; background: var(--bg);
             box-shadow: -24px 0 var(--bg), 24px 0 var(--bg); }
nav.manual .menus { flex: none; display: flex; gap: 8px; }
details.menu { position: relative; }
details.menu summary .short { display: none; }
details.menu summary { cursor: pointer; list-style: none; white-space: nowrap; padding: 4px 12px; border: 1px solid var(--line); border-radius: 3px; }
details.menu summary::-webkit-details-marker { display: none; }
details.menu summary::after { content: " \\25BE"; color: var(--muted); }
details.menu summary:hover, details.menu[open] summary { color: var(--sun); border-color: var(--sun); }
details.menu.here summary { color: var(--sun); }
details.menu ol { list-style: none; margin: 0; position: absolute; z-index: 20; top: calc(100% + 4px); left: 0;
                  width: max-content; max-width: calc(100vw - 32px); display: grid;
                  max-height: var(--room); overflow-y: auto; overscroll-behavior: contain; gap: 2px; padding: 6px;
                  background: var(--panel); border: 1px solid var(--line); border-radius: 3px;
                  box-shadow: 0 6px 18px rgb(0 0 0 / .25); }
details.menu.flip ol { left: auto; right: 0; }
nav.manual li { margin: 0; }
details.menu li a { display: inline-block; padding: 4px 8px; }
details.menu li.part a { padding-left: 24px; }
nav.manual a { color: var(--fg); text-decoration: none; }
nav.manual a:hover { color: var(--sun); }
nav.manual a[aria-current="page"] { color: var(--sun); text-decoration: underline; text-decoration-thickness: 2px; }
nav.manual .spoil { color: var(--muted); font-size: 13px; }
.banner { padding-block: 40px 32px; }
nav.index { top: calc(var(--bar) + 20px); max-height: calc(100vh - var(--bar) - 40px); overflow-y: auto; }
nav.index ol ol { gap: 3px; margin: 4px 0 4px 12px; font-size: 13px; }
form.search { flex: 0 1 380px; min-width: 0; margin: 0; }
nav.manual .find { display: none; }
form.search input { width: 100%; font: 15px var(--font-body); color: var(--fg); background: var(--panel);
                    border: 1px solid var(--line); border-radius: 3px; padding: 6px 10px; }
form.search input:focus { outline: 2px solid var(--sun); outline-offset: 1px; border-color: var(--sun); }
.search-results { position: absolute; top: calc(100% + 1px); left: 0; right: 0; padding: 6px 0 10px; background: var(--bg);
                  border-bottom: 1px solid var(--line); box-shadow: 0 10px 18px rgb(0 0 0 / .3);
                  max-height: var(--room); overflow-y: auto; overscroll-behavior: contain; }
.search-results .search-count { font-family: var(--font-data); font-size: 13px; color: var(--muted); margin: 4px 10px 8px; }
.search-results ol { list-style: none; padding: 0; margin: 0; display: grid; gap: 2px; }
.search-results li { margin: 0; }
.search-results a { display: block; padding: 6px 10px; border-radius: 3px; color: var(--fg); text-decoration: none; }
.search-results a:hover, .search-results a.picked { background: var(--panel); outline: 1px solid var(--line); }
.search-results .where { font-family: var(--font-data); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--sun); }
.search-results b { font-weight: 700; }
.search-results .snip { display: block; font-size: 14px; color: var(--muted); }
.search-results mark, main mark.found { background: color-mix(in srgb, var(--sun) 35%, transparent); color: inherit; border-radius: 2px; }
.search-more { margin: 8px 10px; font: 500 14px var(--font-body); color: var(--sun); background: none;
               border: 1px solid var(--sun); border-radius: 3px; padding: 4px 12px; cursor: pointer; }
.more-columns { margin: 12px 0 -6px; font-size: 13px; color: var(--muted); text-align: right; }
@media (max-width: 900px) { nav.index { max-height: none; } nav.index ol ol { display: none; } }
/* On a narrow screen the bar has the menus by their short names, in one row (two on a phone), and a button that puts the search box in their place. */
@media (max-width: 980px) {
  nav.manual { gap: 6px; }
  nav.manual .menus { flex: 1 1 auto; flex-wrap: wrap; gap: 6px; }
  details.menu { position: static; flex: 1 1 auto; }
  details.menu summary { padding: 5px 4px; text-align: center; }
  details.menu summary::after { content: "\\25BE"; margin-left: 3px; }
  details.menu summary .long { display: none; }
  details.menu summary .short { display: inline; }
  details.menu ol, details.menu.flip ol { left: 0; right: 0; width: auto; max-width: none; top: calc(100% + 1px); }
  details.menu li a { padding: 7px 8px; }
  nav.manual .find:not([hidden]) { display: flex; flex: none; align-items: center; justify-content: center; width: 36px; height: 36px;
                                   color: var(--fg); background: none; border: 1px solid var(--line); border-radius: 3px; padding: 0; cursor: pointer; }
  nav.manual form.search { flex: 1 1 auto; }
  nav.manual form.search input { font-size: 16px; }
  nav.manual:not(.searching) form.search, nav.manual.searching .menus { display: none; }
  nav.manual .find .shut, nav.manual.searching .find .glass { display: none; }
  nav.manual.searching .find .shut { display: block; }
}
@media (max-width: 480px) { nav.manual .menus { display: grid; grid-template-columns: repeat(3, 1fr); } }  /* (a phone: two rows of three) */
@media (max-width: 350px) {
  nav.manual, nav.manual .menus { gap: 4px; }
  details.menu summary { font-size: 14px; padding: 5px 1px; }
  details.menu summary::after { margin-left: 1px; }
}
@media print { nav.manual { position: static; } }
"""


def slug(text: str) -> str:
    """GitHub's anchor for a heading: a link's text only, lower case, punctuation but hyphens gone,
    spaces hyphens (as tests/test_doclinks.py has it)."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_\[\]()]", "", text).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def href(target: str) -> str:
    """A link's target on a page outside the manual (the root's patch-notes.html): another of the
    mod's Markdown pages (KITS.md#...) is GitHub's copy, whose headings' anchors a browser can follow
    (a local .md opens as plain text, or not at all); anchors, pictures and web addresses as they are."""
    if re.match(r"^[A-Z][A-Z0-9-]*\.md(#|$)", target):
        return DEV + "obsidian-edition/" + target
    return target


def linker(source: str) -> Callable[[str], str]:
    """How a link on the manual's page made from SOURCE (a Markdown file, from the repository's root)
    goes: to another page of the manual, to a picture in ../docs/, or to GitHub."""
    page = BY_SOURCE.get(source)

    def to(target: str) -> str:
        if target.startswith("#"):
            return target
        path, hashed, frag = target.partition("#")
        frag = hashed + frag
        if path.startswith(ONLINE):  # (the online manual's page: this manual's own copy of it)
            online = path[len(ONLINE):] or "index.html"
            if any(online == p for p, _, _, _ in PAGES):
                return frag if online == page and frag else online + frag
        github = next((b for b in (BLOB, MAIN, DEV) if path.startswith(b)), None)
        if github:
            rel = path[len(github):]
        elif re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", path):
            return target  # (any other web address, mailto)
        else:
            rel = os.path.normpath(os.path.join(os.path.dirname(source), path)).replace(os.sep, "/")
        if rel in BY_SOURCE:
            return frag if BY_SOURCE[rel] == page and frag else BY_SOURCE[rel] + frag
        if rel == "patch-notes.html":
            return BLOB + "PATCH-NOTES.md" + frag
        if github:
            return BLOB + rel + frag  # (the release's own copy)
        if rel.startswith("obsidian-edition/") and not rel.endswith(".md") \
                and os.path.exists(os.path.join(ROOT, rel)):
            return "../" + rel[len("obsidian-edition/"):] + frag  # (a picture, in the zip beside the manual)
        return BLOB + rel + frag
    return to


def inline(text: str, link: Optional[Callable[[str], str]] = None) -> str:
    """One line or paragraph of Markdown as HTML; LINK says where a link's target goes (href, for a
    page outside the manual)."""
    link = link or href
    out, keep_ = text, []

    def keep(fragment: str) -> str:
        keep_.append(fragment)
        return f"\x00{len(keep_) - 1}\x00"
    out = re.sub(r"(`+)(.+?)\1", lambda m: keep("<code>" + html.escape(m.group(2).strip(), quote=False) + "</code>"), out)
    out = re.sub(r"<(https?://[^>\s]+)>",
                 lambda m: keep(f'<a href="{html.escape(link(m.group(1)))}">{html.escape(m.group(1), quote=False)}</a>'),
                 out)
    out = re.sub(r'<a id="[\w-]+"></a>', lambda m: keep(m.group(0)), out)  # (an anchor: where a link to a place in a page lands)
    out = re.sub(r"\\([\\`*_\[\]()#|!.<>{}+-])", lambda m: keep(html.escape(m.group(1), quote=False)), out)
    out = html.escape(out, quote=False)

    def picture(m) -> str:
        source, alt = html.escape(link(html.unescape(m.group(2)))), html.escape(html.unescape(m.group(1)))
        image = f'<img src="{source}" alt="{alt}">'
        if not alt or m.group(0) != m.string.strip():
            return image
        # (a picture on a line alone leads to itself in full: a phone shows a wide one too small to read)
        return f'<a class="enlarge" href="{source}" aria-label="Enlarge the picture: {alt}">{image}</a>'
    out = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", picture, out)
    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                 lambda m: f'<a href="{html.escape(link(html.unescape(m.group(2))))}">{m.group(1)}</a>', out)
    out = re.sub(r"\*\*\*(?!\s)(.+?)(?<!\s)\*\*\*", r"<strong><em>\1</em></strong>", out)
    out = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)
    while "\x00" in out:
        out = re.sub(r"\x00(\d+)\x00", lambda m: keep_[int(m.group(1))], out)
    return out


ITEM = re.compile(r"^( *)([-*+]|\d+[.)]) +(.*)$")
FENCE = re.compile(r"^ *(```|~~~)")
HEADING = re.compile(r"^ {0,3}(#{1,6}) +(.*?)(?: +#+)? *$")
SEPARATOR = re.compile(r"^ *\|? *:?-+:? *(\| *:?-+:? *)*\|? *$")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _table_at(lines: List[str], i: int) -> bool:
    return (lines[i].lstrip().startswith("|") and i + 1 < len(lines) and "-" in lines[i + 1]
            and bool(SEPARATOR.match(lines[i + 1])))


def _interrupts(lines: List[str], i: int) -> bool:
    """Whether line I ends a paragraph: a heading, code, a quote, a table, or a list (a numbered one
    only from 1, as GitHub has it, so a line that happens to start "1993. " doesn't)."""
    line = lines[i]
    m = ITEM.match(line)
    return bool(HEADING.match(line) or FENCE.match(line) or line.lstrip().startswith(">") or _table_at(lines, i)
                or (m and (not m.group(2)[0].isdigit() or m.group(2)[:-1] == "1")))


def _cells(line: str) -> List[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def table(rows: List[str], link: Optional[Callable[[str], str]] = None) -> str:
    """A table's rows (its head, the separator, its body) as HTML."""
    aligns = []
    for c in _cells(rows[1]):
        aligns.append(' style="text-align: center"' if c.startswith(":") and c.endswith(":")
                      else ' style="text-align: right"' if c.endswith(":") else "")
    width = len(_cells(rows[0]))
    aligns += [""] * width

    def row(line: str, tag: str) -> str:
        cells = (_cells(line) + [""] * width)[:width]
        return "<tr>" + "".join(f"<{tag}{a}>{inline(c, link)}</{tag}>" for c, a in zip(cells, aligns)) + "</tr>"
    return ('<div class="tablewrap"><table><thead>' + row(rows[0], "th") + "</thead><tbody>"
            + "".join(row(r, "td") for r in rows[2:]) + "</tbody></table></div>")


def _list(lines: List[str], i: int, link: Optional[Callable[[str], str]] = None) -> Tuple[str, int]:
    """The list starting at line I (and any nested in it): its HTML, and the line after it. An item
    of more than one paragraph (a blank line inside it) has each in <p>; one of one paragraph, its
    text alone."""
    first = ITEM.match(lines[i])
    base = len(first.group(1))
    ordered = first.group(2)[0].isdigit()
    start = int(first.group(2)[:-1]) if ordered else 1
    items: List[str] = []
    while i < len(lines):
        m = ITEM.match(lines[i])
        if not m or len(m.group(1)) != base or m.group(2)[0].isdigit() != ordered:
            break
        content = len(lines[i]) - len(m.group(3))  # (where the item's text starts)
        own, i, text = [m.group(3)], i + 1, True  # (text: the last line was a paragraph's)
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                nxt = next((j for j in range(i + 1, len(lines)) if lines[j].strip()), None)
                if nxt is None:
                    break
                sub = ITEM.match(lines[nxt])
                if _indent(lines[nxt]) < content and not (sub and len(sub.group(1)) > base):
                    break
                own.append("")
                i, text = i + 1, False
                continue
            indent = _indent(line)
            sub = ITEM.match(line)
            if indent >= content or (sub and indent > base):
                own.append(line[min(indent, content):])
                text = not (FENCE.match(line) or sub)
                i += 1
                continue
            if sub or not text or _interrupts(lines, i):
                break
            own.append(line.strip())  # (a lazy line: the paragraph goes on)
            i += 1
        while own and not own[-1].strip():
            own.pop()
        parts = _blocks(own, link)
        if "" not in own:  # (one paragraph, and any list under it: no <p>)
            parts = [p[3:-4] if p.startswith("<p>") and p.endswith("</p>") else p for p in parts]
        items.append("<li>" + "".join(parts) + "</li>")
        nxt = next((j for j in range(i, len(lines)) if lines[j].strip()), None)
        if nxt is not None and nxt > i:  # (a blank line between items)
            m2 = ITEM.match(lines[nxt])
            if m2 and len(m2.group(1)) == base and m2.group(2)[0].isdigit() == ordered:
                i = nxt
    tag = "ol" if ordered else "ul"
    opening = f'<ol start="{start}">' if ordered and start != 1 else f"<{tag}>"
    return opening + "".join(items) + f"</{tag}>", i


def _blocks(lines: List[str], link: Optional[Callable[[str], str]] = None) -> List[str]:
    """Lines of Markdown with no headings of their own (a section's text, a list item's, a quote's)
    as HTML blocks."""
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fence = FENCE.match(line)
        if fence:
            indent, code = _indent(line), []
            i += 1
            while i < len(lines) and not (FENCE.match(lines[i]) and lines[i].strip().startswith(fence.group(1))):
                code.append(lines[i][indent:] if not lines[i][:indent].strip() else lines[i].lstrip())
                i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(code), quote=False) + "</code></pre>")
            continue
        if _table_at(lines, i):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows, link))
            continue
        if line.lstrip().startswith(">"):
            quoted = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                quoted.append(re.sub(r"^ *> ?", "", lines[i]))
                i += 1
            out.append("<blockquote>" + "".join(_blocks(quoted, link)) + "</blockquote>")
            continue
        if ITEM.match(line):
            listed, i = _list(lines, i, link)
            out.append(listed)
            continue
        heading = HEADING.match(line)
        if heading:  # (one inside a list or a quote: a paragraph in bold)
            out.append(f"<p><strong>{inline(heading.group(2), link)}</strong></p>")
            i += 1
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _interrupts(lines, i):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para), link)}</p>")
    return out


class Page:
    """A Markdown page taken apart: its title, its opening (the blocks before its first section), its
    body, and its sections with their subsections [(anchor, title, [(anchor, title)])] for the index."""

    def __init__(self, markdown: str, link: Optional[Callable[[str], str]] = None):
        self.title, self.opening, self.sections = "", "", []
        seen: Dict[str, int] = collections.Counter()
        out: List[str] = []
        chunk: List[str] = []
        skipping, in_section, fence = False, False, None

        def flush():
            if chunk and not skipping:
                blocks = "\n".join(_blocks(chunk, link))
                if not in_section and not out:
                    self.opening += blocks
                else:
                    out.append(blocks)
            chunk.clear()

        for line in markdown.splitlines():
            if fence is None:
                f = FENCE.match(line)
                if f:
                    fence = f.group(1)
            elif line.strip().startswith(fence):
                fence = None
                chunk.append(line)
                continue
            heading = HEADING.match(line) if fence is None and not _indent(line) else None
            if not heading:
                chunk.append(line)
                continue
            flush()
            level, text = len(heading.group(1)), heading.group(2).strip()
            anchor = base = slug(text)
            while seen[anchor]:  # (GitHub's: a heading's anchor taken before gets -1, -2, ...; one
                # already taken by a heading of that name is passed by)
                anchor = f"{base}-{seen[base]}"
                seen[base] += 1
            seen[anchor] += 1
            if level == 1:
                self.title = self.title or text
                continue
            if level == 2:
                skipping = text in ("Contents", "On this page")  # (the page's index takes its place)
                if skipping:
                    continue
                if in_section:
                    out.append("</section>")
                in_section = True
                self.sections.append((anchor, text, []))
                out.append(f'<section>\n<h2 id="{anchor}">{inline(text, link)}</h2>')
                continue
            if skipping:
                continue
            if level == 3 and self.sections:
                self.sections[-1][2].append((anchor, text))
            out.append(f'<h{level} id="{anchor}">{inline(text, link)}</h{level}>')
        flush()
        if in_section:
            out.append("</section>")
        self.body = "\n".join(out)


def parsed(source: str) -> Page:
    """The manual's page made from SOURCE (a Markdown file, from the repository's root), taken apart."""
    with open(os.path.join(ROOT, source), encoding="utf-8") as f:
        return Page(f.read(), linker(source))


def style() -> str:
    """The manual's style: the fonts, the patch notes' style (pagestyle.css), and what the manual adds."""
    with open(STYLE, encoding="utf-8") as f:
        return pagefonts.faces() + f.read() + EXTRA_STYLE


def _bar(current: str) -> str:
    """The masthead (the manual's name and the latest releases), then the bar that stays in view: the pages
    in their drop-down menus (the menu of the page on show marked), and the search box."""
    menus = []
    for group, short, pages in MENUS:
        links = []
        for page, source, name, spoilers in pages:
            mark = ' aria-current="page"' if page == current else ""
            note = f' <span class="spoil">({spoilers})</span>' if spoilers else ""
            links.append(f'<li><a href="{page}"{mark}>{html.escape(name)}</a>{note}</li>')
            if page in OPENED:
                links += [f'<li class="part"><a href="{page}#{anchor}">{html.escape(title)}</a></li>'
                          for anchor, title, _ in parsed("obsidian-edition/" + source).sections]
        here = ' class="menu here"' if current in [page for page, _, _, _ in pages] else ' class="menu"'
        menus.append(f'<details{here}><summary><span class="long">{html.escape(group)}</span>'
                     f'<span class="short">{html.escape(short)}</span></summary><ol>{"".join(links)}</ol></details>')
    return ('<div class="masthead">\n'
            '  <a class="home" href="index.html">Obsidian Edition manual</a>\n'
            f'  <p class="get">Latest releases: <a href="{REPO}/releases/latest">Obsidian Edition</a> \u00b7 '
            f'<a href="{RECOMPILED}/releases/latest">Dark Sun Recompiled</a></p>\n</div>\n'
            '<nav class="manual" aria-label="The manual\'s pages">\n'
            f'  <div class="menus">{"".join(menus)}</div>\n'
            '  <form class="search" role="search" hidden><input type="search" name="q" autocomplete="off" '
            'placeholder="Search the manual ( / )" aria-label="Search the manual"></form>\n'
            '  <button type="button" class="find" aria-label="Search the manual" aria-expanded="false" hidden>'
            '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'aria-hidden="true"><path class="glass" d="M12 7.5a4.5 4.5 0 1 1-9 0a4.5 4.5 0 0 1 9 0zM11 11l5 5"/>'
            '<path class="shut" d="M4 4l10 10M14 4L4 14"/></svg></button>\n</nav>')


def _index(sections, link) -> str:
    return "".join(f'<li><a href="#{a}">{inline(t, link)}</a>'
                   + ("<ol>" + "".join(f'<li><a href="#{sa}">{inline(st, link)}</a></li>' for sa, st in sub) + "</ol>"
                      if sub else "") + "</li>"
                   for a, t, sub in sections)


def _page(current: str, source: str, title: str, opening: str, index: str, content: str, label: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(html.unescape(re.sub(r"<[^>]+>", " ", title)))} · Obsidian Edition manual</title>
<!-- Made from {source} by obsidian-edition/dsloader/manual.py: edit the Markdown, then run python -m dsloader.manual -->
<link rel="stylesheet" href="{CSS}">
<script src="{manualsearch.FILE}" defer></script>
</head>
<body>
{_bar(current)}
<header class="banner">
  <div class="eyebrow">Dark Sun: Shattered Lands · Obsidian Edition</div>
  <h1>{title}</h1>
  <div class="intro">{opening}</div>
</header>
<div class="wrap">
  <nav class="index" id="contents" aria-label="Contents">
    <p>{label}</p>
    <ol>{index}</ol>
  </nav>
  <main>
{content}
  </main>
</div>
<footer>
  <p>Made from <code>{os.path.basename(source)}</code>, which reads the same on <a href="{BLOB}{source}">GitHub</a>. Obsidian Edition runs on Windows with both Dark Sun games, in DOSBox or on Dark Sun Recompiled. <a href="index.html">The manual's start page</a> · <a href="{REPO}/releases/latest">The latest release</a> · <a href="{REPO}">The project on GitHub</a></p>
</footer>
</body>
</html>
"""


def _heading(title: str) -> str:
    """The page's title for its banner: the Markdown's own, without "Obsidian Edition: " before it."""
    name = re.sub(r"^Obsidian Edition: ", "", title)
    return inline(name[:1].upper() + name[1:])


def build(page: str) -> str:
    """The manual's page PAGE (index.html, kits.html, ...) as HTML."""
    source = next(s for p, s, _, _ in PAGES if p == page)
    made = parsed(source)
    return _page(page, source, _heading(made.title), made.opening, _index(made.sections, linker(source)),
                 made.body, "On this page")


def help_page(where: str) -> str:
    """The page the Loader's Help opens from WHERE (HELP), START from anywhere else."""
    return os.path.join(MANUAL, f"help-{where}.html") if where in HELP else START


def _leads_to(target: str) -> str:
    """A page that goes on to TARGET at once, with a link for a browser that doesn't."""
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>Obsidian Edition manual</title>\n'
            f'<meta http-equiv="refresh" content="0; url={target}"></head>\n'
            f'<body><p><a href="{target}">Open the manual</a></p></body></html>\n')


def outputs() -> Dict[str, str]:
    """Every file of the manual (each page, the search's index and script, and the shared style), by its path, with its text."""
    out = {os.path.join(MANUAL, page): build(page) for page, _, _, _ in PAGES}
    out.update({help_page(where): _leads_to(target) for where, target in HELP.items()})
    out[os.path.join(MANUAL, manualsearch.FILE)] = manualsearch.script(
        [(page, name, out[os.path.join(MANUAL, page)]) for page, _, name, _ in PAGES])
    out[os.path.join(MANUAL, CSS)] = ("/* Made by obsidian-edition/dsloader/manual.py from pagestyle.css and the fonts "
                                      "(pagefonts.py): run python -m dsloader.manual */\n" + style())
    return out


def editor_guide() -> str:
    """Offline F1 help beside AREA-EDITOR.md, outside the player manual and its search."""
    source = "obsidian-edition/AREA-EDITOR.md"

    def local(target: str) -> str:
        path, separator, anchor = target.partition("#")
        page = BY_SOURCE.get("obsidian-edition/" + path)
        return "manual/" + page + separator + anchor if page else target

    with open(os.path.join(ROOT, source), encoding="utf-8") as f:
        guide = Page(f.read(), local)
    title = html.escape(guide.title)
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>{title}</title>\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<link rel="stylesheet" href="manual/manual.css"></head>\n'
            f'<body><main><h1>{title}</h1>{guide.opening}\n'
            f'<nav><ol>{_index(guide.sections, local)}</ol></nav>\n{guide.body}</main></body></html>\n')


def write() -> None:
    os.makedirs(MANUAL, exist_ok=True)
    with open(os.path.join(HERE, "area-editor.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(editor_guide())
    for path, text in outputs().items():
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def main() -> None:
    write()
    print(os.path.join(HERE, "area-editor.html"))
    for page, _, _, _ in PAGES:
        print(os.path.join(MANUAL, page))


if __name__ == "__main__":
    main()
