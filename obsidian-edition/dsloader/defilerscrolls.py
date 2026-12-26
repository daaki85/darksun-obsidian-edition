"""Defilers' scrolls: a defiler in a fight may carry a scroll of a preserver spell, dropped where it dies.

The game puts all a creature carries in a pile where it falls, in the same step as its hit points
reach 0 (seen in the arena's opening fight: the Defiler's lists emptied and its things on the
ground before the Loader's next look), so a scroll can't be added at the death itself. Instead,
each defiler (a creature of one of the game's objects whose record has the defiler's class, 18:
DEFILER_OBJECTS) is rolled for once in each fight it is seen in (the rolls are forgotten as each
fight ends),
alive: d100, CHANCE or less and it carries a scroll of a random preserver spell, which the game
drops with the rest of its things when it dies. Kalzith keeps his own loot (kalzith.loot). Only one on
the map: the game leaves the records of an earlier area's people behind, their lists the numbers of what
is others' now, so a scroll given to such a one would land in somebody else's pack (#1550). (The areas' own
leaving blanks a record's object number too, which alone kept them out: playtest/logs/2026-12-24-left-defilers.md.)

The roll is remembered for the fight (by area, creature and name) and forgotten when it ends or a
game is loaded: a fight played again from a save is rolled again, as the death is a new one. A defiler
already carrying such a scroll (a save made mid-fight) gets no second. The dice log doesn't show
the roll: what a defiler carries is for the party to find on its body.

The scroll is the game's own kind of item (kalzith.scroll), of the game's first scroll object, 1400
(one the game teaches from when right-clicked: 1400-1499): the spell is the item's own, so one
object serves every spell; priced as the game prices its scrolls, 3000 a spell level.

In Wake of the Ravager (ravlog.rav_items rebinds the names below) the defilers are the sequel's objects
whose records have the class (RAV_DEFILER_OBJECTS in ravlog), the spells its wizard spells of levels 1 to 9
and the mod's new ones, and the scroll the sequel's kind that teaches: a spellbook (ravlog.rav_book, of the
sequel's first spellbook object, which no defiler carries), 3000 a level as its own books.
"""

import random
import struct
from typing import Callable, Iterable, List, Optional, Set, Tuple

from . import game, itemgate, kalzith, npcitems

CHANCE = 5  # percent
DEFILER_CLASS = 18  # (a sheet's classes, SHEET_CLASSES: the defilers', which no party member has)
# The game's objects whose records (SEGOBJEX.GFF's RDFF) have that class: Balkazar (14, 72), the
# Troop Leader (18), Tara (24), Wyrmias (32), the thri-kreen Click-tu, Cheee-sm and Churr-te (38,
# 40, 52), the Dark Spiders (53, 54, 147, 255), the Hermit (81), the Spider Mother (161) and the
# arena's Defilers (258, 296). Known by a creature's object (CREATURE_OBJECT), not the class on its
# character sheet: the game hands sheets on from one creature to the next, so a sheet can still be
# a defiler's under another (one of Scar's henchmen was given a scroll so).
DEFILER_OBJECTS = frozenset((14, 18, 24, 32, 38, 40, 52, 53, 54, 72, 81, 147, 161, 255, 258, 296))
CREATURE_OBJECT = 0x06  # (a creature record's object, negated: the record's copy of RDFF's +10h)
SCROLL_OBJECT = kalzith.SCROLL_FROM  # (the game's first scroll object, whose picture all scrolls share)
PRICE_PER_LEVEL = 3000
WIZARD_SPELLS = range(0, 69)  # (the game's wizard spells: 0-68, of levels 1 to 5)
MOST_LEVEL = 5  # (the highest wizard spell level: the sequel's 9)
NEW: Optional[Iterable[int]] = None  # (the new spells the rule adds: None, game.NEW_SPELLS; the sequel's own)
MAKE: Optional[Callable[[int, int], bytes]] = None  # (the scroll's record, SPELL and its PRICE: None, the
# game's scroll object's, kalzith.scroll; the sequel's spellbook)
SEEN = 128  # creature records looked at (as kalzith.CREATURES_SEEN)
DEAD_STATUS = kalzith.DEAD_STATUS


def scroll(spell: int, level: int) -> bytes:
    """A scroll item teaching SPELL (of spell level LEVEL), of the game's scroll object."""
    if MAKE is not None:
        return MAKE(spell, PRICE_PER_LEVEL * max(level, 1))
    rec = bytearray(kalzith.scroll(spell, PRICE_PER_LEVEL * max(level, 1)))
    struct.pack_into("<h", rec, kalzith.ITEM_OBJECT, -SCROLL_OBJECT)
    return bytes(rec)


def is_ours(rec: bytes) -> bool:
    """An item record of a defiler's scroll (the game's scroll object)."""
    return len(rec) >= 2 and struct.unpack_from("<h", rec, kalzith.ITEM_OBJECT)[0] == -SCROLL_OBJECT


