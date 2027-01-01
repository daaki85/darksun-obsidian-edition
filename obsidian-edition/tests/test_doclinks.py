"""The documentation's links: every relative link and anchor goes somewhere, and every README or
features page section that DEVELOPMENT.md explains links to its explanation."""

import collections
import fnmatch
import glob
import os
import re
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # obsidian-edition
REPO = os.path.dirname(HERE)


def slug(heading: str) -> str:
    """GitHub's anchor for a heading."""
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # (a link: its text, as GitHub's anchor has it)
    text = re.sub(r"[*`_]", "", heading).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def export_ignored() -> list:
    """The patterns obsidian-edition/.gitattributes leaves out of the release zip (export-ignore)."""
    with open(os.path.join(HERE, ".gitattributes"), encoding="utf-8") as f:
        return [line.split()[0] for line in f if re.match(r"^[^#\s]\S*\s.*\bexport-ignore\b", line)]


def ships(path: str) -> bool:
    """Whether the file at PATH (in obsidian-edition) goes into the release zip."""
    rel = os.path.relpath(path, HERE).replace(os.sep, "/")
    for pattern in export_ignored():
        name = pattern.lstrip("/")
        if fnmatch.fnmatchcase(rel, name) or rel.startswith(name + "/"):
            return False
    return True


def anchors(path: str) -> set:
    """What a link to the Markdown page at PATH can name: its headings, and the anchors of its table rows and lines."""
    seen, out = collections.Counter(), set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^#+\s+(.*)", line)
            if m:
                s = slug(m.group(1))
                out.add(s if not seen[s] else f"{s}-{seen[s]}")
                seen[s] += 1
            out |= set(re.findall(r'<a (?:name|id)="([^"]+)"', line))
    return out


