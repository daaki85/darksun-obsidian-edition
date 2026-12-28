"""The game's memory as the crash report tells it: its far heap and the DOS memory after it.

"Out of memory in OEOpenGraph." (DSUN 23413h) is the game stopping when the map's view can't be
opened again: each time it opens (back from the USE screen, a talk, a menu) it takes a block of
60,000 bytes in one piece from the heap (farmalloc, 1DF3:00E3h's EA60h), two smaller ones, and
three pages of video memory; another screen gives them back. The heap is Borland's: its first,
last and rover segments at the runtime's 0FE7h, 0FE9h and 0FEBh (the load segment's), a free
block's size in paragraphs at +0 and the next free one at +6 (a ring); it grows into the DOS
memory after the game's block. Measured on the map with the user's save: no free block in the
heap, 53 KB of DOS memory after it (the unmodded game: 57 KB); with the overlay buffer in upper
memory (DSCLOG's PROBE_OVR_BUF) 86 KB. Making characters over and over
doesn't change that (35 made, the heap and video memory the same each time), so what used it up
in a long game is unknown: the crash report gives the last sample and the session's lowest.

The Loader can't give the game memory back (every block is the game's), but it can say when to:
with the map's view open (its flag, DS:1F82h, set) the spare memory, DOS's after the game and the
heap's free blocks, below LOW_SPARE is a line in the dice log to save and restart soon (a new
start has it all back); once more only after it has been above RECOVERED_SPARE again. Enough in
all but none of it in one piece the map's size (the largest free piece, the heap's or DOS's,
under MAP_BLOCK: the view can open again only in the place it gives back as it closes, if nothing
takes that meanwhile) is a line of its own, as often (again once a piece has been MAP_MARGIN more).
Up to 2.20.3 it was said under MAP_BLOCK + MAP_MARGIN, so a new game on Dark Sun Recompiled, its
spare memory one piece of 60,432 bytes (room for a second view), was told to restart at once. And if the
overlay buffer isn't in upper memory (DSCLOG's header +368, OVR_GIVEN, 0), a line says so: no
room there for it, the game about 33 KB the poorer (not on Dark Sun Recompiled, whose game takes
no buffer: NO_BUFFER); and likewise if the see-through tables
aren't (+1826, GHOST_SEG, 0: a DOSBox whose upper memory UMBPLUS.COM couldn't move). And once if DSCLOG found A20 off (its header's
A20_LOST: its buffers above 1 MB out of reach till it turned it on again), again if it then
couldn't.

Wake of the Ravager's log keeps the same watch (Watch(wotr=True)): the low memory line and the crash report's
samples, without the lines about one large piece, the overlay buffer, the tables and A20."""

import struct
from typing import List, NamedTuple, Optional

from .guestmem import RECOMPILED_ADDR, RECOMPILED_MARK
from .ghost import TSR_GHOST_SEG  # (DSCLOG's header: the see-through tables' block, 0 if no room)

HEAP_VARS = 0x0FE7  # first, last, rover (words, in the load segment)
MAP_BLOCK = 60000  # (what OEOpenGraph asks for in one piece)
PSP_PARAS = 0x10  # (the game's PSP is the 256 bytes before its load segment; its MCB the paragraph before)
MAP_OPEN = 0x1F82  # DS word: 1 while the map's view is open (OEOpenGraph's)
TSR_OVR_GIVEN, TSR_UMB_NEED = 368, 372  # DSCLOG's header: the overlay buffer's segment in upper
OVR_PARAS = 0x80E                       #   memory (0: not there); paragraphs it puts there
TSR_A20_LOST = 1876  # ... times A20 was found off (A20_CHECK), 8000h added if it wouldn't come on again
A20_STUCK = 0x8000
UMB_PLAIN = 0xF000 - 0xD00A  # paragraphs DOSBox's upper memory has from DSCLOG's MCB on, unmoved
LOW_SPARE, RECOVERED_SPARE = 24 * 1024, 32 * 1024  # bytes spare with the map open
MAP_MARGIN = 4 * 1024  # (SPLIT_LINE's again once the largest free piece has been MAP_BLOCK + this)
# Wake of the Ravager's: its runtime's heap words, and the byte that is 1 while its map's view is open (0 with
# the inventory up, watched in play, 2026-12-22). Its view takes its memory in smaller pieces, so no line
# about one piece the map's size; its helper has no words for the overlay buffer, the tables or A20.
RAV_HEAP_VARS, RAV_MAP_OPEN = 0x135B, 0x265C


