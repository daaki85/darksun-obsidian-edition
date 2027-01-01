"""Creature sizes (AD&D's: T tiny, S small, M man-sized, L large, H huge, G gargantuan), which
Shattered Lands doesn't keep: people by race, monsters by name (as the game names them), from AD&D's
and Dark Sun's monster books and the monster pages of both games' manuals where they give one (all checked
2026-12-31). CREATURES.md shows them (doccreatures.py); UNSURE are the mod's guesses. The creature size rule goes by them (below)."""

from typing import Dict, Optional

from . import game, islesrules

SIZE_NAMES = {"T": "tiny", "S": "small", "M": "man-sized", "L": "large", "H": "huge", "G": "gargantuan"}

# people (the sheet's race, game.RACE_NAMES): Athasian elves are 6.5 to 7.5 feet, half-giants 10 to 12 and
# huge (Terrors Beyond Tyr, p. 52), thri-kreen 11 feet long and large (the same, p. 110, and Monstrous Manual, p. 342)
RACES: Dict[int, str] = {1: "M", 2: "M", 3: "M", 4: "M", 5: "H", 6: "S", 7: "M", 8: "L"}

# the tari have a human's race on their sheets: 4 feet (Shattered Lands' manual, p. 52; their warriors and chiefs are M)
RATMEN = frozenset(("Tari",))

# monsters (and the rest of the game's creatures whose race isn't a people's), by name
NAMES: Dict[str, str] = {
    # elementals and the outer planes
    "Air Elemental": "L", "Earth Elemental": "L", "Water Elemental": "L", "Fire Elemental": "L",
    "Lesser Air Eleme": "M", "Lesser Water Ele": "M", "Lsr Earth Elem": "M", "Lsr Fire Elem": "M",
    "Djinn": "L", "Red Slaad": "L", "Blue Slaad": "L", "Vrock": "L", "Babau": "M", "Psurlon": "L",
    "Psurlon Adept": "L", "Slig": "L", "Dust Devil": "M", "Insect Swarm": "L", "Evard's Tentacle": "L",
    "Animated Statue": "L",
    # the undead
    "Aposs": "M", "Convert": "M", "Cragg": "M", "Shadow": "M", "Shadow Guard": "M", "Shadow King": "M",
    "Shadow Prince": "M", "Shadow Worker": "M", "Skull Elder": "M", "Tanelyv": "M", "Tara's Follower": "M",
    "Tristram": "M", "Tynan": "M", "Zombie": "M",
    # spiders and scorpions (both mastyrials are large on purpose: Terrors Beyond Tyr, p.68, has them 5 to 6 feet and
    # 3 feet long, M and S, but the game draws them taller than a half-giant: Daaki's call, 2026-12-22. The Slig above
    # is the book's, p.98: 7 feet)
    # (the spiders are 4 to 6 feet long, M: Shattered Lands' manual, p. 38, Terrors Beyond Tyr, p. 100)
    "Dark Spider": "M", "Spider Mage": "M", "Cheee-smak-tunk!": "M", "Churr-te-tunk!": "M",
    "Click-tunk!": "M", "Mastyrial": "L", "Black Mastyrial": "L", "Alita": "L",
    # beasts
    "Bulette": "L", "Rampager": "L", "Silt Horror": "G", "Mountain Stalker": "L", "Otyugh": "L",
    "Wyvern": "G", "Dune Reaper": "L", "Styr": "L", "Fire Eel": "M", "Screamer Beetle": "S",
    "Sand Howler": "M", "Xorn": "L", "Strine": "M", "Daggoran": "M", "Dagolar Slime": "M",
    "Tyrian Slime": "M", "Silt Runner": "S",
    # the peoples of the wastes and the deep (race "monster" in the game)
    "Magera": "L", "Ssurran": "M", "Ssovan": "M", "Laussa": "M", "Shaman Follower": "M", "Tribesman": "M",
    "First Folk": "S", "Undermt Folk": "S", "Outcast": "S", "Drummer": "L", "Slave": "L",
    # (the six of one great tusked figure, the game's race 12 and kind 31: large, the user's call; the
    # game has no other non-person creature of these names, so no kind check: tests/test_sizenames.py)
    "Blind One": "L", "Guard": "L", "Slave Leaders": "L", "Magera Guard": "L", "Worker": "L",
}

# the guesses (no book gives one)
UNSURE = frozenset((
    "Insect Swarm", "Evard's Tentacle", "Animated Statue",
))


