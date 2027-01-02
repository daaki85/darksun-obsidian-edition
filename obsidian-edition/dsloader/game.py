"""Where Shattered Lands (GOG release, DSUN.EXE) keeps things in memory.

The game is a 16-bit Borland C++ program. Its data segment (DS) starts with
Borland's copyright string at DS:0004, which makes DS easy to find; the
creature and character-sheet tables are reached through far pointers in DS.

Other data lives in segments at fixed distances from the load segment (DS -
0x4356). The game's overlaid code names these segments with different
numbers; the real ones are given here.
"""

import re
import string
import struct
from typing import Callable, Collection, Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import acidbreath, bookpowers
from .guestmem import GuestMemory

CONVENTIONAL_AND_UPPER = 0x110000  # real-mode programs live below this

BORLAND_SIG = b"Borland C++ - Copyright 1991 Borland Intl."
BORLAND_SIG_OFFSET = 4  # the string's offset in DS
DGROUP = 0x4356  # DS relative to the load segment

CREATURES_PTR = 0x1665  # DS offset of a far pointer to the creature table
SHEETS_PTR = 0x1661  # DS offset of a far pointer to the character sheet table
ITEMS_PTR = 0x165D  # far pointer to the item table (21-byte records)
ITEM_TYPES_PTR = 0x1669  # far pointer to the item type table (20-byte records)
ITEM_NAMES_PTR = 0x166D  # far pointer to the item names (GPLDATA's NAME list, 25 bytes each)
DEX_AC = 0x07F6  # DS: AC adjustment for each DEX score (bytes)
DEX_INITIATIVE = 0x07DC  # DS: initiative adjustment for each DEX score (bytes)
DIFFICULTY = 0x11AE  # DS word: game difficulty (monsters get difficulty-1 to hit)
EFFECT_COUNT = 0x1E24  # DS word: number of active effects
SPELL_NAMES = 0x254E  # DS offset of the NUL-separated spell and psionic names
SPELL_NAMES_END = 0x2F00

CREATURE_SIZE = 0x3A
THINGS = 520  # the game's things (map entries; a fight's combatants are among them)
SHEET_SIZE = 0x47
ITEM_SIZE = 0x15
ITEM_TYPE_SIZE = 0x14
CREATURE_SHEET_INDEX = 0x04
CREATURE_OBJECT = 0x06  # word: the creature's object, negated (the game's scripts move people by it)
CREATURE_PSP = 0x02  # word: PSP now
CREATURE_THAC0 = 0x1F
CREATURE_SIDE = 0x1D  # creatures on the same side share this value
SIDE_FOES = 2
CREATURE_ABILITIES = 0x22
CREATURE_NAME = 0x28
# +1Ch: the character's condition, as the party screen shows it (the game shows the most
# important active effect instead of "Okay")
CREATURE_STATUS = 0x1C
OUT_COLD = 3
STATUS_NAMES = {0: "New", 1: "Okay", 2: "Stunned", 3: "Out Cold", 4: "Dying", 5: "Dead", 6: "Animated",
                7: "Petrified", 8: "Gone"}
SCENERY = "something in the way"  # (what a blow meets that is no creature and no item: the arena's bone fence)
PARTY_SIZE = 4  # the party are the first creatures in the table

# Segments relative to the load segment
COMBATANTS_SEG, COMBATANTS_OFF = 0x3972, 0xC36  # 3 bytes per combatant: kind (2 = creature), creature index
# The same table holds every object the game tracks ("things": kind 1 an item, 2 a creature).
# A creature's items: three lists, each starting at an object number in the creature's record;
# each item names the next by item number (9999 ends the list). An item's slot is where it is
# worn (the game's own slot names, in this order), 255 if only carried.
THING_ITEM = 1
CREATURE_ITEM_LISTS = (0x08, 0x0A, 0x0C)  # (+0Ch: where the game puts items handed to a character)
ITEM_NEXT, ITEM_SLOT, ITEM_TYPE, ITEM_NAME, ITEM_PLUS = 0x04, 0x11, 0x0A, 0x12, 0x14
ITEM_POWER = 0x0F  # an item's magical power (0: none; the game's weapon breaking and acid read it)
POWER_BYTES = 1  # ... its size (the sequel's a word: its spells and powers past 255; ravlog's layout)


def item_power(rec: bytes) -> int:
    """An item record's magical power (0: none), the byte or the sequel's word (POWER_BYTES)."""
    return int.from_bytes(rec[ITEM_POWER:ITEM_POWER + POWER_BYTES], "little")


NO_ITEM = 9999
# (as the inventory screen shows them: a ring on each hand, 4 and 11; the cloak 12, the feet 13)
EQUIP_SLOTS = ("arm", "ammo", "missile", "right hand", "finger", "waist", "legs", "head", "neck", "chest",
               "left hand", "finger", "cloak", "foot")
LIGHT_CLASS = 13  # Stock equipment classes occupy 0 through 12.
LIGHT_SLOT = 55  # APFM 11271 less 11216. The pack and the other inventory controls retain their codes.


def worn_slot_name(slot: int) -> Optional[str]:
    if slot == LIGHT_SLOT:
        return "lantern"
    return EQUIP_SLOTS[slot] if 0 <= slot < len(EQUIP_SLOTS) else None


FINGERS = tuple(n for n, s in enumerate(EQUIP_SLOTS) if s == "finger")
FINGER = FINGERS[0]
FOOT = EQUIP_SLOTS.index("foot")
CLOAK_SLOT = EQUIP_SLOTS.index("cloak")
# armour, as RULE_PROTECTION weighs it: a piece worn on the arms, legs, head or chest that counts
# for AC (its type's +0Fh bit 80h); a shield, a type whose flags word (+00h) has bit 4 (the
# flag the game's AC routine reads for one), held in a hand
ARMOUR_SLOTS = tuple(EQUIP_SLOTS.index(s) for s in ("arm", "legs", "head", "chest"))
TYPE_SHIELD = 4
# The plain "Ring" item type. With the dice log's patched game, a worn one's plus betters AC
# and saving throws (DSCLOG's PROBE_RING_AC and PROBE_RING_SAVE); the game has no such ring of
# its own, and the Loader can put a Ring +1 in the arena (ring.py).
RING_TYPE = 102
# Item types of the Loader's own, which DSCLOG adds after the game's 115 (npcitems.py): a
# metal short sword, and a cloak of protection, whose plus counts for AC and, worn (CLOAK),
# on saves as a ring's does
GAME_TYPES = 115
SHORT_SWORD_TYPE, CLOAK_TYPE, BONE_HELM_TYPE = GAME_TYPES, GAME_TYPES + 1, GAME_TYPES + 2
# the helms' item types (DSCLOG's HELM_LEATHER, HELM_METAL, HELM_OTHER, HELM_BONE): their AC is DSCLOG's
# (1 with RULE_HELMS, else 0), written into the type's record only once the AC routine first counts one
HELM_TYPES = (5, 89, 109, BONE_HELM_TYPE)
BONE_SHORT_SWORD_TYPE, BONE_AXE_TYPE = GAME_TYPES + 3, GAME_TYPES + 4  # (a new warrior's, weaponchoice.py)
OBSIDIAN_SHORT_SWORD_TYPE, OBSIDIAN_AXE_TYPE = GAME_TYPES + 5, GAME_TYPES + 6
METAL_SHORT_SWORD_TYPE = GAME_TYPES + 7  # a plain one (Kurzak's type is his alone: Shadowseeker)
BRACERS_TYPE = GAME_TYPES + 8  # bracers of defense: worn on the arms, their plus counting for AC
# metal versions of the game's plain weapons that have none (worldgear.py)
METAL_DAGGER_TYPE, METAL_MACE_TYPE, METAL_GREAT_AXE_TYPE = GAME_TYPES + 9, GAME_TYPES + 10, GAME_TYPES + 11
METAL_PICK_TYPE, METAL_POLEARM_TYPE = GAME_TYPES + 12, GAME_TYPES + 13
CIRCLET_TYPE, CROWN_TYPE = GAME_TYPES + 14, GAME_TYPES + 15  # worn on the head, not armour (worldgear.py)
# plate mail's chest, arm and leg armour (worldgear.py's Warden's Plate): AC 3, 2, 2
PLATE_CHEST_TYPE, PLATE_ARMS_TYPE, PLATE_LEGS_TYPE = GAME_TYPES + 16, GAME_TYPES + 17, GAME_TYPES + 18
# the Cloak and Boots of Elvenkind (worldgear.py; their stealth: stealth.py)
ELVEN_CLOAK_TYPE, ELVEN_BOOTS_TYPE = GAME_TYPES + 19, GAME_TYPES + 20
AIR_DAGGER_TYPE = GAME_TYPES + 21  # a metal dagger air clerics may use (worldgear.py's Galefang)
BONE_GREAT_AXE_TYPE, OBSIDIAN_GREAT_AXE_TYPE = GAME_TYPES + 22, GAME_TYPES + 23  # (a new warrior's, weaponchoice.py)
BONE_DAGGER_TYPE = GAME_TYPES + 24  # (a water cleric's dagger: weaponchoice.py)
ROBE_TYPE = GAME_TYPES + 25  # the robes (robes.py): worn on the chest, not armour
METAL_SHIELD_TYPE = GAME_TYPES + 26  # a metal shield (worldgear.py's Ironbulwark): the game has none
# the Girdle of Back Defense, the Golden Girdle of Urnst and the Amulet of Magic Resistance (worldgear.py)
BACK_GIRDLE_TYPE, URNST_GIRDLE_TYPE, MR_AMULET_TYPE = GAME_TYPES + 27, GAME_TYPES + 28, GAME_TYPES + 29
# the Boots of Speed (worldgear.py): in a fight, movement doubled and AC 2 better (DSCLOG's BOOTS_MOVE, BOOTS_AC)
SPEED_BOOTS_TYPE = GAME_TYPES + 30
# metal cahulaks (the champions' mul's): the game's Cahulaks (21), of metal (DSCLOG's METAL_CAHULAKS)
METAL_CAHULAKS_TYPE = GAME_TYPES + 31
# obsidian cahulaks (an earth or fire cleric-warrior's start, weaponchoice.py; air clerics may use any
# cahulaks): the game's Cahulaks (21),
# of obsidian, the fire cleric's bit added (DSCLOG's OBSIDIAN_CAHULAKS)
OBSIDIAN_CAHULAKS_TYPE = GAME_TYPES + 32
# Wake of the Ravager's weapon kinds the game has none of (DSCLOG's EXTRA_TYPES' 34th to 39th): a two-handed
# sword, a lotulis, a double spear, a trikal, a javelin and darts (not the net: no damage, so no weapon spec; the user's call, 2026-11-23)
TWOHAND_SWORD_TYPE, LOTULIS_TYPE, DOUBLE_SPEAR_TYPE = GAME_TYPES + 33, GAME_TYPES + 34, GAME_TYPES + 35
TRIKAL_TYPE, JAVELIN_TYPE, DARTS_TYPE = GAME_TYPES + 36, GAME_TYPES + 37, GAME_TYPES + 38
# ... metal ones of three (the user's, 2026-11-25): a two-handed sword, a lotulis and a javelin
METAL_TWOHAND_SWORD_TYPE, METAL_LOTULIS_TYPE, METAL_JAVELIN_TYPE = GAME_TYPES + 39, GAME_TYPES + 40, GAME_TYPES + 41
# ... an obsidian lotulis for fire clerics and a bone great sword for water clerics (the user's, 2026-11-25)
OBSIDIAN_LOTULIS_TYPE, BONE_GREAT_SWORD_TYPE = GAME_TYPES + 42, GAME_TYPES + 43
# ... the Chitinward, the thri-kreen's own armour (worldgear.py's CHITINWARD; DSCLOG's KREEN_RACE): chitin plates
# bound to a kreen's shell on its chest, arms and legs, worn by a thri-kreen alone and not armour to the class
# rules (a druid kreen wears it); AC 1, 0 and 0 with the plus on top
KREEN_CHEST_TYPE, KREEN_ARMS_TYPE, KREEN_LEGS_TYPE = GAME_TYPES + 44, GAME_TYPES + 45, GAME_TYPES + 46
TORCH_TYPE, LANTERN_TYPE = GAME_TYPES + 47, GAME_TYPES + 48
MOONLIGHT_TYPE = GAME_TYPES + 49  # (moonlight.py's obsidian long sword; the helpers' MOON_SWORD)
KREEN_TYPES = (KREEN_CHEST_TYPE, KREEN_ARMS_TYPE, KREEN_LEGS_TYPE)
# ... and the sequel's type each is for a party carried across: five plain ones the sequel's own (its OBJEX's),
# the darts (wood; the sequel's are of stone or of none) and the metal, obsidian and bone ones the mod's own
# there (ravager.mod_type: 102 + their number less 115), so their material, and the clerics' spheres that go
# by it, come across with them (2026-11-27)
RAVAGER_TYPES = {TWOHAND_SWORD_TYPE: 101, LOTULIS_TYPE: 61, DOUBLE_SPEAR_TYPE: 39, TRIKAL_TYPE: 100,
                 JAVELIN_TYPE: 59, DARTS_TYPE: 140, METAL_TWOHAND_SWORD_TYPE: 141, METAL_LOTULIS_TYPE: 142,
                 METAL_JAVELIN_TYPE: 143, OBSIDIAN_LOTULIS_TYPE: 144, BONE_GREAT_SWORD_TYPE: 145}
SPEED_AC = 2
# A missile attack's least, in halves (one a round): the games' shots are (halves + 1 in an odd round) / 2,
# so the sequel's darts, nets and throwing daggers (half a shot a round) threw nothing in an even round and
# the turn went for it; DSCLOG's MISSILE_LEAST makes it one a round in both games (the user's choice, 2026-11-30)
MISSILE_LEAST = 2
GYTHKA_TYPE = 0x2C  # the game's gythka ("2 handed Bone Gythka")
# The Loader's rule changes (DSCLOG's RULES): helms count AC 1; AD&D's two-weapon penalties;
# spells saved against with the spell save; no doubled d20
RULE_HELMS, RULE_TWO_WEAPONS, RULE_NO_DOUBLE = 1, 4, 16
# one switch, Saving throws against spells (the setting "spell_save"): the spell save and no doubled d20
# (bit 8, the spell save's own once, which only the Loader acts on, free)
RULE_SPELL_SAVE = RULE_NO_DOUBLE
# The staff sling's shot a stinkpot (AD&D's Arms and Equipment Guide): 1d3 crushing against any size
# (the game's 1d4: DSCLOG's STINK_SIDES keeps type 0's dice), and a hit makes the target, unless
# undead or immune to poison, save against poison (the game's save, as against a monster's poisoned
# hit) or be Nauseated (STINK_EFFECT: -2 to hit) for 1d3+1 rounds (DSCLOG's RULES bit 2, once boots'
# movement, unused and free again: the stinkpots are the Weapon traits switch's, RULE_CAHULAKS: STINKPOTS)
STAFF_SLING_TYPE, STINK_DICE, SLING_DICE = 0, (1, 3), (1, 4)
STINK_EFFECT, STINK_TO_HIT_MOD, STINK_SAVE_POWER = 75, -2, 176  # (_MOD signed, as added: DSCLOG's STINK_TO_HIT is the 2 taken off)
RULE_NEW_SPELLS = 32  # the new wizard spells (NEW_SPELLS)
RULE_STEALTH = 64  # a thief hiding in shadows and moving silently backstabs (stealth.py)
RULE_LEVEL_10 = 128  # an XP cap (XP_CAP, shared out) in place of the game's level cap of 9
XP_CAP = 749_999  # DSCLOG's XP_CAP: the XP a character may gather (xp_share), and so its levels
RULE_THIEF_TABLE = 256  # thief skills from AD&D's table and Dark Sun's DEX adjustments
RULE_HALF_GIANT = 512  # half-giants wield two-handed weapons in one hand
# AD&D's rings and cloaks of protection: of two rings only the better counts, and a ring betters
# AC only without magical armour; a cloak counts only without magical armour, metal armour or a
# shield (DSCLOG's PROBE_RING_AC and RING_PLUS)
RULE_PROTECTION = 1024
# Items saving against acid (DSCLOG's PROBE_ITEM_*): a weapon or armour the game's acid or
# corroding touch would destroy needs the easier of the game's number and AD&D's save for
# its material (ACID_SAVES), less its plus and 1 more for a magical power
RULE_ITEM_SAVES = 2048
# Weapon specialization (specialize.py; DSCLOG's PROBE_ATTACKS): the kinds a warrior chose, kind + 1
# each in the sheet's SPEC_SLOTS bytes (spec_kinds), set the attacks a round
RULE_SPECIALIZE = 4096
RULE_RESTRICT = 8192  # class restrictions on armour, shields and weapons (restrict.py)
RULE_MULTI_HP = 16384  # multiclass hit points as in AD&D: each level's die and CON's bonus shared
RULE_HP_BEST = 32768  # a hit die rolled twice, the better kept (DSCLOG's PROBE_HP_BEST)
RULE_KITS = 65536  # kits for characters of one class (kitpages.py; DSCLOG's second rules word)
# a ranger's spells' durations and damage at its level less 7, as the spell levels it may cast are
# (the game takes the whole level: DSCLOG's PROBE_RANGER_LEVEL, kits.spell_class_level)
RULE_RANGER_CAST = 131072
# INT's chance to learn a scroll's spell and the most spells a level a preserver may know
# (intlearn.py; DSCLOG's INT_LEARN)
RULE_INT_LEARN = 262144
# AD&D's class tables (tables.py; DSCLOG's RULE_HI_TABLES): the XP each class needs, priests'
# THAC0, and clerics', druids' and preservers' spell slots by level
RULE_ADND_TABLES = 524288
RULE_CHA_PRICES = 1048576
# creation's scores and hit points as rolled (DSCLOG's RULE_HI_ROLLED, RL_*): a score raised only while
# the six add up to no more than the die gave, the hit points not changed by a click
RULE_ROLLED = 2097152
# magical items sold to a merchant kept in its pack, to buy back (buyback.py; DSCLOG's SELL_KEEP, under RULE_HI_CHA_PRICES)
RULE_BUYBACK = RULE_CHA_PRICES  # (one switch, Shops as in AD&D: the setting "cha_prices")
# The way between two areas takes hours of the game's clock (DSCLOG's RULE_HI_TRAVEL, TRIP_FAR and its ROADS)
RULE_TRAVEL = 4194304
# a backstab multiplies the weapon's dice only, STR and the rest added after (the PHB; DSCLOG's
# STAB_TIMES and STAB_FIRST, under RULE_THIEF_TABLE); else the game's, the whole damage multiplied
RULE_BACKSTAB = RULE_THIEF_TABLE  # (one switch, Thieves as in AD&D: the setting "thief_table"; 8388608 free)
# ages from Dark Sun's tables, their categories' changes to the scores and death at the most a race
# lives (aging.py), and Haste's magical aging: a system shock roll and a year (DSCLOG's RULE_HI_AGING)
RULE_AGING = 16777216
# Enlarge multiplies the weapon's dice only, rounded up, STR and the rest added after (the PHB's
# Enlarge makes the weapon bigger; DSCLOG's RULE_HI_ENLARGE, ENL_SITE); else the game's, the whole
# melee damage multiplied
RULE_ENLARGE = 33554432
# CON as in AD&D: regeneration from CON 20 at the PHB's rates (one hit point an hour at 20 to one
# every 10 minutes at 25; the game's every 5 minutes at any), and no CON adjustment to a dwarf's or
# a halfling's paralysis/poison/death save, only its racial bonus (DSCLOG's RULE_HI_CON)
RULE_CON = 67108864
# Dual-classing as the manual has it: DUAL from 3rd level in the current class (the game's 2nd), and
# every prime requisite the manual gives a class checked (tracker.PRIME_REQUISITES), the old class's at
# 15 or more, the new one's at 17 or more (the game checks one a class: a ranger, druid or psionicist
# on WIS alone); DSCLOG's RULE_HI_DUAL, DUAL_LEVEL, DUAL_PRIMES
RULE_DUAL_CLASS = 134217728
DUAL_LEVEL_GAME, DUAL_LEVEL_RULE, DUAL_OLD_LEAST, DUAL_NEW_LEAST = 2, 3, 15, 17
# Resting heals by spells and natural healing: before a rest (mode 0, a fire ring's) each priest who can
# cast spends its slots left on the party (Neutralize Poison on the Poisoned, Cure Blindness on the
# Blind, Cure Disease without a cleric or druid of 5th level, then Cure Light, Serious and Critical
# Wounds and Heal on the most wounded), and psionicists their Cell Adjustment (the Diseased, then the
# wounded); then each member gets REST_NATURAL hit points plus CON's bonus (a warrior's, else at most
# +2), not all of them (DSCLOG's RULE_HI_REST, REST_PRE, REST_HP)
RULE_REST = 268435456
# Cahulaks as Dark Sun's rules have them: a pair of heads, one in each hand, under the two-weapon
# rule (the off head's one more attack a round; -2 the main head's, -4 the off head's, DEX's
# reaction adjustment added, no better than 0), and a hit that tangles a man-sized or smaller
# target failing a save against petrification (it loses its next turn; cahulaks.py's list of the
# too big). DSCLOG's RULE_HI_CAHULAKS, CAHULAKS
RULE_CAHULAKS = 536870912
RULE_STINKPOTS = RULE_WEAPON_TRAITS = RULE_CAHULAKS  # (one switch, "Weapon traits": the cahulaks', the stinkpots, the hook)
CAHULAKS_TYPE = 21
# Creature size as in AD&D (sizes.py): a large target takes AD&D's large weapon dice, and Hold Person,
# Charm Person and Charm Person or Mammal (a person) don't take on it; an Enlarged creature counts as
# large (DSCLOG's RULE_HI_SIZE, SIZE)
RULE_SIZE = 1073741824
# AD&D's held target (the 2nd edition PHB's Table 51): a blow on a Paralyzed or Out Cold creature hits
# automatically and does normal damage, where the game rolls the d20 and doubles it (DSCLOG's
# RULE_HI_HELD, HELD)
RULE_HELD = 2147483648
CAHULAKS_TYPES = frozenset((CAHULAKS_TYPE, GAME_TYPES + 31, GAME_TYPES + 32))  # (bone, metal and obsidian)
REST_NATURAL = 3
SPEC_SLOTS, SPEC_COUNT = 0x14, 4
# The sheet's +14h to +17h (the game never reads or writes them): the four weapon specs, kind + 1
# each (0 none). Up to 2.12, a byte each; in 2.13 packed (SPEC_PACKED, +16h's top bit), 5 bits each
# in +14h to +16h, and +17h the character's age (SHEET_AGE: years past its race's base starting age,
# plus 1; 0 not yet given; aging.py); now (SPEC_V2 too) the four a number base 17 in bits 0-16 (17
# values each: four in 17 bits, not 20), the starting age's roll in bits 17-21 (Table 7's dice less
# their count; ROLL_UNKNOWN: none kept, a character from before), +17h the age. A sheet keeps its
# layout until something is written to it (all read alike: spec_kinds; DSCLOG's SPEC_GET). With 22
# kinds (23 values: four base 23 take 19 bits, and the roll 5 more of the 22 there are) a sheet written
# now is V3: bits 0-16 V3_BASE (17^4, past every V2 number) and then the first spec (0 to 22: the one
# picked first, which a Battle Mage's kit and the starting weapon go by) times REST_SETS, plus the
# rank of the others as a set (spec_rank: up to three of the 22, no kind twice, 1,794 sets); the roll
# and age as V2's. Its specs read back the first, the others ascending, then the empty slots.
SPEC_PACKED, SPEC_V2, SPEC_BITS, SHEET_AGE = 0x80, 0x40, 5, 0x17
SPEC_KINDS_MASK, ROLL_SHIFT, ROLL_UNKNOWN = 0x1FFFF, 17, 31
# Wake of the Ravager (ravlog's layout) keeps the age alone in a byte of its own (SHEET_AGE there: a
# byte the sequel's program never reads or writes), and the specs and the roll (+14h..+16h's three
# bytes, as here) in the three the Loader's copy adds to its sheet (SPEC_SLOTS there, +42h: ravager's
# SHEET_SIZE); the fourth (+17h here) is not the age there (respecced writes three)
AGE_PLAIN = False
# ... and four more slots past SL's levels (a gladiator's 5th to 8th weapon specs, at 13th, 17th, 21st and
# 25th level: the owner's 2026-11-26) in the sequel's +45h..+47h, 5 bits a slot, kind + 1 (SPEC_MORE there,
# ravlog's layout; DSCLOG2's SPEC_GET_MORE); 0 here: Shattered Lands' sheet has no room and its cap stops a
# gladiator at 10th
SPEC_MORE, SPEC_MORE_COUNT = 0, 4
KIND_COUNT, V3_BASE = 22, 17 ** 4
REST_OFFSETS = (0, 1, 1 + 22, 1 + 22 + 231)  # (the sets of 0, 1, 2 and 3 of the 22 kinds before each size)
REST_SETS = 1 + 22 + 231 + 1540


def spec_order(kinds: Sequence[int]) -> List[int]:
    """KINDS (+ 1 each, 0 none) as a V3 sheet keeps them: the first picked, the others ascending, a
    kind twice once, none and no such kind left out (DSCLOG's SPEC_REPACK)."""
    seen: List[int] = []
    for k in list(kinds)[:SPEC_COUNT]:
        if 0 < k <= KIND_COUNT and k not in seen:
            seen.append(k)
    return seen[:1] + sorted(seen[1:])


def spec_rank(kinds: Sequence[int]) -> int:
    """V3's number for KINDS (less V3_BASE): the first times REST_SETS, plus the others' rank as a set
    (the sets of fewer first; within a size the combinatorial number of the kinds, less 1, ascending)."""
    from math import comb
    order = spec_order(kinds)
    if not order:
        return 0
    rest = [k - 1 for k in order[1:]]
    return order[0] * REST_SETS + REST_OFFSETS[len(rest)] + sum(comb(c, i + 1) for i, c in enumerate(rest))


def spec_unrank(rank: int) -> bytes:
    """The four specs of V3's RANK: the first, the others ascending, then the empty slots (SPEC_UNPACK)."""
    from math import comb
    first, rest_rank = divmod(rank, REST_SETS)
    size = max(n for n, offset in enumerate(REST_OFFSETS) if rest_rank >= offset)
    rest_rank -= REST_OFFSETS[size]
    rest = []
    for i in range(size - 1, -1, -1):
        c = KIND_COUNT - 1
        while comb(c, i + 1) > rest_rank:
            c -= 1
        rest_rank -= comb(c, i + 1)
        rest.append(c + 1)
    kinds = ([first] if first else []) + rest[::-1]
    return bytes(kinds + [0] * (SPEC_COUNT - len(kinds)))


def spec_packed(sheet: bytes) -> bool:
    """The sheet's weapon specs packed (+16h's top bit), +17h its age."""
    return len(sheet) > SPEC_SLOTS + 2 and bool(sheet[SPEC_SLOTS + 2] & SPEC_PACKED)


def spec_v2(sheet: bytes) -> bool:
    """The packed specs base 17, with the starting roll beside them (SPEC_V2)."""
    return spec_packed(sheet) and bool(sheet[SPEC_SLOTS + 2] & SPEC_V2)


