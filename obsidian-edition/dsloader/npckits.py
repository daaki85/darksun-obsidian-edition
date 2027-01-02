"""Classes, weapon specs and kits for the people of both games (Daaki's pick, 2026-12-31).

The games give nearly everybody a class and a level, and nobody a kit or a weapon spec. The helpers read both from
the attacker's and the target's character sheet, whoever's it is, so bytes in a person's record switch them on.
Here, by object, is who gets what: the Loader's copies of SEGOBJEX.GFF (icons.py) and OBJEX.GFF (ravager.py) are
written with it. The mod's own maps give theirs in the layouts (areasheet.py: "kit" and "specs").

- The wrong sheets: the Rogue Shaman (a fighter with a priest's spells: an air cleric), Wake's Mercenaries and a
  Draxan (class 64, the gladiator's flag in the class's place), Wake's Guard 294 (half an attack a round) and five
  people of Shattered Lands hitting worse than their class and level do.
- A warrior's weapon specs come with the specialist's half an attack more, which the game keeps in the sheet
  (3 at levels 1-6, 4 at 7-12, 5 from 13): the helpers take it off again for a weapon that is none of them. Wake's
  warriors have it already.
- Templars (class 19) take a cleric's kits and defilers (18) a preserver's (kitpages.KIT_CLASS; Daaki's ask).
- **Mastery is the party's and the fighter bosses'** (a Change's `boss`; Daaki's pick, the same day). A fighter's first
  kind goes on to mastery, and a Myrmidon's second (specialize.skill), so no other fighter has a kind there: SL's four
  bytes stay unpacked, with the kinds in the last two places, and Wake's packed ones begin with a kind nobody carries
  (FILLER). Gladiators never have mastery.
- **Fighter or gladiator** goes by the cluebook's words on a person, then by their talk (Daaki's, the same day): the
  pens' keepers are fighters, those who fought in the arena gladiators.
- **Sheets.** People whose records have one word share one sheet, and SL has twelve for a map (ownsheet.py), Wake
  hardly more. So a Change is one sheet with one word (WORDS on) for all its people, with the specs for whatever any of
  them carries, and nobody is on it whom it would change by the way. The pens have ten of the twelve then: that is
  why the half-giant Guards are on Legcrusher's, and Scar's henchmen on the Gladiators', without a kit.
- **Who shares what is worked out from the finished sheets** (_apart): whoever's is no longer that of the others of their
  word gets a word, and so a sheet, to themselves (the Dagolar Guard, who shared the Dag Prisoner's). Where a map has no
  room for that, all start from one person's sheet (a Change's `sheet_of`: the pens' Gladiators and Scar's henchmen).
- **All or nothing**: a record that isn't as expected (another class, a level with other attacks) stays as it was.
- A shield for the Sentinels who had none, plain leather, friendly people though they are (Daaki's exception), and for Legcrusher,
  whose polearm takes one hand, as a half-giant's does. The Slave Hunters lose their darts: a Ravager throws nothing.

In a saved game the people of a map the party has been to stay as they are; the rest come with these.
"""

import struct
from typing import Dict, NamedTuple, Optional, Sequence, Tuple

from . import dataitems, game, kitpages, specialize

FIGHTER, GLADIATOR, AIR_CLERIC = 9, 10, 1
FLAGS = {FIGHTER: 0x20, GLADIATOR: 0x40, AIR_CLERIC: 0x01}  # (the sheet's class flags)
WARRIORS = (FIGHTER, GLADIATOR)
NO_CLASS = 64  # (what three of Wake's gladiators have in place of a class)
FILLER = "chatkcha"  # (a Wake fighter's first kind)
WORDS = -1101  # the first sheet word of these, and down: one a Change
APART = -1201  # ... and of those who can't stay on the sheet they shared (_apart)
SHIELD, DARTS = 4, 153  # item types: SL's leather shield, the mod's darts
SKIP = "npc_kits"  # the name of Wake's part in ravager.objects_fixed's SKIP and DONE
WAKE_SHIELD = 91  # ... and the sequel's plain Shield


