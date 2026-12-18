"""The ability checks the game's scripts make with their random command rather than the ability
check command (gpl.ABILITY_CHECK): a condition comparing a random number with an ability of the
character acting, as Chahl's "random(19) <= CHA" when asked about his scars (script 181), the
chains a strong character breaks (76) or the secret door an intelligent one spots (69, INT - 10).

DSCLOG's PROBE_SCRIPT_RAND records each random command with the script's position past it
(searches.py); the conditions are found by that position in the scripts the game runs (the
Loader's copy of GPLDATA.GFF), and the dice log says what the roll needed and whether it did it.
"""

import os
import struct
from typing import Dict, List, NamedTuple, Optional, Tuple

from . import gff, gpl
from .files import find_file

ABILITIES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
ABILITY_FIELDS = {23 + n: n for n in range(6)}  # an object's fields 23 to 28: STR to CHA
ACTING = 0x8025  # the object "the character acting" (gpl.FIELD_SPECIAL 25h)
RANDOM = 0x52  # the scripts' random command: 0 to its N, each as likely
PAST = 3  # the position DSCLOG records: the command, its N (the searches' too: searches.SEARCHES)
COMPARISONS = ("==", "!=", ">", "<", ">=", "<=")
_LEVELS = (("or",), ("and",), ("|", "^", "&"), COMPARISONS, ("+", "-"), ("*", "/"))


class Check(NamedTuple):
    script: str  # "GPL 181"
    most: int  # the random command's N
    ability: int  # 0 STR ... 5 CHA
    expr: list  # the condition's tokens (gpl's)


def _tokens(expr) -> Optional[list]:
    return expr[1] if isinstance(expr, tuple) and expr and expr[0] == "expr" else None


def _is_random(t) -> bool:
    return isinstance(t, tuple) and t[0] == "op" and t[1].code == RANDOM


def _ability_of(t) -> Optional[int]:
    if isinstance(t, tuple) and t[0] == "field" and t[1] == ACTING and len(t[2]) == 1:
        return ABILITY_FIELDS.get(t[2][0])
    return None


def find(scripts: Dict[Tuple[str, int], bytes], field_types: bytes) -> Dict[int, Check]:
    """Each condition with one random command and one ability of the character acting, by the
    position DSCLOG records for its random command. A position two scripts share is left out."""
    found: Dict[int, Check] = {}
    shared = set()
    for (ctype, cid), data in sorted(scripts.items()):
        try:
            ops = gpl.decode(data, field_types)
        except (gpl.ScriptError, ValueError, IndexError, KeyError):
            continue
        for op in gpl.walk(ops):
            for arg in op.args:
                tokens = _tokens(arg)
                if not tokens:
                    continue
                rolls = [t for t in tokens if _is_random(t)]
                abilities = {_ability_of(t) for t in tokens} - {None}
                if len(rolls) != 1 or len(abilities) != 1 or not any(t in COMPARISONS for t in tokens):
                    continue
                most = rolls[0][1].args[0]
                if most[0] != "n":
                    continue
                at = rolls[0][1].at + PAST
                if at in found or at in shared:
                    shared.add(at)
                    found.pop(at, None)
                    continue
                found[at] = Check(f"{ctype.strip()} {cid}", most[1], abilities.pop(), tokens)
    # (any other random command at the same position: the position alone tells them apart)
    for (ctype, cid), data in scripts.items():
        try:
            ops = gpl.decode(data, field_types)
        except (gpl.ScriptError, ValueError, IndexError, KeyError):
            continue
        for op in gpl.walk(ops):
            at = op.at + PAST
            if op.code == RANDOM and at in found and found[at].script != f"{ctype.strip()} {cid}":
                del found[at]
    return found


_cache: Dict[str, Tuple[Tuple[int, int], Dict[int, Check]]] = {}


def load(path: str) -> Dict[int, Check]:
    """The checks in the GPLDATA.GFF at PATH, read again whenever the file has changed (the
    Loader writes its copy afresh at each start, with the switches' changes in or out, which
    moves the scripts' code); with no copy there, the game's own. None if it can't be read
    (read again at the next call) or isn't a scripts file (read again once it changes)."""
    if not os.path.exists(path):  # (no copy: the game runs its own scripts, so read those)
        path = game_scripts() or path
    try:
        st = os.stat(path)
        stamp = (st.st_mtime_ns, st.st_size)
    except OSError:
        return {}
    kept = _cache.get(path)
    if kept is not None and kept[0] == stamp:
        return kept[1]
    try:
        with open(path, "rb") as f:
            checks = find(*gpl.load_scripts(f.read()))
    except OSError:
        return {}  # (held a moment: read again at the next roll)
    except (ValueError, KeyError, struct.error, gpl.ScriptError, gff.GffError):
        checks = {}  # (not what it should be: kept by its stamp, not read at every roll, until it changes)
    _cache[path] = (stamp, checks)
    return checks


