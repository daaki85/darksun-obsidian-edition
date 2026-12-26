"""The threatened squares: in a fight, on a party member's turn, which squares a walk to would draw an
attack of opportunity (DSCLOG's and DSCLOG2's ATTACKS OF OPPORTUNITY), marked red among the squares in
reach (squares.py, R) and counted over the member while the walk arrow rests on one ("2 attacks of
opportunity"), whether or not the squares are shown.

The helpers' rule, as the Loader works it out here:
- a foe strikes a mover whose step takes it from a square beside the foe (one square, diagonals too: the
  greater of the two distances 1) to one that isn't;
- the foe must have a blow left this round (its may-react byte, the game's 3931h:231h + its creature in SL,
  3E71h:B1Ah in the sequel, filled as its turn starts: AOO_ROUND), be neither helpless (game.helpless) nor
  Afraid, and not have struck this mover since its own turn (the helper's AOO_PAIRS: a word a blow, the
  striker's creature then the mover's, FFFFh free);
- the walk goes the way the game's route to a click goes: its diagonal steps first, then its straight ones
  (squares.py). Round a wall or a figure the game's route can differ: the count is then the straight way's.
A foe strikes a mover once at most, so the count is the foes the way leaves.

The helper's header gives where AOO_PAIRS is (SL: in its segment, +146; the sequel: in its tail, +2030) and
SQ_AOO, the bitmap of SQ_MAP's squares to draw red (both in the tail: SL +208, the sequel +2032); a helper
without them (0, or a build before them) gets no red squares and the count still shows.
"""

import struct
from typing import Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

from . import game, squares

TSR_AOO_PAIRS_OFF, TSR_SQ_AOO_OFF = 146, 208  # DSCLOG's header (the sequel's: ravlog's RAV_FIGHT_KEYS)
PAIRS_IN_TAIL = False  # (SL's AOO_PAIRS is in DSCLOG's segment; DSCLOG2's in its tail)
TSR_HDR_OFF, TSR_TAIL_SEG = 20, 1834  # (where the header is in the segment; the tail's segment)
PAIRS = 16
REACT_SEG, REACT_OFF = 0x3931, 0x231  # the may-react bytes: a creature's blows left this round
BLOWS = 0x7F  # (... the byte's top bit its Guard: DSCLOG's AOO_GUARD)
CREATURES = 42  # (the bytes 231h-25Ah: 25Bh is the character on show)
POSITIONS, POSITION_SIZE = game.POSITIONS, 32
FREE = 0xFFFF
AGAIN = 0.25  # seconds the threats read are kept for the count over the member (Count)

Square = Tuple[int, int]


def apart(a: Square, b: Square) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def route(start: Square, end: Square) -> List[Square]:
    """The squares the game's route to a click on END goes by, from START (START first): diagonal steps
    first, then straight ones."""
    x, y = start
    out = [start]
    while (x, y) != end:  # (a step each way at once while both are left: diagonal, then straight)
        x += (end[0] > x) - (end[0] < x)
        y += (end[1] > y) - (end[1] < y)
        out.append((x, y))
    return out


def blows(way: Sequence[Square], foes: Dict[int, Square]) -> FrozenSet[int]:
    """The foes (of FOES, combatant -> square) a walk along WAY draws a blow from."""
    out = set()
    for a, b in zip(way, way[1:]):
        for foe, at in foes.items():
            if apart(a, at) == 1 and apart(b, at) > 1:
                out.add(foe)
    return frozenset(out)


def _word(guest, at: int) -> int:
    return struct.unpack("<H", guest.read(at, 2))[0]


def pairs(gd, tsr_hdr: int) -> Optional[Set[int]]:
    """AOO_PAIRS as the helper has it (words, striker's creature + 256 x mover's), None if it has none."""
    guest = gd.guest
    off = _word(guest, tsr_hdr + TSR_AOO_PAIRS_OFF)
    if not off:
        return None
    if PAIRS_IN_TAIL:
        at = _word(guest, tsr_hdr + TSR_TAIL_SEG) * 16 + off
    else:
        at = tsr_hdr - _word(guest, tsr_hdr + TSR_HDR_OFF) + off
    data = guest.read(at, PAIRS * 2)
    return {w for w in struct.unpack(f"<{PAIRS}H", data) if w != FREE}


