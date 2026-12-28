"""Spells of its own for a creature of the area editor's maps: an actor's `spells`, the numbers of up to seven
spells in Shattered Lands and fifteen in Wake of the Ravager, the mod's own among them.

The games' creatures cast from a few lists in the program (areapowers), one picked by the character sheet's
spell set. Such an actor's sheet gets a spell set past the program's, which the helpers look up in a table of
their own (dos/dsclog.asm's and dsclog2.asm's OWN SPELLS): the spells, how much the computer likes each, and
which it casts on itself. A set's number is kept from start to start (areanumbers), as a save holds the sheet.
The table travels in the installed maps' marker, beside the lights (arealights), and Table writes it."""
import struct
from typing import NamedTuple

from . import areanumbers, areapowers, dataitems, game, ravhigh, ravspells, tables

PLACE = 5  # where in an area's row of the marker the casters are, after the lights
FIRST, LAST = {"sl": 10, "wotr": 13}, {"sl": 127, "wotr": 126}  # the sheet's numbers past the program's own lists
MOST = {"sl": 7, "wotr": 15}  # the spells of a list
ROWS = 32  # the helpers' CT_ROWS: the lists of all the installed maps together
# A spell's kind: cast at the party, at one of them it can touch, on itself when hurt, or on itself for the effect of that number.
ATTACK, TOUCH, HEAL = 0, 0xFE, 0xFF
LEAST_INT = 10  # a creature with less never thinks of a spell (SL 57AA2h, Wake 5BDF0h)

# A spell's record: its range, whom it takes, the effect it puts on, its damage's kinds.
RANGE, TARGET, EFFECT, DAMAGE = 1, 0x0C, 0x19, 0x1A
AT_ARMS_LENGTH = b"\xfe\xff"
WALL, FRIEND, SELF = 2, 3, 7
HELPFUL, HARMFUL = 5, (4, 6, 8, 0x0E, 0x10, 0x12)  # the record's first byte

# The healing spells and how much a hurt creature likes them. The computer never healed itself.
HEALS = {"sl": {71: 30, 112: 45, 127: 60}, "wotr": {117: 30, 170: 45, 194: 60, 210: 80}}
# Spells that do nothing for a creature in a fight (Detect Invisibility, Hold Undead, Dispel Magic, Dismissal...), or that would
# hide it from the player.
LEFT_OUT = {"sl": {13, 17, 26, 31, 46, 60, 74, 84, 98, 110}, "wotr": {13, 17, 26, 31, 44, 60, 120, 125, 133, 150, 168}}
# The mod's spells: (the weight, the kind). Weights are on the game's scale (Magic Missile 40, Fireball 63).
# Friends and Restore Youth do nothing for a creature, Heartseeker needs a bow in hand, Water of Life heals
# another, Laeral's Invisible Blade is a summons, Mislead a thief's, and Immunity to Undeath wards whoever stands near, foes too.
OWN = {"sl": {game.GRACE_SPELL: (20, game.GRACE_EFFECT), game.CLAW_SPELL: (15, game.CLAW_EFFECT), game.FOG_SPELL: (30, ATTACK),
              game.REFLECT_SPELL: (30, game.MIRROR_EFFECT), game.SPOOK_SPELL: (25, ATTACK), game.HARM_SPELL: (60, TOUCH),
              game.HEAL_SPELL: (80, HEAL),
              game.BLADE_SPELL: (50, ATTACK), game.THORNS_SPELL: (45, ATTACK), game.SUNSTROKE_SPELL: (50, ATTACK),
              game.SEEDS_SPELL: (55, ATTACK), game.WHIRLWIND_SPELL: (45, ATTACK)},
       "wotr": {ravspells.GRACE: (20, ravspells.GRACE_EFFECT), ravspells.CLAW: (15, ravspells.CLAW_EFFECT),
                ravspells.FOG: (30, ATTACK), ravspells.REFLECT: (30, 46), ravspells.SPOOK: (25, ATTACK),
                ravspells.WHIRLWIND: (45, ATTACK), ravhigh.LIGHTNING_STORM: (65, ATTACK), ravhigh.SUNSTRIKE: (65, ATTACK),
                ravhigh.TEMPEST: (75, ATTACK), ravhigh.VOLCANIC_CIRCLE: (70, ATTACK), ravhigh.SUNBURST: (45, ATTACK),
                ravhigh.MYSTIC_SHIELD: (40, 55), ravhigh.IRON_BODY: (40, ravhigh.IRON_EFFECT)}}