def evaluate(tokens: list, roll: int, ability: int) -> int:
    """The condition's value with the random command's ROLL and the ability ABILITY."""
    pos = 0

    def term() -> int:
        nonlocal pos
        t = tokens[pos]
        pos += 1
        if t == "(":
            v = level(0)
            pos += 1  # ")"
            return v
        if t == "-":
            return -term()
        if _is_random(t):
            return roll
        if _ability_of(t) is not None:
            return ability
        if isinstance(t, tuple) and t[0] == "n":
            return t[1]
        raise ValueError(f"not a number: {t!r}")

    def level(n: int) -> int:
        nonlocal pos
        if n == len(_LEVELS):
            return term()
        v = level(n + 1)
        while pos < len(tokens) and tokens[pos] in _LEVELS[n]:
            o = tokens[pos]
            pos += 1
            w = level(n + 1)
            v = {"or": lambda: int(bool(v or w)), "and": lambda: int(bool(v and w)), "|": lambda: v | w,
                 "^": lambda: v ^ w, "&": lambda: v & w, "==": lambda: int(v == w), "!=": lambda: int(v != w),
                 ">": lambda: int(v > w), "<": lambda: int(v < w), ">=": lambda: int(v >= w),
                 "<=": lambda: int(v <= w), "+": lambda: v + w, "-": lambda: v - w, "*": lambda: v * w,
                 "/": lambda: int(v / w) if w else 0}[o]()
        return v

    return level(0)


def _bare(tokens: list) -> list:
    while len(tokens) >= 2 and tokens[0] == "(" and tokens[-1] == ")":
        depth = 0
        for i, t in enumerate(tokens):
            depth += (t == "(") - (t == ")")
            if depth == 0 and i < len(tokens) - 1:
                return tokens
        tokens = tokens[1:-1]
    return tokens


def _sides(tokens: list) -> Tuple[list, list]:
    """The condition's two sides, split at its comparison outside brackets."""
    tokens = _bare(tokens)
    depth = 0
    for i, t in enumerate(tokens):
        depth += (t == "(") - (t == ")")
        if depth == 0 and t in COMPARISONS:
            return tokens[:i], tokens[i + 1:]
    return tokens, []


def _text(tokens: list, ability: int, value: int) -> str:
    out = []
    for t in _bare(tokens):
        if _ability_of(t) is not None:
            out.append(f"{ABILITIES[ability]} {value}")
        elif isinstance(t, tuple) and t[0] == "n":
            out.append(str(t[1]))
        elif isinstance(t, str):
            out.append(t)
    return " ".join(out).replace("( ", "(").replace(" )", ")")


def _shift(tokens: list) -> int:
    """What the roll's side adds to the random number ("(random(19)) + 1": 1), so the roll can
    be told as the die it is (1 to 20)."""
    side = _bare(next((s for s in _sides(tokens) if any(_is_random(t) for t in s)), []))
    try:
        return evaluate(side, 0, 0) if side else 0
    except (ValueError, IndexError):
        return 0


def describe(check: Check, roll: int, ability: int, who: str) -> List[str]:
    """The dice log's line: who checked what, the roll as its die, what it needed and the result."""
    # Area talks can require a minimum before the d20 comparison. Keep
    # the minimum in the outcome but describe the die from the second test.
    comparison = _bare(check.expr)
    minimum = ""
    if (len(comparison) > 7 and comparison[0] == "(" and _ability_of(comparison[1]) is not None
            and comparison[2] == ">=" and comparison[3][0] == "n" and comparison[4:6] == [")", "and"]
            and any(_is_random(t) for t in comparison[6:])):
        minimum = f", minimum {comparison[3][1]}"
        comparison = comparison[6:]
    shift = _shift(comparison)
    low, high = shift, check.most + shift
    die = f"d{high}" if low == 1 else f"{low}-{high}"
    # the outcome the ability favours: the condition's value with the best score and the lowest roll
    try:
        good = evaluate(check.expr, 0, 25)
        made = [r + shift for r in range(check.most + 1) if evaluate(check.expr, r, ability) == good]
        success = evaluate(check.expr, roll, ability) == good
    except (ValueError, IndexError, ZeroDivisionError):
        return []
    if not made:
        need = "can't be made"
    elif len(made) == check.most + 1:
        need = "always made"
    elif made == list(range(low, made[-1] + 1)):
        need = f"needs {made[-1]} or less"
    elif made == list(range(made[0], high + 1)):
        need = f"needs {made[0]} or more"
    else:
        need = "needs " + ", ".join(map(str, made))
    side = next((s for s in _sides(comparison) if any(_ability_of(t) is not None for t in s)), [])
    name = ABILITIES[check.ability]
    return [f"{who} {name} check: {die} = {roll + shift}, {need} "
            f"({_text(side, check.ability, ability)}{minimum}) -> {'success' if success else 'failure'}"]


