"""An effect put on a creature by the Loader, as the game keeps its own.

Two uses: the opening show's Celgor and his spells (celgor.py), and a Grey Isles item that puts a
spell on its wearer (areaitems.py's "power"), worn by one of the game's people (people.py). The game
casts a worn item's spell as the party puts the item on. When the Loader puts it on one of the
game's people nothing casts it (played 2026-12-22, the maze's ruler in his cloak), so the effect
goes on here.
"""

import struct
from typing import List, Optional

from . import game, itemgate, restrict, ring

FIRST_HANDLE = 200  # (an effect's handle of ours: no timer, it lasts the fight)
AREA_ITEMS = range(4600, 4900)  # (areaitems.prepare's objects)
ITEM_POWER = 2  # (the item record's word: the spell's number plus one, 0 for none)


def records(gd, base: int) -> Optional[List[bytes]]:
    """The effects' records at BASE, or None with no room for one more (game.EFFECTS_MAX: what is past
    them is other data) or a count that is none (read mid-change)."""
    count = gd._word(game.EFFECT_COUNT)
    if not 0 <= count < game.EFFECTS_MAX:
        return None
    data = gd.guest.read(base, count * 10)
    return [data[i:i + 10] for i in range(0, len(data), 10)]


def put_on(gd, combatant: int, effect: int, spell: int, charges: int = 0) -> Optional[bool]:
    """EFFECT of SPELL on COMBATANT with no timer, in owner order: True once it is on, False if it was on
    already, None with no room for it now."""
    base = (gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
    entries = records(gd, base)
    if entries is None:
        return None
    if any(struct.unpack_from("<h", e)[0] == combatant and e[6] == effect for e in entries):
        return False
    # (the records and their count are written back whole: the game held still from the reading to
    # the last write, so an effect it adds or ends meanwhile isn't undone)
    itemgate.hold(gd)
    entries = records(gd, base)
    if entries is None:
        return None
    handles = {e[7] for e in entries if struct.unpack_from("<h", e)[0] == combatant}
    handle = next(h for h in range(FIRST_HANDLE, 256) if h not in handles)
    at = next((i for i, e in enumerate(entries) if struct.unpack_from("<h", e)[0] > combatant), len(entries))
    entries.insert(at, struct.pack("<hhhBBBb", combatant, combatant, spell, effect, handle, charges, 0))
    gd.guest.write(base, b"".join(entries))
    gd.guest.write(gd.ds * 16 + game.EFFECT_COUNT, struct.pack("<H", len(entries)))
    return True


def of_item(record: bytes) -> Optional[int]:
    """The spell a Grey Isles item puts on its wearer, or None."""
    if -struct.unpack_from("<h", record)[0] not in AREA_ITEMS:
        return None
    power, = struct.unpack_from("<H", record, ITEM_POWER)
    return power - 1 if power else None


def wear(gd, creature: int, items: List[int]) -> None:
    """The spells of the ITEMS (their records' numbers) just put on CREATURE, one of the game's people,
    put on it too (in Shattered Lands, which has the Isles: the sequel keeps its effects elsewhere)."""
    if gd.sequel:
        return
    records_of = ring.Items(gd)
    # (a weapon's spell is cast on whoever it hits, not on its holder: a shopkeeper with the Smoking
    # Mirror in stock stood Afraid of it, played 2026-12-22)
    worn = [data for data in map(records_of.item, items) if not restrict.is_weapon(gd.item_type_record(data))]
    spells = [spell for spell in map(of_item, worn) if spell is not None]
    combatant = next((c for c, i in gd.combatants().items() if i == creature), None) if spells else None
    if combatant is None:
        return
    for spell in spells:
        effect = gd.power_effect(spell)
        if effect:
            put_on(gd, combatant, effect, spell)
