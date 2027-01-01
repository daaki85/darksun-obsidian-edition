"""The party's way from Shattered Lands into Wake of the Ravager: the sequel's roster records made
from a Shattered Lands save, as SSI's own transfer program (the sequel's CHARTRAN.EXE) makes them.

This first part is CHARTRAN's work, in Python: on every save tried it gives the very bytes CHARTRAN
writes (playtest/logs/2026-11-22-ravager-transfer-format.md), but for one stray spell bit CHARTRAN
sets now and then (its 72nd, set for no spell the member knows). What the mod adds to it (the items
the sequel lacks, the months between the games, the starting age's roll) builds on this. Kits, the
second sphere and the new spells known come across in the sheet's +3Dh and +3Fh as CHARTRAN copies
them (the Loader's DSUNLOG2 reads the sound words below them as bytes: ravager's sound_3c, sound_3e);
the Loader's way, the weapon specs and the starting age's roll (SL's +14h..+16h) in the three bytes
its copy of the game adds to the sheet (48h bytes, ravager.SHEET_SIZE: +42h..+44h).

What it reads from the save (SAVEnn.SAV, its SAVE chunks):
- 5: the creatures (3Ah bytes; the party first), 6: their sheets (47h), 7: the items (15h), 3: the
  item lists (3 bytes: a kind, the list's first item; 9999 none);
- 19: the spells each member knows (138 bytes a member, one a spell: the wizard's 0-68 go across),
  20: the psionic powers (34 bytes a member; 8 known, in the bits CHARTRAN keeps, F8h);
- 38: the party's ceramic pieces (a dword; the sequel's save keeps its own in SAVE 39), the Loader's way.

What it writes, for party member M, in the sequel's CHARSAVE.GFF under number 35 - M:
- CHAR: the character, as a list of records each with a 10-byte header (dataitems.HEADER: level,
  of, kind, number, flags, length) and its data, an end record after them: the creature (level 1,
  kind 2, 31h bytes), its sheet (level 3, kind 3, 42h bytes; the Loader's way 48h, LOADER_SHEET),
  then its three item lists in turn (the creature's +8, +0Ah and +0Ch, flags 16, 17 and 4), each a first item (level 2, "of" 0) and the
  next ones (level 4, "of" the record before), each list followed by the contents of its bags,
  the last bag first and a bag in a bag next (its first "of" the bag's record, flags 4). The items keep their numbers, the lists theirs.
- CACT: the creature's +6 (its word of actions); SPST: the wizard's spells known, a bit each (72);
  PSST: the powers known (their byte >> 2); PSIN: the disciplines with a power known (1, 2, 4).
- CERA (the Loader's way, Daaki's ask 2026-12-12: the party's ceramic pieces come across too): the
  member's share of the party's money (ceramic_shares: the same for each, the rest to the first), its
  name and its number (CERAMICS: a dword, 16 bytes, a word); the dice log adds it to the party's money in the sequel once
  the member is in a new game's party, the new game's own 5,000 left out (ravlog's _ceramics_pass). CHARTRAN carries no money.
- Each item becomes the sequel's object that ITEMS.BIN (in the sequel's folder: an SL object and the
  object to give, a pair of words each) names for it, else 900, a money bag: its record is that
  object's own (the sequel's OBJEX.GFF), with the save's item's links, flags, slot and plus.
"""

import contextlib
import itertools
import os
import struct
import tempfile
from typing import Callable, Dict, FrozenSet, Iterable, List, Mapping, NamedTuple, Optional, Set, Tuple

from . import dataitems, game, icons, look, ownsaves, ravager
from .gff import Chunks, GffError
from .files import find_file
from .savefile import in_party

SL_SHEET_AGE = game.SHEET_AGE

NONE = 9999
MONEY_BAG = 900
FIRST_CHAR = 32  # (CHARTRAN's: member M goes to 35 - M)
# The sequel's roster, the characters its ADD list offers: CHAR 1-39 (58475h; "full" at 39, 6FB12h), a place taken
# while its CACT word isn't 0 (the install's 32-35 are 0, and their characters unlisted; 36-39 its four to pick).
# CHARTRAN takes free places from 35 down; the Loader takes the places of the party's own earlier
# copies (by name), then free ones of the last sixteen, 32-39 first (places): a paid share's bit each (place_bit)
ROSTER_PLACES = range(24, 40)
PARTY = 4
# The four characters to pick that come with the sequel: place, name and number
READY_MADE = {(36, b"Clk'whrr", 0x8018), (37, b"Meggyn", 0x8017), (38, b"Zontorra", 0x8016), (39, b"Borzak", 0x8015)}
# A character's number (its creature's +6, its CACT, its sheet's +0Eh) is how the sequel knows it again in the roster
# (6E4D6h: EDIT NAME writes it back into the place with its number). Shattered Lands numbers every party the same, so
# two parties taken across had one number twice, and one's member was written over the other's. The Loader gives each
# member a free one, from the top: the sequel's NEW takes the lowest free from 8015h (6ED7Dh), so no character made
# later gets the number of one deleted
NUMBERS = range(0x82FC, 0x8014, -1)
CREATURE_NUMBER, SHEET_NUMBER = 0x06, 0x0E

SL_CREATURE, SL_SHEET, SL_ITEM = 0x3A, 0x47, 0x15
CREATURE, SHEET, ITEM = 0x31, 0x42, 0x17
WOTR_ITEMS = 7  # (the SAVE chunk of a save of the sequel with its items, 400 of ITEM bytes)
# The Loader's way the sheet is its copy's 48h (ravager.SHEET_SIZE; the game started by itself can't
# read it), SL's packed +14h..+16h at +42h (LOADER_SPECS)
LOADER_SHEET, LOADER_SPECS = ravager.SHEET_SIZE, 0x42
SL_SPECS = 0x14  # (game.SPEC_SLOTS in SL's layout: read by its own name, which no layout rebinds)
CREATURES, SHEETS, ITEMS, LISTS, SPELLS, POWERS, MONEY = 5, 6, 7, 3, 19, 20, 38
SL_SPELLS, SL_POWERS = 138, 34
SL_NAME, SL_SHEET_INDEX, SL_STATUS, SL_LISTS = 0x28, 0x04, 0x1C, ((0x08, 16), (0x0A, 17), (0x0C, 4))
ITEM_NEXT, ITEM_CONTENTS, SL_ITEM_NAME = 0x04, 0x08, 0x12
BAG_FLAGS, NEXT_FLAGS = 4, 2
CREATURE_KIND, SHEET_KIND, SHEET_FLAGS = 2, 3, 15

# The creature: the sequel's byte from the save's (as CHARTRAN copies them), the name after them
CREATURE_BYTES = [(w, w) for w in range(0x0E)] + [(0x10, 0x18), (0x12, 0x1A), (0x13, 0x1B), (0x14, 0x1C),
                                                  (0x16, 0x1F), (0x1F, 0x38)]
CREATURE_SCORES, SHEET_SCORES = 0x19, 0x1B  # the six scores: the sheet's (its base ones, not the creature's +22h)
CREATURE_FIXED = {0x17: 7}
# The status, the Loader's way: Shattered Lands' 5 Dead, 6 Animated and 7 Petrified are the sequel's 7, 5 and 6
# (game.STATUS_NAMES, ravlog's). CHARTRAN copies the number: a dead member came across Animated
CREATURE_STATUS, SL_DEAD, STATUS = 0x14, 5, {5: 7, 6: 5, 7: 6}
ANIMATED, DEAD = STATUS[6], STATUS[SL_DEAD]
CREATURE_NAME, NAME_LENGTH = 0x21, 15
# The sheet: SL's less seven bytes (+0Eh, +0Fh, the weapon specs +14h-+17h, +3Ch)
SHEET_RUNS = ((0x00, 0x00, 0x0E), (0x0E, 0x10, 4), (0x12, 0x18, 0x24), (0x37, 0x3D, 0x0A))
# The mod's kit byte (SL +43h) and its new-spells/second-sphere byte (+45h) land, as CHARTRAN copies
# the sheet, at +3Dh and +3Fh (ravlog's layout reads them there): the high bytes of two words the
# sequel reads whole, +3Ch and +3Eh, sound numbers it plays at a member's turn in a fight (0 its
# default). The unpatched game took a kit for a sound 100h or 8100h and stopped with "Mel Fatal Error"
# (playtest/RESEARCH-RAVAGER-RECORDS.md); the Loader's copy reads the low bytes alone (ravager's sound_3c, sound_3e).
MOD_SHEET_BYTES = (0x3D, 0x3F)
# An item: the save's links, flags, slot and plus over the new object's record
ITEM_NAME_AT = 0x14  # (the sequel's item's name: ravager.item_field(SL_ITEM_NAME))
ITEM_RUNS = ((0x02, 0x02, 8), (0x0E, 0x0E, 1), (0x12, 0x10, 1), (0x13, 0x11, 1), (0x16, 0x14, 1))

WIZARD_SPELLS = 69  # (SL's 0-68; its priests' after them aren't kept: a priest knows its spheres')
DROPPED_SPELLS = (35, 42, 49, 65)  # (Monster Summoning I-III and Black Tentacles: none in the sequel)
POWER_KEPT = 0xF8
DISCIPLINES = ((0, 6, 1), (6, 20, 2), (20, 34, 4))  # (the powers' places of each, its PSIN bit)

# Scrolls, the mod's way (Sequel.scrolls; CHARTRAN gives each SL scroll object one sequel object,
# whatever spell the item names, and Kalzith's a money bag). SL's wizard scrolls (type 60h) and
# priest scrolls (63h) name their spell at +2, one past SL's number for it; the sequel's (types 4Dh
# and 4Eh) at +2 and at +10h, by its own numbers: a wizard spell's place in SPST plus one
# (spell_place), a priest spell SL's word plus 97 (so all ten of ITEMS.BIN's priest pairs).
SL_TYPE, SCROLL_SPELL, SCROLL_POWER, SCROLL_USES = 0x0A, 0x02, 0x10, 0x0E  # (uses: the object's own,
# 1 on a One-use Scroll, where CHARTRAN copies SL's 0)
SL_WIZARD_SCROLL, SL_PRIEST_SCROLL = 0x60, 0x63
WIZARD_SCROLL, PRIEST_SCROLL = 0x4D, 0x4E
PRIEST_SCROLL_SHIFT = 97
SPELL_MADE = (28, 29, 30)  # (SL's Shillelagh, Flame Blade, Spiritual Hammer: left behind the Loader's way,
# their spell over; itemwatch.SPELL_MADE)
LEFT = 0  # (what a left item became, in Moved.items)
NO_NUMBER = "the Loader has no room for more changed items"  # (carried.changed: why it crossed as the plain one)

