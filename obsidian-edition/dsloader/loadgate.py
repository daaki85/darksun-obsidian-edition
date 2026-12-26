"""The party's pictures changed in the Loader's copy only while the game isn't loading one of them.

The game loads a picture (DSUN.EXE 25FA6h, the sequel's 2A568h) into the next free slot of its table: it makes the
slot's length 0, reads the picture's place and length in the file's index (29FABh, 2E7A5h: 8 bytes, one read), keeps the
length in the slot and makes that much room, then reads the place and length AGAIN (29EA4h, 2E69Bh) and the picture
there, as long as the index says by then. A longer picture that came into the index between the two was read past the end
of the room made for the old one, and the slot kept the old length: once it went through the game's store it was without
its end, and the drawing ran on for ever (#1710). No order of writing the file helps against that.

So the index is changed (the last step of gff.CopyIndex.write) with the game held still, and only when its table shows
that it isn't loading the picture: it has it already, or the next free slot's length is neither 0 nor the picture's. A
slot never used has 0 too, so it is given MARK, a length the next load takes away with its first step: MARK still there
once the game has run on a while (RAN) says that none was under way. So does any other doubt that stays the same as long;
till then the dresser tries again at each pass."""

import struct
from typing import Callable, Dict, Tuple

from .itemgate import _HELD, _pause, _resume

SLOTS_MOST, SLOT_SIZE = 300, 16  # (the game's table of pictures, both games: sprites.PICTURE_TABLE_SEG, ravdress.CACHE_SEG)
FLAGS, IN_MEMORY, FIGHTING = 0x0E, 2, 4  # (a slot's flags: its picture in memory; a CBMP, the sequel's alone)
STALE = 0xFFFE  # (sprites.STALE)
MARK = 0xFFFFFFFF
BIOS_TIMER = 0x46C
SL_CLOCK, WR_CLOCK = 0x11D6, 0x145E  # (DS: the game's own clock, 96 a second, which its map's steps go by)
RAN = 4, 20  # (of the BIOS timer's ticks, or the game's: 0.2 s of it running, far longer than it takes over a picture.
# Either, as the BIOS timer can stand still in a fight, and the game's runs only from when its map is first made)


class LoadGate:
    """The gate of a CopyIndex for GD's game, whose table of pictures is at SEGMENT:OFFSET from its load segment and
    their count at DS:COUNT; its clock is at DS:CLOCK."""

    def __init__(self, gd, segment: int, offset: int, count: int, clock: int):
        self.gd, self.segment, self.offset, self.count, self.clock = gd, segment, offset, count, clock
        self._doubt: Tuple[int, bytes] = (0, b"")  # (the count and the slots that left a doubt at the last look, ...
        self._since = (0, 0)  # ... and the two timers when they were first so)

    def __call__(self, lengths: Dict[Tuple[str, int], int], change: Callable[[], None]) -> bool:
        """CHANGE() called with the game held still, unless it may be loading one of LENGTHS ({(kind, id): the length
        the index gives it now}): then False. A game that can't be held is changed as it runs."""
        proc = getattr(self.gd.guest, "proc", None)
        paused = proc not in _HELD and _pause(proc)  # (held by the item gate already: left to it to let go)
        try:
            if paused:
                _HELD.add(proc)  # (let go too if the Loader exits now)
            if proc in _HELD and not self._clear(lengths):
                return False
            change()
            return True
        finally:
            if paused:
                _resume(proc)

    def _clear(self, lengths: Dict[Tuple[str, int], int]) -> bool:
        """Whether the game, held still, is surely not loading one of LENGTHS."""
        guest, table = self.gd.guest, (self.gd.load_seg + self.segment) * 16 + self.offset
        count, = struct.unpack("<H", guest.read(self.gd.ds * 16 + self.count, 2))
        if count > SLOTS_MOST:
            return True  # (no table yet)
        full = count == SLOTS_MOST
        raw = guest.read(table, (count + (not full)) * SLOT_SIZE)
        slots = [(*struct.unpack_from("<HI", raw, at), raw[at + FLAGS], raw[at:at + SLOT_SIZE])
                 for at in range(0, len(raw), SLOT_SIZE)]
        if full:  # (DSCLOG's PIC_REUSE: any out of memory filled again, STALE till its room is made)
            numbers = {STALE, *(n for _, n in lengths)}
            filling = [s for s in slots if s[0] in numbers and not s[2] & IN_MEMORY]
            slots = [s for s in slots if s[2] & IN_MEMORY]
        else:
            filling = [slots.pop()]
        loaded = {("CBMP" if flags & FIGHTING else "BMP ", number) for number, _, flags, _ in slots}
        missing = {length for key, length in lengths.items() if key not in loaded}
        doubt = [s for s in filling if missing and s[1] in missing | {0, MARK}]
        if not doubt:
            return True
        timers = tuple(struct.unpack("<I", guest.read(at, 4))[0] for at in (BIOS_TIMER, self.gd.ds * 16 + self.clock))
        seen = count, b"".join(s[3] for s in doubt)
        if not full and doubt[0][1] == 0:
            at = table + count * SLOT_SIZE + 2
            guest.write(at, struct.pack("<I", MARK))
            self._doubt, self._since = (count, guest.read(at - 2, SLOT_SIZE)), timers
            return False
        if seen != self._doubt:
            self._doubt, self._since = seen, timers
            return False
        return any(now - since >= ran for now, since, ran in zip(timers, self._since, RAN))
