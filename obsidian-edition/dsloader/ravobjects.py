"""Wake of the Ravager's objects mended (OBJEX.GFF's): the game's own slips in its objects, each a function from
the file's chunks to the chunks it changes or adds, none where there is nothing to do. ravager.objects_fixed
runs OBJECT_MENDS with the rest of the objects' changes (weights, the mod's types, the new items...).
"""

import struct
from typing import Callable, Tuple

from . import game, gff
from .ravager import CREATURE_SIZE, KEYS_SKIP, creature_field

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
        item = bytearray(recs[0].data)
    except (KeyError, IndexError, ValueError, gff.GffError, struct.error):
        return {}
    # (an altered or short OBJEX.GFF: no template record, or a price under two bytes, which item[6:8] = would
    # shrink the item with, shifting its second power word; issue #1064)
    if len(value) != 2 or len(item) < 0x16 or struct.unpack_from("<h", item, 0)[0] != -POTION_TEMPLATE:
        return {}
    struct.pack_into("<h", item, 0, -FREE_ACTION_POTION)
    struct.pack_into("<H", item, 2, FREE_ACTION_POWER)
    struct.pack_into("<H", item, 0x10, FREE_ACTION_POWER)
    item[6:8] = value
    rdff = dataitems.chunk([recs[0]._replace(number=0, data=bytes(item)), *recs[1:]], tail)
    return {("RDFF", FREE_ACTION_POTION): rdff, ("OJFF", FREE_ACTION_POTION): icon}


def great_feyr(chunks: gff.Chunks) -> gff.Chunks:
    """Object 494, like 401 and 545, is a Great Feyr (2nd ed. Monstrous Manual, p. 116)."""
    from . import dataitems
    out = {}
    at = creature_field(game.CREATURE_NAME)
    # RDFF holds a C string. The matching creature in ALL 2 has a counted name.
    for key, offset, before, after in (
        (("RDFF", 494), dataitems.HEADER.size + at, b"Greater Feyr\0", b"Great Feyr\0\0\0"),
        (("ALL ", 2), 112 * CREATURE_SIZE + at, b"\x0cGreater Feyr", b"\x0aGreat Feyr\0\0"),
    ):
        data = chunks.get(key, b"")
        if data.startswith(before, offset):
            out[key] = data[:offset] + after + data[offset + len(before):]
    return out


# Its Skeleton Warrior fills the 15 letters a name has room for, its two words run together (issue 1989): shortened as the
# game's "Int. Devourer" and "Gr. Fire Elem" are. In its three objects and in ALL 2's rows (a counted name there).
SKELETON_WARRIOR, SKELETON_NAME = b"SkeletonWarrior", b"Skel. Warrior"


def skeleton_warrior(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) objects and creature table with the Skeleton Warrior's name in two words."""
    from . import dataitems
    at, out = creature_field(game.CREATURE_NAME), {}
    before, after = SKELETON_WARRIOR + b"\0", SKELETON_NAME.ljust(len(SKELETON_WARRIOR) + 1, b"\0")
    for key, data in chunks.items():
        if key[0] == "RDFF" and data.startswith(before, dataitems.HEADER.size + at):
            out[key] = data.replace(before, after, 1)
    table = chunks.get(("ALL ", 2), b"")
    before, after = (bytes((len(name),)) + name.ljust(len(SKELETON_WARRIOR), b"\0") for name in (SKELETON_WARRIOR, SKELETON_NAME))
    named = bytearray(table)
    for row in range(at, len(table), CREATURE_SIZE):
        if table.startswith(before, row):
            named[row:row + len(after)] = after
    return {**out, ("ALL ", 2): bytes(named)} if named != table else out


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



# Four of the sequel's magic items have an item record but no OJFF, so no picture, like the crystal rod: the
# Metal Dagger +1 and +2 (objects 731, 745: Magnolia carries the +2), Darts +1 (732) and the Net +1 (735: Helmine
# carries two). Their plain objects (707, 703, 708) have none either: none of the game's people or places hold
# them. Each is given an OJFF of its own (a copy of a picture object of its kind, ITS_LOOK, with a new picture
# number) and that picture (BMP), first a copy of the look's; ravicons then draws it as the item should look:
# Shattered Lands' metal dagger with its shine (SWAPS), Darts +1 the look's own darts with their points and
# flights in the green (ravicons.OWN: the sequel's drawing, as Shattered Lands' Darts +1), the net redrawn
# (REDRAWN).
PICTURELESS = {731: (3990, 631), 745: (3991, 648), 732: (3992, 790), 735: (3993, 790)}  # object: (picture, its look)
PICTURELESS_FIX = "pictureless_items"