# Wake of the Ravager's monsters (OBJEX.GFF's creatures whose race isn't a people's), by name: its own
# table (its "Guard" and "Slave" are people, not Shattered Lands' tusked figures). The sequel's dice log
# puts it in force while attached (ravlog.apply_layout: TABLE). Its Draxans and the regions' other
# monsters aren't in OBJEX: they stay man-sized until named here.
RAV_NAMES: Dict[str, str] = {
    "Air Drake": "G", "Earth Drake": "G", "Fire Drake": "G", "Tarrasque": "G",
    "Air Elemental": "L", "Earth Elemental": "L", "Fire Elemental": "L", "Water Elemental": "L",
    "Gr. Fire Elem": "H", "Grt Air Elem": "H", "Grt Earth Elem": "H", "Grt Fire Elem": "H", "Grtr Water Elem": "H",
    "Beasthead Giant": "H", "Umber Hulk": "L", "Shambling Mound": "L", "Magma Golem": "L", "Obsidian Golem": "L",
    "Giant Skeleton": "L", "Giant Snake": "M", "Great Feyr": "M", "Psurlon": "L", "Garzak": "L", "Feyr": "S",
    "Female Hlfgnt": "L", "Int. Devourer": "T", "Int.Devourer": "T", "Aurumvorax": "S",
    # (man-sized as the books have them, the table's default made sure: CREATURES.md marks the rest "?")
    "Yuan-ti": "M", "Mind Flayer": "M", "Mindflayer": "M", "Skel. Warrior": "M", "Revenant": "M", "Shadow": "M",
    "Dust devil": "M", "Soulshard": "M", "Sundew": "M", "Lord Warrior": "M", "Prim. Marakian": "M",
    # (the yuan-ti's leaders, the jann, the verini: the sequel's manual, p. 35; "Guard" is a jann or a verini)
    **dict.fromkeys(("Jestris", "Senturnis", "Solurnis", "Tantris", "Alhena", "Asim Drac", "Guard", "Jann", "Jerrid", "Masina",
                     "Treasure Guard", "Brotel", "Elovan", "Farmer", "Fori", "Galinix", "Jakath", "Kell", "Nortemus",
                     "Prosser", "Rhone", "Silvan", "Speaker", "Talo", "Verini", "Verini Child", "Winter", "Xarax", "Yerath",
                     "Zydeko", "Aravinda", "VA Member"), "M"),
    "Scout": "S",  # (a halfling's figure)
    # (Garzak above is a psurlon, large with the rest to fit the figure. The kartang: the sequel's manual, p. 33;
    # Ptar's beasthead giants and the Silt Sea's giants: Terrors of the Desert; the snappersaw: Monstrous Manual, p. 291)
    "Kartang": "L", "Traxiss": "L",
    **dict.fromkeys(("Ptar", "Ptar's Friend", "Davin", "Gilad", "Velden", "Kiril", "Helmine", "Melantha", "Danya", "Snappersaw"), "H"),
}
RAV_SPELLS = {2: "Charm Person", 30: "Hold Person", 136: "Hold Person"}  # (the sequel's numbers: no Charm Person or Mammal)
RAV_SHILLELAGH_TYPE, RAV_HAMMER_TYPE = 90, 95  # (the sequel's item types: Shillelagh, Spirit hammer)
# what an older save still calls a creature the Loader has renamed since (icons.mended_names, ravobjects.great_feyr, skeleton_warrior)
EARLIER = {"Greater Feyr": "Great Feyr", "Wagon Guard": "Magera Guard", "SkeletonWarrior": "Skel. Warrior"}
TABLE = NAMES  # (the names' table in force: RAV_NAMES while the sequel's dice log is attached)


ISLES = {name.replace("-", " ").title(): rules.size for name, rules in islesrules.PROFILES.items()}
# (the names the Isles' layouts give these figures)
ISLES.update({"Soldier Kank": islesrules.KANK.size, "Giant Herder": islesrules.GIANT.size,
              "Giant Chief": islesrules.GIANT.size, "Runner Leader": islesrules.SILT_LEADER.size,
              "Runner Guard": islesrules.SILT_LEADER.size,
              "House Giant": RACES[5]})  # (House Tsalaxa's half-giants in Draj, whose sheets say race 12)
KANKS = frozenset(("Kank", "Soldier Kank"))  # (the thri-kreen's race on their sheets)


