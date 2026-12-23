"""Grey's Scale, Arant's arm and leg armour, made the +2 pieces the cluebook names.

The game's two pieces (objects 2518, the arms, and 2531, the legs; both on Arant, object 22, who
holds the captured gladiators) are metal, named "Grey's Scale", with item types of their own (54
and 24) at AC 2 and no plus. The cluebook (p. 121) lists them as "Scale, +2 to AC", and the Dark Sun
Campaign Setting's piecemeal armour table (original p. 72; the revised book the same) gives scale
mail's two arms AC 1 and two legs AC 1. The Loader gives their types scale's AC 1
(itemtables.TYPE_FIXES) and the pieces a plus of 2, so each is AC 3
(scale's 1, +2), its name shows "+2", and the rules that weigh magic armour (a ring or cloak of
protection, DSCLOG's PROT_SCAN; a worn piece's shine, sprites.py; the party's way into Wake of the
Ravager, which makes it its own object, ravtransfer.loader_pairs) take it for what it is. Before
2.22.0 their types were AC 3 and the pieces had no plus: a saved game's are given it as the game
runs (worldgear.mend_items), so none drops to AC 1.
"""

import struct
from typing import Dict, Tuple

from . import dataitems

ARMS_TYPE, LEGS_TYPE = 54, 24
TYPES = (ARMS_TYPE, LEGS_TYPE)
AC, PLUS = 1, 2  # (each piece's type AC, scale's, and its plus: AC 3)
ARANT, ARMS_OBJECT, LEGS_OBJECT = 22, 2518, 2531
# Shattered Lands' item record: its size, type and plus, by its own numbers (game.py's are the sequel's while the
# Loader has it attached, ravlog.apply_layout; the party's way there reads a save's pieces too, #1254)
SL_ITEM_SIZE, SL_ITEM_TYPE, SL_ITEM_PLUS = 0x15, 0x0A, 0x14
OBJECTS = (ARANT, ARMS_OBJECT, LEGS_OBJECT)


def is_plain(rec: bytes) -> bool:
    """Whether item record REC is a piece of Grey's Scale with no plus (the game's, or a saved game's)."""
    return len(rec) >= SL_ITEM_SIZE and struct.unpack_from("<H", rec, SL_ITEM_TYPE)[0] in TYPES \
        and struct.unpack_from("b", rec, SL_ITEM_PLUS)[0] <= 0


def plus2(rec: bytes) -> bytes:
    """REC (a piece of Grey's Scale) with its plus."""
    out = bytearray(rec)
    out[SL_ITEM_PLUS] = PLUS
    return bytes(out)


def object_chunks(chunks, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The objects of CHUNKS (SEGOBJEX's; OUT's copy where it has one) that hold a piece, each piece
    made +2: Arant's, and the pieces' own objects (an item each, its first record)."""
    changed: Dict[Tuple[str, int], bytes] = {}
    for obj in OBJECTS:
        key = ("RDFF", obj)
        if key not in chunks:
            continue
        rdff = out.get(key, chunks[key])
        recs, end = dataitems.records(rdff)
        if recs and recs[0].kind == dataitems.ITEM and is_plain(recs[0].data):
            recs[0] = recs[0]._replace(data=plus2(recs[0].data))
            new = dataitems.chunk(recs, end)
        else:
            new = dataitems.with_item_changed(rdff, is_plain, plus2)
        if new != rdff:
            changed[key] = new
    return changed