def pictureless_items(chunks: gff.Chunks) -> gff.Chunks:
    """OJFF and BMP chunks for OBJEX.GFF's (CHUNKS) magic items with no picture (PICTURELESS); none for one that
    has a picture, isn't the game's object, or whose look is missing, or a picture number already taken."""
    from . import icons
    out: gff.Chunks = {}
    for obj, (picture, look) in PICTURELESS.items():
        if ("OJFF", obj) in chunks or ("RDFF", obj) not in chunks or ("OJFF", look) not in chunks \
                or ("BMP ", picture) in chunks:
            continue
        ojff = bytearray(chunks[("OJFF", look)])
        shown = struct.unpack_from("<H", ojff, icons.OJFF_ICON)[0]
        if ("BMP ", shown) not in chunks:
            continue
        struct.pack_into("<H", ojff, icons.OJFF_ICON, picture)
        out[("OJFF", obj)] = bytes(ojff)
        out[("BMP ", picture)] = chunks[("BMP ", shown)]
    return out


# The Sorrows' bags (Under Tyr, RGN045.GFF's ETAB 69; the Sorrows walkthrough's "a bag that is neither a bag nor
# money", 2026-11-29): three of the region's ceramic bags on the ground (at 51,215, 505,1030 and 522,1488) are object
# 3229, the maze's "bag of money" for Kaldumeir's head (GPL 100's use-with on -3206; type 9, a plain thing, as
# the puzzle needs), while the others of the look are 910, the 30-coin money bag (eleven in the region, one at
# 60,208 beside the first). Picked up, they were a "Bag" that held nothing and paid nothing. In the Loader's copy
# of the region they are 910, so each pays its 30 coins; the maze keeps its own 3229 (RGN03C).
SORROWS, SORROWS_COPY, SORROWS_TABLE = "RGN045.GFF", "RGN0452.GFF", ("ETAB", 0x45)
MAZE_BAG, COIN_BAG = 3229, 910
SORROWS_BAGS_FIX = "sorrows_bags"


def sorrows_bags(chunks: gff.Chunks) -> gff.Chunks:
    """RGN045.GFF's entity table (CHUNKS, the region's) with the maze's bags on the ground made money bags; none
    where there are none."""
    table = chunks.get(SORROWS_TABLE)
    if table is None or len(table) % 8:
        return {}
    out = bytearray(table)
    for i, (x, y, height, flags, obj) in enumerate(struct.iter_unpack("<HHBBh", table)):
        if obj == MAZE_BAG:
            struct.pack_into("<h", out, i * 8 + 6, COIN_BAG)
    return {SORROWS_TABLE: bytes(out)} if out != table else {}


# The sequel's second Ioun Stone (30012; the user's, 2026-11-30: "one Ion Stone is identified as doing nothing.
# Let's fix that"; then "Change it to be +1 wisdom"): its power 147h, movement, by its +0Eh word 0, so worn it
# changed nothing; no one in the game had it. Made the AD&D incandescent blue sphere, WIS +1 (140h-145h: STR, DEX, CON, INT, WIS, CHA by +0Eh, as
# the other stone's CON +1, 30013, 142h and 1), its power word at +2 and +10h both, its value the other's
# (30,000: the two are one price in the Dungeon Master's Guide). ravgear places it (OWN's "ioun stone wis").
IOUN_STONE, IOUN_TWIN = 30012, 30013
IOUN_MOVE, IOUN_WIS, IOUN_VALUE = 0x147, 0x144, 30000
IOUN_STONE_FIX = "ioun_stone"


