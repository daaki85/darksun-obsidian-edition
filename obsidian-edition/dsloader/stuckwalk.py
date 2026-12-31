"""People who walk by a script of their own, set walking again when a walk has stopped for good.

A person the region's script gives a "no orders" script (CREATE_NOORDERS_TRIGGER, 6Fh: the
Trustee's rounds of the slave pens, GPL 8 at 3767) runs it whenever they have no order; a walk
is an order (15) that ends when they get there, and the script then sends them on. One who loses
their way with the order and its goal kept is never given a new way: the game looks for one only for a
new order or a walk with no goal kept. They stand for good, the script never runs again, and a save made
then holds them so (the game's own way too: the Trustee of one save stood at a corner of his rounds, busy
for good after a talk). A save made while one walks well keeps the way too, and they walk on once it is
loaded (seen 2026-12-31). The Loader takes such an order back (0, no order) once
the person has stood still for STILL_FOR game seconds with it, out of fights; their script then
sends them on, as it would have. The count is that person's, with that script, in that place: anyone else
there, or a new script, starts it again.

The party stops a walk for good the same way (Daaki's, 2026-12-30: Mirlon, leading the party to Pehtucl, shut in
by the four who followed him). With one of the party that close (BESIDE) nobody waits so long: WAY_SHUT game seconds.

The table (DSUN's 3972:08AAh, a 13h-byte entry for each of the first 48 objects: +00h the order,
+04h the script's address, +08h its file) is the game's per-creature scripts'. Wake of the Ravager's is
at 3F49:08A7h, the same entries (its walk order stored at 1E194h as SL's at 1B047h; ravlog.rav_items
rebinds TABLE_SEG, TABLE_OFF and the map things' places)."""

import struct
from typing import Dict, List, Tuple

from . import ring

TABLE_SEG, TABLE_OFF, ENTRY, PEOPLE = 0x3972, 0x08AA, 0x13, 48  # (+ the game's load segment)
ORDER, ADDRESS, FILE = 0x00, 0x04, 0x08
WALK = 15  # the order a walk is
PARTY = 4  # (objects 0-3: the party, never theirs)
THING_CREATURE = 2  # (a thing's kind: a creature)
STILL_FOR = 30  # game seconds (about 20 s): a walk not moved on in that long has stopped
WAY_SHUT = 4  # and with the party beside them: it is they who stopped it
BESIDE = 3 * 16  # (how near one of the party is then, across and down: 3 squares)
STEP_MOST = 10  # game seconds between two looks: more is a rest or a trip, in which nobody walks, not standing still
POSITIONS, POSITION_SIZE = ring.POSITIONS, ring.POSITION_SIZE  # (DS: each map thing's x, y first)


class StuckWalkers:
    def __init__(self):
        self._still: Dict[int, Tuple[tuple, int]] = {}  # object: (whose walk and where, since)
        self._looked = 0  # (the clock at the last look)

    def forget(self) -> None:
        self._still.clear()

    def check(self, gd) -> List[str]:
        """The people set walking again this time (by name)."""
        now = gd.game_time()
        looked, self._looked = self._looked, now or 0
        if now is None or gd.in_combat():
            self._still.clear()
            return []
        if not 0 <= now - looked <= STEP_MOST:
            self._still.clear()
        base = (gd.load_seg + TABLE_SEG) * 16 + TABLE_OFF
        table = gd.guest.read(base, PEOPLE * ENTRY)
        places = gd.guest.read(gd.ds * 16 + POSITIONS, PEOPLE * POSITION_SIZE)
        it = ring.Items(gd)
        place = lambda thing: struct.unpack_from("<HH", places, thing * POSITION_SIZE)
        party = [place(thing) for thing in range(PARTY) if it.thing(thing)[0] == THING_CREATURE]
        out = []
        for thing in range(PARTY, PEOPLE):
            entry = table[thing * ENTRY:(thing + 1) * ENTRY]
            order, = struct.unpack_from("<H", entry, ORDER)
            script, = struct.unpack_from("<H", entry, FILE)
            kind, who = it.thing(thing)
            if order != WALK or not script or kind != THING_CREATURE:
                self._still.pop(thing, None)
                continue
            # (another creature in the object's place, or another script, has a walk of its own: counted afresh)
            walk = (who, entry[ADDRESS:FILE + 2], place(thing))
            was = self._still.get(thing)
            if was is None or was[0] != walk or now < was[1]:
                self._still[thing] = (walk, now)
                continue
            x, y = place(thing)
            beside = any(abs(x - px) <= BESIDE and abs(y - py) <= BESIDE for px, py in party)
            if now - was[1] >= (WAY_SHUT if beside else STILL_FOR):
                gd.guest.write(base + thing * ENTRY + ORDER, struct.pack("<H", 0))
                del self._still[thing]
                out.append(gd.creature_name(who) or f"object {thing}")
        return out