def borrowed(name: str, race: int) -> bool:
    """A creature of the Isles with a people's race for one power alone (a kank: the thri-kreen's bite, islesrules.KANK).
    A party member's name is the player's own: _name leaves a thri-kreen's out."""
    return race == game.THRI_KREEN and name in KANKS


def size(name: str, race: int) -> str:
    """A creature's size letter: for peoples (races 1-8) their race's; otherwise its name's in the
    game's table in force (TABLE), else "M" (#1095: a human Guard is M, a race-12 Guard L)."""
    name = EARLIER.get(name, name)
    if race == game.HUMAN and name in RATMEN:
        return "S"
    if not 1 <= race <= 8 and name in TABLE:
        return TABLE[name]
    if borrowed(name, race):
        return ISLES[name]
    return RACES.get(race, TABLE.get(name, ISLES.get(name, "M")))


def _race(sheet: bytes) -> int:
    """The sheet's race (game.SHEET_RACE: the sequel's +12h while its layout is in force), 0 if short."""
    return sheet[game.SHEET_RACE] if len(sheet) > game.SHEET_RACE else 0


def _name(gd, creature: int, race: int) -> str:
    """The name CREATURE's size goes by: none for a thri-kreen of the party, whatever the player named it (Kank)."""
    return "" if creature < game.PARTY_SIZE and race == game.THRI_KREEN else gd.creature_name(creature)


# ---------------------------------------------------------------------------------------------
# The creature size rule (game.RULE_SIZE; DSCLOG's SIZE): a combatant large or bigger (here; or a
# half-giant, or Enlarged: DSCLOG's IS_LARGE) takes AD&D's large dice from a weapon, and isn't held
# or charmed by Hold Person, Charm Person or Charm Person or Mammal (its person half).

# by weapon kind (specialize.KINDS' order), AD&D's dice against a large target (count, sides, the
# bonus's change), None where they are the small ones: the game's dice are AD&D's small and man-sized
# (DSCLOG's LARGE_DICE, byte for byte)
LARGE_DICE = ((1, 12, 0), (1, 3, 0), (1, 3, 0), (1, 8, 0), (1, 6, -1), (1, 10, 0), (2, 8, 0), (2, 4, -1), None,
              (2, 6, 0), (1, 10, 0), None, (1, 4, 0), None, None, None,
              (3, 6, 0), (1, 12, 0), None, None, None, (1, 2, 0))
SHILLELAGH_TYPE, HAMMER_TYPE = 28, 30  # (Shillelagh's 2d4 is AD&D's large: 1d6+1 smaller; the Hammer's 1d4 large)
SPELLS = {2: "Charm Person", 30: "Hold Person", 86: "Hold Person", 82: "Charm Person or Mammal"}
PERSON_ONLY = frozenset((82,))  # (Charm Person or Mammal: a mammal is charmed whatever its size)
TSR_TAIL_SEG, TSR_LARGE = 1834, 1842  # DSCLOG's header: the tail's segment, LARGE_BITS' offset in it
MAP_COUNT = 520
LARGE_BYTES = MAP_COUNT // 8 + 1


FLAME_TYPE = 29  # (the Flame Blade; the sequel's Flameblade 47: RAV_FLAME_TYPE)
RAV_FLAME_TYPE = 47
UNDEAD_RACE, HUMAN_RACE = 9, 1
HAMMER_EVERY, HAMMER_MOST = 6, 3