def ioun_record(item: bytes) -> bytes:
    """The Ioun Stone's item record ITEM (IOUN_STONE's, 23 bytes) of WIS +1; ITEM itself if it isn't the GOG
    release's (movement +0)."""
    if len(item) < 0x12 or struct.unpack_from("<h", item, 0)[0] != -IOUN_STONE \
            or struct.unpack_from("<hH", item, 0x0E) != (0, IOUN_MOVE):
        return item
    out = bytearray(item)
    struct.pack_into("<H", out, 2, IOUN_WIS)
    struct.pack_into("<H", out, 6, IOUN_VALUE)
    struct.pack_into("<h", out, 0x0E, 1)
    struct.pack_into("<H", out, 0x10, IOUN_WIS)
    return bytes(out)


def ioun_stone(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) Ioun Stone of movement +0 (IOUN_STONE's RDFF) made WIS +1 (ioun_record); none where
    it isn't the game's."""
    from . import dataitems
    try:
        recs, end = dataitems.records(chunks[("RDFF", IOUN_STONE)])
    except (KeyError, ValueError, struct.error):
        return {}
    fixed = [r._replace(data=ioun_record(r.data)) if r.kind == dataitems.ITEM else r for r in recs]
    if fixed == list(recs):
        return {}
    return {("RDFF", IOUN_STONE): dataitems.chunk(fixed, end)}


# The crypt's bracelet of Mind Bar (object 31412, in a niche of the Crypt of the Cosmos with a star fruit, GPL 18 at
# 2CFh). The official clue book has Mind Bar there and in its list of bracelets; the object holds the power one
# before it in the table, Mental Barrier, a defence every psionicist has (seen 2026-12-26).
MIND_BAR_BRACELET, MENTAL_BARRIER_POWER, MIND_BAR_POWER = 31412, 0x108, 0x109  # (the powers' numbers + 1)
MIND_BAR_FIX = "mind_bar_bracelet"


def mind_bar_bracelet(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) bracelet of Mental Barrier (MIND_BAR_BRACELET's RDFF) made Mind Bar's; none where it
    isn't the game's."""
    from . import dataitems
    try:
        recs, end = dataitems.records(chunks[("RDFF", MIND_BAR_BRACELET)])
    except (KeyError, ValueError, struct.error):
        return {}
    for i, r in enumerate(recs):
        if r.kind == dataitems.ITEM and len(r.data) >= 0x12 and struct.unpack_from("<hH", r.data, 0) == \
                (-MIND_BAR_BRACELET, MENTAL_BARRIER_POWER) and struct.unpack_from("<H", r.data, 0x10)[0] == MENTAL_BARRIER_POWER:
            item = bytearray(r.data)
            struct.pack_into("<H", item, 2, MIND_BAR_POWER)
            struct.pack_into("<H", item, 0x10, MIND_BAR_POWER)
            return {("RDFF", MIND_BAR_BRACELET): dataitems.chunk([*recs[:i], r._replace(data=bytes(item)), *recs[i + 1:]], end)}
    return {}


# The sequel's items of a power of their own given names (ravager.RAV_NAMED; the user's, 2026-11-30)
NAMES_FIX = "item_names"
ITEM_NAME = 0x14


def named(item: bytes) -> bytes:
    """Item record ITEM with its object's name of RAV_NAMED (ravager.rav_name's number) or GAME_NAMED, else as it is."""
    from .ravager import GAME_NAMED, RAV_NAMED, rav_name
    if len(item) < ITEM_NAME + 2:
        return item
    obj = -struct.unpack_from("<h", item, 0)[0]
    entry = rav_name(RAV_NAMED[obj]) if obj in RAV_NAMED else GAME_NAMED.get(obj)
    if entry is None:
        return item
    out = bytearray(item)
    struct.pack_into("<H", out, ITEM_NAME, entry)
    return bytes(out)


def item_names(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) objects of RAV_NAMED and GAME_NAMED with their names (named), and those that carry one of
    GAME_NAMED (the people in scale legs); none where they have them."""
    from . import dataitems
    from .ravager import GAME_NAMED, RAV_NAMED
    out: gff.Chunks = {}
    marks = [struct.pack("<h", -obj) for obj in GAME_NAMED]
    for (kind, obj), data in chunks.items():
        if kind != "RDFF" or not (obj in RAV_NAMED or any(mark in data for mark in marks)):
            continue
        try:
            recs, end = dataitems.records(data)
        except (ValueError, struct.error):
            continue
        fixed = [r._replace(data=named(r.data)) if r.kind == dataitems.ITEM else r for r in recs]
        if fixed != list(recs):
            out[("RDFF", obj)] = dataitems.chunk(fixed, end)
    return out


def key_named(item: bytes) -> bytes:
    """Item record ITEM with its key's own name (ravager.KEYS), else as it is."""
    from .ravager import KEYS
    if len(item) < ITEM_NAME + 2 or (key := -struct.unpack_from("<h", item)[0]) not in KEYS:
        return item
    return item[:ITEM_NAME] + struct.pack("<H", KEYS[key][0]) + item[ITEM_NAME + 2:]


def key_names(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) keys, and those people carry, each with its own name (ravager.KEY_NAMES: the place it took
    in the game's list); none where that list keeps its own names (ravager.KEYS_SKIP)."""
    from . import dataitems
    from .ravager import KEYS
    out: gff.Chunks = {}
    marks = [struct.pack("<h", -obj) for obj in KEYS]
    for (kind, obj), data in chunks.items():
        if kind != "RDFF" or not any(mark in data for mark in marks):
            continue
        try:
            recs, end = dataitems.records(data)
        except (ValueError, struct.error):
            continue
        fixed = [r._replace(data=key_named(r.data)) if r.kind == dataitems.ITEM else r for r in recs]
        if fixed != list(recs):
            out[("RDFF", obj)] = dataitems.chunk(fixed, end)
    return out


# The heap of 350 coins (object 908, one of the coins' 900-910) has the name number after theirs, a fountain's, so a
# look at it said "Fountain" (the playtest's, 2026-12-27). It lies in two people's things as well (365, 516).
COIN_HEAP, FOUNTAIN_NAME, COINS_NAME = 908, 9, 8
COIN_NAME_FIX = "coin_heap_name"


def coin_heap_name(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) RDFF chunks with an item of the coin heap's object (COIN_HEAP), named Coins as the
    others are; none where it isn't named Fountain."""
    from . import dataitems
    out: gff.Chunks = {}
    for (kind, obj), data in chunks.items():
        if kind != "RDFF":
            continue
        try:
            recs, end = dataitems.records(data)
        except (ValueError, struct.error):
            continue
        fixed = [_coins_named(r) if r.kind == dataitems.ITEM else r for r in recs]
        if fixed != list(recs):
            out[(kind, obj)] = dataitems.chunk(fixed, end)
    return out


def _coins_named(rec):
    item = rec.data
    if len(item) < ITEM_NAME + 2 or struct.unpack_from("<h", item, 0)[0] != -COIN_HEAP \
            or struct.unpack_from("<H", item, ITEM_NAME)[0] != FOUNTAIN_NAME:
        return rec
    return rec._replace(data=item[:ITEM_NAME] + struct.pack("<H", COINS_NAME) + item[ITEM_NAME + 2:])


# A still thing's animation with no step (a playtest's find, 2026-12-27): seven things (10163 beside the Hourglass'
# landing in the Lower Mines among them) have script 3626, whose 36 sequences are all "none" and which ends there.
# The game plays its first step all the same (29999h), whatever lies in memory behind it. Mostly that was FFh, no
# frame; with 0 and FFFFh there, "go to a random step" went from step 0 to step 0 for ever and the game stood still.
STILL_SCRIPT_FIX = "still_script"
SCRIPT_HEAD = 72  # (an SCMD's 36 words, the step each sequence starts at; its steps of 8 bytes follow)
STILL_STEP = bytes((0xFF, 0, 2, 0, 0, 0, 0, 0))  # (no frame; bit 2: stay on it)


def still_script(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's animation scripts with no step at all, given one that draws nothing and stays."""
    return {key: data + STILL_STEP for key, data in chunks.items() if key[0] == "SCMD" and len(data) == SCRIPT_HEAD}


# While the party is elsewhere in the Underdark, the slaves of its cells are turned into object 6260 (GPL 96 at 352h, back at
# F1Ah), whose picture is the makers' stand-in: "mine3 plcr hus" in orange on purple. The game's own small view never
# reached the cells from the next rooms. Recompiled's wide one does, from the laboratory (played 2026-12-28). Drawn as nothing.
STAND_IN, STAND_IN_PICTURE, STAND_IN_SIZE = 6260, 1141, (56, 22)
STAND_IN_FIX = "stand_in_picture"


def stand_in_picture(chunks: gff.Chunks) -> gff.Chunks:
    """The cells' stand-in's picture (STAND_IN_PICTURE) with nothing on it, for OBJEX.GFF's CHUNKS; none where it isn't the game's."""
    from . import icons, idle
    look, picture = chunks.get(("OJFF", STAND_IN)), chunks.get(("BMP ", STAND_IN_PICTURE))
    if look is None or picture is None or struct.unpack_from("<H", look, icons.OJFF_ICON)[0] != STAND_IN_PICTURE \
            or idle.frame_count(picture) != 1 or idle.frame_size(picture, 0) != STAND_IN_SIZE:
        return {}
    width, height = STAND_IN_SIZE
    return {("BMP ", STAND_IN_PICTURE): icons.encode([[None] * width for _ in range(height)])}


# The six mounds of the Clouds (region 42h) that a Beasthead Giant bursts out of: their picture's 21 frames are 64,828
# bytes, more than the 37,600 the game draws (picturelimit.py), so the ground never opened and the giants came out of
# nothing (ElWardoLoco's find, 2026-12-29). Its frames that differ least are left out, each shown as the one beside it for
# as long: the open hole before the burst is the one after it.
MOUND, MOUND_PICTURE, MOUND_FRAMES = 3330, 3154, 21
MOUND_SHOWN = (0, 2, 2, 4, 4, 5, 20, 20, 20, 20, 10, 10, 12, 12, 14, 14, 16, 17, 18, 19, 20)  # (what each frame is now)
MOUND_FIX = "cloud_mounds"


def cloud_mounds(chunks: gff.Chunks) -> gff.Chunks:
    """The mounds' picture small enough to be drawn, and its script; none where they aren't the game's."""
    from . import icons, picturelimit
    look, picture, script = (chunks.get(key) for key in (("OJFF", MOUND), ("BMP ", MOUND_PICTURE), ("SCMD", MOUND_PICTURE)))
    if look is None or picture is None or script is None or picturelimit.fits(picture, True) \
            or struct.unpack_from("<H", look, icons.OJFF_ICON)[0] != MOUND_PICTURE \
            or struct.unpack_from("<H", picture, 4)[0] != MOUND_FRAMES:
        return {}
    ends = [*struct.unpack_from(f"<{MOUND_FRAMES}I", picture, 6), len(picture)]
    kept = sorted(set(MOUND_SHOWN))
    places, body, head = [], b"", 6 + 4 * len(kept)
    for frame in kept:
        places.append(head + len(body))
        body += picture[ends[frame]:ends[frame + 1]]
    steps = bytearray(script)
    for at in range(SCRIPT_HEAD, len(steps), len(STILL_STEP)):
        if steps[at] < MOUND_FRAMES and not steps[at + 2] & picturelimit.JUMP:
            steps[at] = kept.index(MOUND_SHOWN[steps[at]])
    return {("BMP ", MOUND_PICTURE): struct.pack(f"<IH{len(kept)}I", head + len(body), len(kept), *places) + body,
            ("SCMD", MOUND_PICTURE): bytes(steps)}


PRICES_FIX = "item_prices"


def item_prices(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's (CHUNKS) objects with an item whose price was out of line, at its price now (itemprices.py)."""
    from . import itemprices
    return itemprices.repriced_chunks(chunks, {}, itemprices.sequel_price)


# The Veiled Alliance's two staircases (area 33h): the drawn steps were wall, and a click on them did nothing (the
# playtest of 2026-12-28). The steps are floor now, and the walk-in box at their foot (ravscripts' alliance_stairs_east
# and _west) covers those the hall's floor touches past the rail: the game steps between two walls' corners. The top two
# squares stay wall, since a party stepping over the rail there would stand on them outside the box.
ALLIANCE, ALLIANCE_AREA = "RGN033.GFF", 0x33
ALLIANCE_STAIRS_FIX = "alliance_stairs"
STAIRS_BOXES = ((5, 47), (69, 47))  # the boxes' own upper squares: one on each floor
STAIRS_STEPS = ((0, 0), (-1, 0), (-1, -1), (-2, 0), (-2, -1), (-3, -1), (-3, -2), (-4, -3))  # from there, up to the left
MAP_COLUMNS, FLOOR = 128, 0


def alliance_stairs(chunks: gff.Chunks) -> gff.Chunks:
    """The Alliance's walk map with the steps as floor; none where a step isn't wall (another map)."""
    key = "GMAP", ALLIANCE_AREA
    grid = bytearray(chunks.get(key, b""))
    for left, top in STAIRS_BOXES:
        for dx, dy in STAIRS_STEPS:
            at = (top + dy) * MAP_COLUMNS + left + dx
            if at >= len(grid) or grid[at] not in (0x40, 0xC0):
                return {}
            grid[at] = FLOOR
    return {key: bytes(grid)}


# The Sorrows' gate guard, Gargal: a knee-high heap of rubble south-west of him was a full wall (C0h: no way through and
# nothing seen past it), so a look at him from behind it said NO LINE OF SIGHT with him in plain view (the playtest of
# 2026-12-28). The heap stops steps only now (40h), as furniture does.
SORROWS_AREA, HEAP_SIGHT_FIX = 0x45, "sorrows_heap_sight"
HEAP_COLUMNS, HEAP_ROWS = range(110, 115), (83, 84)
WALL, NO_WAY = 0xC0, 0x40


def sorrows_heap(chunks: gff.Chunks) -> gff.Chunks:
    """The Sorrows' walk map with the rubble beside the gate guard seen over; none where it isn't wall (another map)."""
    key = "GMAP", SORROWS_AREA
    grid = bytearray(chunks.get(key, b""))
    heap = [row * MAP_COLUMNS + column for row in HEAP_ROWS for column in HEAP_COLUMNS]
    if len(grid) <= heap[-1] or any(grid[at] != WALL for at in heap):
        return {}
    for at in heap:
        grid[at] = NO_WAY
    return {key: bytes(grid)}


# The regions' mends, by file: each (its name, as a SKIP takes it; the chunks it makes from the region's)
REGION_MENDS = {SORROWS: ((SORROWS_BAGS_FIX, sorrows_bags), (HEAP_SIGHT_FIX, sorrows_heap)),
                ALLIANCE: ((ALLIANCE_STAIRS_FIX, alliance_stairs),)}
REGION_COPIES = {SORROWS: SORROWS_COPY}  # (the copies the mends alone need, beside ravfigures.REGIONS')

# The game's objects mended, each (its name, as a SKIP takes it; the chunks it makes from OBJEX.GFF's, none where
# there's nothing to do): the Great Feyr's and the Skeleton Warrior's names, Xarax's potion of free action, the intellect devourers' resistance class, the crystal
# rod's picture, the four pictureless magic items', the Ioun Stone that did nothing, the named items' names, the keys',
# the crypt's bracelet of Mind Bar, the coins named Fountain, the animation with no step, the cells' stand-in picture,
# the Clouds' mounds, the prices out of line
OBJECT_MENDS: Tuple[Tuple[str, Callable[[gff.Chunks], gff.Chunks]], ...] = (
    ("great_feyr", great_feyr), ("skeleton_warrior", skeleton_warrior),
    (FREE_ACTION_POTION_FIX, free_action_potion), (DEVOURER_FIX, devourer_objects),
    (CRYSTAL_ROD_FIX, crystal_rod_picture), (PICTURELESS_FIX, pictureless_items),
    (IOUN_STONE_FIX, ioun_stone), (NAMES_FIX, item_names), (KEYS_SKIP, key_names), (MIND_BAR_FIX, mind_bar_bracelet),
    (COIN_NAME_FIX, coin_heap_name), (STILL_SCRIPT_FIX, still_script),
    (STAND_IN_FIX, stand_in_picture), (MOUND_FIX, cloud_mounds), (PRICES_FIX, item_prices))
