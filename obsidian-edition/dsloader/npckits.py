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
- A shield for the Sentinels who had none, plain leather, friendly people though they are (Daaki's exception), and for Legcrusher,
  whose polearm takes one hand, as a half-giant's does. The Slave Hunters lose their darts: a Ravager throws nothing.

In a saved game the people of a map the party has been to stay as they are; the rest come with these.
"""

import struct
from typing import Dict, NamedTuple, Optional, Sequence, Tuple

from . import dataitems, game, kitpages, specialize

FIGHTER, GLADIATOR, AIR_CLERIC = 9, 10, 1
FLAGS = {FIGHTER: 0x20, GLADIATOR: 0x40, AIR_CLERIC: 0x01}  # (the sheet's class flags)
FILLER = "chatkcha"  # (a Wake fighter's first kind)
WORDS = -1101  # the first sheet word of these, and down: one a Change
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


SL: Tuple[Change, ...] = (
    Change((77,), ("dagger",), "Crusader", cls=AIR_CLERIC),  # the Rogue Shaman, with Galefang
    # gladiators, those the cluebook or their own talk calls so
    Change((87, 180), ("cahulaks", "long sword", "axe"), "Twin-blade", cls=GLADIATOR, halves=4),  # Scar, Merzol
    Change((83, 181, 229, 2610, 2611), ("axe", "double spear", "trikal", "great axe"), cls=GLADIATOR,
           halves=3),  # the Gladiators, Karas's and the arena's, and Scar's henchmen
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
    Change((272,), ("long sword", "javelin"), "Myrmidon"),  # Elite Guards; 5 halves already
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
             **dict.fromkeys((14, 18, 25, 26, 27, 32, 258, 296, 2665), WIZARD)}
# by class: a hit die, the last level it is rolled at, the points a level after it
HIT_DICE = {**dict.fromkeys((FIGHTER, GLADIATOR, 13, 14, 15, 16), (10, 9, 3)), **dict.fromkeys((*range(1, 9), 19), (8, 9, 2)),
            11: (4, 10, 1), 18: (4, 10, 1), 12: (6, 9, 2), 17: (6, 10, 2)}


def hit_points(cls: int, level: int, con: int) -> int:
    """A person's average hit points by the Player's Handbook: CLS's dice, and CON's bonus for each die."""
    die, last, after = HIT_DICE[cls]
    warrior = cls in (FIGHTER, GLADIATOR, 13, 14, 15, 16)
    bonus = min(max(con - 14, 0), 5 if warrior else 2)
    rolled = min(level, last)
    return int(rolled * ((die + 1) / 2 + bonus)) + (level - rolled) * after


def with_scores(rdff: bytes, scores) -> bytes:
    """A person's record with STR, DEX and CON at least SCORES, and hit points to match; none lowered."""
    from . import areasheet
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    now = areasheet.read(recs, False)
    new = {key: max(now[key], score) for key, score in zip(("STR", "DEX", "CON"), scores)}
    hp = max(now["max hp"], hit_points(now["class 1"], now["level 1"], new["CON"]))
    areasheet.apply(recs, False, {**new, **{f"base {key}": score for key, score in new.items()},
                                  "hp": hp, "max hp": hp, "rolled hp": hp})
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


def _people(chunks, change: Change):
    return [obj for obj in change.objects if ("RDFF", obj) in chunks]


def changed(rdff: bytes, change: Change, word: int, wake: bool) -> bytes:
    """A person's record with CHANGE, on the sheet whose word is WORD; their things aside."""
    from . import areasheet
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    fields = {key: value for key, value in (("class 1", change.cls), ("level 1", change.level),
                                            ("attacks x2", change.halves)) if value is not None}
    if change.cls is not None:
        fields["class flags"] = FLAGS[change.cls]
    areasheet.apply(recs, wake, fields)
    values = areasheet.read(recs, wake)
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


def object_chunks(chunks, wake: bool = False) -> Dict[Tuple[str, int], bytes]:
    """The people's records of CHUNKS (the Loader's copy so far, Wake's sheets widened) with SL's or WAKE's changes. A
    person whose record is not as expected stays as they are."""
    out: Dict[Tuple[str, int], bytes] = {}
    shield = _shield(chunks, wake)
    for n, change in enumerate(WAKE if wake else SL):
        for obj in _people(chunks, change):
            try:
                rdff = changed(chunks["RDFF", obj], change, WORDS - n, wake)
                if change.drop:
                    rdff = dataitems.with_items_removed(rdff, lambda r: item_type(r) in change.drop)
                if obj in change.shield and shield is not None:
                    rdff = _given(rdff, shield, chunks, wake)
            except (ValueError, struct.error, IndexError):
                continue
            out["RDFF", obj] = rdff
    if not wake:
        for obj, thac0 in SL_THAC0.items():
            key = "RDFF", obj
            if key in chunks:
                out[key] = with_thac0(out.get(key, chunks[key]), thac0)
        for obj, scores in SL_SCORES.items():
            key = "RDFF", obj
            if key in chunks:
                try:
                    out[key] = with_scores(out.get(key, chunks[key]), scores)
                except (ValueError, struct.error, KeyError):
                    continue
    return out


def with_thac0(rdff: bytes, thac0: int) -> bytes:
    from . import areasheet
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    try:
        areasheet.apply(recs, False, {"thac0": thac0})
    except (ValueError, struct.error):
        return rdff
    return dataitems.chunk(recs, end)


def _shield(chunks, wake: bool) -> Optional[bytes]:
    """The game's plain shield, as one of its people or chests has it."""
    if not wake:
        from . import champions
        return champions.game_item(chunks, SHIELD)
    for key in sorted(k for k in chunks if k[0] == "RDFF"):
        try:
            items = dataitems.items_of(chunks[key])
        except (ValueError, struct.error):
            continue
        for rec in items:
            if len(rec) == 0x17 and item_type(rec) == WAKE_SHIELD and not rec[game.ITEM_PLUS]:
                return rec
    return None


def _given(rdff: bytes, shield: bytes, chunks, wake: bool) -> bytes:
    if any(item_type(rec) == item_type(shield) for rec in dataitems.items_of(rdff)):
        return rdff
    if wake:
        from . import ravgear
        return ravgear.with_pack_items(rdff, [shield])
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
    return out