def default_path() -> str:
    from . import launch
    return os.path.join(launch.DOS_DIR, "GPLDATA.GFF")


def game_scripts() -> str:
    """The game's own GPLDATA.GFF ("" if the game folder isn't known)."""
    from . import launch
    try:
        folder = launch.find_game_dir()
        return (find_file(folder, "GPLDATA.GFF") or "") if folder else ""
    except OSError:
        return ""


# Review the game files offline. Keep this separate from find(), which runs
# while playing and needs only the ability checks.
class Slip(NamedTuple):
    script: str
    at: int
    kind: str


def _award(ops, index, by_at, amount):
    """Follow straight-line code and Loader detours to the next award.
    Wake's large awards start by loading a total, then pay in chunks."""
    prior = ops[index - 2] if index > 1 else None
    total = (gpl._number(prior.args[0]) if prior and prior.code == 0x16
             and prior.args[1] == ("var", 5, 0) else None)
    seen = set()
    while index < len(ops) and index not in seen:
        seen.add(index)
        op = ops[index]
        index += 1
        if op.code in (0x15, 0x31):
            break
        if op.code == 0x64:
            index = by_at.get(op.args[0][1], len(ops))
        if op.code == 0x16 and op.args[1] == ("var", 5, 0):
            total = gpl._number(op.args[0])
        if op.code == 0x21:
            paid = gpl._number(op.args[1])
            if total == amount and (paid == 30000 or op.args[1] == ("var", 133, 0)):
                return True
            while paid is not None and index < len(ops) and ops[index].code == 0x21:
                more = gpl._number(ops[index].args[1])
                if more is None or ops[index].args[0] != op.args[0]:
                    break
                paid += more
                index += 1
            return paid == amount
    return False


def slips(scripts, field_types, wake=False, *, include_reviewed=False):
    """Suspicious instructions in either game's GPL and MAS chunks, at original
    command offsets. A decode failure is an error, never a clean result."""
    import re
    awards = re.compile(r"\b(\d[\d,]*)\s*(?:exp(?:erience)?|xp)\b", re.I)
    found = []
    for (kind, number), code in sorted(scripts.items()):
        if kind not in gpl.SCRIPT_TYPES:
            continue
        name = f"{kind.strip()} {number}"
        ops = gpl.decode(code, field_types)
        by_at = {op.at: i for i, op in enumerate(ops)}
        for i, op in enumerate(ops):
            if op.code == 0x18 and i + 2 < len(ops):
                branch, body = ops[i + 1:i + 3]
                if branch.code == 0x3E and branch.args[0] == ("n", body.at):
                    found.append(Slip(name, op.at, "empty"))
                if branch.code in (0x3E, 0x63) and body.code == 0x18 and gpl.encode_op(op) == gpl.encode_op(body):
                    found.append(Slip(name, op.at, "repeat"))
            if op.code == 0x16:
                value, dest = op.args
                tokens = _bare(_tokens(value) or [])
                if len(tokens) == 3 and tokens[1] in ("|", "^", "&") and isinstance(tokens[0], tuple):
                    src = tokens[0]
                    if dest[:2] in (("var", 7), ("var", 2)) and src[:2] == ("var", dest[1] + 128):
                        if src[2] != dest[2] and tokens[1] != "&":
                            found.append(Slip(name, op.at, "source"))
                        if src[2] == dest[2] and tokens[1] == "&":
                            found.append(Slip(name, op.at, "mask"))
            if op.code == 0x4F:
                for line in gpl.strings(op.args):
                    for match in awards.finditer(line):
                        if not _award(ops, i + 1, by_at, int(match[1].replace(",", ""))):
                            found.append(Slip(name, op.at, "xp"))
            for nested in gpl.walk(op):
                if nested.code == RANDOM and any(t in COMPARISONS for t in _tokens(nested.args[0]) or []):
                    found.append(Slip(name, op.at, "random"))
    reviewed = WAKE_REVIEWED if wake else SL_REVIEWED
    return [s for s in found if include_reviewed or s not in reviewed]


