"""The ranger's species enemy (Player's Handbook p. 40, Complete Ranger's Handbook pp. 18-20): one kind of creature,
chosen once and for life, that the ranger has +4 to hit.

Where the choice is kept: the four bytes at +4 of the ranger's character sheet, which the games use for monsters alone
(what each is worth). For a member of the party they hold at most a copy of its experience: an award writes that there
when it is more than what is there, compared signed in Shattered Lands and unsigned in the sequel. So a choice has bit
30 set and bit 31 clear, over any experience in both, and is left alone. Two places in each game need a patch
(patches): the class change (DUAL), which cleared the bytes, and the experience for a killed creature, which would
take them for a charmed member's worth.

What it does: the Loader keeps the helpers' ENEMY_BITS, which party member hates which creature on the map, and
their ENEMY_HIT adds the 4 to every attack that member makes, with a weapon or without. The nine kinds are Daaki's pick
(2026-12-28), wider than the books' so that each turns up in both games.

Where it is chosen: a window of the game's own (specieswindow.py), which the helpers' ENEMY_ASK opens for a new ranger at
creation's DONE, at a level gained as a ranger (so at the 2nd after a change of class) and on the map when the Loader asks
it to (Asking: a ranger of an older save, or one new to the sequel).

The same four bytes keep the psionic picks a psionicist skipped at a level up (later_of), which the game lost. Asking has
the helper open PICK A PSIONIC POWER with them once a load, until they are used (Daaki, 2027-01-01)."""

import struct
from typing import Dict, List, Optional, Tuple

from . import game, kits, sizes

SETTING = "species_enemy"  # (the Options tab's switch)
LABEL = "Species enemy"
TO_HIT = 4
UNDEAD, PLANES, VERMIN, MINDS, LIZARDS, SLAVERS, TEMPLARS, GIANTS, WYVERNS = range(1, 10)
KINDS: Dict[int, str] = {
    UNDEAD: "The undead", PLANES: "Beings of other planes", VERMIN: "Vermin", MINDS: "Mind-eaters",
    LIZARDS: "Lizards and serpents", SLAVERS: "Slavers and brigands", TEMPLARS: "Templars and defilers",
    GIANTS: "Giants", WYVERNS: "Wyverns and drakes"}
EVIL = frozenset((UNDEAD, MINDS, SLAVERS, TEMPLARS))  # (a Seeker's: Complete Ranger's Handbook p. 72)

RACES: Dict[int, int] = {  # by the sheet's race, for whoever NAMES leaves out
    game.RACE_HALF_GIANT: GIANTS, game.UNDEAD: UNDEAD, 10: VERMIN, 11: VERMIN,  # (Shattered Lands' spiders and mastyrials)
    13: WYVERNS, 15: LIZARDS, 16: MINDS}  # (its wyverns; the sequel's yuan-ti and mind flayers)
_PEOPLE: Dict[int, Tuple[str, ...]] = {  # by name, whatever the race on the sheet
    UNDEAD: ("Zombie", "Meorty", "Court Guard"),
    PLANES: ("Air Elemental", "Earth Elemental", "Fire Elemental", "Water Elemental", "Lesser Air Eleme",
             "Lesser Water Ele", "Lsr Earth Elem", "Lsr Fire Elem", "Gr. Fire Elem", "Grt Air Elem", "Grt Earth Elem",
             "Grt Fire Elem", "Grtr Water Elem", "Dust Devil", "Dust devil", "Xorn", "Djinn", "Jann", "Babau", "Vrock",
             "Red Slaad", "Blue Slaad"),
    VERMIN: ("Screamer Beetle", "Dune Reaper", "Umber Hulk", "Insect Swarm", "Kank", "Soldier Kank", "Wall Walker"),
    MINDS: ("Psurlon", "Psurlon Adept", "Mind Flayer", "Mindflayer", "Prim. Marakian", "Int. Devourer", "Int.Devourer",
            "Great Feyr", "Feyr"),
    LIZARDS: ("Ssurran", "Ssurran Raider", "Ssurran Young", "Ssovan", "Laussa", "Dirssa", "Silt Runner",
              "Runner Leader", "Runner Guard", "Raider Leader", "Yuan-ti", "Kartang", "Giant Snake"),
    SLAVERS: ("Slaver Guard", "Slave Hunter", "Slave Leaders", "Scar", "Scar's henchman", "Low Warren Thug",
              "Warren Chief", "Thief", "Thug", "Mercenary", "Hired Knife"),
    TEMPLARS: ("Templar", "Defiler", "Hired Defiler", "Dagolar", "Balkazar", "Balkazar's Image", "Wyrmias",
               "Moon Priest"),
    GIANTS: ("Giant", "Giant Herder", "Giant Chief", "Beasthead Giant", "House Giant", "Female Hlfgnt"),
    WYVERNS: ("Wyvern", "Air Drake", "Earth Drake", "Fire Drake")}