def specs_of(raw: bytes) -> Tuple[bytes, Optional[int]]:
    """The four weapon specs (kind + 1 each, 0 none) and the starting age's roll (None: none kept) in
    RAW, the four bytes at SPEC_SLOTS in any of its layouts (unpacked: the specs a byte each, no roll).
    Read by no name a layout rebinds: the party transfer reads a Shattered Lands sheet with the
    sequel's attached."""
    raw = bytes(raw[:SPEC_COUNT]).ljust(SPEC_COUNT, b"\0")
    if not raw[2] & SPEC_PACKED:
        return raw, None
    value = int.from_bytes(raw[:3], "little")
    if not raw[2] & SPEC_V2:
        return bytes((value >> SPEC_BITS * i) & 0x1F for i in range(SPEC_COUNT)), None
    roll = value >> ROLL_SHIFT & 0x1F
    kinds = value & SPEC_KINDS_MASK
    specs = (spec_unrank(kinds - V3_BASE) if kinds >= V3_BASE
             else bytes(kinds // 17 ** i % 17 for i in range(SPEC_COUNT)))
    return specs, None if roll == ROLL_UNKNOWN else roll


def spec_kinds(sheet: bytes) -> bytes:
    """The four weapon specs chosen, kind + 1 each (0 none), from any layout; in the sequel
    (AGE_PLAIN) only from the packed bytes (a sheet of its own has 0 there, the Loader's widening),
    and then SPEC_MORE's four after them (spec_more: eight in all)."""
    if AGE_PLAIN and not spec_packed(sheet):
        return bytes(SPEC_COUNT + (SPEC_MORE_COUNT if SPEC_MORE else 0))
    return specs_of(sheet[SPEC_SLOTS:SPEC_SLOTS + SPEC_COUNT])[0] + spec_more(sheet)


def spec_more(sheet: bytes) -> bytes:
    """The sequel's four more weapon specs (SPEC_MORE: slots 4 to 7, 5 bits each, kind + 1, 0 none);
    nothing where the layout has none (Shattered Lands')."""
    if not SPEC_MORE:
        return b""
    value = int.from_bytes(bytes(sheet[SPEC_MORE:SPEC_MORE + 3]).ljust(3, b"\0"), "little")
    return bytes((value >> SPEC_BITS * i) & 0x1F for i in range(SPEC_MORE_COUNT))


def with_spec_more(sheet: bytes, slot: int, kind: int) -> bytes:
    """SHEET with KIND (+ 1; 0 none) in SPEC_MORE's slot SLOT (4 to 7: DSCLOG2's SPEC_SET_MORE)."""
    value = int.from_bytes(sheet[SPEC_MORE:SPEC_MORE + 3], "little")
    shift = SPEC_BITS * (slot - SPEC_COUNT)
    value = value & ~(0x1F << shift) | (kind & 0x1F) << shift
    return sheet[:SPEC_MORE] + value.to_bytes(3, "little") + sheet[SPEC_MORE + 3:]


def sheet_age(sheet: bytes) -> int:
    """+17h of a packed sheet: years past the race's base starting age, plus 1 (0: none given yet);
    the sequel's SHEET_AGE byte (AGE_PLAIN)."""
    if AGE_PLAIN:
        return sheet[SHEET_AGE] if len(sheet) > SHEET_AGE else 0
    return sheet[SHEET_AGE] if len(sheet) > SHEET_AGE and spec_packed(sheet) else 0


def sheet_roll(sheet: bytes) -> Optional[int]:
    """The starting age's roll kept on the sheet (Table 7's dice less their count), None if none."""
    return specs_of(sheet[SPEC_SLOTS:SPEC_SLOTS + SPEC_COUNT])[1]


def packed_specs(kinds: Sequence[int], age: int = 0, roll: Optional[int] = None) -> bytes:
    """+14h to +17h in the V3 layout: KINDS (kind + 1 each, up to four, 0 to KIND_COUNT; a kind twice
    counted once; the first kept first), AGE (the +17h byte) and ROLL (None: not known)."""
    value = V3_BASE + spec_rank(kinds)
    value |= (ROLL_UNKNOWN if roll is None else roll & 0x1F) << ROLL_SHIFT | (SPEC_PACKED | SPEC_V2) << 16
    return value.to_bytes(3, "little") + bytes([age & 0xFF])


def with_specs(sheet: bytes, kinds: Sequence[int]) -> bytes:
    """SHEET with its weapon specs KINDS, packed, its age and roll kept."""
    new = respecced(sheet, kinds)
    return bytes(sheet[:SPEC_SLOTS]) + new + bytes(sheet[SPEC_SLOTS + len(new):])


def respecced(sheet: bytes, kinds: Sequence[int]) -> bytes:
    """+14h to +17h for SHEET with weapon specs KINDS, its age and starting roll as they are (AGE_PLAIN:
    the three bytes before the age alone, the age a byte elsewhere)."""
    out = packed_specs(kinds, sheet_age(sheet), sheet_roll(sheet))
    return out[:3] if AGE_PLAIN else out
# AD&D's item saving throws against acid (the DMG's table), by the game's materials: wood
# (thick), bone, stone and obsidian (glass's), metal, leather; and cloth for no material
ACID_SAVES = {0: ("wood", 8), 1: ("bone", 11), 2: ("stone", 5), 3: ("obsidian", 5), 4: ("metal", 13),
              5: ("leather", 10), 6: ("cloth", 12)}
# the game's attacks that destroy items, as the dice log names them
ACID, TOUCH_ARMOUR, TOUCH_WEAPON = 178, 186, 187
ITEM_ATTACKS = {ACID: "acid", TOUCH_ARMOUR: "corroding touch", TOUCH_WEAPON: "corroding touch"}
# the powers a monster's hit casts for its poison properties (monsters.SPECIAL_ATTACKS: bits 13 and
# 14, the routine giving a hit's special effects, DSUN.EXE 7A776h)
POISON_POWERS = {176: "Poison (10 damage)", 177: "Poison (30 damage)"}
POISON_DAMAGE = {176: 10, 177: 30}  # (theirs: no dice)
# a monster's power the game has no name for, named by the effect its record puts on (+19h)
POWER_EFFECT_NAMES = {34: "Paralyzing attack", 13: "Disease attack", 51: "Entangling attack",
                      35: "Poison attack", 17: "Fear attack", 8: "Blinding attack"}
POWER_KIND_NAMES = {"pointed": "piercing", "edged": "slashing"}  # (else the damage kind's own name)
# the Options' setting for each, all on unless unticked
RULE_SETTINGS = (("helm_ac", RULE_HELMS), ("new_spells", RULE_NEW_SPELLS), ("half_giant_hands", RULE_HALF_GIANT),
                 ("best_hit_die", RULE_HP_BEST), ("kits", RULE_KITS), ("travel_time", RULE_TRAVEL))
# ... and the rule changes with no switch, always on (RULES_ALWAYS): an older settings file's False
# for one is passed over (setting_on). Neither DSCLOG nor the Loader has their off paths.
RULE_SETTINGS_GONE = (("spell_save", RULE_SPELL_SAVE), ("stealth", RULE_STEALTH), ("level_10", RULE_LEVEL_10),
                      ("thief_table", RULE_THIEF_TABLE), ("protection_rules", RULE_PROTECTION),
                      ("item_saves", RULE_ITEM_SAVES), ("weapon_specialization", RULE_SPECIALIZE),
                      ("class_restrictions", RULE_RESTRICT), ("multiclass_hp", RULE_MULTI_HP),
                      ("ranger_casting_level", RULE_RANGER_CAST), ("int_learning", RULE_INT_LEARN),
                      ("adnd_tables", RULE_ADND_TABLES), ("cha_prices", RULE_CHA_PRICES),
                      ("rolled_scores", RULE_ROLLED), ("aging", RULE_AGING), ("enlarge_dice", RULE_ENLARGE),
                      ("con_adnd", RULE_CON), ("dual_class", RULE_DUAL_CLASS), ("rest_heal", RULE_REST),
                      ("cahulaks", RULE_CAHULAKS), ("creature_size", RULE_SIZE), ("held_hit", RULE_HELD))
# Every switch gone from the Options tab, the rule changes' and the others' (the combat log, the
# game's copy's changes, the graphics, the controls ...): always on, whatever settings.json holds
# (launch.load_settings drops them as it reads; setting_on, launch.content and the dice log take
# them as on). The old names of some (merged into one of them, or renamed) go with them.
ALWAYS_ON = frozenset([key for key, _ in RULE_SETTINGS_GONE] + [
    "combat_log", "spells_manual", "spell_to_hit", "roll_store", "stealth_gear", "pickpockets",
    "elf_looks", "cilla_elf", "show_gear", "shadows", "dust", "see_through", "targeting", "scroll_map",
    "camera_still", "scene_pointer", "mouse_start", "party_spread", "effects_kept",
    "squares", "show_usable"])  # (the last two each wait on a key, R or Alt: no box since 2026-12-19)
ALWAYS_ON_OLD_NAMES = ("no_doubled_save", "buyback", "backstab_dice", "two_weapons")


def drop_always_on(settings: dict) -> dict:
    """SETTINGS without the switches that are always on now (ALWAYS_ON) or their old names: an
    older file's False for one can't turn it off."""
    for key in ALWAYS_ON | frozenset(ALWAYS_ON_OLD_NAMES):
        settings.pop(key, None)
    return settings


# The new spells (RULE_NEW_SPELLS; DSCLOG's NEW SPELLS): six wizard spells numbered after the game's
# 196 (0-195), in records past its own (the 200h bytes after them, two small tables, moved into
# DSCLOG at the game's start: its SEG_MOVE, SEGMENT_TABLE here); DSCLOG fills their records and rows
# in, names them, and keeps who knows them in the sheet (NEW_KNOWN's bits).
# Cat's Grace works as Strength does, for DEX: Strength's code rolls 1d6 into an effect of its own
# (54, a number the game leaves unused) that adds to DEX, at most 24. Erdlu Claw's effect (6, unused
# too) makes each natural (unarmed) attack of the first set (a thri-kreen's claws, not its bite: SHEET_NATURAL_*)
# 1d6+1 where that is better than its own (NS_CLAW), +1 to hit and at least
# a +1 weapon (NS_FIST: its hit's damage kinds get PLUS1); Fogbolt's (27) takes 3 off the fogged creature's attacks and
# gives 2 to attacks on it. Reflected Image is Mirror Image's record with one image (its effect, 25,
# the game's Mirror Images: one takes the other's place); Spook is Charm Person's with the game's
# Afraid (17) for 3 rounds, its save 1 worse for each 2 caster levels (up to 6: SPOOK_MOST); Friends
# goes through Strength's code as Cat's Grace does, rolling 2d4 into an effect of its own (74, unused
# too) that adds to CHA (at most 25) for 1d4 rounds and 1 a level.
GRACE_SPELL, CLAW_SPELL, FOG_SPELL, REFLECT_SPELL, SPOOK_SPELL, FRIENDS_SPELL = range(196, 202)
NEW_SPELLS = {GRACE_SPELL: "Cat's Grace", CLAW_SPELL: "Erdlu Claw", FOG_SPELL: "Fogbolt",
              REFLECT_SPELL: "Reflected Image", SPOOK_SPELL: "Spook", FRIENDS_SPELL: "Friends"}
NEW_SPELL_LEVELS = {GRACE_SPELL: 2, CLAW_SPELL: 1, FOG_SPELL: 1, REFLECT_SPELL: 1, SPOOK_SPELL: 1,
                    FRIENDS_SPELL: 1}
# ... and ten 6th-level priest spells after them (DSCLOG's PRIEST6 on): Wake of the Ravager's eight,
# Whirlwind (the air's) and Restore Youth (the cosmos's). A priest casts those of its spheres, as the game's own: their rows' masks
# (PRIEST6_MASKS: the cosmos's as its 4th- and 5th-level spells', the druids'; the elements' as
# theirs), meeting its priest classes' (DSCLOG's NS_PRIEST_KNOWS; the sheet holds no bit for them)
HEAL_SPELL, HARM_SPELL, BLADE_SPELL, THORNS_SPELL, SUNSTROKE_SPELL = range(202, 207)
SEEDS_SPELL, HEARTSEEKER_SPELL, WATER_LIFE_SPELL, WHIRLWIND_SPELL, RESTORE_YOUTH_SPELL = range(207, 212)
PRIEST6_SPELLS = {HEAL_SPELL: "Heal", HARM_SPELL: "Harm", BLADE_SPELL: "Blade Barrier",
                  THORNS_SPELL: "Wall of Thorns", SUNSTROKE_SPELL: "Sunstroke", SEEDS_SPELL: "Fire Seeds",
                  HEARTSEEKER_SPELL: "Heartseeker", WATER_LIFE_SPELL: "Water of Life", WHIRLWIND_SPELL: "Whirlwind",
                  RESTORE_YOUTH_SPELL: "Restore Youth"}
COSMOS_MASK, FIRE_MASK, EARTH_MASK, AIR_MASK = 0x001003C2, 0x00110112, 0x0010808A, 0x00104046
PRIEST6_MASKS = {HEAL_SPELL: COSMOS_MASK, HARM_SPELL: COSMOS_MASK, BLADE_SPELL: AIR_MASK,
                 THORNS_SPELL: EARTH_MASK, SUNSTROKE_SPELL: FIRE_MASK, SEEDS_SPELL: FIRE_MASK,
                 HEARTSEEKER_SPELL: 0x001282AA, WATER_LIFE_SPELL: 0x00120222, WHIRLWIND_SPELL: AIR_MASK,
                 RESTORE_YOUTH_SPELL: COSMOS_MASK}
PRIEST6_LEVEL = 6
NEW_SPELLS_END = 212  # (past the last)
# Negative Plane Protection's save, as the patched game makes it (DSCLOG's NS_NPP): against Vampiric
# Touch's record, its save byte made one against death for the call, from DSCLOG's code; the log
# names it by this number, which no record has (the records' room ends with Restore Youth's)
NPP_TOUCH = 0x27
NPP_SAVE_RECORD = 212
STRENGTH_SPELL, GRACE_EFFECT, CLAW_EFFECT, FOG_EFFECT = 23, 54, 6, 27
AFFINITY_EFFECT, BODY_WEAPONRY_EFFECT = 61, 62  # (the first natural attack at least 1d10; 2d4: 7B71Bh)
MIRROR_EFFECT, AFRAID_EFFECT, FRIENDS_EFFECT = 25, 17, 74
ENLARGE_EFFECT = 16
# Paralyzed (Hold Person, Hold Monster...): with Out Cold, what the game calls helpless (GameData.helpless):
# no saving throw, and a weapon's blow does double damage (the attack routine's damage x2, 58B0Dh)
PARALYZED_EFFECT, HELPLESS_TIMES = 34, 2
PETRIFIED_EFFECT = -1  # (the sequel's alone: ravlog.EFFECTS)
IMAGE_CHANCE, REFLECT_CHANCE = 75, 50  # (an image taking a blow or a foe's spell: DSCLOG's)
FRIENDS_MOST, SPOOK_MOST = 25, 6
FLAMING_SPHERE = 14  # (once Cat's Grace's place)


def cast_spell(spell: Optional[int]) -> bool:
    """A wizard's or priest's spell, a psionic power, or a new spell: not a monster's power."""
    return spell is not None and (SPELL_FIRST <= spell < PSIONIC_FIRST + PSIONIC_COUNT or spell in NEW_SPELLS
                                  or spell in PRIEST6_SPELLS)
DETECT_INVISIBILITY = 13  # the spell (as the Loader numbers them: 1 Burning Hands)
# the sheet's byte and bit that say a character knows each new spell: most in +45h, whose low three
# bits are an Elementalist's second sphere (kits.SPHERE2); Friends' in the kit byte's top bit (its
# 0FFh, kitpages.KIT_OPEN, none chosen and no spell known)
NEW_KNOWN_SHEET, KIT_SHEET, KIT_OPEN_BYTE = 0x45, 0x43, 0xFF
NEW_KNOWN = {GRACE_SPELL: (NEW_KNOWN_SHEET, 0x10), CLAW_SPELL: (NEW_KNOWN_SHEET, 0x20),
             FOG_SPELL: (NEW_KNOWN_SHEET, 0x40), REFLECT_SPELL: (NEW_KNOWN_SHEET, 0x08),
             SPOOK_SPELL: (NEW_KNOWN_SHEET, 0x80), FRIENDS_SPELL: (KIT_SHEET, 0x80)}


def kit_open(sheet: bytes) -> bool:
    """Whether SHEET's kit byte is KIT_OPEN (a kit taken back on the creation screen, none chosen):
    0FFh on any sheet but a human's with three classes, whose 0FFh is its kits (the third of each class),
    OWN_BIT and Friends known, a byte the kits can make (the sequel's Terrannus could: 2026-11-27's code
    audit). A sheet being made has one class, so its 0FFh is always KIT_OPEN (DSCLOG2's KIT_OPEN_AT)."""
    return (len(sheet) > KIT_SHEET and sheet[KIT_SHEET] == KIT_OPEN_BYTE
            and not (sheet[SHEET_RACE] == HUMAN and sheet[SHEET_CLASSES + 2]))


def knows_new_spell(sheet: bytes, spell: int) -> bool:
    """Whether SHEET says it knows new spell SPELL (NEW_KNOWN)."""
    at, bit = NEW_KNOWN[spell]
    if len(sheet) <= at or at == KIT_SHEET and kit_open(sheet):
        return False
    return bool(sheet[at] & bit)
# The game's table of effects (DSUN.EXE 44CD0h, from the load segment 3F8Dh), 6 bytes each from
# effect 1: a far pointer to its name (the line under a portrait: "Hasted" for "Okay") and its
# icon (an ICON chunk of RESOURCE.GFF, as the spells' are) on the Effects screen, which shows
# only those with one. Effects 6, 27 and 54 have neither (an empty name, icon 0): DSCLOG gives the
# new spells' theirs, the spell's icon (ICON 21000 + the spell, in the Loader's RESOURCE.GFF).
EFFECT_TABLE_SEG, EFFECT_ENTRY = 0x3F8D, 6
NEW_SPELL_ICON = 21000  # + the spell
# The game turns a spell's kind of save (bits 5-7 of its +0Fh) into one of the sheet's five
# saves (1-5: paralysis/poison/death ... spell) with a table of words at DS:1E75h, read afresh
# for each save. Kind 5, what almost every spell is marked with, is petrification/polymorph
# (3); RULE_SPELL_SAVE makes it the spell save (5). Kind 1 (paralysis/poison/death: the
# clouds, Poison, Slay Living, the psionic attacks) and kind 4 (petrification/polymorph:
# three monsters' powers) stay as they are. Kind 2 is Project Force's alone, the breath weapon save (4): the game's 1
# there, which nothing used, is gamepatch's breath_save_kind.
SAVE_KINDS = 0x1E75
KIND_TO_SAVE = (1, 1, 4, 2, 3, 3, 4, 5, 5, 5)
SPELL_KIND, SPELL_SAVE = 5, 5
# AD&D's two weapons: -2 with the main (right) hand, -4 with the off (left) hand, the DEX
# reaction adjustment (the game's initiative table, the same numbers) added and no better than
# 0; rangers have none
TWO_WEAPON_PENALTY = {3: -2, 10: -4}


# A spell's category word (its rules' +01h, the record's +11h; WIS counts against 0x1E, ...):
# with bit 40h set, the game's saving throw adds the target's DEX defensive adjustment (its
# DEX AC table, sign flipped: +4 at DEX 18, -4 at DEX 3), AD&D's rule for attacks that can be
# dodged. The game marks no spell so; with RULE_NO_DOUBLE the Loader marks the fire, cold and
# electricity spells (DOUBLED_KINDS), in place of the doubled d20 (set_dodge).
CATEGORY_DODGE = 0x40
DOUBLED_FLAGS = 0x86


# settings kept under an earlier name (the new spells' switch was Cat's Grace's alone)
OLD_SETTING_NAMES = {"new_spells": "cats_grace"}
def setting_on(settings: dict, key: str) -> bool:
    """Whether rule switch KEY is ticked in SETTINGS: its value or an earlier name's; on by default.
    A switch gone from the tab (ALWAYS_ON) is on whatever SETTINGS say (the merged-away halves of
    2.15.0's, which once unticked the switch they joined, went with them)."""
    if key in ALWAYS_ON:
        return True
    return bool(settings.get(key, settings.get(OLD_SETTING_NAMES.get(key, key), True)))


# Magical Stone: the game's damage routine doubles its damage on an undead (SL 79C5Ah "cmp word [bp+14h],4Bh"
# then the sheet's race 9; the sequel's 83461h the same with spell 121): 2 to 8, as the Player's Handbook's 2d4
MAGICAL_STONE_SPELL = 75
TURN_UNDEAD = 0xBE  # the clerics' Turn Undead, a spell record of its own (190; the sequel's 306: ravlog.EFFECTS)
STINKING_CLOUD = 22
STINKING_CLOUD_MANUAL_DICE = 0x41  # (its record's +4 with the spells as the manual has them: 1d4)


def duration_bonus(spell: int, rec: bytes) -> int:
    """A spell's rounds beyond its record's (DSCLOG's STINK_SITE: Stinking Cloud's 1d4+1, with the
    spells as the manual has them, told by the record's dice made 1d4)."""
    return 1 if spell == STINKING_CLOUD and len(rec) > 4 and rec[4] == STINKING_CLOUD_MANUAL_DICE else 0


# With the spells as the manual has them (gamepatch.SPELLS_MANUAL), group 3 (DSCLOG's BLUR_SITE ...
# CELL_SITE): Fire Shield's +2 on saves against fire and cold, Blur's +1; Strength's and Cat's
# Grace's dice by class (MANUAL_DICE: each class's sides for Strength, then Cat's Grace; a
# multiclass character's best; none, 1d6); Lower Resistance's 30 + its level; Biofeedback's 2 off a
# blow; Cloudkill's bands; Cell Adjustment's 1d4
FIRE_SHIELD_EFFECT, BLUR_EFFECT, BIOFEEDBACK_EFFECT, LOW_RESISTANCE_EFFECT = 20, 55, 4, 31
FIRE_SHIELD_SAVE, BLUR_SAVE, BIOFEEDBACK_LESS, LOWER_RESISTANCE_BASE = 2, 1, 2, 30
CONTROLLED_EFFECT, GRAFT_EFFECT, GRAFT_SPELL = 10, 49, 155  # (Control Body's, Domination's and Charm's; Graft Weapon's)
CONTROL_BODY_SPELL, DOMINATIONS = 142, (158, 159)  # (Domination and Mass Domination)
CONTROL_BODY_TO_HIT, GRAFT_DAMAGE = -6, 1  # (psionicbook's to_hit and graft)
ENERGY_EFFECT, NOT_ENERGY = 37, 0xFD79  # (Energy Containment, and the kinds of harm that share a spell with none of its)
BARRIER_SPELL, MISSILES_EFFECT = 143, 28  # (Inertial Barrier's effect is Protection from Normal Missiles')
BARRIER_RULE = "missiles, fire, acid, gas and some breath weapons do less damage to everyone within 3 yards: a second roll of their dice is taken off"
MIND_BAR_EFFECT = 32  # (Mind Bar's +75% magic resistance against mind-affecting spells)
CLOUD_DIES, CLOUD_SAVES = 4, 5  # (under 4 levels no save; to 5 a failed save kills)
MANUAL_DICE = {**{c: (6, 4) for c in range(1, 9)}, 9: (8, 6), 10: (8, 6), 11: (4, 6), 12: (6, 6),
               **{c: (8, 6) for c in range(13, 17)}, 17: (6, 8)}
MANUAL_CLASS_WORDS = {**{c: "cleric" for c in range(1, 5)}, **{c: "druid" for c in range(5, 9)}, 9: "fighter",
                      10: "gladiator", 11: "preserver", 12: "psionicist", **{c: "ranger" for c in range(13, 17)},
                      17: "thief"}


def manual_die(spell: int, sheet: bytes) -> Tuple[int, str]:
    """The die Strength (STRENGTH_SPELL) or Cat's Grace (GRACE_SPELL) rolls on the creature of SHEET
    with the spells as the manual has them (DSCLOG's STRENGTH_SITE), and the class it is for: a
    multiclass character's best die (its first class with it), 6 and "" for a creature with no class
    (or any other spell: Adrenalin Control's)."""
    which = {STRENGTH_SPELL: 0, GRACE_SPELL: 1}.get(spell)
    best, why = 0, ""
    if which is not None and len(sheet) > SHEET_CLASSES + 2:
        for cls in sheet[SHEET_CLASSES:SHEET_CLASSES + 3]:
            if cls in MANUAL_DICE and MANUAL_DICE[cls][which] > best:
                best, why = MANUAL_DICE[cls][which], MANUAL_CLASS_WORDS[cls]
    return (best, why) if best else (6, "")


# the rule changes with no switch, always on: AD&D's two weapons (an older settings file's
# "two_weapons" False is passed over) and those of RULE_SETTINGS_GONE
RULES_ALWAYS = RULE_TWO_WEAPONS | sum(bit for _, bit in RULE_SETTINGS_GONE)


def rules_from_settings(settings: dict) -> int:
    return RULES_ALWAYS | sum(bit for key, bit in RULE_SETTINGS if setting_on(settings, key))


def kind_to_save(kind: int) -> int:
    """The sheet's save a spell's kind rolls: the spell save for SPELL_KIND (RULE_SPELL_SAVE)."""
    if kind == SPELL_KIND:
        return SPELL_SAVE
    return KIND_TO_SAVE[kind]


# The rules in force (DiceLog.set_rules): GameData objects made without rules of their own use these
# (the always-on ones from the start, so nothing made before the settings are read models the stock game)
RULES_IN_FORCE = RULES_ALWAYS
# ... and whether a worn belt adds BELT_BONUS to picking pockets and opening locks (the Options tab's
# cloak, boots and belt switch; DSCLOG adds it where the game works the chance out: PROBE_BELT)
BELT_IN_FORCE = False
BELT_BONUS, BELT_SKILLS, WAIST = 5, (0, 1), 5  # (the skills' numbers in THIEF_SKILLS; the slot)
EFFECTS_SEG, EFFECTS_OFF = 0x3BF6, 0x106  # 10 bytes per active effect
# ... and room for 192 of them, both games: the game adds one only below it (SL: CMP [1E24h],0C0h at 76409h and
# 76465h; the sequel: CMP [2100h],0C0h at 7F987h, exiting at equality), and what is past them is other data
EFFECTS_MAX = 192
# The game's clock and event queue: a far pointer to the time (a dword, divided by the byte at
# GAME_TIME_SCALE); the first queue's entries (17 bytes: due time, kind, then the event's data),
# sorted by time, with their count. An effect ending is kind 7, its data the owner and handle.
GAME_TIME_PTR, GAME_TIME_SCALE = 0x9B72, 0x9B70
# The clock's 0 is 08:00 of day 1 (Daaki's choice, 2026-11-30: the game's clock starts at 0, and the opening in
# the arena is a day's). Everything that shows the time of day counts from it: the light (nighttint), the
# combat log's header, the journal and the save names (journal.time_of).
CLOCK_START = 8 * 3600
DAY = 24 * 3600


def hour_of(seconds: int) -> int:
    """The hour of day (0-23) the game's clock SECONDS shows, counted from CLOCK_START."""
    return (seconds + CLOCK_START) % DAY // 3600


WHOSE_TURN = 0x4979  # DS word: the combatant whose turn it is (outside a fight: the leader)
# DS word: 1 while the party is in a fight. The routine that starts a fight sets it (DSUN.EXE
# 1DD8Bh, unless it is already 1); the one that ends it clears it (1DFE8h)
IN_COMBAT = 0x1168
# DS word: up from the moment a fight is lost until its defeat window is closed. The game raises it as any
# fight ends and takes it down in the same breath for a member who still stood (59D20h; dos/charmed_defeat.asm)
PARTY_LOST = 0x116A
# ... though it stays 1 while the party walks spread out (uncollapsed) with no one to fight. The
# game's own test for a fight (its rest's "NO RESTING DURING COMBAT", the USE screen's buttons;
# DSCLOG's PP_FIGHTING) is the word at +19h of the fight's state, a segment this far below DS
FIGHT_STATE_FROM_DS, FIGHT_STATE_ON = 0x4356 - 0x377E, 0x19
REGION = 0x117C  # DS word: the region the party is in
POSITIONS = 0x669D  # DS: each map object's x, y (in 16ths of a square), 32 bytes apart; the party's leader is object 0
THING_OBJECT = 0x6694 + 0x1A  # DS: each map object's object number, in the same 32-byte records
MAP_THING_COUNT = 0x140  # the map objects the game's distance command looks through (DSCLOG's MAP_THINGS is their table, 6694h)
# The party's money, in ceramic pieces (the inventory screen's bottom bar): a dword the game's
# script command for giving money (0Ch) adds to
MONEY_SEG, MONEY = 0x3781, 0x357
# The game's global flags (its scripts' 13h/8Dh variables): bits, flag n bit n % 8 of byte n // 8,
# at the far pointer LIVE_FLAGS of the money's segment (a save keeps them: SAVE chunk 29), and its global
# numbers (07h/87h variables), words, at LIVE_NUMBERS there (selector 2C0h:34Bh and 347h, the sequel's 2E8h:
# the same). FLAGS_PTR and NUMBERS_PTR in DS are the save table's copies of those two (69082h, the sequel's
# 70B4Ah: the routine's only writes of them), 0 in a new game until it is first saved or loaded
# (2026-12-12: both games' Journal head and quest list read nothing there till then): flags_pointer and
# numbers_pointer read the live ones
LIVE_NUMBERS, LIVE_FLAGS = 0x347, 0x34B
LIVE_LONGS = 0x343  # (its scripts' 0Ah/8Ah variables, 20 of 32 bits: SAVE chunk 31, the sequel's 32)
FLAGS_PTR = 0x1352
FLAG_COUNT = 808  # (the flags a save keeps: DEVELOPMENT-INTERNALS.md's The Loader's game flags, 756-807 the Loader's)
# The game's global numbers (its scripts' 07h/87h variables): words, at the far pointer here
NUMBERS_PTR = 0x1356
ARENA_FIGHTS = 12  # the number counting the party's trips to the arena (scripts 2 and 3)
# The object a script was started on, e.g. the person clicked to talk to (a combatant number):
# the game's script trigger (DSUN.EXE 9520h) puts it here before running the script.
TALK_SEG, TALK_TARGET = 0x3781, 0x365
# The dialogue window's replies: the game copies each into DS:5537 + n * 33h; the row the
# player clicks goes in DS:1F0A (FFh until then), plus the list's scroll position at DS:5502
REPLY_CHOSEN, REPLY_SCROLL, REPLY_TEXTS, REPLY_SIZE = 0x1F0A, 0x5502, 0x5537, 0x33
# ... and what stays of it: each answer's number (from 1) added up in a byte (gamepatch's reply_kept), the last of the
# tenth text's, the most a list has room for (past a text's 49 letters, so nothing else reads it)
REPLY_MOST = 10
REPLY_SUM = REPLY_TEXTS + REPLY_MOST * REPLY_SIZE - 1
EVENT_QUEUE, EVENT_COUNT, EVENT_SIZE, EVENT_EFFECT_ENDS = 0x2FBE, 0x2FC6, 0x11, 7
# Each round, per creature (4 bytes each): the initiative score (-1 once it has
# acted) and the 0-199 roll that breaks ties
INITIATIVE_SEG, INITIATIVE_OFF = 0x37BD, 0xD9
# The sequel's surprise (its 5B710h; None: Shattered Lands has none): this byte beside the scores, 0 to 2 in the first round of a fight that
# a script has one side begin, else FFh. That side rolls nothing: 30 and DEX, and a tie-break of 200, over any roll.
SURPRISE_OFF: Optional[int] = None
SURPRISE_SCORE, SURPRISE_TIE = 30, 200
FACING_OFF = 0x5B  # the same segment: a byte a creature, the way it faces for an attack from behind
# Wizard and cleric spells, 7 bytes each from id 1: level, ..., DS offset of the name (+5)
SPELL_INFO_OFF, SPELL_INFO_SIZE, SPELL_COUNT = 0x3FD33, 7, 137
SPELL_FIRST = 0  # Armor, the first wizard spell: spells are 0 to SPELL_COUNT (Old One-Eye's scroll is 0's)
# Psionic powers are numbered after the spells (Detonate 138 ... Thought Shield 171) and share
# the spells' records and casting code; higher numbers are monsters' own powers
PSIONIC_FIRST, PSIONIC_COUNT = 138, 34
PROJECT_FORCE_POWER = 2  # (its number from PSIONIC_FIRST: 1d6 and the target's AC)
# The spells' rules, 32 bytes each; the saving throw reads a flags word at +0Ah
# (0x86: the d20 is doubled) and a byte at +0Fh (bits 1-4: a save modifier,
# bits 5-7: the kind of save)
SPELLS_SEG, SPELLS_OFF, SPELL_SIZE = 0x3CB4, 0x40, 0x20
SPELL_LEVELS_SEG, SPELL_LEVELS_OFF = 0x3FB9, 0x19C  # each spell's level, 7 bytes a spell (DSCLOG's SPELL_LEVELS)
# The psionic powers' table, 8 bytes a power (0-33) from 3FB9h:0000h: +0 the ability its check uses
# (bits 0-2: STR, DEX, CON, INT, WIS, CHA) and the power's adjustment (bits 3-7, signed); +1 its
# PSP. And a byte a party member a power (selector 2F0h, +77h + member * 22h + power) whose bits 3-7
# are the member's own number for it: 0 not known, 1 known, more adding to the check (the game has
# code to raise and lower it, 1 to 30; nothing found to call it)
POWERS_SEG, POWER_SIZE = 0x3FB9, 8
POWER_OWN_SELECTOR, POWER_OWN_OFF, POWER_OWN_STRIDE = 0x2F0, 0x77, 0x22
SEGMENT_TABLE = 0x4137  # the game's segment table: a selector's segment at +selector (8 bytes each)
ABILITY_NAMES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
SHEET_MAGIC_RESISTANCE = 0x29
SPHERE_NAMES = ("air", "earth", "fire", "water")  # the clerics' and druids' spheres, by class order
SHEET_ATTACKS = 0x2A  # the game's attacks a round, in halves (2: 1, 3: 3/2)
# A creature's natural attacks, up to three sets (N 0-2), each a byte from: its attacks a round in
# halves (+2Bh + N), its dice (+2Eh + N) of SIDES (+31h + N), and their bonus (+34h + N). The melee
# routine (58019h) keeps the set it's on in its [BP-22h], weapons in hand taking the first two sets'
# places (the claws' and set 1, empty). The game gives every thri-kreen four claws,
# 1d4 (set 0), and a bite, 1d4+1 (set 2), whatever its class (DSUN.EXE 66BF1h, the dice; 87635h,
# the attacks a round)
SHEET_NATURAL_HALVES, SHEET_NATURAL_COUNT, SHEET_NATURAL_SIDES, SHEET_NATURAL_BONUS = 0x2B, 0x2E, 0x31, 0x34
THRI_KREEN_ATTACKS = {0: "a claw", 2: "its bite"}
SHEET_XP, SHEET_XP_VALUE, SHEET_MAX_HP = 0x00, 0x04, 0x08  # a monster's sheet holds its XP value at +4
SHEET_RACE, SHEET_ABILITIES = 0x18, 0x1B
SHEET_CLASSES, SHEET_LEVELS, SHEET_BASE_AC = 0x21, 0x24, 0x27
# the AC function's local holding the AC after armour (and spells that replace armour), at its end
# (PROBE_AC): [BP-6] here, [BP-4] in Wake of the Ravager's
AC_ARMOUR_LOCAL = -6
# the attack's (5883Ah) count of the attacker's attacks already made this round, a local (its [BP-14h]: a
# backstab only on the first, RULE_BACKSTAB; the dice log's damage line)
ATTACKS_MADE_LOCAL = -0x14
# the attack set-up's (58019h) locals the dice log's THAC0 line reads: the THAC0 after the situational
# adjustments (from behind, backstab, STR or DEX and effects), the weapon's bonus taken off it (plus, material,
# two weapons, the difficulty), the from-behind and backstab flags (words here, bytes in Wake of the Ravager's
# set-up: SETUP_FLAG_MASK), the set of natural attacks it is on and the weapons ready
SETUP_THAC0_LOCAL, SETUP_BONUS_LOCAL, SETUP_REAR_LOCAL, SETUP_BACKSTAB_LOCAL = -0x20, -8, -0x1A, -0x24
SETUP_NATURAL_LOCAL, SETUP_READY_LOCAL, SETUP_FLAG_MASK = -0x22, -0x16, 0xFFFF
SHEET_HP_BASE = 0x0A  # the hit points rolled (the game divides them by the classes for the most)
SHEET_LEVELS_BEFORE = 0x3F  # the levels before any were lost (the game scales SHEET_HP_BASE by them)
# sheet +0x12: a word of flags, one bit per class the character has (druid 0x10, fighter
# 0x20, gladiator 0x40, preserver 0x80, psionicist 0x100, ranger 0x200, thief 0x400)
SHEET_FLAGS = 0x12
SHEET_FLAG_RANGER = 0x200
SHEET_FLAG_GLADIATOR, GLADIATOR_CLASS = 0x40, 10
RACE_HALF_GIANT = 5
# Hit points per level (segment relative to the load segment): +10h + class = the class's
# group; group * 4 = (die, levels that roll it, fixed gain after that); +38h + CON = the
# least a roll counts for
LEVEL_HP_SEG = 0x40B1
LEVEL_HP_CON_BONUS = 0x52  # +52h + CON: hit points per level (a warrior's; others get at most +2)
WARRIOR_GROUP = 1  # (the hit point group of the warrior classes)
# Character creation. DS:119Ch is a far pointer to the character being made, a sheet whose
# classes (+21h) are numbered as in the creation screen's list (CREATION_CLASS_NAMES).
CREATION_SHEET_PTR = 0x119C
CREATION_CREATURE_PTR = 0x11A0  # (and its creature record, on the screen straight after the sheet)
# Its table (segment relative to the load segment): +14Dh + race * 6 + ability = the race's
# adjustment (signed)
CREATION_SEG, CREATION_RACE_OFF = 0x38D4, 0x14D
# The least each ability (0 STR to 5 CHA) may be for each creation class, the manual's (the
# game's own made the prime requisite 17 and every other score 9 to 14; gamepatch's
# least_scores puts these in, from dos/least_scores_table.inc). A character's least is the
# highest of their classes'.
CREATION_MINIMUMS = {1: {4: 9}, 2: {4: 12, 5: 15}, 3: {0: 9}, 4: {0: 13, 1: 12, 2: 15}, 5: {3: 9},
                     6: {2: 11, 3: 12, 4: 15}, 7: {0: 13, 1: 13, 2: 14, 4: 14}, 8: {1: 9}}
ITEM_NAME_SIZE = 25
BROKEN_ITEM_TYPE = 0x6B  # what a broken weapon becomes
DETONATE_BLAST = 195  # the effect Detonate puts on its target besides the power: 1d10, no save

MATERIALS = ("Wooden", "Bone", "Stone", "Obsidian", "Metal", "Leather")
NO_MATERIAL_BIT = 0x40  # in the type's material byte, with material 0: things with none (rings, bodies; DSCLOG's NO_MATERIAL, FFh, is CU_MAT's none)
# Dark Sun's to-hit penalty for non-magical weapons of weaker materials (from the game's code)
MATERIAL_TO_HIT = {0: -3, 1: -1, 2: -2, 3: -2}
# ... and to damage (the game's attack and inventory line; checked in DOSBox: a wooden weapon 2 less,
# bone, stone and obsidian 1 less), for a weapon with no plus whose type isn't marked 80h
MATERIAL_DAMAGE = {0: -2, 1: -1, 2: -1, 3: -1}
# The character sheet's saving throws, in order (the game's own grouping: Fireball, for
# one, is saved against with petrification/polymorph)
SAVE_NAMES = {1: "paralysis/poison/death", 2: "rod/staff/wand", 3: "petrification/polymorph",
              4: "breath weapon", 5: "spell"}

# Effect ids, as the game names them (1-based, from its table in DSUN.EXE)
EFFECT_NAMES = {
    1: "Acid", 2: "Improved AC", 3: "Berserk", 4: "Biofeedback", 5: "Blink", 7: "Blessed", 8: "Blind",
    9: "Brave", 10: "Charmed", 11: "Confused", 12: "Cursed", 13: "Diseased", 14: "Detect Traps",
    15: "Detect Invis", 16: "Enlarged", 17: "Afraid", 18: "Cloak of Fear", 19: "Feeblemind",
    20: "Fire Shield", 21: "Free Action", 22: "Hasted", 23: "Invisible", 24: "Invis to Undead",
    25: "Mirror Images", 26: "Englobed", 28: "Prot Missile", 29: "Prot Paralysis",
    30: "Synaptic Static", 31: "Low Resistance", 32: "Mind Bar", 33: "No Attack", 34: "Paralyzed",
    35: "Poisoned", 36: "Prot Cold", 37: "Prot Energy", 38: "Prot Evil", 39: "Prot Evil 10'",
    40: "Prot Fire", 41: "Prot Lightning", 42: "Neg Plane Prot", 43: "Gaze Reflection",
    44: "Spell Turning", 45: "Save penalty", 46: "Shielded", 47: "Slowed", 48: "Stoneskin",
    49: "Graft Weapon", 50: "No spell use", 51: "Stuck", 52: "Dispelling evil", 53: "Ironskin",
    55: "Blur", 56: "Spirit Armor", 57: "Barkskin", 58: "Displacement", 59: "Flesh Armor",
    60: "Magical Vestments", 61: "Animal Affinity", 62: "Body Weaponry", 63: "Strength Enhanced",
    64: "Strength Borrowed", 65: "Strength Lent", 66: "Adrenalin Control", 67: "Strength",
    68: "Weakened", 69: "Extra Hitpoints", 70: "Flame Blade", 71: "Spirit. Hammer", 72: "Shillelagh",
    73: "Prayer", GRACE_EFFECT: "Cat's Grace", CLAW_EFFECT: "Erdlu Claw", FOG_EFFECT: "Fogbolt",
    FRIENDS_EFFECT: "Friends", STINK_EFFECT: "Nauseated",
}

# What effects do, where the game's own code shows it (to-hit, AC and saving throws)
EFFECT_RULES = {
    2: "AC 6, unless the armour is better", 4: "AC 1 better; each blow and any other crushing, edged or pointed damage does 2 less", 7: "+1 to hit, +1 on saves", 8: "AC 4 worse",
    12: "-1 to hit", 16: "+10% melee damage per level of the spell",
    36: "+3 on saves against cold spells, half damage from them",
    38: "AC 2 better and +2 on saves against evil",
    40: "+3 on saves against fire spells, half damage from them",
    41: "+4 on saves against lightning spells, half damage from them",
    45: "-1 on saves", 46: "AC 4, but not against attacks from behind", 47: "-4 to hit, AC 4 worse", 49: "+1 to hit and damage",
    52: "AC 7 better against evil", 55: "attackers -2 to hit", 56: "AC 4, unless the armour is better, and +3 on saves",
    57: "AC 6, and 1 better per 4 caster levels, unless the armour is better; +1 on saves", 58: "AC 2 better",
    59: "AC 10, and 1 better per psionicist level (without any, as the power check rolls), unless the armour is better",
    60: "AC 5, 1 better per 3 caster levels above 5", 63: "STR 24 (a higher STR stays)",
    64: "STR + the amount borrowed, at most 24", 65: "STR - twice the amount lent, at least 3",
    66: "STR + 1d6, at most 24",
    67: "STR + 1d6, at most 24", 68: "STR - the amount, at least 3", GRACE_EFFECT: "DEX + 1d6, at most 24",
    CLAW_EFFECT: "talons: unarmed attacks do 1d6+1 if that is better, with +1 to hit, and count as a +1 magical "
                 "edged weapon (a thri-kreen's claws too, but not its bite)",
    FOG_EFFECT: "-3 to hit, and enemies have +2 to hit it (as if its AC were 2 worse)",
    FRIENDS_EFFECT: f"CHA + 2d4, at most {FRIENDS_MOST}",
    STINK_EFFECT: "-2 to hit (a staff sling's stinkpot)",
    73: "+1 to hit, damage and saves for the caster's side, -1 for the other",
    # what the game's turn, movement, casting and damage code does with the rest
    28: "missile attacks miss it",
    37: "saves against fire, cold and electricity roll a doubled d20: no damage if made, half if failed",
    30: "whoever has it can use no psionic powers. Anyone else within 90 yards must beat the static to use one",
    1: "2d4 acid damage each round",
    3: "fights for a side picked at random each turn; can't cast spells",
    9: "ends fear; the next fear effect fails and uses this up; +4 on saves against fear spells",
    10: "joins the caster's side, the computer controlling it",
    11: "each turn a d10: 1 runs off, 2-6 does nothing, 7-9 fights for a random side, 10 acts normally",
    17: "the computer controls it; can't attack or cast spells (undead are immune; Bravery stops it)",
    18: "whoever hits the wearer has Cause Fear cast on them (once)",
    19: "INT and WIS 3 while it lasts; can't cast spells",
    21: "can't be Paralyzed, Slowed or Stuck",
    # attacking uses a charge, and only effects with charges end that way: Invisibility has
    # one, Improved Invisibility (timed) has none
    23: "attacking or casting at an enemy ends it, unless it is Improved Invisibility",
    24: "ends when it attacks or casts at an enemy",
    25: ("a hit, or a foe's spell aimed at this creature alone, has a 75% chance (50% with Reflected Image) "
         "to strike an image instead; that image vanishes"),
    29: "can't be Paralyzed or Slowed",
    33: "can't attack or cast harmful spells",
    34: "loses its turns, can't move, fails every saving throw",
    35: "fatal: 1000 damage at once, in a fight too",
    44: "turns spells cast at it back on their caster, one per charge",
    48: "no damage from weapons; any damage uses up one charge",
    50: "can't cast spells",
    51: "can't move (Free Action prevents it; some creatures are immune)",
    53: "no damage from weapons, using up one charge each time",
    # (the time routine, 8066Dh: a STR below the score's own comes back as time passes, unless Diseased)
    13: "lost STR doesn't come back until the disease is cured (the spell itself lowers no STR)",
    14: "finds traps for certain, thief or not",
    20: "half damage from spells that are all fire or cold",
    # (the effect routine, 78223h: each round Protection from Evil, for a round, on its keeper's side near it)
    39: "each round gives Prot Evil (AC 2 better and +2 on saves against evil) to allies close by",
    42: "stops one undead's draining touch, if a save against paralysis/poison/death succeeds. The undead then "
        "takes 2d6",
    # psionic powers' effects
    31: "magic resistance halved",
    32: "+75% magic resistance against mind-affecting spells (charms, holds, fear, confusion...) and "
        "Domination",
    61: "unarmed attacks do at least 1d10",
    62: "unarmed attacks do 2d4 cutting damage, or 1d6+1 on a large target (the arm becomes a broadsword)",
}
# Effects that change a rule already listed above, from the same code
EFFECT_RULES[8] += "; can't cast spells that need sight"
EFFECT_RULES[47] += ", half movement and attacks, loses every other turn; ends Haste (Free Action and " \
                    "Protection from Paralysis prevent it)"
EFFECT_RULES[22] = "double movement and attacks; ends Slow"
# ... and as they are with the spells and psionics as the manual has them (gamepatch.SPELLS_MANUAL,
# group 3: DSCLOG's BLUR_SITE ... CELL_SITE, GR_SHADOWED, PSI_SITE)
MANUAL_EFFECT_RULES = {
    4: "AC 1 better; each blow and any other crushing, edged or pointed damage does 2 less (at least 1)",
    19: "INT and WIS 3 while it lasts; can't cast spells or use psionic powers; Heal cures it",
    20: EFFECT_RULES[20] + ", +2 on saves against fire and cold",
    31: "lowers magic resistance by 30%, plus 1% for each level of the casting",
    55: "attackers -2 to hit, +1 on saves",
    66: "STR + 1d6, at most 24; only the bigger of it and Strength counts",
    67: "STR + 1d8 (warriors), 1d6 (priests, rogues, psionicists) or 1d4 (wizards), at most 24; only the "
        "biggest of Strength and Adrenalin Control counts",
    GRACE_EFFECT: "DEX + 1d8 (rogues), 1d6 (warriors, wizards, psionicists) or 1d4 (priests), at most 24; only "
                  "the biggest counts",
}


def effect_rule(effect: int, manual: bool) -> str:
    """What effect EFFECT does (EFFECT_RULES; MANUAL: with the spells as the manual has them,
    MANUAL_EFFECT_RULES'), "" for one not listed."""
    return (MANUAL_EFFECT_RULES.get(effect) if manual else None) or EFFECT_RULES.get(effect, "")
# The strength damage adjustments the game adds after rolling melee damage: its own table
# (STR_DAMAGE_TABLE), which gives STR 18 +4 (AD&D's 18/76-90; Dark Sun has no exceptional
# strength); these if it can't be read. Seen in play for STR 17, 18, 19, 20, 22 and 24.
STR_DAMAGE = {1: -4, 2: -2, 3: -1, 4: -1, 5: -1, 16: 1, 17: 1, 18: 4, 19: 7, 20: 8, 21: 9,
              22: 10, 23: 11, 24: 12, 25: 14}


RACE_NAMES = {1: "human", 2: "dwarf", 3: "elf", 4: "half-elf", 5: "half-giant", 6: "halfling", 7: "mul",
              8: "thri-kreen"}
CREATION_CLASS_NAMES = {1: "Cleric", 2: "Druid", 3: "Fighter", 4: "Gladiator", 5: "Preserver",
                        6: "Psionicist", 7: "Ranger", 8: "Thief"}

SMALL_WORDS = {"of", "from", "to", "the", "and", "or", "in", "into"}
NUMERALS = {"Ii": "II", "Iii": "III", "Iv": "IV"}  # (Monster Summoning's)


def signed_text(n: int) -> str:
    return f"+{n}" if n >= 0 else str(n)


def effect_text(effect: "Effect", charges: Optional[int], seconds: Optional[int]) -> str:
    """ "Blur (23 rounds)", "Stoneskin (5 charges)", or just the name."""
    name = EFFECT_NAMES.get(effect.id, f"effect {effect.id}")
    if charges:
        return f"{name} ({charges} charge{'' if charges == 1 else 's'})"
    if seconds is not None:
        rounds = -(-seconds // 60)  # a round started counts
        return f"{name} ({rounds} round{'' if rounds == 1 else 's'})"
    return name


def ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def an_ordinal(n: int) -> str:
    """ "a 7th", "an 8th": N's ordinal with its article (eight, eleven, eighteen and the eighties take "an")."""
    return f"{'an' if n in (8, 11, 18) or 80 <= n <= 89 else 'a'} {ordinal(n)}"


def slots_text(levels) -> str:
    """ "1st 3/5, 2nd 2/3": spell slots left and the most, by spell level."""
    return ", ".join(f"{ordinal(level)} {left}/{most}" for level, left, most in levels)


def game_time(seconds: int) -> str:
    """Game time: seconds, 60 to a round (AD&D's one-minute round)."""
    if seconds % 60 == 0:
        rounds = seconds // 60
        return f"{rounds} round{'' if rounds == 1 else 's'}"
    return f"{seconds} seconds ({seconds / 60:.1f} rounds)"


def title(text: str) -> str:
    """'CONE OF COLD' -> 'Cone of Cold'."""
    words = string.capwords(text).split(" ")
    return " ".join(w.lower() if i and w.lower() in SMALL_WORDS else NUMERALS.get(w, w) for i, w in enumerate(words))


def find_data_segment(guest: GuestMemory, low: Optional[bytes] = None) -> Optional[int]:
    """The game's DS, or None if the game isn't running."""
    low = guest.read(0, CONVENTIONAL_AND_UPPER) if low is None else low
    for m in re.finditer(re.escape(BORLAND_SIG), low):
        base = m.start() - BORLAND_SIG_OFFSET
        if base % 16 == 0:
            return base // 16
    return None


NULL_AREA = 0x40  # the first bytes of the game's data segment, which its C runtime checks at exit


def plain_name(raw: bytes) -> bool:
    """An item's name as the game's tables hold it: printable ASCII with a letter in it."""
    return bool(raw) and all(32 <= b < 127 for b in raw) and any(chr(b).isalpha() for b in raw)


def far_pointer(guest: GuestMemory, ds: int, offset: int) -> int:
    off, seg = struct.unpack("<HH", guest.read(ds * 16 + offset, 4))
    return seg * 16 + off


def flags_pointer(gd) -> int:
    """Where the game's flags are now (LIVE_FLAGS: 0 while they have no place), from GD's guest and load segment."""
    off, seg = struct.unpack("<HH", gd.guest.read((gd.load_seg + MONEY_SEG) * 16 + LIVE_FLAGS, 4))
    return seg * 16 + off


def numbers_pointer(gd) -> int:
    """Where the game's 200 global numbers are now (LIVE_NUMBERS: 0 while they have no place)."""
    off, seg = struct.unpack("<HH", gd.guest.read((gd.load_seg + MONEY_SEG) * 16 + LIVE_NUMBERS, 4))
    return seg * 16 + off


def longs_pointer(gd) -> int:
    """Where the game's 20 long numbers are now (LIVE_LONGS: 0 while they have no place)."""
    off, seg = struct.unpack("<HH", gd.guest.read((gd.load_seg + MONEY_SEG) * 16 + LIVE_LONGS, 4))
    return seg * 16 + off


class TableGone(ValueError):
    """A table's far pointer reads null (the game rebuilding it, as an area loads): a write through
    it would land in DOS's own memory, past the low-memory guard for an index far enough in. The
    dice log's step is tried again in a later pass (dicelog's _step)."""


def table_pointer(guest: GuestMemory, ds: int, offset: int) -> int:
    """far_pointer for a table the Loader writes through: TableGone if it reads null."""
    at = far_pointer(guest, ds, offset)
    if not at:
        raise TableGone(f"the table at DS:{offset:04X}h isn't there just now")
    return at


def party_records(guest: GuestMemory, ds: int) -> List[Tuple[Optional[int], Optional[int]]]:
    """(creature record, character sheet) addresses for each party slot; with a table's pointer null (the
    game between screens), no address from it: the low memory under a null pointer read as party (#839)."""
    creatures = far_pointer(guest, ds, CREATURES_PTR)
    sheets = far_pointer(guest, ds, SHEETS_PTR)
    if not creatures:
        return [(None, None)] * PARTY_SIZE
    result = []
    for slot in range(PARTY_SIZE):
        creature = creatures + slot * CREATURE_SIZE
        record = guest.read(creature, CREATURE_SIZE)
        if len(record) < CREATURE_SIZE or not record[CREATURE_NAME]:
            result.append((None, None))
            continue
        sheet_index = struct.unpack_from("<H", record, CREATURE_SHEET_INDEX)[0]
        result.append((creature, sheets + sheet_index * SHEET_SIZE if sheets else None))
    return result


# Effects that change initiative (effect id -> adjustment), from the game's code
INITIATIVE_EFFECTS = {8: -2, 22: 2, 47: -2}  # Blind, Hasted, Slowed
HASTED_EFFECT, SLOWED_EFFECT = 22, 47  # (twice the attacks a round, and half: weapon_hits)
# The attack's speed from the attacker's effects, the first set it has deciding (its halves doubled "x2",
# halved "/2", or kept None): Shattered Lands' Hasted twice, Slowed half (5883Ah). The sequel's speed
# routine has more (ravlog's SPEED_EFFECTS)
SPEED_EFFECTS = (((HASTED_EFFECT,), "x2"), ((SLOWED_EFFECT,), "/2"))


# A saving throw's modifiers, as the game's routine (79D3Ch in DSUN.EXE) adds them to the d20:
# effects on the target, its class, race and WIS or CON, and who cast the spell
SAVE_CON, SAVE_WIS = 0x810, 0x82A  # DS: a byte per ability score (CON for paralysis/poison/death saves)
PPD_SAVE = 1  # the sheet's paralysis/poison/death save
EVIL_ALIGNMENTS = (3, 6, 9)  # lawful, neutral and chaotic evil
SAVE_WIS_CATEGORY = 0x1E  # spells WIS counts against: mind-affecting, charms and holds, fear, illusions
SAVE_PSIONICIST_CATEGORY = 0x06  # ... and psionicists' +2: mind-affecting, charms and holds
DRUID_CLASSES, PSIONICIST = range(5, 9), 12
DWARF, ELF, HALFLING, UNDEAD = 2, 3, 6, 9
# A dwarf's or halfling's racial bonus on a save, as Dark Sun's rules have it (the Campaign Setting's
# Tables 9 and 11; DSCLOG's RACE_SAVE, DSCLOG2's RACE_SAVE and RACE_POISON, with RULE_CON): by CON, 1 at
# 4-6, 2 at 7-10, 3 at 11-14, 4 at 15-18, 5 at 19-21, a dwarf's 6 at 22 and up (a halfling's 5 at 19 and
# up), against rods, staves and wands (RSW_SAVE), wizard spells and poison (a record's kinds bit 0), in
# place of CON's adjustment there. The game's: CON x 2 / 7 on the paralysis/poison/death save alone, and
# off all five saves of a warrior at a level up (savemend). Found by the Preserver Engine.
RSW_SAVE = 2
POISON_KIND = 0x01
RACE_WIZARD_LAST, RACE_NEW_WIZARD = 68, range(196, 202)  # (SL's wizard spells: DSCLOG's RACE_WIZARD_LAST, NEW_SPELLS)


def race_bonus(race: int, con: int) -> int:
    """Dark Sun's racial save bonus of a dwarf or halfling of CON (0 for another race)."""
    if race not in (DWARF, HALFLING):
        return 0
    bonus = sum(con >= at for at in (4, 7, 11, 15, 19))
    return bonus + (race == DWARF and con >= 22)


def race_save_counts(save: int, spell: Optional[int], kinds: int, wizard: bool) -> bool:
    """Whether Dark Sun's racial bonus counts on SAVE (1-5) against SPELL (None: a save with no spell,
    the sequel's poison check, its paralysis/poison/death save taken as against poison)."""
    if save == RSW_SAVE:
        return True
    if spell is None:
        return save == PPD_SAVE
    return bool(kinds & POISON_KIND) or wizard


EFFECT_BLESSED, EFFECT_BLIND, EFFECT_DETECT_INVIS, EFFECT_INVISIBLE, EFFECT_INVIS_UNDEAD = 7, 8, 15, 23, 24
EFFECT_PROT_EVIL, EFFECT_PROT_COLD, EFFECT_PROT_FIRE, EFFECT_PROT_LIGHTNING = 38, 36, 40, 41
EFFECT_FIRE_SHIELD = 20
# The game's damage routine (7B4C0h) halves a spell's damage when every kind it does (its record's
# +1Ah; magic, 200h, aside) is one the target is protected from: Resist and Protection from Fire
# fire (2), Resist Cold cold (4), Protection from Lightning electricity (80h), Fire Shield both
# fire and cold
HALVING_EFFECTS = ((EFFECT_PROT_FIRE, 0x02), (EFFECT_PROT_COLD, 0x04), (EFFECT_PROT_LIGHTNING, 0x80),
                   (EFFECT_FIRE_SHIELD, 0x06))
EFFECT_SAVE_PENALTY, EFFECT_SPIRIT_ARMOR, EFFECT_BARKSKIN, EFFECT_PRAYER = 45, 56, 57, 73
EFFECT_STONESKIN = 48  # (a charge a blow it stops: the dice log's "the blow stopped")
EFFECT_FLESH_ARMOR, EFFECT_VESTMENTS = 59, 60
FLESH_ARMOR_POWER = 16  # (its number among the powers, in both games)
FLESH_ARMOR_BEST = 8  # (the best the power check rolls: AC 2)


def flesh_armor_roll(roll: int, score: int) -> int:
    """How far below AC 10 a power check that works puts its user's Flesh Armor, by the book's table (The Complete Psionics Handbook, p. 60): a 1 AC 9, a 2 AC 8, 3-4 AC 7, 5-6
    AC 6, 7-8 AC 5, 9-10 AC 4, 11 and up AC 3; the power score itself 1 better (SHARED_flesh_armor)."""
    return (1 if roll == 1 else min((roll + 3) // 2, 7)) + (roll == score)
# the others the game's AC routine counts (7C557h: GameData.attack_ac)
EFFECT_IMPROVED_AC, EFFECT_BIOFEEDBACK, EFFECT_SHIELDED, EFFECT_DISPEL_EVIL, EFFECT_DISPLACEMENT = 2, 4, 46, 52, 58
ARACHNIDA_SAVE = 4  # (a Cloak of Arachnida's on the paralysis/poison/death save: DSCLOG's SPIDER_SAVE)
DISPLACED_SAVE = 2  # (a Cloak of Displacement's on each save, the DMG's: DSCLOG's)
DISPEL_EVIL_RACE = 14  # (the sheet's race Dispelling evil's 7 counts against: 7AF65h)
BODY_ARMOUR_SLOTS = tuple(EQUIP_SLOTS.index(s) for s in ("arm", "legs", "chest"))  # (the armour the spells stand in for)
EFFECT_BRAVE = 9  # (Cloak of Bravery: +4 against a spell flagged FEAR_CATEGORY, a charge used)
FEAR_CATEGORY = 0x100  # (a record's +11h word: the patched game's fear spells, gamepatch brave_fear_*)
SHEET_SAVES = 0x37  # the five saves, in SAVE_NAMES order
SAVE_SHORT = ("PPD", "RSW", "PP", "BW", "SP")  # as the game's inventory screen labels them
# To hit, as the game's attack setup adds it: STR (melee) or DEX (missiles) from these tables,
# the attacker's effects, the weapon's plus or its material's penalty
STR_TO_HIT, DEX_MISSILE = 0x7C2, 0x7DC  # DS: a byte per ability score
STR_DAMAGE_TABLE = 0x7A8  # DS: the same, for melee damage (just before STR_TO_HIT)
HIT_EFFECTS = ((7, 1), (12, -1), (47, -4), (49, 1), (FOG_EFFECT, -3),  # Blessed, Cursed, Slowed, Graft Weapon, Fogbolt
               (STINK_EFFECT, STINK_TO_HIT_MOD))  # ... and the stinkpot's Nauseated (DSCLOG's NS_HIT)
WEAPON_HANDS = (EQUIP_SLOTS.index("right hand"), EQUIP_SLOTS.index("left hand"))
MISSILE_SLOT = EQUIP_SLOTS.index("missile")


class ItemSeen(NamedTuple):
    """An item of the party's, as party_items saw it."""
    index: int          # the item's number (its record in the game's item table)
    member: int         # the party slot that has it
    owner: str          # ... and that member's name
    slot: Optional[str]  # where it is worn ("chest"), None if only carried
    label: str          # "Inix Hide Chest Armor"
    type: int           # its item type
    record: bytes       # the item's record (ITEM_SIZE bytes)
    kind: bytes         # its type's record (ITEM_TYPE_SIZE bytes)


class WeaponHit(NamedTuple):
    item: int  # its item number
    slot: int
    name: str
    thac0: int  # with this weapon, now
    parts: List[Tuple[str, int]]  # what is taken off the base THAC0 for it
    skill: int = 0  # weapon specialization's skill with it (specialize.NONE...), with the rule on
    halves: Optional[int] = None  # a missile weapon's attacks a round, in halves (its own, not the
    # character's), or a Battle Mage's with its chosen weapon spec, a Crusader's or Mind Warrior's
    # from 7th level, or the off hand's one a round (the rule for two weapons)
    type: int = -1  # its item type's number (-1 unarmed)
    weight: int = 0  # its type's weight (the type's word +4: a backstab's weapon weighs 40 or less)
    range: int = 1  # its type's range in squares (+0Ah: above 1 a missile weapon's)
    order: int = 0  # its place among the creature's items: the game's attack swings the right hand's first, then in this order


    def bite_thac0(self) -> int:
        """The second natural set shares unarmed modifiers except NS_FIST's talon bonus."""
        return self.thac0 + sum(n for why, n in self.parts if why == EFFECT_NAMES[CLAW_EFFECT])


class ItemSave(NamedTuple):
    """An item's numbers against the game's acid and corroding touch (game.item_save)."""
    name: str  # "Leather Chest Armor +1"
    material: str  # as ACID_SAVES names it
    own: Optional[int]  # the game's number to reach (None: destroyed without a roll)
    adnd: int  # AD&D's
    plus: int
    power: bool  # it has a magical power (the item's +0Fh)


class SaveNow(NamedTuple):
    base: int  # the character sheet's
    needs: int  # the d20 needed now (2-20: a 1 always fails, a 20 always saves)
    parts: List[Tuple[int, str]]  # the modifiers that always count (not the situational ones)


class Effect(NamedTuple):
    owner: int  # combatant id
    caster: int  # combatant id
    id: int


# Class numbers: a cleric, druid and ranger class for each element, in the order air, earth,
# fire, water (from the spheres in the game's class and spell tables: Flame Blade and Flame
# Strike belong to the third, Blood Flow and Dehydrate to the fourth, Deflection to the first)
CR_SPHERE_MASK = 0x4982  # DS: the creation screen's spheres marked (80h air .. 10h water; 0 none)
CLASS_NAMES = {1: "Cleric (air)", 2: "Cleric (earth)", 3: "Cleric (fire)", 4: "Cleric (water)",
               5: "Druid (air)", 6: "Druid (earth)", 7: "Druid (fire)", 8: "Druid (water)", 9: "Fighter",
               10: "Gladiator", 11: "Preserver", 12: "Psionicist", 13: "Ranger (air)", 14: "Ranger (earth)",
               15: "Ranger (fire)", 16: "Ranger (water)", 17: "Thief"}
# The class group (1-8: cleric, druid, fighter, gladiator, preserver, psionicist, ranger, thief) of each class
# above (0: none): the rows of the sequel's XP table (its map at 360h:9Dh), the helpers' kit_class_of groups,
# and the key of the mod's inventory pictures (inventoryart.sheet_classes)
CLASS_GROUP = (0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 4, 5, 6, 7, 7, 7, 7, 8)


def class_group(cls: int) -> int:
    """CLS's class group (CLASS_GROUP), 0 for none or a number out of range."""
    return CLASS_GROUP[cls] if 0 <= cls < len(CLASS_GROUP) else 0


def class_share(sheet: bytes) -> int:
    """The classes a character's hit points are shared between: its number of classes, 1 for a
    human (who dual-classes)."""
    if sheet[SHEET_RACE] == HUMAN:
        return 1
    return max(sum(1 for c in sheet[SHEET_CLASSES:SHEET_CLASSES + 3] if c), 1)


def xp_share(sheet: bytes) -> int:
    """The XP a character may gather: its share of XP_CAP (tables.xp_share, DSCLOG's LEVEL_ROOM).
    The Loader holds a party member's XP there (tracker.py), so that none is banked past the
    character's top level."""
    from . import tables
    return tables.xp_share(sheet[SHEET_CLASSES:SHEET_CLASSES + 3], sheet[SHEET_LEVELS:SHEET_LEVELS + 3],
                           sheet[SHEET_RACE] == HUMAN, XP_CAP)


def con_share(sheet: bytes, bonus: int, groups: Dict[int, int], last_die: Dict[int, int]) -> Optional[int]:
    """With RULE_MULTI_HP (DSCLOG's CON_SHARE), the hit points CON adds to the most of a character of
    more than one class, as Demihuman Deities (TSR 1998) has them: each hit die so far with CON's
    bonus on it, in the total the game keeps (the sheet's +0Ah: the dice), the total divided by the
    classes. BONUS is a warrior's (LEVEL_HP_CON_BONUS for CON), on every die if a class is a
    warrior's (group 1), else at most +2; GROUPS each class's hit point group, LAST_DIE each class's
    last level that rolls a die. That is (total + bonus x dice) / classes less total / classes,
    the total as the game scales it for lost levels. One class: None (the game's own)."""
    n = class_share(sheet)
    if n == 1:
        return None
    levels = sum(sheet[SHEET_LEVELS:SHEET_LEVELS + 3])
    before = sum(sheet[SHEET_LEVELS_BEFORE:SHEET_LEVELS_BEFORE + 3])
    total = struct.unpack_from("<h", sheet, SHEET_HP_BASE)[0]
    if before:
        total = int(total * levels / before)
    classes = [(c, sheet[SHEET_LEVELS + i]) for i, c in enumerate(sheet[SHEET_CLASSES:SHEET_CLASSES + 3])
               if 0 < c < 32 and groups.get(c) is not None]
    dice = sum(min(level, last_die.get(c, level)) for c, level in classes)
    if not any(groups[c] == WARRIOR_GROUP for c, _ in classes):
        bonus = min(bonus, 2)
    return int((total + bonus * dice) / n) - int(total / n)


class LevelHp(NamedTuple):
    sides: int  # the hit die
    dice_levels: int  # levels up to this one roll it
    fixed: int  # hit points per level after that


class SpellDamage(NamedTuple):
    """A spell's damage, from its whole record (+1Ch..+1Eh): base dice, then per step some dice and a
    flat bonus; steps = (caster level, at most 10, + adjust) // per_levels, at least 1."""
    base_dice: int
    step_dice: int
    step_bonus: int
    per_levels: int
    adjust: int
    sides: int

    def steps(self, level: int) -> int:
        return max(1, (min(level, SPELL_LEVEL_CAP) + self.adjust) // self.per_levels)

    def flat(self) -> bool:
        """Its step only a flat bonus, the same at every caster level (one step whatever the
        level: the patched Cause Serious and Critical Wounds' +1 and +3)."""
        return not self.step_dice and all(self.steps(level) == 1 for level in range(1, SPELL_LEVEL_CAP + 1))


SPELL_LEVEL_CAP = 10  # damage stops growing at caster level 10
PERMANENT = -9999  # a spell record's time unit for effects that last until removed
MIND_AFFECTING = 0x26  # flags in the spell record's word at +11h

# Spell slots. What's left: a byte for each spell level (index 1-9) for each party member,
# 1Eh apart, wizard and priest apart; casting takes one, resting refills them.
SLOTS_LEFT = {"Wizard": 0x4B08, "Priest": 0x4B11}
SLOTS_STRIDE, SPELL_LEVELS = 0x1E, 9
MAGIC_KINDS = (("Wizard", 1), ("Priest", 2))
# The most: each class's magic (bit 1 wizard, bit 2 priest; a byte every 4, by class number)...
CLASS_MAGIC_SEG, CLASS_MAGIC_OFF = 0x3800, 0x118
# ...and its slot rules: DS byte per class number, a rule number in each nibble (low first:
# class level, then WIS), and the rule words, a DS word each
SLOT_CLASS_RULES, SLOT_RULES = 0x664, 0x678
# Each spell's spheres (a dword, 7 bytes a spell), matched against each class's (above)
SPELL_SPHERES_SEG, SPELL_SPHERES_OFF, SPELL_SPHERES_SIZE = 0x3FB9, 0x19D, 7
RANGER_CLASSES = range(13, 17)
SLOTS_ALL_19 = 0x1164  # a DS word the game checks: 1 gives the party 19 of everything
HUMAN, THRI_KREEN = 1, 8

# Thief skills (the game's routine at 8023Bh in DSUN.EXE). Their order is AD&D's; the game
# never names them, but its checks fit: blindness stops all but hearing noise, Fire Shield
# and Mirror Image stop hiding, Graft Weapon stops picking pockets, opening locks and
# climbing, Detect Traps lets anyone find traps, Feeblemind stops reading languages.
THIEF_SKILLS = ("pick pockets", "open locks", "find/remove traps", "move silently", "hide in shadows",
                "hear noise", "climb walls", "read languages")
READ_LANGUAGES = 7  # (a Shinobi reads a scroll with it: intlearn.py)
CLIMB_WALLS = 6
# the ones shown: those the game ever rolls (no script asks for the other three), and move
# silently, which the Loader rolls when a pocket isn't picked (pickpocket.slips_away)
ROLLED_SKILLS = (0, 1, 2, 3, 5, 6)
# the ones the game's inventory screen shows (DSCLOG's STATS): hide in shadows, which the Loader's
# stealth rule rolls, in hear noise's place (one script check in the game, and no room for both)
PANEL_SKILLS = (0, 1, 2, 3, 4, 6)
# ... and the ones the Loader's own screens show (room for all that are ever rolled)
LEDGER_SKILLS = (0, 1, 2, 3, 4, 5, 6)
THIEF = 17  # class number
PRESERVER = 11
WIZARD_NEW_CLASS = 18  # (the sequel's wizard class; DSCLOG2's NS_WIZARD)
# Tables (a byte per skill): base; then 8 per race (race 1 first); DEX below which each point
# costs 5, above which each gives 5, above which each costs 3 again; the armour penalty
THIEF_TABLE_SEG = 0x3FAA
THIEF_BASE, THIEF_RACE, THIEF_DEX_LOW, THIEF_DEX_HIGH, THIEF_DEX_TOP, THIEF_ARMOUR = 0, 8, 0x90, 0x98, 0xA0, 0xA8
THIEF_PER_LEVEL = 4  # (the game's base, DEX and per-level parts: not read, AD&D's table in their place)
# The equipment the thief routine checks for its penalty (anything at all in these slots): a
# list of words at the thief table's +D0h, ended by 13: the legs, the quiver and both hands. The
# dice log's copy of the game empties it (gamepatch.py), so the Loader reads it
THIEF_PENALTY_LIST, PENALTY_LIST_END = 0xD0, 13
THIEF_PENALTY_SLOTS = tuple(EQUIP_SLOTS.index(s) for s in ("legs", "ammo", "left hand", "right hand"))
# RULE_THIEF_TABLE (DSCLOG's PROBE_THIEF_SKILL does the same in the game): a skill is AD&D's
# average for the thief level (1-17, by skill; past it as 17th) in place of the game's base + 4 a level, plus the
# game's race adjustment (Dark Sun's own numbers already), plus Dark Sun's DEX adjustment (AD&D's
# table to 19, the Dark Sun rules' past it, 9-22; none for the last three skills) in place of the
# game's DEX formula
AD_D_THIEF = ((30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 95, 99, 99, 99, 99, 99),  # pick pockets
              (25, 29, 33, 37, 42, 47, 52, 57, 62, 67, 72, 77, 82, 87, 92, 97, 99),  # open locks
              (20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 99),  # find/remove traps
              (15, 21, 27, 33, 40, 47, 55, 62, 70, 78, 86, 94, 99, 99, 99, 99, 99),  # move silently
              (10, 15, 20, 25, 31, 37, 43, 49, 56, 63, 70, 77, 85, 93, 99, 99, 99),  # hide in shadows
              (10, 10, 15, 15, 20, 20, 25, 25, 30, 30, 35, 35, 40, 40, 50, 50, 55),  # hear noise
              (85, 86, 87, 88, 90, 92, 94, 96, 98, 99, 99, 99, 99, 99, 99, 99, 99),  # climb walls
              (0, 0, 0, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 80))     # read languages
# (levels 14-17 the owner's table, 2026-11-25, for the sequel's thieves past 13th: DSCLOG2's THIEF_TABLE;
# Shattered Lands' cap stops a thief at 13th, so DSCLOG's keeps 13 rows)
DEX_FIRST = 9
DEX_ADJUST = ((-15, -10, -10, -20, -10), (-10, -5, -10, -15, -5), (-5, 0, -5, -10, 0), (0, 0, 0, -5, 0),  # 9-12
              (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 5, 0, 0, 0),  # 13-16
              (5, 10, 0, 5, 5), (10, 15, 5, 10, 10), (15, 20, 10, 15, 15),  # 17-19
              (20, 25, 12, 20, 17), (25, 27, 15, 25, 20), (27, 30, 17, 30, 22))  # 20-22


# The mod's INT adjustment to read languages (the owner's table, 2026-11-30, in the DEX table's
# steps and topping out at find/remove traps' +17): INT 8 and below as 8, above 22 as 22
INT_FIRST_READ = 8
INT_READ_ADJUST = (-15, -10, -5, 0, 0, 0, 0, 0, 0, 0, 5, 10, 12, 15, 17)  # INT 8-22


def int_read_adjustment(intelligence: int) -> int:
    """The mod's INT adjustment to a thief's read languages (DSCLOG2's RL_INT_TABLE the same)."""
    row = min(max(intelligence, INT_FIRST_READ), INT_FIRST_READ + len(INT_READ_ADJUST) - 1)
    return INT_READ_ADJUST[row - INT_FIRST_READ]


def dex_adjustment(dex: int, skill: int) -> int:
    """Dark Sun's DEX adjustment to a thief skill (DEX below 9 as 9, above 22 as 22)."""
    if skill >= len(DEX_ADJUST[0]):
        return 0
    return DEX_ADJUST[min(max(dex, DEX_FIRST), DEX_FIRST + len(DEX_ADJUST) - 1) - DEX_FIRST][skill]


# AD&D's ranger: hide in shadows and move silently by ranger level (1-17, the owner's table), the Loader's own
# (the game gives rangers no thief skills); race and DEX adjust them as a thief's
RANGER_HIDE = AD_D_THIEF[4]
RANGER_MOVE = AD_D_THIEF[3]
# AD&D's most for a thief skill after every adjustment (a ranger's too): with RULE_THIEF_TABLE,
# DSCLOG's PROBE_BELT keeps the game's chance to it, and thief_skills_now its own
THIEF_MOST = 95
# Effects that rule skills out (the chance can't come up), and ones that make a skill certain: the
# thief skill routine's effect tests (DSUN.EXE 80425h: Slowed, 47, rules out picking pockets alone)
THIEF_BLOCKED = {8: (0, 1, 2, 3, 4, 6, 7), 17: tuple(range(8)), 11: tuple(range(8)), 3: tuple(range(8)),
                 34: tuple(range(8)), 47: (0,), 20: (0, 4), 25: (4,), 49: (0, 1, 6), 19: (7,)}
THIEF_CERTAIN = {14: (2,), 23: (4,)}  # Detect Traps, Invisible
STATUS_OKAY = 1
STATUS_NEW = 0  # not yet played (the game makes it Okay when the game starts)
STATUS_ABLE = (STATUS_NEW, STATUS_OKAY)  # counted as Okay (the patched game's NEW_AS_OKAY)


def being_new(gd, rec: bytes) -> bool:
    """A party member's creature record a New character's: not yet played, or the one the creation
    screen's DONE just made (GD.making, its sheet index, from DSCLOG's GEAR_WHO), which the game
    keeps Okay until after it has written the roster's copy (the Loader's creation gear, given only
    to New characters, came too late for that copy up to 2.17). While the creation screen is up
    (GD.creating) only that one: the New record there is the screen's stand-in, whose gear the game
    replaces at DONE (it was fitted out too, its lines in the dice log before the spell picks, up to
    2.17)."""
    making = getattr(gd, "making", None)
    if making is not None and struct.unpack_from("<H", rec, CREATURE_SHEET_INDEX)[0] == making:
        return True
    if rec[CREATURE_STATUS] != STATUS_NEW:
        return False
    creating = getattr(gd, "creating", None)
    try:
        return not (callable(creating) and creating() is True)
    except (struct.error, IndexError, ValueError, AttributeError, TypeError):
        return True


# The spell's damage kinds (its flags word): the saving throw doubles the d20 against fire,
# cold and electricity, and no other kind
DOUBLED_KINDS = {0x02: "fire", 0x04: "cold", 0x80: "electricity"}


class SpellRules(NamedTuple):
    save_modifier: int  # added to every saving throw against the spell (the game's doubled d20 for
    # the fire, cold and electricity spells is gone: RULE_NO_DOUBLE, DSCLOG's SAVE_SUM)


# the Spellarcher's Fine Bow (spellarrows.py): a bow of fine make, +1 to hit, not magic (DSCLOG's FINE_HIT)
FINE_BOW_NAME = 0x173
FINE_TO_HIT = 1


class Weapon(NamedTuple):
    name: str
    count: int
    sides: int
    bonus: int
    plus: int
    material: int
    nonmagical_flag: bool  # item type flag that exempts it from material penalties

    def dice(self) -> str:
        bonus = self.bonus + self.plus
        return f"{self.count}d{self.sides}" + (f"{bonus:+d}" if bonus else "")


HALFLING_RACE = 6
HALFLING_RANGE = 1  # (a shot: a distance over 1, the Loader's halfling_range)
HALFLING_KINDS = ("sling", "staff sling")  # (specialize.KINDS': the types the Loader's halfling_sling tests)


def halfling_shot(sheet: bytes, item_type: int) -> bool:
    """A halfling's +1 with a sling or a staff sling and nothing else (the game's to-hit modifiers, 7C3E9h,
    the sequel's 8599Eh, as the Loader's halfling_range and halfling_sling make them): the attacker a
    halfling, the item type of the weapon of the attack one of HALFLING_KINDS'."""
    from . import specialize
    kind = specialize.kind_of(item_type)
    return len(sheet) > SHEET_RACE and sheet[SHEET_RACE] == HALFLING_RACE \
        and kind is not None and specialize.KINDS[kind] in HALFLING_KINDS


ELF_RACE = 3
ELF_KINDS = ("bow", "long sword", "short sword")  # (specialize.KINDS': the kinds DSCLOG's ELF_HIT tests)
ELF_OWN_TYPES: Tuple[int, ...] = ()  # (item types of no kind that count as a long sword: the sequel's Bloodletter, ravlog's)


def elf_weapon(sheet: bytes, item_type: Optional[int]) -> bool:
    """An elf's +1 with a bow, a long sword or a short sword (the user's, 2026-12-04, as a halfling's with a
    sling; DSCLOG's and DSCLOG2's ELF_HIT, always on): the attacker an elf, the item type of its weapon of one
    of ELF_KINDS (specialize.kind_of: not a spell's weapon) or one of ELF_OWN_TYPES."""
    from . import specialize
    if item_type is None or len(sheet) <= SHEET_RACE or sheet[SHEET_RACE] != ELF_RACE:
        return False
    kind = specialize.kind_of(item_type)
    return item_type in ELF_OWN_TYPES or (kind is not None and specialize.KINDS[kind] in ELF_KINDS)


class GameData:
    """Lookups into the running game's memory for one session."""

    psionic_first = PSIONIC_FIRST  # (the first psionic power's spell number: the sequel's view has its own)
    keeps_year_count = True  # (aging's year count in the game's flags 798-806: the sequel's view has none)
    STINGS: Tuple[int, ...] = (119, 177)  # the powers of a druid's beasts' stings: Poison and 30 damage (DSCLOG's SHAPE_POISON, SHAPE_VENOM)
    sequel = False  # (tyrcalendar's start year: Wake of the Ravager's view opens a year later)
    ray: Optional[int] = None  # (the ray Prismatic Spray, the sequel's, is striking with: prismatic.RAYS)
    storm_stage: Optional[int] = None  # (the stage a Storm of Vengeance, the sequel's, is at: ravpriest.STAGES)

    def __init__(self, guest: GuestMemory, ds: int, rules: Optional[int] = None):
        self.game_dir = None
        self._light_region = None
        self.staged_npc_lights = {}
        self.guest = guest
        self.ds = ds
        self.load_seg = ds - DGROUP
        if hasattr(guest, "guarded"):  # (the C runtime's check, at exit: "Null pointer assignment")
            guest.guarded["the game's data segment's start"] = (ds * 16, ds * 16 + NULL_AREA)
        # (the Loader's changes to the item lists: never mid-load). One gate a guest: the viewer
        # builds a GameData every tick, and a new gate each time would drop the pass's state and
        # might check another data segment's ranges (DiceLog.attach makes a new game's own)
        if hasattr(guest, "item_gate") and guest.item_gate is None:
            from .itemgate import ItemGate
            guest.item_gate = ItemGate(self)
        self.rules = RULES_IN_FORCE if rules is None else rules
        self.belt = BELT_IN_FORCE
        self.dance: Dict[int, int] = {}  # each party member's Battle Dancer's dance now (+1, -1: dance.py)
        self.beasts: Dict[int, str] = {}  # each druid in a beast's shape now: which (shapeshift.py) ...
        self.sting_saves: Sequence[int] = (0,) * PARTY_SIZE  # ... and what a foe adds to its save against each one's sting
        self.two_heads = None  # (whom a double spear confuses and who parries with a lotulis: twoheads.TwoHeads)
        self.proficient = None  # (what each member's proficiencies do in this fight: proficiencies.Proficiencies ...
        self.camouflaged: Collection[int] = ()  #   ... and those hidden the better for theirs)
        self.wild: Dict[int, bool] = {}  # each Wild Fury (or Gerakis) fighting wild this fight: whether its check passed (wild.py)

    def _word(self, offset: int) -> int:
        return struct.unpack("<h", self.guest.read(self.ds * 16 + offset, 2))[0]

    creation_sphere_mask = CR_SPHERE_MASK

    def creation_sphere_open(self) -> bool:
        """Whether the creation screen has no sphere marked (its mask, DS:4982h; the sequel's 42C2h): the
        screen starts with none chosen (gamepatch's cr_blank_*), and a priest's class on the sheet is
        then the game's first sphere's (air) until one is."""
        try:
            return self._word(self.creation_sphere_mask) == 0
        except Exception:
            return False

    def str_damage(self, strength: int) -> int:
        """What STRENGTH adds to melee damage: the game's table (STR_DAMAGE_TABLE, taken as the
        game's when it starts as STR_DAMAGE does), else STR_DAMAGE."""
        if 1 <= strength <= 25:
            data = self.guest.read(self.ds * 16 + STR_DAMAGE_TABLE + 1, 25)
            if len(data) == 25 and struct.unpack_from("b", data)[0] == STR_DAMAGE[1]:
                return struct.unpack_from("b", data, strength - 1)[0]
        return STR_DAMAGE.get(strength, 0)

    def creature(self, index: int) -> bytes:
        if not 0 <= index < 512:
            return b""
        return self.guest.read(far_pointer(self.guest, self.ds, CREATURES_PTR) + index * CREATURE_SIZE,
                               CREATURE_SIZE)

    def creature_name(self, index: int) -> str:
        rec = self.creature(index)
        # (stripped: a name the game makes up can end with a space, "MadDog McClure 's turn")
        name = rec[CREATURE_NAME:CREATURE_NAME + 16].split(b"\0", 1)[0].decode("cp437", "replace").strip()
        return name or f"creature {index}"

    def illusion(self, index: int) -> bool:
        """Whether creature INDEX is no one at all, whom nothing hurts or kills (the sequel's Mislead's double)."""
        return False

    def party_signature(self) -> bytes:
        """The party's names, which change when a game is loaded (from the main menu, at least)."""
        return b"".join(self.creature(i)[CREATURE_NAME:CREATURE_NAME + 16] for i in range(PARTY_SIZE))

    def combatant_creature(self, combatant: int) -> Optional[int]:
        """The creature record of one of the game's things on the map (all THINGS of them: the
        people put in later, such as Kalzith and Semyon in the pens, are past the 256th)."""
        if not 0 <= combatant < THINGS:
            return None
        kind, index = struct.unpack("<Bh", self.guest.read(
            (self.load_seg + COMBATANTS_SEG) * 16 + COMBATANTS_OFF + combatant * 3, 3))
        return index if kind == 2 and 0 <= index < 512 else None  # (as combatants(): a bad index is none)

    def in_party(self, member: int) -> bool:
        """Whether party slot MEMBER holds someone of the party now. One dropped (VIEW CHARACTER's DROP) leaves the
        creature record whole, name and all, and only loses the figure on the map (one dead or out cold keeps it).
        After the next area change its item lists are numbers of somebody else's items (2026-12-23: a guard's gear
        was put right as hers). With no figure of the party's there (between areas), a name is enough."""
        rec = self.creature(member)
        if len(rec) < CREATURE_SIZE or not rec[CREATURE_NAME]:
            return False
        figures = [self.combatant_creature(slot) == slot for slot in range(PARTY_SIZE)]
        return figures[member] or not any(figures)

    def combatants(self) -> Dict[int, int]:
        """{combatant: creature index} for every creature in the fight (or the area): all THINGS
        of the map's things (people put in later, such as Kalzith and Semyon, are past the 256th)."""
        data = self.guest.read((self.load_seg + COMBATANTS_SEG) * 16 + COMBATANTS_OFF, THINGS * 3)
        out = {}
        for combatant in range(len(data) // 3):
            kind, index = struct.unpack_from("<Bh", data, combatant * 3)
            if kind == 2 and 0 <= index < 512:
                out[combatant] = index
        return out

    def creatures(self, count: int) -> bytes:
        """The first `count` creature records, in one read."""
        return self.guest.read(far_pointer(self.guest, self.ds, CREATURES_PTR), count * CREATURE_SIZE)

    def talk_target(self) -> Optional[str]:
        """The name of the creature the current script was started on (the person being talked to),
        when it is a living, named creature outside the party."""
        combatant, = struct.unpack("<h", self.guest.read((self.load_seg + TALK_SEG) * 16 + TALK_TARGET, 2))
        if combatant < PARTY_SIZE:
            return None
        index = self.combatant_creature(combatant)
        if index is None:
            return None
        rec = self.creature(index)
        name = rec[CREATURE_NAME:CREATURE_NAME + 16].split(b"\0", 1)[0].decode("cp437", "replace").strip()
        if not name or struct.unpack_from("<h", rec, 0)[0] <= 0:
            return None
        return name

    def living_npc(self, index: int) -> bool:
        """A creature outside the party, named and alive."""
        rec = self.creature(index)
        return index >= PARTY_SIZE and len(rec) >= CREATURE_SIZE and bool(rec[CREATURE_NAME]) \
            and struct.unpack_from("<h", rec, 0)[0] > 0

    def talk_target_distance(self) -> Optional[int]:
        """How far the thing the current script was started on stands from the party's leader, in
        map units (16 a square, the larger of across and down); None when it isn't a thing."""
        combatant, = struct.unpack("<h", self.guest.read((self.load_seg + TALK_SEG) * 16 + TALK_TARGET, 2))
        if not PARTY_SIZE <= combatant < THINGS:
            return None
        x, y = struct.unpack("<HH", self.guest.read(self.ds * 16 + POSITIONS + combatant * 32, 4))
        lx, ly = self.party_position()
        if x >= 0xFFF0 or y >= 0xFFF0:  # (off the map)
            return None
        return max(abs(x - lx), abs(y - ly))

    def talk_target_creature(self) -> Optional[int]:
        """The creature index of the person being talked to (see talk_target), or None."""
        combatant, = struct.unpack("<h", self.guest.read((self.load_seg + TALK_SEG) * 16 + TALK_TARGET, 2))
        if combatant < PARTY_SIZE:
            return None
        index = self.combatant_creature(combatant)
        if index is None or index < PARTY_SIZE:
            return None
        rec = self.creature(index)
        if not rec[CREATURE_NAME] or struct.unpack_from("<h", rec, 0)[0] <= 0:
            return None
        return index

    def money(self) -> int:
        return struct.unpack("<I", self.guest.read((self.load_seg + MONEY_SEG) * 16 + MONEY, 4))[0]

    def add_money(self, amount: int, write: Optional[Callable[[int, bytes], None]] = None) -> None:
        """AMOUNT more (or less) in the purse, by WRITE (one that can take it back) or straight into the game."""
        (write or self.guest.write)((self.load_seg + MONEY_SEG) * 16 + MONEY,
                                    struct.pack("<I", max(0, self.money() + amount) & 0xFFFFFFFF))

    def flags_ready(self) -> bool:
        """The flags have a place in memory now (flag, set_flag)."""
        return bool(flags_pointer(self))

    def flag(self, n: int) -> bool:
        """Flag N (False while the flags have no place in memory: their live pointer is null before
        the game has made them, as a new game starts)."""
        flags = flags_pointer(self)
        if not flags:
            return False
        return bool(self.guest.read(flags + n // 8, 1)[0] >> (n % 8) & 1)

    def set_flag(self, n: int, on: bool = True) -> None:
        """Flag N set (or cleared); nothing while the flags have no place in memory (see flag)."""
        if not 0 <= n < FLAG_COUNT:  # (past them: another of the game's numbers, and not saved)
            raise ValueError(f"flag {n} is past the {FLAG_COUNT} a save keeps")
        flags = flags_pointer(self)
        if not flags:
            return
        at = flags + n // 8
        byte = self.guest.read(at, 1)[0]
        self.guest.write(at, bytes([byte | 1 << (n % 8) if on else byte & ~(1 << (n % 8))]))

    def number(self, n: int) -> Optional[int]:
        """Global number N (None while the numbers have no place in memory, as flag)."""
        numbers = numbers_pointer(self)
        if not numbers:
            return None
        return struct.unpack("<h", self.guest.read(numbers + n * 2, 2))[0]

    def region(self) -> int:
        """The region the party is in (its RGNxx.GFF)."""
        return self._word(REGION)

    # Formation's FR_LEAD and the native map things' feet.
    formation_leader_segment = 0x3781
    formation_feet = POSITIONS
    formation_stride = 32

    def formation_leader(self) -> int:
        address = (self.load_seg + self.formation_leader_segment) * 16 + 0x369
        leader, = struct.unpack("<H", self.guest.read(address, 2))
        return leader if leader < PARTY_SIZE else 0

    def leader_square(self) -> Tuple[int, int]:
        leader = self.formation_leader()
        feet = self.ds * 16 + self.formation_feet + leader * self.formation_stride
        x, y = struct.unpack("<HH", self.guest.read(feet, 4))
        return x >> 4, y >> 4

    def party_position(self) -> Tuple[int, int]:
        """Where the party's leader (object 0) stands on the map: x, y in 16ths of a square."""
        return struct.unpack("<HH", self.guest.read(self.ds * 16 + POSITIONS, 4))

    def thing_square(self, thing: int) -> Tuple[int, int]:
        """The square a map object (THINGS) stands on."""
        x, y = struct.unpack("<HH", self.guest.read(self.ds * 16 + POSITIONS + thing * 32, 4))
        return x >> 4, y >> 4

    def things_of(self, obj: int) -> List[int]:
        """The map objects of object OBJ, as the game's distance command finds them."""
        data = self.guest.read(self.ds * 16 + THING_OBJECT, MAP_THING_COUNT * 32)
        return [i for i in range(MAP_THING_COUNT) if struct.unpack_from("<h", data, i * 32)[0] == obj]

    def item_type_record(self, item: bytes) -> bytes:
        types = far_pointer(self.guest, self.ds, ITEM_TYPES_PTR)
        return self.guest.read(types + struct.unpack_from("<H", item, ITEM_TYPE)[0] * ITEM_TYPE_SIZE, ITEM_TYPE_SIZE)

    def combatant_name(self, combatant: int) -> str:
        index = self.combatant_creature(combatant)
        return self.creature_name(index) if index is not None else self.thing_name(combatant) or "?"

    def target_name(self, combatant: int) -> str:
        """combatant_name for what a blow is struck at: SCENERY for a thing on the map with no name of its own (the
        arena's bone fence, a door), which the game strikes when it stands before the enemy."""
        from . import locks
        name = self.breaks_at_once(combatant) or self.combatant_name(combatant)
        if name != "?" or not 0 <= combatant < THINGS:
            return name
        kind = self.guest.read((self.load_seg + COMBATANTS_SEG) * 16 + COMBATANTS_OFF + combatant * 3, 1)
        obj = self.guest.read(self.ds * 16 + locks.THING_OBJECT + combatant * locks.THING_SIZE, 2)
        return SCENERY if kind in (b"\0", b"\1", b"\5") and any(obj) else name  # (5: one with a picture that moves)

    def breaks_at_once(self, combatant: int) -> str:
        """The name of a thing that any attack breaks, whatever its d20 (the sequel's: RavGameData); "" for anything else."""
        return ""

    def thing_name(self, thing: int) -> str:
        """The name of an item among the things on the map (the Bowyer's archery target, shot at as a foe is); "" for none."""
        from .itemgate import ITEM_RECORDS
        if not 0 <= thing < THINGS:
            return ""
        kind, index = struct.unpack("<Bh", self.guest.read(
            (self.load_seg + COMBATANTS_SEG) * 16 + COMBATANTS_OFF + thing * 3, 3))
        if kind != 1 or not 0 <= index < ITEM_RECORDS:
            return ""
        name, = struct.unpack("<H", self.guest.read(far_pointer(self.guest, self.ds, ITEMS_PTR) + index * ITEM_SIZE + ITEM_NAME, 2))
        text = self.item_name(name)
        return "" if text == f"item {name}" else text

    def difficulty(self) -> int:
        return self._word(DIFFICULTY)

    def effect_deadlines(self) -> Dict[Tuple[int, int], int]:
        """Absolute expiration times from the event queue, keyed by owner and effect handle."""
        count = self._word(EVENT_COUNT)
        if not 0 < count <= 500:
            return {}
        queue = far_pointer(self.guest, self.ds, EVENT_QUEUE)
        if not queue:
            return {}
        events = self.guest.read(queue, count * EVENT_SIZE)
        if len(events) != count * EVENT_SIZE:
            return {}
        deadlines = {}
        for i in range(count):
            at, kind, owner, handle = struct.unpack_from("<iBhB", events, i * EVENT_SIZE)
            if kind == EVENT_EFFECT_ENDS:
                deadlines[(owner, handle)] = at
        return deadlines

    def effects_left(self) -> List[Tuple[Effect, Optional[int], Optional[int]]]:
        """Each active effect with its charges left (None if it has none) and its game seconds
        left (None if untimed). A timed effect sits in the game's event queue as an entry of
        type 7 holding its owner and handle (the effect's byte +7), due at a game time."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return []
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        due = self.effect_deadlines()
        now = self.game_time()
        out = []
        for i in range(count):
            rec = data[i * 10:i * 10 + 10]
            effect = Effect(*struct.unpack_from("<hh", rec), rec[6])
            at = due.get((effect.owner, rec[7]))
            charges = rec[8] or None
            spell, = struct.unpack_from("<h", rec, 4)
            spell_rec = self.spell_record(spell) if spell > 0 else b""  # (its range: the sequel's goes past 255)
            if (len(spell_rec) >= SPELL_SIZE and not PERMANENT < struct.unpack_from("<h", spell_rec, 7)[0] < 0
                    and at is None):
                # neither a spell lasting a number of uses nor timed: a permanent effect, or an
                # item's power (cast for -9999 while readied), keeps a meaningless 15 (9999's low byte)
                charges = None
            out.append((effect, charges, max(at - now, 0) if at is not None and now is not None else None))
        return out

    def effect_spells(self) -> List[Tuple[Effect, int]]:
        """Each active effect with the spell (or power) that made it."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return []
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        return [(Effect(*struct.unpack_from("<hh", data, i * 10), data[i * 10 + 6]),
                 struct.unpack_from("<h", data, i * 10 + 4)[0]) for i in range(count)]

    def effect_amounts(self) -> List[Tuple[Effect, int]]:
        """Each active effect with its record's last byte (+9): an amount some effects keep."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return []
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        return [(Effect(*struct.unpack_from("<hh", data, i * 10), data[i * 10 + 6]), data[i * 10 + 9])
                for i in range(count)]

    def effect_records(self) -> List[Tuple[Effect, int, int]]:
        """Each active effect with its spell (+4) and handle (+7): what tells one record from
        another of the same effect, owner and caster. The game puts an effect on a creature that
        has it already by taking the old record out (598:4Dh, from the effect's routine at 786F9h)
        and adding a new one (76442h). A replacement can reuse the same spell and handle.
        Its absolute expiration time is available separately from effect_deadlines()."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return []
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        return [(Effect(*struct.unpack_from("<hh", data, i * 10), data[i * 10 + 6]),
                 struct.unpack_from("<h", data, i * 10 + 4)[0], data[i * 10 + 7]) for i in range(count)]

    AID = (69, 80)  # (Extra Hit Points' effect, Aid's spell)

    def aided(self, combatant: int) -> bool:
        """COMBATANT has Aid's extra hit points: its record is there."""
        return any(e.owner == combatant and (e.id, spell) == self.AID for e, spell, _ in self.effect_records())

    def charges_left(self, owner: int, effect: int) -> int:
        """The charges left on combatant OWNER's effect EFFECT (+8 of its record), 0 if it has none
        or is gone (the game removes it as the last is used)."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return 0
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        for i in range(count):
            if struct.unpack_from("<h", data, i * 10)[0] == owner and data[i * 10 + 6] == effect:
                return data[i * 10 + 8]
        return 0

    def reply_chosen(self) -> Optional[Tuple[int, str]]:
        """The reply the player has just clicked (its place in the list, and its text), while
        the game flashes it; None the rest of the time."""
        row = self.guest.read(self.ds * 16 + REPLY_CHOSEN, 1)[0]
        if row == 0xFF:
            return None
        n = row + self.guest.read(self.ds * 16 + REPLY_SCROLL, 1)[0]
        text = self.guest.read(self.ds * 16 + REPLY_TEXTS + n * REPLY_SIZE, REPLY_SIZE)
        return n, text.split(b"\0", 1)[0].decode("cp437", "replace").strip()

    def replies_sum(self) -> int:
        """The numbers of every reply picked so far, from 1, added up in a byte (REPLY_SUM; without the patch it never
        moves). Unlike reply_chosen it stays, so an answer is known however short its flash."""
        return self.guest.read(self.ds * 16 + REPLY_SUM, 1)[0]

    def in_combat(self) -> bool:
        """The party is in a fight: the game's IN_COMBAT flag, and its own test for a fight
        (fight_on). IN_COMBAT alone stays up while the party walks spread out with no one to fight,
        as it does after every load and fight with the whole party in view (SPREAD_TICK)."""
        return self._word(IN_COMBAT) != 0 and self.fight_on()

    def party_lost(self) -> bool:
        """The game holds the fight for lost (PARTY_LOST)."""
        return self._word(PARTY_LOST) != 0

    def fight_on(self) -> bool:
        """A fight is on, as the game's rest and USE screen tell (FIGHT_STATE_ON), not merely the
        party spread out (IN_COMBAT)."""
        at = (self.ds - FIGHT_STATE_FROM_DS) * 16 + FIGHT_STATE_ON
        return struct.unpack("<H", self.guest.read(at, 2))[0] != 0

    def whose_turn(self) -> Optional[int]:
        """The combatant whose turn it is in a fight (the game's word at WHOSE_TURN)."""
        turn = self._word(WHOSE_TURN)
        return turn if 0 <= turn < THINGS else None

    def game_time(self) -> Optional[int]:
        """Game seconds since the start (60 to a round): the dword the game keeps its clock in."""
        scale = self.guest.read(self.ds * 16 + GAME_TIME_SCALE, 1)[0]
        raw = self.guest.read(far_pointer(self.guest, self.ds, GAME_TIME_PTR), 4)
        return struct.unpack("<i", raw)[0] // scale if scale and len(raw) == 4 else None

    def effects(self) -> List[Effect]:
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return []
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        return [Effect(*struct.unpack_from("<hh", data, i * 10), data[i * 10 + 6]) for i in range(count)]

    def effect_from(self, combatant: int, effect: int, spell: int) -> bool:
        """Whether COMBATANT has the effect EFFECT from the spell or power SPELL (its record's +4)."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return False
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        return any(struct.unpack_from("<h", data, at)[0] == combatant and data[at + 6] == effect
                   and struct.unpack_from("<h", data, at + 4)[0] == spell for at in range(0, count * 10, 10))

    def helpless(self, combatant: int) -> Optional[str]:
        """Why COMBATANT is helpless to the game, or None: Paralyzed (its effects' bitset, 76944h,
        bit 34) or Out Cold (its creature's +1Ch 3), the test of the save routine (79B0Ch: no roll,
        failed) and of the damage's (79C46h: what a helpless target takes, a blow's damage x2)."""
        if any(x.owner == combatant and x.id == PARALYZED_EFFECT for x in self.effects()):
            return EFFECT_NAMES[PARALYZED_EFFECT]
        creature = self.combatant_creature(combatant)
        rec = self.creature(creature) if creature is not None else b""
        return "Out Cold" if len(rec) > CREATURE_STATUS and rec[CREATURE_STATUS] == OUT_COLD else None

    def image_chance(self, combatant: int) -> int:
        """The chance (percent) of an image of COMBATANT's Mirror Images taking a blow or a foe's
        spell: 75, or 50 for one of Reflected Image with the new spells on (DSCLOG's IMAGE_CHANCE: the
        rule turned off, the helpers' 75 for every image, #547)."""
        if not self.rules & RULE_NEW_SPELLS:
            return IMAGE_CHANCE
        count = self._word(EFFECT_COUNT)
        if 0 < count <= 400:
            data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
            for i in range(count):
                owner, _, spell = struct.unpack_from("<hhh", data, i * 10)
                if owner == combatant and data[i * 10 + 6] == MIRROR_EFFECT:
                    return REFLECT_CHANCE if spell == REFLECT_SPELL else IMAGE_CHANCE
        return IMAGE_CHANCE

    def _power_dice(self, spell: int) -> str:
        """" (1d10 crushing)": a monster's power's damage dice and kinds, from its record, to tell
        it by (the game has no name for it), or ""."""
        from . import spellbook
        try:
            rule = self.spell_damage(spell)
            rec = self.spell_record(spell)
        except (struct.error, IndexError, ValueError):
            return ""
        if rule is None or len(rec) < 0x1C or rule.sides <= 1 or not rule.base_dice \
                or rule.step_dice or rule.step_bonus:
            return ""
        kinds = struct.unpack_from("<H", rec, 0x1A)[0]
        names = [name for bit, name in spellbook.DAMAGE_KINDS if kinds & bit]
        return f" ({rule.base_dice}d{rule.sides}{' ' + ', '.join(names) if names else ''})"

    def power_effect(self, spell: int) -> int:
        """The effect a monster's power puts on (its record's +19h), 0 for none."""
        try:
            rec = self.spell_record(spell)
        except (struct.error, IndexError, ValueError, OSError):
            return 0
        return struct.unpack_from("b", rec, 0x19)[0] if len(rec) > 0x19 else 0

    def _power_name(self, spell: int) -> str:
        """A monster's power, named by what its record does: the effect it puts on ("Paralysing
        attack"), else its damage's kind ("Fire attack (6d6)"); "special attack" for one that says neither."""
        dice = self._power_dice(spell)
        harms = " " in dice.strip(" ()")  # (dice with a damage kind: else they may be its time)
        effect = self.power_effect(spell)
        if effect in POWER_EFFECT_NAMES:
            return POWER_EFFECT_NAMES[effect] + (dice if harms else "")
        if harms:
            rolled, kinds = dice.strip(" ()").split(" ", 1)
            kind = kinds.split(",")[0]
            return f"{POWER_KIND_NAMES.get(kind, kind).capitalize()} attack" + (dice if "," in kinds else f" ({rolled})")
        return f"special attack{dice}"

    def power_score_parts(self, combatant: int, power: int) -> Optional[Tuple[str, int, int]]:
        """A psionic power's check score parts for COMBATANT (as the game's 5D59Dh adds them): the
        ability's name, the power's adjustment, and the user's own number for it less 1 (a party
        member's; a monster's is 1, so 0)."""
        if not 0 <= power < PSIONIC_COUNT:
            return None
        try:
            first = self.guest.read((self.load_seg + POWERS_SEG) * 16 + power * POWER_SIZE, 1)[0]
            own = 0
            if 0 <= combatant < PARTY_SIZE:
                seg, = struct.unpack("<H", self.guest.read((self.load_seg + SEGMENT_TABLE) * 16 + POWER_OWN_SELECTOR, 2))
                byte = self.guest.read(seg * 16 + POWER_OWN_OFF + combatant * POWER_OWN_STRIDE + power, 1)[0]
                own = max((byte >> 3) - 1, 0)
        except (OSError, ValueError):
            return None
        index = first & 7
        adjustment = (first >> 3) - 32 if first >> 3 > 15 else first >> 3
        return (ABILITY_NAMES[index] if index < len(ABILITY_NAMES) else f"ability {index}"), adjustment, own

    def barrier(self, spell: Optional[int], target: Optional[int]) -> Optional[int]:
        """The spell to name for one a barrier cast at TARGET: SPELL itself (the sequel's Prismatic Sphere:
        RavGameData)."""
        return spell

    def spell_name(self, spell: int) -> str:
        if PSIONIC_FIRST <= spell < PSIONIC_FIRST + PSIONIC_COUNT:
            # the psionic powers' names come first in the names list, in number order
            names = self.guest.read(self.ds * 16 + SPELL_NAMES, 0x400).split(b"\0")
            text = names[spell - PSIONIC_FIRST].decode("cp437", "replace") if spell - PSIONIC_FIRST < len(names) else ""
            return title(text) if text else f"psionic power {spell}"
        if spell in NEW_SPELLS:
            return NEW_SPELLS[spell]
        if spell in PRIEST6_SPELLS:
            return PRIEST6_SPELLS[spell]
        if spell == NPP_SAVE_RECORD:
            return "Negative Plane Protection"
        if spell in ITEM_ATTACKS:  # (the ones that can destroy an item)
            return ITEM_ATTACKS[spell].capitalize()
        if spell in POISON_POWERS:  # (a monster's poisoned hit, and a Poisoner's: kits.POISON_POWER)
            return POISON_POWERS[spell]
        if spell == TURN_UNDEAD:  # (a cleric's button on the USE screen, cast as spell 190: the game names it nowhere)
            return "Turn Undead"
        if spell == DETONATE_BLAST:
            return f"Detonate's blast{self._power_dice(spell)}"
        if spell == acidbreath.POWER:  # (the braxat's)
            return f"Acid Breath{self._power_dice(spell)}"
        if spell in (bookpowers.ROCK, bookpowers.SMASH):  # (the giants' and the obsidian golems')
            return ("Thrown Rock" if spell == bookpowers.ROCK else "Stone Splinters") + self._power_dice(spell)
        if spell > SPELL_COUNT:  # monsters' powers, such as a paralysing touch: the game names none
            return self._power_name(spell)
        if SPELL_FIRST <= spell <= SPELL_COUNT:
            info = self.load_seg * 16 + SPELL_INFO_OFF + (spell - 1) * SPELL_INFO_SIZE
            name = struct.unpack("<H", self.guest.read(info + 5, 2))[0]
            if SPELL_NAMES <= name < SPELL_NAMES_END:
                text = self.guest.read(self.ds * 16 + name, 40).split(b"\0", 1)[0].decode("cp437", "replace")
                if text:
                    return title(text)
        return f"spell {spell}"

    def energy_contained(self, combatant: int, spell: int) -> Tuple[bool, bool]:
        """What Energy Containment on COMBATANT does against SPELL (psionicbook): (the save's d20 doubled, no damage if
        made and half if failed)."""
        if not (0 <= spell < 256 and any(e.owner == combatant and e.id == ENERGY_EFFECT for e in self.effects())):
            return False, False
        rec = self.guest.read((self.load_seg + SPELLS_SEG) * 16 + SPELLS_OFF + spell * SPELL_SIZE, SPELL_SIZE)
        kinds, = struct.unpack_from("<H", rec, 0x0A)
        return bool(kinds & DOUBLED_FLAGS), bool(kinds & DOUBLED_FLAGS) and not kinds & NOT_ENERGY

    def spell_rules(self, spell: int) -> Optional[SpellRules]:
        if not 0 <= spell < 256:
            return None
        rec = self.guest.read((self.load_seg + SPELLS_SEG) * 16 + SPELLS_OFF + spell * SPELL_SIZE, SPELL_SIZE)
        if len(rec) < SPELL_SIZE:
            return None
        nibble = (rec[0x0F] >> 1) & 0x0F
        return SpellRules(nibble - 16 if nibble & 8 else nibble)

    def set_dodge(self, on: bool) -> int:
        """Mark the fire, cold and electricity spells for DEX on their saves (CATEGORY_DODGE),
        or unmark them. Returns how many records changed."""
        changed = 0
        for spell in range(SPELL_FIRST, NEW_SPELLS_END):  # (past them the game's live data)
            at = (self.load_seg + SPELLS_SEG) * 16 + SPELLS_OFF + spell * SPELL_SIZE
            rec = self.guest.read(at, SPELL_SIZE)
            if len(rec) < SPELL_SIZE:
                break
            want = on and bool(struct.unpack_from("<H", rec, 0x0A)[0] & DOUBLED_FLAGS)
            byte = rec[0x01]
            new = byte | CATEGORY_DODGE if want else byte & ~CATEGORY_DODGE
            if new != byte:
                self.guest.write(at + 0x01, bytes((new,)))
                changed += 1
        return changed

    def spell_level(self, spell: int) -> int:
        """The spell's level (the game's table of spells, 7 bytes each: SPELL_LEVELS)."""
        if not 0 <= spell < 256:
            return 0
        return self.guest.read((self.load_seg + SPELL_LEVELS_SEG) * 16 + SPELL_LEVELS_OFF + spell * 7, 1)[0]

    def spell_record(self, spell: int) -> bytes:
        """The spell's whole 32-byte record (it starts 10h before the fields SPELLS_OFF names)."""
        if not 0 <= spell < 256:
            return b""
        return self.guest.read((self.load_seg + SPELLS_SEG) * 16 + SPELLS_OFF - 0x10 + spell * SPELL_SIZE,
                               SPELL_SIZE)

    def spell_duration(self, spell: int, level: int, roll: int) -> Optional[Tuple[int, str]]:
        """(game seconds, how) for a spell cast at `level` whose duration dice came up `roll`:
        ((level + adjust) * per_level // per_levels + dice) * unit. 60 seconds are a round, and a unit
        of more is said (a turn: "2 + 1 from the dice, times 10 rounds")."""
        rec = self.spell_record(spell)
        if len(rec) < SPELL_SIZE:
            return None
        unit, = struct.unpack_from("<h", rec, 7)
        if unit <= 0:
            return None  # not timed: charges (see spell_charges), or -9999: permanent
        units, how = self._spell_amount(rec, spell, level, roll, unit)
        return units, how + (f", times {unit // 60} rounds" if unit > 60 and unit % 60 == 0 else "")

    def spell_charges(self, spell: int, level: int, roll: int) -> Optional[Tuple[int, str]]:
        """(charges, how) for an effect that lasts a number of uses rather than a time: the
        game stores a negative duration as that many charges (Stoneskin's blows, Mirror
        Image's images, Invisibility's one attack)."""
        rec = self.spell_record(spell)
        if len(rec) < SPELL_SIZE:
            return None
        unit, = struct.unpack_from("<h", rec, 7)
        if not PERMANENT < unit < 0:
            return None
        found = self._spell_amount(rec, spell, level, roll, -unit)
        return (found[0], found[1]) if found[0] > 0 else None

    def _spell_amount(self, rec: bytes, spell: int, level: int, roll: int, unit: int) -> Tuple[int, str]:
        per_level, = struct.unpack_from("<H", rec, 5)
        rule = self.spell_damage(spell)
        per_levels, adjust = (rule.per_levels, rule.adjust) if rule else (1, 0)
        levels = (max(level, 1) + adjust) * per_level // per_levels
        more = duration_bonus(spell, rec)
        total = min((levels + roll + more) * unit, 0x7FFF)
        how = []
        if per_level:
            how.append(f"{per_level} for each " + ("caster level" if per_levels == 1 else f"{per_levels} caster levels")
                       + (f" (the level counted {abs(adjust)} {'higher' if adjust > 0 else 'lower'})" if adjust else "") + f" = {levels}")
        how.append(f"{roll} from the dice")
        if more:
            how.append(f"{more} more")
        return total, " + ".join(how)

    def damage_halved_by(self, target: int, spell: int) -> Optional[str]:
        """The protection on combatant TARGET that halves SPELL's damage (as the game's damage
        routine does), or None."""
        rec = self.spell_record(spell)
        if len(rec) < SPELL_SIZE:
            return None
        kinds = struct.unpack_from("<H", rec, 0x1A)[0]
        mine = {x.id for x in self.effects() if x.owner == target}
        guarded = 0
        names = []
        for eff, bits in HALVING_EFFECTS:
            if eff in mine and kinds & bits:
                guarded |= bits
                names.append(EFFECT_NAMES[eff])
        if not guarded or kinds & ~(guarded | 0x200):
            return None
        return " and ".join(names)

    def damage_doubled_by(self, target: int, spell: int) -> Optional[str]:
        """Why the game doubles SPELL's damage on combatant TARGET (Magical Stone on an undead:
        MAGICAL_STONE_SPELL), or None."""
        if spell != MAGICAL_STONE_SPELL:
            return None
        ci = self.combatant_creature(target)
        sheet = self.sheet(ci) if ci is not None else b""
        return "Magical Stone against an undead" if len(sheet) >= SHEET_SIZE and sheet[SHEET_RACE] == UNDEAD else None

    def save_negates_damage(self, spell: int) -> bool:
        """A successful save stops all the damage (else it halves it): flag 8000h of the word at +11h."""
        rec = self.spell_record(spell)
        return len(rec) >= SPELL_SIZE and bool(struct.unpack_from("<H", rec, 0x11)[0] & 0x8000)

    def save_keeps_damage(self, spell: int) -> bool:
        """A successful save leaves the damage whole (the sequel's Spike Growth: RavGameData)."""
        return False

    def spell_damage(self, spell: int) -> Optional[SpellDamage]:
        """The damage dice of SPELL's whole record (+1Ch to +1Eh), from spell_record: so the sequel's
        powers past 255 (its own spell_record's range) have theirs too (issue #550)."""
        rec = self.spell_record(spell)
        if len(rec) < SPELL_SIZE:
            return None
        b0, b1, b2 = rec[0x1C], rec[0x1D], rec[0x1E]
        adjust = (b2 >> 4) - 16 if b2 & 0x80 else b2 >> 4
        return SpellDamage(b1 >> 3, b0 >> 5, b0 & 0x1F, (b1 & 7) or 1, adjust, b2 & 0x0F)

    def mind_affecting(self, spell: int) -> bool:
        """A mind-affecting spell (charms, fear, feeblemind...): bits 26h of the word at +11h."""
        rec = self.spell_record(spell)
        return len(rec) >= SPELL_SIZE and bool(struct.unpack_from("<H", rec, 0x11)[0] & MIND_AFFECTING)

    def spells_manual(self) -> bool:
        """Whether the game's copy has the spells as the manual describes them (gamepatch.SPELLS_MANUAL),
        told by Stinking Cloud's record's dice made 1d4 (as DSCLOG's MANUAL_ON tells it)."""
        try:
            return duration_bonus(STINKING_CLOUD, self.spell_record(STINKING_CLOUD)) == 1
        except (struct.error, IndexError, ValueError, OSError):
            return False

    def effect_amount(self, owner: int, effect: int) -> Optional[int]:
        """The amount (+9 of its entry: Strength's roll, Lower Resistance's cast level with the
        spells as the manual has them) of combatant OWNER's first EFFECT, None if it has none."""
        count = self._word(EFFECT_COUNT)
        if not 0 <= count <= 400:
            return None
        data = self.guest.read((self.load_seg + EFFECTS_SEG) * 16 + EFFECTS_OFF, count * 10)
        for i in range(count):
            if struct.unpack_from("<h", data, i * 10)[0] == owner and data[i * 10 + 6] == effect:
                return struct.unpack_from("b", data, i * 10 + 9)[0]
        return None

    def sting_save(self, caster: int, spell: int) -> List[Tuple[int, str]]:
        """What a foe adds to its save against the sting of druid CASTER's beast, as [(amount, why)] (the helpers' SHAPE_SAVE)."""
        amount = self.sting_saves[caster] if caster in self.beasts and spell in self.STINGS else 0
        return [(amount, "a druid's sting")] if amount else []

    def save_modifiers(self, target: int, caster: int, spell: int, save: int) -> List[Tuple[int, str]]:
        """What the game adds to a saving throw's d20 (besides the spell's own modifier), as
        [(amount, why), ...]: the target's rings (with the patched game), effects, class, race
        and WIS or CON, and whether the caster is evil or can see the target."""
        ti, ci = self.combatant_creature(target), self.combatant_creature(caster)
        if ti is None:
            return []
        rec, sheet, creature = self.spell_record(spell), self.sheet(ti), self.creature(ti)
        if len(rec) < SPELL_SIZE or len(sheet) < SHEET_SIZE or len(creature) < CREATURE_SIZE:
            return []
        category, = struct.unpack_from("<H", rec, 0x11)
        kinds, = struct.unpack_from("<H", rec, 0x1A)
        area = rec[0x17] != 0xFF  # a spell with an area (a table entry for it)
        effects = self.effects()
        mine = {x.id for x in effects if x.owner == target}
        theirs = {x.id for x in effects if x.owner == caster} if caster != target else set()
        caster_sheet = self.sheet(ci) if ci is not None else b""
        out: List[Tuple[int, str]] = []
        out += self.protection(ti) + self.displaced(ti) + self.arachnida(ti, save) + self.sting_save(caster, spell)
        from . import kits
        for kid in self.kit_ids(ti):
            if kits.save(kid, spell):
                out.append((kits.save(kid, spell), kits.name(kid)))
        from . import robes
        robe = robes.save(self.robe_worn(ti)[0], spell)
        if robe:
            out.append((robe, self.robe_name(ti)))
        if EFFECT_SAVE_PENALTY in mine:
            out.append((-1, EFFECT_NAMES[EFFECT_SAVE_PENALTY]))
        if spell == SPOOK_SPELL and self.rules & RULE_NEW_SPELLS and len(caster_sheet) >= SHEET_SIZE:
            places = range(3)
            preserver = max((caster_sheet[SHEET_LEVELS + p] for p in places
                             if caster_sheet[SHEET_CLASSES + p] == PRESERVER), default=0)
            thief = max((caster_sheet[SHEET_LEVELS + p] for p in places
                         if caster_sheet[SHEET_CLASSES + p] == THIEF), default=0)
            shinobi = kits.SHINOBI in self.kit_ids(ci)
            wizard = max((caster_sheet[SHEET_LEVELS + p] for p in places
                          if caster_sheet[SHEET_CLASSES + p] in (PRESERVER, WIZARD_NEW_CLASS)), default=0)
            rogue = not shinobi and kits.rogue_casts(thief, bool(self.rules & RULE_ADND_TABLES), wizard)
            penalty = kits.spook_penalty(preserver, thief if shinobi else 0, thief if rogue else 0)
            if penalty:
                out.append((penalty, "Spook (the caster's levels)"))
        if EFFECT_SPIRIT_ARMOR in mine and save != PPD_SAVE:
            out.append((3, EFFECT_NAMES[EFFECT_SPIRIT_ARMOR]))
        if EFFECT_BARKSKIN in mine:
            out.append((1, EFFECT_NAMES[EFFECT_BARKSKIN]))
        manual = (BLUR_EFFECT in mine or FIRE_SHIELD_EFFECT in mine) and self.spells_manual()
        if manual and BLUR_EFFECT in mine:  # (DSCLOG's BLUR_SITE)
            out.append((BLUR_SAVE, EFFECT_NAMES[BLUR_EFFECT]))
        if EFFECT_BLESSED in mine:
            out.append((1, EFFECT_NAMES[EFFECT_BLESSED]))
        if category & FEAR_CATEGORY and EFFECT_BRAVE in mine:
            out.append((4, "Cloak of Bravery"))
        if EFFECT_PROT_EVIL in mine and len(caster_sheet) >= SHEET_SIZE and caster_sheet[0x1A] in EVIL_ALIGNMENTS:
            out.append((2, "Prot Evil against an evil caster"))
        for bit, eff, amount in ((0x80, EFFECT_PROT_LIGHTNING, 4), (0x04, EFFECT_PROT_COLD, 3),
                                 (0x02, EFFECT_PROT_FIRE, 3)):
            if kinds & bit and eff in mine:
                out.append((amount, EFFECT_NAMES[eff]))
        if manual and kinds & 0x06 and FIRE_SHIELD_EFFECT in mine:  # (fire or cold: DSCLOG's FSHIELD_SITE)
            out.append((FIRE_SHIELD_SAVE, EFFECT_NAMES[FIRE_SHIELD_EFFECT]))
        prayer = next((x for x in effects if x.id == EFFECT_PRAYER and x.owner == target), None)
        if prayer is not None:
            source = self.combatant_creature(prayer.caster)
            same = source is not None and self.creature(source)[CREATURE_SIDE] == creature[CREATURE_SIDE]
            out.append((1 if same else -1, "Prayer"))
        if not area and caster != target:
            undead_caster = len(caster_sheet) >= SHEET_SIZE and caster_sheet[SHEET_RACE] == UNDEAD
            if EFFECT_BLIND in theirs:
                out.append((4, "the caster is Blind"))
            elif EFFECT_DETECT_INVIS not in theirs and (EFFECT_INVISIBLE in mine
                                                         or (EFFECT_INVIS_UNDEAD in mine and undead_caster)):
                out.append((4, "Invisible to the caster"))
        if kinds & 0x82 and any(self.class_level(ti, c) for c in DRUID_CLASSES):
            out.append((2, "druid against fire and electricity"))
        if self.class_level(ti, PSIONICIST) and category & SAVE_PSIONICIST_CATEGORY:
            out.append((2, "psionicist against the mind"))
        abilities = creature[CREATURE_ABILITIES:CREATURE_ABILITIES + 6]
        if category & SAVE_WIS_CATEGORY:
            wis = abilities[4]
            adjust = struct.unpack("b", self.guest.read(self.ds * 16 + SAVE_WIS + wis, 1))[0] if wis < 26 else 0
            if adjust:
                out.append((adjust, f"WIS {wis}"))
        if category & CATEGORY_DODGE:  # (the game's rule; see CATEGORY_DODGE)
            dex = abilities[1]
            adjust = -struct.unpack("b", self.guest.read(self.ds * 16 + DEX_AC + dex, 1))[0] if dex < 26 else 0
            if adjust:
                out.append((adjust, f"DEX {dex} dodging"))
        given = self._race_part(out, sheet[SHEET_RACE], abilities[2], save, spell, kinds)
        if save == PPD_SAVE:
            con = abilities[2]
            adjust = struct.unpack("b", self.guest.read(self.ds * 16 + SAVE_CON + con, 1))[0] if con < 26 else 0
            if given:
                adjust = 0  # (the racial bonus in its place: DSCLOG's CON_SAVE)
            if adjust:
                out.append((adjust, f"CON {con}"))
        return [(amount, why) for amount, why in out if amount]

    def race_wizard(self, spell: int) -> bool:
        """Whether SPELL is a wizard spell, for a dwarf's or halfling's racial save bonus (RACE_SAVE)."""
        return 0 <= spell <= RACE_WIZARD_LAST or spell in RACE_NEW_WIZARD

    def _race_part(self, out: List[Tuple[int, str]], race: int, con: int, save: int, spell: Optional[int],
                   kinds: int) -> bool:
        """A dwarf's or halfling's racial bonus added to OUT as the patched game adds it (RACE_SAVE: Dark
        Sun's with RULE_CON, else the game's CON x 2 / 7 on the paralysis/poison/death save); True when
        Dark Sun's was given (CON's adjustment then none)."""
        if race not in (DWARF, HALFLING):
            return False
        who = f"{'dwarf' if race == DWARF else 'halfling'} CON {con}"
        if not self.rules & RULE_CON:
            if save == PPD_SAVE:
                out.append((con * 2 // 7, who))
            return False
        wizard = spell is not None and self.race_wizard(spell)
        if not race_save_counts(save, spell, kinds, wizard):
            return False
        out.append((race_bonus(race, con), who))
        return True

    def magic_resistance(self, combatant: int) -> Optional[int]:
        """The base magic resistance (percent) on a creature's character sheet."""
        index = self.combatant_creature(combatant)
        if index is None:
            return None
        sheet = struct.unpack_from("<H", self.creature(index), CREATURE_SHEET_INDEX)[0]
        return self.guest.read(far_pointer(self.guest, self.ds, SHEETS_PTR) + sheet * SHEET_SIZE
                               + SHEET_MAGIC_RESISTANCE, 1)[0]

    def items_readable(self, creature: int) -> bool:
        """Whether a creature's items read as items: each name plain text and its type in the table.
        Before the game has loaded its item tables (the main menu, character creation) the pointers
        lead to other data, and the names come out as noise (\"Wooden GF╨╢...\")."""
        try:
            for _, item, typ in self._worn(creature):
                index = struct.unpack_from("<H", item, ITEM_NAME)[0]
                if not 0 <= index < 0x400 or len(typ) != ITEM_TYPE_SIZE:
                    return False
                rec = self.guest.read(far_pointer(self.guest, self.ds, ITEM_NAMES_PTR) + index * ITEM_NAME_SIZE,
                                      ITEM_NAME_SIZE)
                if not plain_name(rec.split(b"\0", 1)[0]):
                    return False
        except (struct.error, IndexError, ValueError):
            return False
        return True

    def item_name(self, name_index: int) -> str:
        if 0 <= name_index < 0x400:
            rec = self.guest.read(far_pointer(self.guest, self.ds, ITEM_NAMES_PTR) + name_index * ITEM_NAME_SIZE,
                                  ITEM_NAME_SIZE)
            raw = rec.split(b"\0", 1)[0]
            if plain_name(raw):  # (not noise read before the game has its tables: items_readable)
                return raw.decode("ascii")
        return f"item {name_index}"

    def sheet(self, creature: int) -> bytes:
        """The character sheet of a creature (party members and monsters alike)."""
        rec = self.creature(creature)
        if len(rec) < CREATURE_SIZE:
            return b""
        index = struct.unpack_from("<H", rec, CREATURE_SHEET_INDEX)[0]
        return self.guest.read(far_pointer(self.guest, self.ds, SHEETS_PTR) + index * SHEET_SIZE, SHEET_SIZE)

    def spell_slots(self, member: int) -> List[Tuple[str, List[Tuple[int, int, int]]]]:
        """A party member's spell slots: [(kind, [(spell level, left, most), ...]), ...] for
        the kinds of magic (Wizard, Priest) their classes cast, at the spell levels their class
        levels reach. (The game gives WIS's bonus slots at spell levels the class can't cast yet
        too: no use to them, so not shown.) A level is shown when the class levels reach it with the kit's
        rule or without it: a Crusader's 1 fewer leaves a 7th-level cleric no 4th-level slot of the class's
        own, but WIS's is still cast there (the sequel's Terrannus, 2026-11-29: SPELLS LEFT with no line)."""
        out = []
        for kind, bit in MAGIC_KINDS:
            left = self.guest.read(self.ds * 16 + SLOTS_LEFT[kind] + member * SLOTS_STRIDE, SPELL_LEVELS + 1)
            levels = [(lvl, left[lvl], self.max_spell_slots(member, bit, lvl)) for lvl in range(1, SPELL_LEVELS + 1)
                      if self.max_spell_slots(member, bit, lvl, wis=False)
                      or self.max_spell_slots(member, bit, lvl, wis=False, kit=False)]
            if levels:
                out.append((kind, levels))
        return out

    def max_spell_slots(self, member: int, bit: int, spell_level: int, wis: bool = True, kit: bool = True) -> int:
        """The slots the game gives on resting (its routine at 5E0ACh in DSUN.EXE): for each class
        casting this kind of magic, rules from its tables applied to the class level and then WIS.
        A rule word: bits 8-11 the most it gives, bits 4-7 one more than the spell level it
        starts below, bit 0 how odd values round. A human's later (dual) classes count only while
        their level is below the first class's. Without `wis`, the class levels' alone. Then the
        kit's (kits.slot_level, kits.slots), as DSCLOG's PROBE_SLOT_LEVEL and PROBE_SLOTS (without `kit`, not)."""
        if member < 4 and self.slots_test_switch():
            return 19
        sheet = self.sheet(member)
        if len(sheet) < SHEET_SIZE:
            return 0
        ability = self.creature(member)[CREATURE_ABILITIES + 4]
        magic = self.guest.read((self.load_seg + CLASS_MAGIC_SEG) * 16 + CLASS_MAGIC_OFF, 4 * 32)
        from . import kitpages, kits, tables
        kids = self.kit_ids(member) if kit else []
        total = 0
        for n in range(3):  # (an Elementalist's slots behind for its own class alone)
            own = kitpages.kit_at(sheet, n) if kit and self.rules & RULE_KITS and kitpages.kit_awake(sheet, n) else 0
            cls, level = sheet[SHEET_CLASSES + n], kits.slot_level(own, sheet[SHEET_LEVELS + n])
            if not cls or cls >= 32 or not magic[cls * 4] & bit:
                continue
            if n and sheet[SHEET_RACE] == HUMAN and level >= sheet[SHEET_LEVELS]:
                continue
            rules = self.guest.read(self.ds * 16 + SLOT_CLASS_RULES + cls, 1)[0]
            ours = self.adnd_slots(cls, level, spell_level)
            if ours is not None:  # (AD&D's for the level, the game's for WIS: DSCLOG's PROBE_ADND_SLOTS)
                total += ours
                rules >>= 4
            for value in ((ability,) if wis else ()) if ours is not None else ((level, ability) if wis else (level,)):
                if not rules:
                    break
                word, = struct.unpack("<H", self.guest.read(self.ds * 16 + SLOT_RULES + (rules & 0x0F) * 2, 2))
                start, odd, most = ((word >> 4) & 0x0F) - 1, word & 1, (word >> 8) & 0x0F
                count = value - (value + odd) // 2 - (spell_level + start)
                if count == 1 and (value & 1) == odd:
                    count += 1
                total += min(max(count, 0), most)
                rules >>= 4
        for kid in kids:
            total = kits.slots(kid, bit, kitpages.kit_level(sheet, kid), spell_level, total, True)
        if bit == 1 and spell_level <= 7 and self.rogue_illusions(member, sheet):
            total += kits.high_row(self.class_level(member, THIEF), False)[spell_level - 1]
        return self.robe_slots(member, bit, spell_level, total)

    def slots_test_switch(self) -> bool:
        """The game's own test switch in its slot routine, on: 19 slots of everything for the party
        (SL's a DS word at 1164h; the sequel's its own, RavGameData's)."""
        return self._word(SLOTS_ALL_19) == 1

    def adnd_slots(self, cls: int, level: int, spell_level: int) -> Optional[int]:
        """AD&D's slots for a class's level (tables.slots; always on), None for a class with the game's."""
        from . import tables
        return tables.slots(cls, level, spell_level)

    def robe_slots(self, member: int, bit: int, spell_level: int, total: int) -> int:
        """TOTAL slots at SPELL_LEVEL with the member's worn robe's (the Veiled Robe's one more:
        robes.slots, DSCLOG's PROBE_SLOTS)."""
        from . import robes
        plus, power = self.robe_worn(member)
        return robes.slots(plus, bit, spell_level, total, power)

    def robe_worn(self, member: int) -> Tuple[int, int]:
        """The plus and the magical power of the robe the member has on (robes.py), 0 and 0 with none."""
        from . import robes
        rec = robes.worn_robe(self._worn(member))
        return (struct.unpack_from("b", rec, ITEM_PLUS)[0], item_power(rec)) if rec else (0, 0)

    def robe_name(self, member: int) -> str:
        """The name of the robe the member has on."""
        from . import robes
        return self.item_name(struct.unpack_from("<H", robes.worn_robe(self._worn(member)), ITEM_NAME)[0])

    def class_level(self, creature: int, cls: int) -> int:
        """The creature's level in one class: 0 if it hasn't that class, or while it is a human's old one
        resting (the games' routine, SL 5D504h, the sequel's 61CACh, with oldclass.py's patches)."""
        from . import oldclass
        return oldclass.level(self.sheet(creature), cls)

    def class_asleep(self, creature: int, cls: int) -> bool:
        """Whether class CLS is a human's old one, resting until the new class's level passes its own."""
        sheet = self.sheet(creature)
        return cls in sheet[SHEET_CLASSES:SHEET_CLASSES + 3] and not self.class_awake(creature, (cls,))

    def class_awake(self, creature: int, classes) -> bool:
        """Whether the creature has one of CLASSES (game class numbers) whose abilities it has now: a human's
        earlier class sleeps until the new class's level passes its own (specialize.active_classes, the
        weapon specs' rule; the player guide's dual-classing). The Loader's own uses of a thief's or a
        ranger's skills (stealth in a fight, picking pockets) wait for it: issue #568."""
        from . import specialize
        sheet = self.sheet(creature)
        if len(sheet) < SHEET_SIZE:
            return False
        return any(c in classes for c, _ in specialize.active_classes(sheet))

    def effect_caster_level(self, creature: int, spell: int) -> Optional[int]:
        """The level a spell effect counts as having been cast at, as Dispel Magic weighs it (the
        game's routine at 81B16h): the caster's best level in a class sharing a sphere with the
        spell, rangers 7 levels less (a Seeker 5, a Justifier 9: kits.ranger_cast_drop), a Shinobi's
        wizard spells its thief level less 5 (kits.cast_level), any other thief's illusions past 20th its
        thief level less 14 (kits.rogue_cast_level). None for
        psionic powers and monsters' own powers."""
        if spell in PRIEST6_MASKS:  # (the 6th-level priest spells: their rows' masks, DSCLOG's)
            spheres = PRIEST6_MASKS[spell]
        elif not 0 < spell < PSIONIC_FIRST and spell not in NEW_SPELLS:
            return None
        else:
            spheres, = struct.unpack("<I", self.guest.read(
                (self.load_seg + SPELL_SPHERES_SEG) * 16 + SPELL_SPHERES_OFF + spell * SPELL_SPHERES_SIZE, 4))
        classes = self.guest.read((self.load_seg + CLASS_MAGIC_SEG) * 16 + CLASS_MAGIC_OFF, 4 * 20)
        from . import kitpages, kits
        kids = self.kit_ids(creature)
        sheet = self.sheet(creature)
        if len(sheet) >= SHEET_SIZE:  # (an Elementalist's second sphere: DSCLOG's PROBE_EL_CAST)
            for kid in kids:
                spheres = kits.spell_spheres(kid, kitpages.kit_class_of(sheet, kid), kits.second_sphere(kid, sheet),
                                             spheres)
        ranger_kit = next((k for k in kids if k in (kits.SEEKER, kits.JUSTIFIER)), 0)
        drop = kits.ranger_cast_drop(ranger_kit)  # (the game's 7)
        best = 0
        for cls in range(1, 20):
            if struct.unpack_from("<I", classes, cls * 4)[0] & spheres:
                level = self.class_level(creature, cls)
                if cls in RANGER_CLASSES:  # (no more than AD&D's 9, a Seeker's 11, a Justifier's 7: past
                    # SL's levels, DSCLOG2's RANGER_MOST)
                    level = min(kits.ranger_cast_most(ranger_kit), level - drop)
                best = max(best, level)
        thief = self.class_level(creature, THIEF)
        for kid in kids:
            best = kits.cast_level(kid, spell, best, thief)
        if self.rogue_illusions(creature, sheet):
            best = kits.rogue_cast_level(spell, best, thief)  # (a thief's illusions past 20th: DSCLOG2's SH_CAST)
        return best

    def rogue_illusions(self, creature: int, sheet: bytes) -> bool:
        """Whether CREATURE, its character sheet SHEET, casts a thief's illusions past 20th (kits.rogue_casts; a Shinobi
        has its kit's own spells)."""
        from . import kits
        return len(sheet) >= SHEET_SIZE and kits.SHINOBI not in self.kit_ids(creature) and kits.rogue_casts(
            self.class_level(creature, THIEF), bool(self.rules & RULE_ADND_TABLES),
            max((sheet[SHEET_LEVELS + p] for p in range(3)
                 if sheet[SHEET_CLASSES + p] in (PRESERVER, WIZARD_NEW_CLASS)), default=0))

    def thief_skill_parts(self, creature: int, skill: int) -> Optional[List[Tuple[str, int]]]:
        """What a thief skill's chance (percent) is made of, before armour, effects and the
        situation: [(what, amount), ...], or None for a character without thief levels."""
        sheet = self.sheet(creature)
        rec = self.creature(creature)
        if len(sheet) < SHEET_SIZE or len(rec) < CREATURE_SIZE or not 0 <= skill < len(THIEF_SKILLS):
            return None
        level = self.class_level(creature, THIEF)
        if not level:
            return None
        table = self.guest.read((self.load_seg + THIEF_TABLE_SEG) * 16, THIEF_ARMOUR + 8)
        signed_byte = lambda offset: struct.unpack_from("b", table, offset)[0]
        race, dex = sheet[SHEET_RACE], rec[CREATURE_ABILITIES + 1]
        parts = [(f"thief level {level}", AD_D_THIEF[skill][min(level, len(AD_D_THIEF[0])) - 1])]
        if 1 <= race <= 8:
            parts.append((RACE_NAMES[race], signed_byte(THIEF_RACE + race * 8 + skill)))
        parts.append((f"DEX {dex}", dex_adjustment(dex, skill)))  # (Dark Sun's table: RULE_THIEF_TABLE)
        if skill == READ_LANGUAGES:
            intelligence = rec[CREATURE_ABILITIES + 3]
            parts.append((f"INT {intelligence}", int_read_adjustment(intelligence)))
        return [(what, n) for what, n in parts if n or what == parts[0][0]]

    def thief_skills(self, creature: int) -> List[Tuple[str, int]]:
        """[(skill, chance before armour and the situation), ...] for a thief, else []: the skills
        the game ever rolls, and move silently (hide in shadows and read languages never are)."""
        out = []
        for skill in ROLLED_SKILLS:
            name = THIEF_SKILLS[skill]
            parts = self.thief_skill_parts(creature, skill)
            if parts is None:
                return []
            out.append((name, sum(n for _, n in parts)))
        return out

    def thief_penalty_slots(self) -> Tuple[int, ...]:
        """The slots where anything at all brings the thief skills' equipment penalty: the game's
        list, as it is in memory (THIEF_PENALTY_SLOTS if it can't be read)."""
        data = self.guest.read((self.load_seg + THIEF_TABLE_SEG) * 16 + THIEF_PENALTY_LIST, 16)
        slots = []
        for (slot,) in struct.iter_unpack("<H", data):
            if slot >= PENALTY_LIST_END:  # (as the game's loop: 13 and up end it)
                return tuple(slots)
            slots.append(slot)
        return THIEF_PENALTY_SLOTS  # (no end: not the game's list)

    def ranger_level(self, creature: int) -> int:
        return max((self.class_level(creature, cls) for cls in RANGER_CLASSES), default=0)

    def outdoors(self, creature: int) -> bool:
        """A party member stands under the open sky (stealth.daylight, its combatant its own number):
        the Military Scout's skills, the Rescuer's cures (DSCLOG's KIT_OUTDOORS)."""
        from . import stealth
        try:
            return creature < PARTY_SIZE and stealth.daylight(self, creature)
        except (struct.error, IndexError, ValueError):
            return False

    def ranger_skill_parts(self, creature: int, skill: int) -> Optional[List[Tuple[str, int]]]:
        """A ranger's hide in shadows (4) or move silently (3), as thief_skill_parts: AD&D's
        chance for the ranger level, the race's and DEX's adjustments. None without ranger levels."""
        sheet, rec = self.sheet(creature), self.creature(creature)
        from . import kits
        level = self.ranger_level(creature) if len(sheet) >= SHEET_SIZE else 0
        avenger = not level and len(sheet) >= SHEET_SIZE and kits.AVENGER in self.kit_ids(creature)
        if avenger:  # (a Wilderness Avenger: 5 a level of its best class)
            level = max(sheet[SHEET_LEVELS:SHEET_LEVELS + 3])
        if not level or len(rec) < CREATURE_SIZE or skill not in (3, 4):
            return None
        table = self.guest.read((self.load_seg + THIEF_TABLE_SEG) * 16, THIEF_ARMOUR + 8)
        signed_byte = lambda offset: struct.unpack_from("b", table, offset)[0]
        race, dex = sheet[SHEET_RACE], rec[CREATURE_ABILITIES + 1]
        parts = [(f"ranger level {level}", (RANGER_HIDE if skill == 4 else RANGER_MOVE)[min(level, len(RANGER_HIDE)) - 1])]
        if avenger:
            parts = [(f"ranger as a Wilderness Avenger, level {level}", kits.AVENGER_STEALTH * level)]
        if 1 <= race <= 8:
            parts.append((RACE_NAMES[race], signed_byte(THIEF_RACE + race * 8 + skill)))
        parts.append((f"DEX {dex}", dex_adjustment(dex, skill)))
        for kid in self.kit_ids(creature):
            if kits.stealth(kid):  # (a Stalker's)
                parts.append((kits.name(kid), kits.stealth(kid)))
        return [(what, n) for what, n in parts if n or what.startswith("ranger")]

    def gear_skill(self, creature: int, skill: int, chance: int) -> int:
        """CHANCE at moving silently (3) or hiding in shadows (4) with what the character wears,
        as the stealth rule's rolls count it (stealth.turn): with the cloak, boots and belt switch
        (BELT_IN_FORCE), a worn cloak's or boots' bonus, to no more than stealth.MOST; the Cloak or
        Boots of Elvenkind's chance, if better (the cloak's under the open sky)."""
        from . import stealth
        if skill not in (3, 4):
            return chance
        slot, elven, best, bonus = (CLOAK_SLOT, ELVEN_CLOAK_TYPE, stealth.ELVEN_HIDE_OUT, stealth.CLOAK_HIDE) \
            if skill == 4 else (FOOT, ELVEN_BOOTS_TYPE, stealth.ELVEN_QUIET, self.boots_quiet(creature))
        if stealth.wears(self, creature, elven, slot):
            return max(chance, best)
        if self.belt and any(item[ITEM_SLOT] == slot for _, item, _ in self._worn(creature)):
            return max(chance, min(stealth.MOST, chance + bonus))
        return chance

    def boots_quiet(self, creature: int) -> int:
        """What the boots a character wears add to moving silently (stealth.BOOTS_QUIET; the sequel's own Boots
        more: RavGameData's)."""
        from . import stealth
        return stealth.BOOTS_QUIET

    def climb_gear(self, creature: int) -> int:
        """What a character's gear adds to climbing walls: nothing in Shattered Lands (the sequel's Gloves +3:
        RavGameData's)."""
        return 0

    def ranger_skill_now(self, creature: int, skill: int, gear: bool = True) -> Optional[int]:
        """A ranger's chance as it stands, to no more than THIEF_MOST: effects that rule hiding out
        or make it certain count as for a thief (no equipment penalty); with GEAR, a worn cloak's or boots' (gear_skill).
        None without ranger levels."""
        parts = self.ranger_skill_parts(creature, skill)
        if parts is None:
            return None
        ids = {e.id for e in self._mine(creature, self.effects())}
        if any(skill in THIEF_CERTAIN.get(e, ()) for e in ids):
            return 100
        if self.creature(creature)[CREATURE_STATUS] not in STATUS_ABLE or any(skill in THIEF_BLOCKED.get(e, ()) for e in ids):
            return 0
        chance = min(THIEF_MOST, sum(n for _, n in parts))
        if gear:
            chance = self.gear_skill(creature, skill, chance)
        return max(0, min(255, chance))

    def ranger_skills_now(self, creature: int) -> List[Tuple[str, int]]:
        """[(skill, chance), ...]: a ranger's move silently and hide in shadows as they stand
        (the stealth rule's, with what it wears), or [] without ranger levels."""
        out = [(THIEF_SKILLS[skill], self.ranger_skill_now(creature, skill)) for skill in (3, 4)]
        return [(name, n) for name, n in out if n is not None]

    def thief_skills_now(self, creature: int, skills: Tuple[int, ...] = ROLLED_SKILLS,
                         gear: bool = True) -> List[Tuple[str, int]]:
        """[(skill, chance), ...] for the skills the game rolls, as they stand now: with the
        equipment penalty, a worn belt's bonus (BELT_IN_FORCE), the kits', to no more than
        THIEF_MOST (as DSCLOG's PROBE_BELT), with GEAR a worn cloak's or boots'
        (gear_skill), 0 for a skill an effect rules out (or when the thief isn't Okay or New, or wears armour that isn't light: thief_heavy), 100
        for one an effect makes certain. Not the situation's bonus (a hard lock...). [] for
        someone without thief levels. `skills`: which (numbers in THIEF_SKILLS)."""
        rec = self.creature(creature)
        if len(rec) < CREATURE_SIZE:
            return []
        table = self.guest.read((self.load_seg + THIEF_TABLE_SEG) * 16 + THIEF_ARMOUR, 8)
        slots = self.thief_penalty_slots()
        penalty = any(item[ITEM_SLOT] in slots for _, item, _ in self._worn(creature))
        ids = {e.id for e in self._mine(creature, self.effects())}
        okay = rec[CREATURE_STATUS] in STATUS_ABLE and not self.thief_heavy(creature)
        belt = self.belt and any(item[ITEM_SLOT] == WAIST for _, item, _ in self._worn(creature))
        from . import kits
        kids = self.kit_ids(creature)
        out = []
        for skill in skills:
            parts = self.thief_skill_parts(creature, skill)
            if parts is None:
                return []
            chance = sum(n for _, n in parts) - (table[skill] if penalty and len(table) == 8 else 0)
            if belt and skill in BELT_SKILLS:
                chance += BELT_BONUS
            if skill == CLIMB_WALLS:
                chance += self.climb_gear(creature)
            outdoors = self.outdoors(creature) if kits.SCOUT in kids else False
            for kid in kids:  # (an Assassin's, a Swashbuckler's...: no less than 0, as DSCLOG's PROBE_BELT)
                if kits.thief_skill(kid, skill, outdoors):
                    chance = max(0, chance + kits.thief_skill(kid, skill, outdoors))
            chance = min(THIEF_MOST, chance)
            if gear:
                chance = self.gear_skill(creature, skill, chance)
            if any(skill in THIEF_CERTAIN.get(e, ()) for e in ids):
                chance = 100
            elif not okay or any(skill in THIEF_BLOCKED.get(e, ()) for e in ids):
                chance = 0
            out.append((THIEF_SKILLS[skill], max(0, min(255, chance))))
        return out

    def item_label(self, item: bytes, typ: bytes) -> str:
        """"Metal Long Sword +1": an item's material (when it has one), name and plus."""
        material = typ[0x08] & 0x0F if len(typ) == ITEM_TYPE_SIZE else len(MATERIALS)
        if len(typ) == ITEM_TYPE_SIZE and typ[0x08] & NO_MATERIAL_BIT and not material:
            material = len(MATERIALS)  # a ring, a body...: no material to name
        plus = struct.unpack("b", item[ITEM_PLUS:ITEM_PLUS + 1])[0]
        name = self.item_name(struct.unpack_from("<H", item, ITEM_NAME)[0])
        if plus and not name.endswith(f"{plus:+d}"):  # (a name such as "Sling +2" has it)
            name += f" {plus:+d}"
        return (f"{MATERIALS[material]} " if material < len(MATERIALS) else "") + name

    def party_items(self) -> List["ItemSeen"]:
        """Every item a party member has, worn or carried (itemwatch.py watches them)."""
        out = []
        for member in range(PARTY_SIZE):
            rec = self.creature(member)
            if len(rec) < CREATURE_SIZE or not rec[CREATURE_NAME]:
                continue
            for index, item, typ in self._worn(member):
                slot = item[ITEM_SLOT]
                out.append(ItemSeen(index, member, self.creature_name(member),
                                    worn_slot_name(slot),
                                    self.item_label(item, typ), struct.unpack_from("<H", item, ITEM_TYPE)[0],
                                    bytes(item), bytes(typ)))
        return out

    def item_record(self, index: int) -> bytes:
        """An item's record by number, whoever has it now."""
        items = far_pointer(self.guest, self.ds, ITEMS_PTR)
        return self.guest.read(items + index * ITEM_SIZE, ITEM_SIZE)

    def equipment(self, creature: int) -> List[Tuple[Optional[str], str]]:
        """A creature's items: [(slot it's worn in or None if only carried, "Leather Chest Armor"), ...],
        worn items first, in the game's slot order."""
        out = [(item[ITEM_SLOT], self.item_label(item, typ)) for _, item, typ in self._worn(creature)]
        out.sort(key=lambda x: (worn_slot_name(x[0]) is None, x[0]))
        return [(worn_slot_name(slot), name) for slot, name in out]

    def worn_in(self, creature: Optional[int], slot: int) -> List[bytes]:
        """The item records a creature wears in SLOT (an index of EQUIP_SLOTS)."""
        if creature is None:
            return []
        return [item for _, item, _ in self._worn(creature) if item[ITEM_SLOT] == slot]

    def wears_type(self, creature: Optional[int], item_type: int, slot: int) -> bool:
        """Whether a creature wears an item of ITEM_TYPE in SLOT."""
        return any(struct.unpack_from("<H", item, ITEM_TYPE)[0] == item_type for item in self.worn_in(creature, slot))

    def _worn(self, creature: int, lists: Tuple[int, ...] = CREATURE_ITEM_LISTS):
        """(item number, item record, type record) for each of a creature's items (in LISTS, the
        record's item lists: all three by default); none of one dropped from the party (in_party)."""
        rec = self.creature(creature)
        if len(rec) < CREATURE_SIZE or (creature < PARTY_SIZE and not self.in_party(creature)):
            return
        things = (self.load_seg + COMBATANTS_SEG) * 16 + COMBATANTS_OFF
        items = far_pointer(self.guest, self.ds, ITEMS_PTR)
        types = far_pointer(self.guest, self.ds, ITEM_TYPES_PTR)
        seen = set()
        for field in lists:
            thing, = struct.unpack_from("<H", rec, field)
            if thing >= NO_ITEM:
                continue
            kind, index = struct.unpack("<Bh", self.guest.read(things + thing * 3, 3))
            if kind != THING_ITEM:
                continue
            while 0 <= index < NO_ITEM and index not in seen and len(seen) < 100:
                seen.add(index)
                item = self.guest.read(items + index * ITEM_SIZE, ITEM_SIZE)
                typ = self.guest.read(types + struct.unpack_from("<H", item, ITEM_TYPE)[0] * ITEM_TYPE_SIZE,
                                      ITEM_TYPE_SIZE)
                yield index, item, typ
                index, = struct.unpack_from("<h", item, ITEM_NEXT)

    def _mine(self, creature: int, effects: List[Effect]) -> List[Effect]:
        """The effects on a creature (effects name combatants)."""
        combatants = {c for c, i in self.combatants().items() if i == creature}
        if creature < PARTY_SIZE:
            combatants.add(creature)  # the party's combatant numbers are theirs
        return [e for e in effects if e.owner in combatants]

    def side_of(self, rec: bytes) -> Optional[int]:
        """The side the creature record REC stands on, None when it isn't one."""
        return rec[CREATURE_SIDE] if len(rec) > CREATURE_SIDE else None

    def is_foe(self, rec: bytes) -> bool:
        """Whether the creature record REC stands on the foes' side, as the game's own test for a fight's end has it."""
        return self.side_of(rec) == SIDE_FOES

    def _prayer(self, creature: int, mine: List[Effect]) -> Optional[int]:
        """+1 under a Prayer from its own side, -1 from the other side's, None without."""
        prayer = next((e for e in mine if e.id == EFFECT_PRAYER), None)
        if prayer is None:
            return None
        source = self.combatant_creature(prayer.caster)
        same = source is not None and self.side_of(self.creature(source)) == self.side_of(self.creature(creature))
        return 1 if same else -1

    def effect_level(self, creature: int, effect_id: int) -> Optional[int]:
        """The level an effect counts at on a creature, as the game's 598:52h sums it for Enlarge's
        damage and the armour spells' AC: each such effect on it at its caster's level (as Dispel
        Magic weighs it), added up; None without one."""
        combatants = {c for c, i in self.combatants().items() if i == creature}
        if creature < PARTY_SIZE:
            combatants.add(creature)
        level = None
        for effect, spell in self.effect_spells():
            if effect.owner in combatants and effect.id == effect_id:
                caster = self.combatant_creature(effect.caster)
                level = (level or 0) + (self._cast_level(caster, spell) if caster is not None else 0)
        return level

    def _cast_level(self, creature: int, spell: int) -> int:
        """The level the game's 81B16h gives an effect of SPELL cast by CREATURE: a spell's as
        effect_caster_level; a psionic power's (to 171) its psionicist level; Turn Undead's its best
        of classes 1-4; anything else's the best of its sheet's three levels."""
        level = self.effect_caster_level(creature, spell)
        if level is not None:
            return level
        if PSIONIC_FIRST <= spell < 0xAC:
            return self.class_level(creature, PSIONICIST)
        if spell == TURN_UNDEAD:
            return max(self.class_level(creature, cls) for cls in range(1, 5))
        sheet = self.sheet(creature)
        return max(struct.unpack_from("<3b", sheet, SHEET_LEVELS)) if len(sheet) >= SHEET_SIZE else 0

    def enlarge_level(self, creature: int) -> int:
        """The level Enlarge counts at on a creature, its melee damage +10% a level (DSUN 7C211h),
        though the game lets only one on at a time; 0 without one."""
        return self.effect_level(creature, ENLARGE_EFFECT) or 0

    def flesh_armor_strength(self, creature: int) -> Optional[int]:
        """How far below 10 the Flesh Armor on a creature puts its AC: what the power check rolled, which
        the helpers keep in the effect's record (+9: SHARED_flesh_armor), or the psionicist levels where
        the record has none (put on before the helpers kept it); None without one."""
        rolled = self.flesh_armor_rolled(creature)
        return rolled or self.effect_level(creature, EFFECT_FLESH_ARMOR) or rolled

    def flesh_armor_rolled(self, creature: int) -> Optional[int]:
        """What the power check rolled for the Flesh Armor on a creature (1 to 8, below AC 10), 0 where
        its record holds nothing of the kind (a fight saved before the helpers kept it); None without one."""
        combatants = {c for c, i in self.combatants().items() if i == creature}
        if creature < PARTY_SIZE:
            combatants.add(creature)
        for effect, amount in self.effect_amounts():
            if effect.owner in combatants and effect.id == EFFECT_FLESH_ARMOR:
                return amount if amount <= FLESH_ARMOR_BEST else 0
        return None

    def armour_spells_ac(self, creature: int) -> Dict[int, int]:
        """The AC each armour spell on a creature gives (effect id -> AC), as the effects' part of
        the game's AC routine (7C557h) works it out from the effect's level: Barkskin at most
        6 - level/4, Flesh Armor at most 10 - its strength (flesh_armor_strength), Magical Vestments 5, 1 better for each 3
        levels above 5. The armour's own is kept where it is better."""
        out = {}
        for effect_id, ac in ((EFFECT_BARKSKIN, lambda n: 6 - n // 4),
                              (EFFECT_VESTMENTS, lambda n: 5 - ((n - 5) // 3 if n > 5 else 0))):
            level = self.effect_level(creature, effect_id)
            if level is not None:
                out[effect_id] = ac(level)
        flesh = self.flesh_armor_strength(creature)
        if flesh is not None:
            out[EFFECT_FLESH_ARMOR] = 10 - flesh
        return out

    def save_gear(self, creature: int) -> List[Tuple[int, str]]:
        """What worn gear adds to every save whatever the spell (saves_now): rings and a cloak of
        protection (protection), and a robe +2's +1 (not the Ashen Robe's: against spells only)."""
        protection = self.protection(creature) + self.displaced(creature)
        from . import robes
        if self.robe_worn(creature)[0] >= robes.VEILED_PLUS:
            protection = protection + [(1, self.robe_name(creature))]
        return protection

    def saves_now(self, creature: int) -> List[SaveNow]:
        """The five saves as the d20 roll needed now: the sheet's number less the modifiers the
        game's saving throw adds whatever the spell (rings, Blessed, Prayer, Barkskin, Spirit
        Armor, the save penalty, and CON on paralysis/poison/death saves). The rest depend on
        the spell or the caster (WIS against the mind, Protection from Fire...): see save_modifiers."""
        sheet, rec = self.sheet(creature), self.creature(creature)
        if len(sheet) < SHEET_SIZE or len(rec) < CREATURE_SIZE:
            return []
        mine = self._mine(creature, self.effects())
        ids = {e.id for e in mine}
        prayer = self._prayer(creature, mine)
        protection = self.save_gear(creature)
        con = rec[CREATURE_ABILITIES + 2]
        out = []
        for save in range(1, 6):
            parts: List[Tuple[int, str]] = []
            parts += protection + self.arachnida(creature, save)
            if EFFECT_SAVE_PENALTY in ids:
                parts.append((-1, EFFECT_NAMES[EFFECT_SAVE_PENALTY]))
            if EFFECT_SPIRIT_ARMOR in ids and save != PPD_SAVE:
                parts.append((3, EFFECT_NAMES[EFFECT_SPIRIT_ARMOR]))
            if EFFECT_BARKSKIN in ids:
                parts.append((1, EFFECT_NAMES[EFFECT_BARKSKIN]))
            if EFFECT_BLESSED in ids:
                parts.append((1, EFFECT_NAMES[EFFECT_BLESSED]))
            if prayer is not None:
                parts.append((prayer, "Prayer"))
            given = False
            if save in (PPD_SAVE, RSW_SAVE):  # (Dark Sun's racial bonus whatever the spell: rod, staff
                # and wand alone; against poison and wizard spells it is save_modifiers')
                given = self._race_part(parts, sheet[SHEET_RACE], con, save, -1, 0)
            if save == PPD_SAVE:
                adjust = struct.unpack("b", self.guest.read(self.ds * 16 + SAVE_CON + con, 1))[0] if con < 26 else 0
                if given:
                    adjust = 0
                if adjust:
                    parts.append((adjust, f"CON {con}"))
            parts = [(n, why) for n, why in parts if n]
            base = sheet[SHEET_SAVES + save - 1]
            out.append(SaveNow(base, min(20, max(2, base - sum(n for n, _ in parts))), parts))
        return out

    def weapon_hits(self, creature: int, unarmed: bool = False, *, include_natural: bool = False) -> List[WeaponHit]:
        """THAC0 with each weapon the creature has ready (right hand, left hand, missile), as the
        game's attack works it out before the target is known (not from behind or backstabbing,
        nor the target's Blur); unarmed (item -1) when it has none, and with UNARMED when it has
        none for melee (a bow alone: hand to hand it fights with its fists, hitchance.py)."""
        rec = self.creature(creature)
        if len(rec) < CREATURE_SIZE:
            return []
        base = struct.unpack("b", rec[CREATURE_THAC0:CREATURE_THAC0 + 1])[0]
        mine = self._mine(creature, self.effects())
        ids = {e.id for e in mine}
        common = [(EFFECT_NAMES[eid], n) for eid, n in HIT_EFFECTS if eid in ids]
        if any(self.effect_from(e.owner, CONTROLLED_EFFECT, CONTROL_BODY_SPELL) for e in mine if e.id == CONTROLLED_EFFECT):
            common.append(("Control Body", CONTROL_BODY_TO_HIT))
        prayer = self._prayer(creature, mine)
        if prayer is not None:
            common.append(("Prayer", prayer))
        from . import kits
        kids, shield = self.kit_ids(creature), self.holds_shield(creature)
        strength, dex = rec[CREATURE_ABILITIES], rec[CREATURE_ABILITIES + 1]
        table = lambda off, score: struct.unpack("b", self.guest.read(self.ds * 16 + off + score, 1))[0] \
            if score < 26 else 0
        weapons = []
        places = {}
        for place, (index, item, typ) in enumerate(self._worn(creature)):
            slot = item[ITEM_SLOT]
            if slot in WEAPON_HANDS + (MISSILE_SLOT,) and typ[0x0C] and typ[0x0D]:  # it has damage dice
                weapons.append((index, item, typ, slot))
                places[index] = place
        two_weapons = all(self.melee_weapon_in(creature, hand) for hand in WEAPON_HANDS)
        out = []
        order = {WEAPON_HANDS[0]: 0, WEAPON_HANDS[1]: 1, MISSILE_SLOT: 2}
        for index, item, typ, slot in sorted(weapons, key=lambda w: order[w[3]]):
            missile = slot == MISSILE_SLOT
            parts = [("DEX", table(DEX_MISSILE, dex))] if missile else [("STR", table(STR_TO_HIT, strength))]
            parts += common
            plus = struct.unpack("b", item[ITEM_PLUS:ITEM_PLUS + 1])[0]
            material = typ[0x08] & 0x0F
            if plus:
                parts.append(("weapon", plus))
            elif not typ[0x08] & 0x80 and material in MATERIAL_TO_HIT:
                parts.append((MATERIALS[material].lower(), MATERIAL_TO_HIT[material]))
            if two_weapons and not missile:
                parts.append(self.two_weapons(creature, slot))
            skill = 0
            halves = typ[0x0B] if missile else None  # (the game's rate of fire: the weapon's own)
            # the kit's (DSCLOG's KIT_TO_HIT, KIT_EXTRA): a Ravager's, a Brute's, an Arena Champion's,
            # a Ghetto Fighter's with a dagger, a Battle Dancer's dance, a Wilderness Avenger's 1
            from . import specialize as spec
            kind = spec.kind_of(struct.unpack_from("<H", item, ITEM_TYPE)[0])
            for kid in kids:
                kit = kits.champion(kid, shield, not missile)[0] \
                    + (kits.melee(kid, bool(typ[0x0F] & 0x40), kind, two_weapons) if not missile and not typ[0] & 2 else 0) \
                    + kits.extra(kid, self.dance.get(creature, 0)) \
                    + (kits.missile_to_hit(kid, kind, self.outdoors(creature)) if missile else 0) \
                    + kits.ghetto_to_hit(kid, kind)
                if kit:
                    parts.append((kits.name(kid), kit))
            war_kid, war = kits.war_hit(self.sheet(creature), kind, base, True, bool(self.rules & RULE_KITS))
            if war:  # (DSCLOG's WAR_HIT: a warrior's THAC0 with the kit's chosen weapon)
                parts.append((f"{kits.name(war_kid)} (a warrior's THAC0)", war))
            if creature in self.wild:  # (DSCLOG's WILD_TO_HIT: a Wild Fury, or Gerakis, whatever the check)
                parts.append(("Wild Fighting", kits.WILD_TO_HIT_MOD))
            if self.proficient is not None:  # (Tactics and the like: DSCLOG's PROF_HIT_T)
                parts += self.proficient.to_hit(creature, None, None, self.proficient.number)
                parts += self.proficient.close(creature, struct.unpack_from("<H", item, ITEM_TYPE)[0], missile)
            if missile and halfling_shot(self.sheet(creature), struct.unpack_from("<H", item, ITEM_TYPE)[0]):
                parts.append(("halfling", 1))
            if struct.unpack_from("<H", item, ITEM_NAME)[0] == FINE_BOW_NAME:  # (DSCLOG's FINE_HIT)
                parts.append(("fine", FINE_TO_HIT))
            if elf_weapon(self.sheet(creature), struct.unpack_from("<H", item, ITEM_TYPE)[0]):  # (ELF_HIT)
                parts.append(("elf", 1))
            from . import sizes
            blade, blade_name = sizes.blade_bonus(struct.unpack_from("<H", item, ITEM_TYPE)[0], self.sheet(creature), b"")
            parts.append((blade_name, blade))  # (the Spiritual Hammer's level: DSCLOG's SPELL_BLADES)
            from . import proficiencies, specialize  # (weapon specialization: DSCLOG's PROBE_ATTACKS)
            item_type = struct.unpack_from("<H", item, ITEM_TYPE)[0]  # (KIND stays the weapon kind)
            skill = specialize.skill(self.sheet(creature), item_type)
            parts.append((specialize.SKILL_NAMES.get(skill, ""), specialize.to_hit(skill)))
            if missile:
                halves = specialize.missile_attacks(halves, skill, item_type, self.sheet(creature))
            elif skill == specialize.EXPERT and self.sheet(creature)[SHEET_ATTACKS] <= 2:
                # (a Battle Mage's expertise: DSCLOG's EXPERT_HALVES)
                halves = specialize.expert_attacks(self.sheet(creature)[SHEET_ATTACKS], skill, self.sheet(creature))
            if not missile and self.rules & RULE_KITS:  # (a Crusader's or Mind Warrior's extra attacks)
                have = self.sheet(creature)[SHEET_ATTACKS] if halves is None else halves
                if kits.warrior_attacks(have, self.sheet(creature), True) != have:
                    halves = kits.warrior_attacks(have, self.sheet(creature), True)
            sheet = self.sheet(creature)
            if missile and kind == kits.CHATKCHA and len(sheet) > SHEET_RACE and sheet[SHEET_RACE] == kits.THRI_KREEN:
                # (a thri-kreen's chatkcha, 2/1 as in AD&D: DSCLOG's OWN_THROWS)
                halves = (typ[0x0B] if halves is None else halves) + kits.OWN_THROWS_MORE
            if missile and (typ[0x0B] if halves is None else halves) < MISSILE_LEAST:
                # (every missile at least one a round: DSCLOG's MISSILE_LEAST, DSCLOG2's MISSILE_FLOOR)
                halves = MISSILE_LEAST
            if not missile and self.wild.get(creature):
                # (Wild Fighting, its check passed: 1 more attack a round in melee; DSCLOG's WILD_HALVES)
                halves = (self.sheet(creature)[SHEET_ATTACKS] if halves is None else halves) + kits.WILD_HALVES
            works = 0 if self.proficient is None else self.proficient.of(creature).flags
            if works & proficiencies.PF_MORE and skill >= specialize.SPECIAL:  # (PROF_ATTACKS_T)
                halves = (typ[0x0B] if missile else self.sheet(creature)[SHEET_ATTACKS]) if halves is None else halves
                halves += proficiencies.RELENTLESS_HALVES
            if not missile and slot == WEAPON_HANDS[1]:
                # (AD&D's two weapons: the off hand one a round, the extra attacks the main hand's;
                # DSCLOG's OFF_HAND_HALVES)
                have = self.sheet(creature)[SHEET_ATTACKS] if halves is None else halves
                if have > 2:
                    halves = 2
                if have >= 2 and works & proficiencies.PF_OFF_HAND and skill >= specialize.EXPERT:
                    halves = 3  # (Off-hand Expertise: PROF_OFF_T)
            speed = next((how for these, how in SPEED_EFFECTS if ids.intersection(these)), None)
            if speed:
                # (the game's attack, after all the rest: Hasted twice the attacks, Slowed half,
                # rounded down, at 5883Ah; its speed from these effects: SPEED_EFFECTS)
                have = (typ[0x0B] if missile else self.sheet(creature)[SHEET_ATTACKS]) if halves is None else halves
                halves = have * 2 if speed == "x2" else have // 2
            parts = [(why, n) for why, n in parts if n]
            out.append(WeaponHit(index, slot, self.item_label(item, typ), base - sum(n for _, n in parts), parts,
                                 skill, halves, struct.unpack_from("<H", item, ITEM_TYPE)[0],
                                 struct.unpack_from("<H", typ, 4)[0], typ[0x0A], places[index]))
        if include_natural or not out or unarmed and all(h.slot == MISSILE_SLOT for h in out):
            parts = [("STR", table(STR_TO_HIT, strength))] + common
            if self.rules & RULE_NEW_SPELLS and CLAW_EFFECT in ids:
                parts.append((EFFECT_NAMES[CLAW_EFFECT], 1))  # (DSCLOG's NS_FIST)
            if creature not in self.beasts:  # (DSCLOG's KITS_NATURAL; a druid's beast has them in its THAC0: shapeshift.py)
                for kid in kids:
                    kit = kits.champion(kid, shield, True)[0] + kits.melee(kid, False) \
                        + kits.extra(kid, self.dance.get(creature, 0)) + kits.ghetto_to_hit(kid, None)
                    if kit:
                        parts.append((kits.name(kid), kit))
                if creature in self.wild:
                    parts.append(("Wild Fighting", kits.WILD_TO_HIT_MOD))
                if self.proficient is not None:
                    parts += self.proficient.to_hit(creature, None, None, self.proficient.number)
                    parts += self.proficient.close(creature, None, False)
            parts = [(why, n) for why, n in parts if n]
            out.append(WeaponHit(-1, -1, "unarmed", base - sum(n for _, n in parts), parts))
        return out

    def two_weapons(self, creature: int, slot: int, head: Optional[str] = None) -> Tuple[str, int]:
        """The to-hit adjustment for an attack with the weapon in SLOT while two are ready (in
        melee), and what it's called. The game's: its DEX table for initiative, sign flipped and
        never below 0 (a bonus at DEX 5 or less). With RULE_TWO_WEAPONS, AD&D's: -2 main hand,
        -4 off hand, plus the DEX reaction adjustment, never above 0. Rangers: none, but with the
        rule only in light armour (DSCLOG's RG_TWO), a Justifier in any; a Twin-blade (kits.py) none with the rule, in
        light armour too. HEAD ("main" or "off"): the cahulaks' head of that name with RULE_CAHULAKS,
        AD&D's whatever RULE_TWO_WEAPONS, with nothing in the other hand (DSCLOG's CAH_ADJUST)."""
        dex = self.creature(creature)[CREATURE_ABILITIES + 1]
        sheet = self.sheet(creature)
        ranger = len(sheet) >= SHEET_FLAGS + 2 and struct.unpack_from("<H", sheet, SHEET_FLAGS)[0] & SHEET_FLAG_RANGER
        hand = f"cahulaks, {head} head" if head else "off hand" if slot == WEAPON_HANDS[1] else "main hand"
        from . import kits
        if ranger and kits.JUSTIFIER in self.kit_ids(creature):
            return f"two weapons, {hand} (Justifier)", 0  # (in any armour)
        light = not self.heavy_armour_worn(creature)
        if ranger and light:
            return f"two weapons, {hand} (ranger)", 0
        kids = self.kit_ids(creature)
        for kid in (kits.TWIN_BLADE, kits.BATTLE_DANCER):
            if light and kid in kids:
                return f"two weapons, {hand} ({kits.name(kid)})", 0
        if head:
            base = -4 if head == "off" else -2
        elif slot not in WEAPON_HANDS or not self.melee_weapon_in(creature, sum(WEAPON_HANDS) - slot):
            return "two weapons", 0  # not a hand's weapon, or nothing to fight with in the other hand
        else:
            base = TWO_WEAPON_PENALTY.get(slot, -2)
        for kid in kids:  # (a Ghetto Fighter's: none in the main hand, -2 in the off hand)
            if kits.two_weapon_base(kid, base) != base:
                base, hand = kits.two_weapon_base(kid, base), f"{hand}, {kits.name(kid)}"
        much = min(0, base + self.dex_initiative(dex))
        if kits.BRUTE in kids and not head:  # (a half-giant's two greatweapons: past AD&D's, whatever the DEX)
            much, hand = much - kits.BRUTE_TWO, f"{hand}, {kits.name(kits.BRUTE)}"
        return f"{hand} at DEX {dex}" if head else f"two weapons, {hand} at DEX {dex}", much

    def armour_piece(self, typ: bytes) -> bool:
        """An item type ARMOUR_WORN counts: restrict.is_armour's, and the Chitinward's three pieces
        (DSCLOG's BRACERS_AX tells the bracers and robes by their types alone, #528)."""
        from . import restrict
        return len(typ) > 0x0F and (restrict.is_armour(typ) or restrict.is_chitin(typ))

    def worn_armour_names(self, creature: int) -> List[str]:
        """Only pieces counted by armour_worn, excluding robes and jewellery."""
        return [self.item_label(item, typ) for _, item, typ in self._worn(creature)
                if item[ITEM_SLOT] in ARMOUR_SLOTS and self.armour_piece(typ)]

    def armour_worn(self, creature: int) -> bool:
        """Armour worn (DSCLOG's ARMOUR_WORN), a helm too: an armour piece (armour_piece: not a
        shield, nor bracers or a robe) on the arms, legs, head or chest."""
        return any(item[ITEM_SLOT] in ARMOUR_SLOTS and self.armour_piece(typ)
                   for _, item, typ in self._worn(creature))

    def armour_ready(self, creature: int) -> bool:
        """armour_worn, or, for a monster none of whose items is in place yet (every item's slot byte
        past EQUIP_SLOTS: one that hasn't fought yet, its gear as it was loaded), an armour piece
        among them: the game puts its gear on as it first fights, before the AC routine weighs an
        attack on it (a Draxan in Wake of the Ravager's Tyr ambush: its brigandine's three pieces in
        slots 14-16 until then, at 9, 6 and 0 by its first attacker's swing; a gladiator's AC a fifth
        of its level better with armour on, so the chance shown before its first fight was 1 too
        easy, 2026-11-25)."""
        if self.armour_worn(creature):
            return True
        gear = list(self._worn(creature)) if creature >= PARTY_SIZE else []
        return bool(gear) and all(worn_slot_name(item[ITEM_SLOT]) is None for _, item, _ in gear) \
            and any(self.armour_piece(typ) for _, _, typ in gear)

    def heavy_armour_worn(self, creature: int) -> bool:
        """Armour worn that isn't light (not leather, and of a material: DSCLOG's HEAVY_WORN),
        a helm too: an armour piece (not a shield, nor bracers or a robe) on the arms, legs, head
        or chest."""
        from . import kits, restrict
        slots = {EQUIP_SLOTS.index(s) for s in ("arm", "legs", "head", "chest")}
        return any(item[ITEM_SLOT] in slots and len(typ) > 0x0F and restrict.is_armour(typ)
                   and typ[8] & 0x4F not in (kits.LEATHER, kits.NO_MATERIAL_BIT)
                   for _, item, typ in self._worn(creature))

    def melee_weapon_in(self, creature: int, slot: int) -> bool:
        """A melee weapon (its type's class 1, as the game counts weapons ready) in SLOT: not
        a shield, a bow or a sling."""
        return any(item[ITEM_SLOT] == slot and len(typ) > 0x0A and typ[0x0A] == 1
                   for _, item, typ in self._worn(creature))

    def missile_type(self, item_type: Optional[int]) -> bool:
        """A missile weapon's item type (its +00h, bit 2), as DSCLOG's KIT_MELEE tells one."""
        if item_type is None or not 0 <= item_type < 0x200:
            return False
        typ = self.guest.read(far_pointer(self.guest, self.ds, ITEM_TYPES_PTR) + item_type * ITEM_TYPE_SIZE, 1)
        return bool(typ[0] & 2)

    def two_handed_type(self, item_type: Optional[int]) -> bool:
        """An item type that takes both hands (its +0Fh, 40h), as DSCLOG's KIT_MELEE tells one."""
        if item_type is None or not 0 <= item_type < 0x200:
            return False
        typ = self.guest.read(far_pointer(self.guest, self.ds, ITEM_TYPES_PTR) + item_type * ITEM_TYPE_SIZE, ITEM_TYPE_SIZE)
        return len(typ) > 0x0F and bool(typ[0x0F] & 0x40)

    def holds_shield(self, creature: int) -> bool:
        """A shield in a hand (as DSCLOG's PROT_SCAN finds one)."""
        return any(len(typ) == ITEM_TYPE_SIZE and typ[0] & TYPE_SHIELD and item[ITEM_SLOT] in WEAPON_HANDS
                   for _, item, typ in self._worn(creature))

    def wears_boots(self, creature: int) -> bool:
        """Something worn on the feet (with the Options' rule, a move more in a fight)."""
        return any(item[ITEM_SLOT] == FOOT for _, item, _ in self._worn(creature))

    def ring_plus(self, creature: int) -> int:
        """The pluses of the rings a creature wears (see RING_TYPE), and of a cloak of
        protection (CLOAK_TYPE)."""
        total = 0
        for _, item, _ in self._worn(creature):
            plus = struct.unpack("b", item[ITEM_PLUS:ITEM_PLUS + 1])[0]
            kind, slot = struct.unpack_from("<H", item, ITEM_TYPE)[0], item[ITEM_SLOT]
            if plus > 0 and (kind == RING_TYPE and slot in FINGERS or kind == CLOAK_TYPE and slot == CLOAK_SLOT):
                total += plus
        return total

    def item_save(self, item: int, armour: bool) -> Optional["ItemSave"]:
        """What item ITEM needs on a d20 against the acid or corroding touch: the game's number
        (None: armour with no magical power, destroyed without a roll) and AD&D's (ACID_SAVES)."""
        rec = self.guest.read(far_pointer(self.guest, self.ds, ITEMS_PTR) + item * ITEM_SIZE, ITEM_SIZE)
        if len(rec) < ITEM_SIZE:
            return None
        kind = struct.unpack_from("<H", rec, ITEM_TYPE)[0]
        typ = self.guest.read(far_pointer(self.guest, self.ds, ITEM_TYPES_PTR) + kind * ITEM_TYPE_SIZE, ITEM_TYPE_SIZE)
        if len(typ) < ITEM_TYPE_SIZE:
            return None
        plus = struct.unpack("b", rec[ITEM_PLUS:ITEM_PLUS + 1])[0]
        # (SL's byte read signed, as the game's acid check does, 7AC41h; the sequel's word, 7D0A3h, #526)
        power = struct.unpack("b", rec[ITEM_POWER:ITEM_POWER + 1])[0] if POWER_BYTES == 1 else item_power(rec)
        material = typ[0x08] & 0x0F
        if typ[0x08] & NO_MATERIAL_BIT and not material:
            material = 6
        name, adnd = ACID_SAVES.get(material, ACID_SAVES[4])
        adnd -= plus + (1 if power else 0)
        own = (10 - power if power else None) if armour else 8 - plus
        return ItemSave(self.item_label(rec, typ), name, own, adnd, plus, bool(power))

    # a Cloak of Displacement's power (an item's word, a spell one past its number) and where it is kept: the
    # sequel's its own (ravlog)
    DISPLACEMENT_POWER, DISPLACEMENT_WORD = 153, 0x02

    def displaced(self, creature: int) -> List[Tuple[int, str]]:
        """A Cloak of Displacement's +2 on every save, as protection's list: worn on the back, its Displacement
        on its wearer (DSCLOG's CLOAK_SAVE)."""
        if EFFECT_DISPLACEMENT not in {e.id for e in self._mine(creature, self.effects())}:
            return []
        if any(item[ITEM_SLOT] == CLOAK_SLOT and struct.unpack_from("<H", item, self.DISPLACEMENT_WORD)[0]
               == self.DISPLACEMENT_POWER for _, item, _ in self._worn(creature)):
            return [(DISPLACED_SAVE, "Cloak of Displacement")]
        return []

    ARACHNIDA_POWER = 118  # (Free Action's; the sequel's its own, in the same word: ravlog)

    def arachnida(self, creature: int, save: int) -> List[Tuple[int, str]]:
        """A Cloak of Arachnida's +4, as protection's list, on the paralysis/poison/death save alone: worn on the
        back, its power Free Action (DSCLOG's CLOAK_SAVE)."""
        if save == PPD_SAVE and any(item[ITEM_SLOT] == CLOAK_SLOT and struct.unpack_from(
                "<H", item, self.DISPLACEMENT_WORD)[0] == self.ARACHNIDA_POWER for _, item, _ in self._worn(creature)):
            return [(ARACHNIDA_SAVE, "Cloak of Arachnida")]
        return []

    def protection(self, creature: int) -> List[Tuple[int, str]]:
        """What the creature's rings and cloak of protection add to its saving throws, as
        [(amount, why), ...]. The game's (with the patched game): every worn one's plus, as
        "Ring of Protection". The mod's (RULE_PROTECTION), AD&D's: the better ring only, and the
        cloak only without magical or metal armour (helms too) and without a shield."""
        rings, cloak, blocked = [], 0, False
        for _, item, typ in self._worn(creature):
            plus = struct.unpack("b", item[ITEM_PLUS:ITEM_PLUS + 1])[0]
            kind, slot = struct.unpack_from("<H", item, ITEM_TYPE)[0], item[ITEM_SLOT]
            if kind == RING_TYPE:
                if slot in FINGERS and plus > 0:
                    rings.append(plus)
            elif kind == CLOAK_TYPE:
                if slot == CLOAK_SLOT and plus > 0:
                    cloak = plus
            elif kind in (BRACERS_TYPE, ROBE_TYPE):
                pass  # (not armour)
            elif len(typ) == ITEM_TYPE_SIZE:
                if typ[0] & TYPE_SHIELD:
                    blocked |= slot in WEAPON_HANDS
                elif slot in ARMOUR_SLOTS and typ[0x0F] & 0x80:
                    blocked |= plus > 0 or typ[0x08] & 0x4F == MATERIALS.index("Metal")
        out = [(max(rings), "Ring of Protection")] if rings else []
        if cloak and not blocked:
            out.append((cloak, "Cloak of Protection"))
        return out

    def kit_ids(self, creature: int) -> List[int]:
        """With kits, the creature's kits that count (kitpages.kit_ids: awake), else []."""
        if not self.rules & RULE_KITS:
            return []
        from . import kitpages
        return kitpages.kit_ids(self.sheet(creature))

    def own_race(self, creature: int) -> int:
        """With kits, the race of one of the game's own party given a feature of its own
        (kits.own_race: Gerakis, K'ratchek, Cilla), else 0."""
        if not self.rules & RULE_KITS:
            return 0
        from . import kits
        return kits.own_race(self.sheet(creature))

    def path_finder(self) -> bool:
        """A party member up (New or Okay) is a Wayfinder: the party's Path-finder (DSCLOG's
        PATH_UP: kits.PATH_INITIATIVE)."""
        from . import kits
        for m in range(PARTY_SIZE):
            rec = self.creature(m)
            if len(rec) > CREATURE_STATUS and rec[CREATURE_STATUS] <= 1 and kits.WAYFINDER in self.kit_ids(m):
                return True
        return False

    def kit(self, creature: int) -> Optional[str]:
        """With kits, the kits the creature took (kitpages.KITS), the oldest class's first, then the
        features of its own of one of the game's own party (kits.OWN_FEATURES), or None; an
        Elementalist's with its second sphere ("Elementalist (water)"), a kit asleep with the
        level its class sleeps till."""
        if not self.rules & RULE_KITS:
            return None
        from . import kitpages, kits
        sheet = self.sheet(creature)
        names = []
        for kid, place, awake in kitpages.kits_of(sheet):
            name = kitpages.name_of(kid)
            second = kits.second_sphere(kid, sheet)
            if second is not None:
                name = f"{name} ({SPHERE_NAMES[second]})"
            if not awake:  # (a human's who has changed class)
                name += (f", dormant until the {CLASS_NAMES[sheet[SHEET_CLASSES]].split(' (')[0].lower()} level "
                         f"passes {sheet[SHEET_LEVELS + place]}")
            names.append(name)
        names += kits.own_features(sheet)  # (the games' own parties': Gerakis...)
        return "; ".join(names) or None

    def specializations(self, creature: int) -> List[Tuple[str, str]]:
        """With weapon specialization, (kind, skill) for each weapon kind the creature has chosen:
        "specialized", "mastery", "grand mastery", "expertise", a Swashbuckler's "weapon of choice",
        or "not yet" for a dual-classed warrior whose warrior class isn't back yet; then a ranger's
        bow, chosen or not (DSCLOG's EF_LINES_OF)."""
        from . import specialize
        sheet = self.sheet(creature)
        if len(sheet) < SHEET_SIZE:
            return []
        names = {**specialize.SKILL_NAMES, specialize.EXPERT: "expertise",
                 specialize.PLAIN: specialize.CHOICE if specialize.swashbuckler(sheet) else "not yet"}
        out = []
        for k in spec_kinds(sheet):
            if 0 < k <= len(specialize.KINDS):
                skill = specialize.kind_skill(sheet, k - 1)  # (by kind: each game's item types differ, #567)
                out.append((specialize.KINDS[k - 1], names.get(skill, "")))
        bow = specialize.KINDS.index("bow")
        if bow + 1 not in spec_kinds(sheet):
            skill = specialize.kind_skill(sheet, bow)
            if skill not in (specialize.NONE, specialize.PLAIN):  # (a ranger's expertise)
                out.append(("bow", names.get(skill, "")))
        return out

    def thief_heavy(self, creature: int) -> bool:
        """With class restrictions, whether a character with a thief class wears armour that isn't
        light: no thief skills and no backstab (DSCLOG's THIEF_HEAVY; restrict.thief_heavy)."""
        from . import restrict
        worn = [typ for _, item, typ in self._worn(creature) if item[ITEM_SLOT] in ARMOUR_SLOTS]
        return restrict.thief_heavy(self.sheet(creature), worn)

    def no_spells(self, creature: int) -> bool:
        """With class restrictions, whether a multiclass preserver can't cast its preserver spells for
        the armour it wears (DSCLOG's PROBE_NO_CAST; restrict.no_spells)."""
        from . import restrict
        worn = [typ for _, item, typ in self._worn(creature) if item[ITEM_SLOT] in ARMOUR_SLOTS]
        return restrict.no_spells(self.sheet(creature), worn)

    def counted_ac(self, creature: int) -> Optional[int]:
        """A creature's AC as the game's AC routine (58DD3h) counts it for each attack, spells' part
        aside: the sheet's base, less each worn item's plus and its type's AC where the type counts
        for AC (+0Fh 80h; a shield too), a fifth of a gladiator's level (in armour: DSCLOG's PROBE_WORN)
        and the DEX adjustment; a helm's AC as DSCLOG gives it (HELM_TYPES). Worn: in the first item list, +08h, whatever the slot byte says
        (the inventory screen puts all but weapons there; the routine counts nothing in the held
        list, +0Ah, or the backpack's, +0Ch: pickpocket.list_for). As DSCLOG's THORNS_AC counts
        it. None without a record and sheet."""
        rec, sheet = self.creature(creature), self.sheet(creature)
        if len(rec) < CREATURE_SIZE or len(sheet) < SHEET_SIZE:
            return None
        ac = struct.unpack_from("b", sheet, SHEET_BASE_AC)[0]
        if struct.unpack_from("<H", sheet, SHEET_FLAGS)[0] & SHEET_FLAG_GLADIATOR and self.armour_worn(creature):
            for n in range(3):
                if sheet[SHEET_CLASSES + n] == GLADIATOR_CLASS:
                    level = sheet[SHEET_LEVELS + n]
                    # (a human's later class counts only once past its first's level: 508:25h)
                    if n and sheet[SHEET_RACE] == HUMAN and sheet[SHEET_LEVELS] <= level:
                        level = 0
                    ac -= level // 5
                    break
        ac += self.dex_ac(rec[CREATURE_ABILITIES + 1])
        for _, item, typ in self._worn(creature, CREATURE_ITEM_LISTS[:1]):
            kind = struct.unpack_from("<H", item, ITEM_TYPE)[0]
            if kind < NO_ITEM and typ[0x0F] & 0x80:
                # (a helm's AC as DSCLOG's PROBE_RING_AC gives it: its type's record reads 0 until
                # then, as before anyone wearing one has been attacked)
                type_ac = (1 if self.rules & RULE_HELMS else 0) if kind in HELM_TYPES \
                    else struct.unpack_from("b", typ, 0x12)[0]
                ac -= struct.unpack_from("b", item, ITEM_PLUS)[0] + type_ac
        return ac

    def attack_ac(self, target: int, attacker: Optional[int] = None, rear: bool = False) -> Optional[int]:
        """The AC of creature TARGET against an attack by creature ATTACKER, as the game's AC
        routine (58DD3h) and its effects' part (7C557h) work it out, read from their code: the
        sheet's base and the armour on the arms, legs and chest (which the armour spells stand in
        for where they are better: Spirit Armor 4, Improved AC 6, Barkskin, Shielded 4 from the
        front, Magical Vestments, Flesh Armor), the other worn pieces (a shield not from behind:
        REAR), a fifth of a gladiator's level in armour, the DEX adjustment (not from behind),
        Displacement 2 better, Dispelling evil 7 better against race 14, Blind and Slowed 4 worse
        each, Prot Evil 2 better against an evil attacker, 4 better when the attacker can't see it
        (Blind, or the target Invisible without Detect Invis), Biofeedback 1 better. And a ring
        of protection's plus as DSCLOG's PROBE_RING_AC has the game count it (RULE_PROTECTION,
        always on: the better ring only, and none over magical armour). Without the rest of what DSCLOG adds
        (a kit's, a cloak of protection, bracers, a robe, the Boots of Speed, Wild Fighting: the
        dice log knows those once the target has been attacked, hitchance.py).
        None without a record and sheet."""
        rec, sheet = self.creature(target), self.sheet(target)
        if len(rec) < CREATURE_SIZE or len(sheet) < SHEET_SIZE:
            return None
        armour, other = struct.unpack_from("b", sheet, SHEET_BASE_AC)[0], 0
        rings = []
        for _, item, typ in self._worn(target, CREATURE_ITEM_LISTS[:1]):
            kind = struct.unpack_from("<H", item, ITEM_TYPE)[0]
            if kind == RING_TYPE:  # (DSCLOG's PROBE_RING_AC has the game count a ring's plus)
                rings.append((struct.unpack_from("b", item, ITEM_PLUS)[0], item[ITEM_SLOT]))
                continue
            if kind >= NO_ITEM or not typ[0x0F] & 0x80 or rear and typ[0] & TYPE_SHIELD:
                continue
            type_ac = (1 if self.rules & RULE_HELMS else 0) if kind in HELM_TYPES \
                else struct.unpack_from("b", typ, 0x12)[0]  # (a helm's: as counted_ac)
            part = struct.unpack_from("b", item, ITEM_PLUS)[0] + type_ac
            if item[ITEM_SLOT] in BODY_ARMOUR_SLOTS:
                armour -= part
            else:
                other -= part
        if struct.unpack_from("<H", sheet, SHEET_FLAGS)[0] & SHEET_FLAG_GLADIATOR and self.armour_ready(target):
            for n in range(3):
                if sheet[SHEET_CLASSES + n] == GLADIATOR_CLASS:
                    level = sheet[SHEET_LEVELS + n]
                    if n and sheet[SHEET_RACE] == HUMAN and sheet[SHEET_LEVELS] <= level:
                        level = 0
                    other -= level // 5
                    break
        if not any(item[ITEM_SLOT] in ARMOUR_SLOTS and typ[0x0F] & 0x80 and struct.unpack_from("b", item, ITEM_PLUS)[0] > 0
                     and struct.unpack_from("<H", item, ITEM_TYPE)[0] not in (BRACERS_TYPE, ROBE_TYPE)
                     for _, item, typ in self._worn(target)):
            # (AD&D's: no ring over magical armour, and of two only the better)
            other -= max((plus for plus, slot in rings if slot in FINGERS and plus > 0), default=0)
        effects = self.effects()
        mine = {e.id for e in self._mine(target, effects)}
        theirs = {e.id for e in self._mine(attacker, effects)} if attacker is not None else set()
        foe = self.sheet(attacker) if attacker is not None else b""
        foe = foe if len(foe) >= SHEET_SIZE else bytes(SHEET_SIZE)
        level = lambda effect: self.effect_level(target, effect) or 0
        more = 0 if rear else self.dex_ac(rec[CREATURE_ABILITIES + 1])
        if EFFECT_SPIRIT_ARMOR in mine:
            armour = min(armour, 4)
        elif EFFECT_IMPROVED_AC in mine:
            armour = min(armour, 6)
        if EFFECT_BARKSKIN in mine:
            armour = min(armour, 6 - level(EFFECT_BARKSKIN) // 4)
        if EFFECT_SHIELDED in mine and not rear:
            armour = min(armour, 4)
        if EFFECT_VESTMENTS in mine:
            n = level(EFFECT_VESTMENTS)
            armour = min(armour, 5 - ((n - 5) // 3 if n > 5 else 0))
        if EFFECT_FLESH_ARMOR in mine:
            armour = min(armour, 10 - (self.flesh_armor_strength(target) or 0))
        if EFFECT_DISPLACEMENT in mine:
            more -= 2
        if EFFECT_DISPEL_EVIL in mine and foe[SHEET_RACE] == DISPEL_EVIL_RACE:
            more -= 7
        more += 4 * (EFFECT_BLIND in mine) + 4 * (SLOWED_EFFECT in mine)
        if EFFECT_PROT_EVIL in mine and foe[0x1A] in EVIL_ALIGNMENTS:
            more -= 2
        if EFFECT_BLIND in theirs or EFFECT_DETECT_INVIS not in theirs and (
                EFFECT_INVISIBLE in mine or EFFECT_INVIS_UNDEAD in mine and foe[SHEET_RACE] == UNDEAD):
            more -= 4  # (the attacker can't see it: 7BD4Bh)
        if EFFECT_BIOFEEDBACK in mine:
            more -= 1
        return armour + other + more

    def facing(self, creature: int) -> Optional[int]:
        """The way a creature faces for an attack from behind (the attack set's, 582DEh: a byte a
        creature at FACING_OFF in the round's segment): one of eight directions, turned to its
        attacker by the first attack on it in a round; None while it faces nowhere (below 0: the
        round's start, so its first attacker is never behind it)."""
        at = (self.load_seg + INITIATIVE_SEG) * 16 + FACING_OFF + creature
        way = struct.unpack("b", self.guest.read(at, 1))[0]
        return way if 0 <= way < 8 else None

    def dex_ac(self, dex: int) -> int:
        """The game's AC adjustment for a DEX score."""
        if not 0 <= dex < 26:
            return 0
        return struct.unpack("b", self.guest.read(self.ds * 16 + DEX_AC + dex, 1))[0]

    def dex_initiative(self, dex: int) -> int:
        """The game's initiative adjustment for a DEX score."""
        if not 0 <= dex < 26:
            return 0
        return struct.unpack("b", self.guest.read(self.ds * 16 + DEX_INITIATIVE + dex, 1))[0]

    def initiative(self, count: int) -> List[Tuple[int, int]]:
        """(score, tie-break roll) for the first `count` creatures."""
        data = self.guest.read((self.load_seg + INITIATIVE_SEG) * 16 + INITIATIVE_OFF, count * 4)
        return [struct.unpack_from("<hh", data, i * 4) for i in range(len(data) // 4)]

    def surprisers(self, combatants: Dict[int, int], table: List[Tuple[int, int]]) -> List[int]:
        """The COMBATANTS (thing: creature) who begin this fight by surprise, with no initiative roll, by TABLE (initiative()):
        those still to act and the one acting. A score is -1 from its turn on, and its tie-break stays, from an old fight too."""
        if SURPRISE_OFF is None or self.guest.read((self.load_seg + INITIATIVE_SEG) * 16 + SURPRISE_OFF, 1) not in (b"\0", b"\1", b"\2"):
            return []
        turn = self.whose_turn()
        return [thing for thing, creature in sorted(combatants.items()) if creature < len(table)
                and table[creature][1] == SURPRISE_TIE and (table[creature][0] >= 0 or thing == turn)]

    def level_hp_group(self, cls: int) -> Optional[int]:
        """The class's hit point group: 0 priests, 1 warriors, 2 wizards, 3 rogues and psionicists."""
        if not 0 < cls < 32:
            return None
        group = self.guest.read((self.load_seg + LEVEL_HP_SEG) * 16 + 0x10 + cls, 1)[0]
        return group if group < 4 else None

    def level_hp_rule(self, cls: int) -> Optional[LevelHp]:
        group = self.level_hp_group(cls)
        if group is None:
            return None
        rule = LevelHp(*self.guest.read((self.load_seg + LEVEL_HP_SEG) * 16 + group * 4, 3))
        # (a thief rolls a die to 10th, where the game's group, the psionicists' too, stops at 9th: the helpers' HD_CON)
        return rule._replace(dice_levels=10) if cls == THIEF and rule.dice_levels == 9 else rule

    def level_hp_minimum(self, con: int) -> int:
        return self.guest.read((self.load_seg + LEVEL_HP_SEG) * 16 + 0x38 + min(max(con, 0), 25), 1)[0]

    def level_hp_con_bonus(self, con: int) -> int:
        """Hit points a warrior gains per level for a CON score (others get at most +2)."""
        base = (self.load_seg + LEVEL_HP_SEG) * 16 + LEVEL_HP_CON_BONUS
        return struct.unpack("b", self.guest.read(base + min(max(con, 0), 25), 1))[0]

    def con_per_die(self, sheet: bytes, con: int) -> int:
        """With RULE_MULTI_HP, CON's bonus on each hit die of a character of more than one class:
        a warrior's (LEVEL_HP_CON_BONUS) if any class is a warrior's, else at most +2."""
        bonus = self.level_hp_con_bonus(con)
        warrior = any(self.level_hp_group(c) == WARRIOR_GROUP for c in sheet[SHEET_CLASSES:SHEET_CLASSES + 3] if c)
        return bonus if warrior else min(bonus, 2)

    def sheet_at(self, index: int) -> bytes:
        """Character sheet number `index`."""
        return self.guest.read(far_pointer(self.guest, self.ds, SHEETS_PTR) + index * SHEET_SIZE, SHEET_SIZE)

    def creation_up(self) -> bool:
        """Whether the creation screen is up, for the logs (the HP and level lines, the tracker): its rolls
        change the stand-in's numbers, which are no wound, heal or level. Shattered Lands' creating()."""
        return self.creating()

    def creating(self) -> bool:
        """Whether the creation screen is up: the sheet it makes (DS:119Ch) with the creature
        record straight after it (DS:11A0h). Once the screen is left both stay set, the sheet on
        the party's first and the creature at the creature table's start, so that the record no
        longer follows the sheet (DOSBox, 2026-11-08: 3A7A8h and 3A7EFh on the screen, 66964h and
        66E24h after it, in play too; null in a game loaded first). While it is up, the party's
        first slot carries the character being made, on a stand-in sheet whose XP moves with the
        class chosen."""
        sheet = far_pointer(self.guest, self.ds, CREATION_SHEET_PTR)
        return sheet != 0 and far_pointer(self.guest, self.ds, CREATION_CREATURE_PTR) == sheet + SHEET_SIZE

    def creation_sheet_at(self) -> int:
        """Where the creation screen's sheet is while the screen is up (creating: its creature straight after it);
        0 once it is left, the pointers then on the party's first sheet and creature, or null (#840)."""
        return far_pointer(self.guest, self.ds, CREATION_SHEET_PTR) if self.creating() else 0

    def creation_sheet(self) -> bytes:
        """The character being made on the creation screen."""
        return self.guest.read(far_pointer(self.guest, self.ds, CREATION_SHEET_PTR), SHEET_SIZE)

    def creation_abilities(self) -> Optional[List[int]]:
        """The abilities the creation screen shows, STR to CHA: in the creature record after the
        creation sheet (None if they don't look like abilities)."""
        at = far_pointer(self.guest, self.ds, CREATION_SHEET_PTR) + SHEET_SIZE + CREATURE_ABILITIES
        values = list(self.guest.read(at, 6))
        return values if len(values) == 6 and all(3 <= v <= 25 for v in values) else None

    def natural_attack(self, creature: int, natural_set: Optional[int], effects: Sequence[int] = (),
                       beast: Optional[Dict[int, str]] = None) -> Optional[Tuple[str, str]]:
        """A party thri-kreen's natural attack in set NATURAL_SET (the melee routine's [BP-22h]): its
        name (THRI_KREEN_ATTACKS) and dice ("1d4+1"), or None. The sheet's dice, and for the first
        set (the claws) as the routine giving them has them (7B66Ch) with the creature's EFFECTS:
        Erdlu Claw's 1d6+1 where that's better on average (DSCLOG's NS_CLAW), then Body Weaponry's
        2d4, or else Animal Affinity's at least 1d10, the bonus kept. BEAST: the attacks' names of a druid changed into one
        (shapeshift), whose first those two only better."""
        names = THRI_KREEN_ATTACKS if beast is None else beast
        if not 0 <= creature < PARTY_SIZE or natural_set not in names:
            return None
        sheet = self.sheet(creature)
        if len(sheet) < SHEET_SIZE or beast is None and sheet[SHEET_RACE] != THRI_KREEN:
            return None
        count, sides = sheet[SHEET_NATURAL_COUNT + natural_set], sheet[SHEET_NATURAL_SIDES + natural_set]
        bonus = struct.unpack_from("b", sheet, SHEET_NATURAL_BONUS + natural_set)[0]
        if not count or not sides:
            return None
        if natural_set == 0:
            if self.rules & RULE_NEW_SPELLS and CLAW_EFFECT in effects and count * (sides + 1) + 2 * bonus < 9:
                count, sides, bonus = 1, 6, 1
            if beast is not None and count * (sides + 1) + 2 * bonus >= 10:
                pass
            elif BODY_WEAPONRY_EFFECT in effects:
                count, sides = 2, 4
            elif AFFINITY_EFFECT in effects:
                count, sides = max(count, 1), max(sides, 10)
        return names[natural_set], f"{count}d{sides}" + (f"{bonus:+d}" if bonus else "")

    def race_adjustment(self, race: int, ability: int) -> int:
        if not 0 < race < 16 or not 0 <= ability < 6:
            return 0
        addr = (self.load_seg + CREATION_SEG) * 16 + CREATION_RACE_OFF + race * 6 + ability
        return struct.unpack("b", self.guest.read(addr, 1))[0]

    def item_breaks(self, item: int, item_type: int) -> bool:
        """Whether a weapon can break: the game's rule for non-magical wood, bone, stone and obsidian."""
        rec = self.guest.read(far_pointer(self.guest, self.ds, ITEMS_PTR) + item * ITEM_SIZE, ITEM_SIZE)
        typ = self.guest.read(far_pointer(self.guest, self.ds, ITEM_TYPES_PTR) + item_type * ITEM_TYPE_SIZE,
                              ITEM_TYPE_SIZE)
        if len(rec) < ITEM_SIZE or len(typ) < ITEM_TYPE_SIZE:
            return False
        return not typ[0x08] & 0x80 and rec[ITEM_PLUS] == 0 and item_power(rec) == 0 and typ[0x08] & 0x0F <= 3

    def weapon(self, item: int, item_type: int) -> Optional[Weapon]:
        if item < 0 or item_type < 0:
            return None
        rec = self.guest.read(far_pointer(self.guest, self.ds, ITEMS_PTR) + item * ITEM_SIZE, ITEM_SIZE)
        typ = self.guest.read(far_pointer(self.guest, self.ds, ITEM_TYPES_PTR) + item_type * ITEM_TYPE_SIZE,
                              ITEM_TYPE_SIZE)
        if len(rec) < ITEM_SIZE or len(typ) < ITEM_TYPE_SIZE:
            return None
        return Weapon(self.item_name(struct.unpack_from("<H", rec, ITEM_NAME)[0]), typ[0x0D], typ[0x0C], struct.unpack("b", typ[0x0E:0x0F])[0],
                      struct.unpack("b", rec[ITEM_PLUS:ITEM_PLUS + 1])[0], typ[0x08] & 0x0F, bool(typ[0x08] & 0x80))

    def is_fine_bow(self, item: Optional[int]) -> bool:
        """Whether item number ITEM is the Spellarcher's Fine Bow (DSCLOG's FINE_HIT: +1 to hit)."""
        if item is None or not 0 <= item < NO_ITEM:
            return False
        rec = self.guest.read(far_pointer(self.guest, self.ds, ITEMS_PTR) + item * ITEM_SIZE, ITEM_SIZE)
        return len(rec) >= ITEM_SIZE and struct.unpack_from("<H", rec, ITEM_NAME)[0] == FINE_BOW_NAME

    def weapon_name(self, w: Weapon) -> str:
        material = MATERIALS[w.material] + " " if w.material < len(MATERIALS) and w.material != 4 else ""
        # (a name such as "Bone Gythka +3" has its plus already, as item_label's)
        return f"{material}{w.name}" + (f" {w.plus:+d}" if w.plus and not w.name.endswith(f"{w.plus:+d}") else "")