SL_REVIEWED = {
    ("GPL 10", 0xA7, "empty"): "Both actor identity arms end immediately. There is no action to recover.",
    ("GPL 28", 0x270, "empty"): "The count of object 14 gates nothing. The following flags stand alone.",
    ("GPL 85", 0x74E, "empty"): "Unused proximity test. The next check has its own target, 1184.",
}
WAKE_REVIEWED = {
    ("GPL 1", 0xE1B, "empty"): "Only the ELSE runs the switch effect while bit 4 is clear.",
    ("GPL 1", 0xEC2, "empty"): "Only the ELSE runs the switch effect while bit 32 is clear.",
    ("GPL 40", 0xF7C, "empty"): "Unused distance check for 139 before the unconditional state read.",
    ("GPL 46", 0x1F6D, "empty"): "Distance to 445 does not gate the separate field 25 read.",
    ("GPL 46", 0x2052, "empty"): "Matching unused distance check before writing field 25.",
    ("GPL 59", 0x279, "empty"): "Neither distance test selects an action before the trigger registration.",
    ("GPL 235", 0x188, "empty"): "Both arms after the spirit's question are blank. Cut dialogue under review.",
    ("GPL 240", 0x780, "empty"): "The sentence already continues with Firegazer in both cases.",
    ("GPL 52", 0x280, "repeat"): "Guard and loop condition. The menu can change local flag 0.",
    ("GPL 242", 0xBF, "repeat"): "Guard and loop condition. The menu can change local flag 10.",
    ("GPL 32", 0xE42, "mask"): "Extract the top three bits of field 25 before dividing by 32.",
    ("GPL 40", 0x447, "mask"): "Same three bits. The divisor on the next line needed repair.",
    ("GPL 48", 0x3BB, "mask"): "Discard the upper bits after inversion before resetting the state to 7.",
    ("GPL 60", 0x2E9, "source"): "Save the complement separately while rerolling the original.",
    ("GPL 128", 0x4D1, "mask"): "Test for common bits in the two local values.",
    **{("GPL 80", at, "repeat"): "Independent coin flips choose among four pairs of coordinates."
       for at in (0x171C, 0x1773, 0x17CA, 0x1821)},
}


# Object operands, by GPL command. A negative number elsewhere could be a
# coordinate, arithmetic, a sentinel or just a string index.
_OBJECT_ARGS = {
    0x08: (0,), 0x1B: (2,), 0x1C: (2,), 0x25: (0,), 0x2F: (1, 2),
    0x39: (1, 2), 0x3C: (2,), 0x41: (0,), 0x5C: (1, 2, 3), 0x5E: (0,),
    **{code: (2,) for code in (0x65, 0x66, 0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E, 0x6F)},
    0x70: (0, 1),
}


def missing_objects(scripts, fields, objects):
    """Wake's absent object numbers and their sites, including request 9
    transformations and field writes via request 49. Direct assignments to
    field zero give existing objects new numbers that need no template."""
    present = {n for kind, n in objects if kind in ("OJFF", "RDFF")}
    sites = {}
    for (kind, n), code in scripts.items():
        if kind not in gpl.SCRIPT_TYPES:
            continue
        for op in gpl.walk(gpl.decode(code, fields)):
            args = op.args
            if op.code in (0x40, 0x16):
                dest, value = args if op.code == 0x40 else reversed(args)
                if dest[0] == "field" and dest[-1] == [0] and value[0] == "n":
                    present.add(-value[1])
            refs = [args[i] for i in _OBJECT_ARGS.get(op.code, ())]
            if op.code == 0x22:
                request = gpl._number(args[0])
                if request in (5, 9, 17, 18, 23, 38, 45, 46, 49):
                    refs.append(args[1])
                if request in (9, 49):
                    refs.extend(child.args[0] for child in gpl.walk(op) if child.code == 0x1E)
            for ref in refs:
                if ref[0] == "n" and ref[1] < 0:
                    sites.setdefault(-ref[1], []).append((kind.strip(), n, op.at))
    return {obj: where for obj, where in sorted(sites.items()) if obj not in present}