class Change(NamedTuple):
    """OBJECTS' people on one sheet of their own: KIT (kitpages.KITS' name), SPECS (specialize.KINDS' names), CLASS and
    LEVEL of their first class in place of theirs, HALVES of attacks a round. SHIELD: those given one; DROP: item types taken."""
    objects: Tuple[int, ...]
    specs: Tuple[str, ...] = ()
    kit: Optional[str] = None
    cls: Optional[int] = None
    level: Optional[int] = None
    halves: Optional[int] = None
    shield: Tuple[int, ...] = ()
    drop: Tuple[int, ...] = ()
    boss: bool = False  # a fighter with mastery, from the first of SPECS (a Myrmidon's second too)
    sheet_of: Optional[int] = None  # whose sheet they all start from, where theirs differ and a map has no room for each


SL: Tuple[Change, ...] = (
    Change((77,), ("dagger",), "Crusader", cls=AIR_CLERIC),  # the Rogue Shaman, with Galefang
    # gladiators, those the cluebook or their own talk calls so
    Change((87, 180), ("cahulaks", "long sword", "axe"), "Twin-blade", cls=GLADIATOR, halves=4),  # Scar, Merzol
    Change((83, 181, 229, 2610, 2611), ("axe", "double spear", "trikal", "great axe"), cls=GLADIATOR,
           halves=3, sheet_of=181),  # the Gladiators, Karas's and the arena's, and Scar's henchmen
    Change((23, 75), ("axe", "long sword"), halves=3),  # Karas, Uskuye
    Change((22,), ("long sword", "cahulaks"), cls=GLADIATOR, halves=4),  # Arant ("an 8th-level gladiator and slave trader")
    Change((74,), ("long sword",), "Arena Champion", cls=GLADIATOR, halves=4),  # Chaya ("a gladiator in Draj's arena")
    Change((110,), ("long sword",), halves=4),  # Chahl
    Change((294,), ("long sword",), halves=4),  # the Village Hero
    Change((2661,), ("two-handed sword",)),  # the arena's half-giant champion
    # fighters whom the game has as gladiators
    Change((293, 326), ("polearm", "club"), "Myrmidon", cls=FIGHTER, shield=(326,)),  # Legcrusher, who trains the pens' monsters,
    # and its half-giant Guards; 3 halves already
    Change((124,), ("long sword",), "Sentinel", cls=FIGHTER, halves=4, boss=True),  # the Elven Leader ("an 8th-level fighter")
    Change((5,), ("long sword",), "Sentinel", cls=FIGHTER, halves=4, boss=True),  # the Wyvern Master, a bandit
    Change((11,), cls=FIGHTER),  # Old One-Eye ("a 4th-level fighter")
    # the sorcerer-king's soldiers
    Change((195, 213, 214), ("lotulis",), "Myrmidon", halves=3),  # Drajian Guards
    Change((272,), ("long sword", "javelin"), "Myrmidon", halves=4),  # Elite Guards, level 12; 5 halves before
    Change((271,), ("great axe",), "Myrmidon", halves=5, boss=True),  # the Army Commander
    # the other fighters who stand as bosses, by the weapon they strike with
    Change((29,), ("long sword",), "Ravager", halves=4, boss=True),  # Kurzak, a sword in each hand and leather armour
    Change((2659,), ("great axe",), halves=4, boss=True),  # the arena's champions: the dwarf
    Change((2662,), ("cahulaks",), halves=3, boss=True),  # the mul
    Change((2664,), ("bow", "long sword"), halves=4, boss=True),  # the elf, the race's weapons both
    Change((2660,), ("gythka", "chatkcha"), halves=4, boss=True),  # the Tohr-kreen
    # shields, slavers and thieves
    Change((105, 204), kit="Sentinel", shield=(105, 204)),  # the elven caravan's guards
    Change((55, 115, 197, 2560), kit="Sentinel", shield=(55, 115, 197, 2560)),  # the castle's and Teaquetzl's
    Change((199, 200, 201, 202), kit="Ravager", drop=(DARTS,)),  # the Slave Hunters, Hototo, Dagger
    Change((290,), kit="Ravager"),  # the Wild Muls
    Change((113,), ("long sword",), "Swashbuckler"),  # Lt. Kwerin
    # templars, on a cleric's kits, and defilers, on a preserver's: the whole of each sheet's people
    Change((10, 28, 34, 37, 131), ("long sword", "quarterstaff", "mace"), "Crusader"),  # Mikquetzl, Keldar
    Change((321,), ("lotulis",), "Crusader"),
    Change((14, 32, 72, 258, 296, 2665), kit="Arcanist"),  # Balkazar, Wyrmias, the arena's champion
    Change((18, 81), kit="Arcanist"),  # the Troop Leader, the Hermit
)

