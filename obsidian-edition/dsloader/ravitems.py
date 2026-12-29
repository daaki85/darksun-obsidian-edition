"""The party transfer's items the sequel lacks: every one comes across (Daaki's ask, 2026-11-22).

SSI's transfer (ravtransfer.py, CHARTRAN's work) gives an item the sequel's object that ITEMS.BIN pairs
with its Shattered Lands object, and a money bag where there is none: the mod's items, and some of
Shattered Lands' own (its quest items, two of its bags). Here each of those becomes an object of the
Loader's instead, made from the player's own files (nothing from either game is in the repository):

- its number: OWN_FIRST + the SL object below 10000, OWN_HIGH + (the SL object - 30000) for SL's
  30000 on (the sequel's objects stop at 13000 and start again at 30000; 14000-29999 are free);
- its OJFF record: Shattered Lands' (the two games' are alike), its picture the object's own number;
- its picture (BMP): Shattered Lands' as it is (the sequel draws that format too), each colour the
  nearest of the sequel's stable ones (RESOURCE.GFF's PAL 1000 entries no region palette changes;
  playtest/logs/2026-11-22-ravager-item-names.md);
- its RDFF records: the item (as the sequel's objects have it, 17h bytes) and its type (15 bytes);
- its type: a Grey Isles layout's (areaitems: SL 170 on) the sequel's that fits it (area_type); the mod's (SL 115
  on: ravager.mod_type, the types the Loader adds); else the sequel type
  most of SL's objects of that type are paired with (ITEMS.BIN: SL's bags with the sequel's bag);
  else KEEPSAKE_TYPE, a plain carried thing (SL's quest items: keepsakes, which the sequel's story
  doesn't know; a scroll of a spell the sequel lacks too);
- its name: the mod's own (ravager.mod_name); else the sequel's name of the same letters (a Grey Isles
  layout's item's name as the layout gives it, areaitems.sl_made); else one of KEEPSAKE names, after the
  mod's in DSCLOG2's ITEM_NAMES.

The objects are kept in the mod's dos folder (ADDED_FILE, each transfer's added to the last's), and
the Loader's copy of OBJEX.GFF takes them in (ravager.objects_fixed).
"""

import collections
import functools
import os
import struct
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from . import dataitems, gff
from .files import find_file, listed, opened

OWN_FIRST, OWN_HIGH, SL_HIGH = 20000, 14000, 30000
KEEPSAKE_TYPE = 9  # (the sequel's type of its money bag, its fruit and its plain things)
ADDED_FILE = "RAVITEMS.GFF"  # (in the mod's dos folder)
NAMES_CHUNK = ("TEXT", 1)  # (in ADDED_FILE: the keepsakes' names, a line each)
CHANGED_CHUNK = ("TEXT", 2)  # (... and what each of CHANGED is, a line each: carried.changed)
NAME_WIDTH = 92  # the pixels a name has in the sequel's item box (seen in play: "Messenger's Scroll" just fits)
SECOND_ROW = b" "  # (in NAMES_CHUNK: the line above goes on here, a name of over 15 letters)
# Shattered Lands' papers that are read from the pack, each with its object in the sequel, whose pack shows its USE button
# only for the objects 30000 to 30999 (DSUN.EXE file 996ABh, 99760h, 998B3h, 9A819h). Clear of the redrawn small
# figures' pictures too (ravdress.SMALL_BASE: 30080 on). Up to 2.21.7 they had OLD_PAPERS' (read_added, ravgear.mended).
PAPERS = {30058: 30073, 30060: 30074, 30061: 30075, 30062: 30076, 30063: 30077}
OLD_PAPERS = {OWN_HIGH + sl - SL_HIGH: new for sl, new in PAPERS.items()}
# Shattered Lands' fruit, each with its object among the numbers the sequel's own fruit and potions have, 31900 to 31999:
# one of those is eaten at once by whoever uses it, whatever its spell (DSUN.EXE file 99C3Bh). Free in OBJEX.GFF and
# RESOURCE.GFF both.
FRUIT_TYPE = 60  # (Shattered Lands' type of its fruit, and of its gems and tools, which have no power)
FRUIT = {sl: 31982 + i if i < 8 else 31991 + i - 8 for i, sl in enumerate(range(31017, 31032))}
# The weapons whose own picture is taller than the item box has room for beside INFO (ravager.BOX_TALL, whose numbers
# DSCLOG2 knows): the Cahulaks +1, Balk's Staff and Parting Staff have the picture of SSI's object for them, the same
# thing's, which the box has a small copy of. Any other tall one is drawn 16 high at most.
PICTURE_OF = {30003: 686, 30004: 687, 30044: 632}
# Shattered Lands' numbers (none of its items has one) for the items a map or another mod changed (carried.changed), and
# the sequel's for them, from OWN_CHANGED on: no picture of its own or the Loader's is there. A saved game holds them, so
# a number is never used again for another item: only add at the end
CHANGED, OWN_CHANGED = (*range(9900, 10000), *range(9500, 9800)), 19100
# The game's own items that Wake or the mod knows by their number: the fruit, the Messenger's Scroll and the Light of Dawn
# (gearlight). One that a map or another mod changed has its second number here, not OWN_CHANGED's or its map slot's:
# among the fruit's or the papers', or one that plain() knows. EDITED: their numbers as if in Shattered Lands. All free
# as above. (The mod's own lights and letters can't be a map's to change: the area editor offers the game's items.)
KNOWN = {**dict(zip(FRUIT, (*range(31943, 31950), *range(31953, 31960), 31963))), 30058: 30985, 30008: 19010}
EDITED = {sl: 9850 + i for i, sl in enumerate(KNOWN)}
_EDITED_OWN = {EDITED[sl]: own for sl, own in KNOWN.items()}
OBJECT_KINDS = ("OJFF", "RDFF", "BMP ")
OJFF_ICON = 0x0C
SL_ITEM_TYPE, SL_ITEM_NAME = 0x0A, 0x12
SL_ITEM_POWER, SL_ITEM_PLUS = 0x0F, 0x14  # (a byte, a signed byte: game.py's, which the sequel's layout rebinds)
ITEM_TYPE, ITEM_NAME = 0x0A, 0x14
ITEM_POWER, ITEM_PLUS = 0x10, 0x16  # (the sequel's: a word, a signed byte)
SL_TYPE_SIZE, SL_TYPE_SLOT = 20, 9  # (an SL item type, IT1R's; where it is worn, 0 nowhere)
ITEM_RECORD = bytes.fromhex("0000" "0000" "0f27" "0100" "0f27" "0000" "0000" "0000" "0000" "04ff" "0000" "00")
TOME_LIKE = 31300  # (the sequel's One-use Scroll whose object record the tome's copies, its icon its own)
ITEM_NUMBER_FIRST = 2000  # (the RDFF item records' numbers: the sequel's go to 1316)