def blade_bonus(item_type: Optional[int], wielder: bytes, target: bytes):
    """(damage added, its name) by DSCLOG's SPELL_BLADES for a hit with ITEM_TYPE by the creature of sheet
    WIELDER on the one of sheet TARGET: the Player's Handbook's Flame Blade (2 more on an undead, p.205) and
    Spiritual Hammer (+1 for every 6 caster levels or part, +3 at most, p.207: the game's item is +1, so 1
    more from 7th level, 2 from 13th; its best class level, a human's its class now, #1473). (0, "") for any other."""
    from . import game
    if item_type == HAMMER_TYPE and len(wielder) >= game.SHEET_LEVELS + 3:
        human = wielder[game.SHEET_RACE] == HUMAN_RACE  # (a class it left, higher, isn't a caster's level)
        level = max(wielder[game.SHEET_LEVELS:game.SHEET_LEVELS + (1 if human else 3)])
        more = min(HAMMER_MOST - 1, max(level - 1, 0) // HAMMER_EVERY)
        return (more, f"Spiritual Hammer (level {level})") if more else (0, "")
    if item_type == FLAME_TYPE and len(target) > game.SHEET_RACE and target[game.SHEET_RACE] == UNDEAD_RACE:
        return 2, "Flame Blade on undead"
    return 0, ""


def dice_change(item_type: int, large: bool, kind: Optional[int]):
    """(count, sides, bonus change) the rule rolls for a hit with ITEM_TYPE (its weapon KIND) on a
    LARGE target or a smaller one, or None for the game's own."""
    if item_type == SHILLELAGH_TYPE:
        return None if large else (1, 6, 1)
    if not large:
        return None
    if item_type == HAMMER_TYPE:
        return (1, 4, -1)
    return LARGE_DICE[kind] if kind is not None and 0 <= kind < len(LARGE_DICE) else None


def large_by_table(name: str, race: int) -> bool:
    """Large or bigger by this table (DSCLOG adds half-giants by race, which this counts too, and the Enlarged)."""
    return size(name, race) in "LHG"


def large_table(gd) -> bytes:
    """LARGE_BITS for the combatants as they are now: bit N % 8 of byte N / 8 for combatant N large or bigger."""
    out = bytearray(LARGE_BYTES)
    for combatant, creature in gd.combatants().items():
        if not 0 <= combatant < MAP_COUNT:
            continue
        sheet = gd.sheet(creature)
        race = _race(sheet)
        if large_by_table(_name(gd, creature, race), race):
            out[combatant // 8] |= 1 << (combatant % 8)
    return bytes(out)


class Large:
    """Keeps DSCLOG's LARGE_BITS (in its tail) as large_table has it, written when it changes."""

    def __init__(self):
        self._table: Optional[bytes] = None

    def update(self, gd, tsr_hdr: int) -> None:
        import struct
        table = large_table(gd)
        if table == self._table:
            return
        seg, = struct.unpack("<H", gd.guest.read(tsr_hdr + TSR_TAIL_SEG, 2))
        off, = struct.unpack("<H", gd.guest.read(tsr_hdr + TSR_LARGE, 2))
        if not seg or not off:  # (a DSCLOG from before LARGE_BITS)
            return
        gd.guest.write(seg * 16 + off, table)
        self._table = table


def is_large(gd, combatant: int) -> bool:
    """DSCLOG's IS_LARGE: COMBATANT Enlarged, large or bigger by this table, or a half-giant."""
    if any(e.owner == combatant and e.id == game.ENLARGE_EFFECT for e in gd.effects()):
        return True
    creature = gd.combatant_creature(combatant)
    if creature is None:
        return False
    sheet = gd.sheet(creature)
    race = _race(sheet)
    return race == 5 or large_by_table(_name(gd, creature, race), race)


# The game's own rule for the person spells (both games: SL's DSUN.EXE 7AFE7h, the sequel's 9290Ch): a
# person is a creature whose sheet's race is one of the peoples human to mul (1-7), so a thri-kreen (8)
# or a monster is never held or charmed by Hold Person or Charm Person. Shattered Lands takes the shot
# and gives no saving throw nor any message (the user's Tohr-kreen champion, 2026-12-07); the sequel
# refuses the target as it is aimed at. Charm Person or Mammal also takes the game's race 12 (a mammal).
PEOPLE = range(1, 8)
MAMMAL_RACE = 12


def not_person(gd, spell: int, target: int) -> Optional[str]:
    """What TARGET is ("a thri-kreen", "undead", "a creature") when SPELL (Hold or Charm Person) can't
    take on it by the game's own rule, else None."""
    if spell not in SPELLS:
        return None
    creature = gd.combatant_creature(target)
    if creature is None:
        return None
    sheet = gd.sheet(creature)
    if len(sheet) <= game.SHEET_RACE:
        return None
    race = _race(sheet)
    if race in PEOPLE or spell in PERSON_ONLY and race == MAMMAL_RACE:
        return None
    if borrowed(_name(gd, creature, race), race):
        return "a creature"
    return {8: "a thri-kreen", game.UNDEAD: "undead"}.get(race, "a creature")


def spared(gd, spell: int, target: int) -> bool:
    """DSCLOG's SIZE_SPARED: SPELL (Hold or Charm Person) can't take on TARGET for its size."""
    if spell not in SPELLS:
        return False
    if spell in PERSON_ONLY:
        creature = gd.combatant_creature(target)
        sheet = gd.sheet(creature) if creature is not None else b""
        if not 1 <= _race(sheet) <= 8:
            return False
    return is_large(gd, target)
