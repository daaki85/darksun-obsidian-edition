"""The Ring +1: an item of the Loader's own, on the dying prisoner in the arena.

The arena has two bound prisoners with one face (portrait 118), both talked to by script 5: object 318, the "Tied-up
Prisoner", is Semyon (semyon.py); this one, object 1202, a thing of the map's with no name, by the vulture's post, is
dead at the first drink or the first cut rope.

The game has a plain "Ring" item type that nothing in it has a plus on. The dice log's
patched game makes a worn ring's plus better AC and saving throws (DSCLOG's PROBE_RING_AC
and PROBE_RING_SAVE). When he dies (cut from his bonds, or killed where he
hangs), the game leaves his body, which can't be opened: looking at it, the arena's script
says "There is nothing on the body." While the ring is still to be found, the Loader has
DSCLOG show SEARCH_TEXT instead of that line (its text swap), and then puts the ring in the
leader's backpack (give_ring): an item record from the game's free list. Once the party has
it, the game keeps and saves it like any other item.

Finding it is worth XP_REWARD XP to the one who searched, given as the game gives its quests'
XP to one person (with_xp): its window, "Gerakis receives 50 experience points!", and the
sound of a quest done, as the cooked vulture's meal (vulture.py).
"""

import struct
import time
from collections import deque
from typing import Deque, List, Optional, Set, Tuple

from . import game, itemgate
from .game import GameData

ARENA = 0x2A
NOTHING = "There is nothing on the body."  # the arena script's line for his body
SEARCH_TEXT = ("Searching the body, you find a ring sewn into his loincloth: a Ring of Protection +1 "
               "(+1 AC, +1 on saves).")
POSITIONS, POSITION_SIZE = 0x669D, 32  # DS: each object's x, y first
THING_COUNT = 0x208  # objects 0-519; 320-519 are handed out from a free list
DYNAMIC_THINGS = 200  # (those 320-519)
FREE_THINGS, THINGS_USED = 0x4D72, 0x4C48  # DS: that list's first, and how many are out
FREE_ITEMS = 0x4D76  # DS: the first free item record (each names the next at +04h)
ITEM_CONTENTS = 0x08
# What the Loader leaves the game of its free lists: it makes an item list or takes an item record
# only with more than this many free, so the game's own (a body's things as one dies, a spell's
# items, a drop) never find them empty because of the Loader's (people.py dresses everyone)
RESERVE = 20
# The Loader's own takings from that list (and givings back), the last ones: (time, item, what for).
# Kept to look at while debugging; no report reads it (itemwatch.py's, on an item gone missing, has its own)
TAKEN: Deque[Tuple[float, int, str]] = deque(maxlen=30)


def took(item: int, what: str) -> None:
    TAKEN.append((time.time(), item, what))
# Its name, in the first of the entries DSCLOG adds after the game's 322 (names.py): the
# inventory screen shows the name alone, the box an item's Look opens shows it with the plus
# after it ("%Fs%+d": "Ring/Protection+1").
NAME_ENTRY = 0x142
NAME = b"Ring/Protection"  # the game's own way of shortening ("Helm/Contempltn")
# The box an item's Look opens is only so wide: the game's own names are at most 15 letters
# long (with its plus after them), and longer ones run out of it
NAME_FIT = 15
# The items the rule changes once named for what they gave (before the item box showed it: a
# helm's AC as its AC BONUS line): entry, the game's own name, rule, what the name said. NO_RULE
# for all now (never on), so their names go back to the game's
NO_RULE = 0
RULE_NAMES = ((6, "Helm", NO_RULE, " (AC 1)"), (145, "Dapartea's Helm", NO_RULE, " (AC 1)"),
              (107, "Helm/Contempltn", NO_RULE, " (AC 1)"), (236, "Helm of Might", NO_RULE, " (AC 1)"),
              (43, "Boots", NO_RULE, " (Speed+1)"), (286, "Serpent Boots", NO_RULE, " (Speed+1)"))
# what earlier versions named them: boots gave a move in a fight once, a rule since gone (NO_RULE:
# never on, so their names go back to the game's)
OLD_EXTRAS = (" (+1 Move)",)
# the game's own record for a Ring (from SEGOBJEX), not worn (slot 255), with a plus of 1
VALUE = 15000  # its price (the game's Ring's 500, made a magic ring's: its magic rings are 30,000-50,000)
RING_PICTURE = 0xFA1C  # (the plain ring's: icons.fit gives it its own, once the game has the copy)
RING = bytes.fromhex("1cfa0000" "0f27") + struct.pack("<H", VALUE) + bytes.fromhex("0f27" "6600" "00000000" "06" "ff") + \
    struct.pack("<Hb", NAME_ENTRY, 1)