def threats(gd, tsr_hdr: int, mover: int, enemies: Sequence[int]) -> Dict[int, Square]:
    """The foes of ENEMIES that may strike combatant MOVER now, with their squares."""
    target = gd.combatant_creature(mover)
    struck = pairs(gd, tsr_hdr)
    if target is None or struck is None:
        return {}
    guest = gd.guest
    react = guest.read((gd.load_seg + REACT_SEG) * 16 + REACT_OFF, CREATURES)
    effects = gd.effects()  # (Afraid, Paralyzed or Petrified: game.helpless's test, the effects read once)
    held = {e.owner for e in effects if e.id in (game.AFRAID_EFFECT, game.PARALYZED_EFFECT, game.PETRIFIED_EFFECT)}
    out = {}
    for foe in enemies:
        creature = gd.combatant_creature(foe)
        if creature is None or not 0 <= creature < CREATURES or not react[creature] & BLOWS:
            continue
        if creature | target << 8 in struck or foe in held:
            continue
        rec = gd.creature(creature)
        if len(rec) > game.CREATURE_STATUS and rec[game.CREATURE_STATUS] == game.OUT_COLD:
            continue
        x, y = struct.unpack("<HH", guest.read(gd.ds * 16 + POSITIONS + foe * POSITION_SIZE, 4))
        out[foe] = (x >> 4, y >> 4)
    return out


def bitmap(reach: Set[Square], start: Square, foes: Dict[int, Square], col: int, row: int) -> bytes:
    """SQ_AOO: SQ_MAP's layout without its origin (squares.bitmap's, round COL, ROW), a bit for each
    square of REACH a walk to from START draws a blow."""
    full = squares.bitmap({s for s in reach if blows(route(start, s), foes)} if foes else set(), col, row)
    return full[2:]


def sq_aoo_at(guest, tsr_hdr: int) -> Optional[int]:
    """Where SQ_AOO is (the helper's tail), None in a helper without it."""
    off = _word(guest, tsr_hdr + TSR_SQ_AOO_OFF)
    tail = _word(guest, tsr_hdr + TSR_TAIL_SEG)
    return tail * 16 + off if off and tail else None


def count_line(n: int) -> str:
    return f"{n} attack{'' if n == 1 else 's'} of opportunity"


class Count:
    """The count over the party member whose turn it is while the walk arrow rests on a square in its reach
    that a walk to draws blows from ("2 attacks of opportunity"), the squares shown or not; the hover
    label's slot (labels.Labels.hover), so never while the chance to hit is up over an enemy (hover.py's
    label: the pointer on a foe). Worked out again only when the square, the mover's place and points, or
    the threats change. Not while a party member changes shape, nor for HELD seconds after that or after a
    screen over the map: a change starts as the USE screen closes and ends the turn, and the label would
    come and go over it."""
    HELD = 0.75

    def __init__(self):
        self._held = 0.0  # (no count until then)
        self._key: Optional[tuple] = None
        self._count = 0
        self._foes: Dict[int, Square] = {}
        self._read_at = -1.0
        self._foes_of: Optional[int] = None  # (the mover the threats were read for)
        self.up: Optional[int] = None  # the member the count is over

    def update(self, gd, tsr_hdr: Optional[int], on: bool, now: float, names, enemies: Sequence[int],
               busy: bool, changing: bool = False) -> None:
        from . import hover, labels  # (hover imports much: here, not at the module's import)
        who = squares.mover(gd) if on and tsr_hdr is not None and not busy else None
        seen = hover.look(gd) if who else None
        if changing or seen and not seen.on_map:
            self._held = now + self.HELD
        if not who or now < self._held or seen.mode != hover.WALK or seen.under in enemies:
            self._drop(names, gd.guest, tsr_hdr, now)
            return
        col, row, points = who
        turn = gd.whose_turn()
        at = ((seen.pointer[0] + seen.camera[0]) >> 4, (seen.pointer[1] + seen.camera[1]) >> 4)
        if turn != self._foes_of or not 0 <= now - self._read_at < AGAIN:  # (read again AGAIN seconds on,
            self._foes, self._read_at = threats(gd, tsr_hdr, turn, enemies), now  # and for each new mover)
            self._foes_of = turn
            self._key = None  # (the walk map read again too: a square blocked since is out of reach, #1122)
        foes = self._foes
        key = (turn, col, row, points, at, tuple(sorted(foes.items())))
        if key != self._key:
            self._key = key
            near = squares.reach(squares.walk_map(gd), col, row, points) if foes else set()
            self._count = len(blows(route((col, row), at), foes)) if at in near else 0
        if not self._count:
            self._drop(names, gd.guest, tsr_hdr, now)
            return
        names.hover(gd.guest, tsr_hdr, turn, count_line(self._count), labels.SPELL_INK, now)
        self.up = turn

    def _drop(self, names, guest, tsr_hdr: Optional[int], now: float) -> None:
        if self.up is not None:
            names.hover(guest, tsr_hdr, None, "", None, now)
        self.up = None