def file_in(folder: str) -> str:
    """ADDED_FILE in FOLDER, however it is spelt there."""
    path = os.path.join(folder, ADDED_FILE)
    return path if os.path.exists(path) else find_file(folder, ADDED_FILE) or path


def own_object(sl_object: int) -> Optional[int]:
    """The Loader's sequel object for Shattered Lands' SL_OBJECT (None for one it can't number)."""
    if sl_object in PAPERS:
        return PAPERS[sl_object]
    if sl_object in FRUIT:
        return FRUIT[sl_object]
    if sl_object in _EDITED_OWN:
        return _EDITED_OWN[sl_object]
    if sl_object in CHANGED:
        return OWN_CHANGED + CHANGED.index(sl_object)
    if 0 < sl_object < 10000:
        return OWN_FIRST + sl_object
    if SL_HIGH <= sl_object < SL_HIGH + (OWN_FIRST - OWN_HIGH):
        return OWN_HIGH + sl_object - SL_HIGH
    return None


PLAIN = {own: own_object(sl) for sl, own in KNOWN.items()}


def plain(obj: int) -> int:
    """The sequel's object OBJ, or, of a changed item with a number of KNOWN's, the unchanged item's."""
    return PLAIN.get(obj, obj)


def clear_of_figures(added: gff.Chunks) -> gff.Chunks:
    """The transfer's objects ADDED as the sequel's copy takes them: a picture whose number is one the inventory
    screens' figures use (inventoryart.FIRST on, in the resource copy, which the game looks in first: 4608's own,
    24608, drew a man over its box and left its slot bare) has Shattered Lands' number of its object instead.
    That is a Grey Isles item's (areaitems.OBJECT_FIRST's 4600-4899), which no picture of the sequel's has."""
    from . import areaitems
    out = dict(added)
    first = OWN_FIRST + areaitems.OBJECT_FIRST  # (past inventoryart.FIRST, 24576)
    for own in range(first, first + 300):
        if ("OJFF", own) in out and ("BMP ", own) in out:
            record = bytearray(out[("OJFF", own)])
            struct.pack_into("<H", record, OJFF_ICON, own - OWN_FIRST)
            out[("OJFF", own)] = bytes(record)
            out[("BMP ", own - OWN_FIRST)] = out.pop(("BMP ", own))
    return out


def _first_record(chunks: gff.Chunks, obj: int) -> Optional[bytes]:
    try:
        recs, _ = dataitems.records(chunks[("RDFF", obj)])
    except (KeyError, gff.GffError, struct.error):
        return None
    return recs[0].data if recs and len(recs[0].data) >= SL_ITEM_TYPE + 2 else None


def sl_magic(rec: bytes) -> bool:
    """Whether Shattered Lands' item record REC is magic: a plus, a power, or a magic type (sprites')."""
    from . import sprites  # (by its own offsets, not game.py's: read with the sequel attached too, #756)
    return struct.unpack_from("b", rec, SL_ITEM_PLUS)[0] > 0 or rec[SL_ITEM_POWER] > 0 \
        or struct.unpack_from("<H", rec, SL_ITEM_TYPE)[0] in sprites.MAGIC_TYPES


def sequel_magic(rec: bytes) -> bool:
    """Whether the sequel's item record REC is magic: a plus or a power."""
    return len(rec) > ITEM_PLUS and (struct.unpack_from("b", rec, ITEM_PLUS)[0] > 0
                                     or struct.unpack_from("<H", rec, ITEM_POWER)[0] > 0)


def type_map(pairs: Dict[int, int], sl_objects: gff.Chunks, sequel_objects: gff.Chunks) -> Dict[int, int]:
    """Each SL item type, the sequel type most of its paired objects have (ITEMS.BIN's PAIRS)."""
    seen: Dict[int, collections.Counter] = collections.defaultdict(collections.Counter)
    for sl, wotr in pairs.items():
        a, b = _first_record(sl_objects, sl), _first_record(sequel_objects, wotr)
        if a is not None and b is not None:
            seen[struct.unpack_from("<H", a, SL_ITEM_TYPE)[0]][struct.unpack_from("<H", b, ITEM_TYPE)[0]] += 1
    return {t: c.most_common(1)[0][0] for t, c in seen.items()}