WAKE: Tuple[Change, ...] = (
    Change((137, 138), cls=GLADIATOR),  # the Mercenaries, who carry nothing
    Change((367,), ("long sword",), cls=GLADIATOR),
    Change((294,), halves=4),
    # gladiators
    Change((123, 135, 136, 205, 206, 207, 514, 516), ("long sword", "axe", "polearm", "cahulaks")),
    Change((204,), ("lotulis", "trikal")),  # the Draxans of the opening's ambush: no Brute against a new party (Daaki's pick, 2026-12-31)
    Change((515, 518), ("lotulis", "trikal"), "Brute"),
    Change((211, 212, 213, 371), ("axe", "long sword", "double spear")),
    Change((6,), ("long sword",), boss=True),  # El
    Change((10, 195), ("long sword", "axe")),  # Surrakina, Keign
    Change((370,), ("lotulis",), "Brute"),  # the half-giant with the Lotulis +2
    # Draxan fighters
    Change((365, 366, 501), ("trikal", "axe", "mace")),
    Change((502, 503, 509, 510), ("great axe", "two-handed sword", "double spear")),
    Change((511,), ("club",)),
    # the rest: the whole of each sheet's people, so no word more
    Change((165, 166), kit="Sentinel", shield=(165, 166)),  # the Veiled Alliance's guards
    Change((59, 60, 107, 246), ("long sword",), "Swashbuckler"),  # the Thief
    Change((7, 72, 450), kit="Poisoner"),  # the Runner
    Change((11, 164, 168), kit="Arcanist"), Change((12, 58, 169), kit="Arcanist"),  # the Alliance's mages
    Change((167, 170), kit="Arcanist"), Change((172,), kit="Arcanist"), Change((173,), kit="Arcanist"),  # Matthias, Romila
    # templars and defilers, as in SL. (Tyr's templars, 122, 161, 190 and 290, carry no weapon and have lost their spells.)
    Change((192, 200, 201, 202, 203, 504, 505, 506, 507, 519), ("long sword", "club"), "Crusader"),  # Kranix
    Change((208, 209, 210, 263, 368, 470), ("long sword", "club"), "Crusader"),  # Jumah, Zorani
    Change((160, 369, 496), kit="Arcanist"),  # Fermin, Raenika
)

# THAC0s that the class and level make better (creature records: no sheet of their own needed)
SL_THAC0 = {85: 16, 100: 16, 228: 16, 257: 16, 37: 16, 77: 18}  # (77: a level 4 cleric's, a fighter's before)

# The named foes, soldiers, guards and other armed bands of SL, most with a plain 12 in every score before: at least these
# STR, DEX and CON, and the hit points that their class's dice and the CON make (hit_points). The ready-made party
# averages 20, 19 and 19; a SOLDIER's are the Arena Guards'. (Daaki's pick, the same day. Creature records too.)
WARRIOR, SOLDIER, THIEF, PRIEST, WIZARD = (17, 17, 17), (17, 18, 18), (15, 17, 15), (15, 16, 16), (12, 16, 15)
SL_SCORES = {**dict.fromkeys((5, 7, 9, 22, 23, 29, 87, 124, 180, 196, 200, 202, 2659, 2660, 2662, 2664), WARRIOR),
             **dict.fromkeys((55, 59, 61, 79, 82, 83, 100, 105, 108, 115, 123, 128, 181, 195, 197, 199, 201, 204, 213, 214, 229,
                              263, 267, 281, 289, 290, 292, 2560, 2610, 2611, 2622, 2623, 2626, 2628), SOLDIER),
             **dict.fromkeys((113, 2663), THIEF),
             **dict.fromkeys((10, 28, 34, 37, 77, 131, 321), PRIEST),
             **dict.fromkeys((14, 18, 25, 26, 27, 32, 72, 258, 296, 2665), WIZARD)}
# by class: a hit die, the last level it is rolled at, the points a level after it
HIT_DICE = {**dict.fromkeys((FIGHTER, GLADIATOR, 13, 14, 15, 16), (10, 9, 3)), **dict.fromkeys((*range(1, 9), 19), (8, 9, 2)),
            11: (4, 10, 1), 18: (4, 10, 1), 12: (6, 9, 2), 17: (6, 10, 2)}