# Ages (the mod's age rule, aging.py), the Loader's way: SL keeps an age at the sheet's +17h when the
# sheet is packed (game.SHEET_AGE, game.spec_packed), the sequel at +41h (ravlog's SHEET_AGE), which
# CHARTRAN leaves 0. Between the games a gap of MONTHS (rolled once a transfer): each member a year
# older with a chance of months in 12, its scores changed at the age categories reached (aging.changes)
WOTR_SHEET_AGE, WOTR_SHEET_RACE, WOTR_SHEET_ABILITIES = 0x41, 0x12, 0x15
MONTHS = (3, 12)
SCROLL_NAMES = (3, 4, 73)  # (One-use Scroll, Spellbook, the priests' Bracelet: the sequel's other
# objects of the two types are a rod, a deck of illusions, a powerstone)


def spell_place(spell: int) -> Optional[int]:
    """The sequel's place in SPST of SL's wizard spell SPELL, or None (not carried)."""
    if spell >= WIZARD_SPELLS or spell in DROPPED_SPELLS:
        return None
    if spell < 35 or 52 <= spell < 65:  # (Minor Malison and Lower Resistance are 34 and 64 in both games, #1472)
        return spell
    if spell < 42 or 50 <= spell < 52 or spell > 65:
        return spell - 1
    return spell - 2


def is_scroll(rec: bytes) -> bool:
    return struct.unpack_from("<H", rec, SL_TYPE)[0] in (SL_WIZARD_SCROLL, SL_PRIEST_SCROLL)


def scroll_spell(rec: bytes) -> Optional[Tuple[int, int]]:
    """For SL's scroll item REC, the sequel's scroll type and its number for the spell; None for a
    spell the sequel lacks (or an item that isn't a scroll)."""
    kind, = struct.unpack_from("<H", rec, SL_TYPE)
    word, = struct.unpack_from("<H", rec, SCROLL_SPELL)
    if kind == SL_PRIEST_SCROLL and word:
        return PRIEST_SCROLL, word + PRIEST_SCROLL_SHIFT
    place = spell_place(word - 1) if kind == SL_WIZARD_SCROLL and word else None
    return None if place is None else (WIZARD_SCROLL, place + 1)


# An item's spell (a weapon's on a hit, a worn item's on its wearer), the Loader's way. Shattered
# Lands keeps it at the item's +0Fh, one past its number (worldgear.ITEM_SPELL; its box's icon the
# word at +2); the sequel at +10h, a word, one past its own number, the icon's at +2 too (its weapons'
# hit casts it: DSUN 5D20Dh, SL's 58B63h). The two games number their spells apart (Focus Heat SL's
# 116, the sequel's 174), so spell_map matches them by name: SL's RESOURCE.GFF's SPIN n (spell n - 1,
# "NAME: what it does") with the sequel's spell records' names (ravlog.spell_table). CHARTRAN's
# objects keep the sequel's own spell; the Loader's own objects (ravitems: the mod's items) take
# their SL item's. The Spellarcher's arrows have their spell by their name (spellarrows.ARROWS).
SL_ITEM_SPELL, ITEM_POWER, ITEM_SPELL_SHOWN = 0x0F, 0x10, 0x02
# The sequel's necklaces, which its game takes for a stack: the Loader's copy of its item types doesn't
# (ravager.single), and their word at +2 is their own power, as the game writes it when one is put on, never the
# word Shattered Lands' item had there.
NECKLACE = 70
SPELL_ALIASES = {  # (SL's name: the sequel's, where the two spell one spell apart)
    "DETECT INVISIBILITY": "DETECT INVISIBLE", "MELF'S ACID ARROW": "ACID ARROW",
    "MELF'S MINUTE METEORS": "MINUTE METEORS", "PROTECTION FROM NORMAL MISSILES": "PROTECTION FROM MISSILES",
    "STONESKIN": "STONE SKIN", "TURN PEBBLE TO BOULDER": "PEBBLE TO BOULDER", "CLOUDKILL": "CLOUD KILL",
    "FEEBLEMIND": "FEEBLE MIND", "INVISIBILITY TO UNDEAD": "INVISIBLE TO UNDEAD", "MAGICAL STONE": "MAGIC STONE",
    "MAGICAL VESTMENT": "MAGIC VESTMENT", "GLITTERDUST": "GLITTER DUST", "FLAME ARROW": "FLAMING ARROW",
    "PROTECTION FROM EVIL, 10' RADIUS": "PROTECTION FROM EVIL 10", "IRONSKIN": "IRON SKIN",
    "CURE BLINDNESS OR DEAFNESS": "CURE BLINDNESS", "CAUSE BLINDNESS OR DEAFNESS": "CAUSE BLINDNESS",
    "LIFE DRAINING": "LIFE DRAIN", "MINOR GLOBE OF INVULNERABILITY": "M GLOBE OF INVULNERABILITY",
    "MIND BAR": "PSIONIC MIND BAR", "CELL ADJUSTMENT": "CELLULAR ADJUSTMENT", "ENERGY CONTAINMENT": "ENERGY CONTROL",
}


def spell_map(sl_resources: Chunks, sequel_names: List[str]) -> Dict[int, int]:
    """Each SL spell (its number) the sequel has, and the sequel's number for it, by their names."""
    ours = {n.upper(): i for i, n in enumerate(sequel_names) if n}
    out: Dict[int, int] = {}
    for (kind, number), text in sl_resources.items():
        if kind != "SPIN" or number < 1:
            continue
        name = text.split(b":", 1)[0].decode("latin1").strip().upper()
        # (a wizard spell by its place: some names, as Dispel Magic, are a priest's or a psionicist's too)
        spell = ours.get(SPELL_ALIASES.get(name, name)) if number > WIZARD_SPELLS else spell_place(number - 1)
        if spell is not None:
            out[number - 1] = spell
    return out


def is_own(obj: int) -> bool:
    """One of the Loader's own objects (ravitems: OWN_HIGH on, below SL_HIGH, the letters', the fruit's and KNOWN's)."""
    from .ravitems import FRUIT, KNOWN, OWN_HIGH, PAPERS, SL_HIGH
    return OWN_HIGH <= obj < SL_HIGH or obj in PAPERS.values() or obj in FRUIT.values() or obj in KNOWN.values()


# Shattered Lands' item powers that raise an ability score (STR, DEX, CON, INT, WIS, CHA by the item's +0Eh:
# Draketooth's STR +3, Dag's Dagger's CHA +1, the Belt of Might's 24) and the sequel's own powers that do the
# same by the same +0Eh, read by its ability routine (628h:39h; ravager's held_scores): SL's 250-255, the
# sequel's 140h-145h.
SL_SCORE_POWERS, WOTR_SCORE_POWER = range(250, 256), 0x140
SL_PSIONIC_RESTORE, WOTR_PSIONIC_RESTORE = 249, 0x146  # (the Lemon's, a power that is no spell in either game)
# SSI's pairs (ITEMS.BIN) that lose an item's power: the Helm of Might (STR +1) given the sequel's plain Helm +1
# (831) and the Belt of Might (STR at least 24) a leather chest piece (810). The Loader's transfer gives them
# the sequel's Helm +1 of STR +1 (844, its plus the save's: none) and its Belt of STR 24 (836), the save's +0Eh
# kept (ITEM_RUNS), as Shattered Lands has them (the user's, 2026-11-28: both games alike).
# ITEMS.BIN gives the Helm of Contemplation (its power 7, its type a helm) a Brigandine Armor chest piece (811): the
# sequel's Helm of the same power is 837. And the pairs that aren't the item (2026-12-24): the plain Shield an Armor of
# Resist Cold (833: the sequel's Shield is 840), the brigandine leg piece a Chest (2210: 821), Tanelyv's arm piece
# leg armour and the leg piece arm armour (824 and 819, here the other way round), Koeatl's Cloak a Robe (1612: the
# Cloak 1615, see PAIR_DROPS), the Silk Armor bone brigandine, which fewer classes wear (811: 810, of its AC and
# classes).
# The Loader's plain stone pick is the sequel's, as ITEMS.BIN has the game's own picks (1381, 1382).
PAIR_FIXES = {1020: 840, 1064: 821, 1362: 819, 1363: 824, 1519: 844, 1600: 1615, 2008: 810, 30017: 836, 30019: 837,
              icons.STONE_PICK: 628}
# SSI's pairs the Loader makes an object of its own for instead (as for an item the sequel lacks), so the item
# keeps its own picture and shine (2026-11-29): Soulcrusher, which ITEMS.BIN gives the sequel's Axe +1, as it
# does Shattered Lands' Axe +1 (one picture can't shine in both their colours); Koeatl's Cloak and Tanelyv's chest
# piece (AC 4, SSI's pair a plain Chain Armor of AC 2; ravitems.SL_WORN_TYPES), their names too; and see loader_pairs.
PICTURE_DROPS = frozenset((1600, 1607, 2004))
# And those that turn the item into something else (Daaki's, 2026-12-24: the Light of Dawn, a ring, was a wizard's Rod):
# Dagolar's Wand a thrown Chatchka of Focus Heat, the Cahulaks +1 of Cause Light Wounds ones of Poison, the Chatkcha
# +1 of Produce Fire one of no power, the hearts, the pendant's kind, worn nowhere, the Shovel a stone Pick, the Ropes
# a Grappling hook, Seeker a plain Bow; the rest of the named items their kind with its name lost ("Ring", "Gem").
FRUIT_PAIRS = frozenset(range(31017, 31031))  # (all "Fruit", the Lime, the Banana and one bunch of Grapes of another spell)
PAIR_DROPS = PICTURE_DROPS | FRUIT_PAIRS | {
    1081, 1380, 1601, 1602, 1603, 1604, 1605, 1606, 2646,  # Mirlon's Gem, the Shovel, the Dreaming Eye, Serpent Ring,
    #   Degula's Tear, Seeker, Talisman Venom, Dapartea's Helm, the Chatkcha +1
    30003, 30004, 30006, 30007, 30008, 30018, 30020, 30021, 30022,  # the Cahulaks +1, Balk's Staff, Blackmace, Phrain's
    #   Bow, the Light of Dawn, Silver Necklace, Chameleon Gloves, Quicksilver Glove, Living Cloak
    30030, 30031, 30035, 30044, 30050, 30052,  # Tynan's Heart, Tristram-heart, Golden Pendant, Parting Staff, A'poss's
    #   Heart, Golden Torque
    30106, 30121, 31006}  # the Ropes, Dagolar's Wand


