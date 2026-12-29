"""Looting a body (or any container) in one go: with its window open, T takes everything in it and
Shift+T all but plain weapons (the user's choice, 2026-11-11: the game makes each thing a click to
pick up and a click to put down, a body at a time).

DSCLOG's LOOT_KEY makes the key Escape, which shuts the window, and counts it (LOOT_SEQ, header
+1846) with the container's map thing (LOOT_THING, +1848: the game's DS:05E6h while the window is
open) and the mode (LOOT_MODE, +1850: 0 T, 1 Shift+T). Once the window is shut (DS:05E6h 9999
again), the dice log calls take(): each thing in the container, first to last, goes into the
backpack of the first party member, in the party's order, with a free cell (as a picked pocket's:
pickpocket.give), up and about (not dying or dead). What has no room stays in the container, and so
do plain weapons for Shift+T (a weapon with no plus and no power: the guards' bone swords). The
container's list is linked again from what stays, or given back to the game's free things when
nothing does (as the game leaves an emptied container: +08h 9999). What was taken, and what stayed,
is in the dice log, with the purse's sound.

A few containers have no list of their own: their things follow them in the list of their map thing (+04h; Shattered
Lands' Black Maze, the ceramic pot with the Serpent Boots, where T took nothing and said nothing, 2026-12-28).

Coins need no room: they go into the party's purse, as a click on them in the window does (YOU GET 350$), full
backpacks or not (the playtest's, 2026-12-27: they filled a cell of a pack, or stayed behind). The money got, or that
something had to stay, floats over the leader (Loot.word)."""

import struct
from contextlib import contextmanager
from typing import Callable, Dict, Iterator, List, NamedTuple, Optional, Tuple

from . import game, icons, itemgate, pickpocket, restrict, ring, sell
from .game import GameData
from .process import ProcessError

TSR_LOOT_SEQ, TSR_LOOT_THING, TSR_LOOT_MODE = 1846, 1848, 1850  # in DSCLOG's header
OPEN = 0x05E6  # the game's DS: the container whose window is open (NONE: none)
NONE = 9999
ALL, NO_PLAIN_WEAPONS = 0, 1
STATUS_GONE = (4, 5, 8)  # Dying, Dead, Gone
COINS = frozenset({1384, 1385, 1386, 1387, 1388, 1389, 1399})  # worldgear.NAMELESS, the ceramic piles


class Loot(NamedTuple):
    lines: List[str]  # the dice log's
    took: bool  # whether anything was taken
    word: str = ""  # a few words to float over the leader


def coins(gd: GameData, rec: bytes) -> int:
    """What item REC is worth as money: its value, times its count for a kind that stacks, in 16 bits as the game's
    click has it; 0 for what isn't money."""
    if abs(struct.unpack_from("<h", rec, 0)[0]) not in COINS:
        return 0
    value, = struct.unpack_from("<H", rec, sell.VALUE)
    typ = gd.item_type_record(rec)
    if len(typ) > restrict.TYPE_KIND_FLAGS and typ[restrict.TYPE_KIND_FLAGS] & sell.STACKS:
        value = value * struct.unpack_from("<H", rec, sell.COUNT)[0] & 0xFFFF
    return value


def release(gd: GameData, tsr_hdr: int) -> None:
    """LOOT_THING made FFFFh: the T DSCLOG counted is taken, and the next T is counted (DSCLOG holds
    one, leaving it the game's key, while one is pending: a second body's T never replaces it)."""
    gd.guest.write(tsr_hdr + TSR_LOOT_THING, struct.pack("<H", 0xFFFF))


def window_open(gd: GameData) -> bool:
    return struct.unpack("<H", gd.guest.read(gd.ds * 16 + OPEN, 2))[0] != NONE


