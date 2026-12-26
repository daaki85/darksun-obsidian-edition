"""A fire ring asks what the party wants there: the night's rest, or only a wait (both games).

The games rest eight hours as soon as a fire ring (Shattered Lands' object 1310, Wake of the Ravager's
1317) is looked at. Their program does it, with no script, so the patch there ("fire_ring", gamepatch.PATCHES and ravager.PATCHES) runs one of the
Loader's instead: a menu with the rest the ring gave before, a wait of one, two or four hours, and
one until dusk or dawn (stealth's hours of night).

A wait is the scripts' own order to rest (command 22h, action 4) with WAIT_HOURS or WAIT_UNTIL in the high
byte of its hours. DSCLOG's and DSCLOG2's REST_PRE takes it before the rest has done anything (WAIT_FAR):
the clock moves on, and nothing is healed and no spell comes back. What runs out meanwhile ends as the game
next looks at its events, as after a rest. A wait of eight hours or more counts as a rest (Daaki, 2026-12-24):
WAIT_FAR puts the hours past eight on the clock and sends the game back into its own rest for the last eight, once.

In a fight the script goes straight to the rest, which says that there is none during combat. So it does
where the ring has a script of its own that runs once the program is done with it (OWN_RINGS: the inn's
room, which counts the nights paid): a look there spends the night, so the party must get it.
"""

import struct
from typing import Dict, Optional, Tuple

from . import gpl, kalzith, quicksave, stealth

SCRIPT = {"sl": 262, "wotr": 3880}  # (in the patches' bytes too)
NARRATOR = 98
HOURS = 8
WAIT_HOURS, WAIT_UNTIL = 0x100, 0x200  # (REST_PRE's: so many hours, or until that hour of the day)
REST, PARTY = 4, 0x7FFE
IN_FIGHT, AREA = ("var", 137, 32), ("var", 137, 36)
OWN_RINGS = {"sl": (), "wotr": (50, 52, 67)}  # the areas whose master script gives the ring one (66h, 6Dh on 1317)

PROMPT = "You can rest here."
TITLE, WAIT_TITLE = "What do you do?", "How long do you wait?"
WAITS = (("  One hour.", WAIT_HOURS | 1), ("  Two hours.", WAIT_HOURS | 2), ("  Four hours.", WAIT_HOURS | 4))
DUSK, DAWN = WAIT_UNTIL | stealth.NIGHT_FROM, WAIT_UNTIL | stealth.NIGHT_UNTIL


def script(game: str) -> bytes:
    """The menu GAME's fire rings show."""
    s = kalzith._Script()  # (no kalzith.BEGIN: it ends a script run from its first byte, and the patches run this one from there)

    def rest(hours):
        s.op(gpl.DO_ACTION, ("n", REST), ("n", PARTY), ("n", hours), ("n", 0))

    def reply(hours):
        def body():
            s.leave()
            if hours:
                rest(hours)
        body.leaves = True
        return body

    def lines(rows, out, title):  # (five at most: all of them on the screen at once, the way out flush left as the game's)
        s.say(PROMPT, NARRATOR)
        s.menu([(text, body, kalzith.ALWAYS) for text, body in rows] + [(out, reply(0), kalzith.ALWAYS)], True, ("str", title))

    def wait():
        lines([(text, reply(hours)) for text, hours in WAITS], "Never mind.", WAIT_TITLE)
    wait.leaves = True  # (its replies leave both menus)

    def ask():
        s.op(0x54, ("n", 0))  # (the window's emblem, not the face of the last talk)
        lines([("  Rest for eight hours.", reply(HOURS)), ("  Wait until dusk.", reply(DUSK)),
               ("  Wait until dawn.", reply(DAWN)), ("  Wait a few hours.", wait)], "Move on.", TITLE)

    test = ["(", IN_FIGHT, "!=", ("n", 0), ")"]
    for area in OWN_RINGS[game]:
        test += ["or", "(", AREA, "==", ("n", area), ")"]
    s.when(("expr", test), lambda: rest(HOURS), ask)
    return s.bytes()


# ---- the log's lines ----

HOUR = 3600
TSR_TAIL_SEG, TAIL_READ = 1834, 0x8000  # (DSCLOG's header: its tail's segment; as much of the tail as is searched)
TRIP_MAGIC = bytes((26, 73, 80, 3, 112, 11, 31, 78, 57))  # (the start of DSCLOG's table of that name)
RIDE, BY_SKIMMER = 49, frozenset((25, 37, 12))  # the skimmer's ride and the isles only it reaches
MAZE = 21  # (under the ruins of 12: on foot)