def item_spell(rec: bytes, spells: Mapping[int, int]) -> int:
    """The sequel's power (a spell one past its number; 0: none) for SL's item REC: its +0Fh, or a spell
    arrow's by its name; an ability score's and the Lemon's the sequel's own (SL_SCORE_POWERS); 0 for a spell the sequel
    lacks."""
    from .spellarrows import ARROWS
    if rec[SL_ITEM_SPELL] in SL_SCORE_POWERS:
        return WOTR_SCORE_POWER + rec[SL_ITEM_SPELL] - SL_SCORE_POWERS[0]
    if rec[SL_ITEM_SPELL] == SL_PSIONIC_RESTORE:
        return WOTR_PSIONIC_RESTORE
    spell = rec[SL_ITEM_SPELL] - 1
    if spell < 0:
        name, = struct.unpack_from("<H", rec, SL_ITEM_NAME)  # (SL's own offset: the sequel's layout rebinds game.ITEM_NAME, #756)
        spell = next((a.spell for a in ARROWS if a.name == name), -1)
    return spells[spell] + 1 if spell in spells else 0


# The Tome of Understanding (tome.py) in the sequel: a wizard scroll of the Loader's (ravitems) whose
# power names TOME_SPELL, one of the sequel's unused monster spells (Mons317: 269-319 the scroll routine
# answers CANNOT LEARN FROM THIS ITEM, 99B6Eh; below 320h-327h, which a readied item's routine treats
# apart), so that DSCLOG2's TOME (site 48) knows it when its box's icon is clicked: +1 WIS
# or to its like for the Manual of Quickness in Action, +1 DEX.
WOTR_TOME_SPELL, WOTR_MANUAL_SPELL = 317, 316


def book_spell(rec: bytes) -> Optional[int]:
    """The sequel's spell of the tome or the manual (WOTR_TOME_SPELL, WOTR_MANUAL_SPELL), None of any other item."""
    from . import tome
    return WOTR_TOME_SPELL if tome.is_book(rec, tome.TOME) else WOTR_MANUAL_SPELL if tome.is_book(rec, tome.MANUAL) \
        else None


class Sequel(NamedTuple):
    """What the transfer reads from the sequel's folder: ITEMS.BIN's pairs and the objects' records;
    with SCROLLS (scroll_objects: each scroll type and spell, the sequel's object) scrolls go the
    mod's way, and with SPELLS (spell_map) the Loader's own objects take their SL item's spell."""
    counterparts: Dict[int, int]
    objects: Chunks
    scrolls: Optional[Dict[Tuple[int, int], int]] = None
    spells: Optional[Dict[int, int]] = None

    @property
    def loader(self) -> bool:
        """The Loader's way (with_added), not CHARTRAN's."""
        return self.scrolls is not None

    def record(self, obj: int) -> bytes:
        """The item record the sequel's object OBJ holds (its first record's data)."""
        try:
            recs, _ = dataitems.records(self.objects[("RDFF", obj)])
        except KeyError:
            raise GffError(f"the sequel's OBJEX.GFF has no object {obj}") from None
        if not recs or len(recs[0].data) != ITEM:
            raise GffError(f"the sequel's object {obj} is not an item")
        return recs[0].data


def counterparts(items_bin: bytes) -> Dict[int, int]:
    """ITEMS.BIN: SL's object and the sequel's to give in its place (the first pair for an object wins)."""
    out: Dict[int, int] = {}
    for at in range(0, len(items_bin) - 3, 4):
        old, new = struct.unpack_from("<HH", items_bin, at)
        out.setdefault(old, new)
    return out


def creature(rec: bytes, sh: bytes) -> bytes:
    """The sequel's creature for the save's creature REC with its sheet SH."""
    out = bytearray(CREATURE)
    for w, s in CREATURE_BYTES:
        out[w] = rec[s]
    out[CREATURE_SCORES:CREATURE_SCORES + 6] = sh[SHEET_SCORES:SHEET_SCORES + 6]
    for w, value in CREATURE_FIXED.items():
        out[w] = value
    name = rec[SL_NAME:SL_CREATURE].split(b"\0")[0][:NAME_LENGTH]
    out[CREATURE_NAME:CREATURE_NAME + len(name)] = name
    return bytes(out)


def sheet(rec: bytes, loader: bool = False) -> bytes:
    """The sequel's sheet for the save's sheet REC: CHARTRAN's 42h bytes, or (LOADER) the Loader's 48h
    with the weapon specs and the starting age's roll packed at LOADER_SPECS (game.packed_specs' first
    three; 0 for a sheet with neither) and the XP no more than SL's cap's share (sl_xp_share)."""
    out = bytearray(LOADER_SHEET if loader else SHEET)
    for w, s, n in SHEET_RUNS:
        out[w:w + n] = rec[s:s + n]
    if loader:
        # (XP past Shattered Lands' cap, banked in an older save, stays behind: the owner's, 2026-11-25)
        xp, = struct.unpack_from("<I", out, 0)
        out[0:4] = struct.pack("<I", min(xp, sl_xp_share(rec)))
        kinds, roll = game.specs_of(rec[SL_SPECS:SL_SPECS + game.SPEC_COUNT])
        if any(kinds) or roll is not None:
            out[LOADER_SPECS:LOADER_SPECS + 3] = game.packed_specs(kinds, 0, roll)[:3]
    return bytes(out)


SL_SHEET_RACE, SL_SHEET_CLASSES, SL_SHEET_LEVELS, HUMAN = 0x18, 0x21, 0x24, 1  # (SL's sheet, as DSCLOG's LEVEL_ROOM reads it)


def sl_xp_share(rec: bytes) -> int:
    """The XP SL's sheet REC may hold under Shattered Lands' cap (game.XP_CAP, DSCLOG's LEVEL_ROOM's share): the
    whole for one class, an equal share for several (not a human), and for a human the cap less what its old
    classes' levels needed (places 1 and 2, AD&D's table: tables.XP)."""
    from . import ravager, tables
    classes = rec[SL_SHEET_CLASSES:SL_SHEET_CLASSES + 3]
    if rec[SL_SHEET_RACE] != HUMAN:
        n = sum(1 for c in classes if c)
        return game.XP_CAP // n if n else game.XP_CAP
    share = game.XP_CAP
    for cls, level in zip(classes[1:], rec[SL_SHEET_LEVELS + 1:SL_SHEET_LEVELS + 3]):
        row = game.class_group(cls)
        need = tables.xp_needed(tables.ROWS[row - 1], level - 1) if row and level else None
        if need is not None:
            share = max(share - need, 0)
    return share


def sl_object(rec: bytes) -> int:
    return -struct.unpack_from("<h", rec, 0)[0]


def item(rec: bytes, sequel: Sequel) -> Tuple[bytes, int]:
    """The sequel's item record for the save's item REC, and the object it became: ITEMS.BIN's
    counterpart, or the money bag when there is none or the counterpart has no record (ITEMS.BIN
    pairs a few SL objects with sequel objects that are only a picture, as 1572 with 2228:
    CHARTRAN gives those the money bag too)."""
    from . import greyscale, itemprices, worldgear
    spell = None
    if sequel.loader and is_scroll(rec):
        spell = scroll_spell(rec)
        if spell is None:  # (a keepsake of the Loader's: with_added)
            from .ravitems import own_object
            new = own_object(sl_object(rec)) or MONEY_BAG
        else:
            new = sequel.scrolls.get(spell, sequel.scrolls.get((spell[0], 0), MONEY_BAG))
    else:
        new = sequel.counterparts.get(sl_object(rec), MONEY_BAG)
    if sequel.loader and greyscale.is_plain(rec):  # (a save from before 3.0.0, not opened in the game since
        rec = greyscale.plus2(rec)  # (worldgear.mend_items): its Grey's Scale +2 as Shattered Lands has it now, #1254)
    elif sequel.loader and worldgear.is_old_chitinward(rec):  # (... and its Chitinward plain)
        rec = worldgear.plain_chitinward(rec)
    elif sequel.loader and itemprices.sl_price(rec) is not None:  # (... and its prices set right)
        rec = itemprices.repriced(rec, itemprices.sl_price(rec))
    if ("RDFF", new) not in sequel.objects:
        new, spell = MONEY_BAG, None
    out = bytearray(sequel.record(new))
    for w, s, n in ITEM_RUNS:
        out[w:w + n] = rec[s:s + n]
    if sequel.loader:  # (the Steadfast Ring, the Ring of Insight, the Wind Ring, El's Ring, the Belt and Helm of
        from .ravobjects import named  # Might, the Helm of Contemplation: their own names, ravager.RAV_NAMED)
        out[:] = named(bytes(out))
    if struct.unpack_from("<H", rec, SL_ITEM_NAME)[0] == ravager.SL_FINE_BOW_NAME:  # (the Spellarcher's Fine
        struct.pack_into("<H", out, ITEM_NAME_AT, ravager.FINE_BOW_NAME)  # Bow: the sequel's bow, its name kept)
    if book_spell(rec) and is_own(new):
        struct.pack_into("<H", out, ITEM_POWER, book_spell(rec) + 1)
        struct.pack_into("<H", out, ITEM_SPELL_SHOWN, book_spell(rec) + 1)
    elif spell is not None:
        out[SCROLL_USES] = sequel.record(new)[SCROLL_USES]
        struct.pack_into("<H", out, SCROLL_SPELL, spell[1])
        struct.pack_into("<H", out, SCROLL_POWER, spell[1])
    elif sequel.spells is not None and is_own(new) and not is_scroll(rec):  # (a keepsake scroll: none)
        power = item_spell(rec, sequel.spells)
        struct.pack_into("<H", out, ITEM_POWER, power)
        from .spellarrows import ARROW_NAMES
        # (where Shattered Lands' item has no power it has its count there, arrows' a stack's, spell arrows' too)
        if struct.unpack_from("<H", rec, SL_ITEM_NAME)[0] not in ARROW_NAMES and rec[SL_ITEM_SPELL]:
            struct.pack_into("<H", out, ITEM_SPELL_SHOWN, power)
    if sequel.loader and struct.unpack_from("<H", out, SL_TYPE)[0] == NECKLACE:
        struct.pack_into("<H", out, ITEM_SPELL_SHOWN, struct.unpack_from("<H", out, ITEM_POWER)[0])
    return bytes(out), new