def plain_weapon(gd: GameData, rec: bytes) -> bool:
    """A weapon (melee, missile or thrown) with no plus and no magical power."""
    if struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] >= game.NO_ITEM:
        return False
    typ = gd.item_type_record(rec)
    plus = struct.unpack_from("b", rec, game.ITEM_PLUS)[0]
    return bool(typ) and bool(typ[0] & pickpocket.WEAPON_KINDS) and plus == 0 and game.item_power(rec) == 0


def _contents(gd: GameData, it: ring.Items, thing: int) -> Optional[Tuple[int, int]]:
    """(the container's item, its list's thing) for map thing THING, or None (not a container,
    or empty). The list's thing is THING itself for a container whose things follow it there."""
    if not 0 <= thing < ring.THING_COUNT:
        return None
    kind, item = it.thing(thing)
    if kind != game.THING_ITEM or not 0 <= item < game.NO_ITEM:
        return None
    rec = it.item(item)
    contents, = struct.unpack_from("<H", rec, ring.ITEM_CONTENTS)
    if 0 <= contents < ring.THING_COUNT and it.thing(contents)[0] == game.THING_ITEM:
        return item, contents
    after, = struct.unpack_from("<H", rec, game.ITEM_NEXT)
    return (item, thing) if contents == NONE and after < ring.ITEM_RECORDS else None


