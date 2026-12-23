"""The strongest spells of the games' own enemies, which none of them ever cast. Mended for everyone; the late fights get
harder with it, so the Options tab's box (SETTING) takes it out again.

A creature of the games casts from a list in the program (areapowers), and the computer picks by a weight a spell
(areacasts). Two faults kept the best of the lists out of every fight:

- Shattered Lands looks a spell's place in its list up by a signed byte (5DCDFh), so 131 (Flame Strike) and 136 (Slay
  Living) were never found. gamepatch's strong_spell_find mends the look-up. With the box unticked the two are taken off
  the lists.
- Wake of the Ravager gives its 6th-level spells and up no weight, and a spell with none is never picked. The log gives
  those on its lists areacasts' weights, or the game's 0 with the box unticked. Harm stays out: it takes a touch, and these casters step back first.

Both are plain tables in the game's memory, so the box works at once, in a running game too, and a program of Dark Sun
Recompiled needs no build of its own for it. In Wake the computer picks by the same weights for a party member it plays."""
import struct
from typing import NamedTuple, Tuple

from . import areacasts

SETTING = "strong_spells"
FLAME_STRIKE, SLAY_LIVING = 131, 136
NONE = b"\xff\xff"  # an empty place on a list of Shattered Lands'
LISTS_SEG, LISTS_OFF, LIST_SIZE = 0x3FB9, 0x110, 14  # its lists: seven words each
WEIGHTS_SEG = 0x3C78  # the sequel's weights: a byte a spell
CAST = (69, 90, 93, 105, 208, 222)  # Chain Lightning, Prismatic Spray, Incendiary Cloud, Meteor Swarm, Blade Barrier, Firestorm


class Place(NamedTuple):
    """Bytes of the game's: where (a segment from the program's first, an offset), and what they hold either way."""
    seg: int
    off: int
    on: bytes
    never: bytes


def _listed(spells: int, place: int, spell: int) -> Place:
    return Place(LISTS_SEG, LISTS_OFF + LIST_SIZE * spells + 2 * place, struct.pack("<H", spell), NONE)


DRUIDS, PRIESTS = _listed(4, 4, FLAME_STRIKE), _listed(2, 3, SLAY_LIVING)
PLACES = {"sl": (DRUIDS, PRIESTS),
          "wotr": tuple(Place(WEIGHTS_SEG, n, bytes([areacasts.WEIGHTS["wotr"][n]]), b"\0") for n in CAST)}


def chosen(settings: dict) -> bool:
    """Whether SETTINGS leave the strong spells in: only an unticked box takes them out."""
    return settings.get(SETTING, True) is not False


class Switch:
    """Keeps the running game's tables as the box is."""

    def __init__(self, variant: str):
        self.variant = variant
        self.places: Tuple[Place, ...] = PLACES[variant]

    def update(self, gd, on: bool) -> None:
        for place in self.places:
            at = (gd.load_seg + place.seg) * 16 + place.off
            wanted, other = (place.on, place.never) if on else (place.never, place.on)
            if gd.guest.read(at, len(wanted)) != other:
                continue  # (as it should be, or not the table this knows)
            if self.variant == "wotr":
                gd.guest.allow([(at, len(wanted))])
            gd.guest.write(at, wanted)