NAMES = {"sl": {**game.NEW_SPELLS, **game.PRIEST6_SPELLS},
         "wotr": {**ravspells.SPELLS, ravspells.WHIRLWIND: "Whirlwind", **ravhigh.SPELLS}}
LEVELS = {"sl": game.NEW_SPELL_LEVELS, "wotr": {**ravspells.LEVELS, **ravhigh.LEVELS}}  # (a priest's not in it are 6th)
# The sequel's strong spells: on its creatures' lists, but with no weight, so none is ever cast.
WEIGHTS = {"sl": {}, "wotr": {69: 60, 84: 60, 90: 60, 93: 50, 105: 70, 208: 50, 209: 55, 211: 60, 213: 50, 214: 45, 222: 60}}


TSR_CASTS_OFF, RAV_CASTS_OFF = 1904, 2144  # the helpers' headers: OWN_CASTS' offset in the tail
HEADER = {"sl": TSR_CASTS_OFF, "wotr": RAV_CASTS_OFF}
TAIL_SEG = 1834
MARK = b"CASTS"  # right before OWN_CASTS in DSCLOG's tail (DSCLOG2's header says how long it is)


class Spell(NamedTuple):
    name: str
    book: str  # "wizard" or "priest"
    level: int
    weight: int
    kind: int


def choices(stock):
    """{number: Spell} a creature of STOCK's game can be given, read from its own files."""
    wake = stock.game == "wotr"
    data = stock.files["DSUN.EXE"].read_bytes()
    header = struct.unpack_from("<H", data, 8)[0] * 16

    def selector(n):
        return header + 16 * struct.unpack_from("<H", data, (0x4B080 if wake else 0x46770) + n)[0]
    weights = selector(0x310 if wake else 0x2E8)
    ds, rows = header + 0x47E0 * 16, selector(0x408) + game.SPELL_LEVELS_OFF
    books = {}
    for n in range(1, 235 if wake else 138):
        if not wake:
            level, mask = data[rows + 7 * n:rows + 7 * n + 2]
            books[n] = "wizard" if n < 69 else "priest", level
    if wake:  # (DS:655h and 660h: each level's first spell, a wizard's and a priest's)
        for book, at in (("wizard", 0x655), ("priest", 0x660)):
            for level in range(1, 11 if book == "wizard" else 8):
                for n in range(data[ds + at + level], data[ds + at + level + 1]):
                    books[n] = book, level
    out = {}
    for n, (book, level) in sorted(books.items()):
        if not wake:
            record = data[header + 0x3CB4 * 16 + 0x30 + n * 32:][:32]
        else:
            record = stock.resources.get(("DATA", n), bytes(32))
        weight = WEIGHTS[stock.game].get(n) or struct.unpack_from("b", data, weights + n)[0]
        kind = ATTACK
        if n in HEALS[stock.game]:
            weight, kind = HEALS[stock.game][n], HEAL
        elif record[0] == HELPFUL:
            kind = record[EFFECT]
            if record[TARGET] not in (FRIEND, SELF) or not 0 < kind < 0x80:
                continue
        elif record[0] not in HARMFUL and not (record[TARGET] == WALL and any(record[DAMAGE:DAMAGE + 2])):
            continue  # (a summons, a cloud that only hides: the computer aims by the harm done)
        if kind == ATTACK and record[RANGE:RANGE + 2] == AT_ARMS_LENGTH:
            kind = TOUCH
        if weight > 0 and n not in LEFT_OUT[stock.game]:
            out[n] = Spell(areapowers.spell_name(stock, n), book, level, weight, kind)
    for n, (weight, kind) in OWN[stock.game].items():
        level = LEVELS[stock.game].get(n)
        out[n] = Spell(NAMES[stock.game][n], "wizard" if level else "priest", level or game.PRIEST6_LEVEL, weight, kind)
    return out