def _relink(gd: GameData, it: ring.Items, container: int, contents: int, kept: List[int],
            write: Callable[[int, bytes], None]) -> None:
    """The container's list made KEPT, in order; its thing given back to the free list if empty. A list the container
    itself heads keeps it first, and its thing."""
    ds = gd.ds * 16
    if it.thing(contents)[1] == container:
        kept = [container] + kept
    if kept:
        for item, after in zip(kept, kept[1:] + [game.NO_ITEM]):
            write(it.items + item * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<H", after))
        write(it.things + contents * 3, struct.pack("<BH", game.THING_ITEM, kept[0]))
        return
    write(it.things + contents * 3, struct.pack("<BH", 0, it.word(ring.FREE_THINGS)))
    write(ds + ring.FREE_THINGS, struct.pack("<H", contents))
    write(ds + ring.THINGS_USED, struct.pack("<H", max(0, it.word(ring.THINGS_USED) - 1)))
    write(it.items + container * game.ITEM_SIZE + ring.ITEM_CONTENTS, struct.pack("<H", NONE))


@contextmanager
def _loot_writes(gd: GameData) -> Iterator[Callable[[int, bytes], None]]:
    """Restore the item lists if a bulk-loot write fails, while the caller still holds the item gate."""
    guest = gd.guest
    previous = []

    def write(at: int, data: bytes) -> None:
        old = guest.read(at, len(data))
        if len(old) != len(data):
            raise ProcessError("Could not read the previous value for a bulk-loot write")
        if old != data:
            previous.append((at, old))
            guest.write(at, data)

    try:
        yield write
    except BaseException as error:
        restore_error = None
        for at, old in reversed(previous):
            try:
                try:
                    same = guest.read(at, len(old)) == old
                except Exception:  # (the look failed: write the saved bytes all the same, #1104)
                    same = False
                if not same:
                    guest.write(at, old)
            except Exception as err:
                restore_error = err
        if restore_error is not None:
            raise ProcessError(f"Could not restore all item lists after bulk loot failed: {restore_error}") from error
        raise


def _takers(gd: GameData) -> List[int]:
    out = []
    for member in range(game.PARTY_SIZE):
        if gd.in_party(member) and gd.creature(member)[game.CREATURE_STATUS] not in STATUS_GONE:
            out.append(member)
    return out


def _destinations(gd: GameData, it: ring.Items, contents: int,
                  write: Callable[[int, bytes], None]) -> Iterator[Tuple[int, int, int]]:
    """Yield (member, list, cell) in party order, making a backpack list only when needed."""
    for member in _takers(gd):
        used = _used(gd, it, member)
        free = [cell for cell in pickpocket.BACKPACK if cell not in used]
        if not free:
            continue
        thing = pickpocket.party_list(gd, it, member, free[0], write=write)
        if thing == contents:
            raise ValueError("The container and backpack share the same item list")
        if thing is not None:
            for cell in free:
                yield member, thing, cell


def take(gd: GameData, thing: int, mode: int,
         looted: Optional[Callable[[int, int, bytes], None]] = None) -> Loot:
    """Container THING's things into the party's backpacks, its coins into the purse (mode ALL or
    NO_PLAIN_WEAPONS)."""
    # (the gate held before the lists are read: the game busy with them, ItemsBusy, tried again in
    # a later pass; what is moved worked out from them as they are with the game held still)
    itemgate.hold(gd, require_pause=True)
    it = ring.Items(gd)
    found = _contents(gd, it, thing)
    if found is None:
        return Loot([], False)
    container, contents = found
    records = {i: rec for i, rec in it.chain(contents, inside=False) if i != container}
    names = {i: gd.item_label(rec, gd.item_type_record(rec)) for i, rec in records.items()}
    plain = [i for i, rec in records.items() if mode == NO_PLAIN_WEAPONS and plain_weapon(gd, rec)]
    if plain and len(plain) == len(records):
        return Loot(["Only plain weapons there: left where they are."], False)
    purse = {i: worth for i, rec in records.items() for worth in (coins(gd, rec),) if worth}
    got: Dict[int, List[str]] = {}
    with _loot_writes(gd) as write:
        candidates = [i for i in records if i not in plain and i not in purse]
        plan = dict(zip(candidates, _destinations(gd, it, contents, write)))
        no_room = [names[i] for i in candidates if i not in plan]
        if not plan and not purse:
            return Loot(["The party's backpacks are full: nothing taken."] if records else [], False, _no_room(no_room))
        _relink(gd, it, container, contents, [i for i in records if i not in plan and i not in purse], write)
        for item, (member, destination, cell) in plan.items():
            pickpocket.link_item(it, destination, item, cell, write)
            got.setdefault(member, []).append(names[item])
        if purse:
            _spend(gd, it, list(purse), write)
            gd.add_money(sum(purse.values()), write)
    for item in plan:
        icons.fit(gd, item)
        if looted is not None:
            looted(item, plan[item][0], it.item(item))
    for item in purse:
        ring.took(item, "coins into the purse")
    lines = [f"{gd.creature_name(m)} takes {_listed(n)}" for m, n in got.items()]
    if purse:
        lines.append(f"Into the purse: {sum(purse.values()):,} ceramic pieces")
    if no_room:
        lines.append(f"No room in the backpacks for: {_listed(no_room)}")
    if plain:
        lines.append(f"Plain weapons left: {_listed([names[i] for i in plain])}")
    return Loot(lines, True, _no_room(no_room) or (f"You get {sum(purse.values())}$" if purse else ""))


def _no_room(names: List[str]) -> str:
    if len(names) > 1:
        return f"No room for {len(names)} things"
    return f"No room: {names[0]}" if names else ""


def _spend(gd: GameData, it: ring.Items, items: List[int], write: Callable[[int, bytes], None]) -> None:
    """ITEMS' records, in no list any more, put back first on the game's free list of them (ring.free's)."""
    head = it.word(ring.FREE_ITEMS)
    for item in items:
        write(it.items + item * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<H", head))
        head = item
    write(gd.ds * 16 + ring.FREE_ITEMS, struct.pack("<H", head))


def _listed(names: List[str]) -> str:
    """NAMES in their order, a name more than once given once with how many: "Guava (4)"."""
    counts: Dict[str, int] = {}
    for name in names:
        counts[name] = counts.get(name, 0) + 1
    return ", ".join(f"{name} ({n})" if n > 1 else name for name, n in counts.items())


def _used(gd: GameData, it: ring.Items, member: int) -> set:
    rec = gd.creature(member)
    used = set()
    for offset in game.CREATURE_ITEM_LISTS:
        thing, = struct.unpack_from("<h", rec, offset)
        used.update(data[game.ITEM_SLOT] for _, data in it.chain(thing, inside=False))
    return used