class Memory(NamedTuple):
    heap: int  # bytes from the heap's first block to its last
    free: int  # bytes in the heap's free blocks
    largest: int  # the largest of them
    pieces: int
    dos_free: int  # DOS memory free after the game's block (bytes)
    dos_largest: int


def sample(read, load_seg: int, heap_vars: int = HEAP_VARS) -> Optional[Memory]:
    """The heap and DOS memory now (READ(address, size) -> bytes), or None if they don't read as
    a heap and an MCB chain (the game not running yet, or gone)."""
    try:
        first, last, rover = struct.unpack("<HHH", read(load_seg * 16 + heap_vars, 6))
        if not first or not last or last < first:
            return None
        sizes = []
        block = rover
        while block and len(sizes) < 2000:
            size, = struct.unpack("<H", read(block * 16, 2))
            nxt, = struct.unpack("<H", read(block * 16 + 6, 2))
            sizes.append(size * 16)
            block = nxt
            if block == rover:
                break
        else:
            if block:
                return None  # (no ring: not a heap)
        dos = []
        mcb = load_seg - PSP_PARAS - 1
        for _ in range(64):
            sig, owner, size = struct.unpack("<BHH", read(mcb * 16, 5))
            if sig not in (0x4D, 0x5A):
                return None
            if owner == 0 and mcb > load_seg:
                dos.append(size * 16)
            if sig == 0x5A:
                break
            mcb += size + 1
        return Memory((last - first) * 16, sum(sizes), max(sizes, default=0), len(sizes),
                      sum(dos), max(dos, default=0))
    except (OSError, struct.error, ValueError):
        return None


def describe(m: Memory) -> str:
    return (f"heap {m.heap // 1024} KB with {m.free // 1024} KB free in it ({m.pieces} piece{'' if m.pieces == 1 else 's'}, the largest "
            f"{m.largest} bytes); DOS memory free after the game {m.dos_free // 1024} KB (the largest piece "
            f"{m.dos_largest} bytes)")


class Watch:
    """The last sample and the session's lowest (by memory spare), for the crash report; and the
    dice log's lines about memory (notes)."""

    def __init__(self, wotr: bool = False):
        self.wotr = wotr  # (Wake of the Ravager's heap and map)
        self.last: Optional[Memory] = None
        self.lowest: Optional[Memory] = None
        self.overlay: Optional[int] = None  # the overlay buffer's segment in upper memory, 0 if not there
        self._ghost: Optional[int] = None  # the see-through tables' segment, as read (None: not yet)
        self._warned = False
        self._split_warned = False
        self._a20_said = 0  # (A20_LOST as last told)

    def take(self, read, load_seg: int, ds: Optional[int] = None, hdr: Optional[int] = None) -> List[str]:
        """A sample (READ(address, size) -> bytes); the lines for the dice log it calls for."""
        m = sample(read, load_seg, RAV_HEAP_VARS if self.wotr else HEAP_VARS)
        if m is None:
            return []
        out = []
        self.last = m
        if self.lowest is None or m.dos_free + m.free < self.lowest.dos_free + self.lowest.free:
            self.lowest = m
        # (the game's first block: the buffers are asked for by then; each word read until it reads
        # whole, apart from the other, so a failed read neither loses nor repeats a line, #1082)
        if hdr is not None and self.overlay is None:
            try:
                self.overlay, = struct.unpack("<H", read(hdr + TSR_OVR_GIVEN, 2))
            except (OSError, struct.error):
                self.overlay = None
            if self.overlay == 0 and _recompiled(read):
                self.overlay = NO_BUFFER
            if self.overlay == 0:
                out.append(OVERLAY_LOW_LINE)
        if hdr is not None and self._ghost is None:
            try:
                self._ghost, = struct.unpack("<H", read(hdr + TSR_GHOST_SEG, 2))
            except (OSError, struct.error):
                self._ghost = None
            if self._ghost == 0:
                out.append(GHOST_LOW_LINE)
        if hdr is not None:
            try:
                lost, = struct.unpack("<H", read(hdr + TSR_A20_LOST, 2))
            except (OSError, struct.error):
                lost = 0
            if lost and (not self._a20_said or (lost & A20_STUCK and not self._a20_said & A20_STUCK)):
                self._a20_said = lost
                out.append(a20_line(lost))
        try:
            if self.wotr:
                open_now = ds is not None and read(ds * 16 + RAV_MAP_OPEN, 1) == b"\1"
            else:
                open_now = ds is not None and struct.unpack("<H", read(ds * 16 + MAP_OPEN, 2))[0] == 1
        except (OSError, struct.error):
            open_now = False
        spare = m.dos_free + m.free
        if open_now and spare < LOW_SPARE and not self._warned:
            self._warned = True
            out.append(low_line(spare))
        elif spare >= RECOVERED_SPARE and open_now:
            self._warned = False
        if self.wotr:
            return out
        largest = max(m.largest, m.dos_largest)
        if open_now and spare >= LOW_SPARE and largest < MAP_BLOCK and not self._split_warned:
            self._split_warned = True
            out.append(split_line(largest, spare))
        elif open_now and largest >= MAP_BLOCK + MAP_MARGIN:
            self._split_warned = False
        return out

    def lines(self) -> list:
        if self.last is None:
            return []
        if self.wotr:
            return ["The game's memory:", "  last read: " + describe(self.last),
                    "  lowest this session: " + describe(self.lowest)]
        where = {None: "not known", 0: "in the 640 KB (no room in upper memory)",
                 NO_BUFFER: "none (Dark Sun Recompiled: every overlay already in place)"}.get(
            self.overlay, f"in upper memory ({self.overlay:04X}h)" if self.overlay else "")
        return ["The game's memory (the map's view needs a block of 60,000 bytes each time it opens):",
                "  last read: " + describe(self.last), "  lowest this session: " + describe(self.lowest),
                "  the overlay buffer (32,992 bytes): " + where]


