"""Run python3 tools/manual_length.py from the repository root. Only prints advice."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS.parent / "obsidian-edition"))
from dsloader import manual, manualsearch  # noqa: E402

WORD = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*")
BREAK = re.compile(r"\n|[.!?]+[\"'”’)]*(?=\s|$)")
BLOCKS = {"p", "li", "td", "th", "br", "div", "blockquote", "pre"}


class Sections(HTMLParser):
    """Read the introduction and each heading's own text, without the menus or index."""

    def __init__(self):
        super().__init__()
        self.parts = {"": []}
        self.anchor = ""
        self.section_id = ""
        self.reading = False
        self.skip = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "main" or (tag == "div" and attrs.get("class") == "intro"):
            self.reading = True
        elif self.reading:
            if tag == "section":  # The changes page puts the id here.
                self.section_id = attrs.get("id", "")
            elif tag in manualsearch.HEADINGS:
                self.anchor = attrs.get("id", self.section_id)
                self.parts[self.anchor] = []
                self.skip = True
            elif tag in BLOCKS:
                self.parts[self.anchor].append("\n")
                self.skip = tag == "pre"

    def handle_endtag(self, tag):
        if tag in ("main", "header"):
            self.reading = False
        elif self.reading:
            if tag in manualsearch.HEADINGS or tag == "pre":
                self.skip = False
            elif tag in BLOCKS:
                self.parts[self.anchor].append("\n")
            elif tag in ("span", "b"):  # Patch notes labels abut the next word.
                self.parts[self.anchor].append(" ")

    def handle_data(self, data):
        if self.reading and not self.skip:
            self.parts[self.anchor].append(data.replace("\n", " "))


def counts(page, html):
    parser = Sections()
    parser.feed(html)
    for anchor, parts in parser.parts.items():
        lengths = [len(WORD.findall(s)) for s in BREAK.split("".join(parts))]
        words = sum(lengths)
        if anchor or words:
            key = page + ("#" + anchor if anchor else "")
            yield key, words, sum(n > 25 for n in lengths)


def guidelines(lines):
    limits = {}
    for number, line in enumerate(lines, 1):
        if line.strip() and not line.lstrip().startswith("#"):
            try:
                key, value = line.split()
                limits[key] = int(value)
            except ValueError:
                print(f"Skipping invalid guideline on line {number}", file=sys.stderr)
    return limits


def report(rows, limits):
    over, new, long = [], [], []
    for key, words, sentences in rows:
        if key not in limits:
            new.append((words, key))
        elif words > limits[key]:
            over.append((words - limits[key], key))
        if sentences:
            long.append((sentences, key))

    def ranked(items):
        return sorted(items, key=lambda pair: (-pair[0], pair[1]))

    print(f"Over guideline ({len(over)} sections, extra words first)")
    for extra, key in ranked(over):
        print(f"+{extra}  {limits[key] + extra}/{limits[key]}  {key}")
    print(f"\nNo guideline ({len(new)} sections, words)")
    for words, key in ranked(new):
        print(f"{words:5}  {key}")
    print("\nMost sentences over 25 words (top 10)")
    for sentences, key in ranked(long)[:10]:
        print(f"{sentences:5}  {key}")


def main():
    lines = (TOOLS / "manual_guidelines.txt").read_text(encoding="utf-8").splitlines()
    rows = (row for page, *_ in manual.PAGES for row in counts(page, manual.build(page)))
    report(rows, guidelines(lines))


if __name__ == "__main__":
    main()