def sections(path: str):
    """(heading, text) for each heading of level 2 to 5, its text up to the next heading."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    parts = re.split(r"\n(?=#{2,5} )", text)
    return [(p.split("\n", 1)[0].lstrip("#").strip(), p) for p in parts if p.startswith("#")]


def doc_files():
    out = [os.path.join(REPO, f) for f in ("README.md", "CHANGELOG.md", "CHANGELOG-archive.md", "PATCH-NOTES.md")]
    out += glob.glob(os.path.join(REPO, "release-notes", "*.md"))
    out += glob.glob(os.path.join(HERE, "*.md"))
    return [f for f in out if os.path.exists(f)]


class DocLinkTests(unittest.TestCase):
    def test_links_resolve(self):
        """Every relative link names a file that's there, and an anchor that heading has."""
        found = {}
        bad = []
        for path in doc_files():
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    for target in re.findall(r"\]\(([^)\s]+)\)", line):
                        if target.startswith(("http", "mailto")):
                            continue
                        name, _, frag = target.partition("#")
                        dest = os.path.normpath(os.path.join(os.path.dirname(path), name)) if name else path
                        if not os.path.exists(dest):
                            bad.append(f"{os.path.relpath(path, REPO)}:{n} {target} (no file)")
                        elif frag and dest.endswith(".md"):
                            if dest not in found:
                                found[dest] = anchors(dest)
                            if frag not in found[dest]:
                                bad.append(f"{os.path.relpath(path, REPO)}:{n} {target} (no anchor)")
        self.assertEqual(bad, [])

    def test_shipped_pages_stay_in_the_zip(self):
        """The release zip holds the obsidian-edition folder alone, less what its .gitattributes marks
        export-ignore (the developer pages, tests/, docs/viewer.png, docs/developers, .gitattributes, .gitignore, the quest
        table's drafting tool, the outfits page's picture tool, class outfit galleries, the staging folder of the Grey Isles, and the notes and trial script of the maps): the shipped pages' relative
        links never leave it (what is outside goes by its GitHub address), and the GitHub links to
        files of the repository name files that are there. A developer page (DEVELOPMENT*.md) is
        left out of the zip, so a shipped page links to it by its GitHub address too, never
        relatively (the manual sends that address to the release's tag)."""
        self.assertEqual(export_ignored(), ["/DEVELOPMENT*.md", "/tests", "docs/viewer.png", "/docs/developers", "/.gitattributes",
                                            "/.gitignore", "/dsloader/questdraft.py", "/dsloader/docoutfits.py",
                                            "/docs/class-outfits", "/grey-isles", "/areas/sl/README.md",
                                            "/areas/sl/DRAJ.md", "/areas/sl/trial.py"])
        bad = []
        base = re.compile(r"https://github\.com/daaki85/darksun-obsidian-edition/blob/(?:main|obsidian-edition|v[0-9.]+)/")
        pages = glob.glob(os.path.join(HERE, "*.md")) + glob.glob(os.path.join(HERE, "docs", "**", "*.md"), recursive=True)
        for path in pages:
            if not ships(path):
                continue
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    for target in re.findall(r"\]\(([^)\s]+)\)", line):
                        rel = os.path.relpath(path, REPO)
                        github = base.match(target)
                        if github:
                            name = target[github.end():].partition("#")[0]
                            if name and not os.path.exists(os.path.join(REPO, name)):
                                bad.append(f"{rel}:{n} {target} (no such file in the repository)")
                        elif not target.startswith(("http", "mailto", "#")):
                            dest = os.path.normpath(os.path.join(os.path.dirname(path), target.partition("#")[0]))
                            if not dest.startswith(HERE + os.sep) and dest != HERE:
                                bad.append(f"{rel}:{n} {target} (outside the zip)")
                            elif not ships(dest):
                                bad.append(f"{rel}:{n} {target} (left out of the zip)")
        self.assertEqual(bad, [])

    def test_every_page_of_the_repository(self):
        """Every Markdown page of the repository (the reports, the play-test guide and its logs, the
        release notes, the development pages too), outside code: a relative link names a file that's there
        and an anchor its page has; a link to this repository on GitHub at obsidian-edition, the branch the
        work is on, names a file and an anchor there; and none goes to main, which lags obsidian-edition
        until a release, so a page or anchor added since is a 404 or a miss on GitHub (the owner found two,
        2026-11-29). A link to a release's tag (blob/vX) is that release's and isn't checked."""
        github = re.compile(r"https://github\.com/daaki85/darksun-obsidian-edition/(?:blob|tree)/([^/]+)/([^#]*)(?:#(.*))?$")
        found, bad = {}, []

        def has_anchor(dest, frag):
            if dest not in found:
                found[dest] = anchors(dest)
            # (GitHub keeps a heading's underscores; slug() drops them with the emphasis marks)
            return frag in found[dest] or frag.replace("_", "") in found[dest]

        for root, dirs, files in os.walk(REPO):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("manual", "node_modules")]
            for name in files:
                if not name.endswith(".md"):
                    continue
                path = os.path.join(root, name)
                rel = os.path.relpath(path, REPO)
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                text = re.sub(r"^```.*?^```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.M | re.S)
                for n, line in enumerate(text.split("\n"), 1):
                    line = re.sub(r"`[^`]*`", "", line)
                    for target in re.findall(r"\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)", line):
                        m = github.match(target)
                        if m:
                            ref, file, frag = m.group(1), m.group(2).rstrip("/"), m.group(3)
                            if ref == "main":
                                bad.append(f"{rel}:{n} {target} (main lags: link obsidian-edition, or relatively)")
                            elif ref == "obsidian-edition":
                                dest = os.path.join(REPO, file)
                                if not os.path.exists(dest):
                                    bad.append(f"{rel}:{n} {target} (no such file)")
                                elif frag and dest.endswith(".md") and not has_anchor(dest, frag):
                                    bad.append(f"{rel}:{n} {target} (no anchor)")
                            continue
                        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                            continue
                        file, _, frag = target.partition("#")
                        if file.startswith("/"):  # (a path on one machine: GitHub has no such page)
                            bad.append(f"{rel}:{n} {target} (an absolute path)")
                            continue
                        dest = os.path.normpath(os.path.join(root, file)) if file else path
                        if not os.path.exists(dest):
                            bad.append(f"{rel}:{n} {target} (no file)")
                        elif frag and dest.endswith(".md") and not has_anchor(dest, frag):
                            bad.append(f"{rel}:{n} {target} (no anchor)")
        self.assertEqual(bad, [])

    def test_links_to_the_online_manual_land(self):
        """Every link to the online manual (daaki85.github.io/darksun-obsidian-edition/...), in the
        Markdown pages and in the made pages (the root's patch-notes.html, which a player opens from the
        release page or the zip, and the manual's), names a file the Pages workflow publishes, in its
        layout (the repository's: index.html and patch-notes.html at the top, the manual in
        obsidian-edition/manual/, its pictures in obsidian-edition/docs/), and an id that page has
        (Codex's follow-up audit, 3: 128 links went to features.html#... at the top, where nothing is).
        The release notes of releases made are left as published: the workflow's pages at the top
        catch those."""
        site = "https://daaki85.github.io/darksun-obsidian-edition/"
        published = ("index.html", "patch-notes.html", "obsidian-edition/manual/", "obsidian-edition/docs/")
        ids: dict = {}
        bad = []
        sources = [os.path.join(REPO, "patch-notes.html"), os.path.join(REPO, "PATCH-NOTES.md"),
                   os.path.join(REPO, "README.md")]
        sources += glob.glob(os.path.join(HERE, "manual", "*.html")) + glob.glob(os.path.join(HERE, "*.md"))
        for path in sources:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for target in set(re.findall(re.escape(site) + r"[^\s\"'<>)]*", text)):
                name, _, frag = target[len(site):].partition("#")
                if name == "" or name.endswith("/"):
                    name += "index.html"
                rel = os.path.relpath(path, REPO)
                if not name.startswith(published) or not os.path.isfile(os.path.join(REPO, name)):
                    bad.append(f"{rel}: {target} (not a page the site publishes)")
                    continue
                if frag and name.endswith(".html"):
                    if name not in ids:
                        with open(os.path.join(REPO, name), encoding="utf-8") as f:
                            ids[name] = set(re.findall(r'\bid="([^"]+)"', f.read()))
                    if frag not in ids[name]:
                        bad.append(f"{rel}: {target} (no such part of the page)")
        self.assertEqual(sorted(bad), [])

    def test_readme_links_how_it_works(self):
        """The development pages on how each part works (DEVELOPMENT-INTERNALS, -SCREENS, -RULES,
        -CHARACTERS, -KITS, -CONTENT and -GRAPHICS)
        name sections of the README, the Loader's page, the features page and the pages split from it (items,
        kits, the game's bugs, how the game works) by their headings; the developer index links to the explanation of
        each such section (the players' pages keep no such links, Codex's review, issue #2058), or the page does."""
        explained = {}
        for page in ("DEVELOPMENT-INTERNALS.md", "DEVELOPMENT-SCREENS.md", "DEVELOPMENT-RULES.md",
                     "DEVELOPMENT-CHARACTERS.md", "DEVELOPMENT-KITS.md", "DEVELOPMENT-CONTENT.md",
                     "DEVELOPMENT-GRAPHICS.md"):
            with open(os.path.join(HERE, page), encoding="utf-8") as f:
                for h in re.findall(r"^## (.+)$", f.read(), re.M):
                    if h != "Contents":
                        explained[h] = f"{page}#{slug(h)}"
        explained["Kits"] = "DEVELOPMENT-KITS.md"  # (the characters page's "Kits" is a stub: the kits have their own page)
        self.assertGreater(len(explained), 60)
        # The complete feature-to-developer mapping now lives in the developer guide.
        with open(os.path.join(HERE, "DEVELOPMENT.md"), encoding="utf-8") as f:
            notes = f.read().split("### Feature notes\n")[1].split("\n## ")[0]
        links = re.findall(r"^- \[(.+)\]\((DEVELOPMENT[^)]+)\)", notes, re.M)
        self.assertGreaterEqual(len(set(links)), 106)
        features = anchors(os.path.join(HERE, "FEATURES.md"))  # (a row of its tables each)
        for heading, target in links:
            self.assertIn(slug(heading), features)
        named = {slug(heading) for heading, _ in links}
        with open(os.path.join(HERE, "FEATURES.md"), encoding="utf-8") as f:
            rows = re.findall(r'^\| ((?:<a id="[^"]+"></a>)+)\*\*(.+?)\*\*', f.read(), re.M)
        unexplained = [name for ids, name in rows if not named & set(re.findall(r'id="([^"]+)"', ids))]
        self.assertEqual(unexplained, [], "these features need a line in DEVELOPMENT.md's Feature notes")
        with open(os.path.join(HERE, "FEATURES.md"), encoding="utf-8") as f:
            self.assertNotIn("DEVELOPMENT", f.read())

        def foot(page):  # (its last line: "How the mod does it, for developers: ...")
            with open(os.path.join(HERE, page), encoding="utf-8") as f:
                return f.read().rstrip().split("\n")[-1]

        missing = [heading for page in ("README.md", "FIRST-EVENING.md", "ENGINES.md", "RECOMPILED.md", "LOADER.md", "SAVES.md", "ITEMS.md", "ITEMS-RAVAGER.md", "KITS.md", "RAVAGER.md",
                                        "PEOPLE.md", "GAME-BUGS.md", "HOW-THE-GAME-WORKS.md")
                   for heading, body in sections(os.path.join(HERE, page))
                   if heading in explained and explained[heading] not in body
                   and f"{explained[heading]})" not in foot(page) and f"{explained[heading]})" not in notes]
        missing += [heading for heading in explained
                    if slug(heading) in features and (heading, explained[heading]) not in links]
        self.assertEqual(missing, [])


class ModuleMapTests(unittest.TestCase):
    def test_every_module_has_its_row(self):
        """idlewhole.py had none from 26 December 2026 until the docs review of the 27th."""
        with open(os.path.join(HERE, "DEVELOPMENT-MODULES.md"), encoding="utf-8") as f:
            rows = "".join(line.split("|")[1] for line in f if line.startswith("|"))
        modules = {os.path.basename(p) for p in glob.glob(os.path.join(HERE, "dsloader", "*.py"))}
        self.assertEqual(sorted(m for m in modules if f"`{m}`" not in rows), [])


if __name__ == "__main__":
    unittest.main()
