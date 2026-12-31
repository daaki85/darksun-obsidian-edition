"""The braxat's acid breath (Shattered Lands): a cone of acid, 2d10, a save for half (the original Campaign
Setting, PDF page 188), as the game's own breathing monsters have theirs. The save is theirs too: every breath in
the game (kind 4 of a record's save bits) is saved against with petrification/polymorph, and no kind gives the
breath weapon save (6, its place in the table at DS:1E75h, is taken as "no save": 79AE2h). Data only:

  * a monster of KIND: only +1 weapons hurt it, and one turn in four it may use the power that the game's
    table of special actions (5A90Fh's) gives its bit, SPECIAL_BIT (Fireball in the game, for this kind alone);
  * that power, POWER: the Styr's fire breath (185) made acid, in a record no script, item, creature or
    routine of the game's uses;
  * the picture it leaves for a moment, entry PICTURE_ENTRY of the game's table of them, which only
    that record names: the fire breath's burst in green (OBJECT, in the Loader's copy of SEGOBJEX.GFF).

gamepatch.py's "braxat_kind", "special_actions" (bookpowers.py), "acid_breath" and "acid_breath_picture" put them in the
copy of DSUN.EXE; chunks makes the picture from the player's own files."""

import struct

from . import gff

KIND, SPECIAL_BIT = 18, 26
POWER, PICTURE_ENTRY = 193, 0x2B
DICE, SIDES = 2, 10
FIRE_OBJECT = 8208  # (the fire breath's burst, five frames)
OBJECT = PICTURE = 8435
OJFF_PICTURE = 0x0C
# The fire's colours, the game's own cycling ones among them (240-247), in greens no region changes: a dark
# rim, bright green, and a yellow-green middle where the fire is white.
GREENS = {202: 188, 163: 189, 240: 190, 248: 190, 164: 192, 241: 192, 247: 192, 165: 193, 242: 193, 246: 193,
          166: 219, 243: 219, 245: 219, 167: 43, 244: 43, 46: 43}


def chunks(objects: gff.Chunks) -> gff.Chunks:
    """The acid's object and picture, from the game's OBJECTS (SEGOBJEX.GFF)."""
    from . import icons
    record = bytearray(objects["OJFF", FIRE_OBJECT])
    fire = objects["BMP ", struct.unpack_from("<H", record, OJFF_PICTURE)[0]]
    struct.pack_into("<H", record, OJFF_PICTURE, PICTURE)
    return {("OJFF", OBJECT): bytes(record), ("BMP ", PICTURE): icons.recolour_frames(fire, GREENS)}
