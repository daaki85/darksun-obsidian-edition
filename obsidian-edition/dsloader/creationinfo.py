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
    sphere 1 3            a priest's sphere: the game (1 Shattered Lands, 2 Wake of the Ravager,
                          whose spells differ), then the creation screen's order (1 air, 2 earth,
                          3 fire, 4 water): title, wield (what it may wield), spells (its own)
    discipline 1          a psionic discipline (1 psychokinesis, 2 psychometabolism, 3 telepathy):
                          title, text, powers (each with its PSP to use)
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


ORDINAL = {1: "1st", 2: "2nd", 3: "3rd"}
DISCIPLINES = ("psychokinesis", "psychometabolism", "telepathy")  # the creation screen's order


def _table(lines: List[str], header: str, which: int = 0) -> List[List[str]]:
    """The rows (their cells) of the WHICHth table whose header row starts HEADER; ValueError if the
    manual has no such table (write() then leaves the panel out)."""
    starts = [i for i, line in enumerate(lines) if line.startswith(header)]
    if len(starts) <= which:
        raise ValueError("no table %d headed %r in the manual" % (which + 1, header))
    start = starts[which]
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return out


def spheres_and_disciplines(guide: Optional[str] = None) -> List[Tuple[str, Dict[str, str]]]:
    """The priests' spheres (what each may wield, its own spells) and the psionic disciplines (their
    powers), from PLAYER-GUIDE.md's cleric weapons table, spell lists and psionics table."""
    with open(guide or os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
        g = f.read().splitlines()
    out: List[Tuple[str, Dict[str, str]]] = []
    wield = {row[0].lower(): row[1] for row in _table(g, "| Sphere | May wield |")}
    for g_n in (1, 2):  # Shattered Lands' own spells, then Wake of the Ravager's
        own = _table(g, "| Level | Air | Earth | Fire | Water |", g_n - 1)
        for n, sphere in enumerate(game.SPHERE_NAMES, 1):
            spells = ["%s: %s" % (ORDINAL.get(int(row[0]), row[0] + "th"), row[n])
                      for row in own if row[n]]
            out.append(("sphere %d %d" % (g_n, n), {
                "title": "Sphere of " + sphere, "wield": plain(wield[sphere]),
                "spells": plain("; ".join(spells))}))
    plays = next(p for p in _paragraphs(_section(g, "### Psionicist"))
                 if p.startswith("**How it plays.**"))
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", plain(plays[len("**How it plays.**"):]))
    text = next(t for t in sentences if t.startswith("Every new character"))
    text = re.sub(r" \(features\)", "", text)
    rows = _table(g, "| Power | Discipline |")
    for n, discipline in enumerate(DISCIPLINES, 1):
        powers = ["%s (%s)" % (re.sub(r" \((attack|defence)\)", "", row[0]), row[2])
                  for row in rows if row[1] == discipline]
        out.append(("discipline %d" % n, {"title": discipline.capitalize(), "text": text,
                                          "powers": plain(", ".join(powers))}))
    return out


def index() -> str:
    lines = ["DSC1"]
    for key, fields in entries() + spheres_and_disciplines():
        lines.append(key)
        for field in ("title", "text", "need", "gives", "costs", "wield", "spells", "powers"):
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
    except (OSError, ValueError, KeyError, IndexError, StopIteration):
        return False