NAMES: Dict[str, int] = {name: kind for kind, names in _PEOPLE.items() for name in names}
# (the ssurrans of the Isles with a title for a name: "monster" on their sheets, as nobody else so called)
MONSTER = 12
TITLES = frozenset(("Champion", "Shaman", "Chief"))


def on(settings: dict) -> bool:
    return settings.get(SETTING, True) is not False


def kind_of(name: str, race: int) -> int:
    """The enemy's kind a creature of NAME and RACE (its sheet's) is, 0 for none of them."""
    name = sizes.EARLIER.get(name, name)
    if name in TITLES and race == MONSTER:
        return LIZARDS
    return NAMES.get(name) or RACES.get(race, 0)


def choices(kit_ids) -> Tuple[int, ...]:
    """The kinds a ranger with KIT_IDS may choose: a Seeker the evil ones."""
    return tuple(k for k in KINDS if kits.SEEKER not in kit_ids or k in EVIL)


SHEET_VALUE = 4  # (four bytes)
OURS_SHIFT, OURS = 30, 1  # (bits 30 and 31: 01 for a value of the mod's)
ENEMY_SHIFT, ENEMY_MASK = 22, 0x1F  # (bits 22-26: the enemy's kind, 0 none; 0-15 are kept free for weapon
#                                       proficiencies, 27 is a psionicist's Meditative Focus, mindskills.FOCUS_BIT, and 28-29 are free)
LATER_SHIFT, LATER_MASK = 16, 0x3F  # (bits 16-21: the psionic picks skipped at level ups, the helpers' PSI_LATER)


def enemy_of(value: int) -> int:
    """The enemy's kind in a member's VALUE (its sheet's +4), 0 when none was chosen."""
    return value >> ENEMY_SHIFT & ENEMY_MASK if value >> OURS_SHIFT == OURS else 0


def later_of(value: int) -> int:
    """The psionic picks skipped, in a member's VALUE."""
    return value >> LATER_SHIFT & LATER_MASK if value >> OURS_SHIFT == OURS else 0


def with_enemy(value: int, kind: int) -> int:
    """VALUE with the enemy's KIND written (0 none), the mod's other bits in it kept."""
    if not 0 <= kind <= ENEMY_MASK:
        raise ValueError(f"no enemy kind {kind}")
    if value >> OURS_SHIFT != OURS:  # (the game's: a copy of the experience)
        value = OURS << OURS_SHIFT
    return value & ~(ENEMY_MASK << ENEMY_SHIFT) | kind << ENEMY_SHIFT


def patches(wake: bool) -> tuple:
    """The two games' patches (WAKE: the sequel's)."""
    from .gamepatch import Patch
    # A member charmed to the foes' side pays nothing when it falls: KILL_SHARE's work (the helpers', gamepatch's
    # kill_share), as this value stands where a foe's sheet has its experience.
    # DUAL: "mov es:[bx+4],eax" (0) left out.
    return (Patch("enemy_kept_in_dual", 0x94A02 if wake else 0x86D3B, bytes.fromhex("6626894704"),
                  bytes.fromhex("9090909090")),)


