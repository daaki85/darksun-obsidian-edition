"""Every statement of the manual's rule pages in one table, so that none is left out of a review.

    python3 list_rules.py PATH/TO/darksun-obsidian-edition OUT_FOLDER [PAGE ...]

One file for each page (KITS.tsv and so on), a line for each row of a table, point of a list and paragraph: its
number, its line in the .md file, its headings, its text (a table row with its columns named), and empty columns for the answers.
"""
import csv
import pathlib
import re
import sys

PAGES = ["KITS", "CHARACTERS", "WEAPON-SPECS", "MAGIC", "PLAYER-GUIDE", "PLAYING-WITH-THE-MOD", "RAVAGER", "FEATURES", "DICE-LOG"]
ANSWERS = ["who", "from level", "up to", "game", "view", "gain or cost", "proof (file:line)", "verdict", "finding"]


def plain(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return " ".join(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text).replace("**", "").split())


def cells(line):
    return [plain(c) for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def statements(path):
    heads, columns, block, start, fenced = {}, None, [], 0, False
    lines = path.read_text(encoding="utf-8").split("\n")

    def done():
        text = plain(" ".join(block))
        block.clear()
        if text:
            yield start, text
    for number, line in enumerate(lines + [""], 1):
        text = line.strip()
        where = " > ".join(heads[k] for k in sorted(heads))
        if text.startswith("```"):
            fenced = not fenced
        head = None if fenced else re.match(r"(#{1,6}) (.+)", line)
        row = text.startswith("|")
        if not text or head or row or re.match(r"([-*]|\d+\.) ", text):
            for at, said in done():
                yield at, where, said
        if head:
            level = len(head[1])
            heads = {k: v for k, v in heads.items() if k < level}
            if level > 1:
                heads[level] = plain(head[2])
        elif row:
            if set(text) <= set("|-: "):
                continue
            if columns is None:
                columns = cells(line)
            else:
                yield number, where, "; ".join(f"{c}: {v}" if c else v for c, v in zip(columns, cells(line)) if v)
        elif text and not text.startswith("```"):
            if not block:
                start = number
            block.append(text)
        if not row:
            columns = None


def main():
    root, out = pathlib.Path(sys.argv[1]) / "obsidian-edition", pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for page in sys.argv[3:] or PAGES:
        rows = [r for r in statements(root / f"{page}.md") if not r[1].startswith("Contents")]
        with open(out / f"{page}.tsv", "w", encoding="utf-8", newline="") as f:
            table = csv.writer(f, delimiter="\t", lineterminator="\n")
            table.writerow(["number", "line", "heading", "statement"] + ANSWERS)
            table.writerows([f"{page}-{n}", at, where, said] + [""] * len(ANSWERS) for n, (at, where, said) in enumerate(rows, 1))
        print(f"{page}: {len(rows)} statements")


main()