MESSAGE = "{who} takes the Ring of Protection +1 (+1 AC, +1 on saves) from the dead prisoner's body."
MAX_ITEMS = 200  # items followed before giving up (a damaged list)
ITEM_RECORDS = itemgate.ITEM_RECORDS  # (the item table's records, 0-399: an index past them is a torn read)

# The XP for finding it. The arena's script (BODY_SCRIPT) says NOTHING in a routine of its own,
# at BODY_AT (clear the window, the line, wait for a click, clear): the line becomes a jump past
# the script's end, where the line, the click and the clearing come, then, the first time only
# (XP_GIVEN, set by the script), the XP: the amount, then the game's routine for one person
# (script 74 at 171: the one searching, "<name> receives 50 experience points!" and the quest's
# sound; at 135, as the vulture's meal, it is each party member). The script alone keeps the flag:
# the Loader can't, the game's flags having no place in memory outside its scripts' time.
BODY_SCRIPT, BODY_AT = 5, 6833
XP_REWARD = 50
XP_GIVEN = 783  # (the Loader's flag, set by the script)
PRINT, GOTO, SET, CALL = 0x4F, 0x64, 0x16, 0x14
XP_AMOUNT = ("var", 7, 16)  # the experience points the game's routine gives
XP_ROUTINE = (("n", 171), ("n", 74))  # (offset, script): its routine for one person


