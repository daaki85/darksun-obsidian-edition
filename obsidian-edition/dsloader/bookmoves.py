"""How far people and creatures walk in a round, by the 2e books (Daaki's pick, 2027-01-01).

A movement of N is N straight squares of a fight's round. Both games keep one number for it in the creature's record
(MOVE), which a turn is given its points from, and one on the character sheet (BASE_MOVE). Nearly all are the books'
already. Here are the others, in the Loader's copies of SEGOBJEX.GFF and OBJEX.GFF (npckits.object_chunks calls
changed), and the party's (mend), which the games give 15 to a thri-kreen and 12 to everybody else (Shattered Lands'
66C01h and 66CA3h, the sequel's 6E816h and 6E8B8h).

- **The sheet's number.** Shattered Lands never reads it in play, so only the creature's is changed there and nobody needs a
  sheet to themselves. The sequel copies it over the creature's whenever it works a creature's items and effects out
  again (8527Bh: an item readied, an effect ended), so there both are made the same: with two numbers a verini or an
  Aurumvorax changed its speed in the middle of a fight.
- **One number for walking and flying.** A flier has its flying rate where the games gave it that (the Air Drake, as
  the Air Elemental and the wyvern).
- **Left alone**: what stands still though its page has a rate (the Silt Horror's tentacles, the Sundew), and the insect
  swarm, which no page of the books describes.
- The books: races, Dark Sun Rules Book p. 87; MM, the Monstrous Manual; TBT, Terrors Beyond Tyr; TotD, Terrors of the
  Desert (pages of the PDF).

In a saved game the people of a map the party has been to keep the rate they had; the party's own is mended.
"""

import struct
from typing import Dict, List, NamedTuple, Optional, Tuple

from . import dataitems, game

MOVE, BASE_MOVE = 0x1B, 0x28  # (Shattered Lands' places: a creature record's, a sheet's)
WAKE_MOVE, WAKE_BASE_MOVE = 0x13, 0x22
DWARF, HALF_GIANT, HALFLING, THRI_KREEN = 2, 5, 6, 8
STOCK_MOVE = {THRI_KREEN: 15}  # (everybody else STOCK_OTHERS)
STOCK_OTHERS = 12
RACE_MOVE = {DWARF: 6, HALFLING: 6, HALF_GIANT: 15, THRI_KREEN: 18}  # (the other races 12)


class Rate(NamedTuple):
    objects: Tuple[int, ...]
    old: int  # what the creature has before: a record with another number is left as it is
    new: int


SL: Tuple[Rate, ...] = (
    Rate((147, 255), 12, 15), Rate((53, 54), 18, 15),  # dark spiders (TBT p. 100)
    Rate((161, 40, 52, 38), 18, 15),  # the Spider Mage, Cheee-smak-tunk!, Churr-te-tunk!, Click-tunk!
    Rate((60, 65, 243), 12, 9),  # the Tari (TBT p. 108)
    Rate((269,), 9, 12),  # the Slig (TBT p. 98)
    Rate((295,), 15, 12),  # the Black Mastyrial (TBT p. 68)
    Rate((114,), 12, 6), Rate((289,), 9, 6),  # the Visionary and the Renegades, halflings
    Rate((290,), 9, 12),  # the Wild Muls
    Rate((293,), 12, 15),  # the pens' half-giant Guards, as Legcrusher
    Rate((244,), 15, 18),  # the Shadow Prince, a greater shadow as his people (the game's manual)
    Rate((277,), 8, 6),  # a Dagolar Slime, as the others
    Rate((57,), 12, 6),  # one of Tara's Followers, a zombie as the others (MM p. 373)
    Rate((2659,), 12, 6), Rate((2661,), 12, 15), Rate((2662,), 9, 12), Rate((2663,), 9, 6),  # the arena's champions:
    # the dwarf, the half-giant, the mul and the halfling
)

