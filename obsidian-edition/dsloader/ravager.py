"""Obsidian Edition for Wake of the Ravager: the sequel's side of the Loader.

Wake of the Ravager (GOG 1.1, DSUN.EXE 634,416 bytes) runs on Shattered Lands' engine, recompiled with
other record sizes and addresses, so the mod's patches are found in it one by one (the port plan:
reports/wake-of-the-ravager-port-plan.md in the repository). This module holds what is known:

  * WOTR_SIZE and is_wotr_dir: a folder is Wake of the Ravager's by its DSUN.EXE's size.
  * PATCHES: the patched copy's changes (DSUNLOG2.EXE), each found in the sequel's program and read
    against Shattered Lands' (its twin's offset; the original bytes are checked as the copy is made,
    as gamepatch.patched does for Shattered Lands). Most reuse Shattered Lands' patch bytes; those
    whose code differs round them carry the sequel's own.
  * SPELL_FIXES: the spell records' fixes. The sequel keeps no spell table in its program: each spell
    is RESOURCE.GFF's DATA chunk 0-319, 73 bytes, whose first 32 are Shattered Lands' record. A fix
    is gamepatch's patch of the same name (its bytes) written to the same field of the sequel's
    record, only where that record still holds the original bytes (SSI fixed two itself: Dispel
    Magic's "No spell use" and Bestow Curse's save, left out here).
  * SCRIPT_FIXES: the game's own script slips, mended in GPLDATA.GFF's copy (bytes of a GPL chunk,
    checked as the copy is made).
  * prepare: writes DSUNLOG2.EXE and the copies of RESOURCE.GFF and GPLDATA.GFF into the mod's dos
    folder (the helper, DSCLOG2.EXE, opens them for the game's own).
  * conf_lines: the DOSBox autoexec that starts it: the game folder as C: (the copy reads its data
    from the current folder, the "path" patch), its CD as D: (GOG's game.ins, as GOG's own config
    mounts it) as F:, the mod's dos folder as D: as for Shattered Lands, EMS off and UMBPLUS.COM first
    (the sequel runs on XMS without EMS: measured).

The data files' copies are read in place of the game's through the helper's file redirection (its
COPIES table), so the game folder is never written to."""

import itertools
import os
import stat
import struct
from typing import Callable, Collection, Dict, List, Optional, Sequence, Tuple

from . import game, gamepatch, gff, look, picturelimit, ravarrows, ravdress, ravfigures, ravicons, ravportraits, \
    ravspells, ravui
from .gamepatch import Patch
from .files import find_file, opened, without

WOTR_SIZE = 634416  # DSUN.EXE of the GOG release (1.1)
PATCHED_EXE = "DSUNLOG2.EXE"
RESOURCE_FILE = "RESOURCE.GFF"
RESOURCE_COPY = "RESOURC2.GFF"  # (the copy's name in the mod's dos folder: SL's own copy is RESOURCE.GFF there)
SCRIPT_FILE = "GPLDATA.GFF"
SCRIPT_COPY = "GPLDAT2.GFF"  # (likewise: the helper opens it for GPLDATA.GFF)
OBJECTS_FILE = "OBJEX.GFF"
OBJECTS_COPY = "OBJEX2.GFF"  # (likewise: the helper opens it for OBJEX.GFF)
ARGS = "-W0 -L"  # (as GOG's RAVAGER.BAT starts it)
CD_DRIVE = "f"  # (the game finds its CD through MSCDEX, whatever the letter: D: stays the mod's dos
# folder, as for Shattered Lands, where GAMEEND.COM and the helper look)

_SL = {p.name: p for p in gamepatch.PATCHES}
AC_LIMIT_WOTR = ("f646f901742e6a68ff76069a5200080683c4048bd03d05007e0d05fbffbb030099f7fb8bd0eb0233d2b805002b"
                 "c28946fc8976fe")  # (gamepatch.AC_LIMIT_SL's twin)


def _sl(name: str, at: int) -> Patch:
    """Shattered Lands' patch NAME, its bytes as they are, at the sequel's offset AT."""
    p = _SL[name]
    return Patch(name, at, p.original, p.replacement)


# "New" counted as "Okay" (SL's NEW_AS_OKAY, gamepatch's comment): the sequel's tests for Okay, "cmp byte
# es:[bx+14h],1" then "jz" or "jnz" on the creature table's record, each SL's found side by side (the engine
# fixes' audit, 2026-11-28: 23 of SL's 24; its 89B75h has no counterpart), its jump made "jbe" or "ja". Left
# as they are, as in SL: the status shown under the portrait (7A41Bh, SL's 71DB6h) and 64108h (SL's 5FCE4h);
# and the sequel's own 5B2D7h, 5B341h, 84F04h, not SL's. The attack command's three (AMMO_OK_SITES) are the
# ammo_okay patches.
_OKAY_TEST = bytes.fromhex("26807f1401")  # cmp byte es:[bx+14h],1 (SL's gamepatch.OKAY_TEST at +1Ch)
AMMO_OK_SITES = ((0x5CA92, 0x74), (0x5CAF7, 0x75), (0x5CB64, 0x74))  # (SL's 5843Fh, 584A4h, 5850Eh)
NEW_AS_OKAY = ((0x20014, 0x75), (0x20B62, 0x74), (0x20FFD, 0x75), (0x21D6A, 0x75), (0x237E9, 0x74),
               (0x24017, 0x74), (0x243DB, 0x74), (0x59CD2, 0x74), (0x5B605, 0x74), (0x5CA3C, 0x75),
               (0x5CD0F, 0x74), (0x5CE4F, 0x75), (0x5E710, 0x75), (0x5F3CF, 0x75), (0x615D0, 0x75),
               (0x74360, 0x75), (0x8C6BA, 0x74), (0x8CB1F, 0x74), (0x8CF27, 0x74))


# The program's changes. Each offset found by byte likeness and read side by side with Shattered
# Lands' (playtest/logs/2026-11-19-ravager-fixes.md and -fixes-2.md); the bytes are checked as the
# copy is made, so a wrong offset stops the copy rather than breaking the game.
VEC_RAND = gamepatch.VEC_RAND  # (as DSCLOG2's: dos/dsclog2.asm)
VEC_PIC_FULL, VEC_PIC_PLACE, VEC_PIC_COUNT, VEC_PIC_FAIL = 0xC0, 0xC1, 0xC2, 0xC3
VEC_REAR = 0xC4  # (DSCLOG2's MISSILE_REAR)
VEC_REST_POISON = 0xC5  # (DSCLOG2's REST_POISON)
VEC_NPP = 0xC6  # (DSCLOG2's NPP_SAVE)
VEC_ACID_ROUNDS, VEC_ACID_BURN, VEC_ACID_ONCE, VEC_ACID_USE, VEC_ACID_ROUND = 0xC7, 0xC8, 0xC9, 0xCA, 0xCB
VEC_IMAGE, VEC_BLOW = 0xCC, 0xCD  # (DSCLOG2's IMAGE_SPELL, IMAGE_BLOW)  # (DSCLOG2's own: 66h is DOSBox's)
VEC_USE, VEC_WIN = 0xCE, 0xCF  # (DSCLOG2's PROBE_USE, PROBE_WIN: the spell slots on USE)
VEC_ITEM_BOX = 0xD0  # (DSCLOG2's PROBE_ITEM_BOX: charges in item boxes)
VEC_CHAR = 0xD1  # (DSCLOG2's PROBE_CHAR: THAC0, saves and thief skills on the inventory)
VEC_CAST, VEC_SCROLL, VEC_TICK = 0xD2, 0xD3, 0xD4  # (DSCLOG2's PROBE_CAST, PROBE_SCROLL, PROBE_TICK: names over figures)
VEC_FLIP, VEC_POINTER = 0xD5, 0xD6  # (DSCLOG2's FLIP_SITE, PROBE_POINTER: the combat log's panel)
VEC_LOOK = 0xDA  # (DSCLOG2's PROBE_LOOK: the monster's defences in the Look box)
VEC_VIEW = 0xD9  # (DSCLOG2's PROBE_VIEW: the saves, MOVE and THAC0 on View Character)
VEC_FOLLOW = 0xD8  # (DSCLOG2's PROBE_FOLLOW: the same after the view follows a figure)
VEC_HELM_AC, VEC_BOX_AC = 0xDD, 0xDE  # (DSCLOG2's PROBE_HELM_AC, PROBE_BOX_AC: a Helm's AC 1)
VEC_HELD_HIT, VEC_HELD_DAMAGE = 0xDF, 0xE0  # (DSCLOG2's HELD_HIT, HELD_DAMAGE: AD&D's held target)
VEC_TWO, VEC_OFF_HAND, VEC_ROLL_MAX = 0xE1, 0xE2, 0xE3  # (DSCLOG2's PROBE_TWO, OFF_HAND: AD&D's two weapons)
VEC_CAH_TWO, VEC_CAH_SWING = 0xE5, 0xE6  # (DSCLOG2's CAH_TWO, CAH_SWING: the cahulaks' two heads)
VEC_CAH_HIT, VEC_CAH_MOVE = 0xE7, 0xE8  # (DSCLOG2's CAH_HIT, CAH_MOVE: the cahulaks' tangle)
VEC_REACH, VEC_RANGER_LEVEL, VEC_ENL_ROLL, VEC_ENL_SITE = 0xE9, 0xEA, 0xEB, 0xEC
VEC_SCROLL_LEARN, VEC_LEARN_SAID, VEC_LEARN_REFUSED = 0xED, 0xEE, 0xEF  # (DSCLOG2's preservers' INT)
VEC_SITE = 0xF5  # (DSCLOG2's SITE: INT F5h and a byte, the site's number in its SITE_TABLE)
VEC_UNSEEN = 0xF6  # (DSCLOG2's UNSEEN: no shot at an unseen target in starlight; SITE_TABLE is full)
VEC_FLESH_ROLL, VEC_FLESH_KEEP, VEC_FLESH_LEVEL = 0xF7, 0xF8, 0xF9  # (DSCLOG2's FLESH ARMOR, the same)
VEC_FOE_WAY = 0xFA  # (the square beside a foe to walk to, DSCLOG2's FOE_WAY: foeways.py)
VEC_BLUR_SAVE, VEC_FSHIELD_SAVE = 0xF3, 0xF4  # (DSCLOG2's BLUR_SAVE, FSHIELD_SAVE: the spells as the manual has them)
VEC_PICK_ANY, VEC_PICK_LIST, VEC_PICK_PAGE = 0xF0, 0xF1, 0xF2  # (DSCLOG2's PICK_ANY, PICK_LIST, PICK_PAGE: preservers' INT at a level up)
# the effects' records (31 bytes: the name, 29, and the icon), file offset (the load + 3C870h: ravlog's
# EFFECT_RECORDS), and the empty one the stinkpots' Nauseated takes (DSCLOG2's STINK_EFFECT)
EFFECT_RECORDS_FILE, NAUSEATED = 0x3C870 + 0x5200, 12
SAVE_PENALTY = 88  # (Minor Malison's, empty in the game's table too)
VEC_TWO_HANDED = 0xE4  # (DSCLOG2's TWO_HANDED: a half-giant's two-handed weapon in one hand)
VEC_HP_BEST = 0xDC  # (DSCLOG2's PROBE_HP_BEST: a hit die rolled twice, the better kept)
VEC_CR_HP = 0xDB  # (DSCLOG2's PROBE_CR_HP: THAC0 beside the hit points on the creation screen)
VEC_CENTRE = 0xD7  # (DSCLOG2's PROBE_CENTRE: a move of the view drawn again at once while the panel is shown)
HELPER_EXE = "DSCLOG2.EXE"
# The rule changes (game.RULE_*) ported to the sequel: the only ones the Loader turns on in DSCLOG2's
# header and counts in the dice log; the rest of the Options tab's rules leave the sequel as it is.
RULES_PORTED = (game.RULE_HP_BEST | game.RULE_HELMS | game.RULE_HELD | game.RULE_TWO_WEAPONS
                | game.RULE_HALF_GIANT | game.RULE_CAHULAKS | game.RULE_SIZE | game.RULE_RANGER_CAST
                | game.RULE_ENLARGE | game.RULE_INT_LEARN | game.RULE_REST | game.RULE_RESTRICT
                | game.RULE_ITEM_SAVES | game.RULE_MULTI_HP | game.RULE_ROLLED | game.RULE_ADND_TABLES
                | game.RULE_CON | game.RULE_DUAL_CLASS | game.RULE_AGING | game.RULE_STEALTH
                | game.RULE_SPECIALIZE | game.RULE_KITS | game.RULE_THIEF_TABLE | game.RULE_CHA_PRICES
                | game.RULE_LEVEL_10 | game.RULE_NEW_SPELLS | game.RULE_TRAVEL)
# Helms: the sequel's two helm types, 55 (AC 0, the hat too: any item of it but one named a hat, name 27h, counts
# AC 1 with RULE_HELMS: DSCLOG2's PROBE_HELM_AC; the Cloud Helm and the Helm of Might, RAV_NAMED, among them) and 56 (a Helm and the Helm of Domination: AC 1 of its own)
HELM_TYPE, HAT_NAME, ITEM_NAME = 55, 0x27, 0x14
# Two of the sequel's own items add more to thief skills than any boots or gloves (the user's, 2026-11-29: DSCLOG2's
# THIEF GEAR, RavGameData.boots_quiet and climb_gear): its Boots (the cluebook's Ranger Boots, the power 147h on the
# feet: movement +6) RANGER_QUIET to moving silently, where other boots add stealth.BOOTS_QUIET; Elovan's drake-claw
# Gloves +3 (type 42, a weapon held in a hand) GLOVES_CLIMB to climbing walls.
RANGER_BOOTS_POWER, RANGER_QUIET = 0x147, 20
GLOVES_TYPE, GLOVES_CLIMB = 42, 10
# and the mod's Bone Helm (its type the Loader's for SL's 117, which only it has: AC 1 with RULE_HELMS too,
# DSCLOG2's BONE_HELM_TYPE; Shattered Lands' DSCLOG HELM_BONE)
BONE_HELM_TYPE = 104  # (mod_type(117): GAME_TYPES + 117 - 115)
# the XP table's reads (its "imul eax,eax,64h": XP_NEED's sites, 3 bytes on)
XP_READS = (0x6C3E4, 0x6C48A, 0x6C4CC, 0x6FB8B, 0x958E3, 0x95931, 0x9597A, 0x95C84)
MENU_WORD = 0x1F7E  # (DS: gamepatch.MENU_FATAL's place)
DS_FILE = 0x47E0 * 16 + 0x5200  # the data segment's start in DSUN.EXE (its DGROUP, past the header)
# The level cap by XP (game.RULE_LEVEL_10; DSCLOG2's LEVEL_ROOM): a class goes up while its next level
# needs no more than its share of RAV_XP_CAP (the owner's, 2026-11-25: most characters of three classes
# reach 15th, of one or two higher), past the game's cap of 15, up to the XP table's 30th level (the owner's,
# 2026-11-25: no stop at 20th)
RAV_XP_CAP, RAV_LEVEL_MOST = 5_625_000, 30
# (the sheet's classes 1-17 to the XP table's rows 1-8, tables.ROWS: game.class_group)


def xp_share(classes: Sequence[int], levels: Sequence[int], human: bool, rows: bool = False) -> int:
    """The XP the first class of a character may gather under RAV_XP_CAP (DSCLOG2's LEVEL_ROOM): all of
    it for one class, an equal share for several (not a human), and for a human what is left after the
    XP its old classes' levels needed (slots 1 and 2). CLASSES the sheet's (1-17), or rows (1-8) with
    ROWS, as View Character's copy has them."""
    from . import tables
    if not human:
        n = sum(1 for c in classes if c)
        return RAV_XP_CAP // n if n else RAV_XP_CAP
    share = RAV_XP_CAP
    for cls, level in zip(classes[1:3], levels[1:3]):
        row = cls if rows else game.class_group(cls)
        if row and 1 <= level <= RAV_LEVEL_MOST:
            share = max(share - tables.RAV_XP[tables.ROWS[row - 1]][level - 1], 0)
    return share


def level_room(classes: Sequence[int], levels: Sequence[int], human: bool, slot: int, rows: bool = False) -> bool:
    """Whether the class in SLOT may go up a level under the cap (LEVEL_ROOM's CF): its next level's
    XP (tables.RAV_XP at its level) no more than its share, and below 30th."""
    from . import tables
    cls, level = classes[slot], levels[slot]
    row = cls if rows else game.class_group(cls)
    if not row or not 0 <= level < RAV_LEVEL_MOST:
        return False
    return tables.RAV_XP[tables.ROWS[row - 1]][level] <= xp_share(classes, levels, human, rows)


def level_most(row: str, classes: int) -> int:
    """The highest level a class of ROW reaches under the cap in a character of CLASSES classes."""
    from . import tables
    share, level = RAV_XP_CAP // classes, 1
    while level < RAV_LEVEL_MOST and tables.RAV_XP[row][level] <= share:
        level += 1
    return level

# The game's reads of an item's name (file offsets: SITE_NAME's)
NAME_READS = (0x5E496, 0x768A3, 0x7B036, 0x7B081, 0x98CAA, 0x9A227, 0x9A252)
# The item names: the game's table holds 256 (RESOURCE.GFF's TEXT 1000: its 255 lines are names 1-255);
# DSCLOG2's ITEM_NAMES (its header's +196, NAMES_ROOM of NAME_KEPT bytes, written by the Loader as it
# attaches) are names 256 on. The mod's own come first, each at 256 + its Shattered Lands entry less
# names.OWN (so the mod's Short Sword, SL's 144h, is 258).
NAMES_GAME, NAMES_ROOM, NAME_KEPT = 256, 166, 16
# The Eternal Light Coin's name (417) spans two storage rows, so 418, which items in older games hold for "no
# name", stays an unnamed item. A helper from before the continual lanterns has the rows to there, or to 417.
LONG_NAME, NO_NAME = 417, 418
NAME_STORAGE_ROWS = NAMES_ROOM
RAV_TSR_NAMES_OFF, TSR_NAMES_COUNT = 196, 198  # (DSCLOG2's NAMES_OFF; DSCLOG's +196 is THING_GONE: RAV_ keeps the header test on DSCLOG's fields)
# The party transfer's keepsakes' names (ravitems) after the mod's, names.EXTRA (59 since the Chitinward's three,
# 2026-11-30) of them: at 50 they took the places of the last six, the Ravager weapons' (Great Sword, Lotulis,
# Double Spear, Trikal, Javelin, Darts), so a Bone Great Sword +1 showed "Long Sword", the first keepsake's
# (2026-11-27).
KEEPSAKE_NAMES_FIRST = NAMES_GAME + 59


# Names of the sequel's own for its items of a power of their own that the game showed plainly ("Longsword",
# "Ring"...), and for what the party transfer makes of Shattered Lands' named rings, belt and helms (the user's,
# 2026-11-30: "can we give these names?"): the RAV_NAMES_ROOM places of ITEM_NAMES before NO_NAME, so the keepsakes' end
# before them. Each object of RAV_NAMED is given its name (ravobjects.named): its OBJEX.GFF record (an object
# mend), ravgear's placed copies and the transfer's items. 15 letters at most (NAME_KEPT), as the game's own.
RAV_NAMES_ROOM = 18
RAV_NAMES_FIRST = NO_NAME - RAV_NAMES_ROOM  # (400)
RAV_NAMES = (b"Agafari Sage", b"Sandstrider", b"Drakeclaw Glove", b"Ranger Boots", b"Scarab/Protectn",
             b"Ring/Strength", b"Cloud Helm", b"Dusk Robe", b"Steadfast Ring", b"Ring of Insight", b"El's Ring",
             b"Wind Ring", b"Belt of Might", b"Helm of Might", b"Helm/Contempltn")
# the objects: the Wooden Longsword +1 of INT +3 (685) and Stone Dagger +3 of movement +1 (688), what SSI's
# transfer made of Draketooth and Dag's Dagger, here a blade of their own; Elovan's Gloves +3 (680); the Boots
# (1603, the clue book's Ranger Boots); the Amulet +1 (30010, its Scarab of Protection); the Ring of STR +1
# (31200, its Ring of Strength); the Helm +3 (805, its "Cloud"); the transfer's Rings for the Steadfast Ring,
# the Ring of Insight, the Wind Ring and El's Ring (31205-31208), its Belt (836) and Helms (844, 837) of the
# Belt of Might, Helm of Might and Helm of Contemplation. (The Robe +3 is ravgear's: "Dusk Robe".)
RAV_NAMED = {685: b"Agafari Sage", 688: b"Sandstrider", 680: b"Drakeclaw Glove", 1603: b"Ranger Boots",
             30010: b"Scarab/Protectn", 31200: b"Ring/Strength", 805: b"Cloud Helm", 31205: b"Steadfast Ring",
             31206: b"Ring of Insight", 31207: b"Wind Ring", 31208: b"El's Ring", 836: b"Belt of Might",
             844: b"Helm of Might", 837: b"Helm/Contempltn"}
# The game's own name entry for an object that has another armour's: the scale legs (823, type 66) said "Ring Armor"
# (70, the ring legs' of 822), where the scale chest and arms say "Scale Armor"
# The last Cloud Tops switch (3317) has name 0. Its twin 3318 uses Switch (163). The stone medallion that opens Kalak's
# statue (3014) is named Key (16), and Medallion, the next name, is on nothing: players took it for missing (2026-12-27).
# The leggings of Promere's Armor (803) said "Chain Armor" (72), the chest and arms "Promere's Armor" (played 2026-12-28).
GAME_NAMED = {823: 71, 803: 67, 3014: 17, 3317: 163}
# Every key was "Key" (16), so a pack with four of them didn't say which was whose (playtest 2026-12-28, the Elder
# Brain's door). The game's list has fourteen names that no item of its own, the mod's or a map's carries: each key
# takes one's place, by what the talk or the box that gives it says of it. The game makes room for the list by its own
# size, so it may grow. A list without those names is left alone, and so are the keys (KEYS_SKIP). Each
# number: the game's name, the key's, and the objects that carry it.
KEY_NAMES = {77: (b"Dresser", b"Mine Key", (2959,)), 79: (b"Pillow", b"Cage Key", (2254,)),
             90: (b"Present", b"Back Door Key", (2953,)),  # (for the back door of the templars' offices)
             92: (b"Drums", b"East Door Key", (2955,)),  # (the one dropped there)
             96: (b"Drain", b"Sorval's Key", (3102,)),  # (Rhone's, for his room)
             117: (b"Wax", b"Golden Key", (3103,)),  # (the small one in Sorval's journal)
             128: (b"Pyre", b"Crypt Key", (2994,)), 134: (b"Feather", b"Ptar's Key", (3251,)),
             145: (b"Mining machine", b"Triangular Key", (3134, 3135, 3136)),
             156: (b"Bowl", b"Inquisitor's Key", (3138,)), 160: (b"Tent", b"Chef's Key", (3140,)),
             200: (b"Lock", b"Primarch's Key", (3142,)), 234: (b"Sunray gem", b"Half a Key", (5500, 5501)),
             236: (b"Smother net", b"Whole Key", (5512,))}  # (the two halves put together)
KEYS_SKIP = "key_names"  # (resources_fixed's name for them, and the objects' mend's)
KEYS = {obj: (entry, name.decode("ascii")) for entry, (_, name, objects) in KEY_NAMES.items() for obj in objects}


def rav_name(text: bytes) -> int:
    """The sequel's name number for RAV_NAMES' TEXT."""
    return RAV_NAMES_FIRST + RAV_NAMES.index(text)


def mod_name(sl_entry: int) -> int:
    """The sequel's name number for the mod's Shattered Lands name entry SL_ENTRY (names.OWN on)."""
    from . import names
    from . import tome, worldgear
    # 315–399 are saved transfer names. Old full tables returned 416 for unnamed
    # keepsakes, so that slot must still display an empty name.
    if sl_entry == worldgear.LANTERN_NAME:
        return 415
    if sl_entry == worldgear.LIGHT_COIN_NAME:
        return LONG_NAME
    if sl_entry in (worldgear.LIGHT_LANTERN_NAME, worldgear.DARK_LANTERN_NAME):
        return NO_NAME + 1 + sl_entry - worldgear.LIGHT_LANTERN_NAME
    if sl_entry == tome.MANUAL_NAME:
        return NO_NAME + 3
    return NAMES_GAME + sl_entry - names.OWN


# The Spellarcher's Fine Bow in the sequel (game.FINE_BOW_NAME, Shattered Lands' 173h: names.NAMES has it, so
# DSCLOG2's ITEM_NAMES does): DSCLOG2's RAV_FINE_NAME, FINE_HIT's +1 to hit; the party transfer keeps it
SL_FINE_BOW_NAME = game.FINE_BOW_NAME
FINE_BOW_NAME = NAMES_GAME + SL_FINE_BOW_NAME - 0x142  # (mod_name: names.OWN 142h)


def item_names(kept: Sequence[bytes] = ()) -> bytes:
    """DSCLOG2's ITEM_NAMES as the Loader writes them: the mod's names at mod_name's places, then the
    party transfer's keepsakes' KEPT from KEEPSAKE_NAMES_FIRST (as many as there is room for before
    RAV_NAMES_FIRST), and RAV_NAMES last."""
    from . import names
    out = bytearray(NAME_STORAGE_ROWS * NAME_KEPT)
    for entry, name in names.NAMES.items():
        at = (mod_name(entry) - NAMES_GAME) * NAME_KEPT
        width = 2 * NAME_KEPT if mod_name(entry) == LONG_NAME else NAME_KEPT
        if len(name) >= width:
            raise ValueError(f"item name exceeds its storage: {name!r}")
        out[at:at + width] = name.ljust(width, b"\0")
    from . import ravitems
    kept = kept[:RAV_NAMES_FIRST - KEEPSAKE_NAMES_FIRST]
    for i, name in enumerate(kept):
        at = (KEEPSAKE_NAMES_FIRST - NAMES_GAME + i) * NAME_KEPT
        width = 2 * NAME_KEPT if ravitems.is_long(kept, i) else NAME_KEPT
        if name != ravitems.SECOND_ROW:
            out[at:at + width] = name[:width - 1].ljust(width, b"\0")
    for i, name in enumerate(RAV_NAMES):  # (the sequel's items' own names: the last places)
        at = (RAV_NAMES_FIRST - NAMES_GAME + i) * NAME_KEPT
        out[at:at + NAME_KEPT] = name[:NAME_KEPT - 1].ljust(NAME_KEPT, b"\0")
    return bytes(out)


DV_DICE_SITE, DV_HIT_SITE, DV_KILL_SITE = 223, 224, 101  # (the intellect devourers as the rulebook has them: DSCLOG2's DV_HIT)
MS_SETUP_SITE, MS_SPEND_SITE = 228, 229  # (a recast spends a multi-shot cast: DSCLOG2's MS_SETUP)
RS_WEAPON_SITE = 104  # (a weapon's THAC0 on its lines on the inventory, the Loader's: DSCLOG2's RS_WEAPON)


def _site(number: int, length: int) -> bytes:
    """DSCLOG2's SITE at a patch site: INT VEC_SITE, the site's number, NOPs to LENGTH (3 or more)."""
    return bytes((0xCD, VEC_SITE, number)) + b"\x90" * (length - 3)


# The sheet made 48h bytes (SHEET_SIZE; the game's 42h, GAME_SHEET_SIZE), as Shattered Lands' 47h has
# room for the weapon specs: +42h..+44h hold SL's +14h..+16h as game.packed_specs packs them (the specs
# less 17, the starting age's roll, the flag bits: game.SPEC_SLOTS in ravlog's layout), +45h..+47h four more
# weapon specs, 5 bits each (SPEC_MORE: a gladiator's 5th to 8th, past SL's levels; game.spec_more).
# Every "imul r,r,42h" of the program is followed within four instructions by a load of the sheets'
# pointer [19C5h]/[19C7h] (386 of them, all "imul ax,ax,42h" or "imul dx,dx,42h", root and overlays, no
# other form; the overlays are read from the file, so file patches reach them): each one's 42h made 48h
# (sheet_stride_*; tests/test_ravsheet.py scans the patched program for one left). The rest that knows
# the size is at the end of PATCHES (sheet_*).
SHEET_STRIDES_AX = (
    0x1D084, 0x1D096, 0x1D0B0, 0x1D0C4, 0x1D0DC, 0x1D100, 0x1D138, 0x1D151, 0x1D177, 0x1D18A,
    0x1D1C9, 0x1D1DC, 0x1D1F4, 0x1D209, 0x1D225, 0x1DFB6, 0x1DFF8, 0x1E028, 0x1EDB9, 0x1EDD0,
    0x1EDE7, 0x1EDFE, 0x1EE15, 0x1EE2C, 0x21CF0, 0x2297E, 0x24B0A, 0x2532F, 0x2534B, 0x25A75,
    0x265D8, 0x590B5, 0x59109, 0x59145, 0x59CEC, 0x5A02C, 0x5A3C3, 0x5C566, 0x5C7E4,
    0x5C7F7, 0x5C80A, 0x5C824, 0x5C83E, 0x5C858, 0x5C955, 0x5CB86, 0x5CEDB, 0x5D187, 0x5D58D,
    0x5D6AA, 0x5DA28, 0x5DE5E, 0x5F441, 0x5F963, 0x5F987, 0x615B0, 0x61734, 0x61FC1, 0x61FD7,
    0x62250, 0x6228B, 0x622D6, 0x626FA, 0x62732, 0x6275E, 0x627BD, 0x62802, 0x6283E, 0x62883,
    0x6291A, 0x62C2D, 0x62C59, 0x62C95, 0x62CF2, 0x62D5D, 0x62E2D, 0x62E7B, 0x62EC2, 0x62F67,
    0x62FAE, 0x63AF7, 0x63B30, 0x63F08, 0x63F43, 0x63F6B, 0x64003, 0x6529B, 0x652CA, 0x6532A,
    0x656BD, 0x65728, 0x65842, 0x65C29, 0x66029, 0x66E20, 0x66F3C, 0x6819C, 0x68219, 0x68278,
    0x6CA4C, 0x6D221, 0x6D23E, 0x6D2A9, 0x6D2DA, 0x6D306, 0x6D36F, 0x6D3B4, 0x6E19A, 0x6E450,
    0x6E486, 0x6E4AE, 0x6E6B9, 0x6E716, 0x6E76A, 0x6E7EB, 0x6E7FD, 0x6E80D, 0x6E82D, 0x6E83D,
    0x6E84D, 0x6E85F, 0x6E86F, 0x6E87F, 0x6E88F, 0x6E89F, 0x6E8AF, 0x6E929, 0x6EA2B, 0x6EA41,
    0x6EA77, 0x6EAAC, 0x6EE22, 0x6EEA3, 0x6EF7B, 0x6EF8B, 0x6F2AC, 0x70384, 0x703A1, 0x73760,
    0x73ADE, 0x7453F, 0x74556, 0x7456B, 0x74AC2, 0x74B1B, 0x74BC6, 0x75176, 0x752A9, 0x752DE,
    0x75321, 0x75BD8, 0x75CC2, 0x75D6B, 0x7763E, 0x77A6F, 0x7876D, 0x787E2, 0x78855, 0x78961,
    0x789AA, 0x78B71, 0x78C56, 0x78D20, 0x79170, 0x79263, 0x7927C, 0x793C0, 0x79482, 0x7949B,
    0x7976D, 0x7A061, 0x7A133, 0x7A1AE, 0x7AA70, 0x7AB40, 0x7ABCB, 0x7AEE0, 0x7B195, 0x7BA38,
    0x7CA7C, 0x81BFB, 0x81F2D, 0x8243F, 0x82622, 0x8283F, 0x83437, 0x8363C, 0x8376C, 0x83799,
    0x837C6, 0x84248, 0x84274, 0x84584, 0x84805, 0x84A9C, 0x84ADE, 0x84D0F, 0x84DC2, 0x84E6C,
    0x84EE9, 0x852C7, 0x852F9, 0x85391, 0x853A8, 0x85835, 0x85868, 0x85B18, 0x85CE4, 0x85D26,
    0x85D53, 0x85D80, 0x8614D, 0x86199, 0x8638A, 0x86572, 0x866B5, 0x869E4, 0x869FD, 0x86A16,
    0x86A2F, 0x86E1C, 0x875F7, 0x87797, 0x877C3, 0x8780A, 0x8A4A8, 0x8A566, 0x8A5E8, 0x8A699,
    0x8CF54, 0x8CF98, 0x8CFDD, 0x8D019, 0x8D512, 0x8D529, 0x8D540, 0x8DF5E, 0x8DFFA, 0x8EA50,
    0x8FEAE, 0x8FEE7, 0x8FF35, 0x8FF9C, 0x8FFD5, 0x9001E, 0x9114D, 0x9121A, 0x92836, 0x9286A,
    0x9289B, 0x928C7, 0x928F6, 0x92928, 0x92957, 0x93391, 0x93BFD, 0x94478, 0x944D8, 0x94599,
    0x945F2, 0x9461C, 0x94651, 0x94749, 0x9478B, 0x947BB, 0x9494F, 0x94973, 0x94997, 0x949C4,
    0x949D6, 0x949F6, 0x94B1C, 0x94B33, 0x94BAE, 0x94BC3, 0x94BDA, 0x94C20, 0x94C32, 0x94C44,
    0x94C63, 0x94F71, 0x950B5, 0x951A0, 0x951CE, 0x95225, 0x9523E, 0x95300, 0x95312, 0x95329,
    0x95339, 0x953CC, 0x954EF, 0x95590, 0x955A2, 0x955ED, 0x95605, 0x95639, 0x956CF, 0x95701,
    0x95720, 0x95731, 0x95753, 0x9576B, 0x957F7, 0x9585F, 0x95876, 0x9588F, 0x958AC, 0x958FA,
    0x95946, 0x9599A, 0x959BC, 0x959DA, 0x959FC, 0x95B19, 0x95BDB, 0x95C33, 0x95C50, 0x95C9B,
    0x95CDD, 0x95CFF, 0x95D1C, 0x95D78, 0x95E18, 0x95ED6, 0x95F58, 0x96009, 0x9602C, 0x9610D,
    0x96996, 0x96AEE, 0x97C7D, 0x97C93, 0x97E77, 0x9820D, 0x982D1, 0x98359, 0x98463, 0x98524,
    0x98554, 0x98584, 0x985B4, 0x985F5, 0x9867F, 0x986F5, 0x98772, 0x99C64, 0x9A55A, 0x9A56C,
)
SHEET_STRIDES_DX = (
    0x265C7, 0x5AEA1, 0x61CD4, 0x61D07, 0x621CE, 0x62789, 0x628E0, 0x6294A, 0x62975,
    0x629A4, 0x629E5, 0x62C84, 0x6D258, 0x6E7CD, 0x6E8D6, 0x703D1, 0x74516, 0x82814, 0x8C6F0,
    0x94961, 0x94985, 0x949A9, 0x949E7, 0x94A09, 0x94A1F, 0x951BA, 0x954B4, 0x957E8, 0x958E9,
    0x95937, 0x95980, 0x95C22, 0x95C8A, 0x95D4A, 0x95D67,
)
SHEET_STRIDES = tuple(sorted(SHEET_STRIDES_AX + SHEET_STRIDES_DX))
GAME_SHEET_SIZE = 0x42
SPEC_MORE = 0x45  # (four more weapon specs: game.spec_more, DSCLOG2's SPEC_MORE)


# The program's constant-offset uses of a sheet (sheet 4's fields, the summoned ally's: PATCHES' sheet4_*):
# (file offset, the ES-prefixed opcode, the field, an immediate's bytes) for "opcode es:[bx+4 x 42h + field]".
SUMMON_SHEET = 4
SHEET4_FIELDS = (
    (0x866CF, 0x89, 0x0A, b""), (0x866D4, 0x89, 0x08, b""),  # (mov es:[bx+112h],ax; [bx+110h])
    (0x866FD, 0x88, 0x1E, b""),                               # (mov es:[bx+126h],al)
    (0x868E5, 0xC6, 0x36, b"\x04"), (0x868EB, 0xC6, 0x12, b"\x0e"),  # (mov byte es:[bx+13Eh],4; [bx+11Ah],0Eh)
)


# (the summoning routine's dead rolls: name, the stub's "mov si" in DSUN.EXE, the game's creature, the new one)
# Mordenkainen's Sword's summons (object 22Fh, "Mordenk's Sword": also the template for Bigby's Fist and Laeral's Invisible
# Blade's, DSCLOG2's HS_SUMMON) never struck: its sheet has its natural attack's dice, 5d4 (+28h, +2Bh) but no attacks
# a round (+24h, in halves) and none of that attack (+25h), and it holds no weapon. Given one a round (2 halves, and 2 of
# the attack), as the Magma Golem's (sword_fixed; played 2026-12-17: playtest/logs/2026-12-17-ravager-summons.md).
SWORD_SKIP = "sword_attacks"
SWORD_OBJECT = 0x22F
SWORD_ATTACKS = ((0x24, 0, 2), (0x25, 0, 2))  # (field, the game's, now: halves, as the Magma Golem's 2 and 2)


def sword_fixed(chunks: gff.Chunks) -> gff.Chunks:
    """CHUNKS' RDFF of SWORD_OBJECT with its sheet's attacks SWORD_ATTACKS; none if the sheet isn't the game's."""
    from . import dataitems
    rdff = chunks.get(("RDFF", SWORD_OBJECT))
    if rdff is None:
        return {}
    try:
        recs, end = dataitems.records(rdff)
    except (ValueError, struct.error):
        return {}
    sheets = [r for r in recs if r.kind == SHEET_KIND and len(r.data) >= 0x2C]
    if len(sheets) != 1 or any(sheets[0].data[at] != was for at, was, _ in SWORD_ATTACKS) or \
            sheets[0].data[0x28] != 5 or sheets[0].data[0x2B] != 4:
        return {}
    data = bytearray(sheets[0].data)
    for at, _, now in SWORD_ATTACKS:
        data[at] = now
    return {("RDFF", SWORD_OBJECT): dataitems.chunk([r._replace(data=bytes(data)) if r is sheets[0] else r
                                                    for r in recs], end)}


FIST_OBJECT = 4000  # SM_FIST_OBJECT in dsclog2.asm. Also the picture and animation number.


def fist_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """Give the Fist the corrected Sword's creature and sheet before resized_chunks widens it."""
    from . import dataitems, ravfist
    if any(n == FIST_OBJECT for _, n in chunks):
        return {}
    obj = chunks.get(("OJFF", SWORD_OBJECT))
    rdff = chunks.get(("RDFF", SWORD_OBJECT))
    if not obj or len(obj) != 16 or not rdff:
        return {}
    picture, = struct.unpack_from("<H", obj, 12)
    script = chunks.get(("SCMD", picture))
    if picture != 3238 or not script or len(script) != 432:
        return {}
    records, end = dataitems.records(rdff)
    creatures = [r for r in records if r.kind == 2 and len(r.data) == CREATURE_SIZE]
    if len(creatures) != 1 or creatures[0].data[-16:] != b"Mordenk's Sword\0":
        return {}
    art = ravfist.figure(script)
    if not art:
        return {}
    bmp, commands = art
    creature = creatures[0]
    data = bytearray(creature.data)
    struct.pack_into("<h", data, 6, -FIST_OBJECT)
    data[-16:] = b"Bigby's Fist".ljust(16, b"\0")
    records[records.index(creature)] = creature._replace(data=bytes(data))
    ojff = bytearray(obj)
    struct.pack_into("<hh", ojff, 2, *ravfist.ANCHOR)
    struct.pack_into("<H", ojff, 12, FIST_OBJECT)
    return {("OJFF", FIST_OBJECT): bytes(ojff), ("RDFF", FIST_OBJECT): dataitems.chunk(records, end),
            ("BMP ", FIST_OBJECT): bmp, ("SCMD", FIST_OBJECT): commands}


SUMMON_ROLLS = (("summon_four_6", 0x867ED, 0x228, 0x190), ("summon_five_1_3", 0x86782, 0x1A5, 0x21C),
                ("summon_five_8", 0x86794, 0x1C4, 0x19E), ("summon_five_9", 0x8679A, 0x1C5, 0x209))


def _sheet4(at: int, opcode: int, field: int, imm: bytes) -> Patch:
    def code(size: int) -> bytes:
        return bytes((0x26, opcode, 0x87)) + struct.pack("<H", SUMMON_SHEET * size + field) + imm
    return Patch("sheet4_%x" % at, at, code(GAME_SHEET_SIZE), code(0x48))


# GEAR_HANDS: a new character's starting gear (the creation screen's DONE, 6F197h; its giver 6EF49h) comes from
# a table of 3-byte entries (a word, the object in OBJEX.GFF's RDFF; a byte, the worn slot), file 43680h
# (selector 358h in the overlay), each class a range of it by the sheet's class flags (+12h, tested in this
# order): fighter 16h-1Ah, druid 7-8, gladiator 12h-15h, ranger 0Dh-11h, cleric 2-6, thief 1Fh-22h,
# psionicist 1Bh-1Eh, preserver 9-0Ch, a thri-kreen 0-1. The game put most classes' weapon in the left hand
# (slot 10), which swings once a round whatever the weapon specialization (the right hand, 3, is the one the
# attacks a round are counted for): a fighter's +1 long sword (633) behind its +1 shield (842) in the right,
# a cleric's club (609) behind its shield, and a druid's or psionicist's club and a preserver's +1
# quarterstaff (632) with the right hand empty. Each weapon goes to the right hand, the shield to the left
# (playtest/logs/2026-11-26-ravager-starting-gear.md); a gladiator's (two +1 long swords, 3 and 10), a
# ranger's and a thief's (a long sword in 3) and a thri-kreen's (its gythka in 3) as they were.
GEAR_TABLE_AT = 0x43680
GEAR_TABLE = bytes.fromhex(
    "dd0202" "760203"                                   # 0-1 a thri-kreen: chatkcha +1 (missile), gythka +1
    "4a0303" "61020a" "2a0309" "2f0300" "340306"        # 2-6 cleric: shield +1, club, chest, arms, legs
    "61020a" "de0202"                                   # 7-8 druid: club, sling +1
    "de0202" "78020a" "4d0609" "5c060c"                 # 9-0Ch preserver: sling +1, quarterstaff +1, chest, cloak
    "bc0202" "da0201" "2a0309" "2f0300" "5b0203"        # 0Dh-11h ranger: bow, arrows, chest, arms, long sword (603)
    "790203" "79020a" "2b0309" "350306"                 # 12h-15h gladiator: two long swords +1, chest, legs
    "4a0303" "79020a" "2c0309" "310300" "360306"        # 16h-1Ah fighter: shield +1, long sword +1, chest, arms, legs
    "61020a" "bc0202" "da0201" "2a0309"                 # 1Bh-1Eh psionicist: club, bow, arrows, chest
    "c10202" "790203" "2a0309" "64020e")                # 1Fh-22h thief: sling, long sword +1, chest, dagger (pack)
GEAR_RIGHT, GEAR_LEFT = 3, 10
# (entry, its new slot): the weapons to the right hand, the shields to the left
GEAR_HANDS = ((2, GEAR_LEFT), (3, GEAR_RIGHT), (7, GEAR_RIGHT), (0x0A, GEAR_RIGHT),
              (0x16, GEAR_LEFT), (0x17, GEAR_RIGHT), (0x1B, GEAR_RIGHT))


def gear_table_fixed() -> bytes:
    """GEAR_TABLE with GEAR_HANDS' slots."""
    table = bytearray(GEAR_TABLE)
    for entry, slot in GEAR_HANDS:
        table[entry * 3 + 2] = slot
    return bytes(table)


def title_leader(at: int, window: int, leader: int) -> Patch:
    """gamepatch.title_leader in the sequel: the leader's number is put back as the program or RESTART opens the title
    menu ([BP+6] is 1), never as it opens again after the party is made or a save's window is left (0).

    This routine keeps its argument on the stack alone, so the words that store its window's far pointer (DX:AX) are
    written again too, shorter. "add sp,0Ah" before them goes: the routine's "leave" takes those words off."""
    word = struct.pack("<H", window)
    return Patch("title_leader", at,
                 bytes.fromhex("83c40a" "bb") + word + bytes.fromhex("8ec3" "2689160200" "26a30000" "b8") + word
                 + bytes.fromhex("8ec0" "6626833e000000"),
                 bytes.fromhex("8b5e06" "68") + word  # mov bx,[bp+6] / push WINDOW
                 + bytes.fromhex("07" "2689160200" "26a30000"  # pop es / mov es:[2],dx / mov es:[0],ax
                                 "4b" "68") + struct.pack("<H", leader)  # dec bx / push LEADER
                 # pop es / and es:[369h],bx / nop / or ax,dx (and the "jne" after it, as it was)
                 + bytes.fromhex("07" "26211e6903" "90" "0bc2"))


def _stride(at: int) -> Patch:
    modrm = 0xC0 if at in SHEET_STRIDES_AX else 0xD2
    return Patch("sheet_stride_%x" % at, at, bytes((0x6B, modrm, GAME_SHEET_SIZE)), bytes((0x6B, modrm, 0x48)))


PICKER_WOTR = bytes.fromhex(  # (the sequel's weapon picker, 5D73Bh: gamepatch.PICKER_SL's twin)
    "558bec83ec0256578b7e0ec746feffffc7050000837e06ff7503e9880033f6eb758bc66bc00ac45e0803d826837f0201"
    "75635666ff76080ee87aff83c4063d110075528bc66bc00ac45e0803d8268b47046bc017c41ec11903d8268b470a6bc0"
    "0fc41ecd1903d8268a4706b4008bd083fa017e06837e0c017f0b83fa017516837e0c017f10ff053b76067e09837efeff"
    "75038976fe46c45e08268a4701983bc67e03e97cff8b46fe5f5ec9cb")
SFX_VOLUME_AT = 0x4F6B4  # (DS:26B4h in the file: the game's music volume byte, then its sound effect volume)

# The game menu's LOAD/SAVE GAME window with Shattered Lands' RESTART under SAVE (the sequel's own has its third
# button an empty slot, no "RESTART" in the program), and in a fight its title LOAD/RESTART GAME, SAVE left out.
# Its builder (560:25h: the title and three far text pointers, a null one left out) is called at 68072h and its
# answer read at 6807Ah; SL's RESTART (6185Eh) shuts the window and sets the start-over flag that a party's death
# sets too, the sequel's byte DS:13FBh (its main loop's check at 1CCE0h).
# - The texts: RESTART at DS:0F1Fh and LOAD/RESTART GAME at DS:0F27h, in the window's own load error "FATAL: Error
#   loading WIND_GAMEMENU" (DS:0F16h, now "GAMEMENU"). Its one reader is 683A0h: the game's fatal error (5A0:34h)
#   when the menu's window can't be made from RESOURCE.GFF, a player then seeing "GAMEMENU" as the game quits.
# - The third pointer: "push dword 0" and the SAVE's "push ds" (68049h) become "push ds / push 0F1Fh". The rest of
#   the pushes (68058h, after the in-a-fight test: the mov ax,2E0h before it left where it is, an overlay fixes up
#   its segment word) take the title in DX, and in a fight jump out to the exit menu's spare bytes to set SAVE's
#   pointer null and the title LOAD/RESTART GAME.
# - Its answer: the 1 / 2 tests made "dec ax" (6807Ah), freeing a jump for 3 to the exit menu (EXIT: SAVE GAME?,
#   67FCEh), rewritten smaller: its tests "dec ax", EXIT: SAVE setting its flag before the game menu's own SAVE
#   path (68093h: the window shut, the save window), QUIT sharing RESTART's way out (682EDh: the window shut, -1).
RESTART_TEXT, RESTART_TITLE = 0xF1F, 0xF27
RESTART_PATCHES: Tuple[Patch, ...] = (
    Patch("restart_text", DS_FILE + 0xF16, b"FATAL: Error loading WIND_GAMEMENU\0",
          b"GAMEMENU\0RESTART\0LOAD/RESTART GAME\0"),
    Patch("restart_button", 0x68049, bytes.fromhex("666a001e"), bytes.fromhex("1e68") + struct.pack("<H", RESTART_TEXT)),
    Patch("restart_button_save", 0x68058, bytes.fromhex("740433c0eb03b8000f501e68110f6a011e68720e"),
          bytes.fromhex("b8000f"       # mov ax,SAVE
                        "ba720e"       # mov dx,LOAD/SAVE GAME
                        "7402" "eb8b"  # not in a fight: on; in a fight: to 67FEDh (SAVE none, the title)
                        "1e50"         # (68062h) push ds / push ax: SAVE or none
                        "1e68110f"     # LOAD
                        "6a01"
                        "1e52")),      # push ds / push dx: the title
    Patch("restart_answer", 0x6807A, bytes.fromhex("3d010074073d0200740feb1a"), bytes.fromhex("487409487413487581e95fff")),  # (81h: to question_left)
    Patch("restart_exit_menu", 0x67FCE,
          bytes.fromhex("3d010074073d0200740feb1a900ee8e304c6067c6201e9b100900ee8d604c606621400e9fe02"),
          bytes.fromhex("48740548740aeb1e"  # dec ax / jz EXIT: SAVE / dec ax / jz QUIT / jmp the rest (67FF4h)
                        "c6067c6201e9b500"  # EXIT: SAVE: exit after the save, then the game menu's SAVE (68093h)
                        "c606621400eb05"    # QUIT: its byte DS:1462h cleared, to the way out
                        "c606fb1301"        # RESTART (67FE5h, from 68083h): the start-over flag
                        "e90003"            # the way out: 682EDh
                        "33c0" "ba270f"     # (67FEDh, from 68060h) in a fight: SAVE none, the title LOAD/RESTART GAME
                        "eb6e")),           # back to the pushes (68062h)
)

RIFT_CASE_AT = 0x65828  # (Rift's case in the spell switch: rift_* below)


def _condition_run() -> Tuple[bytes, bytes]:
    """The weights' run (7A5BFh-7A6A9h; its first "inc dx" is at 7A5BEh): the sequel's jumps, all but the first back
    to that one, and what "condition_weights" makes of them: an "inc dx" where each stood, and NOPs."""
    first, at, end = 0x7A5BE, 0x7A5C2, 0x7A6AA
    jumps, run = bytearray(b"\xE9" + struct.pack("<h", end - at)), bytearray(b"\x90" * 3)
    while at < end:
        back = first - (at + 2)
        jump = b"\xEB" + struct.pack("<b", back) if back >= -128 else b"\xE9" + struct.pack("<h", back - 1)
        jumps += jump
        run += b"\x42" + b"\x90" * (len(jump) - 1)
        at += len(jump)
    return bytes(jumps), bytes(run)


CONDITION_JUMPS, CONDITION_RUN = _condition_run()

HELD_NOTES = (0x1ECEF, 0x1ED16)  # (in the room that dead_lead leaves)


def dead_lead() -> Patch:
    """SL's dead_lead: the keys 1 to 4 on the map (their handlers at 1EC9Ch, 27h bytes each) give the lead to nobody
    who can't walk (status, +14h, over 1). They ask first that whoever has it stands still (1F3FCh)."""
    at, out, still, walk = 0x1EC9C, 0x1F08C, 0x1F3FC, 0x1ED37
    was = bytes.fromhex(
        "c41ec91926837f06007503e9e203ff366d42900ee84907590ac07403e9d103c7066d420000eb74"
        "c41ec91926837f37007503e9bb03ff366d42900ee82207590ac07403e9aa03c7066d420100eb4d"
        "c41ec91926837f68007503e99403ff366d42900ee8fb06590ac07403e98303c7066d420200eb26"
        "c41ec9192683bf9900007503e96c03ff366d42900ee8d306590ac07403e95b03c7066d420300"
        "b8103c8ec026833e1900007403e945036a01ff366d42"
    )
    keys = [at + 0x27 * i for i in range(4)]
    tests, more = at + 3, keys[1] + 5
    leave = more + 16
    def short(op: int, here: int, to: int) -> bytes:
        return bytes((op, to - here - 2 & 0xFF))
    first = (bytes.fromhex("b80000" "50" "ff366d42" "0e") + b"\xe8" + struct.pack("<h", still - (at + 12))
             + bytes.fromhex("59" "0ac0" "58" "7402")    # pop cx / or al,al / pop ax / jz on
             + short(0xEB, at + 18, leave)
             + bytes.fromhex("6bd831" "8e06cb19" "031ec919")  # imul bx,ax,31h / les bx,[19C9h] + bx
             + short(0xEB, at + 31, more)).ljust(0x27, b"\x90")
    second = (bytes.fromhex("b80100") + short(0xEB, keys[1] + 3, tests)
              + bytes.fromhex("26807f1401") + short(0x77, more + 5, leave)  # cmp byte es:[bx+14h],1 / ja
              + bytes.fromhex("26837f0600") + short(0x74, more + 12, leave) + short(0xEB, more + 14, walk)
              + b"\xe9" + struct.pack("<h", out - leave - 3)).ljust(0x27, b"\x90")
    now = first + second
    for number in (2, 3):
        now += bytes((0xB8, number, 0)) + short(0xEB, keys[number] + 3, tests)
        assert at + len(now) == HELD_NOTES[number - 2]
        now += gamepatch.held_notes(0x1A34, 0x4596)[number - 2]  # (SL's, for held_pointer and pointer_kept)
        now = now.ljust((keys + [walk])[number + 1] - at, b"\x90")
    # mov bx,3C10h / mov es,bx / a fight on? / push 1 / mov [426Dh],ax / push ax
    now += bytes.fromhex("bb103c" "8ec3" "26833e190000" "7403" "e94503" "6a01" "a36d42" "50")
    assert len(was) == len(now)
    return Patch("dead_lead", at, was, now)


def fallen_no_click() -> Patch:
    """SL's fallen_no_click, in the search at 29DBDh. The room: the thing's object number, 16F7h or 1AEh (found by their box
    alone, 29ED1h), is worked out once instead of twice."""
    was = bytes.fromhex("c45ef8268b471b9933c22bc23df71674e5268b471b9933c22bc23dae0174d7c45ef8")
    now = bytes.fromhex("c45efc26f6470510" "0f85a602"  # les bx,[bp-4] / test byte es:[bx+5],10h / jnz A18Dh (the next thing)
                        "c45ef8268b471b9933c22bc2" "3df71674d9" "3dae0174d4")
    return Patch("fallen_no_click", 0x29EDB, was, now)


# Armour keeps a multiclass preserver from its preserver spells alone (gamepatch.ARMOUR_CASTS, as Shattered
# Lands'). The game's "can this creature do it" (84E94h) is asked for casting (kind 4) at five places, with 0 for
# a third argument it doesn't look at; DSCLOG2's CAST_ARMOUR answers 2 (casts), 1 (armour: priest spells alone)
# or 0, and each place adds the spell's list to it.
_QUICK_ICON = (bytes.fromhex("83c4060ac07405b80100eb02"),
               # "or al,al / je / mov ax,1 / jmp" to "cmp si,73h" (NS_CMP: a wizard spell below) "/ sbb al,-1 /
               # shr al,1 / jmp": 1 if 2, or a priest spell's 1
               bytes.fromhex("83c406") + ravspells.site_bytes(ravspells.NS_CMP, 3) + bytes.fromhex("1cffd0e8eb02"))
_USE = (bytes.fromhex("6a008ec053"), bytes.fromhex("ffb7e84353"))  # "push 0 / mov es,ax" to "push word [bx+43E8h]"
#   (the list on show, 1 MAGE, 2 CLERIC, the third argument), and after the call "add sp,6 / mov ah,0 / or ax,ax /
#   jne" to "pop cx" three times (CL that list), "add al,cl / cmp al,3 / jae"
_USE_ASKED = bytes.fromhex("83c406b4000bc075"), bytes.fromhex("59595900c83c0373")
ARMOUR_CASTS: Tuple[Patch, ...] = (
    # the quick spells' icons, on the map and in a fight
    Patch("cast_quick_icon", 0x59EA8, *_QUICK_ICON), Patch("cast_quick_icon_2", 0x5A575, *_QUICK_ICON),
    # a quick spell clicked: the same to "add al,[bp-2] / shr al,1 / jne", [BP-2] 0 a wizard spell and 1 a priest
    # spell; the bytes more from the message's "add sp,4" ("pop cx / pop cx")
    Patch("cast_quick", 0x5A179, bytes.fromhex("83c406b4000bc0750e1e6811050ee881f883c404e95002"),
          bytes.fromhex("83c4060246fed0e8750d1e6811050ee880f85959e95002")),
    # the USE screen's CAST, and its spell's picture lit
    Patch("cast_use", 0x973A4, *_USE), Patch("cast_use_asked", 0x973B0, *_USE_ASKED),
    Patch("cast_use_lit", 0x97A4F, *_USE), Patch("cast_use_lit_asked", 0x97A5B, *_USE_ASKED),
)
# What the patch spikes_slow calls: AX, a thing's movement, a third less under Lowered Movement, then the times 10 that
# the call took the place of (dos/rav_number_mixups.asm, PART 11)
SPIKE_GROWTH = 161  # (its spell)
SPIKES_SLOW = bytes.fromhex(
    "506a53572eff1e0a1c5a5a89c25842741309c0740fd1e031d2bb0300f7f383f80183d0006bc00a5a5952c3")

PATCHES: Tuple[Patch, ...] = (
    # rand(): INT VEC_RAND at its start, DSCLOG2's INT_RAND being it (the same function as SL's at
    # 5C22h, its seed at DS:384Ah): the dice log's every roll.
    Patch("rand", 0x5A22, bytes.fromhex("8b0e4c388b"), gamepatch._interrupt(VEC_RAND, 5)),
    # the saving throw's end: "mov al,[bp-2] / cmp al,[bp-1]" (SL's 79BB7h, its six bytes the same),
    # INT VEC_SAVE: DSCLOG2's PROBE_SAVE records the total and the number needed, then compares
    Patch("save", 0x66EA6, bytes.fromhex("8a46fe3a46ff"), gamepatch._interrupt(gamepatch.VEC_SAVE, 6)),
    # Native inventory working squares and worn positions.
    Patch("light_empty_frame", 0x7626C, bytes.fromhex("83fe11"), _site(166, 3)),
    Patch("light_hover_name", 0x75786, bytes.fromhex("1e68d31a90"), _site(165, 3) + b"\x06\x50"),
    *gamepatch.light_hover_jumps(0x75786),
    Patch("light_bind", 0x7BBC8, bytes.fromhex("81fee92b"), _site(154, 4)),
    Patch("light_hover_next", 0x763BC, bytes.fromhex("83fe1e"), _site(153, 3)),
    Patch("light_hover_clear_next", 0x76450, bytes.fromhex("83fe1e"), _site(153, 3)),
    Patch("light_drag_own", 0x76AE9, bytes.fromhex("83ff1e"), _site(152, 3)),
    Patch("light_accept", 0x77794, bytes.fromhex("83ff12"), _site(155, 3)),
    Patch("light_class", 0x777A1, bytes.fromhex("268a85fcff"), _site(156, 5)),
    Patch("light_owner_list", 0x77266, bytes.fromhex("83fe12"), _site(157, 3)),
    Patch("light_owner_check", 0x772BE, bytes.fromhex("83fe24"), _site(158, 3)),
    Patch("light_wear_effect", 0x7720F, bytes.fromhex("83fe12"), _site(159, 3)),
    Patch("light_remove_effect", 0x7734E, bytes.fromhex("83fe12"), _site(159, 3)),
    Patch("light_swap_effect", 0x773DF, bytes.fromhex("83ff12"), _site(164, 3)),
    Patch("light_map_size", 0x7BB65, bytes.fromhex("666a60"), bytes.fromhex("666a78")),
    Patch("light_clear", 0x76051, bytes.fromhex("f3abb90600"), _site(167, 5)),
    Patch("light_load", 0x760F6, bytes.fromhex("83ff1e"), _site(152, 3)),
    Patch("light_draw", 0x764B4, bytes.fromhex("83ff1e"), _site(152, 3)),
    Patch("light_draw_next", 0x75E13, bytes.fromhex("83fe1e"), _site(153, 3)),
    # INT VEC_AC: DSCLOG2's PROBE_AC records the AC the attack uses, at the AC function's end. The
    # sequel's function (5D520h) was rewritten: the AC after armour in [bp-4], its adjustments in a
    # local ([bp-6]) where SL's had SI, so "mov ax,[bp-4] / add ax,[bp-6]", 6 bytes (SL's 5).
    Patch("ac", 0x5D6E6, bytes.fromhex("8b46fc0346fa"), gamepatch._interrupt(gamepatch.VEC_AC, 6)),
    # The data path: argv[0] cut after its last \ or :, kept at DS:44F2h (SL's 4B81h), made ".\"
    # (the current folder: the game's, C:), the same code as SL's and the jump landing the same.
    Patch("path", 0x6740E, bytes.fromhex("8bf00bc0740346eb166a3a"),
          bytes.fromhex("c706f2442e5c"  # mov word [44F2h], ".\"
                        "bef444"  # mov si, 44F4h
                        "eb14")),  # jmp to mov byte [si],0
    # The game's bugs, the same code as SL's round each:
    _sl("party_best", 0x8C60E),     # a thief skill rolled for the whole party went to the first member
    _sl("free_attack_striker", 0x239E1),  # a free attack's actions asked by the combat record's index
    _sl("free_attack_mover", 0x239FC),
    gamepatch.walk_goes_on(0x2034A, 0x1440),  # a walk's step stopped half way while another pointer was up
    # A figure's held step drawn as its animation stops (the sequel's own bug): the strike loop (overlay
    # F25Dh:0986h, file 8F2D6h) ticks the animations once more when a figure's next step is a held one (its
    # step's byte 2, bit 2: the stand after a blow), so it is drawn, then takes the figure off the animated
    # list. The tick does nothing until the timer has ticked since the last one (DS:265Ah), and it comes at
    # once, so most times the figure stopped on the blow's last frame and stood in it until its next move.
    # Shattered Lands' step routine stops a figure itself as it draws a held step, so it hasn't the bug. The
    # tick's argument ("cmp word [1440h],1 / jne / mov ax,1 / jmp / xor ax,ax", 14 bytes) worked out the
    # same way after "inc byte [265Ah]", so the tick runs (the others due move on a little early, as at a
    # timer tick).
    Patch("held_step_drawn", 0x8F360, bytes.fromhex("833e4014017505b80100eb0233c0"),
          bytes.fromhex("fe065a26"     # inc byte [265Ah]: a tick due
                        "31c0"         # xor ax, ax
                        "833e401401"   # cmp word [1440h], 1
                        "7501"         # jne +1
                        "40")),        # inc ax
    # attacks of opportunity (SL's aoo_*, DSCLOG2's ATTACKS OF OPPORTUNITY): the walk loop's distance test
    # (1E797h: the blow when the mover walked out of reach), the blow's end (1E7EAh: the striker's turn put
    # back) and the byte no longer cleared after it (1E7F6h), a creature's turn's start filling its byte with
    # its blows (5BAE0h), and the turn end on Guard (5D933h: the END MOVE menu's GUARD and the computer's turn
    # with its attack kept) marking the byte's top bit (AOO_GUARD), so Guard strikes an enemy stepping beside
    Patch("aoo_test", 0x23997, bytes.fromhex("5657900ee8512283c4043d0100"), _site(211, 13)),
    Patch("aoo_post", 0x239EA, bytes.fromhex("0bc0750e"), _site(212, 4)),
    Patch("aoo_kept", 0x239F6, bytes.fromhex("26c6871a0b00"), b"\x90" * 6),
    Patch("aoo_round", 0x5BAE0, bytes.fromhex("26c6871a0b00"), _site(213, 6)),
    Patch("aoo_guard_mark", 0x5D933, bytes.fromhex("26c6841a0b01"), bytes.fromhex("26808c1a0b80")),
    Patch("aoo_shot", 0x20F3E, bytes.fromhex("26f787d8010200"), _site(119, 7)),
    # A creature ordered to go to another measured to the square (Y, Y): the sequel's positions are
    # 25h-byte rows (+67C5h X, +67C7h Y), its second read at 2410Ch, so its own byte
    # The main hand first (gamepatch's main_hand_first): the sequel's weapon picker (5D73Bh, SL's 5900Ah,
    # 172 bytes), its items 17h bytes at DS:19C1h with the hand at +13h, its types 0Fh at DS:19CDh with the
    # range at +6 (a byte read unsigned), 5D6F0h answering 11h for an item in hand
    Patch("main_hand_first", 0x5D73B, PICKER_WOTR,
          gamepatch.main_hand_first(0x5D73B, 0x17, 0x19C1, 0x13, 0x0F, 0x19CD, 6, 0x5D6F0, 0x11,
                                    len(PICKER_WOTR), unsigned_range=True)),
    # A halfling's +1 with a sling or a staff sling and nothing else (gamepatch's halfling_range and
    # halfling_sling): the to-hit modifiers at 85B28h, the attack set-up (5C5E1h) its one caller with a
    # weapons list, the weapon's index and item type at the same places in its frame; the sling (type 5Dh)
    # and the staff sling (62h). The sequel's own test (thrown, or shooting with no ammunition) would have
    # given it to a chatkcha, a javelin, darts, a net, the Spirit Hammer and the Rainbow too
    # A spell's area laid out over creatures' squares too (gamepatch's area_over_figures): its test "cmp al,1"
    # of the walk map's figure bit (20h, 1B293h's answer) made "cmp al,20h"
    Patch("area_over_figures", 0x7EC07, bytes((0x01,)), bytes((0x20,))),
    # A number's label kept whole (gamepatch's label_end): its end at 370h:0A71h + its length, not 0A70h
    Patch("label_end", 0x6CE37, bytes((0x70,)), bytes((0x71,))),
    _sl("halfling_range", 0x85B2B),
    Patch("halfling_sling", 0x85B35, bytes.fromhex("8d46fc50ff760e66ff760a6aff9a8400"),
          bytes.fromhex("8b5e00"        # mov bx,[bp+0]: the set-up's frame
                        "36837fe800"    # cmp word [ss:bx-18h],0: this attack's weapon, its index
                        "7c4b"          # jl 85B8Ah: none
                        "368b47fc"      # mov ax,[ss:bx-4]: its item type
                        "eb05")),       # jmp 85B4Ah
    Patch("halfling_sling_types", 0x85B4A, bytes.fromhex("6bc00ac45e0a03d8268b4704"),
          bytes.fromhex("3d5d00"        # cmp ax,5Dh: the sling
                        "743a"          # je 85B89h (inc si: the +1)
                        "3d6200"        # cmp ax,62h: the staff sling
                        "7435"          # je 85B89h
                        "eb34")),       # jmp 85B8Ah
    Patch("order_target_x", 0x2410E, bytes((0xC7,)), bytes((0xC5,))),
    # A talk menu of more than one page paged from where the last menu's paging left off: the menu's
    # first line (DS:6321h) is set to 0 as a menu opens (883A5h), but the paging word (044Ch) that the
    # arrows and keys move by five (88BC2h up, 88C30h down) never is. Each move now starts from the
    # menu's first line instead, its bounds as before (0, the count at 6322h less 5); the opening's
    # own bytes are left alone (a segment there is fixed up as the overlay loads). The recent spells'
    # panel needs nothing: the sequel asks before adding the icon
    Patch("menu_page_up", 0x88BC2, bytes.fromhex("832e4c0405833e4c04007d06c7064c040000a04c04a22163"),
          bytes.fromhex("a02163b4002d05007d0233c0a34c04a22163909090909090")),
    Patch("menu_page_down", 0x88C30, bytes.fromhex("83064c0405a02263b40005fbff3b064c047d18a02263b40005fbffa34c04833e4c04007d06c7064c040000a04c04a22163"),
          bytes.fromhex("a02163b4000505008a0e2263b50083e9053bc17e028bc185c07d0233c0a34c04a221639090909090909090909090909090")),
    # A talk menu of 14 lines or more wrote over the running scripts' own return places, and one with no line on
    # stood there for ever: SL's menu_command (gamepatch's comment), the sequel's menu command at F1B8h
    gamepatch.menu_command(0xF1DD, (
        "e8ded3e846098956fc8946fae84c05508a46ff98d1e0ba133c8bd88ec2582689877d028a46ff98ba133c5052e82c05075b26"
        "8887f9028a46ff98ba133c8bd88ec22680bff90201751566ff76fa8a46fffec0509a4800024783c406fe46ffe880d3e89afa"
        "3c4a7406807eff187e92e877fa9a25000247b400488bd00bd27cf28a46ff983bc27eea8bdad1e3b8133c8ec026ffb77d02e8"
        "0cd459"),
        skip=0xC5BE, text=0xFB29, value=0xF738, peek=0xECDB, step=0xECC5, enter=0xC681, show=0xDB98,
        stop=0xD5E7, scripts=0x3C13, screens=0x4702, end=0x25D4, close=0x25C8),
    # The spell sign on an item's box by the item's own plus, the seventh waiting spell left out and a full list of
    # timed events: SL's use_sign_own_plus, spell_queue_full and timed_events_full (gamepatch's comments), the
    # sequel's code at 9943Fh, 65591h (the jump to 655E2h; its stand-in spell is 307) and 2C5C9h (the same routine at other
    # addresses: the counts DS:2A6Bh, the most 2A6Fh, the lists 2A63h, the end of one 2C3D2h)
    Patch("use_sign_own_plus", 0x9943F, bytes.fromhex("8bc76bc017"), bytes.fromhex("8bc66bc017")),
    Patch("spell_queue_full", 0x655A1, bytes.fromhex("6a066833"), bytes.fromhex("eb3f6833")),
    Patch("timed_events_full", 0x2C5CD, bytes.fromhex(
              "807e06027c03e92b01807e0c097e03e922018a460698d1e08bd88b876b2a508a460698d1e08bd8583b876f2a7c03e903"
              "0133f6e982008a460698c1e0028bd8c49f632a8bc66bc01103d866268b07663b46087e638a460698d1e08bd839b76b2a"
              "7e678a460698d1e08bd88b876b2a2bc6660fbfc0666bc01166508a460698c1e0028bd88b87632a8bd66bd21103c2ffb7"
              "652a508a460698c1e0028bd88b87632a8bd6426bd21103c2ffb7652a50"),
          bytes.fromhex(
              "807e06020f8d2c01807e0c090f8f24010fbe7606d1e68b846b2a3b846f2a7c34d1e6c49c632a9126807f0407750a2666"
              "8b07663b4608750883c311e2eae9f4006a00068d4705506a0726ff77050ee8b4fd83c40a0fbe5e06d1e38b8f6b2a3b8f"
              "6f2a0f8dce00d1e3c49f632a31f6e31026668b07663b46087f2283c31146e2f0e9460090909090909090909090909090"
              "909090909090909090909090660fb7c9666bc911665106538d47110650")),
    _sl("timed_events_loop", 0x2C693),  # (the old search loop's last jump, never reached now)
    _sl("monster_count", 0x8D3FB),  # random monsters: the next slot's strength, a divide by 0
    _sl("thief_slots", 0x49C90),    # thief skills' equipment penalty for anything in the hands
    _sl("dam_half", 0x7B1E8),       # a slowed character's DAM line on the inventory
    _sl("page_edge", 0x283F9),      # a rectangle of the view at the screen's right edge never shown, and the
    _sl("page_edge_word", 0x28409),  # ... pointer left on the hidden page
    _sl("page_free", 0x28412),      # the view's second page freed unset: "Null pointer assignment"
    _sl("page_free_second", 0x2842C),
    _sl("page_free_none", 0x28453),
    # the effects' AC limit read unset without its effect (SL's ac_limit_unset): the sequel's at 85BE6h, its
    # effect bit 1, its effect 68h, its own far call and SI for DI, so its own bytes, made as SL's
    Patch("ac_limit_unset", 0x85BE6, bytes.fromhex(AC_LIMIT_WOTR), gamepatch.ac_limit_fixed(bytes.fromhex(AC_LIMIT_WOTR))),
    # The saving throw's last compare unsigned, so "can't save" (-100) saved (SL's save_signed): the
    # sequel's at 66EA6h is "cmp al,[bp-1] / jb fail / jmp saved", its branch the other way from
    # SL's, so its own bytes: jb made jl. (Seen at work: logs/2026-11-19-ravager-cant-save.md.)
    Patch("save_signed", 0x66EAC, bytes.fromhex("7203"), bytes.fromhex("7c03")),
    # Share Strength (any maintained power on someone else) ended only on the psionicist, and could end
    # another of its effects (SL's power_end_*): the sequel's loop at 61A7Dh is SL's 5CEECh with its
    # effect records' fields 147h on (+24Dh owner, +24Fh creature, +251h spell, +254h handle: SL's
    # +106h...10Dh) and the live count at DS:2100h (SL's 1E24h): SL's six patches with those.
    Patch("power_end_live", 0x61A91, bytes.fromhex("8bde6bdb0a"), bytes.fromhex("3b36002190")),
    Patch("power_end_skip", 0x61A99, bytes.fromhex("8ec0"), bytes.fromhex("7d20")),
    Patch("power_end_handle", 0x61AA2, bytes.fromhex("8bde6bdb0a"), bytes.fromhex("26ffb75402")),
    Patch("power_end_owner", 0x61AAA, bytes.fromhex("8ec0268a8754025057"), bytes.fromhex("26ffb74d02") + b"\x90" * 4),
    Patch("power_end_again", 0x61AB8, bytes.fromhex("83c404"), bytes.fromhex("59594e")),
    Patch("power_end_count", 0x61ABC, bytes.fromhex("81fec0007cbb"), bytes.fromhex("3b3600217cbb")),
    # Armor's charge used where any spell or blow landed on its wearer as well as for damage (SL's
    # armor_charge, the same bytes): the routine at 84B60h is SL's 7A539h, the sequel numbering Armor's
    # effect 5 (its flag 20h; SL's 2 and 4), its damage routine's charge at 66CF0h as SL's 79A3Bh.
    _sl("armor_charge", 0x84B7E),
    # Aid's hit points went after 10 rounds whatever its caster's level, while its Bless kept to the spell's time: the
    # routine giving them (86240h) pushed 600. It takes the time of its caller, as SL's aid_hp_time; SI, no longer
    # loaded, is read again below as [bp+6], and what the routine worked out three times over is kept from the first.
    Patch("aid_hp_time", 0x86243, bytes.fromhex("568b76068a460a506668580200006a22ff760cff760856"),
          bytes.fromhex("ff760a" "6a00" "8b5e00" "36ff7718" "6a22" "ff760cff7608" "ff7606")),
    Patch("aid_hp_time_end", 0x8625F, bytes.fromhex("83c40e8bde"), bytes.fromhex("8be5" "8b5e06")),
    Patch("aid_hp_time_stunned", 0x8627F, bytes.fromhex("741f8bde"), bytes.fromhex("7437eb16")),
    Patch("aid_hp_time_cold", 0x862A0, bytes.fromhex("8bde"), bytes.fromhex("eb16")),
    Patch("aid_hp_time_out", 0x862BD, bytes((0x5E,)), bytes((0x90,))),
    # Bless and Aid leave out those of the caster's side with an enemy near, measured from (x, x) of where
    # each stands: the routine (86638h; SL's 7B03Dh, the side's mask its own) pushes the map thing's fine x
    # (+0Ah, DS:67C5h) twice; its first push made the y (+0Ch, 67C7h), as SL's bless_from_cell.
    Patch("bless_from_cell", 0x86687, bytes((0xC5,)), bytes((0xC7,))),
    # Absorb Disease (its handler at 661FFh, curing effect 27, Diseased) went on into Strength's (6623Bh):
    # the psionicist took the disease and 1d6 STR too, the STR alone with no disease. Both ways now go to
    # the end of Strength's handler ("mov bx,[bp+12h] / or byte [bx],2", 65B0Ah, then its way out), as
    # SL's absorb_no_strength and absorb_end: no disease, the jz to the cure's end; there, a jmp there.
    Patch("absorb_no_strength", 0x66207, bytes.fromhex("7432"), bytes.fromhex("742c")),
    Patch("absorb_end", 0x66235, bytes.fromhex("8b5e12"), bytes.fromhex("e9d2f8")),
    # Resting while poisoned with a druid of 5th level and more: the rest killed the Poisoned from a copy of
    # each member's effects taken before the free Neutralize Poison (SL's rest_cures_*, which moved the
    # casts): DSCLOG2's REST_POISON answers the test (8D02Dh) from the effects as they are then.
    Patch("rest_cures_first", 0x8D02D, bytes.fromhex("f646ea80"), bytes((0xCD, VEC_REST_POISON, 0x90, 0x90))),
    # Negative Plane Protection saved as against Vampiric Touch (here spell 38), whose record allows no
    # save, so it never stopped an undead's touch (SL's npp_save): DSCLOG2's NPP_SAVE in the place of
    # "add sp,4 / push 6 / push 26h" (84DDAh) makes the save one against paralysis, poison and death.
    Patch("npp_save", 0x84DDA, bytes.fromhex("83c4046a066a26"), bytes((0xCD, VEC_NPP)) + b"\x90" * 5),
    # Acid Arrow's acid burning once in each round after the hit's (SL's acid_*): its time made full rounds as charges where
    # an effect is added, one spent for each creature at each round's start (Acid's burn, 2d4), none
    # spent by any other call, and the burn's damage putting no Acid on again: DSCLOG2's ACID_ROUNDS,
    # ACID_ROUND, ACID_USE, ACID_BURN and ACID_ONCE, each INT followed by NOPs to the site's length.
    Patch("acid_rounds", 0x7FAA6, bytes.fromhex("66817e0ef1d8ffff"), bytes((0xCD, VEC_ACID_ROUNDS)) + b"\x90" * 6),
    Patch("acid_burn", 0x82BF3, bytes.fromhex("8b7606"), bytes((0xCD, VEC_ACID_BURN, 0x90))),
    Patch("acid_once", 0x651FE, bytes.fromhex("837ef600"), bytes((0xCD, VEC_ACID_ONCE, 0x90, 0x90))),
    # The game's burn as a creature's turn starts ("test [bp-1Ah],2 / je +53h"; SL's acid_turn), jumped over.
    Patch("acid_turn", 0x81D38, bytes.fromhex("7453"), bytes.fromhex("eb53")),
    Patch("acid_use", 0x7FD99, bytes.fromhex("8b7e06"), bytes((0xCD, VEC_ACID_USE, 0x90))),
    Patch("acid_round", 0x5B592, bytes.fromhex("803e4e0500"), bytes((0xCD, VEC_ACID_ROUND, 0x90, 0x90, 0x90))),
    # Mirror Image stopped no weapon blow and took any spell for one creature, one's own and a friend's
    # too (SL's ns_image, ns_blow): DSCLOG2's IMAGE_SPELL (the d100 against 75 only for a foe's spell)
    # and IMAGE_BLOW (a hit on a target with images: 75 in 100 an image takes it, the attack a miss).
    Patch("ns_image", 0x84BF8, bytes.fromhex("3d4b00"), bytes((0xCD, VEC_IMAGE, 0x90))),
    Patch("ns_blow", 0x5D09F, bytes.fromhex("837e1a00"), bytes((0xCD, VEC_BLOW, 0x90, 0x90))),
    # Missiles from behind: the attack's set-up (5C8xxh, SL's 582xxh) makes an attack one from behind by
    # the target's facing alone, missiles too, whatever the distance (+2 to hit, the target's DEX and
    # shield lost). DSCLOG2's MISSILE_REAR at SL's site (its "stealth" probe's, there "push word
    # [bp-1Ah]"): here "mov al,[bp-19h] / push ax", the INT in the mov's place.
    Patch("stealth", 0x5C99F, bytes.fromhex("8a46e750"), bytes((0xCD, VEC_REAR, 0x50, 0x90))),
    # Graphics disappearing in a busy area (SSI's note 2712 is this game's): the picture cache's 300
    # slots (its loader at 2A568h, SL's 25FA6h) reused once all are taken, DSCLOG2's PIC_REUSE on four
    # interrupts of its own at SL's four sites (SL's pic_full, pic_place, pic_count, pic_fail).
    Patch("pic_full", 0x2A5E7, bytes.fromhex("813e5d262c01739fa15d26"), gamepatch._interrupt(VEC_PIC_FULL, 11)),
    Patch("pic_place", 0x2A6FD, bytes.fromhex("c45efc"), gamepatch._interrupt(VEC_PIC_PLACE, 3)),
    Patch("pic_count", 0x2A75C, bytes.fromhex("8b365d26ff065d26"), gamepatch._interrupt(VEC_PIC_COUNT, 8)),
    Patch("pic_fail", 0x2A58E, bytes.fromhex("b8ffff"), gamepatch._interrupt(VEC_PIC_FAIL, 3)),
    # A thing picked up with another on the pointer: the held one goes where the new one was (SL's swap_place)
    Patch("swap_place", 0x6338D, bytes.fromhex("ffb7c0678bde6bdb25ffb7c067"), bytes.fromhex("ffb7c7678bde6bdb25ffb7c567")),
    _sl("menu_left", 0x6900C),      # a member's END MOVE menu whole at the screen's left edge
    # SL's: a thing carried out of the inventory is on the map's pointer at once
    Patch("held_pointer", 0x2039A, bytes.fromhex("558beca196453b064014740aa3401450"),
          bytes.fromhex("a19645") + gamepatch.near_call(0x2039D, HELD_NOTES[1]) + bytes.fromhex("909090909090" "a3401450")),
    _sl("held_pointer_end", 0x203AF),
    # SL's: the pointer's mode kept as a window opens with a thing held
    Patch("pointer_kept", 0x20380, bytes.fromhex("a14014a39645833e401400740489164014"),
          bytes.fromhex("a140140bc07407") + gamepatch.near_call(0x20387, HELD_NOTES[0]) + bytes.fromhex("89164014909090")),
    # SL's: a right-click on a spell's page closes it, no more
    Patch("spell_page_again", 0x995F6,
          bytes.fromhex("8b36622ea1622e6bc017c41ec11903d826833f007d13a1622e6bc0178b1ec11903d8268b07f7d8eb0fa1622e6bc017c4"
                        "1ec11903d8268b07"),
          bytes.fromhex("8b36622e4674f24e6bc617c41ec11903d8268b070bc07d02f7d8eb1c9090909090909090909090909090909090909090"
                        "9090909090909090")),
    # SL's: a thing whose power has no text only closes its page. Here +2 is a word: no text for 0 and for 10Eh to 140h, and the numbers of
    # the mod's spells (141h to 156h) are such only on a scroll or a book (type 77), and else the game's effects with no text (NS_INFO)
    Patch("script_item_page", 0x99693, bytes.fromhex(
        "8bc66bc017c41ec11903d826837f10007406ff76fce99f0781ff30757d03e99c0781ff17797e03e99307ebe6"),
        bytes.fromhex(
        "26837f1000741b483d0d01720f2d400183f816730d26837f0a4d7506ff76fce99507e9980790909090909090")),
    # SL's: LEVEL and EXIT keep their colour when the page shuts (the page's pointer is 0E0h past the window's)
    Patch("spell_page_colours", 0x9954E, bytes.fromhex("e8048ec06626c706000000000000c706622effff66833e31140074156a04"),
          bytes.fromhex("c8048ec06633c06626a3e00048a3622e26833e0200011bc0d1e083c00650")),
    # SL's: CHOOSE A SPELL's words after LEVEL and CANCEL
    Patch("spell_words_frame", 0x93800, bytes.fromhex("8ec06626ff360000"), bytes.fromhex("eb0e558bece9c9fc")),
    Patch("spell_words_stay", 0x93869, bytes.fromhex("66ff3631149a"), bytes.fromhex("0ee895ffeb07")),
    _sl("pic_window", 0x1788F),     # the map's drawer given an empty clip window: its own code written over
    # Spell slots on the USE screen (SL's use and window probes, the same code at the sequel's offsets):
    # DSCLOG2's PROBE_USE after the LEVEL button is labelled (79543h, SL's 70FBBh: "add sp,0Ch"), and
    # PROBE_WIN at the end of the routine bringing a window to the front (303BEh, SL's 2BBA9h: "xor
    # ax,ax / pop si"), each drawing the Loader's lines (the helper's SLOTS_TEXT) in the panel.
    Patch("use", 0x79543, bytes.fromhex("83c40c"), gamepatch._interrupt(VEC_USE, 3)),
    Patch("window", 0x303BE, bytes.fromhex("33c05e"), gamepatch._interrupt(VEC_WIN, 3)),
    # ... and the routine's failure exit (2AF11h in the image, "jmp 2B1C0h") jumped to that "pop si", the
    # second byte of the patch (its NOP after the INT): SI was not restored. Sent instead to the same
    # "pop si / leave / retf" at 2B4F0h in the same segment (window_fail; SL's gamepatch has the same
    # jump into its window patch, 264FCh to 267ABh in SL's image)
    Patch("window_fail", 0x30111, bytes.fromhex("e9ac02"), bytes.fromhex("e9dc05")),
    # (a torch worth 1 has its value line: SL's box_torch_value; its type here is TORCH_TYPE)
    Patch("box_torch_value", 0x9A36D, bytes.fromhex("26837f060174648b46066bc0178b1ec11903d8"),
          bytes.fromhex("26837f0601750826817f0a9700755c90909090")),
    # Charges in item boxes (SL's item_box): DSCLOG2's PROBE_ITEM_BOX at the end of the routine filling an
    # item's box (9A4FEh, SL's 8C1A1h: "push 0"), the item's charges, or a plain weapon's material's to-hit.
    Patch("item_box", 0x9A4FE, bytes.fromhex("6a00"), gamepatch._interrupt(VEC_ITEM_BOX, 2)),
    # THAC0, saves and thief skills on the inventory (SL's inventory): DSCLOG2's PROBE_CHAR after the
    # panel's weapon lines (91286h, SL's 6F6BFh: "add sp,0Eh"), the text routine and the character's
    # selector read from the code before it, at SL's distances.
    # View Character's panels, once drawn (987FBh, SL's 8A471h: "push dword 000B0140h"; SL's code at
    # the same distances): DSCLOG2's PROBE_VIEW adds the saves, MOVE and THAC0, and does the push.
    Patch("view", 0x987FB, bytes.fromhex("666840010b00"), gamepatch._interrupt(VEC_VIEW, 6)),
    # The Effects screen: a click on an effect's icon ends it (its handler for the selected character's
    # effects, SL's code at 8B05Fh). Only a psionic power's effect (the sequel's powers EBh-10Ch) still
    # ends so, and Anti-Magic Shell's (68: under it its caster can't cast); any other spell's is left on: to the handler's
    # way out (8B104h's jump to 8B128h), as SL's "effects_click_low"/"_high". The sequel sets ES:BX to the entry over
    # and over, which gives the room; its two compares stay where ravspells' sites take them. A mov leaves the flags
    # alone, so the shell's "equal" lasts to the last jump, where a power comes with "less"
    Patch("effects_click_low", 0x8B08F, bytes.fromhex("7c51" "8bd96bdb0a8ec0"),
          bytes.fromhex("7d07" "268b875102" "eb0b")),  # jge 8B098h / mov ax,es:[bx+251h] / jmp 8B0A3h
    Patch("effects_click_high", 0x8B09F, bytes.fromhex("7d41" "8bd96bdb0a"),
          bytes.fromhex("7d63" "eb08" "83f844")),       # jge 8B104h / jmp 8B0ABh / 8B0A3h: cmp ax,68
    Patch("effects_click_spell", 0x8B0A9, bytes.fromhex("8ec0"), bytes.fromhex("7559")),  # jne 8B104h
    Patch("effects_click_shell", 0x8B0B3, bytes.fromhex("8ec2"), bytes.fromhex("742d")),  # je 8B0E2h: the effect's end
    # The Look box, its first status rows drawn (640FBh: "mov si,ax / mov word [bp-0Ah],0"; SL's
    # "mov si,ax / xor di,di" at 5FCDAh, the routine rewritten a little): DSCLOG2's PROBE_LOOK adds the
    # Loader's lines about the monster and does the moves.
    Patch("look", 0x640FB, bytes.fromhex("8bf0c746f60000"), gamepatch._interrupt(VEC_LOOK, 7)),
    # The creation screen's THAC0 ("THAC0: M18 R19", SL's cr_thac0_*): DSCLOG2's PROBE_CR_HP right of
    # the hit points, after they are drawn again (6B84Ch, 6BC62h; SL's 63AC3h, 63EDAh) and after PSP,
    # drawn after them (6D6AEh at the die, a choice, the screen opening; 6B79Ch at a click on CON; SL's
    # CR_AGE sites 65A89h, 63A13h): each "add sp,10h". The hit points' box (the 7th, DS:1224h, as SL's
    # F92h) wider, to x 243 (DONE's left 244), so its saved background clears what is drawn there.
    # A hit die rolled twice, the better kept (SL's hp_best; the Options tab's "best_hit_die"):
    # DSCLOG2's PROBE_HP_BEST at the game's "mov cx,ax" after the roll (95025h, SL's 87319h).
    Patch("hp_best", 0x95025, bytes.fromhex("8bc8"), gamepatch._interrupt(VEC_HP_BEST, 2)),
    # A fix of the sequel's: its hit die routine (94F60h) adds the roll to the rolled hit points and stops,
    # where SL's works out the most hit points again and raises the creature's; the sequel left that to
    # the level-up (957E0h), so the creation screen's die never set them and a new character kept the
    # least (7 for a 7th-level fighter). DSCLOG2's ROLL_MAX_HP at the add (9506Ch) does SL's part.
    Patch("roll_max_hp", 0x9506C, bytes.fromhex("26014f0a"), gamepatch._interrupt(VEC_ROLL_MAX, 4)),
    # Half-giants hold a two-handed weapon in one hand (SL's two_handed_other, two_handed_new; the Options
    # tab's "half_giant_hands"): DSCLOG2's TWO_HANDED at the inventory's two reads of an item type's
    # two-handed bit (77976h the other hand's, 77A0Dh the new one's: "test byte es:[bx+0Bh],40h"; SL's
    # 6F33Fh, 6F3CCh).
    Patch("two_handed_other", 0x77976, bytes.fromhex("26f6470b40"), gamepatch._interrupt(VEC_TWO_HANDED, 5)),
    Patch("two_handed_new", 0x77A0D, bytes.fromhex("26f6470b40"), gamepatch._interrupt(VEC_TWO_HANDED, 5)),
    # A half-giant Brute's two greatweapons (SL's heavy_other): the other hand's weight, "cmp byte es:[bx+2],1Eh".
    Patch("heavy_other", 0x779E0, bytes.fromhex("26807f021e"), gamepatch._interrupt(VEC_TWO_HANDED, 5)),
    # The cahulaks' two heads (SL's cahulaks_two, cahulaks_swing; Weapon traits, always on): DSCLOG2's
    # CAH_TWO at the two-weapon routine's "two weapons ready?" (5DE6Fh, SL's 59627h: on for the cahulaks
    # too) and CAH_SWING at each swing's start (5D052h, SL's 589B6h: the off head's -4 on the round's
    # last); the off head's one more attack a round is OFF_HAND's, PROBE_TWO the main head's -2.
    Patch("cahulaks_two", 0x5DE6F, bytes.fromhex("837e06017e11"), gamepatch._interrupt(VEC_CAH_TWO, 6)),
    Patch("cahulaks_swing", 0x5D052, bytes.fromhex("c746fc0000"), gamepatch._interrupt(VEC_CAH_SWING, 5)),
    # The cahulaks' tangle (SL's cahulaks_hit and PROBE_MOVE's part): DSCLOG2's CAH_HIT where a weapon's hit
    # has done damage (5D1FEh: "mov byte [bp-19h],0"; SL's 58B54h) and CAH_MOVE where a creature's turn
    # starts (5B838h: its movement stored; SL's 57566h), a tangled one's turn taken.
    Patch("cahulaks_hit", 0x5D1FE, bytes.fromhex("c646e700"), gamepatch._interrupt(VEC_CAH_HIT, 4)),
    Patch("cahulaks_move", 0x5B838, bytes.fromhex("2689872e02"), gamepatch._interrupt(VEC_CAH_MOVE, 5)),
    # a polearm's and the trikal's reach (DSCLOG2's REACH): the combatant distance routine's "mov ax,[bp-1Ch]"
    # at its end
    Patch("reach", 0x25CDD, bytes.fromhex("8b46e4"), gamepatch._interrupt(VEC_REACH, 3)),
    # the line test's clear line (0B0Bh:00A4h, 10354h; its "mov ax,0" at 103EAh), for the attack pointer's
    # click and the computer's choice of a target: blocked for a shot at a target in no light, in
    # starlight under the open sky, by an attacker without infravision (DSCLOG2's UNSEEN, SL's LINE_SITE)
    Patch("unseen_target", 0x103EA, bytes.fromhex("b80000"), gamepatch._interrupt(VEC_UNSEEN, 3)),
    # The lotulis' and double spear's second foe (DSCLOG2's THE TRIKAL AND THE TWO-HEADED WEAPONS; SF_SWING is
    # CAH_SWING's, the trikal's trip CAH_HIT's): SF_BACK (site 202) at the swing loop's "cmp ax,[bp-0Ah]"
    # (5D308h, SL's AMMO_TURN site 58C38h), the first target and its AC put back after the swing at the second.
    Patch("second_foe_back", 0x5D308, bytes.fromhex("3b46f6"), _site(202, 3)),
    # the stinkpots' Nauseated (DSCLOG2's STINKPOTS): the sequel's effect 12, empty (no name, icon 0), named
    # and given Stinking Cloud's icon (ICON 21000 + 22, as the effects' icons are their spells')
    Patch("nauseated_name", EFFECT_RECORDS_FILE + NAUSEATED * 31, bytes(31),
          b"Nauseated".ljust(29, b"\0") + struct.pack("<H", 21000 + 22)),
    # Minor Malison's effect (88) the same: the sequel gives it no name and no icon, so the log said "gives effect 88"
    # and the Effects screen had nothing to show. Shattered Lands' name for it, and the spell's icon (its spell is 34)
    Patch("save_penalty_name", EFFECT_RECORDS_FILE + SAVE_PENALTY * 31, bytes(31),
          b"Save Penalty".ljust(29, b"\0") + struct.pack("<H", 21000 + 34)),
    # Helms count AC 1 (SL's ring_ac's helm part and box_ac; the Options tab's "helm_ac"): DSCLOG2's
    # PROBE_HELM_AC at the AC function's two reads of a worn item's type's AC (5D663h, 5D67Bh: "mov
    # al,es:[bx+0Eh] / cwde"; SL's 58EBDh) and PROBE_BOX_AC at the item box's AC BONUS (9A4B7h, SL's 8C15Ah).
    Patch("helm_ac", 0x5D663, bytes.fromhex("268a470e98"), gamepatch._interrupt(VEC_HELM_AC, 5)),
    Patch("helm_ac_2", 0x5D67B, bytes.fromhex("268a470e98"), gamepatch._interrupt(VEC_HELM_AC, 5)),
    Patch("box_ac", 0x9A4B7, bytes.fromhex("268a470e98"), gamepatch._interrupt(VEC_BOX_AC, 5)),
    # AD&D's held target (SL's held_hit, held_damage; the Options tab's "held_hit"): DSCLOG2's HELD_HIT at
    # the attack's natural 20 test (5D088h, SL's 589E9h: "cmp word [bp-6],14h", before its JE to the
    # hit), a helpless target hit too; HELD_DAMAGE at what a helpless target takes (5D1B7h, SL's 58B0Dh:
    # "mov ax,[bp-4] / shl ax,1"), not doubled.
    # Fire, cold and electricity: DEX instead of a doubled d20 (SL's RULE_NO_DOUBLE, always on: DSCLOG's
    # PROBE_DOUBLE and the Loader's set_dodge). The saving throw doubles its d20 when the spell's flags
    # word (its record's +1Ah) has 86h: "shl al,1" at 66E63h (SL's 79B74h), made two NOPs; the spells so
    # flagged get the dodge bit in their category word instead (DODGE_FIX), which the modifiers routine
    # (83606h, SL's own test: "test word [es:bx+11h],40h") turns into the target's DEX defence.
    Patch("no_double", 0x66E63, bytes.fromhex("d0e0"), bytes.fromhex("9090")),
    # Rangers' casting level (SL's ranger_level, game.RULE_RANGER_CAST, always on): DSCLOG2's RANGER_LEVEL
    # where the level a spell's duration and damage take reads a class's level (629F0h, SL's 5E3B8h:
    # "mov al,es:[bx+1Eh] / mov ah,0"), a ranger's 7 less as the caster level routine has it.
    Patch("ranger_level", 0x629F0, bytes.fromhex("268a471eb400"), gamepatch._interrupt(VEC_RANGER_LEVEL, 6)),
    # Enlarge multiplies the weapon's dice only (SL's stab_roll's keeping of the dice and enl_site;
    # game.RULE_ENLARGE, always on): DSCLOG2's ENL_ROLL after the attack's damage roll (5D0C8h, SL's
    # 58A29h: "cmp word [bp+16h],1") and ENL_SITE at Enlarge's multiplying (863E7h, SL's 7C246h: 32 bytes).
    # Preservers' INT (SL's scroll_learn, learn_said, learn_refused; game.RULE_INT_LEARN, always on):
    # DSCLOG2's SCROLL_LEARN at the scroll's "already known" test (99A2Fh: "or ax,ax", SL's 8B6D3h),
    # LEARN_SAID at YOU LEARN THE SPELL's push (99A7Fh: "push ds / push 2E97h", SL's 8B712h) and
    # LEARN_REFUSED at YOU ALREADY KNOW THIS SPELL's (99A86h: "push ds / push 2EABh", SL's 8B719h).
    Patch("scroll_learn", 0x99A2F, bytes.fromhex("0bc0"), gamepatch._interrupt(VEC_SCROLL_LEARN, 2)),
    Patch("learn_said", 0x99A7F, bytes.fromhex("1e68972e"), gamepatch._interrupt(VEC_LEARN_SAID, 4)),
    Patch("learn_refused", 0x99A86, bytes.fromhex("1e68ab2e"), gamepatch._interrupt(VEC_LEARN_REFUSED, 4)),
    # Shops as in AD&D (SL's price_buy, price_shown, price_afford, sell_price, sell_keep; game.RULE_CHA_PRICES,
    # always on): DSCLOG2's PRICE_CX at the price under an item (90E2Ah: "mov cx,es:[bx+6]", SL's 83BB1h),
    # PRICE_EAX at the price charged (90AA7h, SL's 8384Bh) and the list's affordable test (9036Ch, SL's
    # 8310Ch: "movzx eax,word es:[bx+6]"), SELL_PRICE at what the shop pays (90F4Dh, SL's 83CCAh) and
    # SELL_KEEP where it frees the item sold (91043h: "push word [1A32h]", SL's 83D9Eh)
    Patch("price_shown", 0x90E2A, bytes.fromhex("268b4f06"), _site(54, 4)),
    Patch("price_afford", 0x9036C, bytes.fromhex("66260fb74706"), _site(55, 6)),
    Patch("price_buy", 0x90AA7, bytes.fromhex("66260fb74706"), _site(55, 6)),
    Patch("sell_price", 0x90F4D, bytes.fromhex("66260fb74706"), _site(56, 6)),
    # ... and SELL_COUNT where it reads the count of the item sold (90F83h: "mov ax,[es:bx+2]", SL's 83CE8h):
    # a stack's offer its total (it showed the price of one, and paid for all)
    Patch("sell_count", 0x90F83, bytes.fromhex("268b4702"), _site(249, 4)),
    # ... and the price under an item in the list: a stack's price times its count was worked out in a word
    # ("push ax / mov ax,cx / pop dx / imul dx / mov cx,ax", 90E84h) before the markup (914A5h, a dword), so
    # a stack worth more than 65,535 showed what was left of it, and the markup was added once to the whole
    # stack where the purchase (90AA7h on) marks up one item and pays it times the count. Now the list
    # always takes the single item's way (the jz at 90E5Eh a jmp: one item marked up), and DSCLOG2's
    # PRICE_LINE (site 151) multiplies the markup's DX:AX by a stack's count as the purchase does and writes
    # it as "<number>$", then a jump past the sprintf ("%u$", AX alone)
    Patch("stack_price_unit", 0x90E5E, bytes.fromhex("742c"), bytes.fromhex("eb2c")),
    Patch("stack_price_line", 0x90E9A, bytes.fromhex("8bc8501e68"), _site(151, 3) + bytes.fromhex("eb0f")),
    Patch("sell_keep", 0x91043, bytes.fromhex("ff36321a"), _site(57, 4)),
    # The game's message box (560h:2Ah: a scroll's YOU LEARN THE SPELL, a shop's I COULDN'T SELL THAT and
    # the rest) seen (a fix of the sequel's, whatever the rules: it was never drawn, and its wait was over at
    # once): DSCLOG2's MSG_WINDOW where its window is kept (59AD3h: "mov es:[9],dx", counted) and MSG_SHOWN
    # as its wait starts (59B62h: "mov ax,[26B7h]": the picture shown, Shattered Lands' brief time waited and the options' MESSAGE DELAY past its least, or
    # until a click or key, as Shattered Lands' own box closes: DSCLOG2's mouse handler and INT 16h take them)
    # What the game shows as text, for the Loader's Dialogue and Journal tabs and the dice log's "Message:" lines
    # (SL's text and message, PROBE_TEXT and PROBE_MSG: DSCLOG2's TEXT): its "push bp / mov bp,sp" at the
    # start of the dialogue window's input (87BA0h, SL's 7CE83h: (kind, far text, word)) and of the message
    # box (59A0Bh, SL's 5536Eh: (far text)), each recorded into the text buffer (the header's +126 to +138)
    Patch("text", 0x87BA0, bytes.fromhex("558bec"), _site(93, 3)),
    Patch("message", 0x59A0B, bytes.fromhex("558bec"), _site(94, 3)),
    Patch("message_window", 0x59AD3, bytes.fromhex("2689160900"), _site(59, 5)),
    Patch("message_shown", 0x59B62, bytes.fromhex("a1b726"), _site(58, 3)),
    # ... and the options' MESSAGE DELAY slider (DS:26B7h, tenths of a second, 20 to 100) started at its least,
    # 20, not 50: MSG_SHOWN waits Shattered Lands' brief time and adds only what the slider is past its least,
    # so a notice flashes as in Shattered Lands until the player slides it up (the user, 2026-11-29)
    Patch("message_delay", 0x4F6B7, bytes.fromhex("3200"), bytes.fromhex("1400")),
    # The mouse as Shattered Lands' (its MOUSE_START, gamepatch's mouse_init and mouse_set): DSCLOG2's
    # MOUSE_INIT just after the game resets the mouse driver (39F0Bh: "or ax,ax / jnz", SL's 356F5h) and
    # MOUSE_SET just after it gives the mouse its ranges (2F110h: "mov word [0A103h],0", SL's 2A912h): the
    # pointer as fast up and down as across, and where it was left from one screen to the next
    Patch("mouse_init", 0x39F0B, bytes.fromhex("0bc0750b"), _site(170, 4)),
    Patch("mouse_set", 0x2F110, bytes.fromhex("c70603a10000"), _site(171, 6)),
    # The pointer in scenes (SL's SCENE_POINTER, cine_step and cine_end): DSCLOG2's SPEECH_WAIT in the wait
    # while a narration plays (69BE2h: "or al,al / jnz 69BDDh" after 37B3h:51h, "still playing": the
    # opening's after START GAME, a map trigger's), FLI_KEY after each FLI frame's test of the Shift keys
    # (8335Ch: "test ax,3", after 1E8h:11h) and FLI_END as the film's frames are over (8324Dh: "mov
    # [bp-2],ax"): the arrow drawn, a click ending the narration (its speech stopped) or the film as Shift
    Patch("speech_wait", 0x69BE2, bytes.fromhex("0ac075f7"), _site(172, 4)),
    # A map scene's voices the same (22414h: the same four bytes and the same way back, after 3611h:51h): the
    # routine that plays SPCHn.VOC (222EAh, a script's request 44) keeps the next text box back until the voice
    # is over, up to 2 minutes 25 seconds in the Verini Temple's meeting, with nothing to end it. No arrow of its own
    # there (VOICE_IP): the game's stays on the map
    Patch("voice_wait", 0x22414, bytes.fromhex("0ac075f7"), _site(172, 4)),
    # The opening's narration once (the game's own slip): START GAME notes narration 49 in a byte (selector 370h, the
    # load + 3E71h, +4: at 812C9h), a map script's request another, and the loading picture (71E9Eh) plays whatever is
    # noted there, 63h being none. Nothing takes the note away, so every later LOAD of that sitting played it again,
    # 48 seconds behind the picture. Here, with the wait for it over, the note is 63h again. The words of a selector
    # are filled in as the overlay loads, only where the game has them, so the segment is DS's less 96Fh, in SI (free
    # here: set to 0 at 69C84h). The room: a local set to 0 and not read (69C0Ch), and one kept only to be pushed
    # again (69C25h: pushed at once instead, the stack put right at 69C44h).
    Patch("narration_once_seg", 0x69C0C, bytes.fromhex("66c746fa00000000"), bytes.fromhex("8cde81ee6f099090")),
    Patch("narration_once", 0x69C22, bytes.fromhex("83c408" "8956fc" "8946fa" "666800000001" "5250"),
          bytes.fromhex("5250" "8ec6" "26c606040063" "680001" "6a00" "5250")),
    Patch("narration_once_push", 0x69C3B, bytes.fromhex("66ff76fa"), bytes.fromhex("90909090")),
    Patch("narration_once_stack", 0x69C44, bytes.fromhex("83c404"), bytes.fromhex("83c40c")),
    Patch("fli_key", 0x8335C, bytes.fromhex("a90300"), _site(173, 3)),
    Patch("fli_end", 0x8324D, bytes.fromhex("8946fe"), _site(174, 3)),
    # ... and at a level up (SL's pick_any and pick_list): DSCLOG2's PICK_ANY where the preserver's level up
    # takes its level (9317Fh: "mov [bp-2],ax / or ax,ax", SL's 85580h) and PICK_LIST after CHOOSE A
    # SPELL's page is listed (93246h: "mov di,ax", SL's 8563Fh); and PICK_PAGE where the window takes its
    # first page's level (93487h: "mov [43ECh],al"), the highest with room.
    Patch("pick_any", 0x9317F, bytes.fromhex("8946fe0bc0"), gamepatch._interrupt(VEC_PICK_ANY, 5)),
    Patch("pick_list", 0x93246, bytes.fromhex("8bf8"), gamepatch._interrupt(VEC_PICK_LIST, 2)),
    Patch("pick_page", 0x93487, bytes.fromhex("a2ec43"), gamepatch._interrupt(VEC_PICK_PAGE, 3)),
    # Spells as the manual has them (by SL's names: gamepatch.SPELLS_MANUAL, always in):
    # Blur's +1 on saves against magic (DSCLOG2's BLUR_SAVE at Barkskin's test, 8373Ah, SL's 79DC0h) and
    # Fire Shield's +2 against fire and cold (FSHIELD_SAVE at Protection from Cold's, 837F7h, SL's 79E03h)
    Patch("blur_save", 0x8373A, bytes.fromhex("c45e0a26f607407401 47".replace(" ", "")), gamepatch._interrupt(VEC_BLUR_SAVE, 10)),
    Patch("fire_shield_save", 0x837F7, bytes.fromhex("f746fc0400740dc45e0a26f64709027403 83c703".replace(" ", "")),
          gamepatch._interrupt(VEC_FSHIELD_SAVE, 20)),
    # ... through DSCLOG2's SITE (INT F5h, then the site's number; NOPs to the site's length): Stinking
    # Cloud's 1d4+1 rounds (its time's routine, 80249h, SL's 76D73h: "les bx,[bp-4]"); a classless
    # creature's hit dice as its level for saves (83656h, SL's 79D8Ch: "mov [bp-6],ax"); Chaos saved
    # against by INT 21 and up or 4 and down (its "sub di,100", 83E83h, SL's 79F80h); Color Spray's
    # levels (Dismissal's test, 83E86h, SL's 79F83h); Cloudkill's bands (83E98h, SL's 79F95h) and its
    # kill (the save's answer kept, 651C5h, SL's 78DB6h: "mov [bp-1],al").
    Patch("stinking_cloud_round", 0x80249, bytes.fromhex("c45efc"), _site(0, 3)),
    Patch("classless_save_level", 0x83656, bytes.fromhex("8946fa"), _site(1, 3)),
    Patch("chaos_int", 0x83E83, bytes.fromhex("83ef64"), _site(2, 3)),
    Patch("color_spray_level", 0x83E86, bytes.fromhex("837e143c750c"), _site(3, 6)),
    Patch("cloudkill_save", 0x83E98, bytes.fromhex("837e14397509837efa067f0383ef64"), _site(4, 15)),
    Patch("cloudkill_kills", 0x651C5, bytes.fromhex("8846ff"), _site(5, 3)),
    # ... Flaming Arrow's bolts, one for every five levels (a cast's tail, 7E8E0h, SL's 7567Fh: "mov
    # dl,[es:bx]", the record's count), and Biofeedback's least 1 of a blow (8348Bh, SL's 79C83h: "sub si,2")
    Patch("flame_arrow_count", 0x7E8E0, bytes.fromhex("268a17"), _site(6, 3)),
    Patch("biofeedback_least", 0x8348B, bytes.fromhex("83ee02"), _site(7, 3)),
    # ... Lower Resistance's 30% + 1% a caster level off, not the resistance halved (84B2Eh-84B4Eh, SL's
    # 7A507h-7A527h), the cast's level kept from the cast's tail's start (7E338h: "mov di,[bp+0Ah]") for
    # ACID_ROUNDS to put into the effect's amount
    Patch("cast_level_kept", 0x7E338, bytes.fromhex("8b7e0a"), _site(8, 3)),
    Patch("lower_resistance_manual", 0x84B2E, bytes.fromhex(
        "f646f520740b8b46fe992bc2d1f88946fe83fe40750b8a460ab400051e002946fe"), _site(9, 33)),
    # ... Strength's dice by the target's classes, AD&D's (6624Eh, SL's 79483h: "push dword 60001h", 1d6;
    # Adrenalin Control's the same code, kept 1d6)
    Patch("strength_dice", 0x6624E, bytes.fromhex("666801000600"), _site(10, 6)),
    # ... Cell Adjustment's 1d4 HP, not 2 (664C5h, SL's 795A2h: "push 2 / jmp", to Neutralize Poison's
    # "push ax" at 66545h)
    Patch("cell_adjustment_heal", 0x664C5, bytes.fromhex("6a02e947f3"), _site(11, 5)),
    # Flesh Armor by the power check's d20 (SL's flesh_armor_roll, _keep and _level)
    Patch("flesh_armor_roll", 0x61E84, bytes.fromhex("8a46ff"), bytes((0xCD, VEC_FLESH_ROLL)) + b"\x90"),
    Patch("flesh_armor_keep", 0x619C0, bytes.fromhex("8bc705eb00"), bytes((0xCD, VEC_FLESH_KEEP)) + b"\x90" * 3),
    Patch("flesh_armor_level", 0x85CA6, bytes.fromhex("8bd0b80a00"), bytes((0xCD, VEC_FLESH_LEVEL)) + b"\x90" * 3),
    # the walk to strike a foe: SL's foe_way
    Patch("foe_way", 0x25FB2, bytes.fromhex("8bd0"), bytes((0xCD, VEC_FOE_WAY))),
    # ... and its square may be a corner of the foe's, as SL's walk has it (22339h tries all eight): the sequel's (25EE2h) tried
    # the four straight sides alone, so with those barred or shut in, the member told to strike stood still, though a blow lands
    # from a corner. The four corners come after the sides, for a party member (things 0 to 3) no side was found for; a foe's
    # walk stays as it was. The squares are read from a table now, the last ten bytes in use here: x is from it, y two bytes on
    Patch("foe_corners", 0x25F53, bytes.fromhex(
              "33f683fe027d1b8b46ea8946fef7c601007405b80100eb03b8ffff8b7eec03f8eb19f7c601007405b80100eb03b8ffff8b56ea03d08956fe8b7eec"),
          bytes.fromhex("31f6" "83fe04" "720c"      # xor si,si / 25F55h: cmp si,4 / jb 25F66h (a side)
                        "807ee900" "756d"           # cmp byte [bp-17h],0 / jne 25FCDh (a square is found)
                        "837e0c03" "7767"           # cmp word [bp+0Ch],3 / ja 25FCDh (not one of the party)
                        "2e8a84813998" "0346ea" "8946fe"  # 25F66h: mov al,[cs:si+3981h] / cbw / add ax,[bp-16h] / mov [bp-2],ax
                        "2e8a847f3998" "0346ec" "89c7" "eb0f"  # mov al,[cs:si+397Fh] / cbw / add ax,[bp-14h] / mov di,ax / jmp 25F8Eh
                        "ff010000ff01ff0101ff" "9090909090")),
    Patch("foe_corners_count", 0x25FCD, bytes.fromhex("4683fe047c82"), bytes.fromhex("4683fe087c82")),
    # ... and no psionic power for a feebleminded user (the power check 61D2Eh, after its test that the user
    # has the power, 61D47h; SL's 5D5B4h)
    Patch("feeblemind_psionics", 0x61D47, bytes.fromhex("0bc07505b000"), _site(12, 6)),
    # ... and any damage to a creature Rainbow Pattern holds ends the hold (the start of the routine taking
    # hit points off, 5CBECh, SL's 585A2h: "mov di,[bp+6] / mov dx,[bp+8]")
    Patch("rainbow_pattern_damage", 0x5CBEC, bytes.fromhex("8b7e068b5608"), _site(13, 6)),
    # A spell that does damage did nothing to an undead (race 9): its immunity test (84835h) stopped every kind of damage but
    # plain fire, and the spells carry magic's (200h) too, so Fireball, Lightning Bolt and the rest did none. Now draining
    # (100h) and poison (1) alone, as in SL (7A345h, 7A34Fh); a creature's own immunities (its class's, DS:2588h) stay
    Patch("undead_hurt", 0x84835, bytes.fromhex("f7460efd07"), bytes.fromhex("f7460e0101")),
    # ... and Control Undead and Return to the Earth leave the living alone: the same routine's test for the spells marked 4,
    # which the undead (9) and race 11 are immune to, written shorter, with one for those marked 400h (a bit no spell has
    # and nothing else reads: RAV_SPELL_FIXES), which only the undead aren't
    Patch("undead_only", 0x8484A, bytes.fromhex(
              "26f7471104007404b001eb02b0000ac07412807efb097503e9fdfc807efb0b7503e9f4fc"),
          bytes.fromhex("268b4711" "8a4efb"     # mov ax,[es:bx+11h] / mov cl,[bp-5], its race
                        "a804" "740a"           # test al,4 / jz 8485Fh
                        "80f909" "740f" "80f90b" "740a"  # cmp cl,9 / je 84869h / cmp cl,11 / je 84869h
                        "f6c404" "740a"         # 8485Fh: test ah,4 / jz 8486Eh
                        "80f909" "7405"         # cmp cl,9 / je 8486Eh
                        "e9f6fc" "9090")),      # 84869h: jmp 84562h (immune)
    # ... and Hold Undead leaves an undead of more levels than the cast's immune (the immunity routine's
    # common way out, 84A65h: "mov ax,si / cmp ax,0FCh"; SL's 7A345h)
    Patch("hold_undead_level", 0x84A65, bytes.fromhex("8bc63dfc00"), _site(14, 5)),
    # ... and Turn Undead AD&D's way: the turning of one undead (97C50h, SL's 7ADB7h) where it reads the
    # undead's hit dice, "mov al,[es:bx+1Eh]" (97C9Ch; SL's 7AE01h): DSCLOG2's TU_SITE, which sends the
    # routine on to its destroy, its failure or its end
    Patch("turn_undead_manual", 0x97C9C, bytes.fromhex("268a471e"), _site(15, 4)),
    # Spells that roll to hit (SL's spell_to_hit, always on): the immunity routine's "not immune" answer
    # (84AAFh, "xor ax,ax / pop di"; the sequel has no always-hit stub to answer instead), DSCLOG2's
    # TH_SITE: the missile and hostile touch spells' attack roll, a miss answering immune
    Patch("spell_hit", 0x84AAF, bytes.fromhex("33c05f"), _site(16, 3)),
    # ... and the routine's "immune" answer (7F362h, "mov ax,1 / jmp 7F8B1h") jumped to that "pop di",
    # the third byte of the site: the site number 10h, so "adc [bp-37h],bl", then the "retf" took DI:SI
    # for the return address, and the game quit with "Illegal Op (gpl=49)" when a spell met an immune
    # target (Ester's Charm Mammal in Tyr's ambush: playtest/logs/2026-11-25-ravager-illegal-op.md). Sent
    # instead to the same "pop di / pop si / leave / retf" at 7F2FEh, in the same overlay
    Patch("spell_hit_immune", 0x84565, bytes.fromhex("e94905"), bytes.fromhex("e996ff")),
    # Resting as in AD&D (SL's rest_hp; RULE_REST, always on): the rest's HP restore (8CF79h, "mov
    # [es:bx],ax", SL's 808AFh): DSCLOG2's REST_HP, a night's natural healing, 3 + CON's bonus
    Patch("rest_hp", 0x8CF79, bytes.fromhex("268907"), _site(17, 3)),
    # ... and the party's priests spending their spells left on the party first (SL's rest_spells): the
    # rest's first move (8CA82h, "mov word [bp-6],0", SL's 80675h), DSCLOG2's REST_PRE
    Patch("rest_spells", 0x8CA82, bytes.fromhex("c746fa0000"), _site(18, 5)),
    # the druid's Shapeshift (shapeshift.py): Shattered Lands' five, and the power a natural attack casts on a hit
    Patch("shape_over", 0x5B0AD, bytes.fromhex("be0f27"), _site(102, 3)),
    Patch("shape_leave", 0x70F6A, bytes.fromhex("c646fe00c646fd00"), _site(102, 3) + bytes.fromhex("c746fd0000")),
    Patch("shape_hit_use", 0x97384, bytes.fromhex("2680bfb20000"), _site(134, 6)),
    Patch("shape_hit_bar", 0x5A150, bytes.fromhex("2680bfb20000"), _site(134, 6)),
    Patch("shape_item", 0x999B4, bytes.fromhex("26837f1000"), _site(135, 5)),
    Patch("shape_put", 0x77647, bytes.fromhex("26837f0e00"), _site(136, 5)),
    Patch("shape_kreen", 0x652A4, bytes.fromhex("26807f1208"), _site(138, 5)),
    Patch("shape_blast", 0x7CF70, bytes.fromhex("8bc833d2"), _site(139, 4)),
    # A resistance class for a druid in a mastyrial's shape (shapeshift.CRUSHING_CLASS), as the game's own mastyrials have it in
    # Shattered Lands: crushing weapons do nothing to it, magic ones neither. Class 8, which no creature has, took nothing from any
    # plain weapon. Its 4000h is a bit only Prismatic Sphere's class has beside it: the routine (85052h), which has the class's word at
    # BX, takes the bit for "whatever the weapon's magic" (850B5h, where it only works BX out again), and goes on to its compare of the
    # two's magic (850CBh) without it. Class 16, all bits, goes without it: as it was. What doesn't crush meets no bit of class 8
    Patch("mastyrial_class", 0x4F598, bytes.fromhex("3800"), bytes.fromhex("0840")),
    # (mov ax,[bx+2588h] / mov dx,[bp+0Ch] / not dx / and ax,dx / test ah,40h / jnz 850FEh / jmp 850CBh: a hit of every kind at once, FFFFh, gets through)
    Patch("resist_class_magic", 0x850B5, bytes.fromhex("8b46fe6bc0318b1ec91903d8268a470fb400"),
          bytes.fromhex("8b8788258b560cf7d223c2f6c4407539eb04")),
    Patch("resist_class_16", 0x4F5A8, bytes.fromhex("ffff"), bytes.fromhex("ffbf")),
    Patch("shape_poison", 0x873A7, bytes.fromhex("8bf081fe1f01"), _site(137, 6)),
    # The party's way to another area, the region set (71043h, "mov ax,[bp+6] / mov [140Ch],ax", SL's 69588h): the
    # hours between the two on the game's clock (DSCLOG2's TRIP_FAR, RULE_TRAVEL)
    Patch("trip", 0x71043, bytes.fromhex("8b4606a30c14"), _site(132, 6)),
    # A fire ring looked at (SL's fire_ring): its rest made "run script 3880 from its start", the Loader's menu
    # (camp.py: the rest, or only a wait); the call stays where it was
    Patch("fire_ring", 0x69514, bytes.fromhex("66680800fe7f6a009a2000600683c406"),
          bytes.fromhex("906a016a0068280f9a0c00300083c406")),
    # Class restrictions (SL's PROBE_CAN_USE, PROBE_BELT's and THIEF_REAR's THIEF_HEAVY; RULE_RESTRICT,
    # always on): the end of "may this character equip it" (775FDh, "mov [bp-1],al", SL's 6EF34h),
    # DSCLOG2's CU_SITE (the classes' limits); the thief skill routine's end (8C7C5h, "mov ax,si / pop di",
    # SL's 803B2h), BELT_SITE (no skills in armour that isn't light); the backstab is taken back at the
    # "stealth" patch's MISSILE_REAR (THIEF_REAR)
    Patch("class_can_use", 0x775FD, bytes.fromhex("8846ff"), _site(19, 3)),
    # ... and its thri-kreen's rule (77569h, "cmp byte [es:bx+12h],8 / jnz 775DDh", SL's 6EEAEh: a thri-kreen
    # only what is held or worn in a hand or at the neck), DSCLOG2's KREEN_RACE: the Chitinward (KREEN_OWN on)
    # past it, a thri-kreen's own armour, which CU_SITE refuses to anyone else
    Patch("kreen_race", 0x77569, bytes.fromhex("26807f1208756d"), _site(126, 7)),
    # "add sp,8" after each call of the map's walls and things (21BA:000E, Shattered Lands' 1DBD:0002): the
    # part just drawn put through the hour's colours (DSCLOG2's NIGHT_SITE, DSCLOG's NIGHT_PASS; nighttint.py)
    *(Patch(f"night_pass_{n}", at, bytes.fromhex("83c408"), _site(128, 3))
      for n, at in enumerate((0x2194F, 0x28346, 0x286D6, 0x2BC97, 0x2BD25, 0x2BDD8))),
    Patch("thief_skill_armour", 0x8C7C5, bytes.fromhex("8bc65f"), _site(20, 3)),
    # ... whose "jmp 875C7h" (874C3h in the image) to that "pop di" landed on the site number 14h, so
    # the skill came back about 5Eh where the game's answer was 0: sent to the same "pop di / pop si /
    # leave / retf" at 87443h
    Patch("thief_skill_armour_out", 0x8C6C3, bytes.fromhex("e90101"), bytes.fromhex("e97dff")),
    # ... and a multiclass preserver casting preserver spells in armour (SL's PROBE_NO_CAST): the "yes" of the casting case
    # (84F6Eh, "mov ax,1") of the sequel's "can this creature do it" (84E94h), DSCLOG2's CAST_ARMOUR
    Patch("cast_armour", 0x84F6E, bytes.fromhex("b80100"), _site(21, 3)),
    *ARMOUR_CASTS,
    # Items saving against acid (SL's item_weapon, item_skip, item_armour; always on, game.RULES_ALWAYS):
    # DSCLOG2's ITEM SAVES, the game's acid and corroding touch on the first melee weapon (7CEC0h) and
    # worn armour (7D02Ah) needing the easier of its number and AD&D's for the item's material
    Patch("item_weapon", 0x7CF22, bytes.fromhex("ba08002b56fe"), _site(22, 6)),
    Patch("item_skip", 0x7D0AA, bytes.fromhex("837efe00"), _site(23, 4)),
    Patch("item_armour", 0x7D0BE, bytes.fromhex("ba0a002b56fe"), _site(24, 6)),
    # Multiclass hit points (SL's mc_con, mc_uncon; RULE_MULTI_HP, always on): the most hit points' CON
    # (95208h, "add di,ax / mov ax,di", SL's 87523h) and its reverse (954BDh, "mov dx,[es:bx+8] / sub
    # dx,ax", SL's 877DAh): DSCLOG2's MC_CON and MC_UNCON, CON's bonus on each die, the total shared
    Patch("mc_con", 0x95208, bytes.fromhex("03f88bc7"), _site(25, 4)),
    Patch("mc_uncon", 0x954BD, bytes.fromhex("268b57082bd0"), _site(26, 6)),
    # Creation's scores and hit points as rolled (SL's rl_*; game.RULE_ROLLED): the creation screen's
    # score click (6D1DDh, "mov al,[bp-2]", SL's 655C6h), hit point click (6B7D2h, "add ax,[bp-2]", SL's
    # 63A49h), the die's three loops (6D55Ah, 6D593h, 6D5CCh, "mov es:[bx+19h],al", SL's 65944h...),
    # CON's case (6B6CFh, "les bx,[1429h]", SL's 63946h) and the scores' redraw (6CD98h, "add sp,4", SL's
    # 65185h): DSCLOG2's RL_SCORE, RL_HP, RL_ROLL, RL_CON and RL_SUM; the scores' box (DS:11F4h, SL's
    # F62h) a line taller and wider for SUM (SL's rl_sum_box)
    Patch("rl_score", 0x6D1DD, bytes.fromhex("8a46fe"), _site(27, 3)),
    Patch("rl_hp", 0x6B7D2, bytes.fromhex("0346fe"), _site(28, 3)),
    Patch("rl_roll_4", 0x6D55A, bytes.fromhex("26884719"), _site(29, 4)),
    # The creation screen starts with nothing chosen (SL's cr_blank_*, cr_roll_any, cr_ready; Daaki,
    # 2026-12-06): no class at the screen's opening and a new race or sex ("push 3" before the call to
    # 6BA1Eh, SL's 63C95h: 6DD06h, 6B18Ah), no discipline then (DS:42C0h, SL's 4980h: 6D8DAh, 6B140h) nor
    # at a psionicist taken back (6B352h), no sphere at a cleric, druid or ranger (DS:42C2h: 6B272h, 6B2B1h,
    # 6B2F0h); the die rolls the six with no class (its classes' mask counted into [BP-2], free till
    # 6D5E6h, and the one-class loop run with it); and DONE (4B68h, the click routine's table at 6DFCBh in
    # the overlay from 6D090h) goes to CR_READY, in the room of the die's other two loops (their far
    # calls' bytes kept), then to DONE's code (6DF05h) or the routine's end (6DF97h). DSCLOG2 puts no kit (and
    # NEW_SHEET leaves it open on the party's sheet but at DONE's copy).
    Patch("cr_blank_open_disc", 0x6D8DA, bytes.fromhex("c706c0428000"), bytes.fromhex("c706c0420000")),
    Patch("cr_blank_race_disc", 0x6B140, bytes.fromhex("c706c0428000"), bytes.fromhex("c706c0420000")),
    Patch("cr_blank_open_class", 0x6DD06, bytes.fromhex("6a03"), bytes.fromhex("6a00")),
    Patch("cr_blank_race_class", 0x6B18A, bytes.fromhex("6a03"), bytes.fromhex("6a00")),
    Patch("cr_blank_cleric_sphere", 0x6B272, bytes.fromhex("c706c2428000"), bytes.fromhex("c706c2420000")),
    Patch("cr_blank_ranger_sphere", 0x6B2B1, bytes.fromhex("c706c2428000"), bytes.fromhex("c706c2420000")),
    Patch("cr_blank_druid_sphere", 0x6B2F0, bytes.fromhex("c706c2428000"), bytes.fromhex("c706c2420000")),
    # (a psionicist taken back, SL's cr_blank_psi_disc: DS:42C0h 0, the disciplines' window, DS:1134h, cleared by
    # 6BD0Ch, then the spheres, 6BE6Bh, or the disciplines, 6BF3Fh; it ends before the old loop's far calls, 6B3B3h)
    Patch("cr_blank_psi_disc", 0x6B352, bytes.fromhex(
        "b88000a3c042a3ee4268d20766ff363114900ee8d60a83c4060ac0751468d30766ff363114900ee8c20a83c4"
        "060ac07408900ee8e30ae99200900ee8af0bc706ee428000bef60733ffeb64a1ee428506c0427551"), bytes.fromhex(
        "c706c042000066833e34110074126668f607f80766ff3634110ee89d0983c40868d20766ff3631140ee8c00a"
        "83c40608c0751a68d30766ff3631140ee8ad0a83c40608c075070ee8a30be97e000ee8c80ae97700")),
    Patch("cr_roll_any", 0x6D51B, bytes.fromhex("3d0400740d3d060074413d07007475e9a90033f66a01"),
          bytes.fromhex("33f633d2d1e813d60bc075f88956fe90909090ff76fe")),
    Patch("cr_roll_any_loop", 0x6D562, bytes.fromhex("7ccb"), bytes.fromhex("7cca")),
    Patch("cr_ready", 0x6D566, bytes.fromhex(
        "33f66a02c41e2d1403de268a4719508a46065056c41e2914268a471bb400509abb00b80583c40ac41e2d1403"
        "de268847194683fe067ccbeb3733f66a03c41e2d1403de268a4719508a46065056c41e2914268a471bb40050"
        "9abb00b80583c40ac41e2d1403de268847194683fe067ccb"), bytes.fromhex(
        "c41e291426807f1b007430833ec042007429833ec24200751feb09909090909abb00b805b90300268a471bfe"
        "c83c01760a3c06740643e2efe96409e9f309ff36c242833e2e11ff7406c706c2420000e9dd18909090909090"
        "9abb00b805833e2e11ff7505a3c24230c9880eee42e92519")),
    Patch("cr_ready_done", 0x6E021, bytes.fromhex("750e"), bytes.fromhex("d604")),
    # ... out of use for a ranger without a sphere too (SL's cr_done_ranger)
    Patch("cr_done_ranger", 0x6E042, bytes.fromhex(
        "c41e291403d826807f1b01740d8b1e291403d826807f1b02750bb201833ec242007502b100"), bytes.fromhex(
        "c41e291403d8268a5f1b80fb077407fecb80fb02730fb201833ec242007502b10090909090")),
    # ... and once DONE has begun, a click is no button's of the screen under its windows (SL's cr_done_*: over the die it rolled
    # the finished character again). DONE's start (6E0B8h) marks it in DS:0046h in place of its FFh to DS:1C96h (the colour
    # behind the hit points' letters, FFh from the start), and the screen's own handler (6DE37h) takes no click and no key then.
    # DONE's end takes the mark back (SL's cr_done_over).
    Patch("cr_done_begun", 0x6E0C8, bytes.fromhex("c606961cff"), bytes.fromhex("c6064600fe")),
    Patch("cr_done_clicks", 0x6DE3D, bytes.fromhex("8b46063d0100740d3d020074353d0600740ee94501c606621400b8ffffe95a01"),
          bytes.fromhex("8b4606487509a2621448a24600c9cb803e4600fe0f8460014874272c04750990")),
    Patch("cr_done_over", 0x6E1F1, bytes.fromhex("83c40666c706341100000000"), bytes.fromhex("6633c066a33411a246009090")),
    Patch("cr_done_over_stack", 0x6E209, bytes.fromhex("83c406"), bytes.fromhex("83c40c")),
    # ... and closes the board itself, the first of the list of windows (far DS:A105h), not DS:1431h's (SL's cr_done_board)
    Patch("cr_done_board", 0x6E217, bytes.fromhex("66ff363114"), bytes.fromhex("66ff3605a1")),
    # The next new character's sheet without the last one's new spells (SL's cr_blank_new_spells; +3Fh here), and an
    # Elementalist's second sphere not counted as its first (SL's cr_marked_*; 6BC81h, the sheet at DS:1429h).
    Patch("cr_blank_new_spells", 0x6D8AE, bytes.fromhex(
        "26c647120126c647130126c74708000026c64714056626c7070000000026c6471b0026c6471c0026c6471d00"), bytes.fromhex(
        "26c74712010126c74708000026c64714056626c7070000000026c7471b000026c6471d0026c6473f00909090")),
    # The new character's creature without its slot's last status (SL's cr_new_alive; +14h here, CHOOSE A SPELL none from 7 up).
    Patch("cr_new_alive", 0x6D91A, bytes.fromhex("26c747080f2726c7470a0f2726c7470c0f27"),
          bytes.fromhex("578d7f08b80f27ababab5f26c64714009090")),
    Patch("cr_marked_first", 0x6BC94, bytes.fromhex(
        "c706ee428000c706ec4200008b760aeb30168d46fe50660fb7c6665066ff7606"), bytes.fromhex(
        "6a006800018b760a4e9090909046d17ef8168d46fe50660fb7c6665066ff7606")),
    Patch("cr_marked_second", 0x6BCB9, bytes.fromhex(
        "83c40c837efe02750aa1ec420b06ee42a3ec42a1ee42d1f8a3ee42468b460c403bc677c8a1ec42"), bytes.fromhex(
        "83c40c837efe027516c41e29148bc62cf92632473fa80774068b46f80946fa3b760c72c4585890")),
    # The powers a new character is given (selector 360h's table: five for each discipline, twenty for a psionicist; 30, Mind Blank,
    # everyone's): the game gives psychokinesis Detonate (0) unasked and one pick fewer, psychometabolism Detonate in Mind
    # Blank's place, and a psionicist Detonate three times over (2026-12-27). Project Force (2) is one of the picks for the first and the
    # last, Mind Blank stands in the second's row, and the psionicist's two repeats are none: 4, 4 and 17 picks, Detonate among
    # those on offer to whoever has psychokinesis (detonate_listed).
    Patch("psi_table", 0x436F6, bytes.fromhex(
        "000103051e" "080a0b1200" "171619" "1f1e" "0001040507080b0d0e101718191b1f1e20210000"), bytes.fromhex(
        "020103051e" "080a0b121e" "171619" "1f1e" "0201040507080b0d0e101718191b1f1e2021ffff")),
    # ... and the hit points' routine (6D1EDh: a click on a class, the die) works its rolls out on the party's
    # sheet and copies it back (6EE5Eh, which EDIT uses to load a member too), working the sphere chosen out
    # again from the class there: none chosen came back as the first (AIR). For a new character (DS:112Eh
    # FFFFh) the sphere marked is kept: "mov word [42C2h],0" (6EE8Fh) and "mov word [42EEh],80h" after the
    # classes' loop (6EEF5h) go to two pieces of CR_READY's room (the mask pushed, then put back; EDIT's
    # still worked out as the game does).
    # And no marks from the last party's disciplines after RESTART (SL's: the search starts from 0 for a new character).
    Patch("cr_keep_sphere", 0x6EE8F, bytes.fromhex("c706c2420000"), bytes.fromhex("e912e7909090")),
    Patch("cr_keep_sphere_back", 0x6EEF5, bytes.fromhex("c706ee428000"), bytes.fromhex("58b180e9c8e6")),
    Patch("rl_con", 0x6B6CF, bytes.fromhex("c41e2914"), _site(30, 4)),
    Patch("rl_sum", 0x6CD98, bytes.fromhex("83c404"), _site(31, 3)),
    # ... and every try's 4d4 for the dice log (SL's rl_try, whatever the rule): DSCLOG2's RL_TRY (site 81) at the
    # ability's roll's "add ax,[42DAh]" (6C585h, SL's "add ax,[499Ah]" at 6498Bh), into its header's RL_TRIES
    Patch("rl_try", 0x6C585, bytes.fromhex("0306da42"), _site(81, 4)),
    Patch("rl_sum_box", DS_FILE + 0x11F8, struct.pack("<hh", 48, 178), struct.pack("<hh", 77, 185)),
    # STORE and RECALL (SL's roll_store, PROBE_RS_CLICK; rollstore.rav_chunks puts the buttons in the window):
    # the click routine's "mov cx,16h" as it looks the button up (6DE85h, SL's 6625Dh), DSCLOG2's RS_CLICK
    Patch("roll_store", 0x6DE85, bytes.fromhex("b91600"), _site(83, 3)),
    # Fuller starting gear (SL's GEAR_DUE and GEAR_HOLD at its cr_weapons' place): DONE's "pop cx / push si /
    # nop" between the game's gear for the new character and its roster write (6E2F2h, SL's 666DFh),
    # DSCLOG2's GEAR_DONE, which waits there for the Loader's gear (startgear.py)
    Patch("gear_done", 0x6E2F2, bytes.fromhex("595690"), _site(85, 3)),
    # AD&D's class tables (SL's xp_level_up, xp_view, priest_thac0, adnd_slots; game.RULE_ADND_TABLES,
    # always on): the eight reads of the XP table ("add sp,6 / imul eax,eax,64h", SL's "imul" at 87BBBh
    # and 67D41h), the THAC0 routine's group step (95391h, "mov [bp-2],ax", SL's 876ABh) and the slot
    # routine's call (62893h, "nop / push cs / call 2A10h", SL's 5E240h): DSCLOG2's XP_NEED, PRIEST_THAC0
    # and ADND_SLOTS, AD&D's tables to 20th level and the owner's to 30th (tables.RAV_*; XP_NEED answers
    # RAV_XP's past the game's 20 entries)
    *(Patch("xp_need_%x" % at, at - 3, bytes.fromhex("83c406666bc064"), _site(32, 7))
      for at in XP_READS),
    # SL's dual_gear, by GEAR_DONE (site 85, whose place no other number is left for): DUAL's routine keeps the
    # number of the character on show, [112Eh], in SI over its call that gives the new gear, not in its frame, and
    # the POP after the site takes it back from where GEAR_DONE puts SI
    # SL's dual_spells, by CR_PICKS (site 87, whose place no other number is left for): DUAL to preserver knew the
    # game's four first spells (94AB3h). They are set as before, then CR_PICKS takes them back and has as many
    # picked on CHOOSE A SPELL, a Scholar one more, as for a new preserver: a frame like the creation routine's, the
    # member its argument ([BP+6]) and [BP-5] "spells given", with [112Eh] -1 (a new member) while the site runs
    Patch("dual_spells", 0x94ABD, bytes.fromhex(
        "26808f9c03808bde6bdb0fb820038ec026808f9d03018bde6bdb0f8ec026808f9d03028bde6bdb0f8ec026808f9d0308"),
        bytes.fromhex("26818f9c03800b"          # or word [es:bx+39Ch],0B80h (the four's bits)
                      "566a0090"                # push si / push 0 / nop (the member, the frame's way back)
                      "b82003"                  # (the game's "mov ax,320h", kept: the overlay manager fills it in)
                      "6a00558bec"              # push 0 / push bp / mov bp,sp
                      "ff362e116affc7062e11ffff"  # push [112Eh] / push -1 / mov word [112Eh],-1
                      "6aff")                   # push -1
        + _site(87, 4) + bytes.fromhex("83c4048f062e115d83c406")),  # add sp,4 / pop [112Eh] / pop bp / add sp,6
    Patch("dual_gear_member", 0x94AED, bytes.fromhex("a12e118946fc89362e1156"), bytes.fromhex("5687362e11") + b"\x90" * 6),
    Patch("dual_gear", 0x94AFD, bytes.fromhex("598b46fca32e11"), _site(85, 3) + bytes.fromhex("8f062e11")),
    Patch("dual_saves_sleep", 0x954DD, bytes.fromhex("6a01"), bytes.fromhex("6a00")),  # (SL's)
    Patch("priest_thac0", 0x95391, bytes.fromhex("8946fe"), _site(33, 3)),
    # A kit's THAC0 (SL's PROBE_THAC0, kits.thac0): the THAC0 routine's end, "mov ax,14h / sub ax,si" (953A1h,
    # SL's 876BBh): DSCLOG2's SCHOLAR_THAC0 (site 248), a Scholar's 1 worse.
    Patch("scholar_thac0", 0x953A1, bytes.fromhex("b814002bc6"), _site(248, 5)),
    # The level cap by XP (SL's level_up_cap, xp_view_cap, xp_next, thief_hd_*; game.RULE_LEVEL_10, always on,
    # with RAV_XP_CAP): the level up's "cmp byte es:[bx+1Eh],0Fh" (959A5h) and View Character's (6FB51h),
    # DSCLOG2's LV_UP and LV_VIEW (sites 110, 111: LEVEL_ROOM's share in place of the game's 15th); the level
    # up's hold on XP ("add ax,3", 958BDh), LV_CLAMP (112: none past RAV_XP's 30 entries); View
    # Character's ")" ("push 1386h", 6FC08h), XP_SUFFIX (117: the class the next XP is for); and a thief's
    # d6 to 10th (the hit die's "mov al,es:[bx+1]", 94FECh, and the most hit points' "cmp al,es:[bx+1]",
    # 95460h, and its "mov", 95471h: HD_ROLL, HD_CON, HD_CLAMP, 113-115; the psionicist's stays 9th)
    Patch("level_cap_up", 0x959A5, bytes.fromhex("26807f1e0f"), _site(110, 5)),
    Patch("level_cap_view", 0x6FB51, bytes.fromhex("26807f1e0f"), _site(111, 5)),
    Patch("level_clamp", 0x958BD, bytes.fromhex("050300"), _site(112, 3)),
    Patch("xp_suffix", 0x6FC08, bytes.fromhex("688613"), _site(117, 3)),
    # (the level up's message's "th", "mov ax,2B7Eh" at 959D3h: LV_ORDINAL, 118, "21st" past 20th)
    Patch("level_ordinal", 0x959D3, bytes.fromhex("b87e2b"), _site(118, 3)),
    Patch("thief_hd_roll", 0x94FEC, bytes.fromhex("268a870100"), _site(113, 5)),
    Patch("thief_hd_con", 0x95460, bytes.fromhex("263a870100"), _site(114, 5)),
    Patch("thief_hd_clamp", 0x95471, bytes.fromhex("268a870100"), _site(115, 5)),
    # ... and the saves as in AD&D (game.RULE_ADND_TABLES): the save routine's "mov al,es:[bx+6Ch]" (955DFh),
    # a group's 1st-level save, DSCLOG2's SAVE_BASE (116: the Player's Handbook's table, tables.rav_saves;
    # a psionicist's Dark Sun's table; the game's own held every save at its table's last, a warrior at
    # 11/11/11/13/11 from 10th, and a psionicist saved as a thief; dos/save_bands.inc, SL's the same)
    Patch("save_table", 0x955DF, bytes.fromhex("268a876c00"), _site(116, 5)),
    Patch("adnd_slots", 0x62893, bytes.fromhex("900ee87801"), _site(34, 5)),
    # Dragon Kings' 10th spell level (the owner's, 2026-12-17: a wizard's 10th, a cleric's 8th to 10th, from
    # 20th; DSCLOG2's RAV_SLOTS): the rest's refill of each member's slots left (693A2h: wizard at DS:446Ah,
    # priest at DS:4475h + the level - 1, 22h a member) runs to the 9th, "cmp word [bp-2],9" (693F3h): made
    # the 10th's (the wizards' +9 and the priests' +14h, bytes no code reads else)
    Patch("slots_tenth", 0x693F3, bytes.fromhex("837efe09"), bytes.fromhex("837efe0a")),
    # ... and Reverse Winds (231, 8th; the owner's, 2026-12-17, as the Priest's Spell Compendium's note: "granted to
    # elementals") for every elemental cleric: its sphere byte (SPHERES_FILE + 231) air (1) made all four (0Fh);
    # Disruption and Insect Host stay the air clerics' (Insect Host's note: "granted to air elementals")
    Patch("winds_every_element", 0x41F1 * 16 + 0x5200 + 0x7D3 + 231, b"\x01", b"\x0f"),
    # CON as in AD&D (SL's regen_rate, con_save; game.RULE_CON): regeneration's rate (26599h, "mov dx,cx /
    # imul dx,dx,31h" after its "div ebx", SL's 228BFh) and CON's save adjustment (1D36Bh, "mov bx,ax /
    # mov al,[bx+880h]", SL's 5EAA1h): DSCLOG2's REGEN_SITE and CON_SAVE
    Patch("regen_rate", 0x26599, bytes.fromhex("8bd16bd231"), _site(35, 5)),
    gamepatch.regen_dead(wake=True),
    # ... the new HP against the most with their signs, as SL has it: "jbe" took a dying member's -3 for 65533, more than the
    # most, and set them to full HP
    Patch("regen_signed", 0x265D4, b"\x76\x1d", b"\x7e\x1d"),
    Patch("con_save", 0x1D36B, bytes.fromhex("8bd88a878008"), _site(36, 6)),
    # Dark Sun's racial bonus on a save (SL's race_save): the save modifiers' (83A56h) and the poison
    # check's (8E067h), each up to its CON adjustment's push (DSCLOG2's RACE_SAVE and RACE_POISON)
    Patch("race_save", 0x83A56, bytes.fromhex("837e1201752dc45ef226807f1202740726807f12067513c45ef6268a471b"
                                             "b400d1e0bb070099f7fb03f8"), _site(177, 42)),
    Patch("race_poison", 0x8E067, bytes.fromhex("837e0c01752dc45ef826807f1202740726807f12067513c45efc268a471b"
                                               "b400d1e0bb070099f7fb03f0"), _site(178, 42)),
    # Dual-classing as the manual has it (SL's dual_*; game.RULE_DUAL_CLASS, always on): the level DUAL
    # needs on the two portrait menus (7926Ch, 7948Bh) and in the DUAL window (94BCCh), "cmp byte
    # [es:bx+1Eh],2" (SL's 70CE4h, 70F03h, 86F58h), and the old and new class's prime requisite (94B70h,
    # 94BA5h, "cmp byte [es:bx+19h],0Fh" and "...,11h", SL's 86EFCh, 86F31h): DSCLOG2's DUAL_LEVEL and
    # DUAL_PRIMES
    Patch("dual_level_menu", 0x7926C, bytes.fromhex("26807f1e02"), _site(37, 5)),
    Patch("dual_level_view", 0x7948B, bytes.fromhex("26807f1e02"), _site(37, 5)),
    Patch("dual_level_window", 0x94BCC, bytes.fromhex("26807f1e02"), _site(37, 5)),
    Patch("dual_old_prime", 0x94B70, bytes.fromhex("26807f190f"), _site(38, 5)),
    Patch("dual_new_prime", 0x94BA5, bytes.fromhex("26807f1911"), _site(39, 5)),
    Patch("enlarge_roll", 0x5D0C8, bytes.fromhex("837e1601"), gamepatch._interrupt(VEC_ENL_ROLL, 4)),
    Patch("enlarge_dice", 0x863E7, bytes.fromhex("6bc00a660fbfc06683c064660fbfd6660fafc266bb64000000669966f7fb8bf0"),
          gamepatch._interrupt(VEC_ENL_SITE, 32)),
    Patch("held_hit", 0x5D088, bytes.fromhex("837efa14"), gamepatch._interrupt(VEC_HELD_HIT, 4)),
    Patch("held_damage", 0x5D1B7, bytes.fromhex("8b46fcd1e0"), gamepatch._interrupt(VEC_HELD_DAMAGE, 5)),
    # AD&D's two weapons (SL's two_weapons and PROBE_ATTACKS' off hand; always on, game.RULES_ALWAYS):
    # DSCLOG2's PROBE_TWO at the two-weapon to-hit adjustment (5DE7Ch, SL's 59634h: "neg ax / mov dx,ax /
    # or dx,dx / jge +2 / xor dx,dx"), -2 in the right hand and -4 in the left; OFF_HAND where the attack
    # stores its attacks a round (5CEE8h, SL's 58892h: "mov ah,0 / mov [bp-0Ah],ax"), one in the off hand.
    Patch("two_weapons", 0x5DE7C, bytes.fromhex("f7d88bd00bd27d0233d2"), gamepatch._interrupt(VEC_TWO, 10)),
    # ... and a ranger's ease only in light armour (SL's RG_TWO): DSCLOG2's site 78 at the routine's test for
    # a ranger (5DE67h, SL's 5961Fh: "test word es:[bx+10h],200h"), on to PROBE_TWO's penalty in armour not light
    Patch("ranger_two", 0x5DE67, bytes.fromhex("26f747100002"), _site(78, 6)),
    Patch("off_hand", 0x5CEE8, bytes.fromhex("b4008946f6"), gamepatch._interrupt(VEC_OFF_HAND, 5)),
    # Psionic Blast's imagined wounds (SL's psionic_blast and blast_knockout, PROBE_WORN's; always on, a game
    # bug fixed): DSCLOG2's BLAST_LOSS (site 79) where the effect routine's blast case keeps the loss
    # ("mov [bp-16h],dx", 6662Dh: SL's "or byte [si],1" at 79707h has no likeness here, its tail shared), into
    # BLAST_HP for psiblast.py to give back as the fight ends; BLAST_KO (site 80) before the damage routine's
    # death test ("add ax,0Ah", 5CC51h: SL's "cmp ax,dx" at 5860Bh, 5CC54h here), a knock-out while it is owed
    Patch("psionic_blast", 0x6662D, bytes.fromhex("8956ea"), _site(79, 3)),
    Patch("blast_knockout", 0x5CC51, bytes.fromhex("050a00"), _site(80, 3)),
    # Raise Dead's d100 (667C1h) had to be under its chance, one short of it ("cmp ax,dx / jl"): the chance itself
    # lives too (jle; deathrules.py)
    Patch("raise_dead_roll", 0x667DB, bytes.fromhex("3bc27c03"), bytes.fromhex("3bc27e03")),
    # Weapon specialization (SL's PROBE_ATTACKS and PROBE_SPEC_DAMAGE, game.RULE_SPECIALIZE, always on;
    # the transferred party's specs at the sheet's +42h..+44h): OFF_HAND above makes the attacks a round
    # and the THAC0 the skill's (DSCLOG2's SPEC_ATTACKS), and DSCLOG2's SPEC_DAMAGE (site 51) adds its
    # damage where the attack adds the strength bonus to the weapon's ("add [bp-14h],ax", 5CF6Dh, SL's 588F2h)
    Patch("spec_damage", 0x5CF6D, bytes.fromhex("0146ec"), _site(51, 3)),
    # Kits (SL's RULE_KITS, the transferred party's kits at the sheet's +3Dh): DSCLOG2's KIT_INIT (site 60)
    # at "add dx,14h" where a combatant's initiative for the round is made (5B7E9h, SL's PROBE_INIT site
    # 5750Eh: SI the creature); the rest of the kits' rules at the sites above (DSCLOG2's KITS)
    Patch("kit_initiative", 0x5B7E9, bytes.fromhex("83c214"), _site(60, 3)),
    # ... and KIT_RANGER_CAST (site 61) at the caster level routine's "sub dx,7" for a ranger class (97E00h,
    # SL's PROBE_RANGER_CAST at 81B6Ah): a Seeker's 5, a Justifier's 9 (RANGER_LEVEL has them for a spell's
    # duration and damage)
    Patch("kit_ranger_cast", 0x97E00, bytes.fromhex("83ea07"), _site(61, 3)),
    # ... and the creation panel's KIT pages (SL's PROBE_WP_* and PROBE_RACE_PANEL: kitpages.rav_chunks' windows
    # in the Loader's RESOURC2.GFF): DSCLOG2's KIT PAGE, sites 62-69. The creation overlay is SL's code at the
    # sequel's offsets (SL's in brackets): the disciplines' and spheres' windows opened ("push 4C30h", "push
    # 4C31h": 6FA45h, 6BEC2h [67BFBh, 6413Bh]), their clicks ("mov bx,[bp+8]": 6C096h, 6C036h [64311h,
    # 642B0h]), the spheres' window asked for ("cmp ax,8": 6B10Ah [6337Ah]), the routine after each click
    # ("mov cl,1 / les bx,[1429h]": 6E026h [66406h, "mov cx,1"]), a new race ("add sp,6": 6B191h [63403h]),
    # the screen opening ("mov byte [1C96h],0FFh": 6D891h [65C68h, CR_OPEN's])
    Patch("kp_disc_win", 0x6FA45, bytes.fromhex("68304c"), _site(62, 3)),
    Patch("kp_sphere_win", 0x6BEC2, bytes.fromhex("68314c"), _site(63, 3)),
    Patch("kp_disc_click", 0x6C096, bytes.fromhex("8b5e08"), _site(64, 3)),
    Patch("kp_sphere_click", 0x6C036, bytes.fromhex("8b5e08"), _site(65, 3)),
    Patch("kp_shown", 0x6B10A, bytes.fromhex("3d0800"), _site(66, 3)),
    Patch("kp_class", 0x6E026, bytes.fromhex("b101c41e2914"), _site(67, 6)),
    Patch("kp_race", 0x6B191, bytes.fromhex("83c406"), _site(68, 3)),
    Patch("kp_open", 0x6D891, bytes.fromhex("c606961cff"), _site(69, 5)),
    # ... and after DUAL (SL's PROBE_DUAL_KIT at 86D90h): DSCLOG2's DUAL_KIT (site 76) at "cmp word [bp+8],0Ch"
    # (94A57h) in the routine that changes a human's class (9493Ch), the new class's kit asked on the game's
    # three-choice menu
    Patch("dual_kit", 0x94A57, bytes.fromhex("837e080c"), _site(76, 4)),
    # ... the DUAL window greying a class one of the member's kits bars (SL's PROBE_DUAL_BAN at 866FFh): DSCLOG2's
    # DUAL_BAN (site 89) at "or al,al / je" (943D5h) after its class test (94B07h), and the sphere menu after DUAL
    # (SL's PROBE_SPHERE at 86BC3h): DSCLOG2's DUAL_SPHERE (site 103) at "cmp ax,1" (94880h), a Healer's water
    # alone, a sphere a kit bars no change
    Patch("dual_ban", 0x943D5, bytes.fromhex("0ac0740a"), _site(89, 4)),
    Patch("dual_sphere", 0x94880, bytes.fromhex("3d0100"), _site(103, 3)),
    # Preservers' first spells and psionic powers at creation (SL's PROBE_CR_SPELLS, PSI_GRANT, PSI_ASK,
    # PSI_LIST, PSI_CYCLE; always on): DSCLOG2's FIRST SPELLS AND POWERS. The creation screen's DONE (6E0B9h,
    # SL's 6649Ch) gives the powers (6E906h [66CF1h]) and then a preserver's spells (6EA10h [66DF7h], the
    # sequel's own grants, some drawn by rand()): PSI_GRANT (site 88) at the powers' "cmp dx,-1" in both loops
    # (6E9C9h the psionicist's, 6E9F7h the others' [66DDEh]), CR_PICKS (site 87) at the spells' routine's end
    # ("cmp byte [bp-6],0", 6ED55h), which has the given spells and powers picked on the level up's CHOOSE A
    # SPELL (93160h [85560h]) and psionicists' pop-up (93B62h [85EECh]); in the pop-up PSI_COUNT (site 95,
    # "or dx,dx / jz", 93B95h [85F01h]), PSI_LIST (96, "or ax,ax / jz", 93E1Bh [86143h]), PSI_CYCLE (97, "inc
    # byte [bx-6285h]", 93FF1h [8631Ah]), PSI_CLICK (98, "or al,al / jz", 94245h); in CHOOSE A SPELL PICK_TOP
    # (99, "cmp ax,[bp-2]", 93831h: its level button) with PICK_ANY and PICK_PAGE for the levels on offer
    Patch("psi_grant_psionicist", 0x6E9C9, bytes.fromhex("83faff"), _site(88, 3)),
    Patch("psi_grant", 0x6E9F7, bytes.fromhex("83faff"), _site(88, 3)),
    Patch("cr_picks", 0x6ED55, bytes.fromhex("807efa00"), _site(87, 4)),
    Patch("psi_count", 0x93B95, bytes.fromhex("0bd2743a"), _site(95, 4)),
    Patch("psi_list", 0x93E1B, bytes.fromhex("0bc07422"), _site(96, 4)),
    Patch("psi_cycle", 0x93FF1, bytes.fromhex("fe877b9d"), _site(97, 4)),
    Patch("psi_click", 0x94245, bytes.fromhex("0ac07420"), _site(98, 4)),
    Patch("pick_top", 0x93831, bytes.fromhex("3b46fe"), _site(99, 3)),
    # ... and a warrior's weapon specs (SL's CR_WEAPONS, LV_CHECK and PROBE_PK_*; game.RULE_SPECIALIZE): DSCLOG2's
    # WEAPON PICKS. DONE's "push si / nop / push cs" before its call for the game's gear (6E2ECh, just before SL's
    # CR_WEAPONS' place, the screen's windows let go by then), CR_WEAPONS (site 120): the psionicists' pop-up in
    # weapon mode for the specs the new member is due, which shows the weapon window (weaponpages.rav_chunks,
    # RESOURC2.GFF's 3021) through PK_WIN (121, "push 445Dh", 93C94h [85FF4h]), PK_TITLE (122, "push ds / push
    # 2ACCh", 93D63h [860C3h]), PK_FILL (123, "xor di,di / mov si,di", 93DECh [8610Fh]), PK_CLICK (124, "mov
    # ax,[bp+8]", 93FABh [862D4h]) and PK_HOVER (125, "or ax,ax / jnz", 93BBAh [85F44h]); PSI_COUNT the picks left
    Patch("cr_weapons", 0x6E2EC, bytes.fromhex("56900e"), _site(120, 3)),
    # ... and at a level up (site 150, LV_WEAPONS: the level-up routine's "cmp word [bp+8],0Ch", 957BEh, between
    # the preserver's spell pick and the psionicist's power pick, SL's PROBE_LV_PICK's place): the weapon specs
    # due and not yet picked (a gladiator's 3rd to 8th, a fighter's second at 13th: the owner's 2026-11-26)
    Patch("lv_weapons", 0x957BE, bytes.fromhex("837e080c"), _site(150, 4)),
    Patch("pk_win", 0x93C94, bytes.fromhex("685d44"), _site(121, 3)),
    Patch("pk_title", 0x93D63, bytes.fromhex("1e68cc2a"), _site(122, 4)),
    Patch("pk_fill", 0x93DEC, bytes.fromhex("33ff8bf7"), _site(123, 4)),
    Patch("pk_click", 0x93FAB, bytes.fromhex("8b4608"), _site(124, 3)),
    Patch("pk_icon", 0x34389, bytes.fromhex("66268b4768"), _site(176, 5)),
    Patch("pk_hover", 0x93BBA, bytes.fromhex("0bc07515"), _site(125, 4)),
    # A thief's Pick Pockets button (SL's PICK POCKETS: pickpocket.py), DSCLOG2's sites 180-186: in the USE
    # screen's routine showing the Turn Undead button (97AC8h, SL's 89959h), "cmp word [9C1Ch],0" (the
    # element); in the button's handler (9756Eh, SL's 894E2h) "cmp byte [9D76h],0" (pressed) as it is let go
    # of, "mov ax,[9D77h]" once the screen is closed (the menu button's icon), "push dword 132FFFFh" (Turn
    # Undead readied), "push ds / push 2D08h" ("TURN UNDEAD" under the screen, hovered and right-clicked) and
    # "mov ax,[9D77h]" (the right click's description box); at the start of the routine of a click on the
    # map with the pointer for talking (630F0h, SL's 5ECD0h), "mov si,[bp+6]" (the thing clicked on)
    Patch("pp_show", 0x97AF4, bytes.fromhex("833e1c9c00"), _site(180, 5)),
    Patch("pp_click", 0x97623, bytes.fromhex("803e769d00"), _site(181, 5)),
    Patch("pp_turn", 0x97661, bytes.fromhex("26833e190000"), _site(181, 6)),  # (in a fight the button ends the turn: PP_TURN)
    Patch("pp_lit", 0x9767B, bytes.fromhex("a1779d"), _site(182, 3)),
    Patch("pp_arm", 0x97699, bytes.fromhex("6668ffff3201"), _site(183, 6)),
    Patch("pp_text_hover", 0x975CB, bytes.fromhex("1e68082d"), _site(184, 4)),
    Patch("pp_text_info", 0x97702, bytes.fromhex("1e68082d"), _site(184, 4)),
    Patch("pp_info", 0x97716, bytes.fromhex("a1779d"), _site(185, 3)),
    Patch("pp_hand", 0x630F8, bytes.fromhex("8b7606"), _site(186, 3)),
    # A right click on Turn Undead: the button asks the description box (9A94Eh) for 149h + the element, meant to
    # show its icon and SPIN 1000 (9A9D4h) as in Shattered Lands. But every number from 140h up is taken for an
    # item's power before it gets there ("cmp ax,140h / jb", 9A9C5h), so the box said UNKNOWN, and with the
    # mod's new spells it showed theirs (Sunstrike's and its neighbours'). Asked for 8001h + the element, and let
    # through by a signed jump, no spell and no item has its number. SPIN 1000 is ravtexts.TURN_UNDEAD.
    Patch("turn_info_ask", 0x97719, bytes.fromhex("054901"), bytes.fromhex("050180")),
    Patch("turn_info_pass", 0x9A9C8, b"\x72", b"\x7c"),
    Patch("turn_info_icon", 0x9A9E2, bytes.fromhex("81ee4801"), bytes.fromhex("81ee0080")),
    Patch("pp_pointer", 0x20586, bytes.fromhex("bea34a"), _site(127, 3)),
    # ... and a Spellarcher's arrows buttons beside it (SL's PP_EXTRAS: spellarrows.py), in those same sites,
    # with DSCLOG2's site 240 where the USE screen, closing (9654Dh, SL's 884B3h), lets go of Turn Undead's
    # icon, "cmp dword [2B9Ah],0": the arrows buttons' icons let go of too
    Patch("arrows_close", 0x9659E, bytes.fromhex("66833e9a2b00"), _site(240, 6)),
    # ... and the pointer on a button beside it lights that button, not Turn Undead's place: the handler
    # (9756Eh), the pointer coming on (975AEh) and going off (975F3h), draws the lit and the plain frame at
    # "push word [2B9Eh]" (Turn Undead's place, 22h), where its press (9762Dh) draws at the button's own,
    # [BP-2] (its id less 2BCDh: 22h for Turn Undead's, so the game's own button is lit as ever); no helper
    # code, a NOP after the shorter push
    Patch("arrows_lit_on", 0x975B2, bytes.fromhex("ff369e2b"), bytes.fromhex("ff76fe90")),
    Patch("arrows_lit_off", 0x975F7, bytes.fromhex("ff369e2b"), bytes.fromhex("ff76fe90")),
    # ... and the Elementalist's second sphere (SL's EL_SPHERES and PROBE_EL_*): the sequel asks 62B45h
    # (spell, class) whether a class casts a priest spell each time, never with the character, so DSCLOG2's
    # EL_SPHERE (sites 90-92) answers yes for an Elementalist's cleric class and a spell of its second
    # sphere after each of its three callers that know the member: "add sp,4" (the call's words) after the
    # call in 62C00h (the USE screen's spells known, 62CAEh: the member DI), 628AFh (the cast's level,
    # 629BEh) and 97DC5h (the caster level, 97DE1h: both [BP+6]); the "or al,al" after kept.
    Patch("el_sphere_know", 0x62CAE, bytes.fromhex("83c404"), _site(90, 3)),
    Patch("el_sphere_level", 0x629BE, bytes.fromhex("83c404"), _site(91, 3)),
    Patch("el_sphere_cast", 0x97DE1, bytes.fromhex("83c404"), _site(92, 3)),
    # ... and a Shinobi's wizard slots (SL's PROBE_SLOTS: the Seeker's table by thief level): the slot
    # routine (626B7h) asks 62B45h (spell 8, the class) whether a class casts wizard spells before it asks
    # ADND_SLOTS (site 34) its slots; DSCLOG2's SHINOBI_MAGE (site 190) answers yes for a Shinobi's thief
    # class at its "add sp,4" (627D6h, the member SI), the "or al,al" after kept.
    Patch("shinobi_mage", 0x627D6, bytes.fromhex("83c404"), _site(190, 3)),
    # The kits' PSP costs (SL's psp_use, psp_can_use, psp_failed, psp_defence, psp_keep, psp_can_keep;
    # kits.psp_cost): the power routines' cost in DI where a power is used (6178Eh), the powers' table read
    # (3D0h:7E1h, 3 bytes a power) where one is checked (6162Dh) and half taken for one that fails (6183Dh),
    # a defence's cost paid (61FA1h), the cost to keep one up taken (619DCh) and checked (616A8h): DSCLOG2's
    # PSP_USE, PSP_TABLE, PSP_DEFENCE, PSP_KEEP, PSP_KEEP_DX (sites 191-195)
    Patch("psp_use", 0x6178E, bytes.fromhex("0bff7d0233ff"), _site(191, 6)),
    Patch("psp_can_use", 0x6162D, bytes.fromhex("268a87e107"), _site(192, 5)),
    Patch("psp_failed", 0x6183D, bytes.fromhex("268a87e107"), _site(192, 5)),
    # ... and shown under the pointer on the USE screen (SL's psp_hover: DSCLOG2's PSP_HOVER, site 109)
    Patch("psp_hover", 0x97135, bytes.fromhex("268a87e107"), _site(109, 5)),
    Patch("domination_least", 0x4792D, b"\x00", b"\x03"),  # (SL's)
    Patch("mass_domination_least", 0x47930, b"\x00", b"\x03"),
    Patch("psp_defence", 0x61FA1, bytes.fromhex("26294702"), _site(193, 4)),
    # a psionic defence: a party member's best defence mode it knows (or Intellect Fortress lent by a member
    # a square away), at the manual's power score, picked by the game and paid for (DSCLOG2's PSI_DEFEND,
    # site 129; a monster's as the game has it): SL's psionic_defence
    Patch("psionic_defence", 0x61EE0, bytes.fromhex("837e06047c03"), _site(129, 6)),
    Patch("psp_keep", 0x619DC, bytes.fromhex("268a87e207"), _site(194, 5)),
    Patch("psp_can_keep", 0x616A8, bytes.fromhex("268a87e207"), _site(195, 5)),
    # ... the kits' hit dice (SL's hit_die; kits.hit_die, kits.hit_gain) where the level up takes a level's
    # die from the class's group (95014h) or the gain past its dice (95000h), everyone's most PSP put right
    # (SL's max_psp: 95172h), and a Battle Mage's casting after a hit (SL's hit_round: the
    # hit's mark, 5CD76h): KIT_HIT_DIE, KIT_HIT_GAIN, KIT_MAX_PSP, HIT_ROUND (sites 196-199)
    Patch("hit_die", 0x95014, bytes.fromhex("268a870000"), _site(196, 5)),
    Patch("hit_gain", 0x95000, bytes.fromhex("268a870200"), _site(197, 5)),
    Patch("max_psp", 0x95172, bytes.fromhex("c45ef8"), _site(198, 3)),
    Patch("hit_round", 0x5CD76, bytes.fromhex("26c684b20001"), _site(199, 6)),
    # ... and the kits' casting levels, cures and spells known (SL's PROBE_SPELL_LEVEL, PROBE_CURE, AREA_DMG and
    # WALL_DMG's AV_CAUSE; the spells known are EL_SPHERE's, sites 90-92, and Cell Adjustment's CELL_HEAL's,
    # site 11): DSCLOG2's KIT_CAST_LEVEL (site 205) at the loop's "inc byte [bp-1]" in 628AFh (the level a spell
    # is cast at for its duration and damage: an Arcanist's wizard spells 1 higher, a Spirit Caller's and
    # Wasteland Seer's priest spells 2 higher under the open sky, 1 lower under a roof), KIT_CURE (site 206) at
    # the cures' "push ax / jmp 65811h" (66545h: a Healer's and Rescuer's 1 more a die, a Lifebinder's a die
    # more), AVENGER_AREA and AVENGER_ONE (sites 207, 208) where a spell's damage is stored after its roll
    # (7E7A6h "mov [bp-14h],ax", the area's; 7F727h "mov [bp-6],ax", one creature's: a Wilderness Avenger's
    # Cause Wounds 1 more a die)
    Patch("kit_cast_level", 0x629FE, bytes.fromhex("fe46ff"), _site(205, 3)),
    Patch("kit_cure", 0x66545, bytes.fromhex("50e9c8f2"), _site(206, 4)),
    Patch("avenger_cause_area", 0x7E7A6, bytes.fromhex("8946ec"), _site(207, 3)),
    Patch("avenger_cause_one", 0x7F727, bytes.fromhex("8946fa"), _site(208, 3)),
    # Prismatic Spray's seven rays, the Player's Handbook's (Daaki's choice, 2026-12-23): DSCLOG2's PRISMATIC SPRAY.
    # AVENGER_AREA's site above picks each creature's ray and puts it in the spell's record in memory
    # (prismatic.RAYS); PR_DONE (site 130) back from the routine that did it to the creature (7E7D6h: "mov ah,0 /
    # or [bp-22h],ax") puts the record back, and comes to the same creature again while it has a ray left; PR_LOAD
    # (site 131) where the record is read from the file (21834h: "mov [0F4Bh],si") puts the ray in it again
    Patch("prismatic_spray_next", 0x7E7D6, bytes.fromhex("b4000946de"), _site(130, 5)),
    Patch("prismatic_spray_record", 0x21834, bytes.fromhex("89364b0f"), _site(131, 4)),
    # Webs, grease, vines and solid fog hold nobody out of a fight (Shattered Lands' area_holds_ask, where the why is): the
    # four areas do nothing to whoever is in them while no fight is on (3C10h:19h, 0)
    Patch("area_holds_ask", 0x7F5DB, bytes.fromhex("8a460e98"), bytes.fromhex("e8980090")),
    Patch("area_holds_kind_2", 0x7F66E, bytes.fromhex("8bde6bdb12b8"), bytes.fromhex("3c027467eb28")),
    Patch("area_holds_which", 0x7F676, bytes.fromhex("8ec0268a870200250f003c027518eb53"),
          bytes.fromhex("8a460e983c02734866bb02022080eb30")),
    Patch("area_holds_kind_3", 0x7F686, bytes.fromhex("8bde6bdb12b8"), bytes.fromhex("3c03744feb10")),
    Patch("area_holds_fight", 0x7F68E, bytes.fromhex("8ec0268a870200250f003c03743d"),
          bytes.fromhex("26833e1900007502b003c3909090")),
    Patch("area_holds_done", 0x7F6AE, bytes.fromhex("8bde"), bytes.fromhex("eb29")),
    Patch("area_holds_state", 0x7F6B6, bytes.fromhex("8ec0268a870200250f003c0275158a4610b4000b"),
          bytes.fromhex("660fa3f3730a8cdb81ebd00b8ec3ebc8c3909090")),
    # Strength breaks through a Web (SL's web_time; dos/rav_web_time.asm)
    Patch("web_time", 0x7FA3D, bytes.fromhex(
        "8bde6bdb0ab870038a560c8ec026889753028bde6bdb0ab870038ec02689bf4d028bde6bdb0ab870038b56088ec02689"
        "974f028bde6bdb0ab870038b560a8ec026899751028bde6bdb0ab870038a56ff8ec026889754028bde6bdb0ab870038a"
        "56128ec02688975602"), bytes.fromhex(
        "837e0a1890b8700375402d28ff8ec06bdf03268b9f340cb870036bdb31031ec9198e06cb1990b87003268a571980ea0d"
        "721880fa05909090b87003b8b4007303b82c0189460e83661000b870038ec06bde0a8a561226889756029090b8700366"
        "8b4608266689874f02")),
    Patch("web_time_entry", 0x7FAAE, bytes.fromhex(
        "745a66837e0e007c538bde6bdb0ab870038ec026c687550200897ef28bde6bdb0ab870038ec0268a8754028846f4"), bytes.fromhex(
        "2689bf4d028a560c8a76ff8876f4b87003268997530266837e0e007c3f897ef290b8700326c68755020090909090")),
    # Petrified holds a creature as Paralyzed does. The game gives the effect (70), names it on the portrait and takes it off
    # as a fight ends, but nothing ever asked for it: a creature of stone fought on. Its tests of Paralyzed (69, bit 5 of the
    # effects' byte 8) take 70 (bit 6) too, "test byte [bp-N],20h" made 60h: whether a creature can do a thing (84EAFh),
    # its turn passed over (85211h), its attacks a round (858AEh)
    Patch("petrified_acts", 0x84EAF, bytes.fromhex("f646f820"), bytes.fromhex("f646f860")),
    Patch("petrified_turn", 0x85211, bytes.fromhex("f646f220"), bytes.fromhex("f646f260")),
    Patch("petrified_speed", 0x858AE, bytes.fromhex("f646f820"), bytes.fromhex("f646f860")),
    # Prismatic Wall's poison layer (the fourth cast of 7F409h, the sphere's too) slew whoever it took a point from, saved or
    # not: its "test al,1" (7F4F8h) asks if the cast did damage, and a save only halves its 20. So no one lived to meet the
    # stone layer after it. The damage's kinds, poison (1), get the game's own "death on a failed save" (800h, as the Spray's
    # green ray: the word in "push dword 10064h", 7F4E8h), and the slaying after it is passed over ("jz" made "jmp short")
    Patch("prismatic_wall_poison", 0x7F4EC, bytes.fromhex("0100"), bytes.fromhex("0108")),
    Patch("prismatic_wall_saved", 0x7F4FA, bytes.fromhex("7411"), bytes.fromhex("eb11")),
    # A kit's own hit die at creation (DSCLOG2's CR_DIE; KIT_REROLL on the kit page): the creation hit points'
    # most, a level's die (6D28Fh, SL's 65677h)
    Patch("cr_die", 0x6D28F, bytes.fromhex("268a871d01"), _site(200, 5)),
    # ... and a Shinobi's wizard spells (SL's SHINOBI_WIZARD, LV_SHINOBI, PROBE_PICK_*, SHINOBI_READ): DSCLOG2's
    # THE SHINOBI'S SPELLS. EL_SPHERE's three sites answer yes for its thief class and a wizard spell (the USE
    # screen's MAGE list, the cast); SHINOBI_CAST_LEVEL (site 209) at the caster level routine's "add sp,4"
    # after its call for a class's level (97DF1h, 98h:0C1h's: SL's 81B16h's loop), its thief level less 5;
    # SHINOBI_LEVEL_UP (site 210) at the level up's "cmp word [bp+8],0Bh" (957ABh, the preserver's spell pick,
    # SL's PROBE_LV_PICK's place), on to CHOOSE A SPELL at a thief level up from 6th, its own spells alone
    Patch("shinobi_cast_level", 0x97DF1, bytes.fromhex("83c404"), _site(209, 3)),
    Patch("shinobi_level_up", 0x957AB, bytes.fromhex("837e080b"), _site(210, 4)),
    # ... and the Poisoner's poison and the Spellarcher's arrows' plus (SL's PROBE_POISON, PROBE_ARROW):
    # DSCLOG2's POISON_HIT (site 214) at the weapon hit's "does the weapon cast" (5D20Dh: a Poisoner's
    # first melee hit of a fight with each hand's weapon casts the monsters' poison, 273, through
    # PLAIN_ARROW) and ARROW_PLUS (site 215) where the ammunition routine keeps the arrows' plus
    # (5D456h: a Spellarcher's spell arrows +1 to +3 by its preserver level). The Fine Bow's +1 to hit
    # is DSCLOG2's FINE_HIT, from OFF_HAND (no site of its own).
    Patch("poison_hit", 0x5D20D, bytes.fromhex("26837f1000"), _site(214, 5)),
    Patch("arrow_plus", 0x5D456, bytes.fromhex("26a20900"), _site(215, 4)),
    # ... and no power left over from ammunition that missed (ElWardoLoco's find, played 2026-12-31). The ammunition routine
    # (5D3BAh) cleared the last ammunition's plus as it began, but not its power (308h:[7], the spell + 1), and a
    # weapon that needs none ends it there. So once an Arrow of Binding had missed, the next hit cast its power. In the
    # game's own that was any hit; with PLAIN_ARROW above, a thrown weapon's or a sling's still did. Both are cleared now, the
    # tests after them written shorter for the room (the 0308h at 5D3C6h, which the overlay manager sets, stays)
    Patch("ammo_power", 0x5D3CA, bytes.fromhex("26c606090000" "817e0a0f27" "7203" "e9c800" "81fa0f27" "7203" "e9bf00" "8bc2" "6bc00f"),
          bytes.fromhex("33c0" "26a30700" "26a20900" "817e0a0f27" "0f83c500" "81fa0f27" "0f83bd00" "6bc20f")),
    # Part of a pile laid down by a script (2Fh, 7350Eh; ElWardoLoco's find, played 2026-12-31): the two calls that set
    # how many are on the ground (735FDh) and how many stay (7362Fh) gave the item's field and the number the wrong way round
    # (38h:12Ah: the item, the field, the number as a long). One of three gems: a gem fell, all three stayed, and
    # field 2, the next item in the pack, was made item 1, so the rest of that pack was another member's. SL's pile_laid
    Patch("pile_laid", 0x735FD, bytes.fromhex("666a01" "ff760c" "56"), bytes.fromhex("66ff760c" "6a01" "56")),
    Patch("pile_left", 0x7362F, bytes.fromhex("666a01" "8b460e" "2b460c" "50" "ff36eb60"), bytes.fromhex("8b460e" "2b460c" "6650" "6a01" "ff36eb60")),
    # The DAM lines (SL's PROBE_DAM_LINE, PROBE_MISSILE_LINE, PROBE_VIEW_DAM): the inventory's line routine
    # (7AF9Eh, SL's 7286Ah) where it reads a melee weapon's attacks a round from the sheet (+24h, 7B19Eh)
    # and a missile weapon's from its type (+7, 7B124h), and View Character's where it stores the damage
    # bonus (6CAC9h): DSCLOG2's DAM_LINE, MISSILE_LINE and VIEW_DAM (sites 70-72) give the attack's numbers
    # with weapon specialization, the cahulaks' off head and the off hand's one a round.
    Patch("dam_line", 0x7B19E, bytes.fromhex("268a4724"), _site(70, 4)),
    Patch("missile_line", 0x7B124, bytes.fromhex("268a4707"), _site(71, 4)),
    Patch("view_dam", 0x6CAC9, bytes.fromhex("8956f2"), _site(72, 3)),
    *gamepatch.view_dam_sign(0x6CB73, 0x1109, b"\xc2\x3d"),
    # ... and in the same line routine, the line about to be drawn ("push word [bp+14h]", 7B1B2h): Shillelagh's
    # 1D6+1, and an item box's with its dice against a large foe after it, made to fit before the box's INFO
    # button ("1D8+4/1D12+4", else the game's line), as Shattered Lands' box (gamepatch's size_pre): DSCLOG2's SIZE_PRE
    # (site 250; 249, SIZE_LINE's, which drew the box's line again after, kept free; the user's both-games
    # rule, 2026-11-27).
    Patch("size_pre", 0x7B1B2, bytes.fromhex("ff7614"), _site(250, 3)),
    # The item box's picture, as Shattered Lands' (gamepatch's box_picture_item and box_picture_object): the
    # item's own number ("movsx eax,word [es:bx+0Ch]", 9A6A4h) or its object's icon ("movzx eax,word
    # [bp-10h]", 9A6E6h) pushed for the load, a tall weapon picture's small copy instead (BOX_TALL,
    # BOX_SMALL): DSCLOG2's BOX_PICS (site 255, both: the NOPs after tell them apart).
    Patch("box_picture_item", 0x9A6A4, bytes.fromhex("66260fbf470c"), _site(255, 6)),
    Patch("box_picture_object", 0x9A6E6, bytes.fromhex("660fb746f0"), _site(255, 5)),
    # The inventory's full-length picture in the selected character's class, as Shattered Lands' (gamepatch's
    # inventory_figure and inventory_figure_load; the user's both-games rule, 2026-11-27): the picture's number
    # ("mov ax,[es:bx+10h] / add ax,15h", 75DD0h, SL's 6D5A3h) and the preloaded pictures' loader ("mov dword
    # [bp-4],0", 7B831h, SL's 7303Eh): DSCLOG2's INV_FIGURE and INV_LOAD (sites 251, 252), the pictures in
    # the Loader's RESOURC2.GFF (resources_fixed: inventoryart.rav_chunks).
    Patch("inventory_figure", 0x75DD0, bytes.fromhex("268b4710051500"), _site(251, 7)),
    Patch("inventory_figure_load", 0x7B831, bytes.fromhex("66c746fc00000000"), _site(252, 8)),
    Patch("creation_portrait", 0x6B04F, bytes.fromhex("268b4710051500"), _site(253, 7)),
    Patch("creation_portrait_open", 0x6DBC4, bytes.fromhex("268b4710051500"), _site(253, 7)),
    # ... and the party column's small figures (SL's small_figure, DSCLOG's SMALL_FIGURE): their preloaded picture's
    # number ("mov ax,[es:bx+10h] / add ax,23h", 6F7EAh, SL's 6797Ah): DSCLOG2's SMALL_FIG (site 254) names the
    # Loader's frame in the class outfit (ravdress.SMALL_BASE in OBJEX2.GFF), which INV_LOAD reads.
    Patch("small_figure", 0x6F7EA, bytes.fromhex("268b4710052300"), _site(254, 7)),
    # The Effects screen's lines (SL's PROBE_EF_ROWS, PROBE_EF_CLICK): the end of its routine that fills the
    # selected character's cells (8AC6Fh, SL's 7EDFAh: "pop di / pop si / leave" at 8AFA9h) and its handler for
    # them (8AB13h, SL's 7EC97h: "mov si,[bp+8]" at 8AB1Ah): DSCLOG2's EF_ROWS (site 73) lists the kits and
    # weapon kinds in the lower panel, EF_CLICK (site 74) shows their next page on a click there.
    Patch("ef_rows", 0x8AFA9, bytes.fromhex("5f5ec9"), _site(73, 3)),
    Patch("ef_click", 0x8AB1A, bytes.fromhex("8b7608"), _site(74, 3)),
    # The Look box's whole description (SL's PROBE_UNLOOK): where the routine that closes the box forgets whom
    # it looked at ("mov word [08CAh],270Fh", 6378Dh, SL's 5F2AAh), DSCLOG2's UNLOOK (site 75) shows the
    # Loader's description of the monster in the dialogue window.
    Patch("unlook", 0x6378D, bytes.fromhex("c706ca080f27"), _site(75, 6)),
    Patch("cr_thac0_box", DS_FILE + 0x1228, struct.pack("<h", 140), struct.pack("<h", 243)),
    Patch("cr_thac0_hp", 0x6B84C, bytes.fromhex("83c410"), gamepatch._interrupt(VEC_CR_HP, 3)),
    Patch("cr_thac0_hp2", 0x6BC62, bytes.fromhex("83c410"), gamepatch._interrupt(VEC_CR_HP, 3)),
    # The two after PSP are DSCLOG2's sites 235 and 236 (CR_AGE_NEW, CR_AGE_CON: SL's CR_AGE), which go on
    # to PROBE_CR_HP and then draw "AGE: 23" on PSP's line, its box (the 8th, DS:122Ch) wider to x 200.
    Patch("cr_thac0_psp", 0x6D6AE, bytes.fromhex("83c410"), _site(235, 3)),
    Patch("cr_thac0_con", 0x6B79C, bytes.fromhex("83c410"), _site(236, 3)),
    Patch("cr_age_box", DS_FILE + 0x1230, struct.pack("<h", 140), struct.pack("<h", 200)),
    # A click on STR or DEX showed only PSP again, and PROBE_CR_HP's THAC0 after it stood on the old one ("M14" on
    # "M13", 2026-12-28): it goes on (6B69Bh, "jmp 6B749h") to the hit points' line put back and shown first (6B708h),
    # as a click on CON does.
    Patch("cr_thac0_clean", 0x6B69B, bytes.fromhex("e9ab00"), bytes.fromhex("e96a00")),
    # The page flip's wait for the vertical retrace (1698Fh, "push cs / call 3BA4h"; SL's 1445Fh), none with
    # a full screen up: DSCLOG2's FLIP_WAIT (site 237; DSCLOG's PROBE_FLIP).
    Patch("flip_wait", 0x1698F, bytes.fromhex("0ee811d2"), _site(237, 4)),
    Patch("inventory", 0x91286, bytes.fromhex("83c40e"), gamepatch._interrupt(VEC_CHAR, 3)),
    # ... and each weapon's THAC0 at the right of its lines, the Loader's (SL's PROBE_WEAPON, 7276Eh): the "add
    # sp,12h" after the weapon list's line routine (7AE9Bh; SL's "add sp,10h"): DSCLOG2's RS_WEAPON (site 104)
    Patch("weapon", 0x7AE9B, bytes.fromhex("83c412"), _site(RS_WEAPON_SITE, 3)),
    # Names over figures (SL's labels.py, DSCLOG's LABELS): a spell cast recorded (80585h, SL's 772AAh:
    # "mov cx,[bp+6]", the caster), the map's main loop asking where the pointer is (20230h, SL's
    # 1CAACh: "call far 35B9:0034", its segment kept as a "test ax,imm" for the relocation), the
    # game's timer (3DA2Ch, SL's 3925Ch: "inc word cs:[4]").
    Patch("spell_cast", 0x80585, bytes.fromhex("8b4e06"), gamepatch._interrupt(VEC_CAST, 3)),
    Patch("scroll", 0x20230, bytes.fromhex("9a3400"), bytes((0xCD, VEC_SCROLL, 0xA9))),
    Patch("tick", 0x3DA2C, bytes.fromhex("2eff060400"), gamepatch._interrupt(VEC_TICK, 5)),
    # The combat log's panel (SL's combatlog.py, DSCLOG's PANEL; the main loop's PROBE_SCROLL above):
    # the game's flip of its two screens (16974h, SL's 14444h: "mov ax,0A000h / cmp word [118Eh],0"),
    # and its routine drawing the pointer (3326Ah, SL's 2EA55h: the stack check).
    Patch("panel_flip", 0x16974, bytes.fromhex("b800a0833e8e1100"), gamepatch._interrupt(VEC_FLIP, 8)),
    Patch("pointer", 0x3326A, bytes.fromhex("39269c00"), gamepatch._interrupt(VEC_POINTER, 4)),
    # The end of the routine centring the view (1C5F:01F3, 219E3h: "mov byte [143Fh],0"): a move of
    # the view while the panel is shown drawn again at once, the scrolled copy of the panel gone.
    Patch("centre", 0x21A5A, bytes.fromhex("c6063f1400"), gamepatch._interrupt(VEC_CENTRE, 5)),
    # The same after the three calls drawing the view moved after a figure (262C:06C4; the view moved
    # by 262C:0D80): their "add sp,8".
    Patch("follow_1", 0x1E3EC, bytes.fromhex("83c408"), gamepatch._interrupt(VEC_FOLLOW, 3)),
    Patch("follow_2", 0x20193, bytes.fromhex("83c408"), gamepatch._interrupt(VEC_FOLLOW, 3)),
    Patch("follow_3", 0x2143E, bytes.fromhex("83c408"), gamepatch._interrupt(VEC_FOLLOW, 3)),
    # The view in fights (SL's camera_still: DSCLOG2's CAMERA_WALK, site 230): in the routine stepping a
    # fight's figure (1FD6Bh, SL's 0AC0:C7B3), "mov bx,[426Dh]" before the view's own moves after it, which
    # are left out while the figure is on the screen. The whole party in view (SL's party_spread and
    # party_gather: PARTY_LOAD 231, PARTY_GATHER 232): the store "mov byte [13FAh],0" where a load finds
    # the party in one figure, and in the routine gathering it (a fight's end, the 6 key). Steady pace
    # (SL's pace_pass and pace_draw: PACE_PASS 233, PACE_DRAW 234): the map frame's two far calls' offsets,
    # their relocated segments left in place for the helper to read.
    Patch("camera_still", 0x200B7, bytes.fromhex("8b1e6d42"), _site(230, 4)),
    # Free look in a foe's turn (DSCLOG's FREE_LOOK: DSCLOG2's FL_WAIT 179, FL_VIEW 187): the game's
    # handling of one event, after its redraw (2F65Dh, "mov ax,[bp-2]"), the map dragged or scrolled there
    # while a foe acts; its test of a creature in the middle of the view (1DE9Dh), "in it" while the player
    # has moved the view, so a turn's scroll to the foe is left out (CAMERA_WALK's walk too).
    Patch("free_look_wait", 0x2F65D, bytes.fromhex("8b46fe"), _site(179, 3)),
    Patch("free_look_view", 0x1DE9D, bytes.fromhex("8b56068bda"), _site(187, 5)),
    Patch("party_spread", 0x70DA6, bytes.fromhex("c606fa1300"), _site(231, 5)),
    Patch("party_gather", 0x6A823, bytes.fromhex("c606fa1300"), _site(232, 5)),
    # The party walking in formation (SL's formation_room, formation_in, formation_out: DSCLOG2's FORMATION_SITE
    # 105, FORMATION_IN 106, FORMATION_OUT 107, the tail's): the squares under a creature standing between
    # squares (Reyhan in the Roost: a member was drawn into him) taken while the routine runs, and its "mov
    # byte [442h],1" once a member's goal is chosen, a member sent to the leader's square given a free one.
    Patch("formation_room", 0x24557, bytes.fromhex("c606420401"), _site(105, 5)),
    Patch("formation_in", 0x23F82, bytes.fromhex("8b7e06"), _site(106, 3)),
    Patch("formation_out", 0x245A9, bytes.fromhex("83fe047d03"), _site(107, 5)),
    Patch("pace_pass", 0x21AB6, bytes.fromhex("9ab92b"), _site(233, 3)),
    Patch("pace_draw", 0x21AFA, bytes.fromhex("9a7814"), _site(234, 3)),
    # Shattered Lands' shadows cast by the walls, drawn into the floor (DSCLOG2's WALL SHADOWS): the
    # two floor routines' starts, "push bp / mov bp,sp / sub sp,N" (SL's 2700Eh and 27162h, the same
    # frames), DSCLOG2's sites 40 and 41 (SITE_FLOOR_ALL, SITE_FLOOR_RECT), their way back its FLOOR_POST.
    Patch("floor_all", 0x2B81C, bytes.fromhex("558bec83ec1c"), _site(40, 6)),
    Patch("floor_rect", 0x2B97F, bytes.fromhex("558bec83ec1e"), _site(41, 6)),
    # the floor rectangle's last row on a tile's first row, drawn (SL's floor_rect_last_row: the same routine)
    Patch("floor_rect_last_row", 0x2B9FA, bytes.fromhex("7c03e9"), bytes.fromhex("7e03e9")),
    Patch("floor_rect_last_row_loop", 0x2BADC, bytes.fromhex("7d03e9"), bytes.fromhex("7f03e9")),
    # The figures' shadows (DSCLOG2's FIGURE SHADOWS, SL's SHADOWS): drawn in the same floor pass; the two
    # routines drawing the view again round what moved reach further right and down, as far as a shadow
    # does: the redraw of what moved, where it starts drawing its rectangle (2868Ch, "push word [bp+8] /
    # push di": SL's PROBE_REDRAW_ALL at 24B18h), and of a rectangle (21E0:128C, 2828Ch: "push bp / mov
    # bp,sp / sub sp,8", SL's PROBE_REDRAW at 2475Fh), DSCLOG2's sites 160 and 161 (SITE_FIG_WIDE_ALL,
    # SITE_FIG_WIDE). Without them (RAV_SKIP, a control) DSCLOG2 draws no figure's shadow.
    Patch("fig_wide_all", 0x2868C, bytes.fromhex("ff760857"), _site(160, 4)),
    Patch("fig_wide", 0x2828C, bytes.fromhex("558bec83ec08"), _site(161, 6)),
    # ... and each figure's frame's shadow kept as the thing drawer (2A28Fh, SL's 25E0Ch) draws its picture, for the
    # floor drawings when the sequel has let the picture go from memory (most of them): its call of the picture
    # routine, "call far 1D40:3BEC" (2A347h, SL's 25EBEh), its first three bytes (the segment, relocated at load,
    # kept), DSCLOG2's site 162 (SITE_FIG_KEEP), which then calls the routine itself.
    Patch("fig_keep", 0x2A347, bytes.fromhex("9aec3b"), _site(162, 3)),
    # A shop's magic items shine (SL's SHOP_SHINE and SHOP_LOOP): the sequel turns its colour cycles only from the
    # map's main loop (1CF0Eh), so on a shop's screen they stood still. The game's wait for an event, its test
    # "or di,di / jz" (2F7BEh, SL's 2AFA6h), is DSCLOG2's site 163 (SITE_SHOP_SHINE), and its SHOP_LOOP (site 82)
    # turns them too while the shop is open.
    Patch("shop_shine", 0x2F7BE, bytes.fromhex("0bff74b5"), _site(163, 4)),
    # Choosing an enemy with Tab, Enter attacking it (SL's PROBE_HIT, DSCLOG's TARGETING): the start of
    # the routine finding the thing under the pointer (21E0:2DBD, 29DBDh, SL's 25B52h: "push bp / mov
    # bp,sp / sub sp,0Eh"), DSCLOG2's site 77 (SITE_HIT): for a moment after Enter's click, the chosen enemy.
    Patch("hit", 0x29DBD, bytes.fromhex("558bec83ec0e"), _site(77, 6)),
    # F10 in a fight leaves a pinned member where it is (SL's F10_PIN, DSCLOG's): the F10 key's standing-still
    # test (1EC05h, SL's 1B83Ah, from the map's key table at 1F091h), "mov ah,0 / or ax,ax / jz 1EC3Fh"
    # (1EC36h, SL's "or ax,ax / jz" at 1B86Bh), DSCLOG2's site 100 (SITE_F10_PIN): the move taken back only
    # for a member neither Paralyzed (69) nor Cannot Move (66), the effects whose landing clears "can walk".
    Patch("f10_pin", 0x1EC36, bytes.fromhex("b4000bc07403"), _site(100, 6)),
    # Quick saves (DSCLOG2's QUICK SAVES, quicksave.py): the load's wrapper (7D8EEh on) reads the slot's GREQ
    # chunk (the map's limits, in the roster file) numbered by "mov ax,es:[2]" (the window's first row) + the row
    # + 1; DSCLOG2's site 84 (SITE_GREQ_LOAD) adds GREQ_QUICK on the quick saves' page, whose saves DSCLOG2
    # numbers so (GREQ_WRITE).
    Patch("greq_load", 0x7DA30, bytes.fromhex("26a10200"), _site(84, 4)),
    # The ADD list's card of the chosen character (addlist.py; SL's list_card_*: DSCLOG2's LIST_CARD, site 133)
    Patch("list_card_draw", 0x58213, bytes.fromhex("6a00c45e06"), _site(133, 3) + bytes.fromhex("eb14")),
    Patch("list_card_open", 0x583B1, bytes.fromhex("2689160600"), _site(133, 5)),
    Patch("list_card_read", 0x58539, bytes.fromhex("268b4706"), _site(133, 4)),
    Patch("list_card_row", 0x58C5A, bytes.fromhex("8b7606"), _site(133, 3)),
    # More saves (SL's save_page, save_enter and save_click; savepages.py's pages and their buttons, in the copy of
    # RESOURCE.GFF: savepages.rav_chunks): the save and load window's jump for a key it has no use for (7DABCh,
    # "jmp 7E00Fh") and for a click on a button it doesn't know (7DD51h, "jmp 7E008h"), where DSCLOG2's PAGE_KEY
    # (site 238, both: the routine's event 6 a key, 2 a button) turns the pages for PgUp and PgDn or a PAGE 1 to
    # PAGE 4 or QUICK button; Enter taken out of the window's key table (the overlay's CS:D48h, at 7E048h: Esc,
    # Enter, Up, Down), so it comes there too: DSCLOG2 goes on to LOAD (as the table did, 7DE21h) unless the row
    # chosen in the load window has no save; and where the SAVE window's wrapper numbers a save's GREQ chunk
    # ("mov ax,si / inc ax", 7D8A1h, 7D8BAh), its page's base more (GREQ_SAVE, site 239), as GREQ_LOAD reads them.
    Patch("save_page", 0x7DABC, bytes.fromhex("e95005"), _site(238, 3)),
    Patch("save_click", 0x7DD51, bytes.fromhex("e9b402"), _site(238, 3)),
    Patch("save_enter", 0x7E04A, bytes.fromhex("0d1c"), bytes.fromhex("ffff")),
    # The bigger game menu (SL's menu_corner and menu_click; menuwindow.py's buttons).
    *gamepatch.big_menu(0x6835C, 0x68382, 0x5F0, 0x9D, 0x67F23, 0x448, 0x682E4, 0x68290, 0x682F8, MENU_WORD),
    *gamepatch.menu_key(0x79C93, 0x79D0A, 0x798ED, 0x7A2D2, 0x15A3, 0x1EC9),
    gamepatch.spell_key(0x7A24C, 0x1A8E, 0x1EC9),
    gamepatch.animation_key(0x7A2E0, 0x1894, 0x1EC9),
    gamepatch.menu_map_button(0x68340, bytes.fromhex("6668010001009a3403"), bytes.fromhex("6668010000009a9107")),
    *gamepatch.menu_map(0x68136, bytes.fromhex("e88403"), 0x6831C, 0x289),
    # RESTART's title menu: the leader is the first member again (SL's title_leader)
    title_leader(0x815D3, 0x3B8, 0x2E8),
    # G and WAIT while a spell is aimed (SL's; the pointer's mode here DS:1440h)
    *gamepatch.guard_not_aiming(0x79A07, 0x79AA3, (0x79A04, 0x79A6C), 0x2E0, 0x426D, 0x1440, 0x7A209),
    # The END MOVE window over a turn in which an enemy beside the member could be struck (SL's end_move_waits: the list is
    # 5AA79h's, and the sides are 7-11, a bit each)
    Patch("end_move_waits", 0x1FED9, bytes.fromhex(
              "0bc07503e99700ff366d429a89007146592401b4000bc07403e98200803ea70d01757b833e6d42047f748a46fdb4000bc075"
              "6b8b1e6d426bdb13b8493f8ec02683bfa7081375228b1e6d42"),
          bytes.fromhex(
              "eb199090909090ff366d429a2500714681c4c8000bc07451e983000bc0747fa801757b803ea70d017574833e6d42047f6d80"
              "7efd007567eb049090493f81ecc00089e0506a0168800febbc")),
    # A dead member's number key gives them the lead no more (SL's)
    dead_lead(),
    fallen_no_click(),
    # A new party's first member leads it, whichever place they were made in (SL's)
    *gamepatch.lone_leader(0x58D96, 0x6E315, bytes.fromhex("6bdb25"), 0x67BC, 0x67C5, 0x2E8),
    # The save window left by EXIT or Esc clears "quit after the save" (SL's save_exit_*; here the byte DS:627Ch, set by
    # EXIT: SAVE GAME?'s SAVE at 67FE1h and 79D65h, read after a save or a load at 7DF0Fh).
    *gamepatch.save_exit_mark(0x7DAA0, 0x7DF1B, 0x7DFF9, bytes.fromhex("9a20001006"), 0x7DDCE,
                              bytes.fromhex("a27c62")),
    Patch("save_page_open", 0x7D691, bytes.fromhex("83c404"), _site(216, 3)),
    Patch("load_pick", 0x7E0F8, bytes.fromhex("8b7606"), _site(216, 3)),  # (a row shown as chosen: LOAD in use or not)
    # Down from the last row with the first one empty (SL's load_down): on at 7DC7Fh, where Up looks for a save. "cmp byte
    # [es:4],0" for "mov al / mov ah,0 / or", BX 0 for the row's address and a needless "mov es,dx" gone make the room.
    Patch("load_down_room", 0x7DB74, bytes.fromhex("26a00400b4000bc0"), bytes.fromhex("31db26803e040000")),
    Patch("load_down", 0x7DB8A, bytes.fromhex("8ec226030600006bc07dc41e786203d826803f007437"),
          bytes.fromhex("2603076bc07dc41e786203d826803f007504e9e00090")),
    Patch("greq_save", 0x7D8A1, bytes.fromhex("8bc640"), _site(239, 3)),
    Patch("greq_save_2", 0x7D8BA, bytes.fromhex("8bc640"), _site(239, 3)),
    # S on a shop's screen sells the member's plain gear (DSCLOG's SELL_KEY, SHOP_LOOP; sell.py): the test of
    # the shop's own loop (88D52h, "while byte [143Dh] is 1", 143Dh set at 7BCA6h for a merchant's shop; SL's
    # word [11B2h] at 7DE11h), DSCLOG2's site 82 (SITE_SHOP_LOOP): the BIOS tick kept while the shop is open.
    Patch("shop_loop", 0x88D99, bytes.fromhex("803e3d1401"), _site(82, 5)),
    # The game's 7 reads of an item's name, "push dword [bx+56F3h]" (its table of 256 far pointers):
    # DSCLOG2's SITE_NAME, names 256 on the Loader's (NAMES_GAME, item_names).
    *(Patch("item_name_%x" % at, at, bytes.fromhex("66ffb7f356"), _site(42, 5))
      for at in NAME_READS),
    # AD&D's rings, cloaks, bracers and robes of protection (SL's RULE_PROTECTION, always on; the party
    # transfer's items): DSCLOG2's PROT_AC at the AC function's test of whether a worn item counts
    # (5D61Ah: "mov al,es:[bx+0Bh] / mov ah,0", SL's PROBE_RING_AC at 58EBDh) and PROT_SAVE at the
    # start of the save modifiers (8360Eh: "mov si,[bp+6] / xor di,di", SL's PROBE_RING_SAVE at 79D47h).
    Patch("protection_ac", 0x5D61A, bytes.fromhex("268a470bb400"), _site(43, 6)),
    Patch("protection_save", 0x8360E, bytes.fromhex("8b760633ff"), _site(44, 5)),
    # the Amulet of Magic Resistance (SL's AMULET_MR): DSCLOG2's site 45 at the magic resistance routine's
    # "cmp word [bp-2],0" (84B24h, SL's 7A4FDh), its 15% added first (the girdles: ITEM_REAR, from MISSILE_REAR)
    Patch("amulet_resistance", 0x84B24, bytes.fromhex("837efe00"), bytes((0xCD, VEC_SITE, 45, 0x90))),
    # a weapon's spell on a hit rolls no attack (SL's ARROW_LEVEL, TH_WEAPON): DSCLOG2's WEAPON_CAST
    # makes the cast's pushes of its level and spell ("push 6 / push word [bp-18h]", 5D2C2h, SL's
    # 58BE6h) and marks the cast a weapon's for TH_CAST
    Patch("weapon_cast", 0x5D2C2, bytes.fromhex("6a06ff76e8"), _site(46, 5)),
    # a bonus is no spell: a weapon's power of 140h-147h is a score's or movement's while it is held (77CF9h, where
    # an item's power is put to work, asks so), but the attack takes any power up to 148h, less 1, for the spell it
    # casts on a hit ("cmp word [bp-18h],148h"). The game has no spell past 319 there, but the mod's own are 320-327:
    # Sandstrider (movement, 147h) cast Whirlwind on each hit and the Agafari Sage (INT, 143h) Fogbolt
    Patch("weapon_bonus_cast", 0x5D24E, bytes.fromhex("817ee84801"), bytes.fromhex("817ee83f01")),
    # the dead leave the map only once the attack is over, not from inside its weapon's spell (SL's dead_leave:
    # DSCLOG2's DEAD_HELD)
    Patch("dead_leave", 0x5CDE7, bytes.fromhex("558bec"), _site(203, 3)),
    *(Patch(f"attack_over_{at:x}", at, bytes.fromhex("83c40a"), _site(204, 3))
      for at in (0x5C0E9, 0x20F9C, 0x239DE, 0x24266)),  # (after each call of the attack routine, 5C5E1h)
    # (... and a body the fire hurts gives the kill's experience no second time: SL's dead_listed)
    # A short jump to the next instruction distinguishes the post-damage compare from dead_listed.
    Patch("area_struck", 0x7F76E, bytes.fromhex("26807f140174"), _site(189, 3) + b"\xeb\x00\x76"),
    Patch("dead_listed", 0x5CD2C, bytes.fromhex("26807f1402"), _site(189, 5)),
    # a spell arrow shot by a party member with no preserver class: a plain arrow (DSCLOG2's PLAIN_ARROW)
    Patch("plain_arrow", 0x5D248, bytes.fromhex("8946e8ff4ee8"), _site(49, 6)),
    # A worn item's spell never ended when the item was taken off (SL's does: its 6F8B9h): the unready
    # routine (77CDBh, the item's +10h less 1 in DX) skips the removal (628h:BBh, 864EDh: the wearer's
    # effects of that spell) with "cmp dx,-1 / jbe" (77D0Fh), an unsigned compare every spell passes
    # (the C's "spell > -1" on an unsigned): jbe made jle (logs/2026-11-23-ravager-worn.md)
    Patch("worn_spell_off", 0x77D12, bytes.fromhex("7610"), bytes.fromhex("7e10")),
    # A missile in flight drawn across its path: the routine that picks its picture of eight (8FD43h) divides dx by
    # dy and reads the answer as dy by dx, so a shot nearly up the screen showed the arrow lying left to right and
    # one nearly along it an arrow standing up (straight lines and slants near the diagonal were right): dy * 2000h
    # divided by dx, the three operands' bytes (logs/2026-12-25-ravager-shots-and-slips.md)
    Patch("shot_facing", 0x8FD92, bytes.fromhex("668b46fc6669c000200000668946fc669966f77ef8"),
          bytes.fromhex("668b46f86669c000200000668946f8669966f77efc")),
    # A chest left on the ground lost what the player had put in it. An area makes its things as the party comes near
    # and has room for 272 (numbers 48 to 319); when it runs out, this loop (27D09h; Shattered Lands' 242ACh) drops every one out of sight that
    # matters no more than the one wanted, and each is made again from its object's own records: a chest with what it
    # held at first, a slain foe's body with none of his things. The same loop, written shorter, passes over an item
    # that holds something (its record's +8 a list's number, not 9999: logs/2026-12-26-chests-left-behind.md)
    Patch("chest_kept", 0x27D24, bytes.fromhex(
              "33f6e9d100c45efc268a4f0580e10726837f06047d03e9bc00268b073b06d7147c4d3b06db147f47268b4702"
              "3b06d9147c3d3b06dd147f37268b073b0669657c2e3b0665657f28268a470498268b57022bd03b1667657c17"
              "268a470498268b57022bd03b1663657f06807e08007466c45efc26837f06307c5c3a4e067757268b5f066bdb"
              "258b87d6678946fa807e0a00742180f906731c6a006a006a01560ee8f5f783c408b8dc052b064e263d640076"
              "24eb416a006a00c45efc26ff77060ee864fd83c4060ac0740cc45efc8b46faf7d826894706468bc6c1e0038b"
              "16b9678b1eb76703d88956fe895efc3b364e267303e911ff"),
          bytes.fromhex(
              "31f6e9e200c41eb76789f0"  # xor si,si; jmp next; again: les bx,[67B7h]; mov ax,si
              "c1e00301c3895efc8c46fe"  # shl ax,3; add bx,ax; mov [bp-4],bx; mov [bp-2],es
              "26837f06300f8cc700268a4f05"  # cmp word [es:bx+6],byte 30h; jl more; mov cl,[es:bx+5]
              "80e1073a4e060f87b900807e0800"  # and cl,7; cmp cl,[bp+6]; ja more; cmp byte [bp+8],byte 0
              "753e268b073b06d7147c35"  # jne away; mov ax,[es:bx]; cmp ax,[14D7h]; jl away
              "3b06db147f2f3b0669657c29"  # cmp ax,[14DBh]; jg away; cmp ax,[6569h]; jl away
              "3b0665657f23268a470498"  # cmp ax,[6565h]; jg away; mov al,[es:bx+4]; cbw
              "268b57023b16d9147c143b16dd14"  # mov dx,[es:bx+2]; cmp dx,[14D9h]; jl away; cmp dx,[14DDh]
              "7f0e29c23b1667657c063b166365"  # jg away; sub dx,ax; cmp dx,[6567h]; jl away; cmp dx,[6563h]
              "7e75268b570689d3"  # jle more; away: mov dx,[es:bx+6]; mov bx,dx
              "6bdb258b87d6678946fa"  # imul bx,bx,byte 25h; mov ax,[bx+67D6h]; mov [bp-6],ax
              "6bda038cd82d97088ec0"  # imul bx,dx,byte 3; mov ax,ds; sub ax,47E0h-3F49h; mov es,ax
              "2680bf330c017514"  # cmp byte [es:bx+0C33h],1; jne free
              "266b9f340c17c406c11901c3"  # imul bx,[es:bx+0C34h],byte 17h; les ax,[19C1h]; add bx,ax
              "26817f080f27723f80f906731e"  # cmp word [es:bx+8],270Fh; jb more; free: cmp cl,6; jae drop
              "807e0a0074186a006a00"  # cmp byte [bp+0Ah],0; jz drop; push byte 0; push byte 0
              "6a01560ee8daf783c408"  # push byte 1; push si; push cs; call 0x75bb; add sp,byte 8
              "813e4e2678057227eb1c"  # cmp word [264Eh],5DCh-64h; jb done; jmp short more
              "6a006a00520ee853fd"  # drop: push byte 0; push byte 0; push dx; push cs; call 0x7b4a
              "83c40608c0740cc45efc8b46fa"  # add sp,byte 6; or al,al; jz more; les bx,[bp-4]; mov ax,[bp-6]
              "f7d826894706463b364e26"  # neg ax; mov [es:bx+6],ax; more: inc si; next: cmp si,[264Eh]
              "0f8216ff"  # jb again
              "9090909090")),  # 5 nops
    # Magic resistance's roll (66EB7h) resists on the number itself too, as in Shattered Lands (gamepatch "resist_equal")
    Patch("resist_equal", 0x66EF0, bytes.fromhex("7d"), bytes.fromhex("7f")),
    # Project Force counts the target's DEX and shield (Shattered Lands' project_force_front)
    Patch("project_force_front", 0x83502, bytes.fromhex("01"), bytes.fromhex("00")),
    # Healing someone above their maximum (Aid and Vampiric Touch leave them so): what is missing is then under 0,
    # and the healing routine (86105h) read it without its sign, as a great deal, so every cure added its whole
    # amount on top. "jbe" made "jle", as Shattered Lands has it (7BC6Dh)
    Patch("heal_over_most", 0x86177, bytes.fromhex("76"), bytes.fromhex("7e")),
    # Lend Health, Altruism and Waters of Life (664CAh, SL's 795A6h) read it so twice: the giver gave all but 5 of
    # their hit points, on top of the target's. "jbe" made "jle", "ja" made "jg": nothing missing, nothing done
    # (SL's half: gamepatch "lend_over_most")
    Patch("lend_over_most", 0x664EC, bytes.fromhex("76"), bytes.fromhex("7e")),
    Patch("lend_nothing", 0x6650D, bytes.fromhex("77"), bytes.fromhex("7f")),
    # Someone who follows the party keeps up with it: the step of order 11 takes the wait between two pictures off its
    # figure (DS:67D0h) while it walks; orders 10 and 18 start later (Shattered Lands' 209AAh: gamepatch "follower_pace")
    Patch("follower_pace", 0x24272, bytes.fromhex(
              "ff76fe56900ee8741983c4043d02007f7ae9f7feeb75ff76fe56900ee85e1983c4043d02007f64ff76fe569a3400"
              "2f4783c404e9c4feeb53ff76fe56900ee83c1983c4043d04007f428bde6bdb13b8493f8ec026c787a70800008bde"
              "6bdb1cb8493f8ec026c6877403ff8bde6bdb258b87c767c1e804508bde6bdb258b87c567c1e804509a6b000247eb"
              "07"),
          bytes.fromhex(
              "e833006bde25f687bb67017405c687d0670083f8027f748b46f680cc40eb51e8140048487f6590ff76fe569a3400"
              "2f4783c404e9c4feff76fe560ee83f195959c3e8f2ff83f8047f426bde139090b8493f8ec026c787a70800006bde"
              "1c9090b8493f26c6877403ffff76f6ff76f8eb1450ff76f80ee842fc595940740ee98bfe909090909a6b000247eb"
              "07")),
    Patch("follower_next", 0x245C7, bytes.fromhex("881c"), bytes.fromhex("911c")),
    Patch("follower_after", 0x245D7, bytes.fromhex("aa1c"), bytes.fromhex("b31c")),
    # Whoever follows the party is no wall outside a fight (Shattered Lands' "follower_squares", where it is
    # told; here the routine nothing calls is 15AFh:023Bh, and the test 1D40h:192Ch)
    Patch("follower_squares", 0x1AF2B, bytes.fromhex(
              "558bec5633f6e9aa008bde6bdb03b8493f8ec0268a87330cb4003d010074543d02007403e98b008bde6bdb258a87"
              "bb67b400a98000757b8bde6bdb258a87bb67b400a92000756b68f9001e683c058bde6bdb258b87c767c1e804508b"
              "de6bdb258b87c567c1e80450569ac532401d83c40ceb3f8bde6bdb25ffb7d6679a8e00bd46590ac0742c8bde6bdb"
              "03b8493f8ec0268b87340c6bc017c41ec11903d8268b5710f7c20100740a52569a9300bd4683c4044681fe40017d"
              "03e94dff5e5dcb"),
          bytes.fromhex(
              "90904683fe2f7736909090909090b8493f8ec06bde032680bf330c0275e46bde25f687bb678075da8b87c567c1e8"
              "0439c875cf8b87c767c1e80439d075c4c331c05e5dcb5589e5568b4e068b560880fe40745c52510ee84dfe595aeb"
              "11909090909090909090909090909090401d8b5e00368b5f043b5e04740b3c40eb0390bd4675beeb0908c075b8eb"
              "2490493fbe0300e86eff75106bde132683bfa7080b75f0e8a4037499b001eb97909090bd4630f6beffffe84bffe8"
              "48ff7583ebe890")),
    Patch("follower_free", 0x1AECD, bytes.fromhex(
              "558bec8b56068b5e0866833e380500741c81fa8000731683fb6273118bc3c1e007c41e380503d803da268027bf5d"
              "cb558bec8b56068b5e0866833e380500741c81fa8000731683fb6273118bc3c1e007c41e380503d803da2680277f"
              "5dcb"),
          bytes.fromhex(
              "b0405589e550ff7608ff76060ee89bfec9cb52510ee8b503eb0bff76060ee821050ee890048b76fec9cb90909090"
              "90b080ebcf5589e5568b4e088b560abeffffe81d0075e03b760674f6f687bb672075efe8520475cf83fe0472bfeb"
              "b590")),
    Patch("follower_lift", 0x1B338, bytes.fromhex(
              "558bec5633f68bde6bdb03b8493f8ec02680bf330c0275298bde6bdb258a87bb67b400a9800075198bdec1e302ff"
              "b72a058bdec1e302ffb728050ee875ff83c4044683fe0472bf5e5dcb"),
          bytes.fromhex(
              "5631f6eb039090906bde03b8493f8ec02680bf330c02751b6bde25f687bb678075116bde04ffb72a05ffb728050e"
              "e882ff59594683fe0472cf5ecb8cc02d39038ec026833e190000c390")),
    Patch("follower_test", 0x23F3E, bytes.fromhex("9ae100"),
          bytes.fromhex("9a7f02")),
    Patch("follower_mark", 0x1F675, bytes.fromhex("8a84002a988b56f403d0528a84f729988b56f603d0529ae100"),
          bytes.fromhex("ff76f4ff76f6ff366d429090909090909090909090909a1002")),
    Patch("follower_mark_others", 0x1FB9E, bytes.fromhex("8b5eec8a87002a988b56f003d0528a87f729988bd703d0529ae100"),
          bytes.fromhex("ff76f05756909090909090909090909090909090909090909a1002")),
    Patch("follower_mark_end", 0x1F690, bytes.fromhex("83c404"), bytes.fromhex("83c406")),
    Patch("follower_mark_others_end", 0x1FBBB, bytes.fromhex("83c404"), bytes.fromhex("83c406")),
    # Gathering the party clears the square each member is marked on, not the one its picture is still on (Shattered Lands'
    # "gather_marks": those were left shut for good; DS:0528h is the last mark's place)
    Patch("gather_marks", 0x6A7D5, bytes.fromhex("8bde6bdb258b87c767c1e804508bde6bdb258b87c567c1e80450"),
          bytes.fromhex("8bdec1e302ffb72a05ffb7280590909090909090909090909090")),
    # Shattered Lands' far_search: a search for a far way that found none was made again at every turn
    Patch("far_search", 0x23C3B, bytes.fromhex(
              "66a15e14662b06ae196683f8207348ff76f6ff76f8ff76faff76fc9a0c000b0b83c4088946f03d18007e2c8b"
              "de6bdb1cb8493f8ec026c6877403ff8bde6bdb13b8493fbaffff8ec0268b87a708f7ea268987a708e91002"),
          bytes.fromhex(
              "8b3e5e142b3eae19c1ef0383ef0390ff76f6ff76f8ff76faff76fc9a0c000b0b83c4088946f03d18007e2c39"
              "36b01990b8493f8ec083d70078118936b0199090b8493fa15e14a3ae19eb0c6bde1326f79fa708e945ff90")),
    Patch("far_search_time", 0x23E9A, bytes.fromhex("66a15e1466a3ae19"), bytes.fromhex("9090909090909090")),
    # Two of the party on one square as a fight starts (Shattered Lands' "fight_apart", where it is told; here
    # a routine of its own, 1969h:2C9Eh, sets each member out: playtest/spread/)
    Patch("fight_apart", 0x5AF60, bytes.fromhex("6a019a2a00b00559680f27900ee80d02599ac500b005be0f27"),
          bytes.fromhex("6a019ac500b00559680f27900ee80d02909a2a00b0055e9090")),
    Patch("party_apart", 0x6A6D1, bytes.fromhex(
              "558bec83ec0456803efa13017503e98800c606fa1301b8e8028ec026a169036bc02505bb678c5efe8946fc33f6b8"
              "e8028ec0263936690374328bde6bdb2583bfbc67ff74268bde6bdb258b87bc67c1e003c41eb76703d826f6470508"
              "740d66ff76fc569a9e2cb00083c4064683fe047cbc807e06007422833e4014017505b80100eb0233c0509a7102b8"
              "00599a3901b8006a019a812ab000595ec9cb"),
          bytes.fromhex(
              "5589e51e50b0018606fa13d0c83c0118e42266065056b8e8028ec026a169036bc02505bb678946fc31f6909090b8"
              "e8028ec026a169030a46fa39f0742e6bde258b87bc6740742448c1e003c41eb76701c326f6470508741366ff76fc"
              "89f00a66fa50909a9e2cb00083c4064683fe047cbc807efb007422833e4014017505b80100eb0231c0509a7102b8"
              "00599a3901b8006a019a812ab000595ec9cb")),
    Patch("member_apart", 0x20B2E, bytes.fromhex(
              "558bec83ec0656578b76068bc6ba2500f7ea8bd880a7bb677f8bded1e303deb8493f8ec0268b87340cba3100f7ea"
              "c41ec91903d8"),
          bytes.fromhex(
              "5589e583ec048b46069952565701c0d1e8966bfe2509d2753c80a5bb677f90b8493fe8fc00eb0d8d85bb67894608"
              "88a74341ebe5")),
    Patch("member_apart_2", 0x20B68, bytes.fromhex(
              "03e98600569a0818e02183c4028bded1e303deb8493f8ec0268b87340cba3100f7eac41ec91903d8268a471fb400"
              "8bf80bff7c0583ff077e0233ff8a851c14b400d1e0508bc6ba2500f7ea8bf88bd88b87d167ba4800f7eac41e7365"
              "03d85803d8268b178a85d367b4003bc2740a52569a1e27e02183c4048bc6ba2500f7ea8bd8808fbb6701c646fb01"
              "c45e08268b470a8946fe268b470c8946fc8d46fc508d46fe509aa200bd4683c404b4000bc0ff76fcff76fe569a29"
              "41e02183c406807efb00741b8bc6ba2500f7ea8bd88b87bc67c1e003c41eb76703d826806705bf8bc6ba2500f7ea"
              "8bf88bd88b87c567c1e804508bc6ba1300f7ea8bc8ba493f8bd88ec258268987a3088b85c767c1e8048bd9ba493f"
              "8ec2268987a508b8493f8ec026c787a7080f006a01569aae10401d83c4045f5ec9cb"),
          bytes.fromhex(
              "03e97b00569a0818e02183c402909090909090b8493fe8ce00eb1fbbcb0639fb7411668b87c567663b85c5677505"
              "6bde04ebba83eb2579e6eb45260fb65f1f83fb07760231db0fb6871c1401c0c41e736501c36b85d1674801c3268b"
              "170fb685d367c646fb0139d0740e5256909090909a1e27e02183c404808dbb6701eb0c807efa000f85ab00c646fb"
              "00c45e082666ff770a668f46fc8d46fe5048485090909090909aa200bd46668b46fc66503401668985c567569a29"
              "41e02183c40a807efb0074128b85bc67c1e003c41eb76701c326806705bf6bde13668b85c56766c1e80480e40feb"
              "148ec06bde03266b87340c31c41ec91901c3c39090ba493f8ec226668987a308eb1658d066fa7424e90affba493f"
              "90909090909090ba493f26c787a7080f006a015690909aae10401d58ebd65f5ec9cb")),
    # The menu button's flames, the dark words at PICK A PSIONIC POWER (here E3h, 36 of 63, made E0h, 58) and the DAM
    # line over its frame: Shattered Lands' three, gamepatch.py
    Patch("map_button_out", 0x1DF74, bytes.fromhex("0100"), bytes.fromhex("0000")),
    Patch("power_words_1", 0x93D71, bytes.fromhex("e300"), bytes.fromhex("e000")),
    Patch("power_words_2", 0x9419A, bytes.fromhex("e300"), bytes.fromhex("e000")),
    Patch("power_words_3", 0x942A1, bytes.fromhex("e300"), bytes.fromhex("e000")),
    Patch("view_dam_place", 0x9874D, bytes.fromhex("c700"), bytes.fromhex("c100")),
    # Somebody sent off the map's edge with no way there stopped the game (Shattered Lands' 205ACh, gamepatch.py)
    Patch("no_way_ends", 0x23E5C, bytes.fromhex("c646eb01c646e901"), bytes.fromhex("c646e901e958fd90")),
    # SPLIT with a full backpack: the routine for the half (77AE9h) answers -1 for no room, as a byte, and its caller
    # widened it with "mov ah,0", so 255 was taken for a cell and drawn from outside the table: "cbw / nop"
    # (ElWardoLoco's finding; Shattered Lands' keeps the word: 6CB90h)
    Patch("split_no_room", 0x753A7, bytes.fromhex("b400"), bytes.fromhex("9890")),
    # A picture ending just above what is drawn left a line across the ground, a dot high, of whatever memory held after
    # it: the two routines that draw the planar pictures (whole and mirrored) left out only what ends higher still ("jl",
    # now "jle"). Shattered Lands draws its pictures a row at a time and has no such line
    Patch("stray_line", 0x1941D, bytes.fromhex("0f8cc706"), bytes.fromhex("0f8ec706")),
    Patch("stray_line_mirrored", 0x1A2E8, bytes.fromhex("0f8c5105"), bytes.fromhex("0f8e5105")),
    # A character the player made in Shattered Lands and brought over (by the game's import or by ours) turned the
    # game's difficulty to Hideous without a word: the routine that seats a member (58F0Ah) sets it to 3 for a
    # character number past 7FEBh, the first twenty that game gives. The jump over the store is always taken: the player's own setting stays
    # (logs/2026-12-26-import-difficulty.md)
    Patch("import_keeps_difficulty", 0x58F16, bytes.fromhex("7e06"), bytes.fromhex("eb06")),
    # A new member of two classes keeps the level its experience pays for: the pass that adds it (6C44Bh) read the
    # classes' bits from the other end, so the first of two was never asked and the empty third was. A druid with a
    # gladiator, preserver or ranger started at 6th level with a 7th's experience: the first pass's 4 >> n
    # (ElWardoLoco's finding)
    Patch("two_class_level_bit", 0x6C44F, bytes.fromhex("ba0100"), bytes.fromhex("ba0400")),
    Patch("two_class_level_shift", 0x6C455, bytes.fromhex("d3e2"), bytes.fromhex("d3fa")),
    # ElWardoLoco's findings of 2026-12-27 (Preserver Engine), each read and played here
    # (logs/2026-12-27-wards-wake-faults.md):
    # Protection from Evil 10' Radius shielded nobody but its holder: each round it looks for those near (568h:D4h), whose
    # third word is a mask of sides, with the holder's side itself: 0 for the party, so nobody. 1 << the side, the
    # record's two pushes (27 bytes, 2 to spare)
    Patch("evil_radius_side", 0x8202D, bytes.fromhex("268a4715b400506a288bde6bdb25ffb7c7678bde6bdb25ffb7c567"),
          bytes.fromhex("268a4f15b80100d3e0506a288bde6bdb25ffb7c767ffb7c5679090")),
    # Power Word, Stun kept its time (the dice's rounds x 60) in a signed byte: 240 was -16, sixteen charges nothing ever
    # spent, and most others too short. The product goes on as the word it is; over 90 hit points, where the dice are
    # passed by, the game gave a time of 0: now nothing at all (7Dh's distance to the "jmp" out at 65A1Ah)
    Patch("word_stun_over", 0x659FD, bytes.fromhex("7d14"), bytes.fromhex("7d1b")),
    Patch("word_stun_time", 0x65A10, bytes.fromhex("8846f16a008a46f198660fbfc06650"),
          bytes.fromhex("660fbfc06a006650eb05e915109090")),
    # Anti-Magic Shell never stood: once up, its case ends every spell on its target, a kind of effect at a time (0 to 112),
    # and with it the shell (kind 4), added a moment before (played 2026-12-27). And it asked the spell of the entry
    # numbered as the kind, not of the entry found (AX, -1 none), so what stayed went by what lay in the table. The entry
    # found now, and kind 4 passed by: "mov bx,ax / inc bx / jz next / dec bx / imul bx,bx,10 / cmp byte [bp-2],4 / je next"
    Patch("shell_stands", 0x65DEC, bytes.fromhex("8946ee837eeeff742b8b5efe6bdb0a"),
          bytes.fromhex("8bd843742f4b6bdb0a807efe047425")),
    # The condition a creature is named by is meant to be its gravest: each kind's
    # weight (7A5A7h) is where it stands in a run of "inc dx", which the sequel's compiler made 98 jumps to one, so
    # all weigh 1 and the first found won. Shattered Lands' run (71F54h) again
    Patch("condition_weights", 0x7A5BF, CONDITION_JUMPS, CONDITION_RUN),
    # A bar's length (7AC83h: the number x 164 / the most / 2, without a sign) was full for a creature below 0 hit points:
    # none below 0, and x 82 at once (33 bytes; Shattered Lands' 725ECh)
    # And the number is first held to the most, without a sign again, by the box of a look (jae made jge) and here (jbe
    # made jle): below 0 became the most
    Patch("bar_box_signed", 0x64023, bytes.fromhex("7305"), bytes.fromhex("7d05")),
    Patch("bar_most_signed", 0x7AC97, bytes.fromhex("7606"), bytes.fromhex("7e06")),
    Patch("bar_below_nothing", 0x7AD17, gamepatch.BAR_LENGTH, gamepatch.BAR_LENGTH_SIGNED),
    # Breaking free of a hold (Spider Strand, an engulfing elemental or shambling mound, an earth drake's or Lungs of Water's
    # smothering): the game has AD&D's bend bars chance by STR (0, 1, 2, 7, 10, 13, 25, 50, 95, 99) and let go on a d100 of
    # that much or more, so STR 11 was free at once and STR 25 hardly ever: on that much or less (jl made jg), the
    # owner's choice of 2026-12-27 for all of them
    Patch("bend_bars", 0x82D9E, bytes.fromhex("7c05"), bytes.fromhex("7f05")),
    # A save's GREQ chunk is ten bytes at DS:444Fh, and nine were written: the last says which picture a lost fight ends with
    # (REQUEST 19 and 35)
    Patch("greq_whole", 0x7D8C9, bytes.fromhex("666a09"), bytes.fromhex("666a0a")),
    # Who stands in which laid area (a web, a cloud) is SAVE 25, but how many such pairs there are (DS:2102h) was in no
    # chunk: after a load a creature in one was in none, so its end left the web's effect on (played). The
    # word beside it, the count of the effects, is SAVE 26: four bytes of it now for two. A chunk is read whole, so a save
    # of either kind loads in either game, the mod's or the plain one
    Patch("area_pairs", 0x445E4, bytes.fromhex("02000000"), bytes.fromhex("04000000")),
    Patch("copy_source_first", 0x3A6BD, gamepatch.COPY_OPENS, gamepatch.COPY_OPENS_SOURCE_FIRST),
    Patch("copy_way_out", 0x3A7A5, gamepatch.COPY_OUT, gamepatch.COPY_OUT_FROM_BP),
    # No save is begun on a disk with no room for it (Shattered Lands' 6917Dh, gamepatch.disk_checks)
    Patch("save_needs_room", 0x70C4D,
          *gamepatch.disk_checks(0x1702, 0x1715, bytes.fromhex("9a2a006005"), 0x70CE5 - 0x70C4D)),
    # A save that failed left the working file open (DS:167Ah 1), and the saves after it couldn't be read, though the game said
    # GAME SAVED: closed whatever came before (Shattered Lands' 691BDh, gamepatch.py): "mov [bp-2],al / push cs / call close /
    # and [bp-2],al / jz out"
    Patch("save_always_closed", 0x70C8D, bytes.fromhex("0ac07454807eff007408900ee8ba0d8846fe807efe007444"),
          bytes.fromhex("8846fe0ee8c20d2046fe7450") + b"\x90" * 12),
    # A body the party has put something in stays (Shattered Lands' body_used, gamepatch.py: its putting routine 60AF0h,
    # the container DS:05D6h, 40h in the first byte of a map record): the sequel's clearing of its bodies (object -2200, 71869h)
    # skips it
    Patch("body_used", 0x60B3E,
          bytes.fromhex("8bc833d23bd17d178bda6bdb0ab8a0038ec02683bf4200017405423bd17ce98bda6bdb0ab8a0038ec0268b87"
                      "44008946fcff76fe5666ff3610426aff5268a0036840009a8c28c80083c4100ac0741b8b46fc6bc017c41ec1"
                      "1903d88a4606fec026884713c706341affff5ec9cb"),
          bytes.fromhex("999131dbeb07808fbb6740eb5db8a0038ec0e30d26837f4201740683c30a42e2f3eb0490b8a0036a0456268b"
                      "774466ff3610426aff529090909090909068a0036840009a8c28c80083c41008c0741b6bf617c41ec1198a46"
                      "064026884013830e341aff6b1ed60525eb9c5ec9cb")),
    Patch("bodies_kept", 0x71881, bytes.fromhex("250700"), bytes.fromhex("254700")),
    # Keys that close a box, as Shattered Lands' (gamepatch, KEYS THAT CLOSE A BOX): a talk's window with one reply, the Look box
    # (its way out one byte nearer: the test before it is of a byte here) and the defeat window
    Patch("one_reply_keys", 0x88934,
          bytes.fromhex("c746fe000033ff8b46063d01007503e9a2033d02007503e9c8003d06007403e989038b46128946f4b90d00bb"
                        "1e142e8b073b46f4740883c302e2f3e96d032eff671ae96f01"),
          bytes.fromhex("31ff897efe8b4606487503e9a603487503e9ce002c0475268b4612b90d00bb1c1443432e3b07e0f974172c0d"
                        "3c1376052c2498eb5c803e2263010f846700e96a032eff671a")),
    Patch("reply_numbers", 0x889B1,
          bytes.fromhex("7423e929031e683d261e6823639a9640000083c4080bc0740fe91203ff46feff46feff46feff46fe"),
          bytes.fromhex("7403e929038a4612402401eb1898eb0200002c313c05720d3a06226373202c04a22163b0048946fe")),
    Patch("reply_number_keys", 0x88D38,
          bytes.fromhex("d910d610d310d010cd10b610b610"),
          bytes.fromhex("be10be10be10be10be109f109f10")),
    Patch("look_box_keys", 0x637A2,
          bytes.fromhex("837e06017503e93d05837e06057403e9a0028b46083d603b7403e920058b460a8946f2b90600bb530c2e8b07"
                      "3b46f2740883c302e2f3e904052eff670c"),
          bytes.fromhex("8b4606480f843e052c047411480f85a1028a46122c0d3c137632e92005817e08603b75f68b460abb510cb906"
                      "0043432e3b07e0f975e42eff670c909090")),
    Patch("look_box_hears", 0x636AF, bytes.fromhex("83c40c66ff3631149a0d06400183c4048bde6bdb03b888038ec02680bf330c01"),
          bytes.fromhex("6bfe0366ff3631149a0d06400183c40c668f06f1a0b888038ec02680bd330c01")),
    Patch("field_escape", 0x369F2, bytes.fromhex("c45e0626f78796000800742026837f18007419ff760853900ee8460483c404c45e06268b4718a301a1e92e01c45e0626f78796000400752ee91f01"),
          bytes.fromhex("c45e06268a879600a8087427268b4f18e321890e01a1eb0ac45e0626807f207d741506530ee83a0483c40489f883e002e92901a804752fe9200190")),
    Patch("field_escape_key", 0x36B9A, bytes.fromhex("a50e"), bytes.fromhex("5a0e")),
    Patch("field_escape_on", 0x2F962, bytes.fromhex("3dffff7503e93bff833e01a1007503e954ffc45e0aa101a126894702"),
          bytes.fromhex("407503e93dff3c03742da101a109c07503e952ffc45e0a2689470290")),
    Patch("defeat_keys", 0x89CC3,
          bytes.fromhex("168d46e450b890048ec06626ff3600009a5408380183c4080bc0b890048ec06626833e0000007405"),
          bytes.fromhex("168d46e450b890048ec06626ff3600009a7d09380183c4080bc0b89004807ee403740a9090909090")),
    # A talk's answer added up in a byte that stays, for the Journal (Shattered Lands' 7D9A2h, gamepatch.py; ravlog's REPLY_SUM)
    Patch("reply_kept", 0x88914, bytes.fromhex("c606226300a0ba25020621638846ffc606ba25fffec0"),
          bytes.fromhex("a0ba25020621634000065365c606226300c606ba25ff")),
    # "Feebleminded" under a portrait shown as its first six letters, "Feeble", so that two side by side don't run
    # together (Shattered Lands' 71DBBh, gamepatch.py): "status_feeble_word" picks how many letters are copied, in the room
    # the status's record looked up twice took
    Patch("status_feeble", 0x7A457, bytes.fromhex("6a508bc26bc01f"), bytes.fromhex("ebcd6a506bc21f")),
    Patch("status_feeble_word", 0x7A422, bytes.fromhex("6a508bc76bc0318b1ec91903d8"),
          bytes.fromhex("6a50eb0980fa25752e6a07eb2c")),
    # "Cannot Move" under two portraits side by side ran together (two members raised by Raise Dead, or caught in a web):
    # the effect's name (66) made "Stuck", Shattered Lands' own word for it
    Patch("cannot_move_name", 0x4226E, b"Cannot Move", b"Stuck\0\0\0\0\0\0"),
    # Raise Dead's message when it fails, "Blew Con roll, permanantly dead": its slip of spelling
    Patch("raise_fails_spelling", 0x4D9B3, b"permanantly", b"permanently"),
    # Two texts joined that don't fit ended at the wrong byte (26410h: the end counted from the buffer's start, by the
    # length still free): the end of what strncat's kin wrote, in DX:AX
    Patch("join_cut", 0x26410, bytes.fromhex("c45e0626c640ff00"), bytes.fromhex("8ec28bd826c60000")),
    # Turning the music or the sound off let go of nine records of twenty bytes where the program has one: the other
    # eight's words are other things'
    Patch("synth_one_record", 0x3BB90, bytes.fromhex("09"), bytes.fromhex("01")),
    # A fight's track for a party at step 8 of 10 (two ninths to a third of its hit points left): the third list's test let
    # only 9 and 10 through, so the first row of the first list played, whatever the area (jle made jl)
    Patch("fight_track_step", 0x1D7D7, bytes.fromhex("7e0c"), bytes.fromhex("7c0c")),
    # The CD's quiet tunes, for walking once the area's own is over: DJ.DAT has their rows (kind 2) and the routine their
    # pauses, but its first test sent that state away (jne made jmp), the owner's choice of 2026-12-27
    Patch("quiet_tunes", 0x1D583, bytes.fromhex("7503"), bytes.fromhex("eb03")),
    # With two CD drives there was no music from the disc: the start asked for a count of exactly 1 (jne made jb)
    Patch("second_cd", 0x1BE66, bytes.fromhex("75"), bytes.fromhex("72")),
    # The last switch of the options stayed live under the help page: both loops over them stopped one short
    Patch("help_last_switch", 0x8BB2A, bytes.fromhex("b5"), bytes.fromhex("b6")),
    Patch("help_last_switch_back", 0x8BC74, bytes.fromhex("b5"), bytes.fromhex("b6")),
    # Resist Fire, Resist Cold, Protection from Fire and from Lightning and Fire Shield never halved a spell
    # (the walkthrough's bugs, 2026-11-28): the damage routine's halving (85178h, SL's 7B56Fh) halves when every
    # kind the spell does (its record's +1Ah, magic aside) is one the target's effects guard it from, but its
    # "test [bp+0Ch],ax / jz" (85184h) halves only when the spell does some OTHER kind too, where SL's has
    # jnz: a Fireball or a Cone of Cold was never halved, a fire-and-crushing spell was. jz made jnz.
    Patch("protection_halves", 0x85187, bytes.fromhex("7409"), bytes.fromhex("7509")),
    # Energy Control shut out every spell with no kind of damage, a heal too (the walkthrough's bug): the
    # damage routine's percentage (85052h) is 0 under the power (+9 4) when the spell's kinds are none but
    # fire, cold, electricity and magic, "test [bp+0Ch],0FD79h / jnz", and a kind of 0 is none but those; the
    # same code in SL (gamepatch "energy_kinds"). Now the kinds go through ax, 0 skips it, and the power's
    # "xor si,si" is the routine's own at 851BEh (ES:BX already the target, from 8516Bh)
    Patch("energy_kinds", 0x85192, bytes.fromhex("f7460c79fd750cc45e0826f6470904740233f6"),
          bytes.fromhex("8b460ca979fd750b85c0740726f647090475" + "19")),
    # The keyboard interrupt's guard against a second one (39E15h), which never held: a key pressed as another was
    # being read stopped every key and click for good (gamepatch "keys_once", the same code)
    Patch("keys_once", 0x39E1E, bytes.fromhex("2ef606100000"), bytes.fromhex("2ef606100001")),
    # A "%" typed in a box (the save window's name) read as an order by the print routine (SL's typed_percent, the
    # same bytes at 36A8Fh)
    _sl("typed_percent", 0x36A8F),
    # The powers left to pick, beside EXIT, drawn as a button in use (SL's pk_left_seen)
    Patch("pk_left_seen", 0x93CFB, bytes.fromhex("6a01"), bytes.fromhex("6a00")),
    # Detonate never offered at a level up (the walkthrough's bugs): the psionicists' pop-up lists a
    # discipline's powers through 93DA6h (a power's discipline, the power 0-33 its record 235 on), whose
    # "or ax,ax / jle" (93DB1h) skips the 235 for power 0, Detonate, so its discipline was -1 and it never
    # listed; the program's other copy of the routine (62043h) has jl. jle made jl (DSCLOG2's PSI_GRANT
    # already gives Detonate at creation where the game's table does)
    Patch("detonate_listed", 0x93DB3, bytes.fromhex("7e03"), bytes.fromhex("7c03")),
    # A weapon whose power is a spell spent a charge each time a hit cast it and was gone at its last (the
    # walkthrough's bugs: Life Stealer, El's Drinker, a transferred Dagolar's Dagger...): the hit's cast
    # (5D281h) ends with the use routine (5F0h:B6h, 7A843h) given 2, which takes a charge off (7A942h) and
    # destroys the item at none (5F8h:43h) unless its type's +0Bh has 2 and it was given 2. Shattered Lands'
    # hit casts the weapon's spell with no use at all (its 58BAFh), so never spends one; its use routine
    # (721E4h) only skips a type with 2, given anything. "test [es:bx+0Bh],2 / jz" (7A929h) made to fall through
    # to the "given 2" test: a hit's cast spends nothing; a use from the USE screen (given 1) as before,
    # as Shattered Lands' (a wand's charges, its last one the wand). DSCLOG2's IB_CHARGES shows no charges on
    # a weapon's box (TYPE_DICE) in step.
    Patch("hit_spends_none", 0x7A92E, bytes.fromhex("7406"), bytes.fromhex("9090")),
    # An item's ability score or movement (its powers 140h-147h: the item's +0Eh word, ITEMS.md) as Shattered
    # Lands' on a weapon held too (Draketooth's STR +3, Dag's Dagger's CHA +1 while wielded): the ability routine
    # (628h:39h, 8527Bh) counted an item only when 568h:7Fh (5D6F0h: the top container an item sits in) said 10h,
    # the worn gear; the hands are 11h (5D73Bh's count of hands used tests 11h), the pack 4. Its "cmp ax,10h / je
    # / jmp" (8548Fh) made "or al,1 / cmp al,11h / jne" to the loop's own way on (8547Dh, "jmp 856A5h"): 10h or
    # 11h counts. The AC and the other two callers keep 10h (a shield's AC is counted as worn gear already).
    Patch("held_scores", 0x8548F, bytes.fromhex("3d10007403e90e02"), bytes.fromhex("0c013c1175e89090")),
    # What each worn thing adds to movement (8527Bh, powers 147h), and the sum never under 1: with the books' movement of 6
    # (bookmoves.py) a dwarf or halfling in all of Promere's Armor, 7 less, had -1, which a turn's start reads as 255.
    # The code for the armour's three objects stood three times over; written once it leaves the room
    # (dos/rav_number_mixups.asm, PART 12)
    Patch("item_moves", 0x855F3, bytes.fromhex(
          "3d240375158b46fa6bc031c41ec91903d8268a471304fee988008bdf6bdb0a8d86d4fc03d88b076bc017c41ec11903d8"
          "268b079933c22bc23d23037502ebc68bdf6bdb0a8d86d4fc03d88b076bc017c41ec11903d8268b079933c22bc23d2203"
          "75148b46fa6bc031c41ec91903d8268a471304fdeb2c8bdf6bdb0a8d86d4fc03d88b076bc017c41ec11903d88b46fa6b"
          "c03106c436c91903f0268a4413072602470e8b56fa6bd231c41ec91903da26884713473b7efe7d03"), bytes.fromhex(
          "268a570e3d2203740e3d230374053d24037506b2feeb02b2fde87b0026005713e98f0090909090909090909090909090"
          "909090909090909090909090909090909090909090909090909090909090909090909090909090909090909090909090"
          "90909090909090909090909090909090909090909090909090909090909090909090909090e80f0026807f13007d0526"
          "c6471301e924008b46fa6bc031c41ec91901c3c39090909090909090909090909090473b7efe7dcd")),
    # The intellect devourers as the Monstrous Manual has them (user, 2026-11-28): the game's took no harm from
    # any weapon (class 11) or one under +3 (12); now only a weapon of +3 or better harms one, 1 point a hit, a
    # spell does 1 point a die (energy containment always on), Death Spell slays one a time in four, Power Word
    # Kill always, and Protection from Evil keeps one at bay. DSCLOG2 knows a devourer by its name (DV_IS), so a
    # game saved where they stand gets the rules too; their objects also get resistance class 17
    # (DEVOURER_CLASS, objects_fixed), whose mask (DS:25AAh, 400h: psionic attacks, no creature had it) is made
    # 0. DSCLOG2's DV_DICE (the spell damage roll's "add di,ax / or si,si", 80363h) counts the dice, DV_HIT (the
    # effect routine's "mov [es:bx],ax" after the resistance, 6526Ah) sets a devourer's damage and stops its
    # blows on the protected; DV_KILL (Death Spell's slaying, 86EC7h) rolls its chance on a devourer
    Patch("devourer_class", 0x4F5AA, bytes.fromhex("0004"), bytes.fromhex("0000")),
    Patch("devourer_dice", 0x80363, bytes.fromhex("03f80bf6"), _site(DV_DICE_SITE, 4)),
    Patch("devourer_hit", 0x6526A, bytes.fromhex("268907"), _site(DV_HIT_SITE, 3)),
    Patch("devourer_death", 0x86EC7, bytes.fromhex("6668ffff1027"), _site(DV_KILL_SITE, 6)),
    # A spell of more shots than one (Hold Person, Magical Stone, Hold Undead) is spent after its last shot or on
    # a cancel (5F0h:B6h(1), 7A843h); a new cast's start (92EA2h) zeroed the shots taken (DS:9BE6h), so casting
    # again (C, or I for a scroll) before the last shot kept the slot, the scroll or the charge (the walkthrough's
    # bug; Shattered Lands crosses the USE screen's icons out after a shot). DSCLOG2's MS_SETUP (at the start's
    # "mov si,[bp+6]") spends the same member's earlier cast first; MS_SPEND (the spender's "cmp byte
    # [6275h],0FFh") spends a cast cancelled after a shot (the right-click gave 0, 6A061h: Shattered Lands' bug
    # too, gamepatch's "ms_spend") and marks it spent
    Patch("ms_setup", 0x92EA7, bytes.fromhex("8b7606"), _site(MS_SETUP_SITE, 3)),
    Patch("ms_spend", 0x7A846, bytes.fromhex("803e7562ff"), _site(MS_SPEND_SITE, 5)),
    # Waters of Life as Shattered Lands' Water of Life and the manual have it: the creature's wounds pass to the
    # caster, who keeps 5 hit points (the sequel's simply heals: it takes poison off and runs Heal's code). The
    # spell switch (656D0h: 81 numbers at the module's CS:28C1h, their handlers 0A2h on) sends 215 to its own
    # handler (2060h); made Lend Health's (21EAh, 253's and Altruism's), as Shattered Lands' DSCLOG sends its
    # Water of Life (PROBE_GRACE_CAST). With the manual's spells (RAV_SPELLS_MANUAL).
    Patch("water_of_life_lends", 0x66CA9, bytes.fromhex("6020"), bytes.fromhex("ea21")),
    # Remove Curse (157) ends Bestow Curse's Cursed (22), as Shattered Lands' remove_curse_ends_curse (Daaki's
    # choice, 2026-12-06): its handler (66311h, the spells' switch at 656D6h) only put a lowered STR back. The
    # same test, shorter, then Cursed taken off by the end of the loop over the effects at 6615Dh ("push ax / push
    # di / call far" the routine that ends an effect), its count 70h made 71h, so it leaves for the handler's end
    Patch("remove_curse_ends_curse_rav", 0x66311, bytes.fromhex(
        "c45ef6268a4719c45efa263a47157203e90e07268a4715c45ef626884719e9fa06"), bytes.fromhex(
        "c45efa268a4715c45ef626384719730426884719c746fe7000b016e92efe909090")),
    # ... and Dispel Magic no longer ends it, as Shattered Lands' dispel_skips_curse: its loop over the effects
    # (66080h) skips the ten its table lists (CS:2881h, file 66B61h), each sent to the same skip (66106h); the
    # dispatch made a plain jump there, the eleventh key Cursed (22, in the first of the words after the ten)
    Patch("dispel_skips_curse_count_rav", 0x660A5, bytes.fromhex("b90a00"), bytes.fromhex("b90b00")),
    Patch("dispel_skips_curse_jump_rav", 0x660BA, bytes.fromhex("2eff6714"), bytes.fromhex("eb4a9090")),
    Patch("dispel_skips_curse_key_rav", 0x66B75, bytes.fromhex("261e"), bytes.fromhex("1600")),
    # ... nor Bless, as Shattered Lands' bless_keeps_curse: the clashes' switch (82280h, CS:0FB4h, file 82724h) sent
    # Blessed (9) to "Cursed on it: ended" (823ACh); its word made the switch's "no clash" (8268Eh)
    Patch("bless_keeps_curse_rav", 0x8274A, bytes.fromhex("3c0c"), bytes.fromhex("1e0f")),
    # a member added from the roster (the ADD screen, 58CB5h) wears its items with no spell on, the
    # game putting one on only as an item is readied: DSCLOG2's JOIN_READY readies each worn item with
    # a spell (77C1Ah) at "cmp byte [13FAh],0" (58D81h), right after the character's CHAR is loaded
    Patch("join_ready", 0x58D81, bytes.fromhex("803efa1300"), _site(47, 5)),
    # the Tome of Understanding (SL's tome, DSCLOG's PROBE_TOME), as the transfer makes it (ravtransfer's
    # WOTR_TOME_SPELL): DSCLOG2's TOME at "dec word [bp-4]" (999CDh) where a scroll's clicked icon reads
    # the item's power, a point of WIS for the reader and the tome used up
    Patch("tome", 0x999CD, bytes.fromhex("ff4efc"), _site(48, 3)),
    # the spell's icon in a spellbook's box takes a click for a Shinobi and a thief past 20th too (SL's scroll_use):
    # DSCLOG2's BOOK_USE at the class test as the box opens (75BE6h: "test es:[bx+0Ch],ax"), the same site
    Patch("book_use", 0x75BE6, bytes.fromhex("2685470c"), _site(48, 4)),
    # The two sound numbers on a sheet, +3Ch and +3Eh (SL's +42h and +44h), read as words, though the
    # bytes above them are the mod's (the transfer's kit byte +3Dh and second sphere / new spells +3Fh,
    # SL's +43h and +45h: kitpages.KIT_BYTE, kits.SPHERE2 in ravlog's layout): the low byte alone, as
    # SL's sound_42 and sound_44 (DSCLOG's PROBE_SOUND_*), but in place, no helper code: "xor ax,ax /
    # or al,es:[bx+N]" (ZF as the game's "or ax,ax" had it), then the game's own move. These are the
    # sequel's only reads of +3Ch..+3Fh (every decode of the program with those displacements, ES or
    # not, 2026-11-24; the other two, 8ACB7h and 8ADA5h, read +3Ch as a byte already). A kit in +3Dh read
    # whole made sound 100h or 8100h, "Mel Fatal Error" (playtest/logs/2026-11-24-ravager-quit-hunt.md).
    # A member's turn in a fight (6012Ah in the image: "mov dx,es:[bx+3Ch] / mov ax,dx / or ax,ax",
    # 62h when 0, pushed to the sound routine B8h:0A22h):
    Patch("sound_3c", 0x65333, bytes.fromhex("268b573c8bc20bc0"), bytes.fromhex("33c0260a473c8bd0")),
    # ... and 89859h in the image ("mov ax,es:[bx+3Eh] / mov [bp-4],ax / or ax,ax", its low byte pushed)
    Patch("sound_3e", 0x8EA59, bytes.fromhex("268b473e8946fc0bc0"), bytes.fromhex("33c0260a473e8946fc")),
    # The 48h sheet (SHEET_SIZE, above): the strides,
    *(_stride(at) for at in SHEET_STRIDES),
    # ... the loop over the party's four sheets at 1C57Bh in the image ("add di,42h", beside the
    # creatures' "add si,31h"),
    Patch("sheet_party_loop", 0x2177B, bytes.fromhex("83c742"), bytes.fromhex("83c748")),
    # ... the table's allocation (6DE4Dh: "push dword 462h" to the far heap's 1D0h:8, 17 sheets, its
    # pointer to [19C5h]; freed at 6E0D5h, no size there): 17 x 48h,
    Patch("sheet_table", 0x7304D, bytes.fromhex("666862040000"), bytes.fromhex("6668c8040000")),
    # ... the record sizes by kind (6DD62h: "mov word es:[616Dh],42h" in 6D0h's table at 6169h, the
    # sheets' beside the items' 17h and the creatures' 31h; the record writer at 1F6BDh puts it in a
    # record's header, and the generic accessors at AA46h, AB66h, AC46h, 1E259h and 1F6AEh step by it):
    # a CHARSAVE or SAVE file's sheet record is written 48h long,
    Patch("sheet_record_size", 0x72F62, bytes.fromhex("26c7066d614200"), bytes.fromhex("26c7066d614800")),
    # ... a sheet record read from a file into its slot (6B17Ch: "push 42h" to memcpy 0:3F5Ah, from
    # the record's data: an ADD from the roster, a map's monsters from OBJEX.GFF's RDFF): 48h, so the
    # files' records must be 48h too (widened: the Loader's OBJEX copy, objects_fixed, and the game
    # folder's files, widen_files),
    Patch("sheet_record_load", 0x7037C, bytes.fromhex("6a42"), bytes.fromhex("6a48")),
    # ... a save game's chunk sizes (a dword table at selector 378h:0, file 3F38h x 16 + 5200h; SAVE 6,
    # the sheets' table, 462h at +14h; a load reads the chunk whole, length -1): 48h x 17,
    Patch("sheet_save_size", 0x44594, bytes.fromhex("62040000"), bytes.fromhex("c8040000")),
    # ... and a character made on the creation screen: its template (360h:29h, 42h bytes, the creature's
    # at 360h:6Bh right after it, so the three copies of 42h between it and a sheet, 6950Bh, 69560h and
    # 69C67h, stay 42h: an edit keeps the sheet's +42h..+47h as they were) copied into a new slot at
    # 69560h, whose last six bytes would be the slot's last owner's: DSCLOG2's NEW_SHEET clears them at
    # the "add sp,0Ah" after that memcpy (6957Dh in the image).
    Patch("sheet_new_tail", 0x6E77D, bytes.fromhex("83c40a"), _site(50, 3)),
    # ... and sheet 4 by a constant offset (no stride: "les bx,[19C5h]" then es:[bx+4 x 42h + field]), the
    # summoned ally's (creature and sheet 4, the slot after the party's four): the summoning spells'
    # routine (81515h in the image: Conjure Elemental, Monster Summoning, Dustdevil...) gives it race 0Eh
    # (+12h) and 4 at +36h, Mordenkainen's Sword (58h, 814A1h) its level (+1Eh), Bigby's Clenched Fist (5Ch)
    # the caster's +08h in its +08h and +0Ah. Left 42h-based they went to sheet 3's +38h, +3Ah and +42h and
    # sheet 4's +06h and +1Eh (found hunting the "Illegal Op (gpl=49)" quit in Tyr's ambush, though not
    # its cause, spell_hit_immune: playtest/logs/2026-11-25-ravager-illegal-op.md). Each 4 x 48h + field:
    *(_sheet4(at, opcode, field, imm) for at, opcode, field, imm in SHEET4_FIELDS),
    # The summoning spells' creatures (the routine's "mov si,creature" for each roll, 86715h on): four rolls named
    # creatures the game has no record of (no OJFF or RDFF in OBJEX.GFF), so summoned nothing: Monster Summoning
    # IV's 6 (228h) a Giant Snake (190h, its 1), V's 1-3 (1A5h) an Obsidian Golem (21Ch, the routine's own for a
    # roll past the table), its 8 (1C4h) a Magma Golem (19Eh) and its 9 (1C5h) an Aurumvorax (209h). VI, VII and
    # Bigby's Clenched Fist, which the switch has no case for: DSCLOG2's SUMMONS FIXED (in HS_SUMMON, site 168)
    *(Patch(name, at, bytes((0xBE,)) + old.to_bytes(2, "little"), bytes((0xBE,)) + new.to_bytes(2, "little"))
      for name, at, old, new in SUMMON_ROLLS),
    # Thieves as in AD&D (SL's RULE_THIEF_TABLE, always on): a thief skill from AD&D's table and Dark Sun's
    # DEX adjustment, "mov ax,si / shl ax,2 / add dx,ax / mov si,dx" (8C716h, SL's thief_skill at 80307h,
    # the same bytes) made DSCLOG2's site 52 (THIEF_SKILL) and "jc" past the game's DEX formula to its
    # armour and effects (8C795h); and a backstab multiplying the weapon's dice only (SL's stab_times):
    # "push ax / mov ax,[bp-4] / pop dx / imul dx / mov [bp-4],ax" (5D11Bh, SL's 58A80h, the same bytes),
    # DSCLOG2's STAB_TIMES (site 53), the dice from ENL_ROLL (the enlarge_roll patch, SL's stab_roll's
    # site); with the kits (RULE_KITS) an Assassin's multiplier one more there (SL's kit rule, x3 to x6)
    Patch("thief_table", 0x8C716, _SL["thief_skill"].original,
          bytes((0xCD, VEC_SITE, 52, 0x72, 0x8C795 - 0x8C71B)) + b"\x90" * 4),
    Patch("backstab_dice", 0x5D11B, _SL["stab_times"].original, _site(53, 10)),
    # ... and a lock a thief failed out of reach till a level is gained (SL's LOCK_SITE, locks.py): the thief
    # skill check's "mov [bp-2],ax" (8C7E6h, SL's 803D3h: the same routine, 8C7CBh) made DSCLOG2's LOCK_SITE
    # (site 241), LOCK_BARRED the tail's (the header's +2114), written by the Loader (RavDiceLog._locks_pass)
    Patch("lock_site", 0x8C7E6, bytes.fromhex("8946fe"), _site(241, 3)),
    # Two of Shattered Lands' fixes of the game's own bugs, the sequel's code the same (GAME-BUGS.md; no helper
    # code). An archer's pointer showed "can't shoot" once any shot of the round was made: the pointer's missile
    # test (20486h, SL's 1D657h) refused any count but 0 of the round's attacks (selector 308h +184h, SL's
    # +181h), which the attack makes 63h once all are made (5D33Ch) and lets another go under (5CAA4h): "cmp
    # byte es:[si+184h],0 / jnz" made "cmp ...,63h / jnl" (SL's shots_left)
    # ... the gladiator's armour optimisation (AC 1 better a 5 levels) given with no armour on: the AC routine's
    # "test word es:[bx+10h],40h" (5D6B3h, SL's gladiator_armour at 58F86h, [bx+12h] there) made DSCLOG2's
    # GL_ARMOUR (site 242): a gladiator only with armour on its arms, legs, head or chest
    Patch("gladiator_armour", 0x5D6B3, bytes.fromhex("26f747104000"), _site(242, 6)),
    # ... the computer's cast gave a spell's two points both the chosen cell's middle, so its walls were a single
    # point: the four pushes (5EE6Bh, SL's ai_wall at 5A38Ch) made DSCLOG2's AI_WALL (site 243: a wall across
    # the line of fire)
    Patch("ai_wall", 0x5EE6B, bytes.fromhex("8b46fcc1e004050800508b46fec1e004050800508b46fcc1e00405080050"
                                            "8b46fec1e00405080050"), _site(243, 0x28)),
    # ... and a creature casts only from the program's thirteen lists: one of the area editor's maps can have a list of
    # its own (areacasts.py, DSCLOG2's OWN SPELLS, SL's own_spells_*: site 188): the list's far pointer wherever it is read,
    # the two tests of a list's number let past, a spell's weight (the choice and the aim), the aim of one for itself, and
    # the caster's step back from a foe close by, which one with a touch spell doesn't take
    *(Patch(f"own_spells_{at:x}", at, bytes.fromhex(code), bytes((0xCD, VEC_SITE, 188, place)) + b"\x90" * (len(code) // 2 - 4))
      for place, code, sites in ((0, "26c49f1400", (0x622A4, 0x622EF, 0x624C2, 0x624E1, 0x62E94, 0x62ED8, 0x62F80, 0x62FC4)),
                                 (1, "268a840000", (0x5EF46, 0x5EF73)), (2, "c746ec0000", (0x5EF8A,)), (3, "837ef6057d74", (0x5BE32,))) for at in sites),
    Patch("own_spells_fill", 0x6225F, bytes.fromhex("3d0d00"), bytes.fromhex("3d7f00")),
    Patch("own_spells_find", 0x624A7, bytes.fromhex("807e060d"), bytes.fromhex("807e067f")),
    # ... and a thri-kreen's claws and bite were crushing, as the game makes every unarmed attack, so a creature
    # crushing weapons can't hurt was safe from them: the melee attack's "cmp word [bp-0Ch],0" (5C86Dh, SL's
    # ns_fist at 58226h) made DSCLOG2's KREEN_CLAWS (site 244: a party thri-kreen's natural attacks edged)
    Patch("kreen_claws", 0x5C86D, bytes.fromhex("837ef400"), _site(244, 4)),
    # ... and a berserk creature's side, rolled anew on each of its computer-run turns, wasn't given back as Berserk
    # (effect 7) ended: the effect routines' add check (0618h:0AF9h) and end (0618h:1017h) have cases for
    # Controlled and Confused (the side kept in the record's +9, then given back), none for Berserk. Their
    # switches' "no case" jumps, "jmp 0F1Eh" (822A1h) and "jmp 12E9h" (827D6h, SL's side_back at 78785h), made
    # DSCLOG2's BERSERK_ADD (site 245: the side kept) and BERSERK_END (site 246: Controlled's case, the side back)
    Patch("berserk_add", 0x822A1, bytes.fromhex("e9ea03"), _site(245, 3)),
    Patch("berserk_end", 0x827D6, bytes.fromhex("e98002"), _site(246, 3)),
    # ... where Aid's hit points go too when it ends (DSCLOG2's AID_ENDS), and by the same site a kill's XP goes to every
    # living member (KILL_SHARE; SL's kill_*: the award 744A4h, the kill 5D9E7h, whose sheet's row, 5DA28h, stays)
    Patch("kill_share", 0x5DA0A, bytes.fromhex("8bc26bc0318b"), bytes.fromhex("268b4704" "eb18")),
    Patch("kill_paid", 0x5DA31, bytes.fromhex("66268b44046633d266f7f38946fc33f6ff76fc56"),
          _site(246, 3) + bytes.fromhex("8946fc" "c746fe") + gamepatch.KILL_MARK + bytes.fromhex("90" "ff76fc" "8bc6" "2403" "50")),
    Patch("kill_rounds", 0x5DA4A, bytes.fromhex("83c4044683fe047cee"), bytes.fromhex("5959" "4e" "79ee" "90909090")),
    Patch("kill_living", 0x744D0, bytes.fromhex("8b46fc6bc031c41ec91903d826807f14027603e996008b46fc6bc0318b1ec91903d8"
                                                "268a4f15b80100d3e0a97100747c"),
          bytes.fromhex("6b46fc31" "c41ec919" "03d8" "268b4714" "8b5e00" "36817ffe") + gamepatch.KILL_MARK
          + bytes.fromhex("740d" "8acc" "b471" "d2ec" "80e401" "3c03" "eb04"  # (the party's sides: bits 0, 4-6)
                          "b401" "3c05" "1ac0" "22c4" "767c")),
    # ... and the same check's start ("mov ax,[bp+0Ah]", its effect's number) asks BERSERK_ADD first whether the thing is
    # Mislead's double: no effect takes hold of it (a mind flayer's Control Body turned it into a foe that could be killed)
    Patch("mislead_no_effect", 0x82288, bytes.fromhex("8b460a"), _site(245, 3)),
    # A fight whose only foe left is one of the party, charmed (SL's fight_over_charmed): the sequel's test for whether
    # a fight goes on (5DC24h) goes through everybody whose side has a foe standing (5B278h) and lists the living
    # creatures of the sides hostile to it, near and in sight (5A920h). A member under Controlled has its caster's
    # side, one of 7-11, so the fight went on against it. Now a member on another side than the party's (0) looks
    # for nobody, nor does anybody who is down (status 3 or more), and one of those listed must be no member (4 or more) or a member on
    # the party's side. The middle of the loop written again, shorter: the same table of hostile sides, the search
    # after it; the NOPs are never reached
    Patch("fight_over_charmed", 0x5DCD5, bytes.fromhex(
              "ff46fc8a46fbb4000bc07403e9d1006a018d86f8fe506a188bc76bc0318b1ec91903d8b80100d3e0a9800f7405b87100eb02"
              "33c0508bc76bc031c41ec91903d8268a4f15b80100d3e0a9580c7405b88401eb0233c05a0bd0528bc76bc031c41ec91903d8"
              "268a4f15b80100d3e0a964097405b80806eb0233c05a0bd0528bc76bc031c41ec91903d826807f15007505b8800feb0233c0"
              "5a0bd0528bc76bc031c41ec91903d826807f150b750433c0eb03b800085a0bd0528bde6bdb258b87c767c1e804508bde6bdb"
              "258b87c567c1e804500ee876cb83c40c0bc07e04c646fb01"),
          bytes.fromhex(
              "ff46fc26807f14030f83d40083fe047d0608c90f85c9009090807efb000f85bf006a028d86f8fe506a18bb0100d3e331d2f7c3"
              "800f740383ca71f7c3580c740481ca8401f7c36409740481ca080608c9750481ca800f80f90b740481ca0008526bde258b87c7"
              "67c1e804508b87c567c1e804500ee8d4cb83c40c89c1e3288d9efafe8b3f83ff047d196bff31033ec9198e06cb1926807d1500"
              "740783c304e2e2eb04c646fb01eb38") + SPIKES_SLOW + b"\x90" * 13),
    # Six faults of the sequel's own that ElWardoLoco found and saw in the game (their matched source;
    # tests/test_ravwardfaults.py). A purchase the shop refuses, because the game's table of things is full, no longer
    # costs anything: the thing is given first (90C1Dh, which leaves with the zero flag set only when it was refused)
    # and paid for after. SL has the same (purchase_refused in gamepatch.py)
    Patch("purchase_refused", 0x90B39, bytes.fromhex(
        "660fb7c3668b56fc660fafd0b8e8028ec0662629165703900ee837071e6843299a6100e80583c40456900ee8b600"
        "59"), bytes.fromhex(
        "6652560ee8dd0059665a7423b8e8028ec06626291657030ee83807901e6843299a6100e80583c404eb1390909090"
        "90")),
    # ... Prayer (effect 48h) cast by a foe: its caster is a thing's number, and was used as a creature record's, so
    # whose side the prayer was on came from another record. Both numbers now go through the things' table, as in SL
    # (the selector words stay where the game fills them in)
    # The sides are asked in three places, a blow's damage here, a saving throw (83843h) and the roll to hit (85A91h in
    # psi_to_hit, psionicbook.py), and compared as they are, so the party's prayer hindered what the party had summoned
    # (side 4, the party's is 0; issue 1943, played 2026-12-30). All three now call 834BEh, the side of thing BX with
    # 4 taken for 0. Shattered Lands gives a summoned creature its summoner's side.
    Patch("prayer_side", 0x834BB, bytes.fromhex(
        "8b5e0c6bdb03b888038ec0268b87340c6bc031c41ec91903d8268a47158bda6bdb0aba70038ec2268b974f026bd2"
        "31c41ec91903da263a4715750346eb014e"),
          bytes.fromhex(
        "eb20906bdb03b888038ec0266b9f340c31c416c91901d3268a47153c047502b000c3b8700326ffb74f028b5e0ce8"
        "d3ff88c15be8cdff38c874024e4e469090")),
    Patch("prayer_side_save", 0x83843, bytes.fromhex(
        "8bda6bdb0ab870038ec0268b9f4f026bdb03b888038ec0268b87340c8946fec45ef6268a47158b56fe6bd231c41e"
        "c91903da263a4715750347eb014f"),
          bytes.fromhex(
        "26ffb74f02b8700389f3e86efc88c15b9090b88803e863fc38c874024f4f47eb1b90909090909090909090909090"
        "9090909090909090909090909090")),
    # ... Strength of One (effect 63h): the call that finds a member's sheet put its answer into the loop's own
    # counter, so in a party whose sheets aren't in its members' order some members were never looked at. The answer
    # goes to a word of its own, [bp-0Ch], free here
    Patch("strength_of_one_sheet", 0x8537B, bytes.fromhex("f0"), bytes.fromhex("f4")),
    Patch("strength_of_one_read", 0x85390, bytes.fromhex("f0"), bytes.fromhex("f4")),
    Patch("strength_of_one_take", 0x853A7, bytes.fromhex("f0"), bytes.fromhex("f4")),
    # ... whether the fight goes on asked the awake member's place in the party for a creature record's number
    Patch("fight_member_record", 0x5DC8F, bytes.fromhex("c6"), bytes.fromhex("c7")),
    # ... Rybochka's hold (effects 6Eh on it and 6Fh on the one held): as the hold ended, the list of effects lost
    # whatever stood 110th in it, or its last, whoever's it was. Now 6Eh ends on Rybochka (608h:4Dh, every effect of a
    # kind on somebody) when 6Fh ends; when 6Eh itself ends, its own caller takes it out, so the call asks for a 6Fh
    # on Rybochka, which is never there
    Patch("hold_ends", 0x82883, bytes.fromhex(
        "8bda6bdb0ab870038ec0268b874f028946fe8bfeeb128bda6bdb0ab870038ec0268bbf4f028976fe66686f003e01"
        "57900ee8bf0283c4066a6eff76fe9ac5000806"), bytes.fromhex(
        "6bda0a8bfeb870038ec0268b874f028946fe6a6eeb148bda6bdb0ab870038ec0268bbf4f028976fe6a6f66686f00"
        "3e01570ee8be0283c406ff76fe909a4d000806")),
    # ... and a saving throw a script asks for with a penalty that took it below 0 wrapped round to 200 and more, and
    # saved: compared with its sign now
    Patch("script_save_sign", 0x8DFBD, bytes.fromhex("73"), bytes.fromhex("7d")),
    # Two powers that hurt whoever made the saving throw, by the books (ElWardoLoco asked about both; the user's
    # choice, 2026-12-29; tests/test_ravwardfaults.py). Sunray (power E3h) blinded a creature that saved for half the time: a living
    # one that saves isn't blinded (Player's Handbook p. 235). The branch for a save is never taken now
    Patch("sunray_saved", 0x65760, bytes.fromhex("7503"), bytes.fromhex("9090")),
    # ... and the Magma Golem's fire (power 12Ah: 10d6, half on a save) gave its 3d6 more to those who saved: a failed
    # save is what sets a creature on fire (Terrors Beyond Tyr). "je" made "jne"
    Patch("magma_golem_fire", 0x657C7, bytes.fromhex("74"), bytes.fromhex("75")),
    # Nine more that ElWardoLoco read out: a thing's number (0 to 2Fh) given to a table of creature records (0 to 29h),
    # or the other way round (dos/rav_number_mixups.asm has the pieces, what each does, and where a selector word that
    # the game fills in must stay; tests/test_ravwardfaults.py). For the party the two numbers are the same.
    # Whom a creature the computer plays goes for (5C3EDh): it draws a place in the list of those in reach, and asked
    # that place, not the creature there, who had entranced it and who has Sanctuary; the saving throw against Sanctuary
    # was made with the place's number too, at the level of another sheet. target_sides makes room for the pieces that
    # the five after it and plan_of_thing call, so none of them goes without it
    Patch("target_sides", 0x5C40C, bytes.fromhex(
        "8bc66bc031c41ec91903d8268a4f15b80100d3e0a9800f7405b87100eb0233c0508bc66bc031c41ec91903d8268a4f15b801"
        "00d3e0a9580c7405b88401eb0233c05b0bd8538bc66bc031c41ec91903d8268a4f15b80100d3e0a964097405b80806eb0233"
        "c05b0bd8538bc66bc031c41ec91903d826807f15007505b8800feb0233c05b0bd8538bc66bc031c41ec91903d826807f150b"
        "750433c0eb03b800085b0bd8"), bytes.fromhex(
        "6bc631c41ec91901c3268a4f15ba0100d3e231dbf7c2800f740380cb71f7c2580c740481cb8401f7c26409740481cb080608"
        "c9750481cb800f80f90b740481cb0008eb5e8946fc89c3c1e30201eb8b87fafeb4018946f8c38a5ef8b70039d8c35a8a46f8"
        "b40050ffe26bc631c41ec91901c3268b4704c383fe3073136bde032e8e06f41c268bb7340c6bde0483fe2ac3909090909090"
        "909090909090909090909090")),
    Patch("target_picked", 0x5C51F, bytes.fromhex(
        "8946fcc646f901"), bytes.fromhex(
        "e82eff90909090")),
    Patch("target_entranced", 0x5C547, bytes.fromhex(
        "3b46fc"), bytes.fromhex(
        "e81aff")),
    Patch("target_sanctuary", 0x5C552, bytes.fromhex(
        "ff76fc"), bytes.fromhex(
        "e817ff")),
    Patch("target_level", 0x5C55D, bytes.fromhex(
        "8bd083faff74288bc7"), bytes.fromhex(
        "40742ce812ff909090")),
    Patch("target_saves", 0x5C576, bytes.fromhex(
        "ff76fc"), bytes.fromhex(
        "e8f3fe")),
    # ... an effect that ends (8290Ah) or a power that is done (657FEh) has a creature lose its turn and its target
    # (5B20Eh): that was another creature's, and with no creature behind the power it wrote outside the table
    Patch("plan_of_thing", 0x5B222, bytes.fromhex(
        "8bdec1e302"), bytes.fromhex(
        "e85e12734e")),
    # ... whether a creature breaks free (82C9Fh) went by another's Strength
    Patch("free_strength", 0x82CA3, bytes.fromhex(
        "8b560633f68bc26bc031c41ec91903d826807f19197506be6300e9ce008bc26bc031c41ec91903d826807f19187506be5f00"
        "e9b600"), bytes.fromhex(
        "6b5e06032e8e067504268b97340c31f66bc231c41ec91901c3268a47193c197506be6300e9c4003c187506be5f00e9ba0090"
        "909090")),
    # ... the Tarr, dying, turned round from the way another creature faced (89D95h); two of its turns' places moved
    Patch("tarr_locals", 0x89D98, bytes.fromhex(
        "83ec0656578b7e0666c746fc00000000"), bytes.fromhex(
        "6a006a005056578b7e066bf703909090")),
    Patch("tarr_facing", 0x89DBD, bytes.fromhex(
        "8bc76bc031c41ec91903d8268a471fb4008bd883fb07773dd1e32effa7c10966680000ffff6a025757"), bytes.fromhex(
        "2e8e06e901266b84340c31c41ec91901c3260fb65f1f80e307d1e32effa7c109906aff6a006a025757")),
    Patch("tarr_turns", 0x8A183, bytes.fromhex("1c061c061c06"), bytes.fromhex("1e061e061e06")),
    # The Tarrasque's death scene (89D95h) has 33 pictures with 400 ms after each, and the game's delay is over in about
    # 15 (dos/rav_scene_wait.asm): the first 14 were gone before one was seen. Its three waits are 4 ticks of the BIOS
    # clock now, about a quarter of a second, by the second way to wait that scene_wait adds
    Patch("scene_wait", 0x64FA, bytes.fromhex(
        "558bec83ec0456e8bbff8bf033d28b5e0633c950528b160639a10439e8c0f45b5903c813da895efe894efceb1c3bde731683"
        "7efe0177087223837efc00721d836efc00835efe018bf3e879ff8bd833d23b56fe72d875053b46fc72d15e8be55dcb"), bytes.fromhex(
        "5589e583ec04568b5e0684ff7836e8b4ff89c6a10439f7660601f083d2008956fe8946fceb0c39f37306836efe01722989de"
        "e890ff89c3837efe0077e93b46fc72e4eb1580e77f6a4007268b0e6c0026a16c0029c839d872f65ec9cb9090909090")),
    Patch("tarr_pictures", 0x89ED4, bytes.fromhex("689001"), bytes.fromhex("680480")),
    Patch("tarr_pictures2", 0x89FD8, bytes.fromhex("689001"), bytes.fromhex("680480")),
    Patch("tarr_pictures3", 0x8A050, bytes.fromhex("689001"), bytes.fromhex("680480")),
    # ... a blow asks whether its attacker is in an Anti-Magic Shell by the attacker's thing, as it asks of the target
    Patch("blow_shell", 0x5CF2F, bytes((0x0E,)), bytes((0x18,))),
    # ... Acid Arrow, Pebble to Boulder, Magic Stone, Condense and power 115h with no creature behind them (a trap, a
    # script) rolled to hit with whatever lay past the records as THAC0. They land, as every creature's do there
    # (spell_hit rolls for those)
    Patch("spell_no_caster", 0x84480, bytes((0x72,)), bytes((0xEB,))),
    # ... and Lowered Movement (53h, Spike Growth on a failed save) was asked by nobody: a turn's movement (5B825h) is
    # now a third less, as in the book (Player's Handbook, premium edition, p. 272; the user's choice, 2026-12-31).
    # The piece, SPIKES_SLOW, stands in the room fight_over_charmed left (5DD7Dh)
    Patch("spikes_slow", 0x5B82B, bytes.fromhex("596bc00a"), bytes.fromhex("e84f2590")),
    # ... and its damage (spike_growth_dice) isn't halved by the save, which is against the slowing alone: AX x [bp-6] / 100,
    # what the save and the target's resistance leave of it, in 16 bits for room to put spell 161's half back
    Patch("spike_growth_full", 0x65244, bytes.fromhex(
        "c45e0e26890766260fb7076650668b46fa665a660fafc266bb640000006633d266f7f38b5e0e"), bytes.fromhex(
        "c45e0e81fea100750a807eff00740466d166faf766fab96400f7f19090909090909090909090")),
    # A save file numbered 11 to 99, put in by hand, was read into a place past the list's ten (SL's save_list_ten)
    Patch("save_list_ten", 0x7D4CF, bytes.fromhex("0bf67c42"), bytes.fromhex("3bf77342")),
    # ... and a psionic power that isn't an attack goes to its user, not to the foe it stands against (SL's power_on_self;
    # dos/rav_power_on_self.asm)
    Patch("power_on_self", 0x5F4B2, bytes.fromhex(
        "268a07988946fe6a008b5e086bdb258b87c767c1e804508b5e086bdb258b87c567c1e804506a008bde6bdb258b87c767c1e8"
        "04508bde6bdb258b87c567c1e80450"), bytes.fromhex(
        "260fb60f894efe80f920736d66b81f017086660fa3c87361b1046a006b5e08258b87c767d3e8508b87c567d3e8506a006bde"
        "258b87c767d3e8508b87c567d3e850")),
    Patch("power_on_self_far", 0x5F502, bytes.fromhex(
        "8b5e086bdb258b87c767c1e804508b5e086bdb258b87c567c1e804508bde6bdb258b87c767c1e804508bde6bdb258b87c567"
        "c1e80450"), bytes.fromhex(
        "6b5e08258b87c767c1e804508b87c567c1e804506bde258b87c767c1e804508b87c567c1e80450eb0d897608eb9a90909090"
        "90909090")),
    # ... and it is a defeat when one of the party, under Controlled, is all that stands and a foe lives (SL's
    # charmed_defeat; dos/rav_charmed_defeat.asm). The first cleaning at a fight's end leaves a member's Controlled (20)
    # to the test for a defeat, which asks for it where it asked for Paralyzed (69: the first cleaning takes that off too)
    Patch("charm_kept", 0x85FAF, bytes.fromhex("740b"), bytes.fromhex("eb0b")),
    Patch("charm_asked", 0x5E61D, bytes.fromhex("6a45"), bytes.fromhex("6a14")),
    Patch("charm_noted", 0x5E628, bytes.fromhex("0bc0740b6a45"), bytes.fromhex("8946fe906a14")),
    Patch("charmed_defeat", 0x5E662, bytes.fromhex(
        "268b87340c6bc0318b16cb198b1ec91903d88956fe895efc8e46fe268a4714b4003d0100740a3d020074053d03007529"
        "c45efc26833f017d0726c7070100eb0fc45efc26807f14037405c606fb1300c45efc26c6471401eb17"), bytes.fromhex(
        "6bde318e06cb19031ec919268a4714483c02774526c647140126833f017d0726c7070100eb4a3c027446807efe007420"
        "8b1ec91981c3c400b92c00268a47152c073c04770626833f007f2583c331e2ebc606fb1300eb199090")),
    # Suffocating (100: an earth drake, Lungs of Water) stayed on a member after the fight: the first cleaning at its end takes
    # Cannot Move (66) off everyone (85F12h) and off the party once more (85FD4h), and leaves this out. She fought to
    # escape a drake long dead in the next fight, and lost a point of CON (played 2026-12-28). The second time takes it off
    Patch("suffocating_ends", 0x85FD7, bytes.fromhex("08047503e911016a42"), bytes.fromhex("0c107503e911016a64")),
    # A script's harm to the whole party, taken again for each of them (D01Eh, SL's A45Ah: gamepatch "script_harm_kept"):
    # once a member died of the gas in the Upper Mines, the next lost 223 points for its 50
    Patch("script_harm_kept", 0xD039, bytes.fromhex(
        "668946fcb90200bb280c662e8b07663b46fc740783c304e2f1eb3203c903d92eff6704e985006a00b8133c8ec026ff36b800"), bytes.fromhex(
        "8946fc268b16b8008956fe663dfe7f0000742a663dff7f00000f848e00eb2e909090909090906a00b8133c9090ff76fe9090")),
    Patch("script_harm_kept_each", 0xD0B7, bytes.fromhex("26ff36b800"), bytes.fromhex("ff76fe9090")),
    Patch("script_harm_kept_whom", 0xD0CF, bytes.fromhex("26ff36b400"), bytes.fromhex("ff76fc9090")),
    # ... and a foe hidden only by a cloud, flames or fog (SL's fight_in_cloud_*: the trace is 10354h, the list's routine
    # 5A920h; the test itself asks with 2 in fight_over_charmed above)
    Patch("fight_in_cloud_trace", 0x1c993, bytes.fromhex("b880008b161900f7e203f8033e1700268a0524807405b8ffffeb03b80000"),
          bytes.fromhex("b88000f726190003f8033e1700268a059824e03cc0740402261b008ac490")),
    Patch("fight_in_cloud_from", 0x5aa20, bytes.fromhex("8a4610b4000bc074306a00"), bytes.fromhex("8a5610b6004a7831529090")),
    Patch("fight_in_cloud_to", 0x5aa45, bytes.fromhex("6a00ff7608"), bytes.fromhex("5290ff7608")),
    # Return to the Earth's effect (86) turning its creature to dust once its 3 rounds are over: its end had no case (the
    # table at 82B2Ah, 19 effects and their cases), and nothing but a fight's end took the creature away. It takes the
    # place of Extra Hit Points' (34: Aid, Vampiric Touch, Soothe), whose case only put the effect on again, which it
    # shouldn't (SL's extra_hp_ends): with no case it just ends. The end's caller (7FB63h) is looked at: only from the
    # clock (2C8D5h, back at 50Ah of its segment) is the time up. One dispelled, or on a creature killed another way, does
    # nothing. The damage is 10,000 (5CBE4h: Disintegrate's death, with the script and the award of any other), the call's
    # segment in the place of one the game has there (82959h: an overlay's loader fills in only those).
    Patch("dust_case", 0x82B38, bytes.fromhex("2200"), bytes.fromhex("5600")),
    Patch("dust_ends", 0x82924, bytes.fromhex(
              "8bda6bdb0ab870038ec02680bf5602007f03e920018bda6bdb0a8ec0268a87560226fe8f5602506668580200006a228bda6bdb0ab870038ec026ffb751"),
          bytes.fromhex("eb06" "90909090" "7003" # 82924: jmp 8292Ch, past a word the loader fills in
                        "8b5e00" "36817f020a05" # 8292Ch: mov bx,[bp] / cmp word [ss:bx+2],50Ah
                        "7527"                  # jne 8295Eh
                        "681027" "56"           # push 10000 / push si
                        "eb19" + "90" * 25 +    # jmp 82956h
                        "9a5c006805" "83c404"   # 82956h: call the damage / add sp,4
                        "e9f800")),             # 8295Eh: jmp 82A59h
    # One death, one run of its script, for a weapon that casts a harmful spell too (SL's weapon_cast_mark, _script)
    Patch("weapon_cast_mark", 0x5D28D, bytes.fromhex("6a01"), bytes.fromhex("6a02")),
    Patch("weapon_cast_script", 0x7E7E9, bytes.fromhex(
              "8ec026833e190000740a8ec026833e190001752d837ee6047e2783fe047d2283feff7e1d8a46e3b40050ff76e69a"
              "0e2eb00083c404b8e0028ec026c70619000100"),
          bytes.fromhex(
              "8ec026833e190001772e837ee6047e2883fe047d2383feff7e1e26c706190001008a46e3b40050ff76e69090909a"
              "0e2eb00083c404b8e002807e1a027414909090")),
    # The Effects screen's line under the pointer named with the effect's charges (SL's EF_CHARGES, its fix with
    # it: a spell lasting a number of uses, or a timed effect, not an item's power's stray 15): the cells' handler's
    # "push 2C06h / push dword [1431h]" (8ABBDh, SL's 7ED47h) made DSCLOG2's EF_CHARGES (site 247)
    Patch("ef_charges", 0x8ABBD, bytes.fromhex("68062c66ff363114"), _site(247, 8)),
    # ... and its cells' icons, "movzx eax,word es:[bx+1Dh]" (8ADB1h): Mirror Images from Reflected Image take
    # Reflected Image's own icon (SL's NS_REFLECT_ENTRY), DSCLOG2's EF_ICON (site 108)
    Patch("ef_icon", 0x8ADB1, bytes.fromhex("66260fb7871d00"), _site(108, 7)),
    Patch("shots_left", 0x20486, bytes.fromhex("2680bc8401007504"), bytes.fromhex("2680bc8401637d04")),
    # ... and the roster's DELETE (59160h, SL's 54AC1h) took the character by the row clicked alone, where ADD
    # adds how far the list is scrolled (es:[2] of the window's segment 2F8h): with the list scrolled another
    # was deleted. SL's roster_delete on the sequel's words (the window 2F8h, the list DS:40C8h, the creatures
    # DS:19C9h 31h apart, "cmp byte [44Bh],0"), both "mov ax,2F8h" where they were (fixed up on loading)
    Patch("roster_delete", 0x5917B,
          bytes.fromhex("803e4b04007417b8f8028ec026a100006bc033c41ec84003d8268b07eb26b8f8028ec026a1"
                        "00006bc033c41ec84003d8268b47028946fe6bc031c41ec91903d8268b4706"),
          bytes.fromhex("90909090909090" "b8f8028ec0" "26a100002603060200" "6bc033c41ec84001c3" "b8f802"
                        "803e4b04007405" "268b07eb17" "268b47028946fe6bc031c41ec91901c3268b4706" "909090")),
    # ... and that window left its row and its scroll (2F8h:0 and 2) as they stood, which SAVE's and LOAD's lists
    # read as their own and only the row is ever set there: after ADD's list was scrolled, SAVE drew its ten lines
    # from the 29th on, past the list's end, and the game stood still or ended ("Stack overflow!", 2026-12-27).
    # ADD's way out (5903Ch: the window's address at :4 made 0, "cmp dword [40C8h],0") clears all three:
    # "push di / xor di,di / xor eax,eax / stosd / stosd / pop di / cmp [40C8h],eax". SL's SAVE has words of its own.
    Patch("roster_scroll", 0x5903C, bytes.fromhex("6626c70604000000000066833ec84000"),
          bytes.fromhex("5733ff6633c066ab66ab5f663906c840")),
    # Shattered Lands' fixes found missing by the engine fixes' audit (2026-11-28, GAME-BUGS.md), the sequel's
    # code SL's at other addresses. Scare's save let an elf or half-elf priest below 6th level save only if it
    # were both races at once (the save modifiers' routine, "cmp race,3 / jne fail", 84256h; SL's scare_elves at
    # 79FEAh, the same 44 bytes on, the race at the sheet's +12h): the jne made "je" to the save.
    _sl("scare_elves", 0x84256),
    # ... a natural 20 saved before the modifiers were added (66E4Ah, SL's save_natural at 79B5Fh), so "can't
    # save" (-100) saved on a 20: the "jnz" past the "jmp saved" made a "jmp", and DSCLOG2's SAVE_SUM (site 220,
    # the sum kept in its byte) and SAVE_NAT (site 221, a natural 20 saves unless the save can't be made) at
    # the sum (66E86h) and the bonus after it (66EA3h), SL's save_sum and SAVE_NAT on the same bytes
    Patch("save_natural", 0x66E4E, bytes.fromhex("7503"), bytes.fromhex("eb03")),
    Patch("save_sum", 0x66E86, _SL["save_sum"].original, _site(220, 8)),
    Patch("save_nat", 0x66EA3, bytes.fromhex("0046fe"), _site(221, 3)),
    # ... an archer whose quiver ran dry lost the turn with shots still due (SL's ammo_cap, ammo_turn and
    # ammo_okay_*): the weapon attack routine's cut of the round's attacks ([bp-0Ah]) to the arrows left
    # (5D031h) and its compare of the attacks made with them (5D32Ch, before the round is marked spent) made
    # DSCLOG2's AMMO_CAP (site 217) and AMMO_TURN (site 218); the attack command's three tests of its target
    # still Okay (SL's AMMO_OK_SITES) DSCLOG2's AMMO_OKAY (site 219), their jumps New as Okay's
    Patch("ammo_cap", 0x5D031, bytes.fromhex("8b46f88946f6"), _site(217, 6)),
    Patch("ammo_turn", 0x5D32C, bytes.fromhex("3b46f6"), _site(218, 3)),
    *(gamepatch.ammo_okay(n, at, jump, _site(219, 5), _OKAY_TEST)
      for n, (at, jump) in enumerate(AMMO_OK_SITES, 1)),
    # ... a character not yet played (New, 0 at the creature's +14h, made Okay as the game starts) left out of
    # the game's tests for Okay: the inventory's thief skills all 0, for one (SL's new_okay_*: NEW_AS_OKAY)
    *(gamepatch.new_as_okay(at, jump, _OKAY_TEST) for at, jump in NEW_AS_OKAY),
    # ... and the scripts' buffer (73318h, SL's script_buffer at 6A692h, the same routine): "push dword 10000",
    # its size, made gamepatch.SCRIPT_BUFFER. The sequel's largest script is 9985 bytes (GPL 202): one mended
    # past 10000 would end with "BAD GPL EXIT"
    _sl("script_buffer", 0x73318),
    # ... and the least each score may be at creation (6F12Dh, overlay code; SL's least_scores at 67399h, the same
    # routine at the sequel's addresses): the manual's requirements, the highest of a character's classes', not a
    # prime requisite raised to 17. dos/rav_least_scores.asm (SL's least_scores.asm with the sequel's sheet, class
    # byte and table segment), its two "mov dx,360h" kept at +1Fh and +44h for the overlay manager's fix-ups
    Patch("least_scores", 0x6F12D, bytes.fromhex(
        "558bec56578b7e0633f633c93bcf7d54c41e291403d9268a471bb4006bc003ba60038bd88ec2268b8753013b46087505ba1100"
        "eb24c41e291403d9268a471bb4006bc003ba6003bb530183c30203c38bd88ec2268a07988bd03bd67e028bf2413bcf7cac8bc6"
        "5f5e5dcb"), bytes.fromhex(
        "5589e5568a4e08c0e102b5038b6e06e800005e4d7826c41e291401eb909090ba6003268a471b986bd8032e668b403266d3e824"
        "0f38e876db88c5ebd788e8985e5dcb9090ba60030000090000fc090000cd0f0000900000cb0fdd0e0e900000909090909090"
        "9090909090")),
    # A new character's weapon in the weapon hand (GEAR_HANDS, below): the starting gear's table, its slots
    # changed (data, no helper code)
    Patch("gear_hands", GEAR_TABLE_AT, GEAR_TABLE, gear_table_fixed()),
    # The new wizard spells (ravspells: 320-325, RULE_NEW_SPELLS): DSCLOG2's NEW SPELLS. The USE screen's list
    # of a level's spells (62500h) gets the new ones its member knows first, where it starts its count (6254Fh:
    # "xor si,si / cmp di,[bp-2]": NS_LIST); "does member know spell" (6260Ah) answers a new one from the sheet's
    # bits (62625h: "cmp word [bp+8],73h": NS_KNOW); a spell's level (62AC5h) a new one's own (62AD0h: "cmp
    # dx,73h": NS_LEVEL); and the compares of a spell with its ranges' ends see a new one as a wizard's (NS_CMP).
    # The spell handler takes Cat's Grace and Friends to Strength's case (656D0h: NS_CAST), which gives them
    # their effects (6623Bh: NS_EFFECT; Friends 2d4); the abilities routine raises DEX and CHA by them
    # (85351h: NS_ABILITY); a natural attack's dice are Erdlu Claw's (86A45h: NS_CLAW); "ns_effects" names
    # the effects 113-119 (the new wizard spells' 113-116, Iron Body's 117, Immunity to Undeath's 118, Symbol of Pain's In Pain 119).
    *ravspells.program_patches(),
    # Sunstroke as in Shattered Lands: paralysed for the spell's time (2 rounds a level: its record, ravspells.sunstroke)
    # unless it saves, and nothing on a save. The sequel's spell switch (Sunstroke's case, 65B69h) gave a target that
    # saved Heat Exhaustion (44: -2 to saves) for good, and the effects' start (Sunstroke's effect 101, 82321h) made
    # the one that didn't Paralyzed for good (-9999), held still once the burn had ended. The case's "jne" made "je"
    # past the jump out, to the hold spells' failed save (66554h: Paralyzed for the spell's time, [BP+18h]); the
    # start's case a jump to its end (8268Eh)
    Patch("sunstroke_saved", ravspells.SUNSTROKE_SAVED_AT, bytes.fromhex("807e10007503e9c00e6a0066"),
          bytes.fromhex("807e10007403e9c00ee9df09")),
    Patch("sunstroke_held", ravspells.SUNSTROKE_HELD_AT, bytes.fromhex("6a0066"), bytes.fromhex("e96a03")),
    # Channel Stench leaves out the priest who breathes it (Earth, Air, Fire, and Water p. 78: a cone "toward his opponent"):
    # its puffs start at the caster's feet and each takes whoever is within some two squares of it, the caster too (played
    # 2026-12-29). A member's cast keeps the member (4 + 0-3) with each puff, where the cast's kind goes (three bits of
    # the thing's +15h); what an area does to a creature (7F598h) asks first and does nothing to that member. Room: the
    # game's four calls there pushed the same words each. Anybody else in the breath is taken, friends too, as in the book.
    # dos/rav_stench.asm; tests/test_channel_stench.py
    Patch("stench_breather", 0x7EA6E, bytes.fromhex(
        "c45ef8268a4717986bc012bad0038bd88ec2268a870200250f003c01751fc45ef8268a47175056168d86b6fb50ff"
        "7612ff7610900ee8241983c40ceb338a460a"), bytes.fromhex(
        "c45ef4268a4702240f3c01bad003741126803f827527a06d423c0473200c04eb1fc45ef8268a47175056168d86b6"
        "fb5066ff76100ee8241983c40ceb338a460a")),
    Patch("stench_ask", 0x7F5CC, bytes.fromhex(
        "8bde6bdb12"), bytes.fromhex(
        "e86e00741f")),
    Patch("stench_spared", 0x7F606, bytes.fromhex(
        "83fa64740a83fa5a740583fa6d75138a460c508a460a50510ee8e7fd83c406e9b10081fadd00750f8a460c508a46"
        "0a50510ee8fefeebe58a460c508a460a505251900ee8900083c408e98700"), bytes.fromhex(
        "ff760cff760a83fa64741b83fa5a741683fa6d741181fadd00741252510ee8b50083c408ebd7510ee8d8fdeb0551"
        "0ee801ff83c406ebed26803f82750e8a460c2c04720798c6460c0239c8c3")),
    # Friend or foe, for the spells that take only one of them (92797h: Haste the caster's side, Bless and Aid that side
    # with no enemy beside them, Minor Malison, Slow and Curse the other): the creatures' sides (+15h) were compared as
    # they are, and the party's own summons have a side of theirs (4, the party's is 0; foes 7 and up). So Curse, Slow
    # and Minor Malison harmed the party's summoned creature, and Haste, Bless and Aid passed it by (played 2026-12-28).
    # The two compares (46 bytes) made one that takes side 4 for side 0, for both creatures, called for each case; the
    # far call stays where the load fixes it up. The cases' table (929BCh) gets the two that begin elsewhere now.
    # Shattered Lands gives a summoned creature its summoner's side, so its routine (7A897h) is right as it is.
    Patch("friend_or_foe", 0x9296A, bytes.fromhex(
        "569ac5002806590ac07403e9d1fe" "c45efc268a4715b4003bc77413e9c1fe" "c45efc268a4715b4003bc77503e9b1fe"),
          bytes.fromhex("569ac5002806590ac07505" "e80500741e" "e9ccfe" "c45efc268a471598e80100973c047502b0003bc7c3"
                        "e8e8ff74e390")),
    *(Patch(f"friend_or_foe_{at:x}", at, was, now) for at, was, now in (
        (0x929BE, b"\xe8\x10", b"\xe5\x10"),  # (Haste)
        (0x929C4, b"\xf8\x10", b"\x02\x11"),  # (Minor Malison)
        (0x929C6, b"\xf8\x10", b"\x02\x11"),  # (Slow)
        (0x929CE, b"\xf8\x10", b"\x02\x11"))),  # (Curse)
    # Rift (wizard 113, priest 234) as its case meant (65828h, the switch's 1546h): an undead target (its sheet's +12h 9)
    # gave Extra Hit Points (34) of 9 times its own hit points, as the book. The case took its creature from BX, which
    # still held the switch table's place (a creature at random), and the hit points from the caster's sheet ([BP-6]):
    # the target's creature record ([BP-0Eh], set at 656B3h) put in its place, the hit points then its sheet's (+8).
    # The case's "mov ax,388h" (65828h + 3) is kept: the load relocates its selector, so NOPs over it came back as
    # other bytes ("Illegal Op (gpl=53)" at the cast, played); a short jump after it on to the sheet's read (6583Eh).
    # Extra Hit Points gives none in the sequel (only Soothe's mark, 85A55h) and its amount is a byte (630 became
    # 118, played), so rift_hp adds the 9 times to the creature's hit points (+0) at once and ends the case
    # (66A32h, its way for one not undead): Daaki's choice 2026-12-17, with Rift a monsters' spell alone.
    # (The record's own Extra Hit Points, its way into the switch, lasts no time: RAV_SPELL_FIXES rift_*.)
    Patch("rift_target", RIFT_CASE_AT, bytes.fromhex("6bdb03"), bytes.fromhex("c45ef2")),
    Patch("rift_target_on", RIFT_CASE_AT + 6, bytes.fromhex("8ec0"), bytes.fromhex("eb0e")),
    Patch("rift_hp", RIFT_CASE_AT + 0x2D, bytes.fromhex("c45efa268b47086bc00950660fbf461866506a22e95006"),
          bytes.fromhex("268b47086bc009c45ef226010" "7e9cd11") + b"\x90" * 7),
    # The talk portraits at Shattered Lands' size (ravportraits: its window, faces and frame in the copies):
    # the face or the empty frame drawn at (8, 6). RAV_SKIP=small_portraits leaves them out with the rest.
    *ravportraits.PATCHES,
    # The game menu's SOUND EFFECT VOLUME (DS:26B5h) starting at full, not the game's half, which the
    # emulated card's mixer took 16 dB (GOG's DOSBox) or 24 dB (DOSBox-X) under the recordings while the CD
    # music played at full: the speech barely heard. The byte before it, DS:26B4h, is the music volume byte,
    # written as the 255 the sequel's own roster holds as GOG installs it (the sequel's menu has no music
    # volume bar: the one beside its music note is MESSAGE DELAY, DS:26B7h; sfxvolume, which also sets a
    # loaded game's in the roster)
    Patch("sfx_volume_full", SFX_VOLUME_AT, bytes.fromhex("643f"), bytes.fromhex("ff7f")),
    *RESTART_PATCHES,
    Patch("dissipates_word", 0x4F514, *gamepatch.DISSIPATES),  # (as in SL: its STATUS_WORDS)
    Patch("text_at_edge", 0x16C01, *gamepatch.TEXT_AT_EDGE),
    # A member's first psionic page after a start, of its own discipline (SL's DISCIPLINE_PAGE, 7AC12h here): the page's own
    # choice (7AB08h) taken instead of the leader's, and that made to end on the first of them.
    Patch("discipline_own", 0x7AB72, bytes.fromhex("6aff90"), bytes.fromhex("eb9490")),
    Patch("discipline_first", 0x7AB0D, bytes.fromhex("c746fe0000"), bytes.fromhex("c746fe0200")),
    Patch("discipline_down", 0x7AB31, bytes.fromhex("ff46fe837efe037cd8"), bytes.fromhex("ff4efe837efe007dd8")),
    # Exit's or Saves' question left for the game menu (SL's menu_map_exit and menu_map_saves, the other way round:
    # RESTART_PATCHES took the bytes Exit's longer jump would need). Exit's copy of the ending is the call that takes
    # the map's button off and a jump to Saves' copy; restart_answer's last jump comes to it by the short jump at 68004h,
    # so it stays in with the game's own menu too (not one of MENU_PATCHES).
    Patch("question_left", 0x67FF4, bytes.fromhex("66ff3631149a0d06400183c4046a05660fb7"),
          bytes.fromhex("666a006a019a9107b80083c406" "e99c00" "ebee")),
)
from . import computercontrol, idle, mindskills, oldclass, psionicbook, speciesenemy  # noqa: E402  (their patches are made with Patch)
PATCHES = psionicbook.laid_over(PATCHES + idle.patches(True) + speciesenemy.patches(True) + mindskills.patches(True) + oldclass.patches(True)
                                + computercontrol.patches(True), psionicbook.WAKE)

# The spell records' fixes: gamepatch's patch name -> (the sequel's DATA chunk, the field's offset).
# Found by Shattered Lands' spell names (Ironskin is "Iron Skin" in the sequel, Turn Pebble into
# Boulder "Pebble to Boulder", Flame Arrow "Flaming Arrow").
SPELL_FIXES: Dict[str, Tuple[int, int]] = {
    "cause_serious": (171, 0x1C), "cause_critical": (195, 0x1C),
    "brave_fear_21": (21, 0x12), "brave_fear_43": (41, 0x12), "brave_fear_78": (124, 0x12),
    "brave_fear_132": (199, 0x12), "scare_save": (21, 0x1F),
    "blood_flow_save": (166, 0x1F), "flaming_sphere_negates": (14, 0x12),
    "grease_time": (7, 0x04), "grease_rounds": (7, 0x07),
    "solid_fog_time": (50, 0x04), "solid_fog_rounds": (50, 0x07),
    "spell_turning_time": (46, 0x04), "spell_turning_rounds": (46, 0x07),
    "cause_fear_time": (124, 0x04), "quicksand_no_save": (202, 0x1F),
    "ironskin_per_level": (200, 0x1D), "pebble_damage": (53, 0x1C),
    "psychic_crush_negates": (257, 0x12), "energy_containment_time": (242, 0x07), "entangle_turn": (119, 0x04),
    "meteors_count": (33, 0x00), "meteors_damage": (33, 0x1C), "flame_arrow_damage": (28, 0x1C),
    "hold_undead_three": (31, 0x00),
    "chill_touch_time": (3, 0x04), "rainbow_pattern_time": (49, 0x04), "stinking_cloud_dice": (22, 0x04),
}
# ... and the sequel's own, (spell, field, was, now): Produce Fire 1d6 as Shattered Lands' record has it (+1Eh
# the die, 4 in the sequel's: 1 to 4, where both manuals say 2 to 5; HOW-THE-GAME-WORKS), the user's rule of
# 2026-11-28 that a spell in both games works as in Shattered Lands
RAV_SPELL_FIXES: Dict[str, Tuple[int, int, bytes, bytes]] = {
    "produce_fire_d6": (180, 0x1E, b"\x04", b"\x06"),
    # ... and one round of it, as there and in the book (+5h, the rounds a level): 1 a level and 1 more in the sequel, so a
    # 9th level druid's fire stood in the way for some six minutes after a fight (playtest 2026-12-27)
    "produce_fire_round": (180, 0x05, b"\x01", b"\x00"),
    # Spike Growth did no damage at all: 2d4 each time the spikes catch somebody (Player's Handbook, premium edition, p. 272;
    # the user's choice, 2026-12-31), all of it whether they save or not (PATCHES' spike_growth_full)
    "spike_growth_dice": (SPIKE_GROWTH, 0x1D, b"\x01\x00", b"\x11\x04"),
    # Cloudkill (wizard 5th) and Blade Barrier (priest 6th) as the books have them (Daaki, 2027-01-02): a save stops all
    # the harm (+12h 80h; half of it here), and Cloudkill's is no easier or harder (+1Fh: 2 worse) but as DSCLOG2's
    # CLOUD_SAVE has it, by level; Blade Barrier's is for those in it as it appears alone (its BLADE_GATE)
    "cloudkill_negates_rav": (57, 0x12, b"\x40", b"\xc0"),
    "cloudkill_save_plain_rav": (57, 0x1F, b"\x3c", b"\x21"),
    "blade_barrier_negates": (208, 0x12, b"\x40", b"\xc0"),
    # Project Force: a save against breath weapon halves it (Shattered Lands' project_force_save; there was none here)
    "project_force_breath": (237, 0x1F, b"\x00", b"\x81"),
    # Six spells cast beside the book (Daaki's choices of 2026-12-27; playtest/logs/2026-12-27-wake-spells-against-the-book.md).
    # Control Undead (wizard 7th): the undead were immune to it (+11h's 4), and it lasted for ever. Up to three undead (+0's
    # count, as Hold Undead's), 3d4 rounds + 1 a level, and only the undead (400h: PATCHES' undead_only)
    "control_undead_three": (82, 0x00, b"\x04", b"\x0c"),
    "control_undead_rounds": (82, 0x07, b"\xf1\xd8", b"\x3c\x00"),
    "control_undead_takes": (82, 0x11, b"\x04\x42", b"\x00\x46"),
    # Return to the Earth (priest 4th): its range was 0, OUT OF RANGE everywhere. Control Undead's 60 feet, and 3 rounds,
    # not 1 a level, to dust (PATCHES' dust_ends)
    "return_to_earth_range": (186, 0x01, b"\x00\x00", b"\xf0\x00"),
    "return_to_earth_takes": (186, 0x11, b"\x00\x42", b"\x00\x46"),
    "return_to_earth_time": (186, 0x04, b"\x10\x01", b"\x13\x00"),
    # Restore (priest 7th): it took off Poisoned (71), not Life Drained (59)
    "restore_life_drained": (224, 0x19, b"\xb9", b"\xc5"),
    # Delayed Blast Fireball (wizard 7th): it burned where it fell for 2 rounds a level. Fireball's area and no time
    "delayed_blast_area": (83, 0x17, b"\x31", b"\x0b"),
    "delayed_blast_time": (83, 0x04, b"\x31\x02", b"\x00\x00"),
    # Death Fog (wizard 6th): 2d2 + 1d2 a level (12d2 at most) a round, where its text says 8 at most. 1d8
    "death_fog_damage": (70, 0x1C, b"\x20\x11\x02", b"\x00\x09\x08"),
    # Insect Plague (priest 5th): no damage and no save in the sequel's record; Shattered Lands' 1d1 (+1Ch) and save
    # vs spell (+1Fh A1h), so each round a creature in the cloud that fails its save takes 1 and is Afraid, as there
    # (played 2026-12-20: with the dice alone every thief took 1 and was Afraid each round, no save)
    "insect_plague_damage": (199, 0x1C, b"\x00\x00\x00\x00", b"\x00\x09\x01\xa1"),
    # Bigby's Clenched Fist reached as far as Mordenkainen's Sword (360, not 0 + 60 a level): with the record's 0
    # word the summons was set down far from the spot aimed at (2,000 pixels off, or inside a house), out of the fight
    # (played 2026-12-17: playtest/logs/2026-12-17-ravager-summons.md)
    "fist_range": (92, 0x01, b"\x00\x00\x3c", b"\x68\x01\x00"),
    # Level Drain (wizard 9th) and Energy Drain (priest 7th) share a record and the game's own code (file 6586Ch: a
    # target of 1st level or less dies; one already Life Drained (effect 59) dies if its level is at most the levels
    # drained + 1, the active effect's +8; else Life Drained from the record). The game keeps a drain's levels as the
    # effect's charges (a time below 0, as Stoneskin's blows). The record's 0d1 + 0 a level of unit -1 gave none, so
    # Life Drained was given and taken off at once (played 2026-12-17). Now 2d1 of unit -1 for Level Drain: 2 levels
    # drained, the book's energy drain; 1d1 for the priest's Energy Drain, as its own description ("one life energy
    # level"). (Permanent, -9999, was tried first: +8 then held F1h, 241 levels, and every target died.)
    # Prismatic Sphere: its area (3Dh) aimed quit the game; cast on the caster it struck her with Prismatic Spray's
    # colours (played 2026-12-17). Daaki's choice (2026-12-17): an aimed prismatic barrier. DSCLOG2's HS_AREAS gives
    # its place 3Dh Prismatic Wall's area (keyed to 109, so it stays this spell); the record keeps its range
    # and turns, and its dice 1d0 made 10d8 (the book's layers: 10 to 40 a colour, the others'
    # deaths; rolled each round on whoever stands in it, besides the wall's layers as a foe comes in) and its kinds FFFFh pure magic (Sunstrike's 0200h).
    "sphere_damage": (109, 0x1C, b"\x00\x09\x00", b"\x00\x51\x08"),
    "sphere_kinds": (109, 0x1A, b"\xff\xff", b"\x00\x02"),
    "level_drain_levels": (104, 0x04, b"\x10", b"\x12"),
    "energy_drain_levels": (225, 0x04, b"\x10", b"\x11"),
    # Mordenkainen's Disjunction (wizard 9th): aimed (target 1) with a range of 0: OUT OF RANGE everywhere; its effect
    # Anti Magic Shell (4) for no time (played 2026-12-17). Dispel Magic's range (200) and its effect (Can't Cast, 68, for no time: without an effect the switch wasn't reached, played): DSCLOG2's
    # DISJUNCTION gives its creatures Dispel Magic's case, in Meteor Swarm's area (its own, 3Bh, is one round the caster).
    "disjunction_range": (107, 0x01, b"\x00\x00\x00", b"\xc8\x00\x00"),
    "disjunction_effect": (107, 0x19, b"\x04", b"\x44"),
    # Magical Plague (wizard 10th, Dragon Kings): aimed (target 1) but its range was 0 (OUT OF RANGE everywhere), its
    # time 0 (Can't Cast, effect 68, given and gone) and its damage 1d0 (dice of no sides, as Prismatic Sphere's). A
    # fight's plague: Dispel Magic's range (200), Can't Cast for a round a level, no damage; the record's save vs spell
    # kept. Its area (40h, a lasting one) gave nobody anything: DSCLOG2's HS_AREAS puts Dispel Magic's in its place (Mass Charm's, tried first, took the whole party with the foes).
    "plague_range": (112, 0x01, b"\x00\x00\x00", b"\xc8\x00\x00"),
    "plague_rounds": (112, 0x05, b"\x00\x00", b"\x01\x00"),
    "plague_no_damage": (112, 0x1D, b"\x08", b"\x00"),
    # Its reach: with +9 and +0Bh both 120 it took the whole party beside the foes, and a pedestrian 600 pixels off;
    # +9 Fireball's 80 and +0Bh 0 (Fireball's, Dispel Magic's) it took only the three Draxans round the spot (played).
    "plague_size": (112, 0x09, b"\x78", b"\x50"),
    "plague_reach": (112, 0x0B, b"\x78", b"\x00"),
    # Psionic Dampener (wizard 4th, 48): its time was 0, so Cannot Use Psionics (67) was given and gone in the same
    # moment (played 2026-12-28). A round a caster level, as Otiluke's Telekinetic Sphere (the book's lasts while the
    # wizard concentrates, which the game can't do); its range is the book's already, 60 feet a level (+3h).
    "psionic_dampener_rounds": (48, 0x05, b"\x00\x00\x00\x00", b"\x01\x00\x3c\x00"),
    # Rift (wizard 10th, 113; the priests' 234 the same): its case (1546h) gives an undead target (sheet +12h 9) Extra
    # Hit Points (34) of 9 times its hit points, as the book, but the record cast it on the caster alone (target 7) with
    # no effect, so it reached nobody (played: the "undead" Draxans beside her untouched). Aimed at Dispel Magic's range,
    # with its own effect (Extra Hit Points, 34) for no time (0d0) to reach its case, as Dispel Magic's Can't Cast (the
    # undead take no Can't Cast, so with it the case never came for them: played); the case's bugs are PATCHES' rift_*.
    "rift_aimed": (113, 0x0C, b"\x07", b"\x01"),
    "rift_range": (113, 0x01, b"\xff\xff\x00", b"\xc8\x00\x00"),
    "rift_effect": (113, 0x19, b"\x00", b"\x22"),
    "rift_time": (113, 0x04, b"\x16", b"\x00"),
    # Prismatic Spray (90): its record gave each creature 1d4 points and Petrified for no time, and a save of no kind,
    # which always failed. The mod gives each its ray (prismatic.py, DSCLOG2's PRISMATIC SPRAY), so the record's own
    # dice and effect are none, its damage magic's, and its save the ray's (against a spell here)
    "prismatic_spray_effect": (90, 0x19, b"\x46\x01\x02", b"\x00\x00\x02"),
    "prismatic_spray_dice": (90, 0x1D, b"\x08\x04", b"\x01\x00"),
    "prismatic_spray_save": (90, 0x1F, b"\x01", b"\xa1"),
    # Flesh to Stone (79): Petrified for 0d1 + 0 minutes, so given and gone at once, for the spell and for the stone of
    # Prismatic Wall and Prismatic Sphere (7F525h casts 79 as their last layer). Until cured now (-9999, the Spray's blue
    # ray's time): a fight's end takes it off the party. Stone to Flesh (78) gives Petrified for no time as well, and is
    # right so: the game takes an effect off before it gives it again (7F95Fh), so it ends the stone and leaves none.
    "flesh_to_stone_lasts": (79, 0x07, b"\x3c\x00", b"\xf1\xd8"),
    # ... and the wall's and the sphere's own records gave Petrified too, a turn a level, so any of their layers a creature
    # failed against (the red's 20 points, first) turned it to stone, once Petrified held (played 2026-12-23), and the
    # sphere's own damage, each round and with no save, whoever stood in it. None of their own now: only the stone layer.
    "prismatic_wall_layers": (100, 0x19, b"\x46", b"\x00"),
    "prismatic_sphere_layers": (109, 0x19, b"\x46", b"\x00"),
    # Incendiary Cloud (93): a flat 1d4 a round at any level; the book's fire grows with its caster (1d2 a level in
    # its hottest round, half in the rounds either side: 2d2 a level in all). The game's cloud burns for all its
    # 5-10 rounds, and its damage counts the caster's level up to 10 (game.SPELL_LEVEL_CAP: the cloud's pass gave
    # level 10 for an 18th-level caster, played), so 1d2 for every 2 caster levels a round (+1Ch's dice a level,
    # +1Dh's levels a die, +1Eh's sides; no dice of its own): 5d2 for any caster of 8th-level spells, about the
    # book's fire (3 a level in all, 48-60) spread over the cloud's 7 or 8 rounds.
    "incendiary_by_level": (93, 0x1C, b"\x00\x08\x04", b"\x20\x02\x02"),
    # ... the sequel's records set against its own manual (reports/ravager-spells-against-the-manual.md, Daaki's
    # choice of 2026-12-06: the record slips, and Ironskin and Bestow Curse as Shattered Lands'):
    # Lower Resistance 1 turn + 1 round a level (+4 1d1 -> 10, Shattered Lands' 1Ah)
    "lower_resistance_turn": (64, 0x04, b"\x11", b"\x1a"),
    # Names on the USE screen and in the log: "MIND BLANK WIZARD", and "PROTECTION FROM EVIL 10" without its feet
    # (31 letters at most)
    "mind_blank_name": (95, 0x20, b"MIND BLANK WIZARD", b"MIND BLANK" + bytes(7)),
    "evil_radius_name": (182, 0x20, b"PROTECTION FROM EVIL 10" + bytes(6), b"PROTECTION FROM EVIL, 10 FEET"),
    # Sand Spray: 1d10 damage (+1Dh one die of the record's d10) that a save stops (+12h 80h), Blind 1d6 rounds
    "sand_spray_damage": (160, 0x1D, b"\x01", b"\x09"),
    "sand_spray_negates": (160, 0x12, b"\x42", b"\xc2"),
    "sand_spray_time": (160, 0x04, b"\x10\x00\x00\x00\x00", b"\x61\x00\x00\x3c\x00"),
    # ... and it could not be cast: OUT OF RANGE at every spot (range -2, a cone 1 long; played 2026-12-28). Burning
    # Hands' range and cone (Earth, Air, Fire, and Water p. 82: a cone from the caster)
    "sand_spray_range": (160, 0x01, b"\xfe\xff", b"\x28\x00"),
    "sand_spray_reach": (160, 0x09, b"\x01", b"\x28"),
    # Channel Stench (priest 2nd): OUT OF RANGE but at the caster's own feet (a cone of range 0; played 2026-12-28), where
    # the priest "expels it toward his opponents" (Earth, Air, Fire, and Water p. 78). Sand Spray's range; its area
    # (43h, a cloud that lasts) takes the caster's friends in it too, not the caster (PATCHES' stench_*)
    "channel_stench_range": (130, 0x01, b"\x00\x00", b"\x28\x00"),
    # Symbol of Pain and Symbol of Persuasion (priest 7th): their range -2 took the caster's own square alone, any other
    # OUT OF RANGE (played 2026-12-28). Symbol of Hopelessness's 1Ch, a step away: the book's touch for all three
    "symbol_pain_range": (229, 0x01, b"\xfe\xff", b"\x1c\x00"),
    "symbol_persuasion_range": (230, 0x01, b"\xfe\xff", b"\x1c\x00"),
    # Crumble (priest 5th): no damage dice in its record, so it did nothing (played 2026-12-28). 1d6 for every 3 caster
    # levels, no save, to undead alone (400h: PATCHES' undead_only), as the manual and Earth, Air, Fire, and Water p. 88
    "crumble_damage": (193, 0x1C, b"\x00\x01\x00", b"\x20\x03\x06"),
    "crumble_undead": (193, 0x12, b"\x40", b"\x44"),
    # Improved Slow (wizard 6th): its slot was spent and nobody rolled a save, aimed at a foe or drawn through them
    # (target kind 2, a wall, with no width; played 2026-12-28). Slow's, a spot and its 160 round it
    "improved_slow_target": (75, 0x0C, b"\x02", b"\x01"),
    # the priests' Confusion: rounds, not turns, and a save at -2 as the wizards' (save byte BDh, not 1Ch's none)
    "confusion_216_rounds": (216, 0x07, b"\x58\x02", b"\x3c\x00"),
    "confusion_216_save": (216, 0x1F, b"\x1c", b"\xbd"),
    # Sandstorm: no Protected vs Lightning on its targets (+19h 4Eh), and no +5 on the save (ABh -> A1h)
    "sandstorm_effect": (205, 0x19, b"\x4e", b"\x00"),
    "sandstorm_save": (205, 0x1F, b"\xab", b"\xa1"),
    # Heat Exhaustion: no save (A1h -> A0h)
    "heat_exhaustion_no_save": (151, 0x1F, b"\xa1", b"\xa0"),
    # Heat Exhaustion: the game's own Heat Exhaustion effect (44: -2 to hit and to saves, the manual's), not Cursed
    # (22, -1 to hit), and for 1 turn a level, not none (the manual's "until healed" has no counterpart)
    "heat_exhaustion_effect": (151, 0x19, b"\x16", b"\x2c"),
    "heat_exhaustion_time": (151, 0x05, b"\x00\x00\x3c\x00", b"\x01\x00\x58\x02"),
    # Channel Stench: Can't Cast (68) for 1d6 rounds, the manual's gag, not No Attacks (65) for no time
    "channel_stench_effect": (130, 0x19, b"\x41", b"\x44"),
    "channel_stench_time": (130, 0x04, b"\x00", b"\x61"),
    # Thorns of Binding: 1 turn + 1 a level (not 1 round + 2 a level)
    "thorns_binding_time": (188, 0x05, b"\x02\x00\x3c\x00", b"\x01\x00\x58\x02"),
    # Sunray blinds 1d3 rounds (not 2d6); Symbol of Persuasion 2d10 turns (the manual's 1-20: a nibble holds no d20)
    "sunray_blind_time": (227, 0x04, b"\x62", b"\x31"),
    "persuasion_time": (230, 0x04, b"\x41", b"\xa2"),
    # Finger of Death: the manual's death on a failed save, its 2d8 + 1 a level halved on a saved one: the death kind
    # (+1Bh 8, as Slay Living's and Wall of Ash's) and the save vs death (kind 1, not 5). Played 2026-12-17 (fd1,
    # fd2): saved, half damage; failed, "Draxan takes 400 ... is killed".
    "finger_of_death_kills": (84, 0x1B, b"\x02", b"\x0a"),
    "finger_of_death_save": (84, 0x1F, b"\xa1", b"\x21"),
    # Symbol of Pain: the manual's -4 to attacks and -2 DEX for its 2d10 turns (Daaki's choice 2026-12-17), not Blind
    # (10): its own effect, In Pain (ravspells.PAIN_EFFECT, 119, named by "ns_effects"), whose -4 is DSCLOG2's
    # STINK_SWING and -2 DEX its NS_ABILITY, whatever the new spells' switch
    "symbol_of_pain_effect": (229, 0x19, b"\x0a", b"\x77"),
    # Ironskin one blow stopped a caster level, as Shattered Lands' (ironskin_charges), not 6d6
    "ironskin_level_charges": (200, 0x04, b"\x66\x00", b"\x10\x01"),
    # Bestow Curse until it is removed, as Shattered Lands' (bestow_curse_until_removed; Daaki's choice, 2026-12-06):
    # no time a level and the unit -9999, not 1 turn a level; Remove Curse ends it (remove_curse_ends_curse_rav) and
    # Dispel Magic
    "bestow_curse_lasting": (158, 0x05, b"\x01\x00\x58\x02", b"\x00\x00\xf1\xd8"),
    # Reverse Winds (priest 8th; Daaki's choice 2026-12-17, the book's erratic winds): its swirl over 32 (not 7200; at
    # Fireball's 80 the swirl hid the whole street, played), in Insect Host's lasting area (DSCLOG2's HS_AREAS: its own,
    # 5Fh, touched nobody), which stays as long as WW_SETUP's RW_TIME says (the record's time, below, isn't asked) and
    # whose creatures DSCLOG2's WW_GATE marks; RW_SWING makes a missile from or at one 5 worse (played: "-5 Reverse
    # Winds", the Tab line's chance with it)
    "reverse_winds_rounds": (231, 0x05, b"\x00\x00\x00\x00", b"\x01\x00\x3c\x00"),
    "reverse_winds_size": (231, 0x09, b"\x20\x1c", b"\x20\x00"),
    # Disruption (priest 9th; Daaki's choice 2026-12-17): OUT OF RANGE everywhere (range -2, aimed, its own area 60h).
    # Played: aimed at the fight every Draxan got Can't Cast and the party was spared; its reach follows the aim.
    # Dispel Magic's range (200) in Dispel's area (HS_AREAS), the reach of the whole map (120 and 120, as Magical
    # Plague's took everyone, played), Can't Cast for good; a save (A1h) so DSCLOG2's MC_FRIEND can spare the caster's
    # side (101) and fail every other (0: no save in the book)
    "disruption_range": (232, 0x01, b"\xfe\xff\x00", b"\xc8\x00\x00"),
    "disruption_reach": (232, 0x09, b"\xb0\x04\x00", b"\x78\x00\x78"),
    "disruption_save": (232, 0x1F, b"\xa0", b"\xa1"),
}
SPELL_COUNT = 320  # (DATA 0-319)
SPELL_SIZE = 73
# ... and the dodge (with the patch no_double): every spell record whose flags word (+1Ah) has
# game.DOUBLED_FLAGS gets game.CATEGORY_DODGE in its category word (+11h), as SL's set_dodge does in
# memory: the fire, cold and electricity spells and the monsters' powers so flagged (32 records).
DODGE_FIX, SPELL_FLAGS, SPELL_CATEGORY = "dodge", 0x1A, 0x11


# The sequel's records in memory and where Shattered Lands' fields are in them (for the dice log's
# layout profile, step 3 of the plan). Far pointers in its data segment (each SL's + 364h):
CREATURES_PTR, SHEETS_PTR, ITEMS_PTR = 0x19C9, 0x19C5, 0x19C1  # (SL's 1665h, 1661h, 165Dh)
CREATURE_SIZE, SHEET_SIZE, ITEM_SIZE = 0x31, 0x48, 0x17  # (SL's 3Ah, 47h, 15h; the sheet the Loader's: GAME_SHEET_SIZE)
DGROUP = 0x47E0  # its DS less its load segment (4982h - 1A2h in a GOG start; SL's 4356h)
WHOSE_TURN, CAMERA, MAP_OBJECTS = 0x426D, 0x1408, 0x67BB  # (SL's 4979h, 1178h, 6694h; the map objects 25h bytes apart)
SPELL_SLOTS, SLOTS_STRIDE, PRIEST_SLOTS = 0x446A, 0x22, 0x0B  # wizard casts left by level, a member a row
KNOWN_BITSET = 15  # bytes of known wizard spells a member (bit n, spell n), the roster's SPST chunk
# ... at selector 320h:39Ch (the load + 3D62h), a member's after another's (DSCLOG2's KNOWN_BITS); the
# game's spells are bits 0-114, 115-119 unused (playtest/RESEARCH-RAVAGER-RECORDS.md: the starting age's roll was kept
# there before the sheet was made 48h, SHEET_SIZE)
AFRAID = 0x60  # a creature's +18h while Afraid

# Shattered Lands' creature and sheet offsets -> the sequel's (None: no such field), found by aligning
# the transfer's records (CHARTRAN) and checked against Gerakis's in memory (HP 165, PSP 27, sheet 3,
# base AC 10, Move 12, Okay, THAC0 14, STR 24..CHA 14, name):
def creature_field(sl: int) -> Optional[int]:
    """The sequel's offset of Shattered Lands' creature field SL (CREATURE_SIZE 3Ah there)."""
    if sl < 0x0E:
        return sl              # HP, PSP, the sheet's number, the entity's id, the item lists
    if 0x16 <= sl <= 0x1C:
        return sl - 8          # 1Ah base AC -> 12h, 1Bh Move -> 13h, 1Ch status -> 14h
    if sl == 0x1D:
        return 0x15            # the side (00 the party's, 07 the Draxans': not in the transfer's record)
    if 0x1F <= sl <= 0x27:
        return sl - 9          # 1Fh THAC0 -> 16h, 22h the abilities -> 19h
    if 0x28 <= sl < 0x38:
        return sl - 7          # 28h the name -> 21h (16 bytes there, SL's 18: its last two have no place)
    return None


def item_field(sl: int) -> Optional[int]:
    """The sequel's offset of Shattered Lands' item field SL (ITEM_SIZE 15h there; 17h here): SL's
    power (its spell + 1, or its own effect: a byte at 0Fh) is a word at 10h (the sequel has 320 spells),
    and from SL's 10h on everything is two bytes on (read from the party's items in a running game, the +1
    long sword's plus; and the program's uses of each field counted alike, 2026-11-20: SL's 0Fh 37 uses,
    the sequel's 10h 35, mostly words; 0Fh none)."""
    if sl < 0x0F:
        return sl              # 04h the next item, 08h a container's contents, 0Ah the type, 0Eh the charges
    if sl == 0x0F:
        return 0x10            # the power (its low byte: the word's, for spells below 255)
    if sl < 0x15:
        return sl + 2          # 10h -> 12h, 11h the slot -> 13h, 12h the name -> 14h, 14h the plus -> 16h
    return None


def sheet_field(sl: int) -> Optional[int]:
    """The sequel's offset of Shattered Lands' sheet field SL (SHEET_SIZE 47h there)."""
    if sl < 0x0E:
        return sl              # XP, max HP, the HP rolled, max PSP
    if 0x10 <= sl <= 0x13:
        return sl - 2          # 10h the entity's id, 12h the class flags
    if 0x18 <= sl <= 0x3B:
        return sl - 6          # 18h race -> 12h, 21h classes -> 1Bh, 24h levels -> 1Eh, 37h saves -> 31h
    if 0x3D <= sl <= 0x46:
        return sl - 6          # 3Fh the levels before any were lost -> 39h, 43h the kit byte -> 3Dh
    if 0x14 <= sl <= 0x16:
        return sl + 0x2E       # the mod's weapon specs and starting roll -> 42h, the Loader's bytes (SHEET_SIZE)
    return None                # 0Eh-0Fh, 17h (the mod's age: +41h, ravlog's SHEET_AGE), 3Ch: none in the sequel


# The priests' spheres in the sequel: a byte a priest spell (73h-EAh; DSUN.EXE's data at selector 3D0h:7D3h,
# SPHERES_FILE) met by its class's (62B45h's jump table: a cleric's EVERY_PRIEST and its element's, a druid's
# DRUIDS too, a ranger's as its element's cleric, class 19 all), asked each time a priest spell is listed or
# cast (DSCLOG2's EL_SPHERE).
SPHERES_FILE = 0x41F1 * 16 + 0x5200 + 0x7D3
PRIEST_SPELLS = range(0x73, 0xEB)
AIR, EARTH, FIRE, WATER, EVERY_PRIEST, DRUIDS = 1, 2, 4, 8, 0x10, 0x20


def class_spheres(cls: int) -> int:
    """The sphere bits class CLS (the sheet's 1-19) casts by: 62B45h's."""
    if 1 <= cls <= 4 or 13 <= cls <= 16:
        return EVERY_PRIEST | 1 << (cls - 1) % 4
    if 5 <= cls <= 8:
        return DRUIDS | EVERY_PRIEST | 1 << (cls - 5)
    return 0x3F if cls == 19 else 0


# The kits' spells in the sequel's numbers (RESOURCE.GFF's names; DSCLOG2's AV_HEALS, AV_HARMS, CURE_DICE,
# AV_CAUSES): the healing spells a Wilderness Avenger never knows (kits.AVENGER_NO_HEAL: Cure Light Wounds,
# Blood Flow, Cure Serious and Critical Wounds, Heal, Waters of Life), the harming ones a Healer or Lifebinder
# never knows (kits.NO_HARM: Cause Light, Serious and Critical Wounds, Cause Disease, Poison, Slay Living,
# Harm), the cures' dice (kits.CURE_DICE: the game's own +1 and +3 on Cure Serious and Critical Wounds are
# its, not a die's) and the Cause Wounds spells' (kits.CAUSE_DICE)
RAV_CURE_LIGHT, RAV_CURE_SERIOUS, RAV_CURE_CRITICAL, RAV_BLOOD_FLOW = 117, 170, 194, 166
RAV_CAUSE_LIGHT, RAV_CAUSE_SERIOUS, RAV_CAUSE_CRITICAL = 118, 171, 195
RAV_HEAL, RAV_WATERS_OF_LIFE, RAV_HARM = 210, 215, 211
RAV_CAUSE_DISEASE, RAV_POISON, RAV_SLAY_LIVING = 149, 179, 204
RAV_AVENGER_NO_HEAL = frozenset((RAV_CURE_LIGHT, RAV_BLOOD_FLOW, RAV_CURE_SERIOUS, RAV_CURE_CRITICAL, RAV_HEAL,
                                 RAV_WATERS_OF_LIFE))
# The sequel's own spells that harm or kill the body as SL's list does (the cures reversed, a death touch), barred
# to a Healer and Lifebinder too: Heartseeker (an arrow whose roots burst the vital organs, "killing
# instantly": a Slay Living), Energy Drain (a life level drawn away by touch: Restore reversed), Symbol of Pain
# (wracking pains). Not barred: Symbol of Hopelessness (a surrender) and of Persuasion (a charm), which harm no
# one, as SL leaves the Healer Cause Fear and Curse; the elements' damage (Sunstroke, Heat Exhaustion, Firestorm
# ...), as SL leaves the Healer Dehydrate and Flame Strike; Disruption (no description in the game)
RAV_HEARTSEEKER, RAV_ENERGY_DRAIN, RAV_SYMBOL_OF_PAIN = 212, 225, 229
RAV_SEQUEL_HARMS = frozenset((RAV_HEARTSEEKER, RAV_ENERGY_DRAIN, RAV_SYMBOL_OF_PAIN))
RAV_NO_HARM = frozenset((RAV_CAUSE_LIGHT, RAV_CAUSE_SERIOUS, RAV_CAUSE_CRITICAL, RAV_CAUSE_DISEASE, RAV_POISON,
                         RAV_SLAY_LIVING, RAV_HARM)) | RAV_SEQUEL_HARMS
RAV_CURE_DICE = {RAV_CURE_LIGHT: (1, 8), RAV_CURE_SERIOUS: (2, 8), RAV_CURE_CRITICAL: (3, 8), RAV_BLOOD_FLOW: (2, 6)}
RAV_CAUSE_DICE = {RAV_CAUSE_LIGHT: 1, RAV_CAUSE_SERIOUS: 2, RAV_CAUSE_CRITICAL: 3}
RAV_WIZARD_LAST = 0x72  # (the wizard spells, 0-72h; the priests' 73h-EAh, PRIEST_SPELLS)
# (the mod's new wizard spells: the six, ravspells.FIRST on, and the 8th- and 9th-level nine and Mislead, ravhigh.FIRST on;
# Whirlwind's and Restore Youth's 326 and 327 between them are priest spells)
RAV_NEW_WIZARD_SPELLS = tuple(range(320, 326)) + tuple(range(328, 338))
RAV_NEW_PRIEST_SPELLS = (326, 327, *range(338, 342))  # (Whirlwind, Restore Youth, ravpriest's: DSCLOG2's NP_TABLE)
# A Healer's sphere of the cosmos in the sequel: the spells every druid casts and no cleric (a sphere byte with
# DRUIDS: Cure Serious and Critical Wounds, Free Action, Neutralize Poison, Raise Dead, Heal and the rest), and
# Restore Youth, which Shattered Lands' Healer casts at 6th level: the mod's in the sequel (ravspells.RESTORE_YOUTH,
# the new spells' rule; DSCLOG2's COSMOS_MORE, the header's +2060, the same).
RAV_COSMOS_MORE = {"Restore Youth": 327}


def healer_cosmos(sheet: bytes, cls: int, spell: int, sphere: int) -> bool:
    """Whether class CLS of SHEET is a Healer's own cleric class (1-4) and SPELL (its sphere byte SPHERE) one
    of the sphere of the cosmos's (DRUIDS, or RAV_COSMOS_MORE's): DSCLOG2's HEALER_COSMOS."""
    from . import kitpages, kits
    if kits.HEALER not in kitpages.kit_ids(sheet) or kitpages.kit_class_of(sheet, kits.HEALER) != cls \
            or not 1 <= cls <= 4:
        return False
    if spell in {s for s in RAV_COSMOS_MORE.values() if s is not None}:
        return True
    return spell in PRIEST_SPELLS and bool(sphere & DRUIDS)


def kit_barred(sheet: bytes, spell: int) -> bool:
    """Whether SHEET's kit never knows SPELL (kits.knows_heal in the sequel's numbers): DSCLOG2's KIT_BARS."""
    from . import kitpages, kits
    kids = kitpages.kit_ids(sheet)
    if kits.AVENGER in kids:
        return spell in RAV_AVENGER_NO_HEAL
    return bool({kits.HEALER, kits.LIFEBINDER} & set(kids)) and spell in RAV_NO_HARM


def casts(sheet: bytes, cls: int, spell: int, sphere: int) -> bool:
    """Whether class CLS of SHEET casts priest spell SPELL (its sphere byte SPHERE): the game's answer, and
    with the kits an Elementalist's (kits.spell_spheres): its own cleric class casts its second sphere's
    spells too (kits.SPHERE2's low bits: the sheet's +3Fh in ravlog's layout, which SHEET is read in); a
    Healer's own cleric class the sphere of the cosmos's (healer_cosmos); none that its kit never knows
    (kit_barred). DSCLOG2's EL_SPHERE."""
    from . import kitpages, kits
    yes = bool(sphere & class_spheres(cls)) or healer_cosmos(sheet, cls, spell, sphere)
    if not yes and spell in PRIEST_SPELLS and kits.ELEMENTALIST in kitpages.kit_ids(sheet) \
            and kitpages.kit_class_of(sheet, kits.ELEMENTALIST) == cls:
        second = sheet[kits.SPHERE2] & kits.SPHERE2_MASK
        yes = 1 <= second <= 4 and bool(sphere & 1 << (second - 1))
    return yes and not kit_barred(sheet, spell)


class RavagerError(Exception):
    pass


def is_wotr_dir(folder: Optional[str], sure: bool = False) -> bool:
    """FOLDER holds Wake of the Ravager (its DSUN.EXE the GOG release's size). SURE: an OSError where that can't be
    told, rather than False."""
    exe = folder and find_file(folder, "DSUN.EXE", sure)
    try:
        return bool(exe) and os.path.getsize(exe) == WOTR_SIZE
    except OSError as e:
        if sure and not isinstance(e, FileNotFoundError):
            raise
        return False


def find_dir(sl_dir: Optional[str] = None, given: Optional[str] = None) -> Optional[str]:
    """Wake of the Ravager's folder: GIVEN, else the one chosen on the Options tab or found beside
    Shattered Lands' SL_DIR or in GOG's usual places (wotrart's search, for its RESOURCE.GFF)."""
    if given:
        return os.path.abspath(given) if is_wotr_dir(given) else None
    from . import wotrart
    found = wotrart.find_resources(sl_dir)
    folder = found and os.path.dirname(found)
    return os.path.abspath(folder) if folder and is_wotr_dir(folder) else None


def write_patched(game_dir: str, dest: str, skip=frozenset()) -> None:
    """DSUNLOG2.EXE: the sequel's DSUN.EXE with PATCHES (but those named in SKIP; ravportraits.SKIP names its
    own)."""
    source = find_file(game_dir, "DSUN.EXE")
    if not source:
        raise RavagerError(f"no DSUN.EXE in {game_dir}")
    if ravportraits.SKIP in skip:
        skip = frozenset(skip) | ravportraits.PATCH_NAMES
    gamepatch.write_patched(source, dest, skip, PATCHES, WOTR_SIZE)


def spell_fixed(data: bytes, skip=frozenset()) -> Tuple[bytes, List[str]]:
    """RESOURCE.GFF's bytes with SPELL_FIXES and RAV_SPELL_FIXES applied (but those named in SKIP), and the names of those
    applied. Each only where the record holds gamepatch's original bytes; anything else raises (a
    RESOURCE.GFF this module doesn't know), and so does a fix not as long as what it replaces (it would move
    the file after it: the table's slip, as gamepatch.patched's)."""
    places = gff.index_places(data, "DATA")
    out, done = bytearray(data), []
    for name, (spell, field) in SPELL_FIXES.items():
        p = _SL[name]
        if len(p.replacement) != len(p.original):
            raise RavagerError(f"the spell fix {name} puts {len(p.replacement)} bytes in place of {len(p.original)}")
        if spell not in places or places[spell][2] != SPELL_SIZE:
            raise RavagerError(f"{RESOURCE_FILE} has no spell record {spell}: not the GOG release's")
        at = places[spell][1] + field
        if bytes(out[at:at + len(p.original)]) != p.original:
            raise RavagerError(f"{RESOURCE_FILE}'s spell {spell} is not as the fix {name} expects")
        if name not in skip:
            out[at:at + len(p.original)] = p.replacement
            done.append(name)
    for name, (spell, field, was, now) in RAV_SPELL_FIXES.items():
        if len(now) != len(was):
            raise RavagerError(f"the spell fix {name} puts {len(now)} bytes in place of {len(was)}")
        if spell not in places or places[spell][2] != SPELL_SIZE:
            raise RavagerError(f"{RESOURCE_FILE} has no spell record {spell}: not the GOG release's")
        at = places[spell][1] + field
        if bytes(out[at:at + len(was)]) != was:
            raise RavagerError(f"{RESOURCE_FILE}'s spell {spell} is not as the fix {name} expects")
        if name not in skip:
            out[at:at + len(was)] = now
            done.append(name)
    if DODGE_FIX not in skip:
        for spell in range(SPELL_COUNT):
            if spell in places and places[spell][2] == SPELL_SIZE:
                at = places[spell][1]
                if struct.unpack_from("<H", out, at + SPELL_FLAGS)[0] & game.DOUBLED_FLAGS:
                    out[at + SPELL_CATEGORY] |= game.CATEGORY_DODGE
        done.append(DODGE_FIX)
    return bytes(out), done


# Slay Living's description (SPIN its number + 1: the sequel's spell 204), which says 3 to 17 for a target that
# saves, as Shattered Lands' did: the sequel's record has Shattered Lands' damage bytes (+0Ch-0Eh: 04 4C 1F, the
# game's half of 4d8), so Shattered Lands' words put right (spelltexts.TEXTS[137]) are the sequel's too
RAV_SLAY_LIVING = 204
ITEM_SLIPS = "item_name_slips"  # (resources_fixed's name for them)
# The item names' slips in RESOURCE.GFF's TEXT 1000 (playtest 2026-12-27): Helmine's cloak in one word, and Xarax's blossom,
# which his talk calls Gavinalia. Pad Ore car to the old name's width to keep the list the same size.
ITEM_NAME_SLIPS = ((b"\r\nMine car\r\n", b"\r\nOre car \r\n"),
                   (b"\r\nStalkerCloak\r\n", b"\r\nStalker Cloak\r\n"), (b"\r\nGarvinalia\r\n", b"\r\nGavinalia\r\n"))
SLAY_TEXT = "slay_text"  # (resources_fixed's name for it, a SKIP's to leave it out)
# CHOOSE A SPELL's window (WIND 17500) is Shattered Lands' to the byte: its 16th and 17th spells (the 4th level's
# 16, the 1st's 17 with the new spells) in a seventh column right of the grid, as there; spellgrid's fix
SPELL_GRID = "spell_grid"
SLAY_TEXT_OLD = b"SLAY LIVING:  Kills one target. If the target makes its save it suffers 3 to 17 pts of damage.\r\n"


def slay_text() -> bytes:
    from . import spelltexts
    return spelltexts.TEXTS[137].encode("ascii") + b"\r\n"


KIT_PAGES = "kit_pages"  # (resources_fixed's name for the kit pages, a SKIP's to leave them out)
ROLL_BUTTONS = "roll_buttons"  # (... for STORE and RECALL on the creation screen: rollstore.rav_chunks)
WEAPON_WINDOW = "weapon_window"  # (... for the weapon window: weaponpages.rav_chunks)
SPECIES_WINDOW = "species_window"  # (... for a ranger's species enemy window: specieswindow.rav_chunks)
PICK_BUTTON_ICON = "pick_icon"  # (... for the Pick Pockets button's purse: icons.rav_pick_icon)
SHAPE_BUTTON_ICONS = "shape_icons"  # (... for the Shapeshift button: druidicons.drawn)
PICK_POINTER = "pick_pointer"  # (... for the pointer while a pick is armed: icons.pick_pointer)
MOD_SOUNDS = "mod_sounds"  # (... for the hiding's and the purse's sounds: sounds.rav_chunks)
INVENTORY_ART = "inventory_art"  # (... for the class pictures on the inventory: inventoryart.rav_chunks)


def resources_fixed(data: bytes, skip=frozenset(), objects: Optional[bytes] = None,
                    sl_dir: Optional[str] = None, game_dir: Optional[str] = None) -> Tuple[bytes, List[str]]:
    """RESOURCE.GFF's bytes with the spell fixes (spell_fixed), the creation panel's kit pages
    (kitpages.rav_chunks: the windows DSCLOG2's KIT PAGE opens, KIT_PAGES), the creation screen's STORE
    and RECALL (rollstore.rav_chunks, ROLL_BUTTONS) and the weapon window (weaponpages.rav_chunks, its
    pictures from OBJECTS, the game's OBJEX.GFF: WEAPON_WINDOW; none without it) unless in SKIP; the
    names of those applied; and the mod's six new wizard spells (ravspells: DATA 320-325, their icons
    from Shattered Lands' in SL_DIR, their texts) unless ravspells.SKIP is in SKIP; last, Shattered Lands'
    interface pictures and icons (ravui: from SL_DIR, the regions' palettes from GAME_DIR, the sequel's folder)
    where the copy still has the game's own, unless ravui.SKIP is in SKIP; then the save and load window's page
    buttons (savepages.rav_chunks, made from its EXIT as ravui left it) unless savepages.SKIP is in SKIP."""
    from . import addlist, art, druidicons, icons, inventoryart, kitpages, lightslot, menuwindow, ravmaps, ravtexts, rollstore, savepages, sounds, specieswindow, spellgrid, weaponpages, wotrart
    out, done = spell_fixed(data, skip)
    if SLAY_TEXT not in skip:  # (Slay Living's description: SL's spelltexts fix, GAME-BUGS.md)
        try:
            said = gff.read_gff(out).get(("SPIN", RAV_SLAY_LIVING + 1), b"")
        except (KeyError, ValueError, IndexError, struct.error, gff.GffError):
            said = b""
        if said == SLAY_TEXT_OLD:  # (only the GOG release's own words put right)
            out = icons.with_chunks(out, {("SPIN", RAV_SLAY_LIVING + 1): slay_text()})
            done.append(SLAY_TEXT)
    if ravtexts.SKIP not in skip:  # (the spell review's descriptions: Shattered Lands' mended ones, the 8th-9th's own)
        out = icons.with_chunks(out, ravtexts.chunks())
        done.append(ravtexts.SKIP)

    def item_slips(chunks):
        names = chunks[("TEXT", 1000)]
        for slip, mended in ITEM_NAME_SLIPS:
            if names.count(slip) != 1:  # (not the GOG release's list: left alone, whole)
                return {}
            names = names.replace(slip, mended)
        return {("TEXT", 1000): names}

    def key_names(chunks):  # (each key's own name, in the place of one no item carries)
        lines = chunks[("TEXT", 1000)].split(b"\r\n")
        for entry, (old, new, _) in KEY_NAMES.items():
            if lines[entry - 1] != old:
                return {}
            lines[entry - 1] = new
        return {("TEXT", 1000): b"\r\n".join(lines)}

    def pick_icon(chunks):  # (a thief's purse, made from the earth Turn Undead's icon)
        earth = wotrart.decode_plnr(chunks[("ICON", icons.TURN_EARTH_ICON)])
        return {("ICON", icons.PICK_ICON): art.plnr_frames([icons.rav_pick_icon(earth)])}

    def shape_icons(chunks):  # (a druid's paw and its own shape, from the same)
        earth = wotrart.decode_plnr(chunks[("ICON", icons.TURN_EARTH_ICON)])
        return {key: art.plnr_frames([rows]) for key, rows in druidicons.drawn(earth, druidicons.WAKE_OF_THE_RAVAGER).items()}

    def pick_pointer(chunks):  # (the boxed face with a purse in its window, from the face the copy shows)
        look = icons.decode(chunks[("ICON", icons.RAV_LOOK_POINTER)])
        return {("ICON", icons.RAV_PICK_POINTER): icons.encode(icons.pick_pointer(look, icons.RAV_PURSE_POINTER_COLOURS))}

    def portraits(chunks):
        source = game_dir and find_file(game_dir, SCRIPT_FILE)
        scripts = None
        if source:
            with opened(source) as f:
                scripts = gff.read_gff(f.read())
        inside = None if ravui.SKIP in skip else ravportraits.emblem(sl_dir, game_dir, gff.read_gff(data))
        return ravportraits.resource_chunks(chunks, scripts, inside)

    plain = (KeyError, ValueError, IndexError, struct.error, gff.GffError)
    # Each: (its name, as SKIP and the names applied have it; what it adds, from the copy's chunks so far; the
    # errors that mean a file not as the GOG release's, which leave it out). In this order: each sees the chunks
    # of those before it, and ravui last, so the mod's own chunks above stay.
    makers = (
        (ITEM_SLIPS, item_slips, plain),
        (KEYS_SKIP, key_names, plain),
        # (CHOOSE A SPELL's icons six to a row: SL's spellgrid, the same window)
        (SPELL_GRID, spellgrid.chunks, plain),
        ("spell_immunity_icon", ravspells.immunity_icon, plain),
        (ravspells.SKIP, lambda c: ravspells.chunks(c, sl_dir), plain),
        # (Sunstroke as Shattered Lands', a bug of the game's put right: with the new spells or without them; none:
        # prepare leaves the program's two Sunstroke patches out with it, the game's own spell whole)
        (ravspells.SUNSTROKE_SKIP, ravspells.sunstroke, plain),
        # (DSCLOG2's WEAPON PICKS opens it: sites 120-125; no psionicists' window to make it from: none)
        (WEAPON_WINDOW, lambda c: weaponpages.rav_chunks(c, gff.read_gff(objects)) if objects else {}, plain),
        # (DSCLOG2's ENEMY_ASK opens it, a ranger's: specieswindow)
        (SPECIES_WINDOW, specieswindow.rav_chunks, plain + (StopIteration,)),
        # (a RESOURCE.GFF without the panel's windows: no kit pages, KITS never shown)
        (KIT_PAGES, kitpages.rav_chunks, (KeyError, ValueError, IndexError, StopIteration, struct.error)),
        # (STORE and RECALL: DSCLOG2's RS_CLICK, site 83; no such buttons to copy: the screen as the game has it)
        (ROLL_BUTTONS, rollstore.rav_chunks, (KeyError, ValueError, IndexError, struct.error)),
        # (a Spellarcher's arrows buttons: DSCLOG2's SPELL ARROWS, site 240; none: prepare leaves the arrows' objects
        # out of the OBJEX.GFF copy, so the Loader never has the buttons shown)
        (ravarrows.SKIP, lambda c: ravarrows.resource_chunks(c, sl_dir), plain),
        # (the Tarrasque, its cinematic and the drakes redrawn: ravfigures)
        (ravfigures.SKIP, ravfigures.resource_chunks, (ravfigures.FigureError, gff.GffError, struct.error)),
        # (a thief's purse on the USE screen: DSCLOG2's PICK POCKETS, sites 180-186; no earth Turn Undead: no icon)
        (PICK_BUTTON_ICON, pick_icon, (KeyError, ValueError, IndexError, struct.error)),
        (SHAPE_BUTTON_ICONS, shape_icons, plain),
        # (the hiding's and the purse's sounds: DSCLOG2's PLAY_SOUND plays them, BVOC 239 and 240)
        (MOD_SOUNDS, sounds.rav_chunks, plain),
        # (DSCLOG2's INV_FIGURE and INV_LOAD read them: sites 251, 252; no SL folder: the sequel's own figures)
        (INVENTORY_ART, lambda c: inventoryart.rav_chunks(c, sl_dir, game_dir), (OSError,) + plain),
        # (the talk window and empty frame at Shattered Lands' size: ravportraits; none unless the scripts' faces
        # can be made that size too, and prepare leaves the program's sites and the faces out with it)
        (ravportraits.SKIP, portraits, (OSError, gff.GffError, struct.error)),
        # (Shattered Lands' interface)
        (ravui.SKIP, lambda c: ravui.chunks(c, sl_dir, game_dir, gff.read_gff(data)), (gff.GffError,)),
        # (the save and load window's PAGE 1 to PAGE 4 and QUICK, after ravui: made from the EXIT the copy shows;
        # DSCLOG2's PAGE_KEY, site 238, takes their clicks; none: PgUp and PgDn alone turn the pages)
        (savepages.SKIP, savepages.rav_chunks, plain),
        # (the game menu with a name beside every button, after ravui: its stone from the buttons the copy shows)
        (menuwindow.SKIP, menuwindow.rav_chunks, plain),
        ("light_slot", lightslot.chunks, plain),
        # (the ADD list with a card of the chosen character: DSCLOG2's LIST_CARD, site 133; none: the game's own list)
        (addlist.SKIP, addlist.rav_chunks, plain),

        # (the area maps too large for their frame, which never showed: ravmaps)
        (ravmaps.SKIP, lambda c: ravmaps.chunks(c, game_dir), (OSError,) + plain),
        # (the pointer while a pick is armed, after ravui: from the boxed face the copy shows; DSCLOG2's PP_POINTER,
        # site 127, shows it; none: prepare leaves that site out, the face as before)
        (PICK_POINTER, pick_pointer, plain),
    )
    for name, make, errors in makers:
        if name in skip:
            continue
        try:
            added = make(gff.read_gff(out))
        except errors:
            continue
        if added:
            out = icons.with_chunks(out, added)
            done.append(name)
    return out, done


def write_resources(game_dir: str, dest: str, skip=frozenset(), sl_dir: Optional[str] = None) -> List[str]:
    """RESOURCE.GFF's copy with the spell fixes, kit pages and weapon window (resources_fixed, the weapons'
    pictures from the game's OBJEX.GFF) and the new spells (their icons from Shattered Lands' SL_DIR),
    written to DEST unless already so; the fixes applied."""
    source = find_file(game_dir, OBJECTS_FILE)
    objects = None
    if source:
        with opened(source) as f:
            objects = f.read()
    from . import owncolors
    with owncolors.kept():
        done = _write_copy(game_dir, RESOURCE_FILE, dest, lambda d, s: resources_fixed(d, s, objects, sl_dir, game_dir), skip)
        owncolors.write(os.path.dirname(dest), *_own_colors(sl_dir, game_dir), owncolors.SCREENS)
    return done


def _own_colors(sl_dir: Optional[str], game_dir: str):
    """owncolors.write's colors: Shattered Lands' and the sequel's steady ones, from their folders; black and none without them."""
    from . import art, ravitems
    try:
        with opened(find_file(sl_dir, "GPLDATA.GFF") if sl_dir else "") as f:
            areas = gff.read_gff(f.read())
        with opened(find_file(game_dir, RESOURCE_FILE)) as f:
            resources = gff.read_gff(f.read())
        return (next(art.palette_colours(v) for k, v in sorted(areas.items()) if k[0] == "PAL " and len(v) >= 768),
                ravitems.stable_colours(resources, ravitems.region_palettes(game_dir)))
    except (OSError, TypeError, KeyError, ValueError, IndexError, StopIteration, struct.error, gff.GffError) as e:
        without(e)
        return [(0, 0, 0)] * 256, ()


def _write_copy(game_dir: str, name: str, dest: str, fixed, skip) -> List[str]:
    source = find_file(game_dir, name)
    if not source:
        raise RavagerError(f"no {name} in {game_dir}")
    with opened(source) as f:
        data, done = fixed(f.read(), skip)
    try:
        with open(dest, "rb") as f:
            if f.read() == data:
                return done
    except OSError:
        pass
    gff.write_atomic(dest, data)
    return done


# The item types: OBJEX.GFF's ALL 4, the sequel's 102 types (15 bytes each: ravlog.TYPE_FIELDS), read into
# memory at the chunk's own length (a copy with 3 more had 105 there, the item names' block after them,
# 2026-11-22: playtest/logs/2026-11-22-ravager-item-types.md). The copy adds the mod's 44 (Shattered Lands'
# 115-158, npcitems.TYPES, DSCLOG's EXTRA_TYPES) after them, as MOD_TYPES on (102-145): the party transfer's
# items of those types take 102 on (mod_type), but five of the plain Ravager weapons backported (SL 148-152),
# which go back as the sequel's own (sequel_weapon_type): their places, 135-139, are kept only to number the
# rest as SL's. SL's darts (153) keep theirs (140): the sequel's two darts were SSI's of no material (38; wooden
# in the mod's copy since 2026-11-29, RAV_MATERIALS) and of stone (43), SL's of wood (2026-11-27). The metal great sword, lotulis and javelin and the obsidian lotulis and bone great sword (SL
# 154-158, 141-145) keep their own: as the sequel's own kind they lost their material (a water cleric's Bone
# Great Sword +1 the sequel's obsidian sword, which a water cleric can't wield; 2026-11-27).
TYPES_CHUNK = ("ALL ", 4)
TYPE_SIZE = 15
GAME_TYPES = 102
MOD_TYPES = 44  # (npcitems.TYPES)
# ... and after them Shattered Lands' own weapon types of a kind and material the sequel has no type of (the
# user's, 2026-11-27: every weapon kind and material of SL's in the sequel too), each SL's record (IT1R's, the
# Loader's fixes made: itemtables): a party transfer's weapons of that kind and material take them
# (ravitems.sequel_type). The sequel has bone long swords nowhere (its long swords wood, obsidian and metal):
# SL's Long Sword (type 81: 1d8/1d12, 2 lb, bone; SL's Swiftbite, Hornblade and Draketooth of other bone
# types take it too).
SL_EXTRA_TYPES = (81,)
SL_EXTRA_RECORDS = (bytes.fromhex("010030001400fa00010501010801000078160001"),)
EXTRA_FIRST = GAME_TYPES + MOD_TYPES  # (146)
# ... and after those Shattered Lands' Chameleon Gloves' type (37: leather, a weapon worn in a hand, 1d2, their touch
# blinding), SL's record. SSI's transfer gave the gloves (ITEMS.BIN's pair, 31210: RAV_OBJECT_TYPES) type 53, of no
# material and no weapon, which a gem and a sceptre share; they take SL's own now, so they are as in Shattered Lands
# (the user's, 2026-11-29: materials for the sequel's items of none, as Shattered Lands' got; SL's gloves are
# leather, no weaker material's to-hit: the -3 was the Quicksilver Glove's, itemtables.TYPE_FIXES).
SL_GLOVES_TYPE = 37
SL_GLOVES_RECORD = bytes.fromhex("010000000100fa000505010102010000ff1f0000")
GLOVES_OWN = EXTRA_FIRST + len(SL_EXTRA_TYPES)  # (147)
# ... and after them the Chitinward's three (SL 159-161, game.KREEN_TYPES: three of npcitems.TYPES, thri-kreen
# only; the user's, 2026-11-30), so the sequel's numbers before them stay as they were (a save already in the sequel
# keeps its items' types): mod_type gives them.
KREEN_OWN = GLOVES_OWN + 1  # (148-150)
TORCH_TYPE = KREEN_OWN + 3
LANTERN_TYPE = TORCH_TYPE + 1
# ... and after them Grey's Scale's arm piece (Shattered Lands' type 54 as itemtables.TYPE_FIXES has it: metal,
# scale's AC 1), which a party taken across brings as a piece +2 (greyscale.py): on the sequel's metal arm armour
# (type 2, chain's AC 2), where ITEMS.BIN's pair put it, it was AC 4 against Shattered Lands' 3. Its leg piece
# takes the sequel's metal leg armour (63), AC 1 as SL's mended 24 is.
SL_GREY_ARMS_RECORD = bytes.fromhex("000000003200fa000403000000000080" "6f120100")
GREY_ARMS_OWN = LANTERN_TYPE + 1
MOONLIGHT_OWN = GREY_ARMS_OWN + 1  # (moonlight.py's sword, SL's record: DSCLOG2's MOON_SWORD)
# ... and last the Drake Shield's (Shattered Lands' type 34: leather, AC 2), which has no row in the sequel: on its leather
# shield (91, AC 1) a party's lost a point of AC. No weapon, so DSCLOG2's KIND_OF_TYPE (KIND_TYPES rows) stops before it.
DRAKE_SHIELD_TYPE = 34
SL_DRAKE_SHIELD_RECORD = bytes.fromhex("040000006400fa0005050000000000806f160201")
DRAKE_SHIELD_OWN = MOONLIGHT_OWN + 1
RAV_TYPE_COUNT = DRAKE_SHIELD_OWN + 1  # (ALL 4's rows in the Loader's copy)


def wotr_type(sl: bytes) -> bytes:
    """A Shattered Lands item type (20 bytes) in the sequel's layout: its words at +2, +4 and +6 as
    bytes (none of the mod's is over 255), +8 to +12h one for one, its last byte gone."""
    out = bytearray(TYPE_SIZE)
    for at, to in ((0, 0), (2, 1), (4, 2), (6, 3)):
        word, = struct.unpack_from("<H", sl, at)
        if word > 0xFF:
            raise RavagerError(f"an item type's word {word} at +{at:X}h doesn't fit the sequel's byte")
        out[to] = word
    out[4:TYPE_SIZE] = sl[8:8 + TYPE_SIZE - 4]
    return bytes(out)


# The sequel's item types' weapon kinds (specialize.KINDS' numbers: DSCLOG2's KIND_OF_TYPE, less 1), from
# OBJEX.GFF's items' names, dice and two-handed bit: its own (the Longswords, Flameblade, Magma blade; Club,
# Toothed Club; the Daggers; Maces; Axes; Great Axe; Pick; Quarterstaff; Polearm; Gythka; Cahulaks; Chatchka;
# Bow; Sling; Staff Sling; and SL's six kinds from the sequel: the Twohand Sword and the Crystal sword, both
# two-handed 1d10; Lotulis; Double Spear; Trikal; Javelin; the two Darts), and the mod's (mod_type: SL's
# 115-158, specialize.KIND_OF_TYPE's; five plain ones go back as the sequel's own: sequel_weapon_type).
# ravlog's layout makes it specialize.KIND_OF_TYPE while the sequel is attached.
_RAV_OWN_KINDS = {
    "long sword": (16, 47, 69, 73, 97), "club": (29, 89), "dagger": (37, 72, 99), "mace": (67, 74),
    "axe": (8, 48), "great axe": (51,), "pick": (79,), "quarterstaff": (85,), "polearm": (80,),
    "gythka": (52,), "cahulaks": (24,), "chatkcha": (25,), "bow": (18,), "sling": (93,), "staff sling": (98,),
    "two-handed sword": (101, 35), "lotulis": (61,), "double spear": (39,), "trikal": (100,),
    "javelin": (59,), "darts": (38, 43)}


def rav_kinds() -> Dict[int, int]:
    """The sequel's item types' weapon kinds (_RAV_OWN_KINDS, and the mod's types SL's)."""
    from . import specialize
    out = {t: specialize.KINDS.index(kind) for kind, types in _RAV_OWN_KINDS.items() for t in types}
    for kind, types in specialize._TYPES.items():  # (SL's, whatever ravlog's layout has made KIND_OF_TYPE)
        out.update({mod_type(t): specialize.KINDS.index(kind) for t in types
                    if game.GAME_TYPES <= t < game.GAME_TYPES + MOD_TYPES})
        out.update({EXTRA_FIRST + i: specialize.KINDS.index(kind) for i, t in enumerate(SL_EXTRA_TYPES)
                    if t in types})
        out.update({mod_type(t): specialize.KINDS.index(kind) for t in types if t == game.MOONLIGHT_TYPE})
    return out


# The sequel's weapons with no kind of SL's 22, and the kind each counts as for weapon specialization alone
# (DSCLOG2's SPEC_KINDS_OWN; as SL's spell-made weapons, specialize.CONJURED_KINDS, which ravlog's
# layout makes these): the nearest of SL's kinds, the reasoning in DEVELOPMENT-RULES.md
_RAV_SPEC_KINDS = {
    13: "long sword",  # Bloodletter (a 1d8 blade)
    81: "mace", 68: "mace", 95: "mace",  # Promere hammer, Jasmine, Spirit hammer (the spell's)
    90: "club",  # Shillelagh (the spell's)
    87: "bow",  # Rainbow (the spell's bow)
}


# The sequel's weapons of no kind that count for an elf's +1 (game.ELF_OWN_TYPES, ravlog's layout; DSCLOG2's
# ELF_HIT): Bloodletter, a long sword. Not the Rainbow, a spell's bow, as a halfling's +1 leaves it out
ELF_OWN_TYPES = (13,)


def rav_spec_kinds() -> Dict[int, int]:
    """_RAV_SPEC_KINDS by specialize.KINDS' numbers."""
    from . import specialize
    return {t: specialize.KINDS.index(kind) for t, kind in _RAV_SPEC_KINDS.items()}


# Shattered Lands' plain Ravager weapons backported (game.TWOHAND_SWORD_TYPE to JAVELIN_TYPE, 148-152): in
# the sequel the sequel's own type of that weapon, by its kind (specialize.KINDS' two-handed sword, lotulis,
# double spear, trikal, javelin), of the same material. SL's darts (153, wood) are the mod's type (140), as the
# metal, obsidian and bone ones (154-158): the sequel had no wooden darts (its 38 of no material, wooden
# since 2026-11-29: RAV_MATERIALS; 43 stone), so the darts kept their kind but not their material (2026-11-27).
SEQUEL_WEAPON_OF_KIND = {16: 101, 17: 61, 18: 39, 19: 100, 20: 59}
SEQUEL_OWN_WEAPONS = range(game.TWOHAND_SWORD_TYPE, game.JAVELIN_TYPE + 1)


def sequel_weapon_type(sl_type: int) -> Optional[int]:
    """The sequel's own type for SL_TYPE when it is one of the five plain Ravager weapons backported to
    Shattered Lands that the sequel has of the same material (SEQUEL_OWN_WEAPONS), else None."""
    from . import specialize
    if sl_type not in SEQUEL_OWN_WEAPONS:
        return None
    return SEQUEL_WEAPON_OF_KIND.get(specialize.KIND_OF_TYPE.get(sl_type, -1))


def mod_type(sl_type: int) -> int:
    """The sequel's number for the mod's Shattered Lands item type SL_TYPE (115 on; the Chitinward's KREEN_OWN on)."""
    if sl_type == game.MOONLIGHT_TYPE:
        return MOONLIGHT_OWN
    if sl_type == game.LANTERN_TYPE:
        return LANTERN_TYPE
    if sl_type == game.TORCH_TYPE:
        return TORCH_TYPE
    if sl_type in game.KREEN_TYPES:
        return KREEN_OWN + game.KREEN_TYPES.index(sl_type)
    return GAME_TYPES + sl_type - game.GAME_TYPES


# The sequel's plain weapons' class lists (a type's word at +0Ch, one bit a class: the air, earth, fire and water
# cleric 1, 2, 4, 8, the druid 10h, fighter 20h, gladiator 40h, preserver 80h, psionicist 100h, ranger 200h, thief
# 400h) made Shattered Lands' (the user's: as it works in SL is how it should work in the sequel): each that of SL's
# plain type of the same kind and material (Shattered Lands' Loader's own records and fixes, itemtables.TYPE_FIXES:
# every dagger the air cleric's). SSI's differ in places: the obsidian axe (48) a gladiator's alone, the gythka no
# air cleric's, the staff sling a water cleric's and no preserver's, the polearm no fighter's or ranger's (so a
# Myrmidon, whose second weapon spec is the polearm, could use none: the kit sweep, 2026-11-28), the stone dagger
# no air cleric's or druid's (so an air cleric's starting obsidian dagger was refused). The kit thread's list,
# then the rest compared by kind and material against SL's (2026-11-29). Bloodletter (13), the Promere Hammer (81),
# Jasmine (68) and the Crystal Sword (35) kept SSI's lists till the user's ask of 2026-11-30 ("fix them first"):
# now SL's metal long sword's, metal mace's and obsidian two-handed sword's. The wooden long sword (16, Agafari
# Sage) has no SL type of its kind and material: SL's rule by material, its plain wooden melee weapons' classes
# (the club's 177Ah) less the psionicist (no long sword is a psionicist's), so an earth or water cleric's as wood
# is. The obsidian mace (74) keeps SSI's, as the spells' named blades (Flameblade 47, Magma blade 69): a mace
# never magic, and the spells' own weapons. Those already as SL's (the metal long sword 97,
# the club, pick, quarterstaff, chatkcha, bow and sling) aren't listed. Set, not or-ed: a class SL's type refuses is
# refused in the sequel too. test_ravfirstweapon checks each against SL's own file.
SL_CLASSES = {
    37: 0x1FF3, 72: 0x1FF7, 99: 0x1FF3,  # the stone, obsidian and metal daggers (SL's 33, 17, 124)
    13: 0x1672,  # Bloodletter, a metal long sword (SL's 47)
    16: 0x167A,  # the wooden long sword, Agafari Sage (SL has none: its wooden melee weapons' classes, no psionicist)
    81: 0x1672, 68: 0x1672,  # the Promere Hammer and Jasmine, metal maces (SL's 125)
    35: 0x166E,  # the Crystal Sword, an obsidian two-handed sword (SL's 148)
    73: 0x167E,  # the obsidian long sword (SL's 45)
    67: 0x167A,  # the bone mace (SL's 20)
    8: 0x177A, 48: 0x177E,  # the metal and obsidian axes (SL's 22, 121)
    51: 0x166E,  # the obsidian great axe (SL's 138)
    80: 0x167A,  # the polearm, of bone (SL's 19, 111)
    52: 0x177B,  # the gythka (SL's)
    24: 0x167B,  # the cahulaks, of bone (SL's 21)
    98: 0x1EF1,  # the staff sling (SL's 0)
    101: 0x166E,  # the obsidian two-handed sword (SL's 148)
    61: 0x167A,  # the stone lotulis (SL's 149)
    39: 0x1040, 100: 0x1040,  # the double spear and the trikal (SL's 150, 151)
    59: 0x127F,  # the obsidian javelin (SL's 152)
    38: 0x1FFB, 43: 0x1FFB,  # the darts (SL's 153; its one darts type)
}
TYPE_CLASSES = 0x0C


def _sl_classes(record: bytes, kind: int) -> bytes:
    """RECORD (the sequel's type KIND, or an object's copy of it) with Shattered Lands' class list (SL_CLASSES)."""
    if kind not in SL_CLASSES or len(record) != TYPE_SIZE:
        return record
    out = bytearray(record)
    struct.pack_into("<H", out, TYPE_CLASSES, SL_CLASSES[kind])
    return bytes(out)


# The sequel's item types' weights (the type's +2: SL's word +4, tenths of a pound; one byte, so 255 at most). The
# sequel keeps every routine of SL's that reads them ("Cannot use two heavy weapons" over 30, a backstab's weapon 40
# or less, the item box's "HEAVY", a creature's equipping; its load check adds up a field items haven't, so never
# refuses, as SL's doesn't), but 71 of its
# 102 types hold 0 and some of SSI's others are oddly light (a two-handed sword 20). Each type: (SSI's byte, the
# Loader's), from Shattered Lands' type of the same kind and material (ITEMS.BIN's pairs), the Loader's backported
# sequel weapons (npcitems.TYPES 148-153), else the nearest item or the AD&D PHB; furniture, doors, bodies and
# monsters' and spells' missiles left as they are. The leather chest 96 (the arm and leg pieces' 36 and 18 make
# the PHB's 15 lb; SL's own 750 is out of line, and the Loader gives SL's 96 too: itemtables.LEATHER_CHEST).
# The small things (9: keys, gems, rope, coins, the transfer's keepsakes) 1, as SL's small things (its type
# 60), not SSI's 10: the same item weighs the same in both games (the owner's, 2026-11-27;
# test_item_weights checks every item both games have). reports/wake-of-the-ravager-item-weights.md has the table.
TYPE_WEIGHT = 2
TYPE_KIND_RECORD = 4  # (an object's RDFF copy of its type: kind 4, its number the type's)
RAV_WEIGHTS = {
    1: (0, 86), 2: (0, 50), 3: (0, 36), 4: (0, 74), 5: (0, 50), 6: (0, 10), 7: (0, 10), 8: (0, 70), 9: (10, 1),
    10: (0, 10), 12: (0, 1), 13: (0, 40), 17: (0, 1), 18: (0, 30), 21: (0, 5), 24: (0, 120), 25: (0, 5),
    28: (0, 10), 29: (0, 30), 30: (0, 175), 31: (75, 200), 32: (0, 96), 33: (0, 150), 34: (0, 200),
    35: (10, 150), 38: (0, 5), 39: (50, 60), 42: (0, 1), 43: (0, 5), 44: (0, 1), 46: (0, 1), 47: (0, 40),
    48: (10, 30), 51: (0, 70), 52: (0, 120), 55: (0, 15), 56: (0, 15), 57: (0, 20), 59: (0, 20), 61: (20, 100),
    62: (0, 86), 63: (0, 50), 64: (0, 18), 65: (0, 74), 66: (0, 74), 67: (0, 100), 68: (0, 100), 69: (0, 40),
    70: (0, 1), 72: (0, 10), 73: (0, 30), 77: (0, 1), 78: (0, 1), 80: (0, 150), 81: (0, 100), 85: (0, 40),
    87: (0, 30), 88: (0, 1), 89: (10, 30), 90: (0, 10), 91: (0, 50), 92: (0, 50), 93: (0, 5), 95: (0, 40),
    96: (0, 1), 97: (0, 40), 98: (0, 20), 99: (1, 10), 100: (0, 80), 101: (20, 150)}


def weighted(record: bytes, kind: int) -> bytes:
    """The sequel's type record RECORD (TYPE_SIZE bytes) of type KIND with the Loader's weight (RAV_WEIGHTS),
    as it is if KIND has none or RECORD isn't SSI's (RavagerError: SSI's byte not as expected)."""
    if kind not in RAV_WEIGHTS or len(record) != TYPE_SIZE:
        return record
    ssi, ours = RAV_WEIGHTS[kind]
    if record[TYPE_WEIGHT] == ours:
        return record
    if record[TYPE_WEIGHT] != ssi:
        raise RavagerError(f"item type {kind}'s weight is {record[TYPE_WEIGHT]}, not the GOG release's {ssi}")
    out = bytearray(record)
    out[TYPE_WEIGHT] = ours
    return bytes(out)


def weighted_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4, GAME_TYPES of them) with RAV_WEIGHTS."""
    return b"".join(weighted(types[k * TYPE_SIZE:(k + 1) * TYPE_SIZE], k) for k in range(len(types) // TYPE_SIZE))


# The sequel's melee weapons' range (a type's +6, SL's +0Ah): the Double Spear's 2 made 1, as Shattered Lands'
# double spear (npcitems.TYPES) and Dark Sun's. The attack's set-up (5C5E1h) lets a weapon swing from as far
# as its range and takes a swing from 2 squares as a shot (5C77Dh: its distance above 1): the hit routine
# then takes the type's shots a round (+7: the double spear's 2, one attack a round) in place of the
# sheet's, DEX's adjustment to hit in place of STR's and no STR on the damage; and the computer's choice
# of an attack (5BDC2h) holds the target's distance against the range, so a double spear under Computer
# Control swung from 2 squares, once a round, and the DAM lines (7B0B4h) showed it as a missile weapon.
# (The playtest: logs/2026-11-26-ravager-weapon-traits.md.) RAV_SKIP=melee_range is the control.
TYPE_RANGE = 6
RAV_RANGES = {39: (2, 1)}


# The sequel's club, toothed club, bow and sling as Shattered Lands' (a type's +4, SL's +8: the material's low
# nibble, 40h none, 80h no weaker material's to-hit): SSI's sequel made them of no material (40h), where SL's
# club and bow are wood (80h) and its sling leather (85h). By SL's rules (DSCLOG2's SPHERE_ALLOWS) an earth or
# water cleric, druid or ranger may use a wooden club or bow and a leather sling, but nothing of no material,
# so in the sequel they were refused them (2026-11-27). Each: (SSI's byte, SL's).
# The sequel's other weapons and armour of no material made Shattered Lands' too, as its own Great Axe +3 and
# Quicksilver Glove were (itemtables.TYPE_FIXES; the user's, 2026-11-29: "find material for them like we did for
# Shattered Lands"), the 80h kept, so no attack changes (a magic weapon takes no weaker material's to-hit in either
# game): the arrows (6, and 7, the Arrows of Harm and Binding) and darts (38) wood, as SL's; the Gloves +3 (42)
# and the transfer's Quicksilver Glove (86) leather, as SL's gloves; the Helm, Helm +1 and Helm +3 (55, a hat too)
# leather, as the Helm of Might, and the Helms of Gaze Reflection and Domination (56) metal, as the Helm of
# Contemplation; the Crystal Sword (35) obsidian (its crystal is glass, the clue book's shard forged in the
# volcano) and the Promere Hammer (81) metal, as Promere's Armor. Bloodletter (13) is metal already. What SL gives
# no material keeps none: rings, amulets and necklaces, belts, boots, cloaks, the Ioun Stones and the Circlet,
# and type 53, a gem's and a sceptre's (the Chameleon Gloves, SSI's transfer's, take SL's own: GLOVES_OWN).
TYPE_MATERIAL = 4
RAV_MATERIALS = {29: (0x40, 0x80), 89: (0xC0, 0x80), 18: (0x40, 0x80), 93: (0x40, 0x85),
                 6: (0x40, 0x80), 7: (0xC0, 0x80), 38: (0x40, 0x80), 42: (0xC0, 0x85), 86: (0xC0, 0x85),
                 55: (0x40, 0x05), 56: (0xC0, 0x04), 35: (0xC0, 0x83), 81: (0xC0, 0x84)}


def materialled(record: bytes, kind: int) -> bytes:
    """The sequel's type record RECORD of type KIND with SL's material (RAV_MATERIALS); as it is if KIND has
    none or RECORD's byte isn't SSI's."""
    if kind not in RAV_MATERIALS or len(record) != TYPE_SIZE or record[TYPE_MATERIAL] != RAV_MATERIALS[kind][0]:
        return record
    out = bytearray(record)
    out[TYPE_MATERIAL] = RAV_MATERIALS[kind][1]
    return bytes(out)


def materialled_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4) with RAV_MATERIALS."""
    return b"".join(materialled(types[k * TYPE_SIZE:(k + 1) * TYPE_SIZE], k) for k in range(len(types) // TYPE_SIZE))


def ranged(record: bytes, kind: int) -> bytes:
    """The sequel's type record RECORD of type KIND with the Loader's melee range (RAV_RANGES); as it is if
    KIND has none or RECORD's byte isn't SSI's."""
    if kind not in RAV_RANGES or len(record) != TYPE_SIZE or record[TYPE_RANGE] != RAV_RANGES[kind][0]:
        return record
    out = bytearray(record)
    out[TYPE_RANGE] = RAV_RANGES[kind][1]
    return bytes(out)


def ranged_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4) with RAV_RANGES."""
    return b"".join(ranged(types[k * TYPE_SIZE:(k + 1) * TYPE_SIZE], k) for k in range(len(types) // TYPE_SIZE))


# The sequel's darts' rate of fire (a type's +7, in halves a round; SL's +0Bh): SSI rated its darts (38: Darts and
# Darts +1) 1, half a throw a round, where AD&D throws darts 3 a round (Combat & Tactics: no missile Dark Sun has
# under 1) and Shattered Lands' darts (the mod's type, 140) 2. Made 4, 2 a round, as SL's (the user's choice,
# 2026-11-30, with DSCLOG's and DSCLOG2's floor of one a round for every missile: MISSILE_LEAST). A specialist's
# rate stays the darts' MISSILE_RATE (specialize.MISSILE_RATES). RAV_SKIP=dart_rate is the control.
TYPE_RATE = 7
RAV_RATES = {38: (1, 4)}
RATES_SKIP = "dart_rate"


def rated(record: bytes, kind: int) -> bytes:
    """The sequel's type record RECORD of type KIND with the Loader's rate of fire (RAV_RATES); as it is if
    KIND has none or RECORD's byte isn't SSI's."""
    if kind not in RAV_RATES or len(record) != TYPE_SIZE or record[TYPE_RATE] != RAV_RATES[kind][0]:
        return record
    out = bytearray(record)
    out[TYPE_RATE] = RAV_RATES[kind][1]
    return bytes(out)


def rated_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4) with RAV_RATES."""
    return b"".join(rated(types[k * TYPE_SIZE:(k + 1) * TYPE_SIZE], k) for k in range(len(types) // TYPE_SIZE))


# The sequel's stone lotulis (61) and its double spear (39): SSI gave them 2d4 and 1d6 (a type's +8 sides, +9 count; SL's
# +0Ch, +0Dh), where The Complete Gladiator's Handbook (p. 32) has 1d10/1d12 and 1d8/1d8, as Shattered Lands' (npcitems.TYPES)
# and the sequel's metal and obsidian lotulises (142, 144). Made the book's (the user's card, 2027-01-01); against a large
# target by their kind (DSCLOG2's LARGE_DICE). Each: (SSI's sides and count, the book's). RAV_SKIP=book_dice is the control.
TYPE_SIDES = 8
RAV_DICE = {39: (bytes((6, 1)), bytes((8, 1))), 61: (bytes((4, 2)), bytes((10, 1)))}
DICE_SKIP = "book_dice"


def diced(record: bytes, kind: int) -> bytes:
    """The sequel's type record RECORD of type KIND with the book's damage dice (RAV_DICE); as it is if KIND has
    none or RECORD's aren't SSI's."""
    if kind not in RAV_DICE or len(record) != TYPE_SIZE or record[TYPE_SIDES:TYPE_SIDES + 2] != RAV_DICE[kind][0]:
        return record
    return record[:TYPE_SIDES] + RAV_DICE[kind][1] + record[TYPE_SIDES + 2:]


def diced_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4) with RAV_DICE."""
    return b"".join(diced(types[k * TYPE_SIZE:(k + 1) * TYPE_SIZE], k) for k in range(len(types) // TYPE_SIZE))


# The sequel's neck items (type 70) are of a stacking type (a type's +0Bh, bit 2), as darts are; Shattered Lands' aren't,
# nor is anything else worn. The game keeps a stack's count at an item's +2 and its power at +0Eh, over the charges
# (7B99Ah, as an item is put on), so Ular's Collar, DEX +3 by its charges, gave DEX 25 once it was taken off and put on
# again. Without the bit its power goes to +2, as any other worn item's, the charges stay, and it is one item at its
# own price (playtest/logs/2026-12-26-silk-robe-and-collar.md). RAV_SKIP=single_necks is the control.
# The Metal Daggers +1 and +2 (objects 731 and 745) are of a stacking type of their own (99) too, each a stack of none: a
# shop asked and paid their price times 0, so one cost nothing and sold for nothing. Without the bit each is one dagger at
# its price, in a saved game as well (playtest/logs/2026-12-27-wake-playtest-faults.md).
TYPE_FLAGS = 0x0B
STACKS = 0x02
NECK_TYPE = 70
SINGLE_TYPES = (NECK_TYPE, 99)
NECKS_SKIP = "single_necks"


def single(record: bytes, kind: int) -> bytes:
    """The sequel's type record RECORD of type KIND, one of SINGLE_TYPES without its stacking bit; any other as it is."""
    if kind not in SINGLE_TYPES or len(record) != TYPE_SIZE or not record[TYPE_FLAGS] & STACKS:
        return record
    out = bytearray(record)
    out[TYPE_FLAGS] &= ~STACKS
    return bytes(out)


def single_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4) with neck items and metal daggers that don't stack."""
    return b"".join(single(types[k * TYPE_SIZE:(k + 1) * TYPE_SIZE], k) for k in range(len(types) // TYPE_SIZE))


def _weighted_copy(record: bytes, kind: int) -> bytes:
    try:
        return weighted(record, kind)
    except RavagerError:
        return record  # (a copy that isn't SSI's record, a transfer's of another table: left as it is)


def weighted_objects(chunks: gff.Chunks, air: bool = True, weights: bool = True, ranges: bool = False,
                     materials: bool = False, rates: bool = False, necks: bool = False, dice: bool = False) -> gff.Chunks:
    """CHUNKS' RDFF chunks whose copies of a type (TYPE_KIND_RECORD, the type's number its own) RAV_WEIGHTS
    (with WEIGHTS), RAV_RANGES (with RANGES), RAV_MATERIALS (with MATERIALS) or RAV_RATES (with RATES) or RAV_DICE (with DICE) changes, or the neck's (with
    NECKS), with the Loader's weight, range, material, rate, dice and no stacking: they are kept in step with ALL 4, which the game's checks read. AIR (the mod's types on: mod_types_table) gives the
    copies of the plain weapons Shattered Lands' class lists too (SL_CLASSES), as ALL 4."""
    from . import dataitems
    out: gff.Chunks = {}
    for key, chunk in chunks.items():
        if key[0] != "RDFF":
            continue
        try:
            recs, end = dataitems.records(chunk)
        except (ValueError, struct.error):
            continue
        def fixed(r):
            data = _weighted_copy(r.data, r.number) if weights else r.data
            data = ranged(data, r.number) if ranges else data
            data = materialled(data, r.number) if materials else data
            data = rated(data, r.number) if rates else data
            data = single(data, r.number) if necks else data
            data = diced(data, r.number) if dice else data
            return r._replace(data=_sl_classes(data, r.number) if air else data)
        new = [fixed(r) if r.kind == TYPE_KIND_RECORD and r.number < GAME_TYPES else r for r in recs]
        if new != recs:
            out[key] = dataitems.chunk(new, end)
    return out


# The sequel's objects of another material than Shattered Lands' same item, each made of SL's (the user's,
# 2026-11-27: "It is metal in Shattered Lands, then it should be metal in the sequel"): Dragonsbane (675, +4)
# an obsidian long sword (73), SL's a metal one, now the sequel's metal long sword (97, Bloodwrath's: the same
# record but the material and the fire cleric's bit). So SL's Dragonsbane crosses as the sequel's own (ITEMS.BIN's
# pair, the same kind and material again: ravtransfer.weapon_pairs), one Dragonsbane, not two. Each object:
# (SSI's type, SL's material's).
RAV_OBJECT_TYPES = {675: (73, 97), 31210: (53, GLOVES_OWN)}  # (and the Chameleon Gloves: SL_GLOVES_RECORD)


def retyped_objects(chunks: gff.Chunks) -> gff.Chunks:
    """CHUNKS' objects of RAV_OBJECT_TYPES (RDFF chunks) of their new type: the item's type word (+0Ah) and its
    copy of the type (TYPE_KIND_RECORD) the new type's (ALL 4's record, CHUNKS' own); none if CHUNKS has no
    type table or the object isn't SSI's."""
    from . import dataitems
    types = chunks.get(TYPES_CHUNK)
    out: gff.Chunks = {}
    if types is None:
        return out
    if len(types) == GAME_TYPES * TYPE_SIZE:
        types = mod_types_table(types)  # (a new type among the mod's: the Chameleon Gloves')
    for obj, (old, new) in RAV_OBJECT_TYPES.items():
        rdff = chunks.get(("RDFF", obj))
        if rdff is None or (new + 1) * TYPE_SIZE > len(types):
            continue
        try:
            recs, end = dataitems.records(rdff)
        except (ValueError, struct.error):
            continue
        items = [r for r in recs if r.kind == 1 and len(r.data) >= 0x0C and
                 struct.unpack_from("<h", r.data, 0)[0] == -obj and struct.unpack_from("<H", r.data, 0x0A)[0] == old]
        copies = [r for r in recs if r.kind == TYPE_KIND_RECORD and r.number == old]
        if len(items) != 1 or len(copies) != 1:
            continue
        def fixed(r):
            if r is items[0]:
                data = bytearray(r.data)
                struct.pack_into("<H", data, 0x0A, new)
                return r._replace(data=bytes(data))
            if r is copies[0]:
                return r._replace(number=new, data=types[new * TYPE_SIZE:(new + 1) * TYPE_SIZE])
            return r
        out[("RDFF", obj)] = dataitems.chunk([fixed(r) for r in recs], end)
    return out


# The sequel's magic bracers (its type 20: leather, worn on the arms, AC 1, for preservers alone; the Bracer +1 of
# Fermin and Matthias, object 30007, and the Bracer +3 of Raenika and the Underdark's chest, 30008) made the mod's
# Bracers of Defense (the user's, 2026-11-29: "rename these items so they match how we handled bracers of defense",
# "so they aren't outclassed by the ones we already introduced in Shattered Lands"): of its type
# (mod_type(game.BRACERS_TYPE): not armour, every class, AC 10 less their plus), named as Shattered Lands'
# (BRACERS/DEFNS+N), priced as worldgear.bracers (bracers_price: the DMG's 3,000 a point of AC): the +1 AC 4, the +3 AC 2,
# and the plain Bracer its people carry AC 9 (the user's, 2026-11-29: "turn them into bracers of defense ac9"); the
# shops' plain pair is AC 8 (ravgear.REPLACED, made from the objects as the game has them).
RAV_BRACERS_TYPE = 20
RAV_BRACERS_PLUS = {0: 1, 1: 6, 3: 8}
BRACERS_OBJECTS_SKIP = "bracers_of_defense"


def bracers_objects(chunks: gff.Chunks, table: bytes, keep: Optional[Collection[int]] = None) -> gff.Chunks:
    """CHUNKS' objects (RDFF) with the sequel's bracers (RAV_BRACERS_TYPE, a plus in RAV_BRACERS_PLUS) as the
    mod's Bracers of Defense, their copy of the type TABLE's (the mod's type table: mod_types_table); none without
    the mod's types in TABLE. The objects KEEP (default the shops whose plain pair ravgear.REPLACED makes the AC 8
    one, from the objects as the game has them) are left as they are."""
    from . import dataitems, ravgear, worldgear
    keep = ravgear.REPLACED if keep is None else keep
    new = mod_type(game.BRACERS_TYPE)
    record = table[new * TYPE_SIZE:(new + 1) * TYPE_SIZE]
    out: gff.Chunks = {}
    if len(record) != TYPE_SIZE:
        return out
    for key, rdff in chunks.items():
        if key[0] != "RDFF" or key[1] in keep:
            continue
        try:
            recs, end = dataitems.records(rdff)
        except (ValueError, struct.error):
            continue
        items = [r for r in recs if r.kind == 1 and len(r.data) > 0x16 and
                 struct.unpack_from("<H", r.data, 0x0A)[0] == RAV_BRACERS_TYPE and r.data[0x16] in RAV_BRACERS_PLUS]
        if not items:
            continue
        others = any(r.kind == 1 and len(r.data) > 0x16 and struct.unpack_from("<H", r.data, 0x0A)[0] == RAV_BRACERS_TYPE
                     and r not in items for r in recs)  # (a plain one beside them keeps the type's copy)

        def fixed(r):
            if r in items:
                data = bytearray(r.data)
                plus = RAV_BRACERS_PLUS[data[0x16]]
                struct.pack_into("<H", data, 0x0A, new)
                struct.pack_into("<H", data, 6, worldgear.bracers_price(10 - plus))
                struct.pack_into("<H", data, 0x14, mod_name(worldgear.BRACERS_NAME))
                data[0x16] = plus
                return r._replace(data=bytes(data))
            if r.kind == TYPE_KIND_RECORD and r.number == RAV_BRACERS_TYPE and not others:
                return r._replace(number=new, data=record)
            return r
        out[key] = dataitems.chunk([fixed(r) for r in recs], end)
    return out


def mod_types_table(types: bytes) -> bytes:
    """The sequel's type table TYPES (ALL 4), its plain weapons' class lists Shattered Lands' (SL_CLASSES), with the
    mod's after it."""
    from . import npcitems
    out = bytearray(types)
    for t in SL_CLASSES:
        if (t + 1) * TYPE_SIZE <= len(out):
            out[t * TYPE_SIZE:(t + 1) * TYPE_SIZE] = _sl_classes(bytes(out[t * TYPE_SIZE:(t + 1) * TYPE_SIZE]), t)
    return bytes(out) + b"".join(wotr_type(t) for t in npcitems.TYPES[:MOD_TYPES] + SL_EXTRA_RECORDS + (SL_GLOVES_RECORD,)
                                             + tuple(npcitems.TYPES[t - game.GAME_TYPES] for t in (*game.KREEN_TYPES, game.TORCH_TYPE, game.LANTERN_TYPE))
                                             + (SL_GREY_ARMS_RECORD, npcitems.TYPES[game.MOONLIGHT_TYPE - game.GAME_TYPES],
                                                SL_DRAKE_SHIELD_RECORD))


# The item box (right-click an item) draws a picture 16 pixels or less in a frame, its text from 28 down; a
# bigger one bare, its text from its height + 12 down (DSUN.EXE 99F3Ah, Shattered Lands' 8BBE4h): the sequel's
# gythkas (23), two-handed weapons and the like put a weapon's damage line on the row the box's INFO button
# shares, and the line ran into it ("2D4+1/1D10+1", Daaki's, 2026-11-29). So, as Shattered Lands' box
# (icons.BOX_TALL), the box alone is given a copy of each weapon picture taller or wider than 16 drawn 16 at
# most (BOX_SMALL on, in the Loader's copy of OBJEX.GFF: box_copies; DSCLOG2's BOX_PICS, site 255, has the
# box's two loads of the picture, 9A6A4h and 9A6E6h, load the copy); the inventory and the ground keep the
# picture as it is. BOX_TALL: the pictures of the item records (kind 1) whose type has dice (+9) in the
# Loader's copy of OBJEX.GFF of 2026-11-29 (the game's, the mod's own and those made from Shattered Lands'),
# any of them that came out 16 or less copied as it is; and since 2026-11-29 (Daaki: every item's picture small
# enough for the box's three rows) every other carried item's taller than 16 (an item of a type whose flags, +4,
# have no 20h: not scenery), the four quarterstaffs' 18 (2240, 2315, 2317, 2324) among them. DSCLOG2's
# rbox_tall has the same numbers.
BOX_DONE = "box_pictures"
BOX_SMALL = 4100  # (BOX_TALL[i]'s copy is BOX_SMALL + i: numbers no picture of the sequel's has, 3993-8432 free)
BOX_TALL = (1050, 2036, 2075, 2078, 2087, 2236, 2238, 2239, 2308, 2312, 2313, 2314, 2320, 2321, 2322, 2323,
            2325, 2326, 3531, 3734, 3898, 3899, 3900, 3901, 3923, 3931, 3992, 19903, 19904, 19906, 22496, 22498,
            22510, 22512, 22570, 22572, 22670, 22674, 22676,
            533, 703, 744, 809, 813, 817, 1047, 1049, 1480, 1483, 1744, 1746, 1749, 2211, 2240, 2315, 2317, 2324,
            2443, 3108, 3448, 3692, 3743, 3895,
            # the drawn icons (ravgear.ART's), and the magic weapons a party brings from Shattered Lands (icons.BOX_TALL's)
            19950, 19951, 19952, 19953, 19954, 19955,
            22446, 22492, 22508, 22534, 22558, 22574, 22576, 22672, 22678, 22680, 22682, 22684, 22686, 22688, 22690,
            22692, 22694, 22696, 22698, 22700, 22702, 22704, 22706, 22708, 22710, 22712, 22714, 22716, 22718, 22720,
            22722, 22724,
            22762)  # (Spellthorn's double spear)


def box_copies(chunks: gff.Chunks) -> gff.Chunks:
    """The item box's copies of CHUNKS' pictures among BOX_TALL (icons.fit_box: 16 at most), at BOX_SMALL on,
    from a picture in any of the sequel's forms (most of its own are PLNR: doccreatures.rav_frame); one missing
    or unreadable is left without one."""
    from . import doccreatures, icons
    out: gff.Chunks = {}
    for i, number in enumerate(BOX_TALL):
        picture = chunks.get(("BMP ", number))
        rows = doccreatures.rav_frame(picture, 0) if picture is not None else None
        if rows:
            out[("BMP ", BOX_SMALL + i)] = icons.encode(icons.fit_box(rows))
    return out


def objects_fixed(data: bytes, skip=frozenset(), added: Optional[gff.Chunks] = None,
                  gear: Optional[Callable[[gff.Chunks], gff.Chunks]] = None,
                  arrows: Optional[Callable[[gff.Chunks], gff.Chunks]] = None,
                  party: Optional[Callable[[gff.Chunks], Tuple[gff.Chunks, Dict[Tuple[str, int], int]]]] = None,
                  funnel: Optional[Callable[[gff.Chunks], gff.Chunks]] = None,
                  pictures: Optional[Callable[[gff.Chunks], gff.Chunks]] = None,
                  glows: Optional[Callable[[gff.Chunks], gff.Chunks]] = None,
                  beasts: Optional[Callable[[gff.Chunks], gff.Chunks]] = None,
                  given: Optional[Callable[[gff.Chunks], gff.Chunks]] = None) -> Tuple[bytes, List[str]]:
    """OBJEX.GFF's bytes with the sequel's item types weighed (RAV_WEIGHTS, unless "weights" is in SKIP), the
    double spear's range 1 (RAV_RANGES, unless "melee_range" is), the club's, bow's and sling's material
    SL's (RAV_MATERIALS, unless "materials" is), the darts' rate of fire SL's (RAV_RATES, unless "dart_rate" is),
    the lotulis's and double spear's dice the book's (RAV_DICE, unless "book_dice" is),
    Dragonsbane SL's metal (RAV_OBJECT_TYPES, unless
    "object_types" is), and the
    mod's item types after them (unless "mod_types" is),
    ADDED's objects (the party transfer's: ravitems; but its names chunk) unless "transfer_items" is, and
    the mod's new items (GEAR(the sequel's chunks): ravgear's, its people's and things' objects with
    them; without GEAR, GIVEN(those chunks): the few the Loader itself gives, ravgear.given_chunks, "given_items" in
    DONE) unless "new_items" is (or the mod's types are left out: they are its types), and the still magic
    items' icons shining (ravshine) unless "item_shine" is; and the Spellarcher's spell arrows' objects
    (ARROWS(the sequel's chunks): ravarrows', in a game with no party transferred too) unless
    ravarrows.SKIP is; and the party's pictures the Loader's own Shattered Lands ones with room for their class
    outfits (PARTY(the sequel's chunks): ravdress.copy_chunks) unless ravdress.SKIP is; and the item pictures
    made to match Shattered Lands' (PICTURES(the sequel's chunks): ravicons', its redraws alone without it)
    unless ravicons.SKIP is; and the magic items glowing as Shattered Lands' (GLOWS(the copy's chunks so far):
    ravglow's) unless ravglow.SKIP is; and the beasts a druid turns into (BEASTS(the copy's chunks so far):
    beastforms') unless beastforms.SKIP is; and always the item box's small copies of the tall weapon pictures
    (box_copies; BOX_DONE in DONE) and Wall of Ash (ashart), even without the new spells."""
    from . import ashart, beastforms, elvenevenings, housegazit, icons, itemart, npckits, priestart, ravitems, ravscripts, shapeanim, tyrfeyrs
    chunks = gff.read_gff(data)
    types = chunks.get(TYPES_CHUNK)
    if types is None or len(types) != GAME_TYPES * TYPE_SIZE:
        raise RavagerError(f"{OBJECTS_FILE}'s item types are not the GOG release's")
    new: gff.Chunks = {}
    done: List[str] = []
    weights = "weights" not in skip
    if weights:
        types = weighted_table(types)
    ranges = "melee_range" not in skip and ranged_table(types) != types
    if ranges:
        types = ranged_table(types)
    materials = "materials" not in skip and materialled_table(types) != types
    if materials:
        types = materialled_table(types)
    rates = RATES_SKIP not in skip and rated_table(types) != types
    if rates:
        types = rated_table(types)
    necks = NECKS_SKIP not in skip and single_table(types) != types
    if necks:
        types = single_table(types)
    dice = DICE_SKIP not in skip and diced_table(types) != types
    if dice:
        types = diced_table(types)
    if "mod_types" not in skip:
        new[TYPES_CHUNK] = mod_types_table(types)
        done.append("mod_types")
    elif weights or ranges or materials or rates or necks or dice:
        new[TYPES_CHUNK] = types
    retyped = {} if "object_types" in skip else retyped_objects({**chunks, TYPES_CHUNK: types})
    if retyped:  # (Dragonsbane of SL's metal: RAV_OBJECT_TYPES; its copy of the type weighed below)
        new.update(retyped)
        done.append("object_types")
    if "mod_types" not in skip and BRACERS_OBJECTS_SKIP not in skip:  # (the sequel's magic bracers the mod's)
        # (the two shops' plain pair left to ravgear's AC 8 only where the new items come; else AC 9, as the
        # pairs the sequel's people carry: no plain leather Bracer left in any copy)
        replaced = gear is not None and "new_items" not in skip
        made = bracers_objects(chunks, new[TYPES_CHUNK], None if replaced else ())
        if made:
            new.update(made)
            done.append(BRACERS_OBJECTS_SKIP)
    from .ravobjects import OBJECT_MENDS
    for name, mend in OBJECT_MENDS:  # (the objects' own fixes, each named in DONE where it changed something)
        # (from the objects as mended so far: one can need two, as 516, with misnamed coins and bone cahulaks)
        made = {} if name in skip else mend({**chunks, **{k: v for k, v in new.items() if k in chunks and (k[0] == "RDFF" or k == ("ALL ", 2))}})
        if made:
            new.update(made)
            done.append(name)
    mended = {k: v for k, v in new.items() if k[0] == "RDFF" and k in chunks}  # (the game's objects as mended so far)
    if added and "transfer_items" not in skip:
        new.update(ravitems.clear_of_figures({k: v for k, v in added.items() if k[0] in ravitems.OBJECT_KINDS}))
        done.append("transfer_items")
    if gear and "new_items" not in skip and "mod_types" not in skip:
        # (the gear goes into the mended objects: Raenika, Fermin and the Runner, whose bracers are the mod's by now,
        # lost all of theirs up to 2026-12-21; a transfer's picture object of the same number is the same picture: kept)
        made = gear({**chunks, **mended})
        new.update({k: v for k, v in made.items() if k not in new or (k in mended and new[k] == mended[k])})
        done.append("new_items")
    elif given and "new_items" not in skip and "mod_types" not in skip:
        new.update({k: v for k, v in given({**chunks, **mended}).items() if k not in new})
        done.append("given_items")
    if "light_slot" in skip and TYPES_CHUNK in new and "mod_types" not in skip:
        table = bytearray(new[TYPES_CHUNK])
        table[LANTERN_TYPE * TYPE_SIZE + 5] = 2  # stock waist class
        new[TYPES_CHUNK] = bytes(table)
        # The picture object's embedded type may have come from a transferred party.
        from . import dataitems, lightart
        waist = bytes(table[LANTERN_TYPE * TYPE_SIZE:(LANTERN_TYPE + 1) * TYPE_SIZE])
        for key in (("RDFF", ravitems.own_object(obj)) for obj in lightart.LANTERNS):
            if key not in new:
                continue
            records, end = dataitems.records(new[key])
            new[key] = dataitems.chunk([r._replace(data=waist) if r.kind == TYPE_KIND_RECORD
                                       and r.number == LANTERN_TYPE else r for r in records], end)
    if arrows and ravarrows.SKIP not in skip:  # (the spell arrows a Spellarcher makes: DSCLOG2's SPELL ARROWS)
        try:
            made = arrows(chunks)
        except (KeyError, ValueError, IndexError, StopIteration, struct.error, OSError, gff.GffError) as e:
            without(e)
            made = {}  # (Shattered Lands' pictures unreadable: none, the Loader makes no arrows)
        if made:
            new.update(made)
            done.append(ravarrows.SKIP)
    if weights or ranges or materials or rates or necks or dice:  # (the types' copies in the objects, the game's and those added above, in step with ALL 4)
        new.update(weighted_objects({**chunks, **new}, air="mod_types" not in skip, weights=weights, ranges=ranges,
                                    materials=materials, rates=rates, necks=necks, dice=dice))
        done += ["weights"] * weights + ["melee_range"] * ranges + ["materials"] * materials + [RATES_SKIP] * rates + [NECKS_SKIP] * necks + [DICE_SKIP] * dice
    if "item_shine" not in skip:  # (the sequel's still magic items' icons made to shine: ravshine)
        from . import ravshine
        shine = ravshine.chunks(chunks)
        if shine:
            new.update(shine)
            done.append("item_shine")
    if ravicons.SKIP not in skip:  # (after the shine: ravicons' magic items shine as it has them)
        seen = {**chunks, **{k: v for k, v in new.items() if k not in chunks}}  # (the pictures the mends added)
        made = pictures(seen) if pictures else ravicons.chunks(seen)
        if made:
            new.update(made)
            done.append(ravicons.SKIP)
    from . import ravglow
    if glows and ravglow.SKIP not in skip:  # (after both: the pictures as they now are)
        made = glows({**chunks, **new})
        if made:
            new.update(made)
            done.append(ravglow.SKIP)
    new.update(itemart.sequel_pictures(new))  # (a transferred party's items', drawn for the sequel: itemart)
    made = box_copies({**chunks, **new})  # (after the glows: the item box's copies of the pictures as they now are;
    if made:                               #   always, as DSCLOG2's BOX_PICS asks for them)
        new.update(made)
        done.append(BOX_DONE)
    if ravfigures.SKIP not in skip:  # (the figures redrawn in Shattered Lands' style: ravfigures, the catalogue's)
        try:
            made = ravfigures.object_chunks({**chunks, **new})
        except ravfigures.FigureError:
            made = {}  # (the Loader's figures file missing or unreadable: the game's own figures)
        clash = [k for k in made if k in new and k[0] != "OJFF"]
        if clash:
            raise RavagerError(f"the redrawn figures and the mod's own pictures both take {clash[:3]}")
        if made:
            new.update(made)
            done.append(ravfigures.SKIP)
            from . import npcgear
            new.update(npcgear.object_chunks({**chunks, **new}, wake=True))
    room: Dict[Tuple[str, int], int] = {}
    if party is not None and ravdress.SKIP not in skip:  # (after the figures: their moved pictures)
        made, room = party({**chunks, **new})
        if made:
            new.update(made)
            done.append(ravdress.SKIP)
    if ("OJFF", ashart.FIRE) in chunks:
        new.update(ashart.chunks(chunks))
        done.append("wall_of_ash_art")
    if funnel and ravspells.SKIP not in skip:
        new.update(funnel(chunks))
        done.append("whirlwind_art")
        new.update(priestart.chunks(chunks))
    sword = sword_fixed({**chunks, **new})
    fist = fist_chunks({**chunks, **new, **sword}) if sword else {}
    if sword and SWORD_SKIP not in skip:
        new.update(sword)
        done.append(SWORD_SKIP)
    if fist:
        new.update(fist)
        done.append("clenched_fist")
    new.update(ravscripts.scenery({**chunks, **new}))
    if housegazit.SKIP not in skip:  # (Garzak, the psurlon adept)
        made = housegazit.object_chunks({**chunks, **new})
        if made:
            new.update(made)
            done.append(housegazit.SKIP)
    if tyrfeyrs.SKIP not in skip:  # (the common feyr, from the Great one's figure as it is by now)
        made = tyrfeyrs.object_chunks({**chunks, **new})
        if made:
            new.update(made)
            done.append(tyrfeyrs.SKIP)
    if elvenevenings.SKIP not in skip:  # (Shadow Square's fire and elves by night)
        made = elvenevenings.object_chunks({**chunks, **new}, wake=True)
        if made:
            new.update(made)
            done.append(elvenevenings.SKIP)
    if beasts and beastforms.SKIP not in skip:
        made = beasts({**chunks, **new})
        if made:
            new.update(made)
            room = {**room, **shapeanim.room(made)}
            done.append(beastforms.SKIP)
    if idle.SKIP not in skip:  # (figures that move while they stand)
        new.update(idle.chunks({**chunks, **new}, True))
        new.update(shapeanim.onward({**chunks, **new}, True))
    new = picturelimit.within(chunks, new, True)  # (none too large to be drawn)
    wide = resized_chunks({**chunks, **new}, SHEET_SIZE)
    if wide:  # (the monsters' sheets 48h, as the copy of the game reads them: sheet_record_load)
        new.update(wide)
        done.append("wide_sheets")
    if npckits.SKIP not in skip:  # (people's classes, weapon specs and kits: the specs in the wide sheets' new bytes)
        made = npckits.object_chunks({**chunks, **new}, wake=True)
        if made:
            new.update(made)
            done.append(npckits.SKIP)
    return (icons.with_chunks(data, new, room) if new else data), done


# The game folder's files that hold sheets (the roster's CHAR records, a save's SAVE 6 table and any
# RDFF or CHAR records), made the Loader's 48h (widen_files, at each start of the sequel from the
# Loader) or the game's 42h again (python -m dsloader.ravager narrow FOLDER: the game started by
# itself reads them then, the weapon specs and the six bytes dropped). By length, so a file already so
# is left as it is, and a roster with both (the party transfer's 48h, CHARTRAN's 42h) is made one.
SHEET_RECORDS = ("CHAR", "RDFF")  # (record lists: a sheet is kind 3, SHEET_KIND)
SHEET_KIND = 3
SHEETS_CHUNK, SHEETS_COUNT = ("SAVE", 6), 17  # (a save game's sheet table, whole: sheet_save_size)
SHEET_FILES = ("CHARSAVE.GFF", "DARKRUN.GFF", "DARKSAVE.GFF")  # (and every SAVEnn.SAV)
SAVE_PREFIXES = ("SAVE", "SAVB", "SAVC", "SAVD", "SAVQ")  # (the saves: the window's pages, DSCLOG2's MORE SAVES,
#   and the quick saves' page: quicksave.py)
BACKUP = {SHEET_SIZE: ".42H", GAME_SHEET_SIZE: ".48H"}  # (the file before it was made that size)


def _other(size: int) -> int:
    return GAME_SHEET_SIZE if size == SHEET_SIZE else SHEET_SIZE


def _resized(sheet: bytes, size: int) -> bytes:
    return bytes(sheet[:size]).ljust(size, b"\0")


def resized_sheets(chunk: bytes, size: int) -> Optional[bytes]:
    """A record list CHUNK (dataitems) with every sheet record of the other size (42h or 48h) made
    SIZE (zeros added, or the bytes past 42h dropped); None if there was none to change."""
    from . import dataitems
    other = _other(size)
    try:
        recs, end = dataitems.records(chunk)
    except (ValueError, struct.error):
        return None
    if not any(r.kind == SHEET_KIND and len(r.data) == other for r in recs):
        return None
    return dataitems.chunk([r._replace(data=_resized(r.data, size)) if r.kind == SHEET_KIND and len(r.data) == other
                            else r for r in recs], end)


def resized_chunks(chunks: gff.Chunks, size: int) -> gff.Chunks:
    """The chunks of CHUNKS that hold sheets of the other size, made SIZE (resized_sheets; the save's
    table SHEETS_CHUNK, 17 sheets one after another)."""
    other = _other(size)
    out: gff.Chunks = {}
    for key, chunk in chunks.items():
        if key == SHEETS_CHUNK and len(chunk) == SHEETS_COUNT * other:
            out[key] = b"".join(_resized(chunk[i * other:(i + 1) * other], size) for i in range(SHEETS_COUNT))
        elif key[0] in SHEET_RECORDS:
            new = resized_sheets(chunk, size)
            if new is not None:
                out[key] = new
    return out


def sheet_files(game_dir: str) -> List[str]:
    """The files of GAME_DIR that may hold sheets (SHEET_FILES, the saves SAVEnn.SAV, SAVB, SAVC and SAVDnn.SAV,
    and the quick saves SAVQnn.SAV, nn 01 to 10, any case), only files: a copy the player named
    otherwise (SAVE01-backup.SAV) or a folder is left alone. OSError for a folder that is there and can't be listed, or
    a file there that can't be looked at."""
    names = sorted(look.names(game_dir) or ())
    wanted = {n.upper() for n in SHEET_FILES} | {f"{p}{i:02d}.SAV" for p in SAVE_PREFIXES for i in range(1, 11)}
    paths = [os.path.join(game_dir, n) for n in names if n.upper() in wanted]
    return [path for path in paths if (there := look.found(path)) is not None and stat.S_ISREG(there.st_mode)]


def widen_files(game_dir: str, size: int = SHEET_SIZE) -> List[str]:
    """GAME_DIR's files with sheets of the other size made SIZE (the Loader's 48h; GAME_SHEET_SIZE: the
    game's), each copied first as it was (its name + BACKUP's suffix, an older copy replaced). The
    copy is written whole or not at all (gff.write_atomic) before the file is touched: a full disk
    leaves both the file and an older copy as they were. A file changed keeps its date: the quick saves are
    loaded and written over by age. One that another program is still writing is an OSError, and none is changed (the
    Loader's copy of the game can't use it as it is). The names of the files changed."""
    from . import icons, ownsaves, quicksave

    def resized(data: bytes) -> gff.Chunks:
        try:
            return resized_chunks(gff.read_gff(data), size)
        except (gff.GffError, struct.error, ValueError):
            return {}  # (not a GFF file the game wrote: left alone)
    done, needed = [], []
    for path in sheet_files(game_dir):
        if resized(ownsaves.read(path)):
            needed.append(path)
    settled = ownsaves.settled(needed)
    for path in needed:
        if path not in settled:
            raise gff.Changed(f"{path} is being changed by another program. Close that program, and start again")
    for path in needed:  # (in the order of the names, whichever settled first)
        data, stamp = settled[path]
        new = resized(data)
        if not new:
            continue
        gff.write_atomic(path + BACKUP[size], data)
        wider = icons.with_chunks(data, new)
        quicksave.rewritten(os.path.dirname(path), os.path.basename(path), data, wider)
        ownsaves.rewritten(path, data, wider)
        gff.write_save(path, wider, data, when=stamp)
        done.append(os.path.basename(path))
    return done


DAMAGED = "damaged-"  # (RAVITEMS.GFF.damaged-1: one that couldn't be read, its other copy put in its place)


def read_added(dos_dir: str, strict: bool = False) -> gff.Chunks:
    """The party transfer's objects kept in DOS_DIR (ravitems.ADDED_FILE), {} if there is no such
    file. One that can't be read or isn't whole is {} too for a reader, but STRICT (a transfer, which writes the file
    again: what it holds from earlier transfers must not be lost; a start, whose copy of the game's objects would lack
    them, and be kept for the next starts) raises GffError, with the file's path."""
    from . import ravitems
    path = ravitems.file_in(dos_dir)
    try:
        data = added_bytes(path)
        return {} if data is None else ravitems.papers_moved(gff.read_gff(data))
    except (OSError, gff.GffError, struct.error) as e:
        if strict:
            raise _added_unread(path, e) from e
        return {}


def added_bytes(path: str) -> Optional[bytes]:
    """The file PATH, or None if it isn't there: by its folder's listing too."""
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        if find_file(os.path.dirname(path), os.path.basename(path), sure=True):
            raise
        return None


def _added_unread(path: str, e: Exception) -> gff.GffError:
    return gff.GffError(f"{path} holds the items of earlier party transfers and couldn't be read ({e}): "
                        "nothing was changed. Close anything that has it open, or put back a good copy "
                        "of it (from the old Loader folder after an update), and try again. If there is none, take the "
                        "file away: those items are money bags then")


def share_added(dos_dir: str, game_dir: str, must: bool = False, beside: bool = True) -> None:
    """The party transfer's objects (read_added's file) kept beside the sequel's saves too, whose items need them: a new
    version of the Loader is a new folder, and has none. Both places get all that either has (ravitems.joined): two mod
    folders on one game each take parties across, and either may be started next. Where one of the two is damaged the other
    takes its place, and the damaged one stays beside it (DAMAGED). With the saves' lock held. GffError where neither will
    do. Where the copy can't be written, no error unless MUST. Saves that have a folder of their own (ownsaves) are
    brought there from the game folder at any start: what is beside those is taken in too, and never written.
    Without BESIDE nothing is written there either: DOS_DIR's alone."""
    from . import ownsaves, ravitems, ravtransfer
    own = ownsaves.folder(game_dir, sure=True)
    places = [ravitems.file_in(folder) for folder in filter(None, (dos_dir, own, game_dir))]
    here, there = places[:2]

    def read(path):
        """(its bytes, its objects, what is wrong with it)"""
        data = None
        try:
            data = added_bytes(path)
            return data, {} if data is None else gff.read_gff(data), None
        except (OSError, gff.GffError, struct.error) as e:
            return data, None, e
    found = [read(path) for path in places]
    (mine, objects, wrong), (kept, kept_objects, kept_wrong) = found[:2]
    others = any(theirs for _, theirs, _ in found[1:])
    if wrong and (mine is None or not others):
        raise _added_unread(here, wrong) from wrong
    for path, (_, _, e) in zip(places[1:], found[1:]):
        if e and (mine is None and not others or must and path == there):
            raise _added_unread(path, e) from e
    if kept_objects:
        objects = ravitems.joined(kept_objects, objects or {})
    for _, theirs, _ in found[2:]:
        if theirs and not ravitems.covers(objects or {}, theirs):
            objects = ravitems.joined(objects or {}, theirs)
    if not objects:
        return
    data = next((data for data, theirs, _ in found if theirs is objects), None) or ravtransfer._gff_file(objects)
    if data != mine:
        if wrong:
            _set_damaged_aside(here, mine)
        gff.write_save(here, data, mine)
    if not beside or data == kept or kept_wrong and kept is None:
        return  # (... held open, perhaps: a later start's)
    try:
        os.makedirs(os.path.dirname(there), exist_ok=True)
        if kept_wrong:
            _set_damaged_aside(there, kept)
        gff.write_save(there, data, kept)
    except OSError:
        if must:
            raise


def _set_damaged_aside(path: str, data: bytes) -> None:
    """DATA, the damaged file PATH's, kept beside it under a name of its own."""
    for n in itertools.count(1):
        try:
            gff.write_new(f"{path}.{DAMAGED}{n}", data)
            return
        except FileExistsError:
            if added_bytes(f"{path}.{DAMAGED}{n}") == data:
                return


def write_objects(game_dir: str, dest: str, skip=frozenset(), sl_dir: Optional[str] = None) -> List[str]:
    """OBJEX.GFF's copy with the mod's item types, the party transfer's objects (beside DEST) and, with
    SL_DIR (Shattered Lands' folder: their pictures are its), the mod's new items (ravgear; the new spells'
    spellbooks unless ravspells.SKIP is in SKIP), or without it the few the Loader gives the party itself
    (ravgear.HANDED), written to DEST unless already so."""
    from . import beastforms, owncolors, ravgear, shapeanim, sprites
    added = read_added(os.path.dirname(dest), strict=True)
    books = ravspells.SKIP not in skip  # (the new spells' spellbooks with their switch: ravgear.BOOKS)
    gear = (lambda chunks: ravgear.from_files(chunks, sl_dir, game_dir, books)) if sl_dir else None
    given = None if sl_dir else (lambda chunks: ravgear.given_from_files(chunks, game_dir))
    arrows = (lambda chunks: ravarrows.from_files(chunks, sl_dir, game_dir)) if sl_dir else None
    resource_path = find_file(game_dir, RESOURCE_FILE)

    def funnel(objects):  # (Whirlwind's funnel in the colours every region keeps: whirlart)
        from . import ravitems, whirlart
        with opened(resource_path) as f:
            resources = gff.read_gff(f.read())
        stable = ravitems.stable_colours(resources, ravitems.region_palettes(game_dir))
        return whirlart.chunks(objects, stable, picture=whirlart.OBJECT)

    art = funnel if resource_path else None

    def party(chunks):
        sources = ravdress.Sources.from_files(sl_dir, game_dir)
        if sources is not None and idle.SKIP not in skip:  # (the party breathes too)
            sources.pics.breath = sprites.BREATH
        if sources is None:
            return {}, {}
        palettes[:] = sources.colours.sl, sources.colours.stable
        return ravdress.copy_chunks(chunks, sources)

    def pictures(chunks):
        try:
            return ravicons.from_files(chunks, sl_dir, game_dir, added)
        except (KeyError, ValueError, IndexError, StopIteration, struct.error, OSError, gff.GffError) as e:
            without(e)
            # (Shattered Lands' pictures unreadable: the redraws and the sequel's own, ravicons.OWN, alone)
            return ravicons.chunks(chunks, palette=ravicons.own_palette(game_dir))

    def glows(chunks):
        from . import ravglow
        try:
            return ravglow.from_files(chunks, sl_dir, game_dir)
        except (KeyError, ValueError, IndexError, StopIteration, struct.error, OSError, gff.GffError) as e:
            without(e)
            try:  # (Shattered Lands' files unreadable: the sequel's weak glints alone)
                return ravglow.from_files(chunks, None, game_dir)
            except (KeyError, ValueError, IndexError, struct.error, OSError, gff.GffError) as e:
                without(e)
                return {}

    def beasts(chunks):  # (and how a druid becomes each of them)
        made = beastforms.from_files(chunks, sl_dir)
        return {**made, **shapeanim.from_files({**chunks, **made}, sl_dir, game_dir)}
    palettes: list = []  # (party's: Shattered Lands' colors and the sequel's steady ones)
    with owncolors.kept():
        done = _write_copy(game_dir, OBJECTS_FILE, dest,
                           lambda d, s: objects_fixed(d, s, added, gear, arrows, party if sl_dir else None, art, pictures,
                                                      glows, beasts, given),
                           skip)
        owncolors.write(os.path.dirname(dest), *(palettes or ([(0, 0, 0)] * 256, ())))
    return done


def write_scripts(game_dir: str, dest: str, skip=frozenset(), sl_dir: Optional[str] = None) -> List[str]:
    """GPLDATA.GFF's copy with the script fixes and the smaller portraits (script_fixed, their colours from
    the game's RESOURCE.GFF) and the words of the letters a party brings from Shattered Lands in SL_DIR
    (carried.script_chunks), written to DEST unless already so; the fixes applied."""
    from . import camp, carried, gifts, gpl, icons, ravscripts, travel
    palette = None
    source = find_file(game_dir, RESOURCE_FILE)
    if source:
        from . import art
        try:
            with opened(source) as f:
                palette = art.palette_colours(gff.read_gff(f.read())[("PAL ", 1000)])
        except (OSError, KeyError, gff.GffError, struct.error, IndexError) as e:
            without(e)
            palette = None

    def fixed(data: bytes, skip) -> Tuple[bytes, List[str]]:
        data, done = ravscripts.script_fixed(data, skip, palette)
        path = find_file(sl_dir, SCRIPT_FILE) if sl_dir else None
        try:
            with opened(path or "") as f:
                letters = carried.script_chunks(gff.read_gff(data), gff.read_gff(f.read()))
        except (OSError, gff.GffError, struct.error) as e:
            without(e)
            letters = {}  # (Shattered Lands' scripts missing or unreadable: the letters stay shut)
        # (a fire ring's menu, which the program runs: camp.py, always)
        ours = {**letters, **camp.script_chunks("wotr")}
        ours.update(travel.script_chunks(gff.read_gff(data), ours, True))
        ours.update(gifts.script_chunks(gff.read_gff(data), ours, gpl.load_scripts(data)[1], True))  # (always)
        return icons.with_chunks(data, ours), done + ["letters"] * bool(letters)
    return _write_copy(game_dir, SCRIPT_FILE, dest, fixed, skip)


def region_copies() -> Dict[str, str]:
    """The region files the Loader copies, each with its copy's name (DSCLOG2's copies table): the redrawn
    figures' (ravfigures.REGIONS) and the mends' (ravobjects.REGION_COPIES)."""
    from . import ravobjects
    return {**ravfigures.REGIONS, **ravobjects.REGION_COPIES}


def regions_fixed(name: str):
    """The region file NAME's fixer for _write_copy: its chunks with the redrawn figures' (ravfigures) unless
    ravfigures.SKIP is in its SKIP, and the region's mends (ravobjects.REGION_MENDS) but those in it."""
    def fixed(data: bytes, skip) -> Tuple[bytes, List[str]]:
        from . import icons, ravobjects
        added: gff.Chunks = {}
        done: List[str] = []
        try:
            chunks = gff.read_gff(data)
        except gff.GffError:
            return data, []
        if ravfigures.SKIP not in skip:
            try:
                added = ravfigures.region_chunks(name, chunks)
            except (ravfigures.FigureError, struct.error):
                added = {}
            if added:
                done.append(ravfigures.SKIP)
        for mend, make in ravobjects.REGION_MENDS.get(name.upper(), ()):
            if mend not in skip:
                made = make({**chunks, **added})
                if made:
                    added.update(made)
                    done.append(mend)
        return (icons.with_chunks(data, added), done) if added else (data, [])
    return fixed


def write_regions(game_dir: str, dos_dir: str, skip=frozenset()) -> List[str]:
    """The region copies (region_copies: revised furniture placements, ravfigures.REGIONS, and the regions'
    mends, ravobjects.REGION_MENDS) in DOS_DIR, which DSCLOG2 opens in their place; a region left as it is (its
    figures and mends skipped, or none for it), no copy (an older one taken away), the game's own file read."""
    done: List[str] = []
    for name, copy in region_copies().items():
        dest = os.path.join(dos_dir, copy)
        made = _write_copy(game_dir, name, dest, regions_fixed(name), skip) if find_file(game_dir, name) else []
        if not made:
            try:
                os.remove(dest)
            except OSError:
                pass
        done += made
    return done


# The sequel's own spells made as the manual has them, beside Shattered Lands' gamepatch.SPELLS_MANUAL that it
# has by name: PATCHES' names. Always in, as Shattered Lands' are (their switch is gone: game.ALWAYS_ON).
RAV_SPELLS_MANUAL = ("water_of_life_lends", "remove_curse_ends_curse_rav", "dispel_skips_curse_count_rav",
                     "dispel_skips_curse_jump_rav", "dispel_skips_curse_key_rav",
                     "bless_keeps_curse_rav")


def skipped(settings: dict) -> frozenset:
    """The patches and spell fixes the switches leave out: the new items (Shattered Lands' switch,
    "new_items": ravgear's), the new spells ("new_spells": ravspells'), Shattered Lands' screens and icons
    (the Options tab's box, ravui.SETTING) and steady pace (gamepatch.STEADY_PACE, "steady_pace"), and the
    feyrs in Tyr's streets and the elves of Shadow Square ("night_tint": tyrfeyrs', elvenevenings'). The
    switches gone from the tab leave nothing out, as in Shattered Lands (game.ALWAYS_ON: the spells as the
    manual describes them, gamepatch.SPELLS_MANUAL and RAV_SPELLS_MANUAL, and spells kept on the Effects
    screen, gamepatch.EFFECTS_KEPT, among them). And the figures that move while they stand, but for a start
    of Dark Sun Recompiled (idle.held)."""
    items = settings.get("new_items", True) is not False
    spells = game.setting_on(settings, "new_spells")  # (the new spells' switch: ravspells)
    screens = settings.get(ravui.SETTING, True) is not False  # (Shattered Lands' screens and icons: ravui)
    pace = settings.get("steady_pace", True) is not False  # (steady pace, Shattered Lands' switch)
    from . import elvenevenings, tyrfeyrs
    night = settings.get("night_tint", True) is not False  # (Day and night, Shattered Lands' switch)
    return (frozenset() if night else {tyrfeyrs.STILL, elvenevenings.STILL}) \
        | (frozenset() if pace else frozenset(gamepatch.STEADY_PACE)) \
        | ({idle.SKIP, *idle.PATCH_NAMES} if idle.held(settings) else frozenset()) \
        | (frozenset() if screens else {ravui.SKIP}) | (frozenset() if items else {"new_items"}) \
        | (frozenset() if spells else {ravspells.SKIP, *ravspells.SWITCHED_PATCHES})


def prepare(game_dir: str, dos_dir: str, settings: dict, sl_dir: Optional[str] = None,
            begin: Callable[[], None] = lambda: None) -> Optional[str]:
    """Write DSUNLOG2.EXE and the RESOURCE.GFF, GPLDATA.GFF and OBJEX.GFF copies into DOS_DIR (the mod's new
    items in OBJEX.GFF's with Shattered Lands' folder SL_DIR, their pictures'). The three GFF copies, the slow
    ones, are kept from the last start when nothing they are made from has changed (prepcache). BEGIN is
    called once DSUNLOG2.EXE is as it stays and one of the other two is next to be made (earlystart.py). Returns why
    the game can't be patched, or None."""
    from . import colors, combatlog, elvenevenings, housegazit, menuwindow, owncolors, paints, prepcache, ravitems, ravlog, shines, tyrfeyrs
    # (Shattered Lands' layout back first, as launch.prepare_patched_game does: the writers work out the sequel's
    # offsets from Shattered Lands', and a game of the sequel played from this Loader leaves game.py's names the
    # sequel's own. Its next start then stopped at the objects' copy, and the Play button did nothing, 2026-12-22)
    ravlog.restore_layout()
    skip = skipped(settings)

    def cached(copy: str, write, *extra):  # (built again only when what it is made from changed)
        dest = os.path.join(dos_dir, copy)
        return prepcache.built(dest, prepcache.key((game_dir, sl_dir), copy, skip, *extra), lambda: write(dest))
    try:
        if not owncolors.there(dos_dir, owncolors.SCREENS):  # (made with the copy)
            prepcache.forget(os.path.join(dos_dir, RESOURCE_COPY))
        resources = cached(RESOURCE_COPY, lambda dest: write_resources(game_dir, dest, skip, sl_dir))
        if "light_slot" not in resources:
            skip |= gamepatch.LANTERN_PATCHES | {"light_slot"}
        if menuwindow.SKIP not in resources:  # (no bigger menu in the copy: the game's own)
            skip |= gamepatch.MENU_PATCHES
        if ravportraits.SKIP not in resources:  # (no small talk window: the program's and the scripts' faces the game's too)
            skip |= {ravportraits.SKIP}
        if PICK_POINTER not in resources:  # (no pick pointer in the copy: the program's pointer over someone the game's face)
            skip |= {"pp_pointer"}
        if KEYS_SKIP not in resources:  # (a list with other names: every key stays "Key")
            skip |= {KEYS_SKIP}
        if ravarrows.SKIP not in resources:  # (no icons for the arrows' buttons: no arrows' objects, so no buttons shown)
            skip |= {ravarrows.SKIP}
        if ravspells.SUNSTROKE_SKIP not in resources:  # (no Sunstroke record of 2 rounds a level: the game's own spell)
            skip |= set(ravspells.SUNSTROKE_PATCHES)
        write_patched(game_dir, os.path.join(dos_dir, PATCHED_EXE), skip)
        # (the party transfer's objects, beside the copy, are in it too: ravitems.ADDED_FILE)
        share_added(dos_dir, game_dir, beside=False)  # (those with the saves: launch._prepare_wotr)
        if not owncolors.there(dos_dir):  # (made with the objects' copy)
            prepcache.forget(os.path.join(dos_dir, OBJECTS_COPY))
        objects = cached(OBJECTS_COPY, lambda dest: (begin(), write_objects(game_dir, dest, skip, sl_dir))[1],
                         prepcache.file_stamp(ravitems.file_in(dos_dir)))
        # (no scripts for the people the objects' copy has no room for: a number taken, a source missing)
        skip |= {tyrfeyrs.SKIP, elvenevenings.SKIP, housegazit.SKIP} - set(objects)
        cached(SCRIPT_COPY, lambda dest: (begin(), write_scripts(game_dir, dest, skip, sl_dir))[1])
        write_regions(game_dir, dos_dir, skip)
    except (RavagerError, gamepatch.PatchError, gff.GffError, OSError, struct.error) as e:
        return str(e)
    from . import areas
    areas.install(game_dir, dos_dir, "wotr", sl_dir)  # (what can't be built goes in areas.LEFT_OUT: the start goes on)
    shines.write(dos_dir, os.path.join(dos_dir, OBJECTS_COPY), game_dir, True)  # (with the areas' items)
    paints.write(dos_dir, sl_dir, game_dir)
    combatlog.write_colors(dos_dir)
    colors.write(dos_dir, game_dir, True)
    write_pointer(dos_dir, sl_dir)
    from . import sunshade
    sunshade.write("wotr", game_dir, dos_dir)
    return None


def write_pointer(dos_dir: str, sl_dir: Optional[str]) -> bool:
    """POINTER.BIN, the arrow DSCLOG2 draws in the sequel's scenes (scenepointer.py, as for Shattered
    Lands): the sequel's files have no ICON 6001 nor PAL 1, and its pointer is Shattered Lands' arrow, so
    it is read from SL_DIR's; without them the file is taken away (an earlier start's) and DSCLOG2 draws
    its plain arrow."""
    from . import scenepointer
    dest = os.path.join(dos_dir, scenepointer.POINTER_FILE)
    if sl_dir and scenepointer.write_pointer(find_file(sl_dir, "RESOURCE.GFF"), find_file(sl_dir, "GPLDATA.GFF"), dest):
        return True
    try:
        os.remove(dest)
    except OSError:
        pass
    return False


def cd_image(game_dir: str) -> Optional[str]:
    """The CD's sheet GOG's config mounts (game.ins, beside game.gog: mounted as F: here)."""
    return find_file(game_dir, "game.ins")


def _host_path(path: str) -> bytes:
    """PATH's bytes as the system names the file, for DOSBox-X to open: Linux's and macOS's own bytes
    (os.fsencode: UTF-8 there, so a folder named José or 東京 is found, Codex's #881); Windows' as before
    (Latin-1, an error for a name it can't hold, so the sheet is left out and game.ins used as it is)."""
    if os.name == "nt":
        return path.encode("latin-1")
    return os.fsencode(path)


def cd_sheet(game_dir: str, path: str) -> Optional[str]:
    """The CD's sheet (game.ins) written again at PATH with each FILE's full path as the folder has
    it, or None if game.ins or a file it names isn't there. GOG's sheet names its tracks as Windows
    reads them, "music\\Track02.ogg", where the folder is MUSIC: DOSBox-X reads the sheet itself
    and on Linux and macOS found no such file, so the CD wasn't mounted and the game quit."""
    sheet = cd_image(game_dir)
    if sheet is None:
        return None
    out: List[bytes] = []
    try:
        with open(sheet, "rb") as f:
            for raw in f.read().splitlines():
                line = raw.decode("latin-1")  # (the sheet's own bytes: any byte reads, and is written back as it was)
                head, _, rest = line.strip().partition(" ")
                if head.upper() == "FILE" and rest.startswith('"') and rest.count('"') >= 2:
                    name, after = rest[1:].split('"', 1)
                    found = game_dir
                    for part in name.replace("\\", "/").split("/"):
                        found = found and find_file(found, part)
                    if not found:
                        return None
                    raw = b'FILE "' + _host_path(os.path.abspath(found)) + b'"' + after.encode("latin-1")
                out.append(raw)
        data = b"\r\n".join(out) + b"\r\n"  # (all made before the file is opened: a failure leaves no half sheet)
        with open(path, "wb") as f:
            f.write(data)
    except (OSError, UnicodeEncodeError):
        return None
    return path


def conf_lines(game_dir: str, dos_dir: str, cd: Optional[str] = None, umb_plus: str = "UMBPLUS.COM",
               game_end: Optional[str] = None) -> List[str]:
    """The [dos] section and the autoexec that start the patched sequel: EMS off (its memory layer
    takes XMS), the game folder as C: (its saves and data, the copy reading them from there), its CD
    as F: (CD, default its game.ins), the mod's dos folder as D:, UMBPLUS.COM, the helper (DSCLOG2.EXE)
    loaded high, then the copy."""
    cd = cd or cd_image(game_dir)
    lines = ["[dos]", "ems=false", "", "[autoexec]", "@echo off", "cls", f'mount c "{game_dir}"']
    if cd:
        lines.append(f'imgmount {CD_DRIVE} "{cd}" -t iso')
    lines += [f'mount d "{dos_dir}"', "d:\\" + umb_plus.lower(), f"lh d:\\{HELPER_EXE.lower()}", "cls", "c:",
              f"d:\\{PATCHED_EXE.lower()} {ARGS}"]
    if game_end:
        lines.append("d:\\" + game_end.lower())
    lines += ["exit", ""]
    return lines


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3 or sys.argv[1] not in ("widen", "narrow"):
        sys.exit("usage: python -m dsloader.ravager widen|narrow RAVAGER_FOLDER\n  narrow: gives the roster and the "
                 "saves the game's 42-byte sheets again, so that the game runs without\n  the Loader. The "
                 "characters lose their weapon specs and weapon expertise.\n  widen: gives them the Loader's 48-byte sheets. The Loader does "
                 "this at each start.")
    from . import folderlock
    with folderlock.asked(sys.argv[2], "a command changing the sheets"):
        changed = widen_files(sys.argv[2], SHEET_SIZE if sys.argv[1] == "widen" else GAME_SHEET_SIZE)
    print("\n".join(changed) if changed else "nothing to change")