def con_points(cls: int, level: int, con: int) -> int:
    """What CON adds to a person's hit points: its bonus for each die."""
    warrior = cls in (FIGHTER, GLADIATOR, 13, 14, 15, 16)
    bonus = min(max(con - 14, 0), 2) if not warrior else max(con - 14, 0) if con < 19 else 5 + (con > 20) + (con > 23)
    return min(level, HIT_DICE[cls][1]) * bonus


def dice_points(cls: int, level: int, arcanist: bool = False) -> int:
    """The average of CLS's hit dice by the Player's Handbook; an ARCANIST's are d3s."""
    die, last, after = HIT_DICE[cls]
    rolled = min(level, last)
    return rolled * ((3 if arcanist else die) + 1) // 2 + (level - rolled) * after


def with_scores(rdff: bytes, scores, arcanist: bool = False) -> bytes:
    """A person's record with STR, DEX and CON at least SCORES, in the creature and on the sheet, and hit points to match;
    none lowered. The sheet's rolled hit points are the dice's alone."""
    from . import areasheet
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    now = areasheet.read(recs, False)
    if now["class 2"] or now["class 1"] not in HIT_DICE:
        raise ValueError("hit points for one class only")
    cls, level = now["class 1"], now["level 1"]
    new = {key: max(now[key], now["base " + key], score) for key, score in zip(("STR", "DEX", "CON"), scores)}
    more = con_points(cls, level, new["CON"])
    hp = max(dice_points(cls, level, arcanist) + more, now["max hp"], now["hp"])
    areasheet.apply(recs, False, {**new, **{f"base {key}": score for key, score in new.items()},
                                  "hp": hp, "max hp": hp, "rolled hp": hp - more})
    return dataitems.chunk(recs, end)


def spec_bytes(specs: Sequence[str], fighter: bool, wake: bool, boss: bool = False) -> bytes:
    """The sheet's weapon specs SPECS, four bytes in SL, three in Wake: none of them a fighter's mastery's but a BOSS's."""
    fighter = fighter and not boss
    kinds = [specialize.KINDS.index(name) + 1 for name in specs]
    if wake:
        filler = [specialize.KINDS.index(FILLER) + 1] if fighter else []
        return game.packed_specs(filler + kinds)[:3]
    if fighter:
        if len(kinds) > 2:
            raise ValueError("a fighter outside the party has room for two weapon specs")
        kinds = [0, 0] + kinds
    return bytes(kinds).ljust(game.SPEC_COUNT, b"\0")


def _spec_at(wake: bool) -> int:
    if not wake:
        return 0x14  # (game.SPEC_SLOTS; ravlog's layout may be on)
    from . import ravager
    return ravager.GAME_SHEET_SIZE



def changed(rdff: bytes, change: Change, word: int, wake: bool) -> bytes:
    """A person's record with CHANGE, on the sheet whose word is WORD; their things aside."""
    from . import areasheet
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    fields = {key: value for key, value in (("class 1", change.cls), ("level 1", change.level),
                                            ("attacks x2", change.halves)) if value is not None}
    if change.cls is not None:
        fields["class flags"] = FLAGS[change.cls]
    before = areasheet.read(recs, wake)
    if change.cls is not None and (before["class 2"] or before["class 1"] not in (*WARRIORS, *((NO_CLASS,) if wake else ()))):
        raise ValueError("not the one class to change")
    areasheet.apply(recs, wake, fields)
    values = areasheet.read(recs, wake)
    if change.kit is None and not set(areasheet.classes(values)) & set(WARRIORS):  # (a kit has a check of its class: kit_number)
        raise ValueError("a warrior's weapon specs and attacks, and no warrior")
    if change.halves is not None and change.halves != warrior_halves(values["level 1"]):
        raise ValueError("not the level whose attacks these are")
    if change.kit is not None:
        areasheet.apply(recs, wake, {"kit": kit_number(values, change.kit)})
    sheet = bytearray(recs[1].data)
    if change.specs:
        new = spec_bytes(change.specs, FIGHTER in areasheet.classes(values), wake, change.boss)
        at = _spec_at(wake)
        if len(sheet) < at + len(new):
            raise ValueError("a sheet without room for weapon specs")
        sheet[at:at + len(new)] = new
    struct.pack_into("<h", sheet, 14 if wake else 16, word)
    recs[1] = recs[1]._replace(data=bytes(sheet))
    return dataitems.chunk(recs, end)