def scroll_objects(sequel: Sequel) -> Dict[Tuple[int, int], int]:
    """Each sequel scroll type and spell (by its numbers), the object to give: one ITEMS.BIN gives an
    SL scroll, else its lowest; under spell 0, the type's first One-use Scroll (whose record a scroll
    of a spell with no object of its own takes, its spell set)."""
    found: Dict[Tuple[int, int], List[int]] = {}
    first: Dict[int, List[Tuple[int, int]]] = {}
    for (kind, obj) in sequel.objects:
        if kind != "RDFF":
            continue
        try:
            rec = sequel.record(obj)
        except GffError:
            continue
        t, = struct.unpack_from("<H", rec, SL_TYPE)
        if t in (WIZARD_SCROLL, PRIEST_SCROLL) and struct.unpack_from("<H", rec, 0x14)[0] in SCROLL_NAMES:
            found.setdefault((t, struct.unpack_from("<H", rec, SCROLL_POWER)[0]), []).append(obj)
            first.setdefault(t, []).append((SCROLL_NAMES.index(struct.unpack_from("<H", rec, 0x14)[0]), obj))
    paired = set(sequel.counterparts.values())
    out = {key: min(objs, key=lambda o: (o not in paired, o)) for key, objs in found.items()}
    for t, objs in first.items():
        out[(t, 0)] = min(objs)[1]
    return out