def spells(levels: Callable[[int], int], new_spells: bool) -> List[int]:
    """The preserver spells a scroll may be of: the game's wizard spells and, with their rule on,
    the new ones the game has set up (a spell level of 1 to MOST_LEVEL in its table)."""
    new = sorted(game.NEW_SPELLS if NEW is None else NEW)
    pool: Iterable[int] = list(WIZARD_SPELLS) + (new if new_spells else [])
    return [spell for spell in pool if 1 <= levels(spell) <= MOST_LEVEL]


class DefilerScrolls:
    def __init__(self, chance: int = CHANCE):
        self.chance = chance
        self.rolled: Set[Tuple[int, int, bytes]] = set()  # (area, creature, name) rolled for
        self.defilers: dict = {}  # (area, creature, name) -> whether its sheet is a defiler's
        self.given: List[Tuple[str, str]] = []  # (defiler, spell) given a scroll, for tests
        self.pending: dict = {}  # (area, creature, name) -> the spell won but not yet given (a refused write: #1136)

    def reset(self) -> None:
        """Forget the rolls (a game was loaded)."""
        self.rolled.clear()
        self.defilers.clear()
        self.given.clear()
        self.pending.clear()

    def _is_defiler(self, gd, index: int, key) -> bool:
        if key not in self.defilers:
            rec = gd.creature(index)
            obj = -struct.unpack_from("<h", rec, CREATURE_OBJECT)[0] if len(rec) >= CREATURE_OBJECT + 2 else 0
            self.defilers[key] = obj in DEFILER_OBJECTS
        return self.defilers[key]

    @staticmethod
    def _still_there(gd, index: int, rec: bytes) -> bool:
        """Whether creature INDEX is on the map and the one of REC, read before the game was held."""
        now = gd.creature(index)
        same = slice(CREATURE_OBJECT, game.CREATURE_ITEM_LISTS[-1] + 2)  # (its object and its three lists)
        return index in gd.combatants().values() and now[same] == rec[same]

    def _carries_one(self, gd, index: int) -> bool:
        from . import ring
        it = ring.Items(gd)
        rec = gd.creature(index)
        return any(is_ours(item) for offset in game.CREATURE_ITEM_LISTS
                   for _, item in it.chain(struct.unpack_from("<h", rec, offset)[0]))

    def watch(self, gd, new_spells: bool, roll: Optional[Callable[[], int]] = None,
              choose: Optional[Callable[[List[int]], int]] = None) -> List[str]:
        """In a fight, each living defiler not yet rolled for: d100 (ROLL), and at CHANCE or less a
        scroll of a spell (CHOOSE among spells()) put in its pack (noted in GIVEN). No lines for the
        log: the roll would tell the player what the body holds before the fight is won."""
        if not gd.in_combat():
            # (the fight over: its rolls forgotten, so the next fight's defilers are rolled for,
            # a new one in the same place under the same name too, as the arena's)
            self.rolled.clear()
            self.defilers.clear()
            self.pending.clear()
            return []
        roll = roll or (lambda: random.randint(1, 100))
        choose = choose or random.choice
        area = gd.region()
        here = set(gd.combatants().values())
        self.pending = {key: spell for key, spell in self.pending.items() if key[1] in here}
        table = gd.creatures(SEEN)
        size = game.CREATURE_SIZE
        for index in range(game.PARTY_SIZE, len(table) // size):
            if index not in here:
                continue
            rec = table[index * size:(index + 1) * size]
            name = rec[game.CREATURE_NAME:game.CREATURE_NAME + 16].split(b"\0", 1)[0]
            if not name or name in (n.encode("ascii") for n in kalzith.NAMES):
                continue
            if struct.unpack_from("<h", rec, 0)[0] <= 0 or rec[game.CREATURE_STATUS] in DEAD_STATUS:
                continue
            key = (area, index, name)
            if key in self.pending:  # (won before, its scroll refused part way: given now, no new roll)
                itemgate.hold(gd)
                if self._still_there(gd, index, rec):
                    self._give(gd, index, key, name.decode("cp437", "replace"))
                continue
            if key in self.rolled or not self._is_defiler(gd, index, key):
                continue
            who = name.decode("cp437", "replace")
            if self._carries_one(gd, index):
                self.rolled.add(key)
                continue  # (given one before this game was saved)
            itemgate.hold(gd)  # (before the roll: the game busy with its lists, rolled for in a later pass)
            if not self._still_there(gd, index, rec) or self._carries_one(gd, index):
                continue  # (looked at again in the next pass)
            self.rolled.add(key)
            if roll() > self.chance:
                continue
            pool = spells(gd.spell_level, new_spells)
            if pool:
                self.pending[key] = choose(pool)
                self._give(gd, index, key, who)
        return []  # (the log keeps quiet: what a defiler carries is found on its body)

    def _give(self, gd, index: int, key, who: str) -> None:
        """The scroll of the spell PENDING for KEY into the defiler's pack. A write refused part way:
        those before it put back (no free record taken for nothing) and the spell kept for the next
        pass; otherwise the spell is no longer pending, given or (no room) not."""
        from . import guestmem
        spell = self.pending[key]
        with guestmem.undone_on_error(gd.guest):
            ok = npcitems.add_to(gd, index, scroll(spell, gd.spell_level(spell)))
        del self.pending[key]
        if ok:
            self.given.append((who, gd.spell_name(spell)))
