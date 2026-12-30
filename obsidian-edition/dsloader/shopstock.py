"""The sellers' new items in a Wake of the Ravager game saved before the Loader had them (ravgear.py).

ravgear puts the new items into OBJEX.GFF's copy, from which the game makes its people when a new game
starts: a saved game keeps the people it has already made, so its sellers (Notaku, the weaponer, the stalls)
would never stock them. Here the Loader's dice log tops them up in memory, once a seller is loaded (its
region's, or a Limbo seller copied in for a talk) and the game's item lists are still (as fuller starting
gear does: npcitems.add_to, from the game's free list of item records, into a backpack cell of its own):

- a seller: a person (a thing of kind 2) whose creature's object (its record's +6, negated, as OBJEX.GFF
  has it) is one of SELLERS;
- its new items: the records of ravgear's items that OBJEX.GFF's copy gives that object (its RDFF's pack
  items whose picture is one of ravgear's, the new spells' spellbooks among them), each it doesn't hold
  already (by picture);
- once: the creature's MARK byte (the last of its 16-byte name, a NUL after any seller's name) set, which
  the save keeps, so what the party buys isn't put back. A seller with all its items already (a new game's)
  is only marked.

A pack has 12 cells: an item with no free cell is left out (npcitems.add_to), the sequel's own placed items
(ravgear.OWN) first, so a full pack keeps the books and gear it had before them (a new game's seller has all)."""

import os
import struct
from typing import Callable, Dict, List, Optional, Sequence

from . import dataitems, gff, ravgear

CREATURE_OBJECT, CREATURE_MARK = 0x06, 0x30  # (the creature record's object, negated; its name's last byte)
MARKED = 0x01
THING_PERSON = 2
# the sellers ravgear stocks: the weaponers, the armourers, the salespersons, the receptionist (picks), Notaku;
# and the Salesperson whose plain leather Bracer it makes Bracers of Defense AC 8 (154: ravgear.REPLACED; a saved
# game's seller gets the pair beside the leather one it has)
SELLERS = (153, 323, 152, 322, 155, 320, 321, 142, 58, 154)


def seller_items(objects: gff.Chunks, sellers: Sequence[int] = SELLERS) -> Dict[int, List[bytes]]:
    """Each seller's new item records (23 bytes, no slot) from OBJEX.GFF's copy OBJECTS: its RDFF's items whose
    picture is one of ravgear's (a spellbook's its object: ravgear.BOOKS; the sequel's own placed, ravgear.OWN, theirs)."""
    own = {ravgear.picture_object(k) for k in ravgear.OWN}
    mine = own | {ravgear.picture_object(k) for k in (*ravgear.GEAR, *ravgear.BOOKS)}
    picture = lambda r: -struct.unpack_from("<h", r, 0)[0]
    out: Dict[int, List[bytes]] = {}
    for obj in sellers:
        rdff = objects.get(("RDFF", obj))
        if rdff is None:
            continue
        recs, _ = dataitems.records(rdff)
        mine_here = [r.data for r in recs
                     if r.kind == dataitems.ITEM and len(r.data) >= 2 and picture(r.data) in mine]
        # the sequel's own placed last: a full pack in a saved game keeps the new spells' books before them
        # (none here: a copy made without Shattered Lands' folder. The seller left out, so not marked as stocked)
        if mine_here:
            out[obj] = sorted(mine_here, key=lambda d: picture(d) in own)
    return out


def from_file(path: str) -> Dict[int, List[bytes]]:
    """seller_items() of the OBJEX.GFF copy at PATH ({} if there is none)."""
    try:
        with open(path, "rb") as f:
            return seller_items(gff.read_gff(f.read()))
    except (OSError, gff.GffError):
        return {}


def default_path() -> str:
    from . import launch, ravager
    return os.path.join(launch.DOS_DIR, ravager.OBJECTS_COPY)


def due(gd, stock: Dict[int, List[bytes]]) -> List[int]:
    """The creatures (numbers) loaded as people that are sellers of STOCK not yet marked."""
    from . import ring
    it = ring.Items(gd)
    out: List[int] = []
    for t in range(ring.THING_COUNT):
        kind, first = it.thing(t)
        if kind != THING_PERSON or not 0 <= first < 512 or first in out:
            continue
        rec = gd.creature(first)
        if len(rec) <= CREATURE_MARK or rec[CREATURE_MARK]:
            continue
        if -struct.unpack_from("<h", rec, CREATURE_OBJECT)[0] in stock:
            out.append(first)
    return out


def held_pictures(gd, creature: int) -> set:
    """The pictures of the items CREATURE holds in its three lists."""
    from . import game, ring
    it = ring.Items(gd)
    rec = gd.creature(creature)
    out = set()
    for o in game.CREATURE_ITEM_LISTS:
        thing = struct.unpack_from("<h", rec, o)[0]
        if 0 <= thing < ring.THING_COUNT:
            for _, data in it.chain(thing, inside=False):
                out.add(-struct.unpack_from("<h", data, 0)[0])
    return out


def top_up(gd, creature: int, stock: Dict[int, List[bytes]], mark: Callable[[int], None],
           add: Optional[Callable] = None, spare: Optional[Callable[[int], bool]] = None) -> List[str]:
    """CREATURE's missing new items given (ADD: npcitems.add_to), then MARK(creature). Lines for the log.
    SPARE(n): whether the game's free list can give n item records and keep its reserve (with npcitems'
    add, ring.Items.spare_items); when it can't, nothing is given and the seller is not marked, so a
    later look gives the whole batch: a short free list is no full pack, and a seller marked then would
    never get them (#1160). Only an item that finds no place once the records are there counts as no room."""
    from . import npcitems, ring
    if add is None:
        add = npcitems.add_to
        if spare is None:
            spare = lambda n: ring.Items(gd).spare_items(n - 1)  # noqa: E731 (n records, the reserve kept)
    rec = gd.creature(creature)
    obj = -struct.unpack_from("<h", rec, CREATURE_OBJECT)[0]
    have = held_pictures(gd, creature)
    missing = [item for item in stock.get(obj, ()) if -struct.unpack_from("<h", item, 0)[0] not in have]
    if missing and spare is not None and not spare(len(missing)):
        return []  # (not now: the game's free list too short for the batch; not marked, looked at again)
    given, left = 0, 0
    for item in missing:
        if add(gd, creature, item):
            given += 1
        else:
            left += 1
    mark(creature)
    if not given and not left:
        return []
    line = f"{gd.creature_name(creature)} stocks {given} of the mod's new items"
    return [line + (f" (no room for {left} more)" if left else "")]