WAKE: Tuple[Rate, ...] = (
    Rate((62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 73, 177, 178, 220), 12, 15),  # verini, as the other verini
    Rate((521,), 12, 9),  # the Aurumvorax (MM p. 10)
    Rate((415,), 30, 30), Rate((561,), 9, 30),  # the Air Drakes, flying (TotD p. 28)
    Rate((550,), 12, 12),  # a Kartang, as the other (the game's manual)
    Rate((420,), 12, 12), Rate((423,), 36, 12), Rate((424, 425), 36, 6),  # fire, earth and water elementals (MM pp. 99-100)
    Rate((479,), 15, 6), Rate((481,), 12, 6),  # yellow musk zombies (MM p. 291)
    Rate((117, 119, 492, 237, 241, 243, 249, 299, 499), 15, 12),  # Miners, Slaves, Guards, a Thug, the Brainsniffer
    Rate((195,), 15, 12),  # Keign
)


def changed(chunks, wake: bool) -> Dict[Tuple[str, int], bytes]:
    """The records of CHUNKS whose rates are not the books', with them."""
    out: Dict[Tuple[str, int], bytes] = {}
    for rate in WAKE if wake else SL:
        for obj in rate.objects:
            rdff = chunks.get(("RDFF", obj))
            new = with_rate(rdff, rate, wake) if rdff is not None else None
            if new is not None:
                out["RDFF", obj] = new
    return out


def with_rate(rdff: bytes, rate: Rate, wake: bool) -> Optional[bytes]:
    """A person's record with RATE's new number, or None: no such record, or another number than the game's in it."""
    try:
        recs, end = dataitems.records(rdff)
        recs = list(recs)
        creature, sheet = bytearray(recs[0].data), bytearray(recs[1].data)
        if creature[WAKE_MOVE if wake else MOVE] != rate.old:
            return None
        creature[WAKE_MOVE if wake else MOVE] = rate.new
        if wake:
            sheet[WAKE_BASE_MOVE] = rate.new
    except (ValueError, struct.error, IndexError):
        return None
    recs[0], recs[1] = recs[0]._replace(data=bytes(creature)), recs[1]._replace(data=bytes(sheet))
    made = dataitems.chunk(recs, end)
    return made if made != rdff else None


def _places(gd, member: int) -> Optional[Tuple[int, int]]:
    """Where MEMBER's rate is in memory: the creature's, the sheet's."""
    from . import aging
    creature = gd.creature(member)
    if len(creature) < game.CREATURE_SIZE or not creature[game.CREATURE_NAME]:
        return None
    wake = game.CREATURE_SIZE == 0x31
    creatures = game.far_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
    return (creatures + member * game.CREATURE_SIZE + (WAKE_MOVE if wake else MOVE),
            aging.sheet_address(gd, member) + (WAKE_BASE_MOVE if wake else BASE_MOVE))


def ranges(gd) -> List[Tuple[int, int]]:
    """What mend writes, (address, size)."""
    return [(at, 1) for member in range(game.PARTY_SIZE) for at in _places(gd, member) or ()]


def mend(gd, beasts=()) -> List[str]:
    """Each party member whose sheet has the game's rate for their race given the book's; a line for each one. What an
    item adds to the creature's or takes from it stays. BEASTS: the members in a beast's shape, which has its rate."""
    out = []
    for member in range(game.PARTY_SIZE):
        places = _places(gd, member)
        if places is None or member in beasts:
            continue
        sheet = gd.sheet(member)
        race = sheet[game.SHEET_RACE] if len(sheet) >= game.SHEET_SIZE else 0
        want, had = RACE_MOVE.get(race), STOCK_MOVE.get(race, STOCK_OTHERS)
        now, base = (gd.guest.read(at, 1)[0] for at in places)
        if want is None or base != had:
            continue
        gd.guest.write(places[0], bytes((min(max(now + want - had, 1), 255),)))  # (the sheet's last: it says which are done)
        gd.guest.write(places[1], bytes((want,)))
        out.append(f"{gd.creature_name(member)} now has a {game.RACE_NAMES[race]}'s movement of {want} squares a round. It was {had}.")
    return out