def check(actor):
    """The actor's own spells, [] for none. ValueError for a list no creature can have."""
    spells = actor.get("spells", [])
    if not isinstance(spells, list) or not all(type(n) is int for n in spells):
        raise ValueError("Give a creature's spells as a list of whole numbers")
    if spells and "mood" not in actor:
        raise ValueError("Only a creature can cast spells")
    if len(set(spells)) != len(spells):
        raise ValueError("Give a creature each spell once")
    if spells and "spell set" in actor.get("sheet", {}):
        raise ValueError("Choose a stock spell set or spells of its own, not both")
    return spells


def changed(actor):
    """The changes to an actor's character sheet. Spells of its own take the place of a stock creature's list, so
    its classes needn't suit that list."""
    changes = actor.get("sheet", {})
    return {**changes, "spell set": 0} if actor.get("spells") else changes


def rows(stock, spells):
    """A list as the marker keeps it: [spell, weight, kind] for each of SPELLS."""
    known = choices(stock)
    if len(spells) > MOST[stock.game]:
        raise ValueError(f"A creature here can have {MOST[stock.game]} spells of its own at most")
    for n in spells:
        if n not in known:
            raise ValueError(f"Spell {n} is not one a creature can cast in this game")
    return [[n, known[n].weight, known[n].kind] for n in spells]


def names(stock, spells):
    known = choices(stock)
    return [known[n].name if n in known else f"spell {n}" for n in spells]


def had(kept):
    """{spell set: the spells it was last built with}, from a map's kept numbers: "42: 8,200,12,71" beside the creatures'."""
    return {n: tuple(map(int, name.partition(": ")[2].split(","))) for name, n in kept.items() if name.startswith(f"{n}: ")}


def spell_sets(game_name, numbers, actors):
    """{part: its spell set} for ACTORS, (an actor, its part) each, those with spells of their own. A save holds the sheet
    with its set, so each creature keeps its number for good, whatever is done to the others (#1535, #1552): the number
    is kept under every creature that has it. New creatures with the same spells share one. Where creatures that shared a
    number no longer have the same spells, it stays with those whose spells it had. The numbers of creatures no longer on
    the map are given again only when there is no other left."""
    kept, wanted = numbers.parts[areanumbers.LIST], {}
    for actor, part in actors:
        if spells := tuple(check(actor)):
            wanted[part] = spells
    before, sets = had(kept), {}
    for part, spells in wanted.items():
        n = kept.get(part)
        if n is not None and n not in numbers.others[areanumbers.LIST] and (n not in sets or before.get(n) == spells):
            sets[n] = spells
    shared = {spells: n for n, spells in reversed(sets.items())}
    for part, spells in wanted.items():
        if sets.get(kept.get(part)) != spells:
            if spells not in shared:
                n = shared[spells] = _unused(game_name, numbers, sets)
                sets[n] = spells
            kept[part] = shared[spells]
    for name in [name for name, n in kept.items() if n in sets and name.startswith(f"{n}: ")]:
        del kept[name]
    kept.update({f"{n}: {','.join(map(str, spells))}": n for n, spells in sets.items()})
    return {part: kept[part] for part in wanted}


def _unused(game_name, numbers, sets):
    first, last = FIRST[game_name], LAST[game_name] + 1
    middle = first if numbers.ships else first + ROWS  # (the maps that ship keep the first ones to themselves)
    kept, others = numbers.parts[areanumbers.LIST], numbers.others[areanumbers.LIST]
    given = others | set(kept.values())
    n = next((n for n in (*range(middle, last), *range(first, middle)) if n not in given), None)
    if n is None:
        n = next((n for n in kept.values() if n not in others and n not in sets), None)
        if n is None:
            raise ValueError("No numbers left for another creature's own spells")
        for name in [name for name, old in kept.items() if old == n]:
            del kept[name]
    return n


def marked(row, casts):
    """An area's row in the marker with CASTS, {spell set: rows}, added. The same row when there are none."""
    if not casts:
        return row
    row = list(row or [None, None])
    row += [[], None, {}][len(row) - 2:]
    return [*row, {str(n): spells for n, spells in sorted(casts.items())}]


def read(row):
    """{spell set: rows} from an area's row in the marker."""
    casts = row[PLACE] if len(row) > PLACE else None
    if not isinstance(casts, dict):
        return {}
    return {int(n): [tuple(map(int, spell)) for spell in spells] for n, spells in casts.items()}