def value_of(gd, member: int) -> int:
    """The four bytes of party MEMBER's sheet."""
    sheet = gd.sheet(member)
    return struct.unpack_from("<I", sheet, SHEET_VALUE)[0] if len(sheet) >= SHEET_VALUE + 4 else 0


def enemy(gd, member: Optional[int]) -> int:
    """Party MEMBER's species enemy, 0 without one, or while its ranger class sleeps (a human's earlier class),
    or for a number that is none of KINDS (a damaged sheet, or a later version's kind: left on the sheet, as the helper
    leaves it, and not asked for again)."""
    if member is None or not 0 <= member < game.PARTY_SIZE:
        return 0
    kind = enemy_of(value_of(gd, member))
    return kind if kind in KINDS and gd.class_awake(member, game.RANGER_CLASSES) else 0


def kit_line(gd, member: int) -> Optional[str]:
    """Party MEMBER's kit (GameData.kit) with its species enemy after it, None without either."""
    kind = enemy(gd, member)
    return "; ".join(part for part in (gd.kit(member), f"{LABEL}: {KINDS[kind]}" if kind else None) if part) or None


def without(gd) -> List[int]:
    """The party's members on their feet whom the map may ask for a species enemy: rangers with none. One who has just
    changed class to ranger is asked at the 2nd level instead (Daaki, 2026-12-28)."""
    def just_changed(sheet: bytes) -> bool:  # (the class a human has now stands first, the earlier ones after it)
        return (sheet[game.SHEET_RACE] == game.HUMAN and sheet[game.SHEET_CLASSES + 1] != 0
                and sheet[game.SHEET_LEVELS] < 2)
    return [m for m in range(game.PARTY_SIZE)
            if gd.in_party(m)  # (an empty place's sheet is member 0's)
            and gd.class_awake(m, game.RANGER_CLASSES) and not enemy_of(value_of(gd, m)) and not just_changed(gd.sheet(m))
            and gd.creature(m)[game.CREATURE_STATUS] in game.STATUS_ABLE]


def skipped(gd) -> List[int]:
    """The party's psionicists on their feet with psionic picks skipped."""
    return [m for m in range(game.PARTY_SIZE)
            if gd.in_party(m) and gd.class_awake(m, (game.PSIONICIST,)) and later_of(value_of(gd, m))
            and gd.creature(m)[game.CREATURE_STATUS] in game.STATUS_ABLE]


def creature_kind(gd, creature: int) -> int:
    """CREATURE's kind: a member of the party by its race alone, for its name is the player's."""
    sheet = gd.sheet(creature)
    race = sheet[game.SHEET_RACE] if len(sheet) > game.SHEET_RACE else 0
    return kind_of("" if creature < game.PARTY_SIZE else gd.creature_name(creature), race)


def to_hit(gd, attacker: Optional[int], target: Optional[int]) -> Optional[Tuple[str, int]]:
    """("species enemy", 4) for creature ATTACKER's attack on creature TARGET, as the helpers' ENEMY_HIT; else None."""
    kind = enemy(gd, attacker) if target is not None else 0
    return ("species enemy", TO_HIT) if kind and creature_kind(gd, target) == kind else None


MARK = b"ENEMY"  # (the helpers' ENEMY_BITS stand behind it, right after LARGE_BITS)
ENEMY_BYTES = sizes.MAP_COUNT // 2
OFF, REQUEST, ASKED = ENEMY_BYTES, ENEMY_BYTES + 1, ENEMY_BYTES + 2  # (after them: ENEMY_OFF, ENEMY_REQ, ENEMY_ASKED)
ENEMY_ROOM = 320
PART = ASKED + 2 + ENEMY_ROOM  # (and ENEMY_WORDS, a fixed room: where the next part of the tail starts)