def sl_kinds() -> Dict[int, int]:
    """Shattered Lands' weapon types' kinds (specialize._TYPES: SL's whatever ravlog's layout has made
    specialize.KIND_OF_TYPE while the sequel is attached)."""
    from . import specialize
    return {t: specialize.KINDS.index(k) for k, ts in specialize._TYPES.items() for t in ts}


def sl_material(sl_table: bytes, sl_type: int) -> Optional[int]:
    """The material (restrict.material's) of SL_TYPE in Shattered Lands' type table SL_TABLE (IT1R, 20 bytes
    a type), None past it."""
    from . import restrict
    rec = sl_table[sl_type * SL_TYPE_SIZE:(sl_type + 1) * SL_TYPE_SIZE]
    return restrict.material(rec) if len(rec) == SL_TYPE_SIZE else None


def wotr_material(table: bytes, wotr_type: int) -> Optional[int]:
    """The material of WOTR_TYPE in the sequel's type table TABLE (its +4: SL's +8), None past it."""
    from . import ravager
    at = wotr_type * ravager.TYPE_SIZE + ravager.TYPE_MATERIAL
    if at >= len(table):
        return None
    low = table[at] & 0x0F
    return -1 if table[at] & 0x40 and not low else low


def same_weapon(sl_type: int, sl_table: bytes, wotr_type: int, wotr_table: bytes) -> bool:
    """Whether the sequel's WOTR_TYPE is SL's weapon type SL_TYPE's kind and material, melee or missile as it
    is (True for an SL type that isn't a weapon: nothing to keep)."""
    from . import ravager, restrict
    kind = sl_kinds().get(sl_type)
    if kind is None:
        return True
    hands = restrict.MELEE | restrict.MISSILE  # (a melee weapon not made a thrown one: the sequel's metal
    sl_flags = sl_table[sl_type * SL_TYPE_SIZE:sl_type * SL_TYPE_SIZE + 1]  # dagger 99 is only thrown)
    wotr_flags = wotr_table[wotr_type * ravager.TYPE_SIZE:wotr_type * ravager.TYPE_SIZE + 1]
    return ravager.rav_kinds().get(wotr_type) == kind and \
        wotr_material(wotr_table, wotr_type) == sl_material(sl_table, sl_type) and \
        len(sl_flags) == len(wotr_flags) == 1 and sl_flags[0] & hands == wotr_flags[0] & hands


def weapon_type(sl_type: int, types: Dict[int, int], sl_table: bytes, wotr_table: bytes) -> Optional[int]:
    """The sequel's type for Shattered Lands' own weapon type SL_TYPE (below game.GAME_TYPES) of the same kind
    and material: TYPES' (ITEMS.BIN's pairs' most) if it is, else the first of them: the sequel's own, the
    mod's (its metal great axe for SL's Great Axe +3), the Loader's copies of SL's types (ravager.SL_EXTRA_TYPES:
    the bone long sword); None if SL_TYPE isn't a weapon or none is."""
    from . import ravager
    if sl_type not in sl_kinds():
        return None
    first = [types[sl_type]] if sl_type in types else []
    for w in first + list(range(ravager.EXTRA_FIRST + len(ravager.SL_EXTRA_TYPES))):
        if same_weapon(sl_type, sl_table, w, wotr_table):
            return w
    return None


# Shattered Lands' types of worn things no pair of ITEMS.BIN's teaches a sequel type: SSI's pairs for their items name
# objects its OBJEX.GFF lacks (the Drake Armor 806, the Shimmer Armor 807, the Drake Shield 809, the Storm Ring 31217,
# the Iron Necklace 31219, the Serpent Boots 31220; its CHARTRAN made them money bags), so type_map has nothing for
# them and they came across as keepsakes, worn nowhere (2026-12-09, a transferred Drake Armor +1 with no armour's
# box). Each takes the sequel's own type of the same thing, the one its objects of that kind and power have: the
# leather chest armour (32: the Armor +1 of Resist Cold, 833, and +3 of Free Action, 834), the ring (45: 31205-31208), the necklace (70: 31209) and the boots (44: the
# Ranger Boots, 1603); the Drake Shield, of AC 2, a type of its own (ravager.DRAKE_SHIELD_OWN). And Tanelyv's chest piece (88: metal, AC 4), which SSI pairs with a Chain Armor of AC 2, the
# sequel's metal chest type of AC 4 (83). And the types whose pairs teach another thing (ravtransfer.PAIR_DROPS): the
# Light of Dawn's (74, a ring), the hearts', Nagi's Talisman's and the Golden Pendant's (87, worn at the neck), and
# Dagolar's Wand's (70, a keepsake as the other wands are: the sequel's Rods are wizards' alone).
SL_WORN_TYPES = {79: 32, 82: 32, 76: 45, 86: 70, 88: 83, 105: 44, 74: 45, 87: 70, 70: KEEPSAKE_TYPE}