def warrior_halves(level: int) -> int:
    """The half attacks a round of a warrior of LEVEL with a chosen weapon."""
    return 3 + (level >= 7) + (level >= 13)


def kit_number(values, name: str) -> int:
    """Kit NAME's number among those of the first class (or the classes together) of the sheet VALUES (areasheet.read's)."""
    from . import areasheet
    group = kitpages.sheet_group(areasheet.kit_sheet(values, 0)) or kitpages.KIT_CLASS.get(values["class 1"])
    names = kitpages.KITS.get(group, ())
    if name not in names:
        raise ValueError(f"no {name} among these classes' kits")
    return names.index(name) + 1


def item_type(rec: bytes) -> int:
    return struct.unpack_from("<H", rec, game.ITEM_TYPE)[0]


def all_items(rdff: bytes) -> list:
    """The item records of a person's every list (Wake's have one for what is in hand, one for the quiver and one for the pack)."""
    return [r.data for r in dataitems.records(rdff)[0] if r.kind == dataitems.ITEM]


def object_chunks(chunks, wake: bool = False) -> Dict[Tuple[str, int], bytes]:
    """The people's records of CHUNKS (the Loader's copy so far, Wake's sheets widened) with SL's or WAKE's changes. A
    person whose record is not as expected stays as they are, in everything."""
    shield = _shield(chunks, wake)
    changes = {obj: (n, change) for n, change in enumerate(WAKE if wake else SL) for obj in change.objects}
    out: Dict[Tuple[str, int], bytes] = {}
    for obj in sorted({*changes, *(() if wake else (*SL_THAC0, *SL_SCORES))}):
        if ("RDFF", obj) not in chunks:
            continue
        try:
            out["RDFF", obj] = _person(chunks, obj, *changes.get(obj, (0, None)), shield, wake)
        except (ValueError, struct.error, IndexError, KeyError):
            continue
    from . import bookmoves  # (how far they walk: before the sheets that no longer match are parted)
    out.update(bookmoves.changed({**chunks, **out}, wake))
    return _apart(chunks, out, wake)


def _person(chunks, obj: int, n: int, change: Optional[Change], shield: Optional[bytes], wake: bool) -> bytes:
    """OBJ's record with all that the tables have for them (CHANGE is the Nth of its table)."""
    rdff = chunks["RDFF", obj]
    if change is not None:
        if change.sheet_of is not None:
            rdff = _on_sheet_of(rdff, chunks["RDFF", change.sheet_of])
        rdff = changed(rdff, change, WORDS - n, wake)
        if change.drop:
            rdff = dataitems.with_items_removed(rdff, lambda r: item_type(r) in change.drop)
        if obj in change.shield and shield is not None:
            rdff = _given(rdff, shield, chunks, wake)
    if not wake and obj in SL_THAC0:
        rdff = with_thac0(rdff, SL_THAC0[obj])
    if not wake and obj in SL_SCORES:
        rdff = with_scores(rdff, SL_SCORES[obj], change is not None and change.kit == "Arcanist")
    return rdff


def _on_sheet_of(rdff: bytes, other: bytes) -> bytes:
    from . import areasheet
    recs, end = dataitems.records(rdff)
    lent, _ = dataitems.records(other)
    mine, theirs = areasheet.read(list(recs), False), areasheet.read(list(lent), False)
    if any(values["class 1"] not in WARRIORS or values["class 2"] for values in (mine, theirs)) \
            or mine["level 1"] != theirs["level 1"] or mine["race"] != theirs["race"]:
        raise ValueError("not a warrior like the sheet's owner")
    recs = list(recs)
    recs[1] = recs[1]._replace(data=lent[1].data)
    return dataitems.chunk(recs, end)


def _sheet(rdff: bytes, at: int) -> Optional[Tuple[int, bytes]]:
    """A record's sheet: its word, which is at AT, and all the rest of it."""
    try:
        recs, _ = dataitems.records(rdff)
        if len(recs) < 2 or recs[1].kind not in (3, 4):
            return None
        data = recs[1].data
        return struct.unpack_from("<h", data, at)[0], data[:at] + data[at + 2:]
    except (ValueError, struct.error, IndexError):
        return None


