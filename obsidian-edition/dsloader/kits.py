"""The kits' effects, as DSCLOG makes them (its KIT_* routines): for the Loader and the dice log.

A kit is a sheet's KIT_BYTE (kitpages.py, which also numbers them: kitpages.kit_at); these take
that number, 0 for none (the rule off, more than one class, none chosen).
"""

import struct
from typing import List, Optional, Tuple

from . import game
from .game import HARM_SPELL, HEAL_SPELL, WATER_LIFE_SPELL
from .kitpages import KIT_IDS, KITS

RAVAGER, SENTINEL, STALKER = KIT_IDS["Ravager"], KIT_IDS["Sentinel"], KIT_IDS["Stalker"]
MYRMIDON, CHAMPION = KIT_IDS["Myrmidon"], KIT_IDS["Arena Champion"]
ASSASSIN, SWASHBUCKLER = KIT_IDS["Assassin"], KIT_IDS["Swashbuckler"]
CRUSADER, SCHOLAR, BATTLE_MAGE, MIND_WARRIOR = (KIT_IDS["Crusader"], KIT_IDS["Scholar"], KIT_IDS["Battle Mage"],
                                                KIT_IDS["Mind Warrior"])
ELEMENTALIST, SEEKER, JUSTIFIER = KIT_IDS["Elementalist"], KIT_IDS["Seeker"], KIT_IDS["Justifier"]
WIZARD, PRIEST = 1, 2  # (the kinds of magic, as game.MAGIC_KINDS has their bits)
# a Seeker's priest slots at spell levels 1 to 4, by level from 6 to 13 (the 13th's on: DSCLOG's
# SEEKER_SLOTS; The Complete Ranger's Handbook's table): a ranger's to 10th, a Shinobi's wizard
# slots (by thief level) to 13th, its 4th-level slot at 13th (SHINOBI_FOURTH); a Justifier's one
# 1st-level slot from 10th level
SEEKER_SLOTS = ((1, 0, 0, 0), (2, 0, 0, 0), (2, 1, 0, 0), (2, 2, 0, 0), (2, 2, 1, 0), (3, 2, 1, 0), (3, 2, 2, 0),
                (3, 3, 2, 1), (3, 3, 3, 1), (4, 4, 3, 1), (4, 4, 3, 2))  # (14th-16th+: the owner's Table 51,
# 2026-11-26; DSCLOG's and DSCLOG2's seeker_slots the same)
# a Justifier's priest slots at spell levels 1 to 3, by level from 10 to 16 and up (the owner's Table 46,
# 2026-11-26: 10th's one slot as before; DSCLOG's and DSCLOG2's justifier_slots the same)
JUSTIFIER_SLOTS = ((1, 0, 0), (2, 0, 0), (2, 1, 0), (2, 2, 0), (2, 2, 1), (2, 2, 2), (3, 2, 2))
# the most a ranger's casting level reaches (AD&D's 9, a ranger's from 16th), a Seeker's (and a Shinobi's,
# by the Seeker's table) 11 and a Justifier's 7: the owner's tables' 16th+ rows (DSCLOG2's RANGER_MOST)
RANGER_CAST_MOST, SEEKER_CAST_MOST, JUSTIFIER_CAST_MOST = 9, 11, 7
SHINOBI_FOURTH = 13
SEEKER_FIRST, JUSTIFIER_FIRST = 6, 10
MIND_BENDER, KINETICIST = KIT_IDS["Mind Bender"], KIT_IDS["Kineticist"]
# the psionic powers' disciplines, by power (0-33: spells 138-171): psychokinesis to PK_LAST,
# psychometabolism, telepathy from TP_FIRST (the defences among them)
PK_LAST, TP_FIRST = 5, 20
HEALER = KIT_IDS["Healer"]
HEALER_SPHERE_CLASS = 4  # the Healer is a water cleric's (the cleric of water, class 4; DSCLOG's HEALER_SPHERE_CLASS)
# the healing spells' dice (DSCLOG's CURE_SPELLS): Cure Light, Serious and Critical Wounds, Blood Flow
CURE_LIGHT, CURE_SERIOUS, CURE_CRITICAL, BLOOD_FLOW = 71, 112, 127, 108
CURE_DICE = {CURE_LIGHT: (1, 8), CURE_SERIOUS: (2, 8), CURE_CRITICAL: (3, 8), BLOOD_FLOW: (2, 6)}
# the healing spells a Wilderness Avenger never knows (DSCLOG's AV_HEAL; Heal and Water of Life,
# the 6th-level ones, NS_PRIEST_KNOWS's)
AVENGER_NO_HEAL = frozenset((CURE_LIGHT, BLOOD_FLOW, CURE_SERIOUS, CURE_CRITICAL, HEAL_SPELL, WATER_LIFE_SPELL))
# Cause Light, Serious and Critical Wounds, and their dice: a Wilderness Avenger's 1 more a die
# (DSCLOG's AV_CAUSE)
CAUSE_LIGHT, CAUSE_SERIOUS, CAUSE_CRITICAL = 72, 113, 128
# the harming spells a Healer or Lifebinder never knows (DSCLOG's AV_HARM; Harm, the 6th-level one,
# NS_PRIEST_KNOWS's): the Cause Wounds spells, Cause Disease, Poison, Slay Living
CAUSE_DISEASE, POISON_SPELL, SLAY_LIVING = 97, 119, 136
NO_HARM = frozenset((CAUSE_LIGHT, CAUSE_SERIOUS, CAUSE_CRITICAL, CAUSE_DISEASE, POISON_SPELL, SLAY_LIVING,
                     HARM_SPELL))
CAUSE_DICE = {CAUSE_LIGHT: 1, CAUSE_SERIOUS: 2, CAUSE_CRITICAL: 3}
# the kits with a warrior's THAC0, with their chosen weapon spec alone (DSCLOG's WAR_HIT)
WARRIOR_THAC0 = frozenset((SWASHBUCKLER, CRUSADER, BATTLE_MAGE, MIND_WARRIOR))
TWIN_BLADE, BRUTE = KIT_IDS["Twin-blade"], KIT_IDS["Brute"]
GROVE_WARDEN, LIFEBINDER = KIT_IDS["Grove Warden"], KIT_IDS["Lifebinder"]
SHAPESHIFTER, ARCANIST = KIT_IDS["Shapeshifter"], KIT_IDS["Arcanist"]  # (the Shapeshifter's: shapekits.py)
# the item type's +00h flags and +0Fh kind flags, +08h material (restrict.py's)
MELEE, MISSILE, SHIELD, THROWN, TWO_HANDED, ARMOUR = 0x01, 0x02, 0x04, 0x10, 0x40, 0x80
METAL, LEATHER, NO_MATERIAL_BIT = 4, 5, 0x40
# a Lifebinder's weapon kinds (specialize.KINDS' numbers): club, mace, quarterstaff, sling, staff sling
BLUNT = frozenset((1, 4, 8, 14, 15))
# a Shinobi's: dagger, short sword, quarterstaff, chatkcha, bow, sling, staff sling, darts
SHINOBI_KINDS = frozenset((2, 3, 8, 12, 13, 14, 15, 21))
SHINOBI = KIT_IDS["Shinobi"]
BOW = 13  # (the bow's weapon kind: every ranger's expertise but a Seeker's, whose sphere decides)
# an Elementalist's second sphere: the low three bits of the sheet's byte SPHERE2, 0 none, else the
# sphere (0 air, 1 earth, 2 fire, 3 water) + 1 (DSCLOG's SPHERE2; the bits above it are the new spells
# known, game.NEW_KNOWN)
SPHERE2, SPHERE2_MASK = 0x45, 0x07  # (the sequel's +3Fh: ravlog's layout)
# a Battle Mage's weapon specs to choose from (DSCLOG's KIT_BM_KINDS): the one-handed melee ones, not
# thrown: long sword, club, dagger, short sword, mace, axe, pick
BATTLE_MAGE_KINDS = frozenset((0, 1, 2, 3, 4, 5, 7))
# a Crusader's and a Mind Warrior's one weapon spec of expertise (DSCLOG's SPEC_OF_SHEET): any
# melee one its class lets it use (not the chatkcha, bow, sling or staff sling: kinds 12-15)
WAR_KIT_EXPERT = (CRUSADER, MIND_WARRIOR)
MELEE_KINDS = frozenset(range(12)) | frozenset(range(16, 20))  # (and Wake of the Ravager's four)
# ... and a thri-kreen Mind Warrior's the chatkcha as well (DSCLOG's KIT_KREEN_KINDS)
KREEN_WARRIOR_KINDS = frozenset((12,))
# a Poisoner's weapon specs to choose from (DSCLOG's KIT_POISON_KINDS): the dagger and short sword
POISONER_KINDS = frozenset((2, 3))
# a Swashbuckler's (DSCLOG's SWASH_KINDS): the long sword, dagger and short sword, its weapon of choice
SWASHBUCKLER_KINDS = frozenset((0, 2, 3))
# the Shinobi's wizard spells (DSCLOG's SHINOBI_SPELLS): (spell, spell level). It learns one at each
# level up from thief level SHINOBI_FIRST, and its own from scrolls once read (read languages); it casts at its thief level less 5.
# Fogbolt, Reflected Image, Spook and Friends, new spells, only with the new spells on (their known bits: NS_KNOWS)
SHINOBI_SPELLS = ((6, 1), (2, 1), (9, 1), (4, 1), (11, 1), (game.FOG_SPELL, 1),  # Gaze Reflection, Charm Person, Shield, Color Spray, Wall of Fog, Fogbolt
                  (game.REFLECT_SPELL, 1), (game.SPOOK_SPELL, 1), (game.FRIENDS_SPELL, 1),  # Reflected Image, Spook, Friends
                  (17, 2), (19, 2), (12, 2), (13, 2), (15, 2),  # Invisibility, Mirror Image, Blur, Detect Invisibility, Fog Cloud
                  (25, 3), (29, 3), (36, 3), (30, 3),  # Blink, Haste, Protection from Normal Missiles, Hold Person
                  (46, 4), (51, 4), (41, 4),  # Improved Invisibility, Solid Fog, Confusion
                  (43, 4), (50, 4))  # Fear, Rainbow Pattern (Dragon Kings' illusionist list, 2026-12-17)
