"""An effect put on a creature by the Loader, as the game keeps its own.

Two uses: the opening show's Celgor and his spells (celgor.py), and a Grey Isles item that puts a
spell on its wearer (areaitems.py's "power"), worn by one of the game's people (people.py). The game
casts a worn item's spell as the party puts the item on. When the Loader puts it on one of the
game's people nothing casts it (played 2026-12-22, the maze's ruler in his cloak), so the effect
goes on here (`keep`, each pass).
"""

import struct
import time
from typing import Dict, List, Optional, Tuple

from . import game, itemgate, restrict, ring

FIRST_HANDLE = 200  # (an effect's handle of ours: no timer, it lasts the fight)
AREA_ITEMS = range(4600, 4900)  # (areaitems.prepare's objects)
NEW = -1, 0.0  # (what `keep` takes for someone just seen)
SETTLED = 3  # (seconds a person keeps their number before their spell goes on)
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
    on = lambda: any(struct.unpack_from("<h", e)[0] == combatant and e[6] == effect for e in entries)
    if on():
        return False
    # (the records and their count are written back whole: the game held still from the reading to
    # the last write, so an effect it adds or ends meanwhile isn't undone)
    itemgate.hold(gd)
    entries = records(gd, base)
    if entries is None:
        return None
    if on():  # (cast while the Loader waited for the game to hold still, #1776)
        return False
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


def worn(gd, creature: int) -> List[int]:
    """The spells of the Grey Isles items CREATURE, one of the game's people, has on (in Shattered Lands,
    which has the Isles: the sequel keeps its effects elsewhere)."""
    if gd.sequel:
        return []
    items, rec = ring.Items(gd), gd.creature(creature)
    on = [data for offset in game.CREATURE_ITEM_LISTS[:2]
          for _, data in items.chain(struct.unpack_from("<h", rec, offset)[0], inside=False)]
    # (a weapon's spell is cast on whoever it hits, not on its holder: a shopkeeper with the Smoking
    # Mirror in stock stood Afraid of it, played 2026-12-22)
    return [spell for spell, data in ((of_item(data), data) for data in on)
            if spell is not None and not restrict.is_weapon(gd.item_type_record(data))]


def keep(gd, wearers: Dict[int, Tuple[int, float]]) -> Dict[int, Tuple[int, float]]:
    """The spells of what the WEARERS have on, put on each of them (creature: its combatant number, and
    when it was first seen under it), and off whoever has a wearer's old number. Returns the same for
    the next pass.

    A map numbers its things afresh while its people arrive, and the game moves an effect with its owner
    only part of the time: Maxtlixoco's helm had put its Blur on a Jaguar Warrior (played, 2026-12-23). So a
    spell waits for a number that has stood SETTLED seconds, and is looked at again each pass. The game keeps no effect
    of a map left behind, but the people there keep their gear on: a second visit needs it as well."""
    numbers = {i: c for c, i in gd.combatants().items()}
    clock = time.monotonic()
    now = {creature: (numbers[creature], since if was == numbers[creature] else clock)
           for creature, (was, since) in wearers.items() if creature in numbers}
    wanted, spells = {}, set()
    for creature, (number, since) in now.items():
        for spell in worn(gd, creature):
            effect = gd.power_effect(spell)
            if effect:
                spells.add((spell, effect))
                if clock - since >= SETTLED:
                    wanted[number, effect] = spell
    base = (gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
    def stray(entry):
        owner, _, spell, effect, handle, _, _ = struct.unpack("<hhhBBBb", entry)
        return handle >= FIRST_HANDLE and (spell, effect) in spells and (owner, effect) not in wanted
    if any(map(stray, records(gd, base) or ())):
        itemgate.hold(gd)
        entries = records(gd, base)
        if entries is not None:
            entries = [entry for entry in entries if not stray(entry)]
            gd.guest.write(base, b"".join(entries))
            gd.guest.write(gd.ds * 16 + game.EFFECT_COUNT, struct.pack("<H", len(entries)))
    for (number, effect), spell in wanted.items():
        put_on(gd, number, effect, spell)
    return now
