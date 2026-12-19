"""The cahulaks' rule (game.RULE_CAHULAKS; DSCLOG's CAHULAKS): a hit tangles a man-sized or smaller
target that fails a save against petrification (it loses its next turn). Shattered Lands keeps no
size for its creatures (their races and kinds mix the small and the huge), so the Loader keeps
DSCLOG's BIG up to date: a bit for each combatant that can't be tangled (why_not): too big (large or
bigger by sizes.py), with nothing a rope could tangle (a slime, a swarm, an elemental, a shadow), or
one the mod keeps from being tangled. DSCLOG itself leaves out half-giants (their race), whoever they are.

Wake of the Ravager's DSCLOG2 leaves out the half-giants and the large (its IS_LARGE, sizes.Large's LARGE_BITS),
and the Loader keeps its UNTANGLED bits (`Untangled`, in its tail, the header's +1840) for the rest of why_not's:
the shapeless and the ones kept from being tangled by name, by the sequel's names too (RAV_SHAPELESS: its "Dust
devil", "Grt Air Elem" and the like)."""

import struct
from typing import Optional

from . import game

TSR_FAR_SEG = 142  # DSCLOG's header: its far block's segment
TSR_BIG = 1840     # ... BIG's offset in it
MAP_COUNT = 520    # (combatants: map things, a bit each)
BIG_BYTES = MAP_COUNT // 8 + 1

# too big to tangle: large, huge or gargantuan (sizes.py: people by race, the rest by name)
# ... and those with no body a rope could tangle
SHAPELESS = frozenset((
    "Air Elemental", "Earth Elemental", "Water Elemental", "Fire Elemental", "Lesser Air Eleme",
    "Lesser Water Ele", "Lsr Earth Elem", "Lsr Fire Elem", "Dust Devil", "Insect Swarm",
    "Evard's Tentacle", "Dagolar Slime", "Tyrian Slime",
    # the shadows: the Shadow (kind 15) and the greater shadows (kind 13, the 6-HD Shadow too), bodiless
    # as AD&D has them
    "Shadow", "Shadow Guard", "Shadow King", "Shadow Prince", "Shadow Worker", "Cragg", "Tanelyv", "Tristram",
    "Tynan",
))
# ... Wake of the Ravager's by its names (sizes.RAV_NAMES'; its Shadow and its four elementals are named as
# here): its greater elementals, its dust devil, and Mordenkainen's Sword (a blade of force, no body)
RAV_SHAPELESS = frozenset((
    "Gr. Fire Elem", "Grt Air Elem", "Grt Earth Elem", "Grt Fire Elem", "Grtr Water Elem", "Dust devil",
    "Mordenk's Sword",
))
# ... and those the mod keeps from being tangled whatever their size: the spiders (the Dark Spider,
# the Spider Mage and the "-tunk!" princes of their kind) and other beasts of Athas
UNTANGLED = frozenset((
    "Sand Howler", "Screamer Beetle", "Xorn", "Strine", "Daggoran", "Magera", "Alita", "Dark Spider",
    "Spider Mage", "Cheee-smak-tunk!", "Churr-te-tunk!", "Click-tunk!",
))
BIG_NAMES = SHAPELESS | UNTANGLED  # (by name whatever the size; the large by sizes.py)
RAV_BIG_NAMES = BIG_NAMES | RAV_SHAPELESS  # (the sequel's: DSCLOG2's UNTANGLED)


def why_not(name: str, race: int = 0, party: bool = False) -> str:
    """Why a creature (NAME, its sheet's RACE) can't be tangled, or "" if it can. A PARTY member's name
    is the player's choice: never a monster's (a human named Shadow is tangled as any, #1141)."""
    from . import sizes
    if race == 5:  # (game.RACE_HALF_GIANT: DSCLOG's own test)
        return "too big (a half-giant)"
    if party:
        name = ""
    if name in SHAPELESS or name in RAV_SHAPELESS:
        return "nothing to tangle"
    if sizes.size(name, race) in "LHG":
        return "too big"
    if name in UNTANGLED:
        return "can't be tangled"
    return ""


def big_table(gd) -> bytes:
    """BIG for the combatants as they are now: bit N % 8 of byte N / 8 for combatant N whose
    creature is in BIG_NAMES."""
    out = bytearray(BIG_BYTES)
    for combatant, creature in gd.combatants().items():
        if not 0 <= combatant < MAP_COUNT:
            continue
        sheet = gd.sheet(creature)
        race = sheet[0x18] if len(sheet) > 0x18 else 0  # (game.SHEET_RACE)
        if why_not(gd.creature_name(creature), race, party=creature < game.PARTY_SIZE):
            out[combatant // 8] |= 1 << (combatant % 8)
    return bytes(out)


TSR_TAIL_SEG = 1834  # DSCLOG2's header: its tail's segment (sizes.TSR_TAIL_SEG) ...
TSR_UNTANGLED = TSR_BIG  # ... and its UNTANGLED bits' offset in it (DSCLOG's BIG's place in the header)


def untangled_table(gd) -> bytes:
    """DSCLOG2's UNTANGLED for the combatants as they are now: a bit for each whose creature is in RAV_BIG_NAMES
    (the large and the half-giants are IS_LARGE's)."""
    out = bytearray(BIG_BYTES)
    for combatant, creature in gd.combatants().items():
        if 0 <= combatant < MAP_COUNT and creature >= game.PARTY_SIZE and gd.creature_name(creature) in RAV_BIG_NAMES:  # (#1141)
            out[combatant // 8] |= 1 << (combatant % 8)
    return bytes(out)


class Untangled:
    """Keeps DSCLOG2's UNTANGLED (in its tail) as untangled_table has it, written only when it changes."""

    def __init__(self):
        self._table: Optional[bytes] = None

    @staticmethod
    def place(guest, tsr_hdr: int) -> Optional[int]:
        """Where UNTANGLED is, None in a DSCLOG2 from before it."""
        seg, = struct.unpack("<H", guest.read(tsr_hdr + TSR_TAIL_SEG, 2))
        off, = struct.unpack("<H", guest.read(tsr_hdr + TSR_UNTANGLED, 2))
        return seg * 16 + off if seg and off else None

    def update(self, gd, tsr_hdr: int) -> None:
        table = untangled_table(gd)
        if table == self._table:
            return
        at = self.place(gd.guest, tsr_hdr)
        if at is None:
            return
        gd.guest.write(at, table)
        self._table = table


class Big:
    """Keeps DSCLOG's BIG as big_table has it, written only when it changes."""

    def __init__(self):
        self._table: Optional[bytes] = None

    def update(self, gd, tsr_hdr: int) -> None:
        guest = gd.guest
        table = big_table(gd)
        if table == self._table:
            return
        far = struct.unpack("<H", guest.read(tsr_hdr + TSR_FAR_SEG, 2))[0] * 16
        off = struct.unpack("<H", guest.read(tsr_hdr + TSR_BIG, 2))[0]
        if not off:  # (a DSCLOG from before BIG: nothing to keep)
            return
        guest.write(far + off, table)
        self._table = table