SHINOBI_FIRST, WIZARD_LAST = 6, 68  # (wizard spells are 0 to WIZARD_LAST)
# ... as Wake of the Ravager numbers them (DSCLOG2's SH_SPELLS: the same spells by name, ravtransfer.spell_map;
# the new ones ravspells' 322-325), its wizard spells 0-72h, the new ones only with their rule on
RAV_SHINOBI_SPELLS = ((6, 1), (2, 1), (9, 1), (4, 1), (11, 1), (322, 1), (323, 1), (324, 1), (325, 1),
                      (17, 2), (19, 2), (12, 2), (13, 2), (15, 2), (25, 3), (29, 3), (35, 3), (30, 3),
                      (44, 4), (50, 4), (40, 4), (41, 4), (49, 4),
                      (65, 5), (74, 6), (337, 6), (86, 7))  # (Summon Shadow, Improved Haste, Mislead, Mass Invisibility: past 20th, SHINOBI_HIGH's)
# Dragon Kings' rogues (Wake of the Ravager; Daaki's phase 3, 2026-12-17): any thief from ROGUE_FIRST, with AD&D's
# tables, casts illusionist spells on ROGUE_SLOTS (spell levels 1-7 by thief level 21-30, the 30th's on) at its
# thief level less ROGUE_CAST_LESS, learning one at each level up as the Shinobi does, from RAV_ROGUE_SPELLS
# (Dragon Kings' illusionist list as the sequel has it: Spook, Blur, Invisibility, Mirror Image, Fear, Improved
# Invisibility, Rainbow Pattern, Mass Invisibility; with Color Spray, Wall of Fog, Reflected Image, Blink,
# Protection from Missiles and Summon Shadow at the levels with none, and Mislead, the mod's); not one with a preserver's class. A
# Shinobi's slots past 20th are SHINOBI_HIGH: the thief's four levels on, one more at each spell level it has.
ROGUE_FIRST, ROGUE_LAST, ROGUE_CAST_LESS = 21, 30, 14
ROGUE_SLOTS = ((2, 1, 0, 0, 0, 0, 0), (3, 2, 1, 0, 0, 0, 0), (4, 3, 2, 1, 0, 0, 0), (4, 4, 2, 2, 0, 0, 0),
               (5, 4, 3, 2, 1, 0, 0), (5, 5, 4, 3, 2, 0, 0), (5, 5, 5, 4, 3, 1, 0), (5, 5, 5, 5, 4, 2, 0),
               (6, 6, 5, 5, 5, 3, 1), (6, 6, 6, 6, 5, 4, 2))
SHINOBI_HIGH = tuple(tuple(n + 1 if n else 0 for n in (max(a, b) for a, b in zip(SEEKER_SLOTS[-1] + (0, 0, 0),
                                                                              ROGUE_SLOTS[min(i + 4, 9)])))
                     for i in range(10))
RAV_ROGUE_SPELLS = ((4, 1), (11, 1), (323, 1), (324, 1), (17, 2), (19, 2), (12, 2), (25, 3), (35, 3),
                    (44, 4), (41, 4), (49, 4), (65, 5), (337, 6), (86, 7))  # (337 Mislead, ravhigh.MISLEAD)
RAV_NEW_SPELLS = frozenset((*range(320, 326), 337))
RANGER_CLASSES = range(13, 17)
# the charms (DSCLOG's KIT_CHARMS): Charm Person, Charm Monster, Domination, Charm Person or
# Mammal, and the psionic Domination and Mass Domination
CHARMS = (2, 40, 61, 82, 158, 159)
SPELL_LAST = 137  # (the wizards' and priests' spells: 0 to this; psionic powers and monsters' after)
# a Ravager's base AC by level (DSCLOG's and DSCLOG2's RAVAGER_AC)
RAVAGER_AC = (7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0)  # (to 15th, then 0: past 10th only Wake of the
# Ravager reaches, the owner's 2026-11-26; SL's DSCLOG keeps the first ten, its cap stopping a fighter at 10th)
# the multiclass kits (kitpages.MULTI)
BATTLE_DANCER, SHADOWBLADE, SCOUT = KIT_IDS["Battle Dancer"], KIT_IDS["Shadowblade"], KIT_IDS["Military Scout"]
AVENGER, RESCUER = KIT_IDS["Wilderness Avenger"], KIT_IDS["Rescuer"]
GHETTO, WAYFINDER = KIT_IDS["Ghetto Fighter"], KIT_IDS["Wayfinder"]
SPELLARCHER, TITAN_MIND, POISONER = KIT_IDS["Spellarcher"], KIT_IDS["Titan Mind"], KIT_IDS["Poisoner"]
SPIRIT_CALLER, WASTE_SEER = KIT_IDS["Spirit Caller"], KIT_IDS["Wasteland Seer"]
WILD_FURY = KIT_IDS["Wild Fury"]
# a Battle Dancer's weapon kinds: the long sword and the bow (DSCLOG's kit_dancer)
DANCER_KINDS = frozenset((0, BOW))
DAGGER = 2  # (the dagger's weapon kind: a Ghetto Fighter's +1)
# by kit, what it adds to each thief skill (pick pockets, open locks, find/remove traps, move
# silently, hide in shadows, hear noise, climb walls, read languages: DSCLOG's KIT_SKILLS)
SKILLS = {ASSASSIN: (-15, -15, 0, 0, 0, 0, 0, 0),
          SHADOWBLADE: (-10, 0, 0, 5, 10, 0, 0, 0), GHETTO: (5, 0, -5, 0, 5, 0, 0, 0),
          WAYFINDER: (-10, 0, 0, 10, 10, 0, 0, 0)}
# a Military Scout's skills that change with the sky: +10 under the open sky, -5 under a roof
SCOUT_SKILLS, SCOUT_OUT, SCOUT_IN = frozenset((2, 3, 4, 6)), 10, -5
# a Battle Dancer's dance (rolled by the Loader as a fight starts: dance.py): d20 against DEX - 4
# (DANCE_CHECK), +1 to hit, to damage and on AC for that less the roll in rounds (at least 1);
# failed, -1 for 1d8 rounds
DANCE_FAIL_DIE = 8
AVENGER_STEALTH = 5  # (its hiding and moving silently: 5 a level of its best class, as a ranger's)