def span(seconds: int) -> str:
    """SECONDS as the log says them: days from two on, hours, or minutes under one."""
    if seconds < HOUR * 0.99:
        count, unit = max(1, round(seconds / 60)), "minute"
    elif seconds < 48 * HOUR:
        count, unit = round(seconds / HOUR), "hour"
    else:
        count, unit = round(seconds / (24 * HOUR)), "day"
    return f"{count} {unit}{'s' * (count != 1)}"


def travelled(seconds: int, left: int, entered: int, sequel: bool = False) -> str:
    """The log's line for a trip from area LEFT to area ENTERED."""
    ends = {left, entered}
    how = ""
    if sequel:
        how = " with the caravan" if ends == {50, 59} else ""
    elif RIDE in ends or ends & BY_SKIMMER and MAZE not in ends:
        how = " by skimmer"
    return f"The party traveled {span(seconds)}{how}."


def waited(seconds: int, asked: int, rested: bool = False) -> str:
    """The log's line for a wait; RESTED: long enough to be a rest as well."""
    if not rested and seconds >= HOUR:  # (whole hours: 7 and a half are no 8, which would have been a rest)
        seconds -= seconds % HOUR
    until = {DUSK: ", until dusk", DAWN: ", until dawn"}
    return f"The party waited {span(seconds)}{until.get(asked, '')}{', and rested' if rested else ''}."


def rested(seconds: int) -> str:
    return f"The party rested {span(seconds)}."


class Ride:
    """DSCLOG's BOARDED_AT, where the skimmer's ride began, kept to the ride under way (Shattered Lands).

    The helper notes it as the party boards and reads it as they land. Loading a game runs neither, so a ride loaded during
    another one, or after one left by a load, was counted from the other's isle (#1562). It is forgotten, and the ride then
    has its own row of ROADS, on any map but the ride's, and on the ride when the clock jumps or its map, once up, is read in and
    up again: only a load does either there. (Boarding reads it once; landing starts reading with the ride's number still
    there for a moment, then the isle's: so it is told only when the map is up again.)"""
    JUMP = 60  # game seconds between two looks

    def __init__(self) -> None:
        self._hdr: Optional[int] = None
        self._at: Optional[int] = None  # (BOARDED_AT's linear address)
        self._clock: Optional[int] = None  # (the last look's, on the ride)
        self._up = self._again = False  # (the ride's map seen up; and read in after that)
        self._sought = False  # (the helper's tail was read whole, so BOARDED_AT is known, or isn't there)
        self._loaded = False  # (a load seen on this ride, with its note still to be forgotten)

    def _find(self, guest, hdr: int) -> None:
        """BOARDED_AT: the word before TRIP_MAGIC in the helper's tail. A read cut short is made again at the next look."""
        base = struct.unpack("<H", guest.read(hdr + TSR_TAIL_SEG, 2))[0] * 16
        tail = guest.read(base, TAIL_READ)
        at = tail.find(TRIP_MAGIC)
        self._at = base + at - 2 if at >= 2 else None
        self._sought = self._at is not None or len(tail) == TAIL_READ

    def look(self, guest, hdr: int, gd) -> None:
        if hdr != self._hdr:
            self._at = self._clock = None
            self._up = self._again = self._sought = self._loaded = False
            self._hdr = hdr
        if not self._sought:
            self._find(guest, hdr)
        if self._sought and self._at is None:
            return
        # (with BOARDED_AT not found yet the ride is followed all the same: a load may come first, #1619)
        boarded = struct.unpack("<H", guest.read(self._at, 2))[0] if self._at is not None else None
        clock, last = gd.game_time(), self._clock
        riding = gd.region() == RIDE  # (after BOARDED_AT: boarding between the two reads is no stale note)
        self._clock = clock if riding else None
        loaded = riding and None not in (clock, last) and not 0 <= clock - last <= self.JUMP
        if not riding:
            self._up = self._again = False
        elif gd._word(quicksave.SCREEN_IS) == quicksave.MAP_LOADS:
            self._again = self._up
        else:
            loaded = loaded or self._again
            self._up, self._again = True, False
        self._loaded = riding and (loaded or self._loaded)
        if boarded is None:
            return
        if boarded != RIDE and (self._loaded or not riding):
            guest.write(self._at, struct.pack("<H", RIDE))
        self._loaded = False


def script_chunks(game: str) -> Dict[Tuple[str, int], bytes]:
    return {("GPL ", SCRIPT[game]): script(game)}