def table(casts, variant, new_spells=True):
    """The helper's OWN_CASTS for CASTS, {spell set: rows}: the mod's spells left out while their switch is off."""
    most, wake = MOST[variant], variant == "wotr"
    out = b""
    for n, spells in sorted(casts.items())[:ROWS]:
        spells = [spell for spell in spells if new_spells or spell[0] not in OWN[variant]][:most]
        ids, weights, kinds = ([spell[i] for spell in spells] for i in range(3))
        pad = most - len(spells)
        if wake:
            out += struct.pack(f"<{most + 2}H", n, *ids, *[0xFFFF] * (pad + 1))
        else:
            out += bytes((n, *ids, *bytes(pad)))
        out += bytes((*weights, *bytes(pad), *kinds, *bytes(pad)))
    size = most * 4 + 4 if wake else most * 3 + 1
    return out.ljust(ROWS * size, b"\0")


class Table:
    """Keeps the helper's OWN_CASTS as the installed maps have it, written when it changes."""

    def __init__(self, variant):
        self.variant = variant
        self._written = None

    def update(self, gd, hdr):
        casts = getattr(gd, "own_casts", None)
        if not isinstance(casts, dict) or not casts and self._written is None:
            return
        data = table(casts, self.variant, bool(gd.rules & game.RULE_NEW_SPELLS))
        if data == self._written:
            return
        seg, = struct.unpack("<H", gd.guest.read(hdr + TAIL_SEG, 2))
        off, = struct.unpack("<H", gd.guest.read(hdr + HEADER[self.variant], 2))
        at = seg * 16 + off
        if self.variant == "sl" and gd.guest.read(at - len(MARK), len(MARK)) != MARK:
            return  # (a helper from before the table)
        if self.variant == "wotr":
            gd.guest.allow([(at, len(data))])
        gd.guest.write(at, data)
        self._written = data


def caster_level(values, wake):
    """The highest spell level a creature with sheet VALUES (areasheet.read) has a slot for, 0 for none. A defiler
    counts as a preserver and a templar as a cleric."""
    slots = tables.rav_slots if wake else tables.slots
    best = 0
    for i in range(1, 4):
        cls = {18: tables.PRESERVER, 19: 1}.get(values[f"class {i}"], values[f"class {i}"])
        for level in range(1, 11):
            if slots(cls, values[f"level {i}"], level):
                best = max(best, level)
    return best


def sheet(stock, actor):
    """An actor's character sheet as it will be (areasheet.read)."""
    from . import areasheet, isles
    ref, wake = actor["at"][2], stock.game == "wotr"
    if isinstance(ref, dict) and "art" in ref:
        chunk = isles.creature(stock, stock.objects, ref, 1)
    else:
        source, n = (stock.other, ref["object"]) if isinstance(ref, dict) else (stock, abs(ref))
        if source.game != stock.game:
            from . import areaart
            borrowed = areaart.Imports(stock, stock.objects)
            chunk = borrowed.objects["RDFF", borrowed.resolve(ref)]
        else:
            chunk = source.objects["RDFF", n]
    records = dataitems.records(chunk)[0]
    areasheet.apply(records, wake, changed(actor), stock)
    return areasheet.read(records, wake)


def warnings(stock, actor):
    """What Check area says of an actor's own spells."""
    try:
        spells = check(actor)
        rows(stock, spells)
    except ValueError as error:
        yield str(error)
        return
    if not spells:
        return
    try:
        values = sheet(stock, actor)
    except (ValueError, OSError, TypeError, IndexError, KeyError, AttributeError):
        return  # (no such creature, or no sheet to go by: said elsewhere if it matters)
    if values["INT"] < LEAST_INT:
        yield f"Warning: a creature needs INT {LEAST_INT} to think of casting. This one has {values['INT']}"
    most, known = caster_level(values, stock.game == "wotr"), choices(stock)
    if not most:
        yield "Warning: this creature has no wizard or priest levels, so it can cast none of its spells"
        return
    high = [known[n].name for n in spells if known[n].level > most]
    if high:
        yield f"Warning: this creature can cast spells of level {most} at most, so not {', '.join(high)}"