def name(kid: int) -> str:
    return KITS[kid // 4][kid % 4 - 1] if kid else ""


WARRIOR_ATTACKS = frozenset((CRUSADER, MIND_WARRIOR))


def warrior_attacks(halves: int, sheet: bytes, spec: bool = False) -> int:
    """The melee attacks a round (in halves) of a character who isn't a warrior (HALVES the game's,
    2 or fewer), as DSCLOG's WAR_KIT_HALVES: a Crusader's or Mind Warrior's (kit awake) a warrior's
    extra attacks, 3/2 a round from 7th level of the kit's class, 2 from 13th; else HALVES. With
    weapon specialization (SPEC) none: its chosen weapon spec's expertise is its extra attacks,
    with that weapon alone (specialize.expert_attacks)."""
    from . import kitpages
    if halves > 2 or spec:
        return halves
    for kid in WARRIOR_ATTACKS & set(kitpages.kit_ids(sheet)):
        level = kitpages.kit_level(sheet, kid)
        halves = max(halves, 4 if level >= 13 else 3 if level >= 7 else halves)
    return halves


def melee(kid: int, two_handed: bool, kind: Optional[int] = None, both_armed: bool = False) -> int:
    """Added to hit and to damage with a melee weapon (KIT_MELEE; TWO_HANDED: one that takes both
    hands, its type's +0Fh 40h; KIND its weapon kind; BOTH_ARMED: a melee weapon in each hand): a
    Ravager's 1, a Brute's 2 with a two-handed one but none with two (brute_pair), a Ghetto Fighter's
    1 with a dagger."""
    if kid == RAVAGER:
        return 1
    if kid == GHETTO:
        return int(kind == DAGGER)
    return 2 if kid == BRUTE and two_handed and not both_armed else 0


GREATWEAPONS = ("great axe", "two-handed sword")  # the kinds a half-giant Brute may hold one of in each hand
BRUTE_TWO = 3  # and what that takes off its to-hit, past AD&D's for two weapons (DSCLOG's PROBE_TWO; Daaki, 2026-12-30)


def brute_pair(half_giant: bool, brute: bool, right: Optional[int], left: Optional[int], left_metal: bool) -> bool:
    """Whether a character may hold these two weapons (their kinds) at once as a Brute's two greatweapons
    (DSCLOG's BRUTE_PAIR): a half-giant Brute with a great axe or a two-handed sword in each hand, the off
    hand's of bone or obsidian. (Player's Handbook p. 127: the second weapon lighter than the first; Combat &
    Tactics pp. 49-50: one hand holds a weapon of its wielder's size. The materials are Daaki's.)"""
    from . import specialize
    great = [specialize.KINDS.index(name) for name in GREATWEAPONS]
    return half_giant and brute and right in great and left in great and not left_metal


def extra(kid: int, dance: int = 0) -> int:
    """Added to hit and to damage with any weapon, melee or missile (KIT_EXTRA): a Battle Dancer's
    DANCE (+1 or -1, while it lasts), a Wilderness Avenger's 1."""
    if kid == BATTLE_DANCER:
        return dance
    return int(kid == AVENGER)


# The games' own parties (defaultparty.py), given features of their own (not kits; none is
# something no kit gives): the kit byte's OWN_BIT (KIT_BYTE: bits 0-5 the classes' kits, 7 Friends
# known), set by the Loader; which feature by the race (DSCLOG's OWN_RACE_B), and the classes where a
# race has two. Shattered Lands': Gerakis (a half-giant) Wild Fighting (wild.py); K'ratchek (a
# thri-kreen with a psionicist class) a Wasteland Seer's casting and PSP (SKY_LEVEL, PSI_KIT; her
# chatkcha's 2/1, OWN_THROWS, is every thri-kreen's, so not listed as hers); Cilla (an elf with a
# druid class) the Elven Shadow-walker's hiding, never halved in daylight (stealth.py). Wake of the
# Ravager's (the owner's choices, 2026-11-26): Gerakis Wild Fighting as before; Thy'rokh (a thri-kreen
# with no psionicist class) a Grove Warden's AC by his druid level (OWN_WARDEN, DSCLOG2's KIT_AC);
# Ar'Anda (an elf with no druid class) the Shadow-walker's hiding and casting in light armour
# (OWN_LIGHT_CAST, DSCLOG2's CAST_ARMOUR); Terrannus (a human) a Crusader with the kit's full cost, so
# no feature of his own (his kit byte has OWN_BIT all the same, the Loader's mark that it made him ready).
OWN_BIT, KIT_OPEN = 0x40, 0xFF
HALF_GIANT, ELF, THRI_KREEN = 5, 3, 8
OWN_FEATURES = {HALF_GIANT: ("Wild Fighting",), THRI_KREEN: ("Open sky spells and psionics",),
                ELF: ("Elven Shadow-walker",)}
OWN_WARDEN = ("Grove Warden's AC",)  # (a thri-kreen with no psionicist class: Thy'rokh)
OWN_LIGHT_CAST = ("Elven Shadow-walker", "Casting in light armour")  # (an elf with no druid class: Ar'Anda)
CHATKCHA, OWN_THROWS_MORE = 12, 2  # (the chatkcha's weapon kind; one more throw a round, in halves)


def own_race(sheet: bytes) -> int:
    """The race of SHEET if it is one of the game's own party given a feature of its own (OWN_BIT),
    else 0 (the kits rule is the caller's to weigh)."""
    from . import game, kitpages
    at = kitpages.KIT_BYTE
    if len(sheet) <= at or game.kit_open(sheet) or not sheet[at] & OWN_BIT:
        return 0
    return sheet[game.SHEET_RACE] if sheet[game.SHEET_RACE] in OWN_FEATURES else 0


def _classes(sheet: bytes):
    from . import game
    return sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]


def own_features(sheet: bytes) -> Tuple[str, ...]:
    """The features of its own of one of the games' own party (OWN_FEATURES, by race and, for a
    thri-kreen or an elf, classes), or ()."""
    race = own_race(sheet)
    if race == THRI_KREEN and 12 not in _classes(sheet):  # (no psionicist class: Thy'rokh)
        return OWN_WARDEN
    if race == ELF and not any(5 <= c <= 8 for c in _classes(sheet)):  # (no druid class: Ar'Anda)
        return OWN_LIGHT_CAST
    return OWN_FEATURES.get(race, ())


def own_warden_level(sheet: bytes) -> int:
    """The druid level a Grove Warden's AC goes by for Thy'rokh (OWN_WARDEN), else 0."""
    from . import game
    if own_features(sheet) != OWN_WARDEN:
        return 0
    return max((sheet[game.SHEET_LEVELS + p] for p, c in enumerate(_classes(sheet)) if 5 <= c <= 8), default=0)


def own_light_cast(sheet: bytes) -> bool:
    """Whether the character casts in light armour though a multiclass preserver (Ar'Anda)."""
    return own_features(sheet) == OWN_LIGHT_CAST


def wild_fighter(kids, race: int) -> bool:
    """Whether a character fights wild (Wild Fighting): a Wild Fury, or Gerakis (own race HALF_GIANT)."""
    return WILD_FURY in kids or race == HALF_GIANT


def default_kind(kid: int) -> Optional[int]:
    """The weapon spec a kit puts in place of the weapon page's default, if the player hasn't
    picked one (DSCLOG's KIT_ROW): a Ghetto Fighter's and a Poisoner's the dagger, a Battle Dancer's
    the long sword (kind 0), if its classes and kit allow it; None for the others."""
    return {GHETTO: DAGGER, POISONER: DAGGER, BATTLE_DANCER: 0}.get(kid)


def not_halved_by_sun(kids, race: int) -> str:
    """Who hides with their whole chance in daylight (stealth.py), named, or "": an Assassin, a
    Military Scout, or Cilla, the Elven Shadow-walker (own race ELF)."""
    if ASSASSIN in kids:
        return "an Assassin"
    if SCOUT in kids:
        return "a Military Scout"
    return "the Elven Shadow-walker" if race == ELF else ""


# the dance's and Wild Fighting's checks: a d20 against DEX or CON with this (a proficiency check's
# modifier: each the score 4 lower; Wild Fighting's a plain CON check for a while in 2.18, the -4
# put back at the user's word)
DANCE_CHECK = WILD_CHECK = -4


def dance(dex: int, d20: int, fail_roll: int) -> Tuple[int, int]:
    """A Battle Dancer's dance as a fight starts: (bonus, rounds) for a D20 against DEX - 4
    (DANCE_CHECK, the Dancing proficiency's check at -4; a natural 20 always fails): danced, +1 for
    that less the roll in rounds (at least 1); stumbled, -1 for FAIL_ROLL (a d8) rounds."""
    target = dex + DANCE_CHECK
    if d20 <= target and d20 != 20:  # (a natural 20 always fails, as a proficiency check does)
        return 1, max(1, target - d20)
    return -1, fail_roll


def two_weapon_base(kid: int, base: int) -> int:
    """AD&D's penalty for two weapons in a hand (BASE: -2 the main hand, -4 the off hand) with the
    kit's: a Ghetto Fighter's 2 better (none, -2)."""
    return base + 2 if kid == GHETTO else base