def fits(sl_record: bytes, wotr_type: int, wotr_table: bytes) -> bool:
    """Whether the sequel's WOTR_TYPE (in WOTR_TABLE) is Shattered Lands' type record SL_RECORD (20 bytes) where
    an item's use shows: melee or missile, material, where it is worn, its damage dice, its AC and armour's bit."""
    from . import ravager, restrict
    row = wotr_table[wotr_type * ravager.TYPE_SIZE:(wotr_type + 1) * ravager.TYPE_SIZE]
    hands = restrict.MELEE | restrict.MISSILE
    return len(row) == ravager.TYPE_SIZE and len(sl_record) == SL_TYPE_SIZE \
        and sl_record[0] & hands == row[0] & hands \
        and wotr_material(wotr_table, wotr_type) == restrict.material(sl_record) \
        and sl_record[9] == row[5] and sl_record[12:15] == row[8:11] and sl_record[18] == row[14] \
        and sl_record[15] & 0x80 == row[11] & 0x80


def area_type(sl_record: bytes, base: Optional[int], types: Dict[int, int], sl_table: bytes, wotr_table: bytes,
              name: bytes = b"") -> int:
    """The sequel's type for an item type a Grey Isles layout made in Shattered Lands (areaitems: SL_RECORD, its
    base's type BASE changed, as the silt runners' Javelin and Short Sword's damage or Grey's Scale's chest and
    helm's metal and AC), one that fits it (fits): of the weapon kind its NAME says (the Javelin the mod's javelin,
    the Short Sword its bone short sword: a chatkcha's and a bone long sword's types changed), else the type BASE
    takes (sequel_type), else the first of BASE's kind (none, for armour: Grey's Scale's chest the mod's metal chest
    armour of AC 3, plate's; its helm the sequel's metal helm). Else BASE's type (a weapon one of its kind and
    material: wielded, as in Shattered Lands), else a keepsake. Before 2026-12-22 they were all keepsakes."""
    from . import ravager, specialize
    own = sequel_type(base, types, sl_table, wotr_table) if base is not None else None
    kinds = ravager.rav_kinds()
    fitting = [w for w in range(len(wotr_table) // ravager.TYPE_SIZE)
               if w != KEEPSAKE_TYPE and fits(sl_record, w, wotr_table)]
    said = [k for k, kind in enumerate(specialize.KINDS) if kind in name.decode("latin1").lower()]
    for w in fitting:
        if kinds.get(w) in said:
            return w
    if own in fitting:
        return own
    for w in fitting:
        if own is not None and kinds.get(w) == kinds.get(own):
            return w
    return KEEPSAKE_TYPE if own is None else own


def area_types(made: Dict[int, Tuple[Optional[int], bytes]], types: Dict[int, int], sl_table: bytes,
               wotr_table: bytes, names: Optional[Dict[int, bytes]] = None) -> Dict[int, int]:
    """Each item type the Grey Isles layouts made (areaitems.sl_made's MADE), the sequel's (area_type, by the name
    NAMES gives its item)."""
    from . import areaitems
    return {t: area_type(rec, base, types, sl_table, wotr_table,
                         (names or {}).get(t - areaitems.TYPE_FIRST + areaitems.SL_NAME_FIRST, b""))
            for t, (base, rec) in made.items()}


def sequel_type(sl_type: int, types: Dict[int, int], sl_table: bytes = b"", wotr_table: bytes = b"",
                area: Optional[Dict[int, int]] = None) -> int:
    """The sequel's type for an item of Shattered Lands' type SL_TYPE the Loader makes: a type a Grey Isles layout
    made AREA's (area_types), five plain Ravager weapons the sequel's own, the mod's types its (mod_type), SL's
    weapons one of their kind and material (weapon_type, with SL_TABLE and WOTR_TABLE), Grey's Scale's arms its own
    (ravager.GREY_ARMS_OWN), the Drake Shield its, the worn things of SL_WORN_TYPES theirs, the rest TYPES' (ITEMS.BIN's), else a keepsake."""
    from . import game, greyscale, ravager, ravtransfer
    if area and sl_type in area:
        return area[sl_type]
    if sl_type in (ravtransfer.SL_WIZARD_SCROLL, ravtransfer.SL_PRIEST_SCROLL):
        return KEEPSAKE_TYPE  # (the scrolls made here are of spells the sequel lacks: ravtransfer.item)
    weapon = ravager.sequel_weapon_type(sl_type)  # (five plain Ravager weapons: the sequel's own)
    if weapon is not None:
        return weapon
    if game.GAME_TYPES <= sl_type < game.GAME_TYPES + ravager.MOD_TYPES or sl_type in (
            *game.KREEN_TYPES, game.TORCH_TYPE, game.LANTERN_TYPE, game.MOONLIGHT_TYPE):
        return ravager.mod_type(sl_type)
    if sl_type == greyscale.ARMS_TYPE:  # (scale's AC under its +2, as in Shattered Lands)
        return ravager.GREY_ARMS_OWN
    if sl_type == ravager.DRAKE_SHIELD_TYPE:
        return ravager.DRAKE_SHIELD_OWN
    if sl_table and wotr_table:
        weapon = weapon_type(sl_type, types, sl_table, wotr_table)
        if weapon is not None:
            return weapon
    return SL_WORN_TYPES.get(sl_type, types.get(sl_type, KEEPSAKE_TYPE))


def cut_name(kept: gff.Chunks, record: bytes) -> bool:
    """Whether the sequel's item RECORD has a name on one row that is too long for it, with room for a second."""
    from . import ravager
    names = [n for n in kept.get(NAMES_CHUNK, b"").split(b"\n") if n]
    row = struct.unpack_from("<H", record, ITEM_NAME)[0] - ravager.KEEPSAKE_NAMES_FIRST
    return 0 <= row < len(names) and len(names[row]) >= ravager.NAME_KEPT and not is_long(names, row) \
        and (len(names) + 2 <= ravager.RAV_NAMES_FIRST - ravager.KEEPSAKE_NAMES_FIRST)


def stale(kept: gff.Chunks, own: int, sl_record: bytes, sl_table: bytes = b"", wotr_table: bytes = b"",
          area: Optional[Dict[int, int]] = None, area_names: Iterable[int] = (),
          types: Optional[Dict[int, int]] = None) -> bool:
    """Whether an earlier transfer's object OWN (in KEPT) has a type this Loader would no longer give the
    save's SL_RECORD, so it is made anew (an item of a type or name a Grey Isles layout made, AREA's types and
    AREA_NAMES' entries, always: before 2026-12-22 they crossed as nameless keepsakes, and a slot's item can
    change between starts): before 2026-11-27 the metal, obsidian and bone Ravager weapons (SL
    154-158) went across as the sequel's own type of their kind, and SL's own weapons as ITEMS.BIN's pairs'
    type, their material lost (a bone long sword an obsidian one). The mod's types are checked, and with
    SL_TABLE and WOTR_TABLE (the two games' type tables) SL's weapons' kind and material, and with TYPES (type_map's)
    the types of what is worn (before 2026-12-24 Tanelyv's arm piece was leg armour); a save already in
    the sequel keeps its own item records."""
    from . import game, greyscale, ravager
    if own in PLAIN:  # (its picture and name are the map's that changed it last)
        return True
    sl_type, = struct.unpack_from("<H", sl_record, SL_ITEM_TYPE)
    if sl_type in (area or {}) or struct.unpack_from("<H", sl_record, SL_ITEM_NAME)[0] in area_names:
        return True
    rec = _first_record(kept, own)
    if rec is None:
        return False
    if cut_name(kept, rec):
        return True
    kept_type, = struct.unpack_from("<H", rec, ITEM_TYPE)
    if game.GAME_TYPES <= sl_type < game.GAME_TYPES + ravager.MOD_TYPES or sl_type in (
            *game.KREEN_TYPES, game.MOONLIGHT_TYPE, greyscale.ARMS_TYPE, ravager.DRAKE_SHIELD_TYPE):
        return kept_type != sequel_type(sl_type, {})
    if sl_table and wotr_table and weapon_type(sl_type, {}, sl_table, wotr_table) is not None:
        return not same_weapon(sl_type, sl_table, kept_type, wotr_table)
    if sl_type in SL_WORN_TYPES:  # (before 2026-12-09 these were keepsakes, KEEPSAKE_TYPE: made anew)
        return kept_type == KEEPSAKE_TYPE
    if sl_type == game.BROKEN_ITEM_TYPE:  # (up to 2.21.7 the mod's stone pick had its object: one made a pick)
        return kept_type != sequel_type(sl_type, {})
    if types and sl_table[sl_type * SL_TYPE_SIZE:][SL_TYPE_SLOT:SL_TYPE_SLOT + 1].strip(b"\0"):
        return kept_type != sequel_type(sl_type, types, sl_table, wotr_table)
    return False


def sequel_names(text: bytes) -> Dict[bytes, int]:
    """The sequel's item names (RESOURCE.GFF's TEXT 1000, a line a name: line k is name k + 1), by
    their letters in capitals."""
    out: Dict[bytes, int] = {}
    for i, line in enumerate(text.split(b"\n")):
        line = line.rstrip(b"\r")
        if line:
            out.setdefault(line.upper(), i + 1)
    return out


def is_long(kept: Sequence[bytes], row: int) -> bool:
    """Whether the name at ROW of the keepsakes' KEPT has the row after it too."""
    return row + 1 < len(kept) and kept[row + 1] == SECOND_ROW != kept[row]


def kept_name(kept: List[bytes], text: bytes) -> int:
    """The number of the keepsake's name TEXT, added to KEPT if it isn't there: one of over 15 letters on two rows (up
    to 2.21.7 it had one, and was cut: that row stays, as a saved game's items name it). With no row left it
    takes a long name's second, whose first 15 letters stay (#1551), and with none of those left there is NO_NAME."""
    from . import ravager
    room = ravager.RAV_NAMES_FIRST - ravager.KEEPSAKE_NAMES_FIRST
    rows = [i for i, name in enumerate(kept) if name == text]
    if len(text) >= ravager.NAME_KEPT:
        whole = [i for i in rows if is_long(kept, i)]
        if whole or len(kept) + 2 <= room:
            if not whole:
                kept += [text, SECOND_ROW]
            rows = whole or [len(kept) - 2]
    if not rows and len(kept) < room:
        kept.append(text)
        rows = [len(kept) - 1]
    elif not rows and SECOND_ROW in kept[:room]:
        rows = [max(i for i in range(room) if kept[i] == SECOND_ROW)]
        kept[rows[0]] = text
    # (past the keepsakes' room come the sequel's own names RAV_NAMES)
    return ravager.KEEPSAKE_NAMES_FIRST + rows[0] if rows and rows[0] < room else ravager.NO_NAME


def papers_moved(added: gff.Chunks) -> gff.Chunks:
    """An earlier transfer's objects ADDED with those of its papers under OLD_PAPERS' numbers given PAPERS' too, for the
    items a saved game has (ravgear.mended). The old ones stay for a game not mended yet."""
    out = dict(added)
    kept = [n for n in out.get(NAMES_CHUNK, b"").split(b"\n") if n]
    for old, new in OLD_PAPERS.items():
        if any((kind, old) not in out for kind in OBJECT_KINDS) or ("RDFF", new) in out:
            continue
        from . import ravager
        recs, end = dataitems.records(out[("RDFF", old)])
        item = bytearray(recs[0].data)
        row = struct.unpack_from("<H", item, ITEM_NAME)[0] - ravager.KEEPSAKE_NAMES_FIRST
        if 0 <= row < len(kept):
            struct.pack_into("<H", item, ITEM_NAME, kept_name(kept, kept[row]))
        struct.pack_into("<h", item, 0, -new)
        record = bytearray(out[("OJFF", old)])
        struct.pack_into("<H", record, OJFF_ICON, new)
        out[("OJFF", new)], out[("BMP ", new)] = bytes(record), out[("BMP ", old)]
        out[("RDFF", new)] = dataitems.chunk([recs[0]._replace(data=bytes(item)), *recs[1:]], end)
        out[NAMES_CHUNK] = b"".join(n + b"\n" for n in kept)
    return out


def _lines(added: gff.Chunks, chunk: Tuple[str, int]) -> List[bytes]:
    return [line for line in added.get(chunk, b"").split(b"\n") if line]


def covers(added: gff.Chunks, more: gff.Chunks) -> bool:
    """Whether ADDED has all the objects that MORE, another ADDED_FILE's, has, and MORE's names and changed items in the
    same rows: the items in saved games go by the row. (A long name's second row may be another's by now: kept_name.)"""
    if not more.keys() - {NAMES_CHUNK, CHANGED_CHUNK} <= added.keys():
        return False
    for chunk in (NAMES_CHUNK, CHANGED_CHUNK):
        ours, theirs = _lines(added, chunk), _lines(more, chunk)
        if len(ours) < len(theirs) or any(theirs[row] not in (ours[row], SECOND_ROW) for row in range(len(theirs))):
            return False
    return True


def joined(kept: gff.Chunks, more: gff.Chunks) -> gff.Chunks:
    """What two mod folders' ADDED_FILEs have together: MORE where it has all of KEPT, else KEPT with MORE's other objects.
    Each keeps its number, as saves know it by that. A name or a changed item keeps its row too where KEPT has none there."""
    from . import ravager
    if covers(more, kept):
        return more
    names, theirs = _lines(kept, NAMES_CHUNK), _lines(more, NAMES_CHUNK)
    given, later = {}, []  # ({MORE's row: its name's number here})
    for row, name in enumerate(theirs):
        if name == SECOND_ROW:
            continue
        if row == len(names):
            names += theirs[row:row + 1 + is_long(theirs, row)]
        if names[row:row + 1] == [name]:
            given[row] = ravager.KEEPSAKE_NAMES_FIRST + row
        else:
            later.append(row)
    given.update((row, kept_name(names, theirs[row])) for row in later)
    book, changed = _lines(kept, CHANGED_CHUNK), _lines(more, CHANGED_CHUNK)
    for row, identity in enumerate(changed):
        if row == len(book) and identity not in book:
            book.append(identity)
    lost = {own_object(CHANGED[row]) for row, identity in enumerate(changed) if book[row:row + 1] != [identity]}
    book += [identity for identity in changed if identity not in book]
    out = {**{key: data for key, data in more.items() if key[1] not in lost}, **kept}
    for chunk in (NAMES_CHUNK, CHANGED_CHUNK):
        out.pop(chunk, None)
    numbers = [r.number for key, data in kept.items() if key[0] == "RDFF" for r in dataitems.records(data)[0]]
    number = max(numbers + [ITEM_NUMBER_FIRST - 1]) + 1
    for key in sorted(out.keys() - kept.keys()):
        if key[0] != "RDFF":
            continue
        recs, end = dataitems.records(out[key])
        item = bytearray(recs[0].data)
        row = struct.unpack_from("<H", item, ITEM_NAME)[0] - ravager.KEEPSAKE_NAMES_FIRST
        if row in given:
            struct.pack_into("<H", item, ITEM_NAME, given[row])
        out[key] = dataitems.chunk([recs[0]._replace(number=number, data=bytes(item)), *recs[1:]], end)
        number += 1
    for chunk, rows in (NAMES_CHUNK, names), (CHANGED_CHUNK, book[:len(CHANGED)]):
        if rows:
            out[chunk] = b"".join(row + b"\n" for row in rows)
    return kept if out == kept else out


class Names:
    """Names for the added items: the mod's, the sequel's own, or keepsakes' (KEPT, added in turn). AREA holds the
    names the Grey Isles layouts gave their items (areaitems.sl_made: the Skimmer Key, Grey's Scale), which
    Shattered Lands' table SL_NAMES lacks. FONT, the game's (art.Font), cuts a name to the sequel's item box."""

    def __init__(self, sl_names: bytes, sequel_text: bytes, kept: Sequence[bytes] = (),
                 area: Optional[Dict[int, bytes]] = None, font=None):
        self.font = font
        self.sl_names, self.sequel = sl_names, sequel_names(sequel_text)
        self.kept: List[bytes] = list(kept)
        self.area = dict(area or {})

    def sl_name(self, entry: int) -> bytes:
        from . import game, messengers, names
        if entry in self.area:
            return self.area[entry]
        if entry >= names.OWN:
            return {**names.NAMES, **messengers.NAMES}.get(entry, b"")
        return self.sl_names[entry * game.ITEM_NAME_SIZE:(entry + 1) * game.ITEM_NAME_SIZE].split(b"\0")[0]

    def number(self, entry: int) -> int:
        from . import names, ravager
        if entry in names.NAMES:
            return ravager.mod_name(entry)
        text = self.sl_name(entry)
        if not text:  # (an empty row isn't read back: every later name would be the one after its own)
            return ravager.NO_NAME
        if text.upper() in self.sequel:
            return self.sequel[text.upper()]
        if entry in self.area:  # (a Grey Isles item named as one of the mod's, the Inixhide: the mod's name)
            mod = [e for e, n in sorted(names.NAMES.items()) if n.upper() == text.upper()]
            if mod:
                return ravager.mod_name(mod[0])
        return kept_name(self.kept, self.fitting(text))

    def fitting(self, text: bytes) -> bytes:
        """TEXT, a map maker's of up to 24 letters, as far as it fits the sequel's item box (NAME_WIDTH): the game goes on
        at the screen's left edge with the rest. Every name of the game's and the mod's fits whole."""
        while self.font and sum(self.font.glyph(ch)[0] for ch in text.decode("cp437")) > NAME_WIDTH:
            text = text[:-1].rstrip(b" '-.,")
        return text


SCREEN_OWN = range(1, 16)  # (palette numbers the sequel's screens set for themselves)


def region_palettes(game_dir: str) -> List[bytes]:
    """Every region's map palette in the sequel's folder GAME_DIR (each RGNxxx.GFF holds one PAL), the
    files' names in any case: what stable_colours is given (ravarrows, ravgear, ravtransfer, ravui)."""
    import os
    out = []
    for name in listed(game_dir):  # (the folder's own names: no pattern, so a folder named "Dark Sun [GOG]"
        #                             is read as it is, Codex's #887)
        if not (name.upper().startswith("RGN") and name.upper().endswith(".GFF")):
            continue
        path = os.path.join(game_dir, name)
        if not os.path.isfile(path):
            continue
        with opened(path) as f:
            out += [v for k, v in gff.read_gff(f.read()).items() if k[0] == "PAL "]
    return out


def stable_colours(resources: gff.Chunks, region_palettes: Iterable[bytes]) -> List[Tuple[int, Tuple[int, int, int]]]:
    """The sequel's palette numbers no region changes (PAL 1000's, as every region palette has them), but
    SCREEN_OWN's: the inventory and shop screens set those themselves (2026-11-25: a picture's 2, PAL
    1000's light blue, showed pure blue there)."""
    from . import art
    base = resources[("PAL ", 1000)]
    palettes = [p for p in region_palettes if len(p) >= 768]
    colours = art.palette_colours(base)
    return [(c, colours[c]) for c in range(SCREEN_OWN.stop, 256) if all(p[c * 3:c * 3 + 3] == base[c * 3:c * 3 + 3] for p in palettes)]


@functools.lru_cache(maxsize=None)
def drawn():
    """{our own Shattered Lands icon, as rows: the same item's drawn for the sequel}: art/'s sl and wr folders."""
    from . import icons, isles
    rows = lambda p: tuple(map(tuple, icons.decode(p.read_bytes())))  # noqa: E731
    pairs = ((sl, sl.parents[1] / "wr" / sl.name) for folder in (isles.ROOT / "items/sl", isles.ROOT.parent / "item-icons/sl")
             for sl in sorted(folder.glob("*.chunk")))
    return {rows(sl): wr.read_bytes() for sl, wr in pairs if wr.exists()}


@functools.lru_cache(maxsize=1024)  # (the pictures share their colours)
def _nearest(rgb: tuple, among: tuple) -> int:
    return min(among, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0]


def picture(sl_picture: bytes, sl_palette, stable) -> bytes:
    """A Shattered Lands picture, each colour the nearest of the sequel's STABLE ones (0 kept), but those
    Shattered Lands cycles: the sequel's cycled ones of the same colour (ravshine.sequel_colour), so a magic
    item shines in the sequel as in Shattered Lands (they lay still here before 2026-11-29). An icon of ours with a
    drawing for the sequel is that drawing."""
    from . import icons, owncolors, ravshine
    own = drawn().get(tuple(map(tuple, icons.decode(sl_picture))))
    if own is not None:
        owncolors.paired(own, sl_picture)
        return own
    cache: Dict[int, int] = {}
    among = tuple((number, tuple(rgb)) for number, rgb in stable)

    def nearest(p):
        if not p:
            return p
        if p not in cache:
            cycled = ravshine.sequel_colour(p)
            cache[p] = cycled if cycled is not None else owncolors.Own(_nearest(tuple(sl_palette[p]), among), p)
        return cache[p]
    return icons.encode([[nearest(p) for p in row] for row in icons.decode(sl_picture)])


def note_colors(added: gff.Chunks, sl_objects: gff.Chunks, sl_palette, stable) -> None:
    """The pictures of ADDED (a transfer's, made on an earlier day) as Shattered Lands' SL_OBJECTS have them, for owncolors."""
    for (kind, obj), record in sl_objects.items():
        if kind == "OJFF" and len(record) >= OJFF_ICON + 2 and ("BMP ", own_object(obj)) in added:
            theirs = sl_objects.get(("BMP ", struct.unpack_from("<H", record, OJFF_ICON)[0]))
            if theirs:
                picture(theirs, sl_palette, stable)


def boxed(chunk: bytes) -> bytes:
    """A picture's CHUNK, drawn smaller if it is taller than the item box has room for (icons.fit_box)."""
    from . import icons
    rows = icons.decode(chunk)
    return icons.encode(icons.fit_box(rows)) if len(rows) > icons.BOX_PICTURE else chunk


def item_records(obj: int, number: int, type_record: bytes, wotr_type: int, name: int, power: int) -> bytes:
    """An added object's RDFF chunk: its item record and its type's, as the sequel's objects have them."""
    item = bytearray(ITEM_RECORD)
    struct.pack_into("<h", item, 0, -obj)
    struct.pack_into("<H", item, ITEM_TYPE, wotr_type)
    struct.pack_into("<H", item, 0x10, power)
    struct.pack_into("<H", item, ITEM_NAME, name)
    recs = [dataitems.Record(1, 0, 1, number, 0, bytes(item)),
            dataitems.Record(3, 0, 4, wotr_type, 5, type_record)]
    return dataitems.chunk(recs, dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))