# Dark Sun Recompiled has every overlay module in place from the start, and answers the overlay
# manager's init (which asks for the buffer, through PROBE_OVR_BUF) in a few lines of its own: the
# game takes no buffer there, so OVR_GIVEN stays 0 and that is no lack of room (2026-12-01, the
# user's first start with the Loader's window on it).
NO_BUFFER = -1


def _recompiled(read) -> bool:
    try:
        return read(RECOMPILED_ADDR, len(RECOMPILED_MARK)) == RECOMPILED_MARK
    except OSError:
        return False


OVERLAY_LOW_LINE = ("Memory: upper memory had no room for the game's overlay buffer, so it is in the game's own "
                    "640 KB: about 33 KB less room, and \"Out of memory\" more likely in long sessions. DOSBox "
                    "needs umb=true and ems=false (the Loader's config sets them).")


# (the block is ghost.py's: without it the hidden and the invisible are drawn as the game draws them, solid)
GHOST_LOW_LINE = ("Memory: upper memory had too little room for all of DSCLOG's buffers, so the hidden and the "
                  "invisible are drawn solid, not see-through, and the music may use the game's own memory. "
                  "GOG's DOSBox 0.74 and DOSBox-X have the room as the Loader starts them; this engine didn't "
                  "(another DOSBox, whose upper memory UMBPLUS.COM can't move, or Dark Sun Recompiled).")
# (Wake of the Ravager's: DSCLOG2 keeps nothing else there)
RAV_GHOST_LOW_LINE = ("Memory: upper memory had no room for the see-through figures, so the hidden and the invisible are "
                      "drawn solid. GOG's DOSBox 0.74 and DOSBox-X have the room.")


def low_line(spare: int) -> str:
    return (f"Memory is running low: {spare // 1024} KB spare with the map open. The game stops with "
            "\"Out of memory\" when it runs out: save and restart the game soon (a new start has it all back).")


def a20_line(lost: int) -> str:
    """What A20_LOST (DSCLOG's header) says: told the first time, and again if it then wouldn't
    come on."""
    if lost & A20_STUCK:
        return ("Memory: the A20 line went off and wouldn't come on again, so DSCLOG can't reach its buffers "
                "above 1 MB (the dice log's rolls, the shadows, the dust and the combat log's panel stop "
                "working). Save and restart the game.")
    return ("Memory: the A20 line was found off (something turned it off; nothing in the game does) and DSCLOG "
            "turned it on again before using its buffers above 1 MB. If anything looks wrong, save and restart "
            "the game.")


def split_line(largest: int, spare: int) -> str:
    return (f"Memory is in pieces: {spare // 1024} KB spare with the map open, but the largest piece is "
            f"{largest:,} bytes, and the map's view takes {MAP_BLOCK:,} in one piece each time it opens (it "
            "has only the place it gives back as it closes). If the game stops with \"Out of memory\", that "
            "is why: save and restart the game soon (a new start has it all in one piece).")


WATCH = Watch()  # (one game at a time: the dice log fills it, the crash report reads it)
