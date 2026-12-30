"""The party standing still after a saved game is loaded (both games).

Out of a fight the games send each member to a square worked out from the leader's and from the way the leader last
stepped (FACING, 0 north, on clockwise to 7): behind to the left, behind to the right, and two squares straight behind
(SL's 20AB0h, the sequel's 2437Ch: DEVELOPMENT-SCREENS.md, "Members kept off a creature's feet"). A save doesn't keep that way. After a load
from the title it is 0, after one in play whatever the last game's was, so a party saved after walking west formed up
again as if it had walked north, before the player's first move, and through a wall of fire that stood there (#1993).

So while a game is read in, the way the party's places fit best is put there. Nothing is written once the map is up:
from the leader's first step on the game keeps it itself.
"""

import struct
from typing import Dict, Optional, Sequence, Tuple

from . import game, quicksave

FACING = 0x165B  # DS word: the way the leader last stepped (the sequel's: ravlog)
KINDS_SEG, KINDS_OFF, KIND_SIZE = 0x3972, 0x0C36, 3  # the map things' kinds, 0 for an empty place
THING_FLAGS, IN_LEADER = -9, 0x80  # a map thing's flags, from its feet; its bit for a member inside the leader's figure
UP = 1  # (the status of a member the games send)
WAYS = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))  # north, then clockwise
PLACES = ((3, 1), (5, 1), (4, 2))  # each member in turn: the way from the leader's (added to FACING), and the squares

Square = Tuple[int, int]


def place(leader: Square, facing: int, nth: int) -> Square:
    """The square the game gives the NTH member after the leader."""
    turn, squares = PLACES[nth]
    x, y = WAYS[(facing + turn) % 8]
    return leader[0] + x * squares, leader[1] + y * squares


def fit(leader: Square, members: Sequence[Square], facing: int) -> int:
    """How many of the MEMBERS stand where the game would send them."""
    return sum(place(leader, facing, nth) == at for nth, at in enumerate(members))


def best_facing(leader: Square, members: Sequence[Square], now: int) -> int:
    """The way most MEMBERS fit; NOW unless another fits more."""
    return max((now, *range(8)), key=lambda facing: fit(leader, members, facing))


def members(gd) -> Dict[int, Square]:
    """The squares of the party's members the games send about, the leader among them."""
    out = {}
    for who in range(game.PARTY_SIZE):
        feet = gd.ds * 16 + gd.formation_feet + who * gd.formation_stride
        if (gd.guest.read((gd.load_seg + KINDS_SEG) * 16 + KINDS_OFF + who * KIND_SIZE, 1)[0]
                and gd.creature(who)[game.CREATURE_STATUS] == UP
                and not gd.guest.read(feet + THING_FLAGS, 1)[0] & IN_LEADER):
            x, y = struct.unpack("<HH", gd.guest.read(feet, 4))
            out[who] = x >> 4, y >> 4
    return out


def reading(gd) -> bool:
    """Whether a game may be being read in."""
    return gd._word(quicksave.SCREEN_IS) in (quicksave.AT_TITLE, quicksave.MAP_LOADS)


def keep(gd) -> Optional[int]:
    """A look while a game is read in: the way the leader faces put right, and given, if the party fits another."""
    party = members(gd)
    party.pop(gd.formation_leader(), None)
    now = gd._word(FACING)
    best = best_facing(gd.leader_square(), list(party.values()), now)
    if best == now:
        return None
    gd.guest.write(gd.ds * 16 + FACING, struct.pack("<H", best))
    return best