def ac(kid: int, shield: bool, level: int = 0, base: int = 10) -> int:
    """Added to AC (KIT_AC; lower is better): a Ravager's base AC by its level (RAVAGER_AC) where
    better than its sheet's BASE, armour improving it as before; a Sentinel's
    2 better with a shield in a hand, an Arena Champion's 1; a Grove Warden's 1 better for every 3 levels (LEVEL, its
    class level)."""
    if kid == RAVAGER:
        table = RAVAGER_AC[min(max(level, 1), len(RAVAGER_AC)) - 1]
        return -max(0, base - table)
    if kid == SENTINEL and shield:
        return -2
    if kid == CHAMPION and shield:
        return -1
    if kid == GROVE_WARDEN:
        return -(level // 3)
    return 0


def dance_ac(kid: int, dance: int) -> int:
    """Added to AC by a Battle Dancer's dance (KIT_AC; lower is better): 1 better while it danced
    well, 1 worse while it stumbled."""
    return -dance if kid == BATTLE_DANCER else 0


def thac0(kid: int, level: int, game_thac0: int) -> int:
    """The THAC0 the game gives a character of kit KID (PROBE_THAC0), its own GAME_THAC0 at class
    level LEVEL: a Scholar's 1 worse. (A warrior THAC0 kit's is its chosen weapon's alone: war_hit.)"""
    if kid == SCHOLAR:
        return game_thac0 + 1
    return game_thac0


def war_kinds(kid: int) -> frozenset:
    """A warrior THAC0 kit's weapon kinds, without weapon specialization (DSCLOG's WAR_HIT)."""
    return {SWASHBUCKLER: SWASHBUCKLER_KINDS, BATTLE_MAGE: BATTLE_MAGE_KINDS}.get(kid, MELEE_KINDS)


def war_hit(sheet: bytes, kind: Optional[int], own_thac0: int, specialization: bool,
            kits_on: bool = True) -> Tuple[int, int]:
    """(kit, what it adds to hit) for a weapon of KIND (None: none) in the hands of the character of
    SHEET, its THAC0 OWN_THAC0 (its classes'), as DSCLOG's WAR_HIT: a Swashbuckler's, Battle Mage's,
    Crusader's or Mind Warrior's warrior THAC0 (21 less the kit's class level, 1 at best) where
    better, with its chosen weapon spec alone (SPECIALIZATION on), or with the kit's kinds (off:
    war_kinds); (0, 0) otherwise. The Complete Thief's Handbook's Swashbuckler has a fighter's
    THAC0 with its weapon of choice only. KITS_ON: the rule for kits (off: none, as DSCLOG's KIT_IS
    finds none; up to 2.17 the Loader's figures gave the bonus anyway)."""
    from . import game, kitpages
    if kind is None or not kits_on:
        return 0, 0
    found = [(kid, place) for kid, place, awake in kitpages.kits_of(sheet) if awake and kid in WARRIOR_THAC0]
    for kid in (SWASHBUCKLER, BATTLE_MAGE, CRUSADER, MIND_WARRIOR):  # (DSCLOG's order)
        place = next((p for k, p in found if k == kid), None)
        if place is None:
            continue
        if specialization:
            if kind + 1 not in game.spec_kinds(sheet):
                return kid, 0
        elif kind not in war_kinds(kid):
            return kid, 0
        warrior = max(1, 21 - sheet[game.SHEET_LEVELS + place])
        return kid, max(0, own_thac0 - warrior)
    return 0, 0


def slot_level(kid: int, level: int) -> int:
    """The class level the spell slots are counted from (PROBE_SLOT_LEVEL): an Elementalist's a
    level behind."""
    return max(0, level - 1) if kid == ELEMENTALIST else level


def slots(kid: int, magic: int, level: int, spell_level: int, game_slots: int, adnd: bool = True) -> int:
    """The spell slots at SPELL_LEVEL of a character of kit KID and class level LEVEL, the game
    giving GAME_SLOTS of MAGIC (WIZARD or PRIEST) (PROBE_SLOTS): a Battle Mage's wizard slots 1 fewer, a Crusader's priest slots 1 fewer, an
    Elementalist's (slot_level: a level behind) 1, beside WIS's, at the spell level its LEVEL has just reached; a
    Seeker's and a Justifier's priest slots their own tables' (SEEKER_SLOTS), WIS's left out, and a
    Shinobi's wizard slots the Seeker's by its thief level (from ROGUE_FIRST its SHINOBI_HIGH row, spell levels 1-7:
    the sequel's alone, DSCLOG2's KIT_TABLE)."""
    if (kid == BATTLE_MAGE and magic == WIZARD) or (kid == CRUSADER and magic == PRIEST):
        return max(0, game_slots - 1)
    if kid == ELEMENTALIST and magic == PRIEST \
            and level == (2 * spell_level - 1 + (spell_level == 7) if spell_level < 8 else 20 + 3 * (spell_level - 8)) \
            and (spell_level < 6 or adnd):
        return game_slots + 1  # (its slots a level behind, WIS's in GAME_SLOTS, but 1 as its own level reaches a spell level, a 7th at 14th
        # as a cleric's, the sequel's 8th to 10th at 20th, 23rd and 26th; a 6th-level one only with AD&D's tables, ADND: the game's own give a cleric none)
    if kid == SHINOBI and magic == WIZARD:
        if level >= ROGUE_FIRST:
            return high_row(level, True)[spell_level - 1] if 1 <= spell_level <= 7 else 0
        kid = SEEKER
    elif kid in (SEEKER, JUSTIFIER) and magic != PRIEST:
        return game_slots
    if kid in (SEEKER, JUSTIFIER):
        if not 1 <= spell_level <= 4:
            return 0
        if kid == JUSTIFIER:
            if level < JUSTIFIER_FIRST or spell_level > 3:
                return 0
            return JUSTIFIER_SLOTS[min(level - JUSTIFIER_FIRST, len(JUSTIFIER_SLOTS) - 1)][spell_level - 1]
        if level < SEEKER_FIRST:
            return 0
        return SEEKER_SLOTS[min(level, SEEKER_FIRST + len(SEEKER_SLOTS) - 1) - SEEKER_FIRST][spell_level - 1]
    return game_slots


def psp_cost(kid: int, power: int, cost: int, outdoors: Optional[bool] = None) -> int:
    """The PSP power POWER (0-33) costs a character of kit KID to use, the game asking COST
    (KIT_PSP): a Mind Bender's telepathy 2 less and its psychokinesis 2 more, a Kineticist's the
    other way about (psychometabolism as it is); a Titan Mind's psychometabolism 2 less and its
    telepathy 2 more (psychokinesis as it is); a Wasteland Seer's every power 2 less under the open
    sky (OUTDOORS), 1 more under a roof (None: not a party member, as it is); never below 1, and a
    cost of 0 as it is."""
    if cost > 0 and kid == WASTE_SEER and outdoors is not None:
        return max(1, cost + (-2 if outdoors else 1))
    if cost <= 0 or kid not in (MIND_BENDER, KINETICIST, TITAN_MIND):
        return cost
    if kid == TITAN_MIND:
        return cost if power <= PK_LAST else max(1, cost + (2 if power >= TP_FIRST else -2))
    change = -2 if kid == MIND_BENDER else 2
    if power <= PK_LAST:
        change = -change
    elif power < TP_FIRST:
        change = 0
    return max(1, cost + change)


def cure_bonus(kid: int, spell: int, outdoors: bool = False) -> int:
    """Added to the healing of SPELL cast by a character of kit KID (PROBE_CURE): a Healer's 1 a
    die of Cure Light, Serious and Critical Wounds; a Rescuer's too (OUTDOORS no matter)."""
    if kid in (HEALER, RESCUER) and spell in CURE_DICE and spell != BLOOD_FLOW:
        return CURE_DICE[spell][0]
    return 0


def harm_bonus(kid: int, spell: int) -> int:
    """Added to the damage of SPELL cast by a character of kit KID (DSCLOG's AV_CAUSE): a
    Wilderness Avenger's 1 a die of Cause Light, Serious and Critical Wounds."""
    return CAUSE_DICE.get(spell, 0) if kid == AVENGER else 0


def knows_heal(kid: int, spell: int) -> bool:
    """Whether a character of kit KID may know priest spell SPELL: a Wilderness Avenger never knows
    AVENGER_NO_HEAL's healing ones, a Healer or Lifebinder NO_HARM's harming ones."""
    if kid == AVENGER:
        return spell not in AVENGER_NO_HEAL
    return not (kid in (HEALER, LIFEBINDER) and spell in NO_HARM)


def cure_die(kid: int, spell: int) -> int:
    """The sides of the die more a Lifebinder's SPELL heals (PROBE_CURE: the cures and Blood
    Flow), or 0."""
    return CURE_DICE[spell][1] if kid == LIFEBINDER and spell in CURE_DICE else 0


def ranger_cast_drop(kid: int) -> int:
    """How much less than its ranger level a ranger casts at (PROBE_RANGER_CAST; the game's 7): a
    Seeker's 5 (1st at 6th level, 5th at 10th), a Justifier's 9 (1st at 10th)."""
    return {SEEKER: 5, JUSTIFIER: 9}.get(kid, 7)


def ranger_cast_most(kid: int) -> int:
    """The most a ranger's casting level reaches (DSCLOG2's RANGER_MOST): AD&D's 9, a Seeker's 11, a
    Justifier's 7 (the owner's tables' last rows)."""
    return {SEEKER: SEEKER_CAST_MOST, JUSTIFIER: JUSTIFIER_CAST_MOST}.get(kid, RANGER_CAST_MOST)


def shinobi_cast(level: int) -> int:
    """The level a Shinobi of thief level LEVEL casts its wizard spells at (DSCLOG's SHINOBI_CAST):
    5 less, 1st at 6th level, no more than the Seeker's table's 11 (SEEKER_CAST_MOST: 16th and up) before
    ROGUE_FIRST, from it no most (its SHINOBI_HIGH slots; DSCLOG2's SH_CAST)."""
    cast = max(0, level - (SHINOBI_FIRST - 1))
    return cast if level >= ROGUE_FIRST else min(SEEKER_CAST_MOST, cast)


def rogue_cast(level: int) -> int:
    """The level a thief of thief level LEVEL (ROGUE_FIRST or more) casts its illusions at: ROGUE_CAST_LESS
    less (7th at 21st, 14th at 28th: the wizard's level for the same highest spell level; DSCLOG2's SH_CAST)."""
    return max(0, level - ROGUE_CAST_LESS)


def high_row(level: int, shinobi: bool) -> Tuple[int, ...]:
    """The slots at spell levels 1-7 of a thief of thief level LEVEL past 20th: a Shinobi's (SHINOBI_HIGH)
    or any other's (ROGUE_SLOTS); none before ROGUE_FIRST (DSCLOG2's KIT_TABLE)."""
    if level < ROGUE_FIRST:
        return (0,) * 7
    return (SHINOBI_HIGH if shinobi else ROGUE_SLOTS)[min(level, ROGUE_LAST) - ROGUE_FIRST]


def rogue_pick_level(level: int, shinobi: bool = False) -> int:
    """The highest spell level with a slot in a thief's (or SHINOBI's) row past 20th (DSCLOG2's SH_HIGH_TOP)."""
    return max((i + 1 for i, n in enumerate(high_row(level, shinobi)) if n), default=0)


def spook_penalty(preserver_level: int, shinobi_thief_level: int = 0, rogue_thief_level: int = 0) -> int:
    """Spook's save modifier (DSCLOG's SPOOK_SAVE): 1 worse for each 2 levels the caster casts it at,
    a preserver's level, a Shinobi's casting level (shinobi_cast of SHINOBI_THIEF_LEVEL) or another
    thief's past 20th (rogue_cast of ROGUE_THIEF_LEVEL; DSCLOG2's NS_SPOOK_SAVE), the more; no worse
    than game.SPOOK_MOST."""
    from .game import SPOOK_MOST
    level = max(preserver_level, shinobi_cast(shinobi_thief_level) if shinobi_thief_level else 0,
                rogue_cast(rogue_thief_level) if rogue_thief_level >= ROGUE_FIRST else 0)
    return -min(SPOOK_MOST, level // 2)


def rogue_casts(thief_level: int, high_tables: bool, wizard_level: int) -> bool:
    """Whether a thief of no Shinobi kit casts the Dragon Kings' illusions (DSCLOG2's SH_ROGUE_IS): thief
    level ROGUE_FIRST or more, the class tables' rule on (game.RULE_ADND_TABLES) and no preserver or
    wizard class (WIZARD_LEVEL 0)."""
    return high_tables and thief_level >= ROGUE_FIRST and not wizard_level


def rogue_cast_level(spell: int, level: int, thief_level: int) -> int:
    """LEVEL, or a thief's past 20th (rogue_casts) for one of its illusions (RAV_ROGUE_SPELLS) if better."""
    if any(spell == s for s, _ in RAV_ROGUE_SPELLS):
        return max(level, rogue_cast(thief_level))
    return level


def cast_level(kid: int, spell: int, level: int, thief_level: int) -> int:
    """The level a spell is cast at, LEVEL from the classes, with the kit's: a Shinobi's for a
    wizard spell its thief level's (shinobi_cast) if better. As the game's caster level routine
    (81B16h: the spell levels it may cast, half that rounded up; Dispel Magic) has it with
    PROBE_CAST_LEVEL, and the level a spell's duration and damage take (5E25Ch) with
    PROBE_SPELL_LEVEL."""
    if kid == SHINOBI and (spell <= WIZARD_LAST or spell in game.NEW_SPELLS):
        return max(level, shinobi_cast(thief_level))
    return level


SKY_KITS, SKY_MORE = frozenset((SPIRIT_CALLER, WASTE_SEER)), 2


NEW_PRIEST_SPELLS = range(202, 212)  # (the new spells that are a priest's: the 6th-level ones, Heal to Restore Youth)


def priest_spell(spell: int) -> bool:
    """Whether SPELL is a priest's: the game's own or the new 6th-level ones (DSCLOG's SKY_LEVEL, DSCLOG2's
    KIT_CAST_LEVEL): the kits' sky and a fire priest's sun count them."""
    return WIZARD_LAST < spell <= SPELL_LAST or spell in NEW_PRIEST_SPELLS


def sky_level(kid: int, spell: int, level: int, outdoors: bool) -> int:
    """The level priest spell SPELL takes for its duration and damage, LEVEL the game's, with a
    Spirit Caller's or Wasteland Seer's (PROBE_SPELL_LEVEL's SKY_LEVEL): 2 more under the open sky
    (OUTDOORS), 1 less under a roof, no less than 1."""
    if kid not in SKY_KITS or not priest_spell(spell):
        return level
    return level + SKY_MORE if outdoors else level - 1 if level > 1 else level


ARC_MORE = 1  # an Arcanist's wizard spells cast this many levels higher (DSCLOG's ARC_LEVEL)
NEW_WIZARD_SPELLS = range(196, 202)  # (the new spells that are a wizard's: Cat's Grace to Friends)


def arc_level(kid: int, spell: int, level: int) -> int:
    """The level wizard spell SPELL takes for its duration and damage, LEVEL the game's, with an
    Arcanist's (PROBE_SPELL_LEVEL's ARC_LEVEL): 1 more. Not the spell levels it may cast."""
    if kid != ARCANIST or not (0 <= spell <= WIZARD_LAST or spell in NEW_WIZARD_SPELLS):
        return level
    return level + ARC_MORE


def spell_class_level(kid: int, cls: int, level: int, ranger_rule: bool) -> int:
    """The level of class CLS (LEVEL) that a spell's duration and damage count (the game's routine
    at 5E25Ch, which takes the best of the caster's classes that cast the spell), with
    PROBE_RANGER_LEVEL's: a ranger's whole in the game, 7 less with the rule (RANGER_RULE), a
    Seeker's 5 less and a Justifier's 9 (ranger_cast_drop) whatever the rule; no less than 0, no more
    than ranger_cast_most (only Wake of the Ravager's levels reach it)."""
    if cls not in RANGER_CLASSES:
        return level
    if kid not in (SEEKER, JUSTIFIER) and not ranger_rule:
        return level
    return min(ranger_cast_most(kid), max(0, level - ranger_cast_drop(kid)))


def hit_die(kid: int, sides: int) -> int:
    """A level's hit die, SIDES the class's (PROBE_HIT_DIE, PROBE_CR_DIE): a Battle Mage's a d6,
    an Arcanist's a d3."""
    return {BATTLE_MAGE: 6, ARCANIST: 3}.get(kid, sides)


def hit_gain(kid: int, gain: int) -> int:
    """A level's hit points past its class's dice (a preserver's 1 a level from 11th), GAIN the class's
    (Wake of the Ravager's KIT_HIT_GAIN; the owner's choice, 2026-11-26): a Battle Mage's 2, an
    Arcanist's 1. Shattered Lands' 11th, a preserver's last there, gives the preserver's 1 (not yet the kits')."""
    return {BATTLE_MAGE: 2, ARCANIST: 1}.get(kid, gain)


CELL_MORE = 4  # (a Lifebinder's Cell Adjustment a d4 more: DSCLOG's CELL_SITE, as its cures a die more)
CELL_PLUS = 1  # (a Healer's or Rescuer's 1 more, as their cures 1 more a die)


def power_picks(level: int, kid: "int | None" = None) -> int:
    """The powers a psionicist going up to LEVEL picks: 1, and 1 more at 4th and at each odd level; a Mind Warrior
    (KID, asleep or not) always 1 (the helpers' PROBE_PK_COUNT and PSI_COUNT; Daaki, 2027-01-01)."""
    return 1 if kid == MIND_WARRIOR else 1 + (level == 4) + level % 2


def mind_fewer(level: int) -> int:
    """How many fewer powers a new Mind Warrior picks at creation, where the game starts it at LEVEL (3rd, 7th in Wake
    of the Ravager: the helpers' MIND_FEWER): 1 for each level up to it at which other psionicists pick 2."""
    return sum(power_picks(n) - power_picks(n, MIND_WARRIOR) for n in range(2, level + 1))


def shinobi_pick_level(level: int) -> int:
    """The highest spell level a Shinobi of thief level LEVEL may learn (CHOOSE A SPELL's), half its
    casting level rounded up, as the game's for a preserver; no 4th-level spell before its slot comes,
    at thief level SHINOBI_FOURTH (DSCLOG's SHINOBI_PICK_CAST); from ROGUE_FIRST its SHINOBI_HIGH row's highest."""
    if level >= ROGUE_FIRST:
        return rogue_pick_level(level, True)
    return min((shinobi_cast(level) + 1) // 2, 4 if level >= SHINOBI_FOURTH else 3)


def rav_pick_top(known, most: int, new_spells: bool = True) -> int:
    """The highest spell level, MOST or lower, with one of a Shinobi's spells it doesn't know (KNOWN(spell)
    true) in Wake of the Ravager (RAV_SHINOBI_SPELLS; the new ones only with game.NEW_SPELLS), 0 if none: the
    page CHOOSE A SPELL looks for (DSCLOG2's SH_TOP)."""
    return max((lvl for spell, lvl in RAV_SHINOBI_SPELLS if lvl <= most and not known(spell)
                and (new_spells or spell not in RAV_NEW_SPELLS)), default=0)


def pick_list(kid: int, known, level: int, new_spells: bool = True):
    """CHOOSE A SPELL's page of spell level LEVEL for a character of kit KID, for a Shinobi (PROBE_PICK_LIST):
    its own of that level that it doesn't know (KNOWN(spell) true), Fogbolt only with the
    new spells on (game.NEW_SPELLS); None for others (the game's list)."""
    if kid != SHINOBI:
        return None
    return [spell for spell, lvl in SHINOBI_SPELLS
            if lvl == level and not known(spell) and (new_spells or spell not in game.NEW_SPELLS)]


def move(kid: int) -> int:
    """Added to Move in a fight (KIT_MOVE): a Stalker's or a Rescuer's 2."""
    return 2 if kid in (STALKER, RESCUER) else 0


POLEARM = 9  # (the polearm's weapon kind: a Myrmidon's second weapon spec, given it: weaponchoice.kinds_for)
MYRMIDON_INITIATIVE = -2  # (the drilled soldier waits for the order to strike: PROBE_INIT)


def initiative(kid: int, outdoors: bool = False) -> int:
    """Added to initiative (PROBE_INIT): a Military Scout's 2 under the open sky (OUTDOORS), a
    Myrmidon's 2 less, a Wayfinder's own 2 more (on top of its Path-finder's 1 for the party).
    (A Sentinel's 2 more went in 2.18.)"""
    if kid == MYRMIDON:
        return MYRMIDON_INITIATIVE
    if kid == WAYFINDER:
        return WAYFINDER_INITIATIVE
    return 2 if kid == SCOUT and outdoors else 0


# Path-finder: while a Wayfinder of the party is up, each party member's initiative 1 more
# (DSCLOG's PATH_UP, in PROBE_INIT), and the Wayfinder's own 2 more (WAYFINDER_INITIATIVE). (Up to
# 2.17 their Move in a fight too, and 1 less for the party while one was down.)
PATH_INITIATIVE, WAYFINDER_INITIATIVE = 1, 2
# attacking from behind: 2 to hit (the game's), a Rescuer's 1 (DSCLOG's KIT_REAR); a Military
# Scout never backstabs (KIT_REAR takes it back)
REAR, RESCUER_REAR = 2, 1


def rear_to_hit(kid: int) -> int:
    """What attacking from behind adds to hit for a character of kit KID (KIT_REAR)."""
    return RESCUER_REAR if kid == RESCUER else REAR


def backstab_times(kid: int, times: int) -> int:
    """A backstab's multiplier, TIMES the game's by thief level (x2 to x5), for a character of kit
    KID (DSCLOG's STAB_TIMES): an Assassin's one more (x3 to x6)."""
    return times + 1 if kid == ASSASSIN else times


def backstabs(kid: int, outdoors: bool) -> bool:
    """Whether a character of kit KID can backstab (KIT_REAR: a Military Scout only under the open sky, OUTDOORS)."""
    return kid != SCOUT or outdoors


GHETTO_OTHER_TO_HIT = -1  # (a Ghetto Fighter with anything but a dagger, melee or missile: KIT_TO_HIT)


def ghetto_to_hit(kid: int, kind: Optional[int]) -> int:
    """A Ghetto Fighter's 1 worse to hit with anything but a dagger (KIND the weapon kind, None
    for none)."""
    return GHETTO_OTHER_TO_HIT if kid == GHETTO and kind != DAGGER else 0
SCOUT_MISSILE_KINDS = frozenset((BOW, BOW + 1, BOW + 2))  # (the bow, sling and staff sling)


SPELL_ARROW_LEVELS = (5, 9, 13)  # a Spellarcher's preserver levels for its spell arrows' +1, +2 and +3
# (+3 for Wake of the Ravager's higher levels: the owner's 2026-11-26)


def arrow_plus(kid: int, plus: int, spell_arrow: bool = False, preserver_level: int = 0) -> int:
    """An arrow's plus as a character of kit KID shoots it from a bow (PROBE_ARROW): a Spellarcher's
    spell arrows (SPELL_ARROW) +1 from its 5th preserver level, +2 from its 9th and +3 from its 13th (a cursed one's
    minus counted as none), so they hurt what only magic weapons hurt; any other arrow as it is.
    Anyone not in the party shoots them as a Spellarcher, its highest level for PRESERVER_LEVEL
    (spellarrows.archer_level)."""
    if kid != SPELLARCHER or not spell_arrow:
        return plus
    best = max(plus, 0)
    for bonus, level in enumerate(SPELL_ARROW_LEVELS, 1):
        if preserver_level >= level:
            best = max(best, bonus)
    return best


POISON_POWER = 176  # the monsters' "poison (10 damage)", a Poisoner's weapon's first hit in a fight (PROBE_POISON)
TSR_POISON_USED = 1860  # DSCLOG's header: bit N member N's main hand has poisoned this fight, N + 4 its off hand


# a Wild Fury's Wild Fighting (wild.py; DSCLOG's KIT_WILD): checked against CON - 4 as a fight starts,
# for the fight. Whatever the check, 3 worse to hit and AC 3 worse (no worse than WILD_AC_MOST);
# passed, also 1 more attack a round in melee (2 halves) and 3 more damage; every fight.
WILD_TO_HIT_MOD, WILD_DAMAGE, WILD_HALVES, WILD_AC, WILD_AC_MOST = -3, 3, 2, 3, 10  # (_MOD signed: DSCLOG's WILD_TO_HIT, 3)


def wild_check(con: int, d20: int) -> bool:
    """Wild Fighting's check: a D20 of CON - 4 or less (the proficiency's, at WILD_CHECK); a natural
    20 always fails."""
    return d20 <= con + WILD_CHECK and d20 != 20


def wild_ac(ac: int) -> int:
    """AC (lower is better) fighting wild: WILD_AC worse, but no worse than WILD_AC_MOST (one
    already worse kept as it is)."""
    return ac if ac >= WILD_AC_MOST else min(ac + WILD_AC, WILD_AC_MOST)


def missile_to_hit(kid: int, kind: Optional[int], outdoors: bool) -> int:
    """Added to hit with a missile weapon of KIND (KIT_TO_HIT): a Military Scout's 1 with a bow,
    sling or staff sling under the open sky."""
    return int(kid == SCOUT and outdoors and kind in SCOUT_MISSILE_KINDS)


def cast_spell(spell: int) -> bool:
    """Whether SPELL is a wizard's or priest's, the game's or a new one, not a psionic power or a monster's own
    (SAVE_SPELL)."""
    return 0 <= spell <= SPELL_LAST or spell in NEW_WIZARD_SPELLS or spell in NEW_PRIEST_SPELLS


def save(kid: int, spell: int) -> int:
    """Added to a saving throw against SPELL (KIT_SAVE): a Sentinel's -1 against a wizard's or
    priest's spell, a Myrmidon's -4 against a charm."""
    if kid == SENTINEL and cast_spell(spell):
        return -1
    if kid == MYRMIDON and spell in CHARMS:
        return -4
    return 0


def champion(kid: int, shield: bool, melee: bool) -> Tuple[int, int]:
    """(to hit, damage) an Arena Champion or Sentinel adds to an attack (KIT_CHAMPION), in melee
    only: an Arena Champion with a shield in a hand +1 and +1, a Sentinel nothing; with none, -1 to
    hit, either."""
    if kid not in (CHAMPION, SENTINEL) or not melee:
        return 0, 0
    if shield:
        return (1, 1) if kid == CHAMPION else (0, 0)
    return -1, 0


BAD_LUCK = 25  # (a Swashbuckler's bad luck: 0 to this off each thief skill roll, rolled each time)
TSR_BAD_LUCK = 1862  # DSCLOG's header: the last one PROBE_BELT rolled (a byte), and whose (+1863, a word: the creature)


def bad_luck(kids, rng=None) -> int:
    """What a Swashbuckler's bad luck takes off one thief skill roll (DSCLOG's PROBE_BELT for the
    game's rolls; the Loader's own, pickpocket.py and stealth.py, the same): 0 to BAD_LUCK, by
    RNG (random.randint's form) for one of KIDS; 0 for anyone else. The skills shown are without it."""
    if SWASHBUCKLER not in kids:
        return 0
    import random
    return (rng or random.randint)(0, BAD_LUCK)


def thief_skill(kid: int, skill: int, outdoors: bool = False) -> int:
    """Added to a thief skill (game.THIEF_SKILLS' numbers; DSCLOG's KIT_SKILL): SKILLS' (an
    Assassin's -15 to pick pockets and open locks, a Shadowblade's, Ghetto Fighter's and
    Wayfinder's; a Swashbuckler's none here: its bad luck is rolled each time, bad_luck); a Military Scout's +10 to finding traps,
    moving silently, hiding and climbing under the open sky (OUTDOORS), -5 under a roof."""
    if kid == SCOUT:
        return (SCOUT_OUT if outdoors else SCOUT_IN) if skill in SCOUT_SKILLS else 0
    return SKILLS[kid][skill] if kid in SKILLS and 0 <= skill < 8 else 0


def stealth(kid: int) -> int:
    """Added to a ranger's hiding in shadows and moving silently (the stealth rule's, rolled by
    the Loader): a Stalker's 15."""
    return 15 if kid == STALKER else 0


def second_sphere(kid: int, sheet: bytes) -> Optional[int]:
    """An Elementalist's second sphere (0 air to 3 water), or None (not one, or none chosen), as
    DSCLOG's EL_SECOND."""
    if kid != ELEMENTALIST or len(sheet) <= SPHERE2 or not 1 <= sheet[SPHERE2] & SPHERE2_MASK <= 4:
        return None
    return (sheet[SPHERE2] & SPHERE2_MASK) - 1


_PRIEST, _WARRIOR = frozenset(range(1, 9)), frozenset((9, 10)) | frozenset(RANGER_CLASSES)
_NO_SHIELD = frozenset(range(5, 9)) | {11}  # (druids and the preserver: no shield)
# By kit, the classes (1-17) a human with it may not change to (DSCLOG's DUAL_BANS): its own slot
# table would take the new class's place (a Seeker's or Justifier's priest slots, a Shinobi's
# wizard ones); a warrior's THAC0 is a warrior class's already (Swashbuckler, Crusader, Battle
# Mage, Mind Warrior); it needs a shield the class can't hold (Arena Champion, Sentinel), or a
# two-handed melee weapon the class can't use (Brute: a psionicist's, an air cleric's); a Stalker's
# hiding would add to a thief's own (the thief); a Grove Warden's AC to a gladiator's own (the
# gladiator); a Healer's sphere is water's only (the rangers of air, earth and fire). The game itself
# keeps a priest from the other priest class and a ranger (good) from the druid (true neutral), so the
# priests in _PRIEST and _NOT_WATER only stand guard.
_NOT_WATER = frozenset((1, 2, 3, 5, 6, 7, 13, 14, 15))
DUAL_BANS = {SEEKER: _PRIEST, JUSTIFIER: _PRIEST, SHINOBI: frozenset((11,)),
             **{k: _WARRIOR for k in WARRIOR_THAC0},
             CHAMPION: _NO_SHIELD, SENTINEL: _NO_SHIELD, BRUTE: frozenset((1, 12)),
             STALKER: frozenset((17,)), GROVE_WARDEN: frozenset((10,)), HEALER: _NOT_WATER}


def dual_banned(kid: int, cls: int) -> bool:
    """Whether a human with kit KID (asleep or not) may not change to class CLS (1-17), as DSCLOG's
    PROBE_DUAL_BAN greys it on the DUAL window (DUAL_BANS)."""
    return cls in DUAL_BANS.get(kid, ())


# Kits barred from going together, either way round (DSCLOG's KIT_PAIRS): one needing a shield and one
# forbidding it (Arena Champion, Sentinel; Twin-blade, Shinobi, Ravager); two-weapon fighting and
# an off hand free of weapons (Twin-blade, Healer); a two-handed weapon and weapons it can't be
# (Brute; Shinobi, Lifebinder); two ACs that grow by level, one on top of the other (Ravager, Grove
# Warden); a warrior's THAC0 twice over (WARRIOR_THAC0: Swashbuckler, Crusader, Battle Mage, Mind Warrior).
KIT_PAIRS = frozenset(frozenset(p) for p in (
    (CHAMPION, TWIN_BLADE), (CHAMPION, SHINOBI), (CHAMPION, RAVAGER), (SENTINEL, TWIN_BLADE),
    (SENTINEL, SHINOBI), (SENTINEL, RAVAGER), (TWIN_BLADE, HEALER), (BRUTE, SHINOBI), (BRUTE, LIFEBINDER),
    (RAVAGER, GROVE_WARDEN),
    *((a, b) for a in WARRIOR_THAC0 for b in WARRIOR_THAC0 if a < b)))


def dual_kit_banned(kid: int, classes, kids, new: int) -> bool:
    """Whether a human changing class may not take kit KID for its new class NEW (1-17), CLASSES the
    classes it had and KIDS their kits (asleep too), as DSCLOG's DK_BANNED blanks it on the KIT
    menu: a Healer for a cleric not of water (HEALER_SPHERE), the kit's DUAL_BANS hold one of the
    classes, or it and one of the kits are a KIT_PAIRS pair. (The kits' own DUAL_BANS on the new
    class are the DUAL window's: dual_banned.)"""
    if kid == HEALER and new != HEALER_SPHERE_CLASS:
        return True
    return any(c in DUAL_BANS.get(kid, ()) for c in classes) or any(frozenset((kid, k)) in KIT_PAIRS for k in kids)


def spell_spheres(kid: int, cls: int, second: Optional[int], spheres: int) -> int:
    """A spell's mask of the classes that cast it (SPHERES), for a caster of class CLS with kit KID:
    an Elementalist's second sphere's spells its own class's too (DSCLOG's EL_SPHERES: the second
    sphere's cleric bit, 4 the air cleric's to 20h the water cleric's, brings its class's, 2 << CLS);
    a Healer's, the sphere of the cosmos's: the spells every druid casts and no cleric (Cure
    Serious and Critical Wounds, Raise Dead...), by its element's druid's bit, 2 << (CLS + 4), as a
    water druid's spells are a water cleric's and the cosmos's (DSCLOG's HEALER_COSMOS)."""
    if kid == ELEMENTALIST and second is not None and spheres & (4 << second):
        spheres |= 2 << cls
    if kid == HEALER and 1 <= cls <= 4 and spheres & (2 << (cls + 4)):
        spheres |= 2 << cls
    return spheres


KNOWN_SPELLS_PTR = 0x132A  # DS: far pointer to the party's known spells, a byte for each (0 to 137)
PRIEST_SPELLS = range(0x45, 0x8A)  # the priest spells (Bless to Wall of Fire)


def cosmos_spells(gd, member: int) -> List[str]:
    """A Healer in the party (its cleric class 1-4) knows the sphere of the cosmos's spells, as
    DSCLOG's PROBE_EL_KNOW marks them when it is made: those a Healer casts (spell_spheres) and its
    cleric doesn't, marked known as the game marks a priest's (the low four bits 1). For a Healer
    made before the cosmos was its (2.5.0 or earlier), whose spells were marked then. Lines for the
    log, the spells newly known."""
    from . import game, kitpages
    rec = gd.creature(member)
    if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or HEALER not in gd.kit_ids(member):
        return []
    sheet = gd.sheet(member)
    cls = kitpages.kit_class_of(sheet, HEALER)
    if not 1 <= cls <= 4:
        return []
    base = (gd.load_seg + game.SPELL_SPHERES_SEG) * 16 + game.SPELL_SPHERES_OFF
    masks = gd.guest.read(base, (PRIEST_SPELLS.stop) * game.SPELL_SPHERES_SIZE)
    known_at = game.table_pointer(gd.guest, gd.ds, KNOWN_SPELLS_PTR) + member * (game.SPELL_COUNT + 1)
    known = gd.guest.read(known_at, game.SPELL_COUNT + 1)
    learnt = []
    for spell in PRIEST_SPELLS:
        mask = struct.unpack_from("<I", masks, spell * game.SPELL_SPHERES_SIZE)[0]
        own = 2 << cls
        if mask & own or not spell_spheres(HEALER, cls, None, mask) & own or known[spell] & 0x0F \
                or spell in NO_HARM:  # (its harming ones never: AV_HARM)
            continue
        gd.guest.write(known_at + spell, bytes(((known[spell] & 0xF0) | 1,)))
        learnt.append(gd.spell_name(spell))
    if not learnt:
        return []
    return [f"{gd.creature_name(member)}, a Healer, knows the spells of the sphere of the cosmos: {', '.join(learnt)}"]


def avenger_heals(gd, member: int) -> List[str]:
    """A Wilderness Avenger in the party knows no healing spell (AVENGER_NO_HEAL), a Healer or
    Lifebinder no harming one (NO_HARM), as DSCLOG's AV_KNOW keeps them from it when it is made (a
    level up marks no priest spells): one made before (a Wilderness Avenger of 2.10.0 or earlier,
    a Healer or Lifebinder of 2.17 or earlier) has them marked not known, as the game marks a
    priest's (the low four bits 0). Lines for the log, the spells taken away."""
    from . import game
    rec = gd.creature(member)
    if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
        return []
    kids = gd.kit_ids(member)
    kid = next((k for k in (AVENGER, HEALER, LIFEBINDER) if k in kids), None)
    if kid is None:
        return []
    barred, what = (AVENGER_NO_HEAL, "healing") if kid == AVENGER else (NO_HARM, "harming")
    known_at = game.table_pointer(gd.guest, gd.ds, KNOWN_SPELLS_PTR) + member * (game.SPELL_COUNT + 1)
    known = gd.guest.read(known_at, game.SPELL_COUNT + 1)
    gone = []
    for spell in sorted(s for s in barred if s < len(known)):
        if known[spell] & 0x0F:
            gd.guest.write(known_at + spell, bytes((known[spell] & 0xF0,)))
            gone.append(gd.spell_name(spell))
    if not gone:
        return []
    return [f"{gd.creature_name(member)}, {'a Wilderness Avenger' if kid == AVENGER else 'a ' + name(kid)}, "
            f"can't know {what} spells. Taken away: {', '.join(gone)}"]


def allows(kid: int, typ: bytes, kind: Optional[int], chosen: Optional[int], specialize: bool) -> bool:
    """Whether the kit lets a character use an item type whatever its classes' lists and
    restrictions (TYP its record, KIND its weapon kind or None), as DSCLOG's KIT_ALLOWS: a Battle
    Mage the weapons of its chosen weapon spec (CHOSEN, with weapon specialization on: SPECIALIZE)
    and light armour (leather, or of no material; not a shield); a Battle Dancer long swords and
    bows (DANCER_KINDS), whatever its cleric's sphere."""
    if kid == BATTLE_DANCER:
        return kind in DANCER_KINDS
    if kid != BATTLE_MAGE:
        return False
    flags, kinds, mat = typ[0], typ[0x0F], typ[8] & 0x4F
    if kinds & ARMOUR:
        return not flags & SHIELD and mat in (LEATHER, NO_MATERIAL_BIT)
    return specialize and kind is not None and kind == chosen


def forbids_off_hand(kid: int, typ: bytes) -> bool:
    """Whether the kit keeps an item from the off hand: anything a Battle Mage's, a weapon a
    Healer's (DSCLOG's KIT_FORBIDS with KF_OFF_HAND)."""
    return kid == BATTLE_MAGE or kid == HEALER and bool(typ[0] & (MELEE | MISSILE | THROWN))


# the kits held to light armour (DSCLOG's KIT_LIGHT), while awake: asleep after a change of class,
# the limit sleeps with the kit (up to 2.18's first changes, kept)
LIGHT_KITS = frozenset((ASSASSIN, SHINOBI, SHADOWBLADE, POISONER))
# the kits that wear no armour, helm or shield at all (DSCLOG's KIT_LIGHT, its BARE): Dragon
# #214's "The Complete Half-Elf" Spellarcher; bracers, robes and a cloak of protection aren't armour
BARE_KITS = frozenset((SPELLARCHER,))


def light_only(kid: int, typ: bytes) -> bool:
    """Whether kit KID, awake or asleep, keeps its character from item type TYP: armour that isn't
    light, for LIGHT_KITS; any armour, helm or shield, for BARE_KITS (DSCLOG's KIT_LIGHT)."""
    if kid in BARE_KITS:
        from . import restrict
        return bool(typ[0x0F] & ARMOUR) and not restrict.is_bracers(typ) and not restrict.is_robe(typ) \
            and typ[9] != restrict.CLOAK_SLOT
    return kid in LIGHT_KITS and bool(typ[0x0F] & ARMOUR) and not typ[0] & SHIELD \
        and typ[8] & 0x4F not in (LEATHER, NO_MATERIAL_BIT)


def forbids(kid: int, typ: bytes, kind: Optional[int], half_giant: bool, spec: bool = False,
            off_hand: bool = False, sphere: int = 0, cahulaks: bool = False, level: int = 0) -> bool:
    """Whether the kit keeps a character from an item type (TYP its record; KIND its weapon kind,
    or None), as DSCLOG's KIT_FORBIDS: a Ravager a shield, a missile or thrown weapon and armour that isn't
    light; a Twin-blade a shield, and a two-handed weapon (but a
    half-giant's, HALF_GIANT: with the rule for its hands); a Brute a one-handed melee weapon, a
    shield (but a half-giant's), and, choosing a weapon spec (SPEC), a missile weapon; a Stalker
    armour that isn't light; a Grove Warden a weapon (of a kind) its druid's SPHERE doesn't allow,
    as a cleric's (the bow too); a Lifebinder a weapon of a kind not
    blunt; a Shinobi a shield, armour that isn't light, a weapon not of SHINOBI_KINDS; a Seeker a
    weapon (of a kind) its SPHERE (0 air to 3 water) doesn't allow, as a cleric's
    (restrict.sphere_allows), the bow too until its LEVEL is proficiencies.SEEKER_BOW; a Battle Dancer a shield, and a weapon not of
    DANCER_KINDS; a Shadowblade, a Ghetto Fighter and a Rescuer a shield. Going to the off hand (OFF_HAND): nothing for a Battle
    Mage, no weapon for a Healer."""
    flags, kinds, mat = typ[0], typ[0x0F], typ[8] & 0x4F
    weapon = bool(flags & (MELEE | MISSILE))
    if off_hand and forbids_off_hand(kid, typ):
        return True
    light = not kinds & ARMOUR or bool(flags & SHIELD) or mat in (LEATHER, NO_MATERIAL_BIT)
    if kid == RAVAGER:
        return bool(flags & (SHIELD | MISSILE | THROWN)) or not light
    if kid == TWIN_BLADE:  # (the CAHULAKS, a blade in each hand, its own)
        return bool(flags & SHIELD) or weapon and bool(kinds & TWO_HANDED) and not half_giant and not cahulaks
    if kid == BRUTE:
        if flags & SHIELD:
            return not half_giant
        if flags & MELEE:  # (the CAHULAKS two weapons to it, not one two-handed one)
            return not kinds & TWO_HANDED or cahulaks
        return bool(flags & MISSILE) and spec
    if kid == STALKER:
        return bool(kinds & ARMOUR) and not flags & SHIELD and mat not in (LEATHER, NO_MATERIAL_BIT)
    if kid == GROVE_WARDEN:
        from . import restrict
        return weapon and kind is not None and not restrict.sphere_allows(sphere, typ, kind)
    if kid == LIFEBINDER:
        return kind is not None and kind not in BLUNT
    if kid == SEEKER:
        from . import proficiencies, restrict
        if kind == BOW and proficiencies.any_bow(level):
            return False
        return weapon and kind is not None and not restrict.sphere_allows(sphere, typ, kind)
    if kid == SHINOBI:
        if flags & SHIELD:
            return True
        if kinds & ARMOUR:
            return mat not in (LEATHER, NO_MATERIAL_BIT)
        return kind is not None and kind not in SHINOBI_KINDS
    if kid == BATTLE_DANCER:
        return bool(flags & SHIELD) or kind is not None and kind not in DANCER_KINDS
    if kid in (SHADOWBLADE, GHETTO, RESCUER):
        return bool(flags & SHIELD)
    return False
