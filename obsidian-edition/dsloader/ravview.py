"""Wake of the Ravager's view put back on the party after a saved game is loaded.

The game keeps the map's limits (the part of the map the view may show, set by a door or a way out: DS:14D7h to 14DDh)
not in the save but in the roster file, numbered by the save's slot. A save copied under another number, or played with
another roster file, gets that slot's limits instead: the view stood on another place, in the colors of where the party
was, and the party was nowhere to be seen until it walked in. Limits the party's leader stands outside of can't be the
save's own, so the whole map takes their place. Only the ones the load left: once a script sets others, or the party goes
to another area, they are the game's own again.

The view is moved by DSCLOG2's PAN (targeting.TSR_PAN), through the game's own routine.
"""

import struct
from typing import Optional, Tuple

from . import targeting

LIMITS = 0x14D7  # DS: the least x and y, and the most, in the map's pixels
WHOLE_MAP = (0, 0, 2048, 1568)
SQUARE = 16
VIEW_W, VIEW_H = 320, 200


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
        self._out = False  # (the leader outside the limits a pass ago too: not one caught in the middle of a move)

    def _to_leader(self, gd, tsr_hdr: int, at: Tuple[int, int]) -> None:
        cam = camera(gd)
        pan = struct.unpack("<HH", gd.guest.read(tsr_hdr + targeting.TSR_PAN, 4))
        move = at[0] - VIEW_W // 2 - cam[0], at[1] - VIEW_H // 2 - cam[1]
        gd.guest.write(tsr_hdr + targeting.TSR_PAN, struct.pack("<HH", *((p + m) & 0xFFFF for p, m in zip(pan, move))))

    def update(self, gd, tsr_hdr: int, loading: bool) -> None:
        """A pass on the map, no window or talk up. LOADING: a saved game was read in a moment ago."""
        now_at = gd.region(), limits(gd)
        if loading:
            self._loaded = now_at
        elif self._loaded is not None and self._loaded != now_at:
            self._loaded = None
        at = leader_at(gd)
        out = self._loaded is not None and not gd.in_combat() and on_the_map(at) and outside(at, now_at[1])
        if out and self._out:
            gd.guest.write(gd.ds * 16 + LIMITS, struct.pack("<4h", *WHOLE_MAP))
            self._loaded = None
            self._to_leader(gd, tsr_hdr, at)
        self._out = out