def spells_known(row: bytes) -> bytes:
    bits = bytearray(9)
    for spell in range(WIZARD_SPELLS):
        place = spell_place(spell)
        if row[spell] and place is not None:
            bits[place // 8] |= 1 << (place % 8)
    return bytes(bits)


def powers_known(row: bytes) -> Tuple[bytes, bytes]:
    """PSST and PSIN for a member's row of powers."""
    powers = bytes((b & POWER_KEPT) >> 2 for b in row)
    disciplines = 0
    for start, end, bit in DISCIPLINES:
        if any(powers[start:end]):
            disciplines |= bit
    return powers, bytes([disciplines])


class Moved(NamedTuple):
    member: int
    name: str
    items: List[Tuple[int, int]]  # (SL's object, the sequel's)
    place: int = 0  # (its roster CHAR)
    age: str = ""  # (what the months between the games did, for the report)
    named: Optional[Dict[int, int]] = None  # (each SL object's name entry, its item record's +12h)
    xp_held: Optional[Tuple[int, int]] = None  # (the XP in the save and what came across, if held at SL's cap)
    ceramics: int = 0  # (its share of the party's ceramic pieces, the Loader's way)
    dead: bool = False


def _chunk(save: Chunks, number: int) -> bytes:
    try:
        return save[("SAVE", number)]
    except KeyError:
        raise GffError(f"the save has no SAVE {number} chunk") from None


# The story so far, the Loader's way too: the save's flags and numbers in each member's place (carried.py)
STORY_CHUNK = "TALE"
# The party's ceramic pieces, the Loader's way: each member's share in its roster place's CERA chunk, its
# amount, its name (as the sequel's creature has it) and its number (NUMBERS), for the dice log to pay once the member
# is in a new game's party (ravlog's _ceramics_pass). Up to 3.0.0 it had no number
CERAMICS_CHUNK = "CERA"
CERAMICS = struct.Struct("<I16sH")
CERAMICS_NO_NUMBER = struct.Struct("<I16s")


def party_money(save: Chunks) -> int:
    """The party's ceramic pieces in a parsed Shattered Lands save (SAVE 38: 0 when it has none)."""
    data = save.get(("SAVE", MONEY), b"")
    return struct.unpack_from("<I", data)[0] if len(data) >= 4 else 0


def ceramic_shares(total: int, members: List[int]) -> Dict[int, int]:
    """TOTAL ceramic pieces shared out among MEMBERS (in their order): the same for each, the rest to the
    first, so that adding any of them to the sequel's party brings its part and all of them the whole."""
    if not members:
        return {}
    each, rest = divmod(max(0, total), len(members))
    return {m: each + (rest if i == 0 else 0) for i, m in enumerate(members)}


def ceramics_record(share: int, name: bytes, number: int) -> bytes:
    """A roster place's CERA chunk: SHARE ceramic pieces, for the member of NAME and NUMBER."""
    return CERAMICS.pack(min(share, 0xFFFFFFFF), name[:NAME_LENGTH], number)


def place_bit(place: int) -> int:
    """The bit of a roster PLACE in the game's number that keeps the shares paid (ravlog.CERAMICS_PAID): 32-39 the first
    eight, as before there were more places, then 24-31."""
    return 1 << (place - 32) % 16


class Share(NamedTuple):
    place: int  # (its roster CHAR)
    name: bytes
    number: int  # (0: from an older Loader's transfer, known by its name alone)
    ceramics: int


def shares_joining(shares: List[Share], party: List[Tuple[bytes, int]]) -> List[Tuple[bytes, Share]]:
    """The SHARES that the PARTY's members bring, each with the member's name now: by the member's number, which stays
    its own through EDIT NAME (the roster keeps the old name). An older Loader's by the name: the name's Nth member in
    the party is its Nth place in the roster (two members of one name each bring their own share, and one of them alone
    is not paid the other's, Codex's #882; which of the two is which the name alone can't tell)."""
    numbered = {s.number: s for s in shares if s.number}
    named = [s for s in shares if not s.number]
    out = []
    for name, number in party:
        share = numbered.get(number) or next((s for s in named if s.name == name), None)
        if share is None:
            continue
        if not share.number:
            named.remove(share)
        out.append((name, share))
    return out


def ceramics_of(chunks: Mapping[Tuple[str, int], bytes]) -> List[Share]:
    """The shares a roster's CHUNKS hold, in the places' order; only a listed
    place that still has the character the share was written for, by its number, or by its name where an older
    Loader wrote none (a character deleted in the sequel, or another made in its place, takes none). A share of 0 is kept: a party with an empty purse still
    brings its own money, 0, in place of the new game's 5,000 (Codex's review of PR 755)."""
    out: List[Share] = []
    for place in ROSTER_PLACES:
        data = chunks.get((CERAMICS_CHUNK, place))
        name = roster_name(chunks, place)
        if not data or not name:
            continue
        if len(data) >= CERAMICS.size:
            share, _, number = CERAMICS.unpack_from(data)
            own = number == roster_number(chunks, place)
        elif len(data) >= CERAMICS_NO_NUMBER.size:
            (share, written), number = CERAMICS_NO_NUMBER.unpack_from(data), 0
            own = name == written.split(b"\0")[0]
        else:
            continue
        if own:
            out.append(Share(place, name, number, share))
    return out


def roll_gap(rng) -> int:
    """The months between the games (MONTHS, rolled once a transfer)."""
    return rng.randint(*MONTHS)


def gap_years(members, months: int, rng) -> Dict[int, int]:
    """Each of MEMBERS a year older with a chance of MONTHS in 12 (a d12 at most MONTHS), else 0."""
    return {m: int(rng.randint(1, 12) <= months) for m in members}


def aged(cre: bytes, sh: bytes, name: str, years: int) -> Tuple[bytes, bytes, str]:
    """The sequel's creature CRE and sheet SH of a member named NAME, YEARS older (aging.py's rule:
    its scores changed at the age categories reached, each within 3 to 25 unless already past; a year
    that would bring it to the most its race lives isn't added), and a line for the report."""
    from . import aging
    race, stored = sh[WOTR_SHEET_RACE], sh[WOTR_SHEET_AGE]
    if race not in aging.RACES or not stored:
        return cre, sh, "no age yet" if race in aging.RACES else ""
    before = aging.RACES[race].start + stored - 1
    if not years:
        return cre, sh, f"still {before}"
    after = min(before + years, aging.RACES[race].start + 254)
    if after >= aging.most_age(name, race):
        return cre, sh, f"still {before} (one more year would be the most {aging._a(race)} lives)"
    cre, sh = bytearray(cre), bytearray(sh)
    sh[WOTR_SHEET_AGE] = aging.stored(race, after)
    line = f"a year older: {after}"
    delta = aging.changes(race, before, after)
    for ability, n in sorted(delta.items()):
        for rec, off in ((sh, WOTR_SHEET_ABILITIES), (cre, CREATURE_SCORES)):
            score = rec[off + ability]
            new = score + n
            rec[off + ability] = min(new, max(score, aging.HIGHEST)) if n > 0 else max(new, min(score, aging.LOWEST))
    if delta:
        line += f", {aging.CATEGORY_NAMES[aging.category(race, after)]}: " + ", ".join(
            f"{aging.ABILITY_NAMES[a]} {n:+d}" for a, n in sorted(delta.items()))
    return bytes(cre), bytes(sh), line


def party_names(save: Chunks) -> Dict[int, bytes]:
    """The save's party members (their places 0-3) and names; not one dropped from the party (savefile.in_party)."""
    creatures = _chunk(save, CREATURES)
    out = {}
    for m in range(PARTY):
        rec = creatures[m * SL_CREATURE:(m + 1) * SL_CREATURE]
        if len(rec) == SL_CREATURE and rec[SL_NAME] and in_party(save, m):
            out[m] = rec[SL_NAME:SL_CREATURE].split(b"\0")[0][:NAME_LENGTH]
    return out


def roster_name(chunks: Mapping[Tuple[str, int], bytes], place: int) -> Optional[bytes]:
    """The name of the character listed at PLACE of a roster's CHUNKS (None: a free place)."""
    act = chunks.get(("CACT", place))
    if not act or not any(act) or ("CHAR", place) not in chunks:
        return None
    try:
        recs, _ = dataitems.records(chunks[("CHAR", place)])
    except (GffError, struct.error):
        return None
    except ValueError as e:  # (a record cut short: the place is taken, its character unreadable, Codex's #885)
        raise GffError(f"the roster's character at place {place} can't be read: {e}") from e
    return recs[0].data[CREATURE_NAME:CREATURE_NAME + NAME_LENGTH].split(b"\0")[0] if recs else None


def roster_number(chunks: Mapping[Tuple[str, int], bytes], place: int) -> int:
    """The number of the character at PLACE of a roster's CHUNKS (its CACT), 0 for none."""
    return int.from_bytes(chunks.get(("CACT", place), b"")[:2], "little")


def numbers_for(roster_chunks: Mapping[Tuple[str, int], bytes], members: Iterable[int]) -> Dict[int, int]:
    """A number of its own for each of MEMBERS (NUMBERS): none that the roster's characters have."""
    taken = {roster_number(roster_chunks, p) for kind, p in roster_chunks if kind == "CACT"}
    free = (n for n in NUMBERS if n not in taken)
    return dict(zip(members, free))


def ready_made(chunks: Mapping[Tuple[str, int], bytes], place: int) -> bool:
    """Whether PLACE has one of the sequel's own four to pick (READY_MADE), never a party's."""
    return ((CERAMICS_CHUNK, place) not in chunks
            and (place, roster_name(chunks, place), roster_number(chunks, place)) in READY_MADE)


def same_named(save: Chunks, roster_chunks: Mapping[Tuple[str, int], bytes]) -> Dict[int, int]:
    """For each party member with a character of its name in the roster, that character's place
    (the first such not already taken by another member): the places a transfer that replaces takes
    again. The roster keeps no history, so a character of the same name made in the sequel is
    one too, though not the sequel's own four (ready_made): the player is asked (viewer.take_party_to_wotr)
    before any is replaced."""
    listed = {p: roster_name(roster_chunks, p) for p in ROSTER_PLACES if not ready_made(roster_chunks, p)}
    out: Dict[int, int] = {}
    for m, name in party_names(save).items():
        same = [p for p, n in listed.items() if n == name and p not in out.values()]
        if same:
            out[m] = same[0]
    return out


def places(save: Chunks, roster_chunks: Mapping[Tuple[str, int], bytes], replace: bool = True) -> Dict[int, int]:
    """For each party member, its roster place (CHAR number): with REPLACE the place of a character
    of its name (same_named), else a free one (32-39 first; member 0 the highest, as CHARTRAN's order);
    GffError when there are too few."""
    names = party_names(save)
    listed = {p: roster_name(roster_chunks, p) for p in ROSTER_PLACES}
    out: Dict[int, int] = same_named(save, roster_chunks) if replace else {}
    need = [m for m in names if m not in out]
    free = sorted((p for p, n in listed.items() if n is None), key=lambda p: (p < 32, p if p >= 32 else -p))
    if len(free) < len(need):
        more = len(need) - len(free)
        raise GffError(f"Wake of the Ravager's list of characters is full, and the party needs {more} more place{'s' * (more != 1)}. "
                       "Delete some characters there first (CREATE CHARACTERS, right-click a free place, ADD, DELETE)")
    out.update(zip(need, sorted(free[:len(need)], reverse=True)))
    return out


def roster(save: Chunks, sequel: Sequel, place_of: Optional[Mapping[int, int]] = None,
           years: Optional[Mapping[int, int]] = None, numbers: Optional[Mapping[int, int]] = None) -> Tuple[Chunks, List[Moved]]:
    """The sequel's roster chunks (CHAR, CACT, SPST, PSST, PSIN; the Loader's way CERA, each member's share
    of the party's ceramic pieces) for the party of a parsed save,
    and what moved: each member and its items, SL's object and the sequel's. PLACE_OF: each member's
    place (places), else CHARTRAN's (35 - M). NUMBERS: each member's own (numbers_for), else the save's.
    The Loader's way (SEQUEL.loader) the age comes across, each member YEARS older (gap_years; none
    without), and the status by its name (STATUS)."""
    from . import carried
    creatures, sheets, items, lists = (_chunk(save, n) for n in (CREATURES, SHEETS, ITEMS, LISTS))
    spells, powers = _chunk(save, SPELLS), _chunk(save, POWERS)
    out: Dict[Tuple[str, int], bytes] = {}
    moved: List[Moved] = []
    party = sorted(party_names(save))
    shares = ceramic_shares(party_money(save), party) if sequel.loader else {}
    for m in party:
        rec = creatures[m * SL_CREATURE:(m + 1) * SL_CREATURE]
        index, = struct.unpack_from("<H", rec, SL_SHEET_INDEX)
        sh = sheets[index * SL_SHEET:(index + 1) * SL_SHEET]
        if len(sh) < SL_SHEET:
            raise GffError("a party member's sheet is missing")
        cre, wsh, age = creature(rec, sh), sheet(sh, sequel.loader), ""
        if sequel.loader:
            wsh = bytearray(wsh)
            wsh[WOTR_SHEET_AGE] = sh[SL_SHEET_AGE] if sh[SL_SPECS + 2] & game.SPEC_PACKED else 0
            name = rec[SL_NAME:SL_CREATURE].split(b"\0")[0].decode("latin1")
            cre, wsh, age = aged(cre, bytes(wsh), name, (years or {}).get(m, 0))
            cre, wsh = bytearray(cre), bytearray(wsh)
            cre[CREATURE_STATUS] = STATUS.get(cre[CREATURE_STATUS], cre[CREATURE_STATUS])
            if numbers is not None:
                struct.pack_into("<H", cre, CREATURE_NUMBER, numbers[m])
                struct.pack_into("<H", wsh, SHEET_NUMBER, numbers[m])
            cre, wsh = bytes(cre), bytes(wsh)
        records = [[1, 0, CREATURE_KIND, m, m, cre], [3, 0, SHEET_KIND, m, SHEET_FLAGS, wsh]]
        log: List[Tuple[int, int]] = []
        named: Dict[int, int] = {}
        bags: List[Tuple[int, int]] = []
        seen = set()

        def walk(lst: int, of: int, flags: int) -> None:
            if lst == NONE or (lst + 1) * 3 > len(lists):
                return
            number, = struct.unpack_from("<H", lists, lst * 3 + 1)
            before = None
            while number != NONE:
                if number in seen or (number + 1) * SL_ITEM > len(items):
                    raise GffError(f"the save's item list {lst} is broken at item {number}")
                seen.add(number)
                it = items[number * SL_ITEM:(number + 1) * SL_ITEM]
                named.setdefault(sl_object(it), struct.unpack_from("<H", it, SL_ITEM_NAME)[0])
                if sequel.loader and struct.unpack_from("<H", it, SL_TYPE)[0] in SPELL_MADE:
                    log.append((sl_object(it), LEFT))
                    number, = struct.unpack_from("<H", it, ITEM_NEXT)
                    if before is not None:  # (the item before it now leads to the next)
                        data = bytearray(records[before][5])
                        struct.pack_into("<H", data, ITEM_NEXT, number)
                        records[before][5] = bytes(data)
                    continue
                data, new = item(it, sequel)
                log.append((sl_object(it), new))
                if before is None:
                    records.append([dataitems.FIRST, of, dataitems.ITEM, number, flags, data])
                else:
                    records.append([dataitems.NEXT, before, dataitems.ITEM, number, NEXT_FLAGS, data])
                before = len(records) - 1
                contents, = struct.unpack_from("<H", it, ITEM_CONTENTS)
                if contents != NONE:
                    bags.append((contents, before))
                number, = struct.unpack_from("<H", it, ITEM_NEXT)

        for at, flags in SL_LISTS:
            walk(struct.unpack_from("<H", rec, at)[0], 0, flags)
            while bags:
                contents, bag = bags.pop()
                walk(contents, bag, BAG_FLAGS)
        count = len(records)
        records[0][1] = count
        recs = [dataitems.Record(*r) for r in records]
        end = dataitems.HEADER.pack(dataitems.END, count, CREATURE_KIND, m, m, 0)
        cid = place_of[m] if place_of is not None else FIRST_CHAR + PARTY - 1 - m
        out[("CHAR", cid)] = dataitems.chunk(recs, end)
        out[("CACT", cid)] = cre[CREATURE_NUMBER:CREATURE_NUMBER + 2]
        out[("SPST", cid)] = spells_known(spells[m * SL_SPELLS:(m + 1) * SL_SPELLS])
        out[("PSST", cid)], out[("PSIN", cid)] = powers_known(powers[m * SL_POWERS:(m + 1) * SL_POWERS])
        was, now = struct.unpack_from("<I", sh, 0)[0], struct.unpack_from("<I", wsh, 0)[0]
        if sequel.loader:  # (none still makes the chunk: a place taken again leaves no older share behind)
            out[(STORY_CHUNK, cid)] = carried.story(save)
            out[(CERAMICS_CHUNK, cid)] = ceramics_record(shares.get(m, 0), cre[CREATURE_NAME:CREATURE_NAME + NAME_LENGTH].split(b"\0")[0],
                                                                 int.from_bytes(out[("CACT", cid)], "little"))
        moved.append(Moved(m, rec[SL_NAME:SL_CREATURE].split(b"\0")[0].decode("latin1"), log, cid, age, named,
                           (was, now) if now < was else None, shares.get(m, 0), rec[SL_STATUS] == SL_DEAD))
    return out, moved


def changed_roster(roster_chunks: Mapping[Tuple[str, int], bytes], new: Mapping[Tuple[str, int], bytes]) -> Chunks:
    """The sequel's roster with the party's chunks in it (the rest as it was)."""
    out = dict(roster_chunks)
    out.update(new)
    return out


ROSTER = "CHARSAVE.GFF"


def game_file(folder: str, name: str) -> str:
    """A game's file NAME in FOLDER as it is spelt there (a copy on Linux, or one moved by hand, may have
    its files' names in small letters: the Loader starts either game from one, files.find_file), else NAME
    as it is: the error then names the file missing (#772)."""
    return find_file(folder, name) or os.path.join(folder, name)


def roster_file(folder: str) -> str:
    """The roster of the sequel in FOLDER, to be changed: the one in the saves' own folder when they have one (ownsaves,
    the game folder's copied there first, so only with the saves' lock held), else the game folder's. For a reader:
    ownsaves.roster."""
    return game_file(ownsaves.bring(folder), ROSTER)


def load_sequel(folder: str) -> Sequel:
    """ITEMS.BIN and OBJEX.GFF from the player's Wake of the Ravager folder."""
    from .gff import read_gff
    with open(game_file(folder, "ITEMS.BIN"), "rb") as f:
        pairs = counterparts(f.read())
    with open(game_file(folder, "OBJEX.GFF"), "rb") as f:
        objects = read_gff(f.read())
    from . import ravager
    objects.update(ravager.retyped_objects(objects))  # (as the Loader's copy has them: Dragonsbane metal)
    return Sequel(pairs, objects)


def own_picks(items: bytes) -> bytes:
    """A save's ITEMS with the Loader's stone picks of up to 2.21.7, which had the Broken Weapon's object, given
    their own (as icons.repaint does in the game): one object can't become both in the sequel."""
    out = bytearray(items)
    for at in range(0, len(items) - SL_ITEM + 1, SL_ITEM):
        if icons.is_loader_pick(items[at:at + SL_ITEM]):
            struct.pack_into("<h", out, at, -icons.STONE_PICK)
    return bytes(out)


def carried_places(save: Chunks, sequel: Sequel) -> set:
    """The places in the save's items (SAVE 7) of those the party's members carry, in bags too."""
    out, _ = roster(save, sequel)
    return {r.number for (kind, _), chunk in out.items() if kind == "CHAR"
            for r in dataitems.records(chunk)[0] if r.kind == dataitems.ITEM and r.level in (dataitems.FIRST, dataitems.NEXT)}


def lacking(save: Chunks, sequel: Sequel) -> Dict[int, bytes]:
    """The party's items with no object in the sequel (CHARTRAN's money bags; with SEQUEL's scrolls,
    the scrolls of a spell it lacks instead of all scrolls without a pair): each SL object, the
    first of the save's item records of it."""
    _, moved = roster(save, sequel)
    objects = {old for m in moved for old, new in m.items if new == MONEY_BAG and old != MONEY_BAG}
    carried = {old for m in moved for old, _ in m.items}
    items = _chunk(save, ITEMS)
    out: Dict[int, bytes] = {}
    for at in range(0, len(items) - SL_ITEM + 1, SL_ITEM):
        rec = items[at:at + SL_ITEM]
        obj = sl_object(rec)
        if obj in out or obj not in carried:
            continue
        if sequel.loader and is_scroll(rec):
            if scroll_spell(rec) is None:  # (a scroll of a spell the sequel lacks: a keepsake)
                out[obj] = rec
        elif obj in objects:
            out[obj] = rec
    return out


def weapon_pairs(sequel: Sequel, sl_objects: Chunks, sl_table: bytes, table: bytes) -> Dict[int, int]:
    """SEQUEL's pairs (ITEMS.BIN's) but those of Shattered Lands' weapons whose sequel object is of another
    kind or material (ravitems.same_weapon; SL_OBJECTS SL's objects, SL_TABLE and TABLE the two games' type
    tables, the sequel's as the Loader's copy has it): those the Loader makes (with_added), as for an item
    the sequel lacks, so their material comes across (the user's, 2026-11-27). SSI's pairs give SL's Long
    Sword (bone) the sequel's obsidian Longsword, its Great Axe +3 (metal) an obsidian one, its Polearm +1
    a Double Spear, Terror Blade (obsidian) a stone dagger, Bloodwrath (obsidian) a metal long sword..."""
    from . import ravitems
    out: Dict[int, int] = {}
    for sl, wotr in sequel.counterparts.items():
        a, b = ravitems._first_record(sl_objects, sl), ravitems._first_record(sequel.objects, wotr)
        if a is not None and b is not None and not ravitems.same_weapon(
                struct.unpack_from("<H", a, ravitems.SL_ITEM_TYPE)[0], sl_table,
                struct.unpack_from("<H", b, ravitems.ITEM_TYPE)[0], table):
            continue
        out[sl] = wotr
    return out


def loader_pairs(sequel: Sequel, sl_objects: Chunks, sl_table: bytes, table: bytes,
                 drops: FrozenSet[int] = PAIR_DROPS) -> Tuple[Dict[int, int], Dict[int, int]]:
    """The pairs the transfer gives: SEQUEL's weapon_pairs and PAIR_FIXES, but those it makes its own object for:
    DROPS, and a Shattered Lands magic item whose sequel object is plain (no plus, no power: SL's Bow +2
    a plain Bow, Tanelyv's arm and leg pieces plain Chain Armor, the Silk Armor +2 a plain Brigandine Armor),
    so the item crosses in its own picture, shining as it does in Shattered Lands (the user's: the same
    item glows alike in both games, 2026-11-29). And all of them, the dropped too, for the made items'
    types (ravitems.type_map: Tanelyv's pieces chain armour's)."""
    from . import ravitems
    typed = {**weapon_pairs(sequel, sl_objects, sl_table, table),
             **{sl: w for sl, w in PAIR_FIXES.items() if ("RDFF", w) in sequel.objects}}
    pairs = {}
    for sl, w in typed.items():
        a, b = ravitems._first_record(sl_objects, sl), ravitems._first_record(sequel.objects, w)
        if sl in drops or (a is not None and b is not None and ravitems.sl_magic(a)
                                and not ravitems.sequel_magic(b)):
            continue
        pairs[sl] = w
    return pairs, typed


def made_objects(sl_dir: str, dos_dir: str) -> Chunks:
    """Shattered Lands' objects as a start of it makes them, all the Loader's items switched on and the new
    areas' with them, made from the game in SL_DIR in a folder of their own: for a party that carries one
    DOS_DIR's copy hasn't, as a Loader that hasn't started Shattered Lands yet (#1470) or has the new items
    off. What can't be made is left out."""
    import shutil
    import tempfile
    from . import areanumbers, areas, icons, itemtables, kalzith, kraxis, launch
    from .gff import read_gff
    left_out = list(areas.LEFT_OUT)
    objects, scripts = game_file(sl_dir, icons.OBJECTS_FILE), game_file(sl_dir, kalzith.SCRIPTS_FILE)
    with tempfile.TemporaryDirectory(prefix="dsun-transfer-") as made:
        dest = os.path.join(made, icons.OBJECTS_FILE)
        try:
            pair = kraxis.prepare(objects, scripts)
            icons.write_objects(objects, dest, launch.content({}), commander=pair[0] if pair else None)
            itemtables.write(scripts, os.path.join(made, kalzith.SCRIPTS_FILE))
            for kept in (areanumbers.own_file(dos_dir, "sl"), os.path.join(dos_dir, "sl-area-items.json")):
                if look.found(kept) is not None:  # (the numbers the player's own maps' items were given)
                    shutil.copy(kept, made)
            areas.install(sl_dir, made, "sl")
        except areas.ERRORS:
            pass
        finally:
            areas.LEFT_OUT[:] = left_out  # (a start's own list)
        if not os.path.exists(dest):
            return {}
        with open(dest, "rb") as f:
            return read_gff(f.read())


def _font(resources: Chunks):
    """The game's font for its names' widths, None if RESOURCE.GFF has none that is whole."""
    from . import art
    try:
        font = art.Font(resources[("FONT", art.FONT_ID)])
        return font if font.whole() else None
    except (KeyError, IndexError, struct.error):
        return None


def with_added(save: Chunks, sequel: Sequel, sl_dir: str, folder: str, dos_dir: str) -> Tuple[Sequel, List[Tuple[int, str]]]:
    """SEQUEL with the Loader's objects for the party's items it lacks (ravitems), made from the
    Shattered Lands in SL_DIR and the sequel in FOLDER, and kept in DOS_DIR's ADDED_FILE with the earlier
    transfers' (their keepsakes' names too); and the items that couldn't be made, with why."""
    from . import art, carried, icons, ravager, ravitems
    from .gff import read_gff, write_atomic
    from . import ravlog
    sequel = sequel._replace(scrolls=scroll_objects(sequel))
    with open(game_file(sl_dir, ravager.RESOURCE_FILE), "rb") as f:
        sl_resources = read_gff(f.read())
    with open(game_file(folder, ravager.RESOURCE_FILE), "rb") as f:
        sequel_names = ravlog.spell_table(f.read())[1]
    sequel = sequel._replace(spells=spell_map(sl_resources, sequel_names))

    def read(path):
        with open(path, "rb") as f:
            return read_gff(f.read())
    from . import itemtables
    sl_objects = read(game_file(sl_dir, "SEGOBJEX.GFF"))
    sl_objects.update(icons.new_chunks(sl_objects))
    loader_copy = os.path.join(dos_dir, icons.OBJECTS_FILE)  # (the Loader's copy for Shattered Lands:
    if look.found(loader_copy) is not None:  # its own objects too, Kalzith's scrolls, the tome, the new items)
        sl_objects.update(read(loader_copy))
    from . import greyscale  # (Grey's Scale +2 with or without that copy: its arms its own type, not the sequel's
    sl_objects.update(greyscale.object_chunks(sl_objects, {}))  # chain arm armour, loader_pairs, #1254)
    gpl = read(game_file(sl_dir, "GPLDATA.GFF"))
    sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
    table = ravager.mod_types_table(ravager.materialled_table(sequel.objects[ravager.TYPES_CHUNK]))
    pairs, typed = loader_pairs(sequel, sl_objects, sl_table, table)
    sequel = sequel._replace(counterparts=pairs)
    from . import areaitems  # (the Grey Isles layouts' own types and names, which the game's tables lack)
    made, area_names = areaitems.sl_made(dos_dir, sl_objects, sl_table)
    ravager.share_added(dos_dir, folder)
    kept = ravager.read_added(dos_dir, strict=True)  # (an unreadable one stops the transfer: rewritten, it would lose
    #   the items of every earlier transfer)
    sl_names = next(v for k, v in sorted(gpl.items()) if k[0] == "NAME")
    book = [n for n in kept.get(ravitems.CHANGED_CHUNK, b"").split(b"\n") if n]
    lost: List[int] = []
    save[("SAVE", ITEMS)] = carried.changed(_chunk(save, ITEMS), carried_places(save, sequel), sl_objects,
                                            ravitems.Names(sl_names, b"", area=area_names), book, lost)
    need = lacking(save, sequel)
    if any(("OJFF", obj) not in sl_objects for obj in need):
        sl_objects = {**made_objects(sl_dir, dos_dir), **sl_objects}
        made, area_names = areaitems.sl_made(dos_dir, sl_objects, sl_table)
    types = ravitems.type_map(typed, sl_objects, sequel.objects)
    area = ravitems.area_types(made, types, sl_table, table, area_names)
    names_text = kept.get(ravitems.NAMES_CHUNK, b"")
    # (an earlier transfer's object is used again only whole, its object, item record and picture: one
    # with a chunk missing is made anew, or the item would become a money bag or lose its picture, #995;
    # a stale one is made anew too)
    old_pairs = {sl: ravitems.own_object(sl) for sl, rec in need.items()
                 if all((kind, ravitems.own_object(sl) or -1) in kept for kind in ravitems.OBJECT_KINDS)
                 and not ravitems.stale(kept, ravitems.own_object(sl), rec, sl_table, table, area, area_names,
                                        types)}
    need = {sl: rec for sl, rec in need.items() if sl not in old_pairs}
    failed: List[Tuple[int, str]] = []
    pairs = dict(old_pairs)
    added = {k: v for k, v in kept.items() if k[0] in ravitems.OBJECT_KINDS}
    if need:
        sl_palette = next(art.palette_colours(v) for k, v in sorted(gpl.items()) if k[0] == "PAL " and len(v) >= 768)
        resources = read(game_file(folder, ravager.RESOURCE_FILE))
        regions = ravitems.region_palettes(folder)
        names = ravitems.Names(sl_names, resources[("TEXT", 1000)],
                               [n for n in names_text.split(b"\n") if n], area_names, _font(resources))
        numbers = [r.number for k, v in added.items() if k[0] == "RDFF" for r in dataitems.records(v)[0]]
        new_pairs, chunks, failed = ravitems.make(need, sl_objects, sequel.objects, types, names, sl_palette,
                                                  ravitems.stable_colours(resources, regions), table,
                                                  max(numbers + [ravitems.ITEM_NUMBER_FIRST - 1]) + 1, sl_table, area)
        pairs.update(new_pairs)
        added.update(chunks)
        out = dict(added)
        out[ravitems.NAMES_CHUNK] = b"".join(n + b"\n" for n in names.kept)
        if book:
            out[ravitems.CHANGED_CHUNK] = b"".join(n + b"\n" for n in book)
        write_atomic(ravitems_file(dos_dir), _gff_file(out))
        ravager.share_added(dos_dir, folder, must=True)  # (before the roster, whose items need them)
    objects = dict(sequel.objects)
    objects.update(added)
    failed += [(obj, NO_NUMBER) for obj in dict.fromkeys(lost)]
    return sequel._replace(counterparts={**sequel.counterparts, **pairs}, objects=objects), failed


def _gff_file(chunks: Chunks) -> bytes:
    """A GFF file holding CHUNKS (each type's listed one by one)."""
    types: Dict[str, List[int]] = {}
    for kind, cid in sorted(chunks):
        types.setdefault(kind, []).append(cid)
    data = bytearray(b"GFFI" + bytes(24))
    places = {}
    for key in sorted(chunks):
        places[key] = (len(data), len(chunks[key]))
        data += chunks[key]
    toc = bytearray(struct.pack("<IIH", 0, 0, len(types)))
    for kind, ids in types.items():
        toc += struct.pack("<4sI", kind.encode("latin1"), len(ids))
        for cid in ids:
            toc += struct.pack("<III", cid, *places[(kind, cid)])
    struct.pack_into("<II", data, 12, len(data), len(toc))
    return bytes(data + toc)


def same_named_in(save_path: str, folder: str) -> List[Tuple[str, int]]:
    """The characters of the sequel's roster in FOLDER that a transfer of SAVE_PATH's party would
    replace (same_named): each name and its place in the roster, to ask the player first. GffError where there's no
    room for the party even so (places). Only read: nothing is copied to the saves' own folder for it."""
    from .gff import read_gff
    with open(save_path, "rb") as f:
        save = read_gff(f.read())
    with open(ownsaves.roster(folder), "rb") as f:
        current = read_gff(f.read())
    places(save, current)
    return _named_alike(save, current)


def ravitems_file(dos_dir: str) -> str:
    from . import ravitems
    return ravitems.file_in(dos_dir)


def _held(folder: str) -> Dict[str, Set[int]]:
    """{a character of the sequel's roster in FOLDER, or a save there: the Loader's objects that its items are}. Only
    read. OSError or GffError where that can't be told."""
    from .gff import read_gff
    held: Dict[str, Set[int]] = {}
    for path in dict.fromkeys([ownsaves.roster(folder), *ravager.sheet_files(ownsaves.folder(folder, sure=True) or folder)]):
        with open(path, "rb") as f:
            data = f.read()
        try:
            chunks = read_gff(data)
        except (GffError, struct.error):
            if os.path.basename(path).upper() == ROSTER:
                raise
            continue  # (a save the game can't load either)
        for (kind, number), chunk in chunks.items():
            if kind == "CHAR":
                try:
                    records = dataitems.records(chunk)[0]
                except (ValueError, struct.error):
                    continue  # (nor a character that isn't whole)
                items = [r.data for r in records if r.kind == dataitems.ITEM and len(r.data) >= 2]
                who = (roster_name(chunks, number) or b"").decode("latin1") or f"character {number}"
            elif (kind, number) == ("SAVE", WOTR_ITEMS):
                items = [chunk[at:at + 2] for at in range(0, len(chunk) - 1, ITEM)]
                who = os.path.basename(path)
            else:
                continue
            own = {obj for obj in map(sl_object, items) if is_own(obj)}
            if own:
                held.setdefault(who, set()).update(own)
    return held


def without_items(folder: str, sl_dir: str, dos_dir: str) -> List[str]:
    """The characters of the sequel's roster in FOLDER, and its saves, that hold items an earlier transfer made, where
    no file with those items (ravitems.ADDED_FILE) that a transfer finds (ravager.share_added) has them. A new transfer
    would make a file without them, so the player is asked first. Only read. OSError or GffError where that can't be told."""
    from . import ravitems
    from .gff import read_gff
    known: Set[int] = set()
    for place in filter(None, dict.fromkeys((dos_dir, ownsaves.folder(folder, sure=True), folder))):
        data = ravager.added_bytes(ravitems_file(place))
        try:
            known |= {number for kind, number in ravitems.papers_moved(read_gff(data)) if kind == "OJFF"} if data else set()
        except (GffError, struct.error):
            pass  # (damaged: share_added tells of it)
    held = {who: own - known for who, own in _held(folder).items() if own - known}
    if not held:
        return []
    with tempfile.TemporaryDirectory() as made:  # (the Loader's own items for every game have such numbers too)
        copy = os.path.join(made, ravager.OBJECTS_FILE)
        try:
            ravager.write_objects(folder, copy, sl_dir=sl_dir)
        except (ravager.RavagerError, KeyError, ValueError) as e:
            raise GffError(f"the Loader's own items couldn't be made: {e}") from e
        with open(copy, "rb") as f:
            there = {number for kind, number in read_gff(f.read()) if kind == "OJFF"}
    return [who for who, own in held.items() if own - there]


def money_bags(folder: str, dos_dir: str, new_items: bool = True) -> Optional[str]:
    """What to tell the player at a start of the sequel in FOLDER where its copy of the objects, just made in DOS_DIR,
    lacks some that the roster or a save has: the game shows a money bag for each. None where it lacks none, or, without
    NEW_ITEMS (the player's switch), only those of the mod's own."""
    from . import ravgear, ravitems
    from .gff import read_gff
    try:
        held = _held(folder)
        if not held:
            return None
        with open(os.path.join(dos_dir, ravager.OBJECTS_COPY), "rb") as f:
            there = {number for kind, number in read_gff(f.read()) if kind == "OJFF"}
        if not new_items:
            there |= ravgear.picture_objects()
    except (OSError, GffError, struct.error):
        return None  # (told where the start needs them)
    who = [name for name, own in held.items() if own - there]
    return ("The game shows money bags in place of some items that a party brought from Shattered Lands, because "
            f"the file with those items is missing. These have them: {', '.join(who)}. If you have an older Loader "
            f"folder, copy {ravitems.ADDED_FILE} from its dos folder to {dos_dir} and start again.") if who else None


def _named_alike(save, current) -> List[Tuple[str, int]]:
    names = party_names(save)
    return [(names[m].decode("latin1"), p)
            for m, p in sorted(same_named(save, current).items(), key=lambda mp: mp[1])]


def kept_backup(path: str, data: bytes) -> None:
    """The roster DATA (at PATH) kept before a transfer changes it, whole or not at all: as PATH.BAK, or PATH.BAK-2 and
    on where an earlier transfer's is there. None is ever written over, nor made twice of the same bytes."""
    from .gff import flush_folder, write_new
    for n in itertools.count(1):
        backup = path + ".BAK" + (f"-{n}" if n > 1 else "")
        with contextlib.suppress(OSError), open(backup, "rb") as f:
            if f.read() == data:
                break
        try:
            write_new(backup, data)
            return
        except FileExistsError:
            continue
    flush_folder(os.path.dirname(path) or ".")  # (one of a try that failed may not be on the disk yet)


def take_party(save_path: str, folder: str, sl_dir: Optional[str] = None,
               dos_dir: Optional[str] = None, months: Optional[int] = None,
               rng=None, replace: bool = True,
               agreed: Optional[List[Tuple[str, int]]] = None,
               without: bool = False) -> Tuple[List[Moved], List[Tuple[int, str]]]:
    """The party of the Shattered Lands save SAVE_PATH written into the roster in the sequel's
    FOLDER (CHARSAVE.GFF, kept first: kept_backup). With SL_DIR (the
    Shattered Lands folder) and DOS_DIR (the mod's dos folder), the items the sequel lacks become the
    Loader's own objects (with_added) instead of money bags, and the party takes free places in the
    roster (places; REPLACE: a character of a member's name is replaced) instead of 32-35, its ages
    with it; with MONTHS (roll_gap: the age rule on) each member a year older with a chance of MONTHS
    in 12 (RNG). The save is only read. Nothing is written before every check has passed (the items of
    earlier transfers unreadable, too few places). What moved, and
    the items that couldn't be made (each SL object and why), are returned for the report. OSError while another
    Loader or its game has the sequel's saves (folderlock), or where the characters that would be replaced aren't the
    ones the player was asked about (AGREED: same_named_in's); GffError where the file with earlier transfers' items
    is gone (without_items), unless the player goes on WITHOUT it."""
    from . import areatest, folderlock, ownsaves
    saves = ownsaves.folder(folder, sure=True) or folder
    os.makedirs(saves, exist_ok=True)
    with folderlock.asked(saves, "a party's transfer"):  # (before roster_file: it may bring the roster there)
        for path in (os.path.join(saves, ownsaves.CHARACTERS), ownsaves.roster(folder)):  # (the one to be brought there too)
            areatest.leave_alone(path)
        lost = [] if without or not sl_dir or not dos_dir else without_items(folder, sl_dir, dos_dir)
        if lost:
            raise GffError(f"{ravitems_file(dos_dir)} doesn't have the items that an earlier transfer made for {', '.join(lost)}")
        return _take_party(save_path, folder, roster_file(folder), sl_dir, dos_dir, months, rng, replace, agreed)


def _take_party(save_path, folder, path, sl_dir, dos_dir, months, rng, replace, agreed):
    from . import icons, ownsaves
    from .gff import Changed, read_gff, write_save
    files = ownsaves.settled([save_path, path])  # (a game may be writing one at this moment)
    for file in (save_path, path):
        if file not in files:
            raise Changed(f"{file} is being changed by another program. Try again in a moment")
    save, data = read_gff(files[save_path][0]), files[path][0]
    sequel = load_sequel(folder)
    current = read_gff(data)  # (a roster the game can read, before anything is written)
    if agreed is not None and _named_alike(save, current) != agreed:
        raise OSError("its characters changed since you were asked: try again")
    place_of = years = numbers = None
    failed: List[Tuple[int, str]] = []
    if sl_dir and dos_dir:
        import random
        place_of = places(save, current, replace)  # (it may refuse: then nothing is kept either)
        numbers = numbers_for(current, place_of)
        kept_backup(path, data)
        save[("SAVE", ITEMS)] = own_picks(_chunk(save, ITEMS))
        sequel, failed = with_added(save, sequel, sl_dir, folder, dos_dir)
        if months:
            years = gap_years(party_names(save), months, rng or random.Random())
    new, moved = roster(save, sequel, place_of, years, numbers)
    kept_backup(path, data)
    write_save(path, icons.with_chunks(data, new), data)
    return moved, failed


def report(moved: List[Moved], months: Optional[int] = None) -> str:
    """Who went across and what each item became, a line each (MONTHS: the gap between the games)."""
    lines = [f"{months} months have passed since Shattered Lands."] if months else []
    for m in moved:
        bags = sum(1 for _, new in m.items if new == MONEY_BAG)
        own = sum(1 for _, new in m.items if is_own(new))
        lines.append(f"{m.name} (roster place {m.place}): {len(m.items)} items, {bags} of them a money bag"
                     + (f", {own} the Loader's own" if own else "") + (f"; {m.ceramics} ceramic pieces" if m.ceramics else "") + (f"; age: {m.age}" if m.age else ""))
        for old, new in m.items:
            note = (" (a money bag)" if new == MONEY_BAG else " (the Loader's)" if is_own(new)
                    else " (left behind: a spell made it)" if new == LEFT else "")
            lines.append(f"  object {old} -> {new}{note}")
    return "\n".join(lines)


def player_report(moved: List[Moved], months: Optional[int], failed: List[Tuple[int, str]],
                  item_name: Callable[[int], str]) -> str:
    """The report the Loader shows after a transfer: the months, each member's age (and that it is dead),
    and its items by name, what came across as the sequel's own, as the Loader's, left behind or a
    money bag (ITEM_NAME: an SL name entry's text)."""
    lines = [f"{months} months have passed since Shattered Lands." if months else "",
             "From now on, start Wake of the Ravager only from the Loader. The Loader keeps a copy of Wake's "
             "files with your party's items in it. It also makes each character's sheet bigger, so that their weapon "
             "specs and weapon expertise fit in it. If you then start Wake without the Loader, the items show as "
             "money bags, and it can't read the list of characters or the saves. To undo this, run python -m "
             "dsloader.ravager narrow FOLDER. The sheets get their original size back, and the characters lose "
             "their weapon specs and weapon expertise.", ""]
    why = dict(failed)
    total = sum(m.ceramics for m in moved)
    if total:
        lines[-1:-1] = ["", f"The party's {total:,} ceramic pieces come along. Each member brings a share when they "
                            "join a new game's party. That money replaces the 5,000 a new game starts with. (This "
                            "needs the Loader and its dice log.)"]
    for m in moved:
        lines.append(f"{m.name}: add them with ADD, under CREATE CHARACTERS"
                     + ("; dead" if m.dead else "")
                     + (f"; {m.ceramics:,} ceramic pieces" if m.ceramics else "")
                     + (f"; {m.age}" if m.age else "")
                     + (f"; XP {m.xp_held[1]:,} (the save had {m.xp_held[0]:,}, Shattered Lands' cap)"
                        if m.xp_held else ""))
        kinds: Dict[str, List[str]] = {}
        for old, new in m.items:
            name = item_name((m.named or {}).get(old, 0)) or f"object {old}"
            kind = ("left behind (a spell made it, and the spell is over)" if new == LEFT
                    else f"a money bag ({why.get(old, 'no object for it')})" if new == MONEY_BAG
                    else f"made for Wake by the Loader, with a plain name ({why[old]})" if is_own(new) and old in why
                    else "made for Wake by the Loader" if is_own(new)
                    else f"replaced by the same plain item from Wake ({why[old]})" if old in why
                    else "items that Wake has too")
            kinds.setdefault(kind, []).append(name)
        for kind, names in kinds.items():
            counted = {n: names.count(n) for n in names}
            lines.append(f"  {kind}: " + ", ".join(n if k == 1 else f"{n} ({k})" for n, k in counted.items()))
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def transfer(save_path: str, folder: str, sl_dir: str, dos_dir: str, rng=None, replace: bool = True,
             agreed: Optional[List[Tuple[str, int]]] = None, without: bool = False) -> str:
    """The Loader's button: the party of SAVE_PATH into the sequel in FOLDER, the Loader's way (its
    items made, free roster places or, with REPLACE, the places of characters of the members' names,
    the months rolled and the ages with them), and the report. Everything the report needs is read
    before the roster is written: an error raised here means nothing was taken across (a retry would
    roll the months and the ages again)."""
    import random
    from . import ravitems
    from .gff import read_gff
    rng = rng or random.Random()
    with open(game_file(sl_dir, "GPLDATA.GFF"), "rb") as f:
        gpl = read_gff(f.read())
    from . import areaitems
    names = ravitems.Names(next(v for k, v in sorted(gpl.items()) if k[0] == "NAME"), b"",
                           area=areaitems.sl_made(dos_dir, {}, b"")[1])  # (the report's names of the Isles' items)
    months = roll_gap(rng)
    moved, failed = take_party(save_path, folder, sl_dir, dos_dir, months, rng, replace, agreed, without)
    return player_report(moved, months, failed, lambda e: names.sl_name(e).decode("latin1"))


if __name__ == "__main__":
    import sys
    if len(sys.argv) not in (3, 5, 6):
        sys.exit("usage: python -m dsloader.ravtransfer SAVEnn.SAV RAVAGER_FOLDER [SL_FOLDER DOS_FOLDER [MONTHS]]")
    gap = int(sys.argv[5]) if len(sys.argv) == 6 else None
    moved, failed = take_party(*sys.argv[1:5], months=gap)
    print(report(moved, gap))
    for obj, why in failed:
        print(f"object {obj}: {why}")


def dead_again(gd) -> List[str]:
    """The party's Animated members made Dead, their lines for the log: those who crossed dead before STATUS, or by
    CHARTRAN. The sequel gives an Animated member no turn in a fight, leaves them standing where they are and refuses
    them Raise Dead ("Cannot raise"). Nobody else is Animated: neither game's program nor the sequel's scripts ever
    write that status (2026-12-27). A cure had raised some one's hit points past 0, where the dead have none."""
    out = []
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or rec[CREATURE_STATUS] != ANIMATED:
            continue
        at = game.far_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + member * game.CREATURE_SIZE
        if struct.unpack_from("<h", rec)[0] > 0:
            gd.guest.write(at, b"\0\0")
        gd.guest.write(at + CREATURE_STATUS, bytes((DEAD,)))
        name = gd.creature_name(member)
        out.append(f"{name} came from Shattered Lands dead, but was listed as Animated. {name}'s status is Dead now, so Raise Dead works.")
    return out