class Items:
    def __init__(self, gd: GameData):
        self.gd, self.guest = gd, gd.guest
        self.things = (gd.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
        self.items = game.far_pointer(self.guest, gd.ds, game.ITEMS_PTR)
        self.table = self.guest.read(self.things, THING_COUNT * 3)
        self._records: Optional[bytes] = None  # (the whole item table, as read while held: _held_records)
        self._records_at: Optional[Tuple[int, int]] = None  # (the hold and the writes it was read at)

    def thing(self, index: int):
        return struct.unpack_from("<Bh", self.table, index * 3)

    def item(self, index: int) -> bytes:
        """Item record INDEX (ValueError past the table's ITEM_RECORDS: a torn pointer or list,
        whose index would read, and a write through it land, up to 200 KB past the table)."""
        if not 0 <= index < ITEM_RECORDS:
            raise ValueError(f"item record {index} past the table")
        records = self._held_records()
        if records is not None:
            return records[index * game.ITEM_SIZE:(index + 1) * game.ITEM_SIZE]
        return self.guest.read(self.items + index * game.ITEM_SIZE, game.ITEM_SIZE)

    def _held_records(self) -> Optional[bytes]:
        """The whole item table in one read while the item gate holds the game still, read again after
        any write of the Loader's (GuestMemory.writes) or a new hold; None otherwise (each record read
        as asked for). A walk of every list (unlink: a sale's every item) read the records one by one
        with the game paused: 2,344 reads for a sale of nine things, which held Recompiled on Windows
        still for most of a second, its sound cut off (Daaki's videos, 2026-12-07)."""
        gate = getattr(self.guest, "item_gate", None)
        writes = getattr(self.guest, "writes", None)
        if gate is None or not isinstance(writes, int) or getattr(gate, "still", False) is not True:
            return None
        at = (gate.holds, writes)
        if self._records_at != at:
            size = ITEM_RECORDS * game.ITEM_SIZE
            records = self.guest.read(self.items, size)
            if len(records) != size:
                return None
            self._records, self._records_at = records, at
        return self._records

    def word(self, offset: int) -> int:
        return struct.unpack("<H", self.guest.read(self.gd.ds * 16 + offset, 2))[0]

    def spare_things(self, more: int = 0) -> bool:
        """More than RESERVE (and MORE beside: a batch's) things on the game's free list (its count
        out, DS:4C48h, of the 200), on a free list that never comes back to an object it passed: a
        damaged one (an object naming itself, or one before it, as the next) hands out its first again
        and again, the same object made two creatures' lists, and none is taken from it (as
        spare_items, #897; Codex's #1035)."""
        if DYNAMIC_THINGS - self.word(THINGS_USED) <= RESERVE + more:
            return False
        at, seen = self.word(FREE_THINGS), set()
        while 0 <= at < THING_COUNT:
            if at in seen:
                return False
            seen.add(at)
            at = self.thing(at)[1]
        return True

    def spare_items(self, more: int = 0) -> bool:
        """More than RESERVE (and MORE beside: a batch's) item records on the game's free list
        (walked to its end, past the item table's records: a list that comes back to a record it
        passed is damaged, and none is taken from it, since the record handed out would stay on the
        free list for the game to hand out again, #897)."""
        at, seen = self.word(FREE_ITEMS), set()
        while 0 <= at < ITEM_RECORDS:
            if at in seen:
                return False
            seen.add(at)
            at = struct.unpack_from("<H", self.item(at), game.ITEM_NEXT)[0]
        return len(seen) > RESERVE + more

    def chain(self, thing: int, inside: bool = True, _walked: Optional[Set[int]] = None):
        """The item numbers and records in the list starting at object `thing`, and (`inside`)
        in any containers in it: each object's list once, so a container whose contents lead back to
        itself or to one walked already (a damaged list) is not walked again and again (#842)."""
        if not 0 <= thing < THING_COUNT:
            return
        walked = set() if _walked is None else _walked
        if thing in walked:
            return
        walked.add(thing)
        kind, index = self.thing(thing)
        if kind != game.THING_ITEM:
            return
        for _ in range(MAX_ITEMS):
            if not 0 <= index < ITEM_RECORDS:  # (the end, 9999; or past the table: a torn list)
                return
            rec = self.item(index)
            yield index, rec
            contents, = struct.unpack_from("<H", rec, ITEM_CONTENTS)
            if inside and contents < THING_COUNT:
                yield from self.chain(contents, _walked=walked)
            index, = struct.unpack_from("<h", rec, game.ITEM_NEXT)


def held(gd: GameData) -> Items:
    """The item gate held for the pass (itemgate.hold: ItemsBusy, nothing done, if the game is
    changing its lists), then the lists read: every change to them is worked out from what is read
    after this, never before (the gate's look sees the free lists' heads, not an item the game
    moved between two lists during its wait, so a link read before it can be stale)."""
    itemgate.hold(gd)
    return Items(gd)


def is_ring(rec: bytes) -> bool:
    return struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == game.RING_TYPE and \
        struct.unpack("b", rec[game.ITEM_PLUS:game.ITEM_PLUS + 1])[0] > 0


def name_items(gd: GameData, rules: int) -> None:
    """Name the helms and boots for what the rule changes give them ("Helm (AC 1)"), or back to
    the game's own names with the rules off. Names that would be too long for the Look box stay
    the game's own; entries that hold anything else are left alone."""
    table = game.far_pointer(gd.guest, gd.ds, game.ITEM_NAMES_PTR)
    for entry, own, rule, extra in RULE_NAMES:
        at = table + entry * game.ITEM_NAME_SIZE
        text = gd.guest.read(at, game.ITEM_NAME_SIZE).split(b"\0", 1)[0].decode("cp437", "replace")
        if text not in (own, own + extra) + tuple(own + old for old in OLD_EXTRAS):
            continue
        want = own + extra if rules & rule and len(own + extra) <= NAME_FIT else own
        if text != want:
            gd.guest.write(at, want.encode("cp437").ljust(game.ITEM_NAME_SIZE, b"\0"))


def ring_needed(gd: GameData) -> bool:
    """In the arena, with no Ring +1 there yet (with the party or anywhere else in the region)."""
    it = Items(gd)
    if it.word(game.REGION) != ARENA:
        return False
    for thing in range(THING_COUNT):
        if it.thing(thing)[0] == game.THING_ITEM and any(is_ring(rec) for _, rec in it.chain(thing)):
            return False
    return True


def give_ring(gd: GameData) -> Optional[str]:
    """The ring, into the leader's backpack (or the first in the party with room). A line for
    the log, or None if there was no room or no item record to be had."""
    from . import pickpocket
    it = held(gd)
    leader = gd.whose_turn()
    order = ([leader] if leader is not None and 0 <= leader < game.PARTY_SIZE else []) + list(range(game.PARTY_SIZE))
    for member in order:
        if not gd.in_party(member):
            continue
        cell = pickpocket.free_cell(gd, it, member)
        item = it.word(FREE_ITEMS)
        if cell is None or item >= game.NO_ITEM or not it.spare_items():
            continue
        if pickpocket.party_list(gd, it, member, cell) is None:
            continue  # (no backpack list to be had: the record left free, not lost, as npcitems.add_to)
        it = Items(gd)  # (read again: the list may be new)
        item = it.word(FREE_ITEMS)
        if item >= ITEM_RECORDS:
            continue
        # (popped from the free list first: a failure after leaves a record in no list, never one
        # both in a list and still on the free list for the game to hand out again; and a give
        # that fails puts it back)
        gd.guest.write(gd.ds * 16 + FREE_ITEMS, it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
        took(item, "the Ring +1")
        gd.guest.write(it.items + item * game.ITEM_SIZE, RING)
        if pickpocket.give(gd, Items(gd), member, item, cell):
            return MESSAGE.format(who=gd.creature_name(member))
        free(gd, item, "the Ring +1 not given")
    return None


def free(gd: GameData, item: int, what: str) -> None:
    """ITEM, in no list, put back first on the game's free list of item records."""
    if not 0 <= item < ITEM_RECORDS:
        raise ValueError(f"item record {item} past the table")
    it = Items(gd)
    gd.guest.write(it.items + item * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<H", it.word(FREE_ITEMS)))
    gd.guest.write(gd.ds * 16 + FREE_ITEMS, struct.pack("<H", item))
    took(item, what)


THING_CREATURE = 2  # (a thing's kind: a creature, its index the creature's record)
FIRST_DYNAMIC = THING_COUNT - DYNAMIC_THINGS  # (320: the first thing the game hands out from its free list)


def _holders(gd: GameData, it: "Items", thing: int) -> List[int]:
    """The addresses of the words that hold THING as an item list: a creature's three list heads (each
    thing of kind 2's creature) and an item's contents (a container's)."""
    out = []
    creatures = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
    for index in range(THING_COUNT):
        kind, creature = it.thing(index)
        if kind != THING_CREATURE or not 0 <= creature < itemgate.MAX_CREATURES:
            continue
        base = creatures + creature * game.CREATURE_SIZE
        rec = gd.guest.read(base, game.CREATURE_SIZE)
        out += [base + at for at in game.CREATURE_ITEM_LISTS if struct.unpack_from("<h", rec, at)[0] == thing]
    table = gd.guest.read(it.items, ITEM_RECORDS * game.ITEM_SIZE)
    out += [it.items + index * game.ITEM_SIZE + ITEM_CONTENTS for index in range(ITEM_RECORDS)
            if struct.unpack_from("<h", table, index * game.ITEM_SIZE + ITEM_CONTENTS)[0] == thing]
    return out


def _free_thing(gd: GameData, it: "Items", thing: int) -> None:
    """THING given back as the game's own routine gives one back (DSUN's 1A0A:03C1h, by 1A0A:0391h):
    one of those it hands out (320-519) first on its free list, unless already there; any other made
    kind 0."""
    at = it.things + thing * 3
    if not FIRST_DYNAMIC <= thing < THING_COUNT:
        gd.guest.write(at, b"\0")
        return
    head = it.word(FREE_THINGS)
    index, seen = head, 0
    while 0 <= index < THING_COUNT and seen <= DYNAMIC_THINGS:  # (the routine's own look: on it already)
        if index == thing:
            return
        index, seen = it.thing(index)[1], seen + 1
    gd.guest.write(at, struct.pack("<BH", 0, head))
    gd.guest.write(gd.ds * 16 + FREE_THINGS, struct.pack("<H", thing))
    gd.guest.write(gd.ds * 16 + THINGS_USED, struct.pack("<H", max(0, it.word(THINGS_USED) - 1)))


def release_list(gd: GameData, thing: int) -> bool:
    """THING, an item list now empty (its first item 9999), given back as the game gives back a list it
    empties: each word holding it (a creature's list head, a container's contents) made 9999 and the
    thing freed (_free_thing). The game never leaves an empty list in a creature's head, and its routine
    that looks through a creature's items (DSUN 0826:0344h and 040Bh, run by a script's look at the
    party's items: a slave pens door's, for one) reads such a list's first item as item 9999, a record
    9999 x 21 bytes into the item table; in the mod's game that read led back to the leader and round
    again for good (Daaki's freeze in the slave pens, 2026-12-06: Gerakis's backpack emptied, most likely sold with S).
    False, and THING left as it is, if nothing holds it (the pointer's, a map object's chest: the
    game's own way for those) or a holder's word can't be written (the sequel's dice log writes the
    party's alone)."""
    it = Items(gd)
    if not 0 <= thing < THING_COUNT or it.thing(thing) != (game.THING_ITEM, game.NO_ITEM):
        return False
    holders = _holders(gd, it, thing)
    if not holders:
        return False
    none = struct.pack("<H", game.NO_ITEM)
    for at in holders:
        gd.guest.write(at, none)
    if any(gd.guest.read(at, 2) != none for at in holders):  # (a write dropped: the thing kept for them)
        for at in holders:
            gd.guest.write(at, struct.pack("<H", thing))
        return False
    _free_thing(gd, Items(gd), thing)
    return True


def mend_empty_lists(gd: GameData) -> List[str]:
    """Every creature's empty item list given back (release_list): those earlier Loaders left in a
    save (the last item taken from a list: unlink before 2026-12-07, the S sale, a druid's armour, kit
    gear). The names of those whose lists were mended."""
    it = Items(gd)
    creatures = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
    out = []
    for index in range(THING_COUNT):
        kind, creature = it.thing(index)
        if kind != THING_CREATURE or not 0 <= creature < itemgate.MAX_CREATURES:
            continue
        rec = gd.guest.read(creatures + creature * game.CREATURE_SIZE, game.CREATURE_SIZE)
        mended = False
        for at in game.CREATURE_ITEM_LISTS:
            head = struct.unpack_from("<h", rec, at)[0]
            if 0 <= head < THING_COUNT and it.thing(head) == (game.THING_ITEM, game.NO_ITEM) \
                    and release_list(gd, head):
                mended = True
                it = Items(gd)
        if mended:
            out.append(gd.creature_name(creature))
    return out


def with_xp(script: bytes, field_types: bytes = b"", original: Optional[bytes] = None) -> bytes:
    """The arena's script BODY_SCRIPT with the XP for finding the ring (see XP_REWARD). Nothing of
    the game's moves. ORIGINAL: the game's script SCRIPT was made from by another change (Semyon's
    exit, semyon.py: its jump doesn't decode as a whole), to find the line in. Unchanged if the
    line at BODY_AT isn't NOTHING, followed by the click and the clearing (or is already the
    jump)."""
    from . import gpl
    from .kalzith import _Script
    original = original or script
    try:
        ops = gpl.decode(original, field_types)
    except gpl.ScriptError:
        return script
    at = next((i for i, o in enumerate(ops) if o.at == BODY_AT), None)
    if at is None or at + 3 >= len(ops):
        return script
    line = ops[at]
    if script[line.at:ops[at + 3].at] != original[line.at:ops[at + 3].at]:
        return script  # (already the jump)
    if line.code != PRINT or line.args[1] != ("str", NOTHING + " ") or \
            [o.code for o in ops[at + 1:at + 3]] != [PRINT, PRINT]:
        return script
    s = _Script()
    for op in ops[at:at + 3]:  # the line (DSCLOG's text swap still finds it), the click, clear
        s.op(op.code, *op.args)
    s.when(("expr", ["(", ("var", 0x8D, XP_GIVEN), "==", ("n", 0), ")"]), lambda: (
        s.flag(XP_GIVEN, 1),
        s.op(SET, ("n", XP_REWARD), XP_AMOUNT), s.op(CALL, *XP_ROUTINE)))
    s.op(GOTO, ("n", ops[at + 3].at))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    gpl.put_jumps(out, original, field_types, [(BODY_AT, len(script))])
    return bytes(out)


def unlink(gd: GameData, it: "Items", item: int, what: str, empty: bool = False) -> bool:
    """ITEM taken out of whatever list holds it and given back to the game's free list of item
    records; the only one in its list only with EMPTY (a character's list then given back, its head
    9999, as the game leaves a list it empties: release_list; a container's not). The lists are read
    again after the gate is held (IT as the caller read them may be from before the game's last move:
    ring.held)."""
    if not 0 <= item < ITEM_RECORDS:
        return False
    it = held(gd)
    for thing in range(THING_COUNT):
        kind, first = it.thing(thing)
        if kind != game.THING_ITEM:
            continue
        before, index = None, first
        for _ in range(MAX_ITEMS):
            if not 0 <= index < ITEM_RECORDS:
                break
            rec = it.item(index)
            after = struct.unpack_from("<h", rec, game.ITEM_NEXT)[0]
            if index == item:
                head = it.word(FREE_ITEMS)
                if before is None:
                    if not 0 <= after < game.NO_ITEM and not empty:
                        return False  # (the only one: left)
                    link = it.things + thing * 3 + 1
                else:
                    link = it.items + before * game.ITEM_SIZE + game.ITEM_NEXT
                gd.guest.write(link, struct.pack("<h", after))
                gd.guest.write(it.items + item * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<H", head))
                if it.word(FREE_ITEMS) != head:  # (the game's own free list moved meanwhile: left to it,
                    gd.guest.write(it.items + item * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<h", after))
                    gd.guest.write(link, struct.pack("<h", item))  # the item back in its list)
                    return False
                gd.guest.write(gd.ds * 16 + FREE_ITEMS, struct.pack("<H", item))
                took(item, what)
                if before is None and not 0 <= after < game.NO_ITEM:  # (it was all the list held)
                    if after != game.NO_ITEM:
                        gd.guest.write(link, struct.pack("<H", game.NO_ITEM))
                    release_list(gd, thing)
                return True
            before, index = index, after
    return False
