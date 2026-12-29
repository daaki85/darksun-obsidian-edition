"""Wake of the Ravager's view put back on the party after a saved game is loaded, or a door out of an added map.

The game keeps the map's limits (the part of the map the view may show, set by a door or a way out: DS:14D7h to 14DDh)
not in the save but in the roster file, numbered by the save's slot. A save copied under another number, or played with
another roster file, gets that slot's limits instead: the view stood on another place, in the colors of where the party
was, and the party was nowhere to be seen until it walked in. Limits the party's leader stands outside of can't be the
save's own, so the whole map takes their place. Only the ones the load left: once a script sets others, or the party goes
to another area, they are the game's own again.

A map of rooms, such as the Mines, starts with one room's limits, and the game's own doors set the right room's after the
move. A door or a trigger of an added map (areas.py) can't know the rooms, so the same is done for a party that comes from
one: the first room was all that showed, with the party elsewhere.

The view is moved by DSCLOG2's PAN (targeting.TSR_PAN), through the game's own routine.
"""

import struct
import time
from typing import Optional, Tuple

from . import areas, targeting

LIMITS = 0x14D7  # DS: the least x and y, and the most, in the map's pixels
WHOLE_MAP = (0, 0, 2048, 1568)
SQUARE = 16
VIEW_W, VIEW_H = 320, 200
STILL = 1.0  # (seconds the view stands elsewhere before it is moved: the game may center it itself, and both moves add up)
ARRIVING = 10  # (seconds from the area's number changing: its map read, its limits set, the party placed)


def limits(gd) -> Tuple[int, int, int, int]:
    return struct.unpack("<4h", gd.guest.read(gd.ds * 16 + LIMITS, 8))


def leader_at(gd) -> Tuple[int, int]:
    """The middle of the leader's square, in the map's pixels."""
    col, row = gd.leader_square()
    return col * SQUARE + SQUARE // 2, row * SQUARE + SQUARE // 2


def on_the_map(at: Tuple[int, int]) -> bool:
    """Whether AT is a place on the map: a leader who is not placed yet, or put away for a scene, stands far outside it."""
    return 0 <= at[0] < WHOLE_MAP[2] and 0 <= at[1] < WHOLE_MAP[3]


def outside(at: Tuple[int, int], bounds: Tuple[int, int, int, int]) -> bool:
    return not (bounds[0] <= at[0] < bounds[2] and bounds[1] <= at[1] < bounds[3])


def camera(gd) -> Tuple[int, int]:
    return struct.unpack("<hh", gd.guest.read(gd.ds * 16 + targeting.CAMERA, 4))


class View:
    def __init__(self) -> None:
        self._loaded: Optional[tuple] = None  # (the region and the limits a load left)
        self._out: Optional[tuple] = None  # (where the leader stood outside the limits a pass ago: not in the middle of a move)
        self._region: Optional[int] = None  # (the area a pass ago)
        self._arriving = 0.0  # (come from an added map: until when the limits may be the map's first room's)
        self._stood: Tuple[tuple, float] = (), 0.0  # (the camera then, and since when)

    def _to_leader(self, gd, tsr_hdr: int, at: Tuple[int, int]) -> None:
        cam = camera(gd)
        pan = struct.unpack("<HH", gd.guest.read(tsr_hdr + targeting.TSR_PAN, 4))
        move = at[0] - VIEW_W // 2 - cam[0], at[1] - VIEW_H // 2 - cam[1]
        gd.guest.write(tsr_hdr + targeting.TSR_PAN, struct.pack("<HH", *((p + m) & 0xFFFF for p, m in zip(pan, move))))

    def update(self, gd, tsr_hdr: int, loading: bool) -> None:
        """A pass on the map, no window or talk up. LOADING: a saved game was read in a moment ago."""
        now_at = gd.region(), limits(gd)
        if now_at[0] != self._region:
            added = areas.FREE["wotr"]
            come = not loading and self._region in added and now_at[0] not in added
            self._arriving = time.monotonic() + ARRIVING if come else 0.0
            self._region = now_at[0]
        arriving = time.monotonic() < self._arriving
        if loading or arriving:
            self._loaded = now_at
        elif self._loaded is not None and self._loaded != now_at:
            self._loaded = None
        at = leader_at(gd)
        out = self._loaded is not None and not gd.in_combat() and on_the_map(at) and outside(at, now_at[1])
        if out and self._out == (at, now_at):
            gd.guest.write(gd.ds * 16 + LIMITS, struct.pack("<4h", *WHOLE_MAP))
            self._loaded = None
            if not arriving:
                self._to_leader(gd, tsr_hdr, at)
        self._out = (at, now_at) if out else None
        if arriving and not out and on_the_map(at):
            self._follow(gd, tsr_hdr, at)

    def _follow(self, gd, tsr_hdr: int, at: Tuple[int, int]) -> None:
        """The view to the leader once it has stood still without them."""
        cam, now = camera(gd), time.monotonic()
        if cam != self._stood[0] or not outside(at, (cam[0], cam[1], cam[0] + VIEW_W, cam[1] + VIEW_H)):
            self._stood = cam, now
        elif now - self._stood[1] >= STILL:
            self._to_leader(gd, tsr_hdr, at)
            self._stood = cam, now
