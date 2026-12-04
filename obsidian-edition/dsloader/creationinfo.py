"""The text of the wide character creation's information panel (Dark Sun Recompiled), read from
the manual itself so the two never differ: each class's line and "How it plays" from
PLAYER-GUIDE.md's class sections, each kit's description from its "Kits." paragraphs and the
multiclass kits' section, and each kit's gains and costs from KITS.md's tables.

The program shows the entry of the character being made, as its sheet has it: a kit when one is
chosen, else its class (or classes). The index is plain ASCII in the game's letters, one record a
subject:

    DSC1
    class 2               a creation class (game.CREATION_CLASS_NAMES)
    kit 0 2 1             a kit: the race (0 for a one-class kit, else the multiclass group's),
                          the classes, the kit's number (1-3, the sheet's kit byte)
    title Grove Warden
    text ...              the description
    need ...              who may take it
    gives ... / costs ... the kit's gains and costs
    end
"""

import os
import re
from typing import Dict, List, Optional, Tuple

from . import game, kitpages

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# What the game's letters lack, in the panel's ASCII
_PLAIN = {"−": "-", "–": "-", "—": "-", "·": ",", "’": "'", "‘": "'",
          "“": '"', "”": '"', "×": "x", "…": "...", " ": " "}


def plain(text: str) -> str:
    """Markdown to the panel's text: links to their words, no emphasis, ASCII."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("**", "").replace("*", "")
    text = "".join(_PLAIN.get(ch, ch) for ch in text)
    text = re.sub(r"\s+", " ", text).strip()
    return text.encode("ascii", "replace").decode("ascii")


def _paragraphs(lines: List[str]) -> List[str]:
    out, cur = [], []
    for line in lines + [""]:
        if line.strip():
            cur.append(line.strip())
        elif cur:
            out.append(" ".join(cur))
            cur = []
    return out


def _section(lines: List[str], heading: str) -> List[str]:
    """The lines under a heading line, to the next heading of the same or a higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    start = lines.index(heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("#")
                and len(lines[i]) - len(lines[i].lstrip("#")) <= level), len(lines))
    return lines[start:end]


def _sentences(text: str, most: int) -> str:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
    return " ".join(parts[:most])


def _rows(lines: List[str]) -> Dict[str, List[str]]:
    """KITS.md's table rows by kit name: the cells after the name (the first table that names a
    kit, its gains and costs; later tables, as past 13th level, add to it)."""
    rows: Dict[str, List[str]] = {}
    for line in lines:
        m = re.match(r"\| \[([^\]]+)\]\(#[^)]*\) \|(.*)\|\s*$", line)
        if m and m.group(1) not in rows:
            rows[m.group(1)] = [cell.strip() for cell in m.group(2).split("|")]
    return rows


def entries(guide: Optional[str] = None, kits_md: Optional[str] = None) -> List[Tuple[str, Dict[str, str]]]:
    """[(key, {title, text, need, gives, costs}), ...] for every creation class and every kit."""
    with open(guide or os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
        g = f.read().splitlines()
    with open(kits_md or os.path.join(HERE, "KITS.md"), encoding="utf-8") as f:
        rows = _rows(f.read().splitlines())
    out: List[Tuple[str, Dict[str, str]]] = []
    descriptions: Dict[str, str] = {}
    for cls, name in game.CREATION_CLASS_NAMES.items():
        body = _section(g, "### " + name)
        paras = _paragraphs(body)
        line = next(p for p in paras if p.startswith("*") and "·" in p)
        fields = [f.strip() for f in line.strip("*").split("·")]
        need = [f for f in fields[1:] if not f.startswith("XP")]
        plays = next(p for p in paras if p.startswith("**How it plays.**"))
        out.append(("class %d" % cls, {
            "title": name, "text": _sentences(plain(plays[len("**How it plays.**"):]), 3),
            "need": plain("; ".join(need) + "; hit die " + fields[0])}))
        if "**Kits.**" in body:
            for p in _paragraphs(body[body.index("**Kits.**") + 1:]):
                m = re.match(r"\*([^*]+)\.\* (.*)", p)
                if m:
                    descriptions[m.group(1)] = m.group(2)
    for p in _paragraphs(_section(g, "### Multiclass kits")):
        names = re.findall(r"\*([^*]+)\*", p.split("(")[0])
        m = re.match(r"(?:\*[^*]+\*(?: and )?)+ \([^)]*\)\. (.*)", p)
        if names and m:
            for n in names:
                descriptions[n] = m.group(1)
    for group, names in kitpages.KITS.items():
        if group in kitpages.MULTI:
            race, classes = kitpages.MULTI[group]
            key = "kit %d %s" % (race, ",".join(str(c) for c in sorted(classes)))
        else:
            key = "kit 0 %d" % group
        for n, name in enumerate(names, 1):
            cells = rows[name]
            need = cells[0] if group in kitpages.MULTI else game.CREATION_CLASS_NAMES[group]
            out.append(("%s %d" % (key, n), {
                "title": name, "text": _sentences(plain(descriptions[name]), 2), "need": plain(need),
                "gives": plain(cells[-2]), "costs": plain(cells[-1])}))
    return out


def index() -> str:
    lines = ["DSC1"]
    for key, fields in entries():
        lines.append(key)
        for field in ("title", "text", "need", "gives", "costs"):
            if fields.get(field):
                lines.append("%s %s" % (field, fields[field]))
        lines.append("end")
    return "\n".join(lines) + "\n"


def write(path: str) -> bool:
    """The index at PATH (a launch's private folder); False if it couldn't be written (the panel is
    then left out: the board alone)."""
    try:
        with open(path + ".new", "w", encoding="ascii", newline="\n") as f:
            f.write(index())
        os.replace(path + ".new", path)
        return True
    except (OSError, ValueError, KeyError, StopIteration):
        return False
