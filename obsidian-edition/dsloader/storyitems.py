"""Missing Shattered Lands objects found by ElWardoLoco (Preserver Engine).

Build them in the Loader's copy only. BMP 1067 and 1269 already belong to
unrelated scenery, so leave both alone. The picture is the OJFF's +0Ch.
"""

import struct

from . import dataitems, game, icons, worldgear

ALHENA, BOX, FEATHER, HELM = 212, 1067, 1269, 2643
PLUME = 2850
SACKS = 5  # 100 ceramic each, as in the slave pens' hay

# A quirri flight feather. Dark outline, grey barbs and a pale shaft.
_FEATHER = (
    "         ###",
    "       ##+.#",
    "      #++|.#",
    "     #++|..#",
    "    #.+|..# ",
    "    #+|.##  ",
    "   #+|..#   ",
    "   #|..#    ",
    "   |###     ",
    "  |         ",
    " |          ",
    "|           ",
)


def object_chunks(chunks):
    out = {}

    def available(obj, *sources):
        return (all((kind, obj) not in chunks for kind in ("OJFF", "RDFF"))
                and all((kind, src) in chunks for src in sources for kind in ("OJFF", "RDFF")))

    # Katura (205) shares the visiting women's figure and has no equipment.
    # Preserve the game's SCMD 212 and the victory/hostility gates in GPL 28/36.
    if available(ALHENA, 205):
        rows, end = dataitems.records(chunks["RDFF", 205])
        if len(rows) == 2 and rows[0].kind == 2:
            person = bytearray(rows[0].data)
            person[game.CREATURE_NAME:game.CREATURE_NAME + 16] = b"Alhena".ljust(16, b"\0")
            rows[0] = rows[0]._replace(data=bytes(person))
            out["RDFF", ALHENA] = dataitems.renumbered(dataitems.chunk(rows, end), ALHENA)
            out["OJFF", ALHENA] = chunks["OJFF", 205]

    if available(BOX, 1066, 1387) and ("BMP ", 1183) in chunks:
        # Copy only the chest itself, never its plot items. The unused large
        # coin heap identifies it on the ground. Use real sacks inside so
        # the game's normal collection code credits each one.
        recs, end = dataitems.records(chunks["RDFF", 1066])
        sack = worldgear.game_object_item(chunks, 1387)
        if sack and recs[0].data[game.ITEM_TYPE] == 49 and sack[6:8] == b"\x64\x00":
            empty = dataitems.renumbered(dataitems.chunk(recs[:3], end), BOX)
            out["RDFF", BOX] = dataitems.with_items(empty, [sack] * SACKS, worldgear.header_numbers(chunks))
            obj = bytearray(chunks["OJFF", 1066])
            struct.pack_into("<H", obj, icons.OJFF_ICON, 1183)
            out["OJFF", BOX] = bytes(obj)

    if available(FEATHER, 1501) and ("BMP ", PLUME) not in chunks:
        gem = worldgear.game_object_item(chunks, 1501)
        if gem and gem[game.ITEM_TYPE] == 60:
            item = bytearray(gem)
            struct.pack_into("<h", item, 0, -FEATHER)
            struct.pack_into("<H", item, 6, 5)
            struct.pack_into("<H", item, game.ITEM_NAME, 47)  # SSI's unused Feather
            obj = bytearray(chunks["OJFF", 1501])
            struct.pack_into("<H", obj, icons.OJFF_ICON, PLUME)
            out["OJFF", FEATHER] = bytes(obj)
            out["RDFF", FEATHER] = dataitems.item_object(item, worldgear.header_numbers(chunks)[60])
            ink = {" ": None, "#": 25, ".": 27, "+": 29, "|": 31}
            out["BMP ", PLUME] = icons.encode([[ink[c] for c in row] for row in _FEATHER])

    if available(HELM, 1021, 1205):
        # Preserve the actual chest item's kind (109), +1 and 4,000 value.
        # No second copy in the chest, and no STR power from the Helm of Might.
        for it in dataitems.items_of(chunks["RDFF", 1205]):
            if (struct.unpack_from("<h", it)[0] == -HELM and it[game.ITEM_TYPE] == 109
                    and it[game.ITEM_PLUS] == 1):
                item = bytearray(it)
                struct.pack_into("<H", item, game.ITEM_NAME, 6)
                out["OJFF", HELM] = chunks["OJFF", 1021]
                out["RDFF", HELM] = dataitems.item_object(item, worldgear.header_numbers(chunks)[109])
                break
    return out
