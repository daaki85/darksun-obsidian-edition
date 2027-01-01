"""The text of the wide character creation's information panel (Dark Sun Recompiled), read from
the manual itself so the two never differ: each class's line and "How it plays" from
CHARACTERS.md's class sections, each kit's description from its "Kits." paragraphs and the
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
    limits wield          what a sphere means for its weapons: "wield" (the sphere's list binds
                          it: a cleric, a Seeker, a Grove Warden), or a rule of its own
    end
    race 5                a race (game.RACE_NAMES), shown before a class is chosen: title, text,
                          scores (its changes), notes, classes (those it may take)
    sphere 3              a priest's sphere, in the creation screen's order (1 air, 2 earth,
                          3 fire, 4 water): title, text, wield (what it may wield)
    multi 3,8             a combination of classes, shown when several and no kit are chosen:
                          title, text (what it gives), uses (what it may use), need, limits
    discipline 1          a psionic discipline (1 psychokinesis, 2 psychometabolism, 3 telepathy):
                          title, text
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


def entries(characters: Optional[str] = None, kits_md: Optional[str] = None) -> List[Tuple[str, Dict[str, str]]]:
    """[(key, {title, text, need, gives, costs}), ...] for every creation class and every kit."""
    with open(characters or os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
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
            "title": name, "text": plain(plays[len("**How it plays.**"):]),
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


def _named(lines: List[str], names) -> Dict[str, str]:
    """The paragraphs "*Name.* text" under LINES for each of NAMES (any case), by NAME."""
    out = {}
    for p in _paragraphs(lines):
        m = re.match(r"\*([^*]+)\.\* (.*)", p)
        if m and m.group(1).lower() in names:
            out[m.group(1).lower()] = plain(m.group(2))
    missing = [n for n in names if n not in out]
    if missing:
        raise ValueError("no paragraph for %s in the manual" % ", ".join(missing))
    return out


def races(characters: Optional[str] = None) -> List[Tuple[str, Dict[str, str]]]:
    """Each race (shown before a class is chosen): its paragraph, score changes, notes and the
    classes it may take, from CHARACTERS.md's Races section."""
    with open(characters or os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
        g = f.read().splitlines()
    body = _section(g, "### Races")
    names = [n for _, n in sorted(game.RACE_NAMES.items())]
    text = _named(body, names)
    header = "| Race | STR | DEX | CON | INT | WIS | CHA | Notes |"
    abilities = header.strip("|").split("|")[1:7]
    scores = {row[0].lower(): row for row in _table(body, header)}
    classes = _table(body, "| Race | Cleric |")
    class_names = [c.strip() for c in "| Race | Cleric | Druid | Fighter | Gladiator | Preserver | Psionicist | Ranger | Thief |".strip("|").split("|")[1:]]
    allowed = {row[0].lower(): [n for n, mark in zip(class_names, row[1:]) if mark] for row in classes}
    out: List[Tuple[str, Dict[str, str]]] = []
    for n, name in sorted(game.RACE_NAMES.items()):
        row = scores[name]
        changes = ", ".join("%s %s" % (a.strip(), plain(v)) for a, v in zip(abilities, row[1:7]) if v)
        out.append(("race %d" % n, {
            "title": name.capitalize() if name != "thri-kreen" else "Thri-kreen",
            "text": text[name], "scores": changes or "none",
            "notes": plain(re.sub(r" \((below|[^()]*\]\([^)]*\))\)", "", row[7])),
            "classes": ", ".join(allowed[name]) + ("" if len(allowed[name]) < 8 or name == "human" else " (every one)")}))
    return out


def _weapons(wield: str) -> str:
    """The weapons table's "may wield" cell as words on their own: a list of materials ("stone,
    obsidian, metal, wood") becomes "Weapons made of stone, obsidian, metal or wood"."""
    if "weapon" in wield:  # ("missile and thrown weapons, daggers, cahulaks")
        head, _, last = wield.rpartition(", ")
        words = head + " and " + last if head else wield
        return words[0].upper() + words[1:]
    parts = [p.strip() for p in wield.split(",")]
    if len(parts) > 1:
        return "Weapons made of %s or %s" % (", ".join(parts[:-1]), parts[-1])
    return "Weapons made of %s" % parts[0]


def spheres_and_disciplines(characters: Optional[str] = None,
                            guide: Optional[str] = None) -> List[Tuple[str, Dict[str, str]]]:
    """The priests' spheres (a short description, what each may wield) and the psionic disciplines
    (a short description), from CHARACTERS.md's Cleric section and its weapons by sphere, and
    PLAYER-GUIDE.md's Psionics section."""
    with open(characters or os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
        g = f.read().splitlines()
    with open(guide or os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
        rules = f.read().splitlines()
    out: List[Tuple[str, Dict[str, str]]] = []
    cleric = _section(g, "### Cleric")
    wield = {row[0].lower(): row[1] for row in _table(cleric, "| Sphere | May wield |")}
    about = _named(cleric, game.SPHERE_NAMES)
    for n, sphere in enumerate(game.SPHERE_NAMES, 1):
        out.append(("sphere %d" % n, {"title": "Sphere of " + sphere, "text": about[sphere],
                                      "wield": _weapons(plain(wield[sphere]))}))
    psionics = _section(rules, "## Psionics")
    fields = _named(psionics, DISCIPLINES)
    for n, discipline in enumerate(DISCIPLINES, 1):
        out.append(("discipline %d" % n, {"title": discipline.capitalize(), "text": fields[discipline]}))
    return out


# Whom a sphere's weapons bind (the manual's "what each class may use"): a cleric, whatever its
# other classes, and a Seeker or a Grove Warden; the Battle Dancer has its own short list.
SPHERE_BOUND_KITS = ("Seeker", "Grove Warden")
OWN_LIST = {"Battle Dancer": "Long swords and bows only, whatever its sphere"}


def _limits(key: str, title: str) -> Optional[str]:
    """What a sphere means for this class or kit's weapons: "wield" (the sphere's list), a rule of
    its own, or None (its sphere doesn't limit them)."""
    if title in OWN_LIST:
        return OWN_LIST[title]
    if title in SPHERE_BOUND_KITS:
        return "wield"
    parts = key.split()
    classes = parts[2] if parts[0] == "kit" else parts[1]  # ("kit RACE CLASSES N", "multi CLASSES")
    return "wield" if "1" in classes.split(",") else None


SCORES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
# What a class brings to a combination (the panel's "What you get"); a thief's skills have a ranger's hiding in them
BRINGS = {"cleric": "a cleric's spells of its sphere", "druid": "a druid's spells",
          "fighter": "a fighter's THAC0 and weapon specs", "preserver": "a preserver's spells",
          "psionicist": "a psionicist's powers", "thief": "a thief's skills and backstab",
          "ranger": "a ranger's THAC0, weapon expertise, hiding and skill with two weapons"}
RANGER_THIEF = "a ranger's THAC0, weapon expertise and skill with two weapons"


def brings(classes: List[str]) -> str:
    """What a combination of CLASSES (their names, lower case) gives: each class's abilities, as one sentence."""
    text = "; ".join(RANGER_THIEF if c == "ranger" and "thief" in classes else BRINGS[c] for c in classes)
    return text[0].upper() + text[1:] + "."


def multiclasses(characters: Optional[str] = None) -> List[Tuple[str, Dict[str, str]]]:
    """[("multi 3,8", {title, text, uses, need}), ...]: each combination of classes, from CHARACTERS.md's
    table of them, "More than one class" (the panel's subject when several classes and no kit are
    chosen); its text is what each class BRINGS, its needs every class's prime scores and the races
    it is open to."""
    with open(characters or os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
        g = f.read().splitlines()
    number = {name.lower(): cls for cls, name in game.CREATION_CLASS_NAMES.items()}
    primes = {cls: plain(next(p for p in _paragraphs(_section(g, "### " + name))
                              if p.startswith("*") and "\u00b7" in p).strip("*").split("\u00b7")[1])
              for cls, name in game.CREATION_CLASS_NAMES.items()}
    out = []
    for title, uses, races in _table(g, "| Classes | What it may use |"):
        names = title.split("/")
        classes = sorted(number[c] for c in names)
        scores = [sc for sc in SCORES if any(sc in primes[c] for c in classes)]
        out.append(("multi " + ",".join(str(c) for c in classes), {
            "title": "/".join(n.capitalize() for n in names),
            "text": brings(names), "uses": plain(uses), "need": plain(", ".join(scores) + "; " + races)}))
    return out


FIELDS = ("title", "text", "need", "gives", "costs", "scores", "notes", "classes", "wield", "limits",
          "about", "uses")


def index() -> str:
    lines = ["DSC1"]
    for key, fields in entries() + races() + multiclasses() + spheres_and_disciplines():
        lines.append(key)
        if key.startswith(("class ", "kit ", "multi ")) and _limits(key, fields["title"]):
            fields = dict(fields, limits=_limits(key, fields["title"]))
        for field in FIELDS:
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
