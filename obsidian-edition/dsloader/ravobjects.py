"""Wake of the Ravager's objects mended (OBJEX.GFF's): the game's own slips in its objects, each a function from
the file's chunks to the chunks it changes or adds, none where there is nothing to do. ravager.objects_fixed
runs OBJECT_MENDS with the rest of the objects' changes (weights, the mod's types, the new items...).
"""

import struct
from typing import Callable, Tuple

from . import game, gff
from .ravager import CREATURE_SIZE, creature_field

# Xarax's potion of free action (the walkthrough's bugs, 2026-11-28): his potions (GPL 229) are the sequel's
# objects 31900-31930, but the one of free action, 31922, was never made: its 24,000 was paid and nothing
# came (the give and the create of a missing object do nothing). Made as the potion beside it, Cure Serious
# Wounds (31921: the same type, picture and price class), with Free Action's power (175, as the item's +2 and
# +10h have it: the spell + 1, the fruit's, 31971) and the Cloak of Bravery potion's value (31920's +6).
FREE_ACTION_POTION, POTION_TEMPLATE, BRAVERY_POTION = 31922, 31921, 31920
FREE_ACTION_POWER = 175 + 1  # (Free Action, DATA 175: the item's power the spell + 1)
FREE_ACTION_POTION_FIX = "free_action_potion"


def free_action_potion(chunks: gff.Chunks) -> gff.Chunks:
    """The potion of free action's OJFF and RDFF (FREE_ACTION_POTION) for OBJEX.GFF's CHUNKS, from the potion
    beside it; none where the game has it already or its template isn't the GOG release's."""
    from . import dataitems
    if ("RDFF", FREE_ACTION_POTION) in chunks or ("OJFF", FREE_ACTION_POTION) in chunks:
        return {}
    try:
        recs, tail = dataitems.records(chunks[("RDFF", POTION_TEMPLATE)])
        value = dataitems.records(chunks[("RDFF", BRAVERY_POTION)])[0][0].data[6:8]
        icon = chunks[("OJFF", POTION_TEMPLATE)]
    except (KeyError, IndexError, ValueError, gff.GffError, struct.error):
        return {}
    item = bytearray(recs[0].data)
    if len(item) < 0x16 or struct.unpack_from("<h", item, 0)[0] != -POTION_TEMPLATE:
        return {}
    struct.pack_into("<h", item, 0, -FREE_ACTION_POTION)
    struct.pack_into("<H", item, 2, FREE_ACTION_POWER)
    struct.pack_into("<H", item, 0x10, FREE_ACTION_POWER)
    item[6:8] = value
    rdff = dataitems.chunk([recs[0]._replace(number=0, data=bytes(item)), *recs[1:]], tail)
    return {("RDFF", FREE_ACTION_POTION): rdff, ("OJFF", FREE_ACTION_POTION): icon}


# The intellect devourers (objects named "Int.Devourer" or "Int. Devourer") get resistance class 17, theirs alone
# (the game gave them 11 and 12, the Obsidian Golem's and a Scout's), for DSCLOG2's DV_HIT: the creature
# record's +0Fh (ravlog.CREATURE_RESIST). The patch "devourer_class" makes the class's mask 0.
DEVOURER_CLASS = 17
DEVOURER_FIX = "devourers"
DEVOURER_PREFIX = b"Int."  # (DSCLOG2's DV_NAME, which DV_IS compares: the start of both names the sequel gives
# them, "Int.Devourer" and "Int. Devourer", and of no other creature's)


def is_devourer(rec: bytes) -> bool:
    """Whether REC (a creature record, the file's or the game's in memory) is an intellect devourer: by its
    name, as DSCLOG2's DV_IS knows one."""
    name_at = creature_field(game.CREATURE_NAME)
    return len(rec) >= CREATURE_SIZE and rec[name_at:name_at + len(DEVOURER_PREFIX)] == DEVOURER_PREFIX


def devourer_objects(chunks: gff.Chunks) -> gff.Chunks:
    """The RDFF chunks of CHUNKS (OBJEX.GFF's) holding an intellect devourer, its creature record's resistance
    class made DEVOURER_CLASS."""
    from . import dataitems
    out: gff.Chunks = {}
    for (kind, obj), data in chunks.items():
        if kind != "RDFF":
            continue
        try:
            recs, tail = dataitems.records(data)
        except (ValueError, struct.error):
            continue
        changed = False
        for i, rec in enumerate(recs):
            if len(rec.data) == CREATURE_SIZE and is_devourer(rec.data) and rec.data[0x0F] != DEVOURER_CLASS:
                rec_data = bytearray(rec.data)
                rec_data[0x0F] = DEVOURER_CLASS
                recs[i] = rec._replace(data=bytes(rec_data))
                changed = True
        if changed:
            out[(kind, obj)] = dataitems.chunk(recs, tail)
    return out


# The crystal rod (object 30046, name 174, a loot item of two people's: no power, no script uses it) has an item
# record but no OJFF, so no picture: in a body's or the party's slots it looked like an empty cell (the
# walkthrough's bugs, 2026-11-28). Given the Rod's picture (object 31201's OJFF, the sequel's rod of the same
# look), its record as it is.
CRYSTAL_ROD, ROD_PICTURE = 30046, 31201
CRYSTAL_ROD_FIX = "crystal_rod_picture"


def crystal_rod_picture(chunks: gff.Chunks) -> gff.Chunks:
    """The crystal rod's OJFF (CRYSTAL_ROD) for OBJEX.GFF's CHUNKS, the rod's (ROD_PICTURE); none where it has one
    or isn't the game's object."""
    if ("OJFF", CRYSTAL_ROD) in chunks or ("RDFF", CRYSTAL_ROD) not in chunks or ("OJFF", ROD_PICTURE) not in chunks:
        return {}
    return {("OJFF", CRYSTAL_ROD): chunks[("OJFF", ROD_PICTURE)]}



# The game's objects mended, each (its name, as a SKIP takes it; the chunks it makes from OBJEX.GFF's, none where
# there's nothing to do): Xarax's potion of free action, the intellect devourers' resistance class, the crystal
# rod's picture
OBJECT_MENDS: Tuple[Tuple[str, Callable[[gff.Chunks], gff.Chunks]], ...] = (
    (FREE_ACTION_POTION_FIX, free_action_potion), (DEVOURER_FIX, devourer_objects),
    (CRYSTAL_ROD_FIX, crystal_rod_picture))