def _apart(chunks, out: Dict[Tuple[str, int], bytes], wake: bool) -> Dict[Tuple[str, int], bytes]:
    """OUT with a word of their own for those whose sheet is no longer that of the others of its word: the game takes the
    sheet of whoever of a word comes first for them all. The others' people keep the word, else the lowest object's."""
    at = 14 if wake else 16
    words: Dict[int, Dict[bytes, list]] = {}
    for key in sorted(key for key in chunks if key[0] == "RDFF"):
        found = _sheet(out.get(key, chunks[key]), at)
        if found is not None and found[0]:
            words.setdefault(found[0], {}).setdefault(found[1], []).append(key)
    free = APART
    for word in sorted(words, reverse=True):
        groups = sorted(words[word].values(), key=lambda keys: (all(key in out for key in keys), keys[0]))
        for keys in groups[1:]:
            if not all(key in out for key in keys):
                continue  # (two of the game's own sheets on one word, or people like them)
            for key in keys:
                recs, end = dataitems.records(out[key])
                recs = list(recs)
                sheet = bytearray(recs[1].data)
                struct.pack_into("<h", sheet, at, free)
                recs[1] = recs[1]._replace(data=bytes(sheet))
                out[key] = dataitems.chunk(recs, end)
            free -= 1
    return out


def with_thac0(rdff: bytes, thac0: int) -> bytes:
    from . import areasheet
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    areasheet.apply(recs, False, {"thac0": thac0})
    return dataitems.chunk(recs, end)


def _shield(chunks, wake: bool) -> Optional[bytes]:
    """The game's plain shield, as one of its people or chests has it."""
    if not wake:
        from . import champions
        return champions.game_item(chunks, SHIELD)
    from . import ravgear
    for key in sorted(k for k in chunks if k[0] == "RDFF"):
        try:
            items = all_items(chunks[key])
        except (ValueError, struct.error):
            continue
        for rec in items:
            if len(rec) == 0x17 and item_type(rec) == WAKE_SHIELD and not rec[ravgear.ITEM_PLUS]:
                return rec
    return None


def _given(rdff: bytes, shield: bytes, chunks, wake: bool) -> bytes:
    if any(item_type(rec) == item_type(shield) for rec in all_items(rdff)):
        return rdff
    if wake:
        from . import ravgear
        return ravgear.with_pack_items(rdff, [shield], ravgear.WORN)  # (nobody there takes one out of the pack: people.py is SL's)
    from . import worldgear
    return dataitems.with_items(rdff, [shield], worldgear.header_numbers(chunks))


def without(objects, stock) -> Dict[Tuple[str, int], bytes]:
    """OBJECTS' (the Loader's finished copy of SEGOBJEX) people of SL with their creature and sheet as STOCK has them, and
    no shield given: what the mod's maps make their people from, whose own sheets say what kit and specs they have."""
    out = {}
    given = {obj for change in SL for obj in change.shield}
    for obj in sorted({obj for change in SL for obj in change.objects} | set(SL_THAC0) | set(SL_SCORES)):
        if ("RDFF", obj) in objects:
            key = "RDFF", obj
            if key not in stock:
                continue
            recs, end = dataitems.records(objects[key])
            first = dataitems.records(stock[key])[0][:2]
            rdff = dataitems.chunk([*first, *recs[2:]], end)
            if obj in given and not any(item_type(r) == SHIELD for r in dataitems.items_of(stock[key])):
                rdff = dataitems.with_items_removed(rdff, lambda r: item_type(r) == SHIELD)
            out[key] = rdff
    from . import bookmoves  # (but for how far they walk: a map's halfling as the game's)
    out.update(bookmoves.changed(out, False))
    return out


def again(objects, undone, plain) -> Dict[Tuple[str, int], bytes]:
    """UNDONE, the people's records that `without` made PLAIN, as they go back in OBJECTS once the mod's maps are built. A
    map that took something from one of them (areastory.world_gift) keeps it: theirs has the items it left."""
    shielded = {obj for change in SL for obj in change.shield}
    out = {}
    for key, rdff in undone.items():
        if objects[key] != plain[key]:
            first = dataitems.records(rdff)[0]
            recs, end = dataitems.records(objects[key])
            recs = [rec._replace(data=first[i].data) if i < 2 else rec for i, rec in enumerate(recs)]
            shield = next((r for r in dataitems.items_of(rdff) if item_type(r) == SHIELD), None)
            rdff = dataitems.chunk(recs, end)
            if key[1] in shielded and shield is not None:
                rdff = _given(rdff, shield, objects, False)
        out[key] = rdff
    return out