NAMELESS = "no room left for its name"


def type_name(objects: gff.Chunks, wotr_type: int) -> int:
    """The name most of the sequel's own items of type WOTR_TYPE have (a Longsword), for one with no room for its own."""
    from . import ravager
    found: Dict[int, int] = {}
    for (kind, n) in objects:
        record = _first_record(objects, n) if kind == "RDFF" else None
        if record and len(record) == len(ITEM_RECORD) and struct.unpack_from("<H", record, ITEM_TYPE)[0] == wotr_type:
            name, = struct.unpack_from("<H", record, ITEM_NAME)
            if 0 < name < ravager.NAMES_GAME:
                found[name] = found.get(name, 0) + 1
    return max(sorted(found), key=found.get) if found else ravager.NO_NAME


def make(sl_items: Dict[int, bytes], sl_objects: gff.Chunks, sequel_objects: gff.Chunks, types: Dict[int, int],
         names: Names, sl_palette, stable, type_table: bytes, number: int = ITEM_NUMBER_FIRST,
         sl_table: bytes = b"", area: Optional[Dict[int, int]] = None
         ) -> Tuple[Dict[int, int], gff.Chunks, List[Tuple[int, str]]]:
    """For each SL object in SL_ITEMS (a save's item record of it), the Loader's object: the pairs
    (SL object -> its own), their chunks, and those that couldn't be made, with why. SL_TABLE (SL's type
    table) gives SL's weapons a sequel type of their kind and material (sequel_type); AREA the types the
    Grey Isles layouts made theirs (area_types)."""
    from . import ravager, ravtransfer
    pairs: Dict[int, int] = {}
    chunks: gff.Chunks = {}
    failed: List[Tuple[int, str]] = []
    for sl, rec in sorted(sl_items.items()):
        own = own_object(sl)
        oj = sl_objects.get(("OJFF", sl))
        if own is None or oj is None:
            failed.append((sl, "no number for it" if own is None else "no object of it in Shattered Lands"))
            continue
        icon, = struct.unpack_from("<H", oj, OJFF_ICON)
        pic = sl_objects.get(("BMP ", icon))
        if pic is None:
            failed.append((sl, "no picture"))
            continue
        sl_type, = struct.unpack_from("<H", rec, SL_ITEM_TYPE)
        # (a fruit's uses are counted where the keepsakes' are, not the gems', whose type its own teaches)
        wotr_type = KEEPSAKE_TYPE if sl_type == FRUIT_TYPE and rec[SL_ITEM_POWER] else \
            sequel_type(sl_type, types, sl_table, type_table, area)
        book = ravtransfer.book_spell(rec)
        if book:  # (the Tome of Understanding, the Manual of Quickness: a scroll of the sequel's, read through DSCLOG2's TOME)
            wotr_type = ravtransfer.WIZARD_SCROLL
            oj = sequel_objects.get(("OJFF", TOME_LIKE), oj)
        t = type_table[wotr_type * ravager.TYPE_SIZE:(wotr_type + 1) * ravager.TYPE_SIZE]
        if len(t) != ravager.TYPE_SIZE:
            failed.append((sl, f"no type {wotr_type}"))
            continue
        entry, = struct.unpack_from("<H", rec, SL_ITEM_NAME)
        name = names.number(entry)
        if name == ravager.NO_NAME:
            name = type_name(sequel_objects, wotr_type)
            if names.sl_name(entry):  # (not one that has no name in Shattered Lands either)
                failed.append((sl, NAMELESS))
        record, drawn_as = bytearray(oj), picture(pic, sl_palette, stable)
        like = sequel_objects.get(("OJFF", PICTURE_OF.get(sl, -1)))
        struct.pack_into("<H", record, OJFF_ICON, own if like is None else struct.unpack_from("<H", like, OJFF_ICON)[0])
        chunks[("OJFF", own)] = bytes(record)
        chunks[("BMP ", own)] = drawn_as if own in ravager.BOX_TALL else boxed(drawn_as)
        chunks[("RDFF", own)] = item_records(own, number, t, wotr_type, name,
                                             book + 1 if book else 0)
        pairs[sl] = own
        number += 1
    return pairs, chunks, failed