def enemy_table(gd) -> bytes:
    """ENEMY_BITS for the combatants as they are now: a half byte each (the even ones the low half), bit M set when it
    is of the kind party member M has for its species enemy."""
    out = bytearray(ENEMY_BYTES)
    hated = [(1 << m, kind) for m in range(game.PARTY_SIZE) for kind in (enemy(gd, m),) if kind]
    if hated:
        for combatant, creature in gd.combatants().items():
            if 0 <= combatant < sizes.MAP_COUNT:
                kind = creature_kind(gd, creature)
                bits = sum(bit for bit, theirs in hated if theirs == kind)
                out[combatant // 2] |= bits << 4 * (combatant % 2)
    return bytes(out)


def place(guest, tsr_hdr: int) -> Optional[int]:
    """Where the helper's ENEMY_BITS are, None in one without them."""
    seg, = struct.unpack("<H", guest.read(tsr_hdr + sizes.TSR_TAIL_SEG, 2))
    off, = struct.unpack("<H", guest.read(tsr_hdr + sizes.TSR_LARGE, 2))
    at = seg * 16 + off + sizes.LARGE_BYTES
    return at + len(MARK) if seg and off and guest.read(at, len(MARK)) == MARK else None


class Enemies:
    """Keeps the helper's ENEMY_BITS and its switch, written when they change."""

    def __init__(self):
        self.on = True  # (the Options tab's switch)
        self._table: Optional[bytes] = None

    def forget(self) -> None:
        """Another game: its helper's table is as built."""
        self._table = None

    def update(self, gd, tsr_hdr: int, allow=lambda ranges: None) -> None:
        table = (enemy_table(gd) if self.on else bytes(ENEMY_BYTES)) + bytes([not self.on])
        if table == self._table:
            return
        at = place(gd.guest, tsr_hdr)
        if at is not None:
            allow([(at, len(table))])
            gd.guest.write(at, table)
            self._table = table


ASK_WAIT = 1.0  # seconds the map must have been up
PICKS_MOST = 31  # (the psionic picks a request holds)


class Asking:
    """The window asked for on the map, once a load for each ranger with no species enemy, and what was chosen on it or on
    the ones the helper opens by itself, for the log. And the window for the psionic picks skipped before the load."""

    def __init__(self):
        self.load = None  # (the load the rest is of)
        self.up: Optional[float] = None  # (since when the map has been up)
        self.had: Dict[Tuple[int, str], int] = {}  # (each member's enemy at the last look)
        self.picks: Optional[List[int]] = None  # (who is still to be asked for skipped psionic picks; None: not looked yet)

    def look(self, gd, load, at: Optional[int], ready: bool, now: float, allow=lambda ranges: None,
             enemies: bool = True) -> List[str]:
        """The lines for the enemies chosen since the last look, and the helper asked (AT: its ENEMY_BITS) to open the
        window where it is due. LOAD: a mark of the game loaded; READY: the map is up, with nothing going on; ENEMIES: the
        species enemies are switched on."""
        fresh, had = load != self.load, self.had
        self.had = {(m, gd.creature_name(m)): enemy_of(value_of(gd, m)) for m in range(game.PARTY_SIZE)
                    if gd.in_party(m) and gd.class_awake(m, game.RANGER_CLASSES)}
        if fresh:
            self.load, self.up, self.picks = load, None, None
        said = [] if fresh else [f"{name}'s species enemy: {KINDS[kind]}. +4 to hit them from now on."
                                 for (m, name), kind in self.had.items()
                                 if kind in KINDS and had.get((m, name)) == 0]
        if at is None:
            return said
        allow([(at + REQUEST, 3)])
        if fresh:
            gd.guest.write(at + ASKED, bytes(2))
        self.up = (now if self.up is None else self.up) if ready else None
        if self.up is not None and now - self.up >= ASK_WAIT:
            request, asked = struct.unpack("<BH", gd.guest.read(at + REQUEST, 3))
            if self.picks is None:  # (those a level up in this load leaves wait for the next)
                self.picks = skipped(gd)
            due = [m for m in without(gd) if not asked >> m & 1] if enemies else []
            later = [m for m in skipped(gd) if m in self.picks]
            if request or not due and not later:
                return said
            if later:
                picks = min(later_of(value_of(gd, later[0])), PICKS_MOST)
                self.picks.remove(later[0])
            gd.guest.write(at + REQUEST, bytes([later[0] + 1 | picks << 3 if later else due[0] + 1]))
            self.up = None
        return said
