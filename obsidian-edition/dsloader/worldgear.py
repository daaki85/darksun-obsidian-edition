"""New weapons and bracers in the world: merchants' stock and people's packs.

- The Loader's plain weapons (weaponchoice.py): the bone and obsidian short swords and axes, the
  obsidian mace and a plain metal short sword. The game has no other short sword than Kurzak's,
  no axe but a metal one, and no obsidian mace but Blackmace. The two merchants who sell plain
  weapons stock them, and a few kinds of people carry one, as their loot.
- Metal versions of the plain weapons the game has in no metal (a dagger but Dag's Dagger +3, a
  mace, a great axe, a pick, a polearm): one each, on people who fight with the like.
- Magic weapons of the kinds the game has none of (a club, a pick, a staff sling; a short sword
  but Shadowseeker): one each, priced as the game's magic weapons of the like.
- A circlet and a crown, worn on the head and not armour (no AC; bracers of defense and a
  preserver's spells go with them), each with a spell the game keeps on its wearer while it's
  worn, as it does its own magic items': Arrowbane, Protection from Normal Missiles, sold by
  Kel; the Sunking Crown, Protection from Evil, worn by Keldar, the templar of Dagolar's tunnels.
- The Warden's Plate, plate mail +1 (DSCLOG's plate types: AC 3 chest, 2 arms, 2 legs, as AD&D's
  piecemeal plate; the helm the game's metal one): placed in the sequel since 2026-12-21
  (ravgear.WARDENS_PLATE), its records kept for the saves that hold it. The chest puts Resist
  Fire on its wearer while worn, the helm Cloak of Bravery; the arms and legs are plain.
- The Cloak and Boots of Elvenkind (DSCLOG's types, the game's Cloak's and Boots', for thieves and
  rangers; their stealth: stealth.py): the cloak the Elven Leader's gift with his Gythka (+2: his
  script gives it: elvenleader.py), the boots in the buried chest of Kel's caravan, with the
  Cahulaks +1.
- The Searing Blade, an obsidian short sword +2 (fire and earth clerics, psionicists and thieves
  can wield it) whose blade burns what it hits, as the game's Dark Flame does with Burning Hands:
  Focus Heat, the fire clerics' spell, cast as a weapon's spells are, at caster level 0: 2d6 of
  fire to the one hit, a save for half (AD&D's flame blade: 1d6 of fire; the game's Produce Fire,
  1d6, sets the ground alight and burns friends standing there): in the pack of the Hot Springs'
  Templar (the one with the Drake Shield). It was the Flame Blade, an obsidian long sword +1, up to
  2.18.0 (the user's choice, 2026-11-17: the priest spell's weapon has that name); a saved game's
  is made the Searing Blade as the game runs (mend_items).
- The magic axes: Drakejaw, a bone axe +1, on one of the Magera guarding the wagon's prisoners;
  Glasshewer, an obsidian axe +2, on the elven slavers' Templar; Headsman, a metal great axe +2,
  in the arena Announcer's stash (with the Grey Isles, on the outpost's captain: areastory.GIFTS). And the Elven Leader's Gythka +1 made +2.
- The magic cahulaks (of the Loader's materials: the game's are bone): Emberlash, an obsidian
  cahulaks +1, on Uzoma, the leader of the Drajian patrol at the Hot Springs; Ironwhirl, a metal
  cahulaks +2, on the Subterranean Temple's weapon rack. And the plain ones in the shops: metal at
  the Weapon Merchant's, obsidian at Jark's.
- Weapons for those who had too few magic ones: Galefang, a metal dagger +2 of DSCLOG's own type
  (made when no dagger was an air cleric's; now every one is), on the Rogue Shaman; Mindshard, an obsidian short sword +1, on Maris,
  and Stillwater, a bone short sword +1, in the chest Chaya gives as her apology (psionicists',
  alone or with a cleric's); the game's own Polearm +1, which it defines but never places or gives,
  on Seref, the Draj agent at the Elven Caravan (where the cluebook puts it); Linebreaker, a metal
  polearm +2, on the Troop Leader; Spellthorn, a double spear +1 (up to 3.0.8 a bone polearm +1 called Thornwall: the
  ready-made Gerakis's weapon spec, Daaki's ask, 2027-01-01), on the slave pens' weapon rack once Semyon has told of it (semyon.ship).
- Magic shields, which the game has two of (the Drake Shield +1 and El's Shield +2, both
  leather): Gutterward, a wooden shield +1, on a skeleton in the warrens (one of the region's
  three, given an object of its own: the skeletons of five regions share theirs); Ironbulwark, a
  metal shield +3 (DSCLOG's type: the game has no metal shield), carried by the Guardian of
  Balkazar's fortress.
- Bracers of defense (DSCLOG's BRACERS type, worn on the arms: their plus counts for AC while neither
  armour nor a helm is worn), now that a preserver can't cast in armour: on three
  of the game's wizards, better the later they're met, and the arena's champion defiler (AC 6).

All of them are in the game's data (dataitems.py): the Loader writes them into their people's
and chests' objects in its copy of SEGOBJEX.GFF, by the Options tab's switches, so a new game
has them where the game makes those people and chests. People of a kind who share an object
(the Tari, Renegades, Wild Muls) each carry the item; one Undermountain miner
and one Magera have an object of their own for theirs (a copy of their kind's, and their region's entity
pointing to it, in the Loader's copy of that region's file).
"""

import logging
import struct
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import dataitems, game, gff, lightart, npcitems, specialize, torchfuel, weaponchoice
from .files import opened
from .game import table_pointer

_log = logging.getLogger(__name__)

# the bone long sword the game's merchants sell (SEGOBJEX's), which the weapons are made from
TEMPLATE = npcitems._item("0cfc000000002d000000510000000000" "04ff1c0000")
KIND = specialize.KINDS.index
BONE_SHORT_SWORD = weaponchoice.PLAIN[KIND("short sword")]
OBSIDIAN_SHORT_SWORD = weaponchoice.OTHERS[KIND("short sword")][0]
BONE_AXE = weaponchoice.PLAIN[KIND("axe")]
OBSIDIAN_AXE = weaponchoice.OTHERS[KIND("axe")][0]
OBSIDIAN_MACE = weaponchoice.OTHERS[KIND("mace")][0]
METAL_SHORT_SWORD = (game.METAL_SHORT_SWORD_TYPE, 0x144, 0x10000 - 2427, 300)  # (the metal long sword: 500)
METAL_DAGGER = (game.METAL_DAGGER_TYPE, 0x10, 0x10000 - 2504, 50)
METAL_MACE = (game.METAL_MACE_TYPE, 0x13, 0x10000 - 2506, 200)
BONE_DAGGER = weaponchoice.OTHERS[KIND("dagger")][1]
BONE_GREAT_AXE = weaponchoice.PLAIN[KIND("great axe")]
OBSIDIAN_GREAT_AXE = weaponchoice.OTHERS[KIND("great axe")][0]
METAL_GREAT_AXE = weaponchoice.OTHERS[KIND("great axe")][1]  # (300)
METAL_PICK = (game.METAL_PICK_TYPE, 0xAD, 0x10000 - 2510, 150)
METAL_POLEARM = weaponchoice.OTHERS[KIND("polearm")][0]  # (250)
CAHULAKS_NAME = 0x14  # (the game's "Cahulaks")
METAL_CAHULAKS = (game.METAL_CAHULAKS_TYPE, CAHULAKS_NAME, 0x10000 - 2670, 200)  # (the champions' mul's)
OBSIDIAN_CAHULAKS = weaponchoice.OTHERS[KIND("cahulaks")][0]  # (15: an earth or fire cleric-warrior's start)
SCAR = 87  # (Scar's object: his obsidian long sword made obsidian cahulaks)
# the game's plain leather armour (its own records: SEGOBJEX's first of types 6, 7 and 8) and the
# champions' helm (champions.HELM),
# for Scar and his henchmen, who wore less than Merzol's gladiators and the champions after them
LEATHER_CHEST_ITEM = npcitems._item("02fc000000000a00000006000000000004ff070000")
LEATHER_ARM_ITEM = npcitems._item("01fc000000001400000007000000000004ff080000")
LEATHER_LEGS_ITEM = npcitems._item("fefb000000001400000008000000000004ff090000")
LEATHER_HELM_ITEM = npcitems._item("03fc000000000500000005000000000004ff060000")
# (type, name entry, picture, price) and plus, priced as the game prices its own: a melee weapon as
# the Obsidian Bloodwrath +1 (20,800, as its Hornblade +1 and Gythka +1), 20,800 a plus; a missile
# weapon far less, as its Sling +1 (2,800; the Chatkcha +1 1,800, the Sling +2 3,500)
PLUS_VALUE, SLING_VALUE = 20800, 2800
# each with a name of its own (DSCLOG's names; Alagorn tells their stories, alagorn.py)
GUTTERKNOT, DEEPBITER, WINDLASH, GREENBRIGHT = 0x14A, 0x14B, 0x14C, 0x14D
NAMES = {GUTTERKNOT: b"Gutterknot", DEEPBITER: b"Deepbiter", WINDLASH: b"Windlash", GREENBRIGHT: b"Greenbright"}
CLUB_1 = ((18, GUTTERKNOT, 0x10000 - 2494, PLUS_VALUE), 1)  # a club +1
PICK_1 = ((112, DEEPBITER, 0x10000 - 2496, PLUS_VALUE), 1)  # a stone pick +1
STAFF_SLING_1 = ((0, WINDLASH, 0x10000 - 2498, SLING_VALUE), 1)  # a staff sling +1
SHORT_SWORD_2 = ((game.METAL_SHORT_SWORD_TYPE, GREENBRIGHT, 0x10000 - 2500, 2 * PLUS_VALUE), 2)  # a metal short sword +2
# the magic axes: a bone axe +1 (a water cleric's), an obsidian axe +2 (a fire or earth cleric's),
# a metal great axe +2
DRAKEJAW, GLASSHEWER, HEADSMAN = 0x159, 0x15A, 0x15B
NAMES.update({DRAKEJAW: b"Drakejaw", GLASSHEWER: b"Glasshewer", HEADSMAN: b"Headsman"})
BONE_AXE_1 = ((game.BONE_AXE_TYPE, DRAKEJAW, 0x10000 - 2554, PLUS_VALUE), 1)
OBSIDIAN_AXE_2 = ((game.OBSIDIAN_AXE_TYPE, GLASSHEWER, 0x10000 - 2556, 2 * PLUS_VALUE), 2)
GREAT_AXE_2 = ((game.METAL_GREAT_AXE_TYPE, HEADSMAN, 0x10000 - 2558, 2 * PLUS_VALUE), 2)
# the weapons for those who had too few magic ones: an air cleric's dagger +2 (DSCLOG's own type: no dagger
# of the game's is an air cleric's), an obsidian and a bone short sword +1 (a psionicist's, alone or
# with a fire, earth or water cleric's), a metal polearm +2 (the game has no polearm to find) and a
# double spear +1
GALEFANG, MINDSHARD, STILLWATER, LINEBREAKER, SPELLTHORN = 0x15C, 0x15D, 0x15E, 0x15F, 0x160
NAMES.update({GALEFANG: b"Galefang", MINDSHARD: b"Mindshard", STILLWATER: b"Stillwater", LINEBREAKER: b"Linebreaker",
              SPELLTHORN: b"Spellthorn"})
AIR_DAGGER_2 = ((game.AIR_DAGGER_TYPE, GALEFANG, 0x10000 - 2564, 2 * PLUS_VALUE), 2)
OBSIDIAN_SHORT_SWORD_1 = ((game.OBSIDIAN_SHORT_SWORD_TYPE, MINDSHARD, 0x10000 - 2566, PLUS_VALUE), 1)
BONE_SHORT_SWORD_1 = ((game.BONE_SHORT_SWORD_TYPE, STILLWATER, 0x10000 - 2568, PLUS_VALUE), 1)
POLEARM_2 = ((game.METAL_POLEARM_TYPE, LINEBREAKER, 0x10000 - 2570, 2 * PLUS_VALUE), 2)
BONE_POLEARM = 19  # (the game's Polearm, of bone)
SPELLTHORN_1 = ((game.DOUBLE_SPEAR_TYPE, SPELLTHORN, 0x10000 - 2762, PLUS_VALUE), 1)
# (the game's own Polearm +1, its object 1577: the game defines it but never places or gives it; the
# cluebook has it in the Elven Caravan. Carried by Seref, the Draj agent there, and so by the Seref
# its scripts make for his encounter on the road (171's 25h makes a copy of his object, 203))
GAME_POLEARM_1 = ((BONE_POLEARM, 0x12, 0x10000 - 1577, 20000), 1)
SEREF = 203
# the weapons for the kits with too few (the dagger fighters, the archers, the thri-kreen): a bone
# dagger +1 in Merzol's hay stash (his script's: haystash.py), an obsidian dagger +2 on the Lava
# Rift's Hermit (in place of his stone one), a bow +1 the Bowyer sells (priced as a melee weapon:
# the game's Bow +2 is 50,800), a chatkcha +2 on a thri-kreen of the Gemfields' packs
HAYNEEDLE, NIGHTSLIVER, DUNESONG, SKYCUTTER = 0x165, 0x166, 0x167, 0x168
NAMES.update({HAYNEEDLE: b"Hayneedle", NIGHTSLIVER: b"Nightsliver", DUNESONG: b"Dunesong", SKYCUTTER: b"Skycutter"})
HAYNEEDLE_OBJECT = 2590  # (its picture's object: the item the hay stash's script drops)
BONE_DAGGER_1 = ((game.BONE_DAGGER_TYPE, HAYNEEDLE, 0x10000 - HAYNEEDLE_OBJECT, PLUS_VALUE), 1)
OBSIDIAN_DAGGER = 17  # (the game's Dagger, of obsidian; its other, 33, is stone)
OBSIDIAN_DAGGER_2 = ((OBSIDIAN_DAGGER, NIGHTSLIVER, 0x10000 - 2592, 2 * PLUS_VALUE), 2)
BOW = 1  # (the game's Bow)
BOW_1 = ((BOW, DUNESONG, 0x10000 - 2594, PLUS_VALUE), 1)
CHATKCHA = 48
CHATKCHA_2 = ((CHATKCHA, SKYCUTTER, 0x10000 - 2596, 3500), 2)  # (as the game's Sling +2)
HERMIT, LAVA_RIFT = 81, 0x1B
STONE_DAGGER = 33
GEMFIELDS, GEMFIELDS_KREEN, THRIKREEN = 0x06, 22, 215  # (one of a pack: object 215 is shared)
# the Elven Leader's Gythka +1 (in his pack, object 124; and the item his script gives, a new one of
# object 2534) a Gythka +2
ELVEN_LEADER, ELVEN_GYTHKA = 124, 2534

BRACERS_NAME = 0x149  # the name entry DSCLOG adds ("Bracers/Defns": with its plus, it fits the item box)
ARROWBANE, SUNKING_CROWN = 0x14E, 0x14F  # and the circlet's and crown's
NAMES[ARROWBANE], NAMES[SUNKING_CROWN] = b"Arrowbane", b"Sunking Crown"
ITEM_SPELL, ITEM_SPELL_SHOWN = 0x0F, 0x02  # a magic item's spell, one past its number (as arms.py's)
PROT_MISSILES, PROT_EVIL = 36, 76  # the game's Prot'n from Normal Missiles, Protection from Evil
HEAD = game.EQUIP_SLOTS.index("head")
ARM = game.EQUIP_SLOTS.index("arm")


def weapon(spec: Tuple[int, int, int, int], plus: int = 0) -> bytes:
    """A weapon's item record, in no list and no slot."""
    rec = bytearray(weaponchoice.plain_weapon(TEMPLATE, 0, spec)[0])
    rec[game.ITEM_PLUS] = plus
    return bytes(rec)


BRACERS_POINT_PRICE = 3000  # (the Dungeon Master's Guide's: AC 8 6,000 to AC 2 24,000)


def bracers_price(ac: int) -> int:
    """Bracers of defense of armour class AC's price: BRACERS_POINT_PRICE a point of AC better than 10."""
    return BRACERS_POINT_PRICE * (10 - ac)


def bracers(ac: int) -> bytes:
    """Bracers of defense of armour class AC (AD&D's 2-8): a plus of 10 - AC, priced as the Dungeon Master's Guide
    has them, 3,000 a point of AC (bracers_price: AC 8 6,000, AC 2 24,000; the user's, 2026-11-29)."""
    from . import icons
    rec = bytearray(TEMPLATE)
    struct.pack_into("<H", rec, 0, icons.PICTURES[icons.bracers_name(ac)])
    struct.pack_into("<H", rec, weaponchoice.ITEM_VALUE, bracers_price(ac))
    struct.pack_into("<H", rec, game.ITEM_TYPE, game.BRACERS_TYPE)
    struct.pack_into("<H", rec, game.ITEM_NAME, BRACERS_NAME)
    rec[game.ITEM_PLUS] = 10 - ac
    return bytes(rec)


def head_item(type_: int, name: int, picture: int, value: int, spell: int) -> bytes:
    """A circlet's or crown's item record: its spell put on its wearer while worn."""
    rec = bytearray(TEMPLATE)
    struct.pack_into("<H", rec, 0, picture)
    struct.pack_into("<H", rec, ITEM_SPELL_SHOWN, spell + 1)  # (as the game keeps it)
    struct.pack_into("<H", rec, weaponchoice.ITEM_VALUE, value)
    struct.pack_into("<H", rec, game.ITEM_TYPE, type_)
    struct.pack_into("<H", rec, game.ITEM_NAME, name)
    rec[ITEM_SPELL] = spell + 1
    return bytes(rec)


# priced as the game's magic helms: the Helm of Might 30,000, the Helm of Contemplation 35,000
ARROWBANE_ITEM = head_item(game.CIRCLET_TYPE, ARROWBANE, 0x10000 - 2514, 30000, PROT_MISSILES)
CROWN_ITEM = head_item(game.CROWN_TYPE, SUNKING_CROWN, 0x10000 - 2516, 40000, PROT_EVIL)


WARDENS_CHEST, WARDENS_ARMS, WARDENS_LEGS, WARDENS_HELM = 0x150, 0x151, 0x152, 0x153
NAMES.update({WARDENS_CHEST: b"Warden's Chest", WARDENS_ARMS: b"Warden's Arms", WARDENS_LEGS: b"Warden's Legs",
              WARDENS_HELM: b"Warden's Helm"})
RESIST_FIRE, CLOAK_OF_BRAVERY = 87, 109
METAL_HELM_TYPE = 89  # (the game's metal helm: the Helm of Contemplation's)


def armour(type_: int, name: int, picture: int, value: int, spell: Optional[int] = None, plus: int = 1) -> bytes:
    """A piece of magic armour's item record: SPELL, if any, put on its wearer while worn."""
    rec = bytearray(head_item(type_, name, picture, value, spell or 0))
    if spell is None:
        struct.pack_into("<H", rec, ITEM_SPELL_SHOWN, 0)
        rec[ITEM_SPELL] = 0
    rec[game.ITEM_PLUS] = plus
    return bytes(rec)


# the Warden's Plate (not placed here: the sequel's), priced as the game's own: the arms and legs (AC 3) as a piece of Grey's Scale (27,000, now AC 3
# too: scale's 1, +2), the chest (AC 4, a spell) 36,000, the helm as the Helm of Might (30,000)
WARDENS_PLATE = (
    armour(game.PLATE_CHEST_TYPE, WARDENS_CHEST, 0x10000 - 2538, 36000, RESIST_FIRE),
    armour(game.PLATE_ARMS_TYPE, WARDENS_ARMS, 0x10000 - 2540, 27000),
    armour(game.PLATE_LEGS_TYPE, WARDENS_LEGS, 0x10000 - 2542, 27000),
    armour(METAL_HELM_TYPE, WARDENS_HELM, 0x10000 - 2544, 30000, CLOAK_OF_BRAVERY),
)


# the Chitinward (the user's, 2026-11-30): a thri-kreen's own armour, resin-hardened chitin plates bound onto its
# shell, of no material, worn by a thri-kreen alone (DSCLOG's KREEN_RACE) and not armour to the class rules (a
# druid kreen wears it: KREEN_DX). Its types' AC 1 each, as leather's (npcitems.TYPES), a plus on top: this lesser
# one, no plus (the user's, 2026-12-22; +1 up to 2.21.7), takes a thri-kreen's own AC 5 to 2; the sequel's greater
# one is +1 (ravgear.GREATER_CHITINWARD, the chest with Free Action). Priced as the games' plain metal (chain) armour, 1,500
# the chest and 3,000 each limb (the user's, 2026-12-22; 10,000 and 6,000 before). Worn by the champions' Tohr-kreen (champions.py; the user's, 2026-11-30)
CHITINWARD_CHEST, CHITINWARD_ARMS, CHITINWARD_LEGS = 0x17A, 0x17B, 0x17C
NAMES.update({CHITINWARD_CHEST: b"Chitinward", CHITINWARD_ARMS: b"Chitinward Arms", CHITINWARD_LEGS: b"Chitinward Legs"})
CHITINWARD_PICTURES = (2740, 2742, 2744)  # (icons.ICONS' objects: the drawn shell pieces)
CHITINWARD_VALUES = (1500, 3000, 3000)
CHITINWARD = tuple(armour(kind, name, 0x10000 - picture, value, plus=0)
                   for kind, name, picture, value in zip(game.KREEN_TYPES, (CHITINWARD_CHEST, CHITINWARD_ARMS, CHITINWARD_LEGS),
                                                         CHITINWARD_PICTURES, CHITINWARD_VALUES))


CARAVAN_CHEST = 2293  # the elven caravan's buried chest (with the Cahulaks +1): a SEGOBJEX object
CLOAK_OF_ELVENKIND, BOOTS_OF_ELVENKIND = 0x154, 0x155
NAMES.update({CLOAK_OF_ELVENKIND: b"Cloak/Elvenkind", BOOTS_OF_ELVENKIND: b"Boots/Elvenkind"})
# priced as the game's magic clothes: its Serpent Boots 20,000, Chameleon Gloves 30,000
ELVEN_CLOAK = armour(game.ELVEN_CLOAK_TYPE, CLOAK_OF_ELVENKIND, 0x10000 - 2546, 25000, plus=0)
ELVEN_BOOTS = armour(game.ELVEN_BOOTS_TYPE, BOOTS_OF_ELVENKIND, 0x10000 - 2548, 20000, plus=0)
# the Boots of Speed (the DMG's: the user's, 2026-11-09): DSCLOG's type (the game's Boots', anyone's),
# in a fight its wearer's movement doubled and AC 2 better (BOOTS_MOVE, BOOTS_AC); 20,000, as the
# Encyclopedia Magica prices them and as the game's Serpent Boots. Carried by Dagger, the White Sand
# Outlaws' chief (202; script 133's second band: met whatever came of Hototo's, and fought for the slave)
BOOTS_OF_SPEED, DAGGER = 0x170, 202
DAKAREN = 20  # (who comes for the party once Jasmine is freed and the Silt Horrors are dead)
NAMES[BOOTS_OF_SPEED] = b"Boots of Speed"
SPEED_BOOTS = armour(game.SPEED_BOOTS_TYPE, BOOTS_OF_SPEED, 0x10000 - 2668, 20000, plus=0)
# the magic cahulaks of the Loader's types (the game has only bone ones): Emberlash, an obsidian
# cahulaks +1 (an earth or fire cleric's), on Uzoma, the leader of the Drajian patrol that comes to the
# Hot Springs once its templar is gone (196: RGNFF's, his alone); Ironwhirl, a metal cahulaks +2, on
# the weapon rack of the Subterranean Temple beneath Teaquetzl (2252: that rack's alone), with the
# game's Mace +2. Priced as the other named weapons, 20,800 a plus
EMBERLASH, IRONWHIRL = 0x171, 0x172
NAMES.update({EMBERLASH: b"Emberlash", IRONWHIRL: b"Ironwhirl"})
OBSIDIAN_CAHULAKS_1 = ((game.OBSIDIAN_CAHULAKS_TYPE, EMBERLASH, 0x10000 - 2676, PLUS_VALUE), 1)
METAL_CAHULAKS_2 = ((game.METAL_CAHULAKS_TYPE, IRONWHIRL, 0x10000 - 2678, 2 * PLUS_VALUE), 2)
UZOMA, TEMPLE_RACK, TEMPLE = 196, 2252, 0x2D
SEARING_BLADE_NAME, OBSIDIAN_LONG_SWORD, FOCUS_HEAT = 0x156, 45, 116
from . import robes  # noqa: E402 (the robes: the Veiled Robe sold by Kel)
VEILED_ROBE = armour(game.ROBE_TYPE, robes.VEILED, robes.PICTURE_VEILED, robes.VEILED_VALUE, plus=robes.VEILED_PLUS)
# the magic shields, priced as the game's (the Drake Shield +1 25,400, El's Shield +2 50,200): 25,000
# a plus, the +3 at 65,000 (a price is a word: the game's dearest, the Wand of Missiles, is 65,000)
GUTTERWARD, IRONBULWARK = 0x163, 0x164
NAMES.update({GUTTERWARD: b"Gutterward", IRONBULWARK: b"Ironbulwark"})
WOODEN_SHIELD_TYPE = 16  # (the game's wooden Shield; its other, 4, is leather)
WOODEN_SHIELD_1 = armour(WOODEN_SHIELD_TYPE, GUTTERWARD, 0x10000 - 2586, 25000)
METAL_SHIELD_3 = armour(game.METAL_SHIELD_TYPE, IRONBULWARK, 0x10000 - 2588, 65000, plus=3)
WARRENS, WARRENS_SKELETON, SKELETON = 0x28, 85, 2266  # (the skeleton at 1913, 577; object 2266 is shared)
GUARDIAN, BALKAZARS = 216, 0x0D  # (the Guardian of Balkazar's fortress, with the Chatkcha +1)
NAMES[SEARING_BLADE_NAME] = b"Searing Blade"
# the girdles and the amulet (15 letters at most, as the game's own names; the Loader's
# screens give the whole: FULL_NAMES): the Girdle of Back Defense (no attack from behind or
# backstab against its wearer: DSCLOG's ITEM_REAR), the Golden Girdle of Urnst (3 better AC against
# swords), the Amulet of Magic Resistance (15%: AMULET_MR)
BACK_GIRDLE, URNST_GIRDLE, MR_AMULET = 0x169, 0x16A, 0x16B
NAMES.update({BACK_GIRDLE: b"Girdle/Back Def", URNST_GIRDLE: b"Girdle of Urnst",
              MR_AMULET: b"Amulet/MagicRes"})
FULL_NAMES = {BACK_GIRDLE: "Girdle of Back Defense", URNST_GIRDLE: "Golden Girdle of Urnst",
              MR_AMULET: "Amulet of Magic Resistance"}
URNST_AC, AMULET_PERCENT = 3, 15  # (DSCLOG's URNST_AC, AMULET_PERCENT)
SWORD_KINDS = (KIND("long sword"), KIND("short sword"))
# priced as the game's magic clothes and jewellery (the Serpent Boots 20,000, the Chameleon Gloves
# 30,000; its necklaces 50,000)
BACK_GIRDLE_ITEM = armour(game.BACK_GIRDLE_TYPE, BACK_GIRDLE, 0x10000 - 2606, 25000, plus=0)
URNST_GIRDLE_ITEM = armour(game.URNST_GIRDLE_TYPE, URNST_GIRDLE, 0x10000 - 2608, 20000, plus=0)
MR_AMULET_ITEM = armour(game.MR_AMULET_TYPE, MR_AMULET, 0x10000 - 2612, 35000, plus=0)
TROOP_LEADER, WYRMIAS = 18, 32


# The torch uses the game's Torch name. The lantern has a material-free girdle type.
LANTERN_NAME, LIGHT_COIN_NAME = 0x17D, 0x17E
NAMES.update({LANTERN_NAME: b"Hooded Lantern", LIGHT_COIN_NAME: b"Eternal Light Coin"})
# the lanterns of Continual Light and its reverse (Daaki's, 2026-12-22): the coin's reach, and the coin's price for
# the one; the dark's, a fighting tool, five times that
LIGHT_LANTERN_NAME, DARK_LANTERN_NAME = 0x17F, 0x180
NAMES.update({LIGHT_LANTERN_NAME: b"Lantern/Light", DARK_LANTERN_NAME: b"Lantern/Dark"})
FULL_NAMES.update({LIGHT_LANTERN_NAME: "Lantern of Continual Light", DARK_LANTERN_NAME: "Lantern of Continual Darkness"})
TORCH_ITEM = torchfuel.fresh(armour(game.TORCH_TYPE, 44, 0x10000 - lightart.TORCH, 1, plus=0))
LANTERN_ITEM = armour(game.LANTERN_TYPE, LANTERN_NAME, 0x10000 - lightart.LANTERN, 10, plus=0)
LIGHT_LANTERN_ITEM = armour(game.LANTERN_TYPE, LIGHT_LANTERN_NAME, 0x10000 - lightart.LIGHT_LANTERN, 500, plus=0)
DARK_LANTERN_ITEM = armour(game.LANTERN_TYPE, DARK_LANTERN_NAME, 0x10000 - lightart.DARK_LANTERN, 2500, plus=0)
LIGHT_COIN_ITEM = armour(36, LIGHT_COIN_NAME, 0x10000 - lightart.COIN, 500, plus=0)  # (sells: Daaki, 2026-12-06)


def magic_weapon(spec: Tuple[int, int, int, int], plus: int, spell: int) -> bytes:
    """A magic weapon that casts SPELL (the game's number) on what it hits (a helpful one: on its
    wielder while readied)."""
    rec = bytearray(weapon(spec, plus))
    struct.pack_into("<H", rec, ITEM_SPELL_SHOWN, spell + 1)
    rec[ITEM_SPELL] = spell + 1
    return bytes(rec)


# Wake of the Ravager's weapon kinds the game has none of (DSCLOG's types, game.RAVAGER_TYPES), each
# named for its kind (DSCLOG's names) and priced as the game prices its plain weapons of the
# material (obsidian and stone blades in the tens; the Dark Sun weapons guide's costs, the two-handed
# sword's 1,500 out of line, 250 now: itemprices.py): sold by the Weapon Merchant (the obsidian and stone ones), Jark (the
# gladiators' two) and the Bowyer (the thrown ones). Not the sequel's net (no damage, so no weapon spec: the user's call, 2026-11-23).
TWOHAND_SWORD_NAME, LOTULIS_NAME, DOUBLE_SPEAR_NAME, TRIKAL_NAME = 0x174, 0x175, 0x176, 0x177
JAVELIN_NAME, DARTS_NAME = 0x178, 0x179
RAVAGER_NAMES = {TWOHAND_SWORD_NAME: b"Great Sword", LOTULIS_NAME: b"Lotulis", DOUBLE_SPEAR_NAME: b"Double Spear",
                 TRIKAL_NAME: b"Trikal", JAVELIN_NAME: b"Javelin", DARTS_NAME: b"Darts"}
NAMES.update(RAVAGER_NAMES)
TWOHAND_SWORD = (game.TWOHAND_SWORD_TYPE, TWOHAND_SWORD_NAME, 0x10000 - 2680, 250)
LOTULIS = (game.LOTULIS_TYPE, LOTULIS_NAME, 0x10000 - 2682, 20)
DOUBLE_SPEAR = (game.DOUBLE_SPEAR_TYPE, DOUBLE_SPEAR_NAME, 0x10000 - 2684, 25)
TRIKAL = (game.TRIKAL_TYPE, TRIKAL_NAME, 0x10000 - 2686, 24)
JAVELIN = (game.JAVELIN_TYPE, JAVELIN_NAME, 0x10000 - 2688, 50)
DARTS = (game.DARTS_TYPE, DARTS_NAME, 0x10000 - 2690, 1)
# ... in metal (the user's, 2026-11-25): the two-handed sword and lotulis at Melkor's (GIFTS), the javelin on the slave pens' weapon rack (MAGIC, with the rack's own object)
METAL_TWOHAND_SWORD = (game.METAL_TWOHAND_SWORD_TYPE, TWOHAND_SWORD_NAME, 0x10000 - 2696, 1650)
METAL_LOTULIS = (game.METAL_LOTULIS_TYPE, LOTULIS_NAME, 0x10000 - 2698, 150)
METAL_JAVELIN = (game.METAL_JAVELIN_TYPE, JAVELIN_NAME, 0x10000 - 2700, 150)
# ... an obsidian lotulis for fire clerics and a bone great sword for water clerics (the user's,
# 2026-11-25), at Melkor's too
OBSIDIAN_LOTULIS = weaponchoice.OTHERS[KIND("lotulis")][0]
BONE_GREAT_SWORD = weaponchoice.OTHERS[KIND("two-handed sword")][0]
# ... and magic (the user's, 2026-11-25; RAVAGER_MAGIC places them): each its kind's plain name, the plus
# shown by the game, valued as the game's magic weapons (PLUS_VALUE a plus); the two-handed sword's
# and the lotulis' +2 and +3 of metal, the rest of their kind's own material
JAVELIN_1 = ((game.JAVELIN_TYPE, JAVELIN_NAME, 0x10000 - 2694, SLING_VALUE), 1)
DOUBLE_SPEAR_1 = ((game.DOUBLE_SPEAR_TYPE, DOUBLE_SPEAR_NAME, 0x10000 - 2702, PLUS_VALUE), 1)
DOUBLE_SPEAR_2 = ((game.DOUBLE_SPEAR_TYPE, DOUBLE_SPEAR_NAME, 0x10000 - 2704, 2 * PLUS_VALUE), 2)
TRIKAL_1 = ((game.TRIKAL_TYPE, TRIKAL_NAME, 0x10000 - 2706, PLUS_VALUE), 1)
TRIKAL_2 = ((game.TRIKAL_TYPE, TRIKAL_NAME, 0x10000 - 2708, 2 * PLUS_VALUE), 2)
LOTULIS_1 = ((game.LOTULIS_TYPE, LOTULIS_NAME, 0x10000 - 2710, PLUS_VALUE), 1)
LOTULIS_2 = ((game.METAL_LOTULIS_TYPE, LOTULIS_NAME, 0x10000 - 2712, 2 * PLUS_VALUE), 2)
TWOHAND_SWORD_2 = ((game.METAL_TWOHAND_SWORD_TYPE, TWOHAND_SWORD_NAME, 0x10000 - 2714, 2 * PLUS_VALUE), 2)
TWOHAND_SWORD_3 = ((game.METAL_TWOHAND_SWORD_TYPE, TWOHAND_SWORD_NAME, 0x10000 - 2716, 3 * PLUS_VALUE), 3)
OBSIDIAN_LOTULIS_1 = ((game.OBSIDIAN_LOTULIS_TYPE, LOTULIS_NAME, 0x10000 - 2722, PLUS_VALUE), 1)
BONE_GREAT_SWORD_1 = ((game.BONE_GREAT_SWORD_TYPE, TWOHAND_SWORD_NAME, 0x10000 - 2724, PLUS_VALUE), 1)
DARTS_1 = ((game.DARTS_TYPE, DARTS_NAME, 0x10000 - 2692, SLING_VALUE), 1)  # (the sequel's Darts +1: the defiler champion's; as Windlash)


# priced as Shadowseeker (a plus and a spell: 22,000), 20,800 a plus more
SEARING_BLADE_VALUE = 2 * PLUS_VALUE + 1200
SEARING_BLADE = magic_weapon((game.OBSIDIAN_SHORT_SWORD_TYPE, SEARING_BLADE_NAME, 0x10000 - 2550, SEARING_BLADE_VALUE),
                             2, FOCUS_HEAT)


def is_old_flame_blade(rec: bytes) -> bool:
    """The Flame Blade of a game begun with 2.18.0 or earlier: an obsidian long sword of the Searing Blade's name."""
    return len(rec) >= game.ITEM_SIZE and struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == OBSIDIAN_LONG_SWORD \
        and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == SEARING_BLADE_NAME


def is_old_chitinward(rec: bytes) -> bool:
    """Whether Shattered Lands' item record REC is a piece of the Chitinward with a plus (a saved game's, +1 up to
    2.21.7). By that game's own offsets: the party transfer asks with the sequel's layout attached too."""
    from . import greyscale
    return len(rec) >= greyscale.SL_ITEM_SIZE \
        and struct.unpack_from("<H", rec, greyscale.SL_ITEM_TYPE)[0] in game.KREEN_TYPES \
        and struct.unpack_from("b", rec, greyscale.SL_ITEM_PLUS)[0] > 0


def plain_chitinward(rec: bytes) -> bytes:
    """REC (a piece of the Chitinward) with no plus, at its price now."""
    from . import greyscale
    out = bytearray(rec)
    out[greyscale.SL_ITEM_PLUS] = 0
    kind, = struct.unpack_from("<H", rec, greyscale.SL_ITEM_TYPE)
    struct.pack_into("<H", out, weaponchoice.ITEM_VALUE, CHITINWARD_VALUES[game.KREEN_TYPES.index(kind)])
    return bytes(out)


# Shattered Lands' items that name no entry of the game's names, so their boxes had no title: {object: (item type, entry)}.
# The leather helm +1 in the chest below the well (object 1205), the heaps of coins ("Ceramic Piece") and the gem on the Sand Oasis' Announcer ("Gem").
NO_NAME = 9999
COINS_TYPE, COINS_NAME, HELM_NAME, GEM_NAME = 60, 137, 6, 193
NAMELESS = {2643: (109, HELM_NAME), 1505: (COINS_TYPE, GEM_NAME),
            **{obj: (COINS_TYPE, COINS_NAME) for obj in (1384, 1385, 1386, 1387, 1388, 1389, 1399)}}


def name_missing(rec: bytes) -> int:
    """The name entry item record REC should have where the game gave it none; 0 for every other item."""
    if len(rec) < game.ITEM_SIZE or struct.unpack_from("<H", rec, game.ITEM_NAME)[0] != NO_NAME:
        return 0
    kind, name = NAMELESS.get(-struct.unpack_from("<h", rec)[0], (None, 0))
    return name if struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == kind else 0


# Fruit and scrolls. A script that gives one from a person's pack takes how many off the number of the spell the box
# shows (DSUN.EXE 6B2FFh), as off a stack's count; what it does when eaten or read is its power's, untouched.
PACK_MAGIC = (60, 96, 99)


def wrong_icon(rec: bytes) -> bool:
    """Whether item record REC is one of PACK_MAGIC whose box shows another spell's icon than what it does (Pehtucl's guava)."""
    shown, = struct.unpack_from("<H", rec, ITEM_SPELL_SHOWN)
    return struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] in PACK_MAGIC and 0 < shown != rec[ITEM_SPELL] != 0


def mend_items(gd) -> int:
    """A saved game's items as they are now, wherever they are in the region (carried, in a container,
    on the ground: each pass, as kalzith.mend), in one walk of its lists: the Flame Blade (an obsidian
    long sword +1, up to 2.18.0) made the Searing Blade, its type the obsidian short sword, +2, at its
    price now (its name, picture and Focus Heat are already the Searing Blade's); a piece of
    Grey's Scale with no plus (before 3.0.0) made +2 (greyscale.py: its type is scale's AC 1 now);
    a piece of the Chitinward with one (+1 up to 2.21.7) made plain, at its price now; an item
    at a price set right since (itemprices.py) at it; one with no name given one (NAMELESS); and one whose box
    shows another spell than its own (wrong_icon) its own. How many were."""
    from . import greyscale, itemprices, ring
    it = ring.Items(gd)
    done = set()
    for thing in range(ring.THING_COUNT):
        for index, rec in it.chain(thing):
            if index in done:
                continue
            at = it.items + index * game.ITEM_SIZE
            if is_old_flame_blade(rec):
                gd.guest.write(at + game.ITEM_TYPE, struct.pack("<H", game.OBSIDIAN_SHORT_SWORD_TYPE))
                gd.guest.write(at + game.ITEM_PLUS, bytes([2]))
                gd.guest.write(at + weaponchoice.ITEM_VALUE, struct.pack("<H", SEARING_BLADE_VALUE))
            elif greyscale.is_plain(rec):
                gd.guest.write(at + game.ITEM_PLUS, bytes([greyscale.PLUS]))
            elif is_old_chitinward(rec):
                new = plain_chitinward(rec)
                gd.guest.write(at + weaponchoice.ITEM_VALUE, new[weaponchoice.ITEM_VALUE:weaponchoice.ITEM_VALUE + 2])
                gd.guest.write(at + game.ITEM_PLUS, new[game.ITEM_PLUS:game.ITEM_PLUS + 1])
            elif itemprices.sl_price(rec) is not None:
                gd.guest.write(at + weaponchoice.ITEM_VALUE, struct.pack("<H", itemprices.sl_price(rec)))
            elif name_missing(rec):
                gd.guest.write(at + game.ITEM_NAME, struct.pack("<H", name_missing(rec)))
            elif wrong_icon(rec):
                gd.guest.write(at + ITEM_SPELL_SHOWN, struct.pack("<H", rec[ITEM_SPELL]))
            else:
                continue
            done.add(index)
    return len(done)


class Gift(NamedTuple):
    """Items for the people or chests of OBJECTS (SEGOBJEX's), written into their data. CLONE: the
    objects' people share theirs with others of their kind (one object each kind), and the items
    are for one of them: the person of entity ENTITY of the region's table (ETAB), who gets an
    object of their own, NEW, a copy of their kind's. INSTEAD: (item type, plus) of an item of
    theirs the first item takes the place of, the first of the kind (the rest are added); None, all are added.
    DROP: the item types of theirs taken away (a shield, where the weapon given takes both hands)."""
    name: str
    items: Tuple[bytes, ...]
    objects: Tuple[int, ...]
    region: Optional[int] = None  # (where: the region's file, for a clone; None, RGNFF's people)
    clone: Optional[Tuple[int, int]] = None  # (entity, new object)
    instead: Optional[Tuple[int, int]] = None  # (item type, plus)
    drop: Tuple[int, ...] = ()


PLAIN = (BONE_SHORT_SWORD, OBSIDIAN_SHORT_SWORD, BONE_AXE, OBSIDIAN_AXE, OBSIDIAN_MACE)
PENS = 0x29  # (the slave pens' region, the arena's too)
PENS_CHEST = 1564  # (the slave pens' chest: bonescale.CHEST_OBJECT's)
HENCHMAN, HENCHMAN_SWORD = 229, 306  # (Scar's henchmen's object; the pens' entity of one of the three, once the sword's)
ARENA_GLADIATOR, ARENA_GLADIATOR_TRIKAL = 181, 175  # (the arena's gladiators; one of the three, its entity)
CLUB_TYPE, SLING_TYPE, OBSIDIAN_LONG_SWORD = 18, 64, 45  # (the game's wooden club, sling, obsidian long sword)
SHIELD_TYPE = 4  # (the game's shield, wooden or leather)
# (the objects: the people of each name in the region, as SEGOBJEX and the region's ETAB have them)
GIFTS: Tuple[Gift, ...] = (
    # (the great axes in every material, a warrior's starting one being bone, and bone breaks:
    # bone ones at both weapon sellers; the cahulaks of the Loader's materials, metal at the Weapon
    # Merchant's, obsidian at Jark's. The game's shop shows a seller's first 34 items: Kalzith,
    # given 42, showed 34 and none of the 8 oldest; these sellers have 30, 32 and 20)
    Gift("Weapon Merchant", tuple(weapon(w) for w in PLAIN + (METAL_SHORT_SWORD, BONE_GREAT_AXE, OBSIDIAN_GREAT_AXE,
                                                              METAL_GREAT_AXE, METAL_PICK, BONE_DAGGER,
                                                              METAL_CAHULAKS, TWOHAND_SWORD, LOTULIS, JAVELIN)),
         (285,), 0x0B),
    Gift("Jark", tuple(weapon(w) for w in (BONE_SHORT_SWORD, OBSIDIAN_SHORT_SWORD, BONE_AXE, OBSIDIAN_MACE,
                                           BONE_GREAT_AXE, OBSIDIAN_GREAT_AXE, BONE_DAGGER, OBSIDIAN_CAHULAKS,
                                           DOUBLE_SPEAR, TRIKAL)),
         (106,), 0x1A),
    # (a torch and a hooded lantern at the Bowyer's and the Armor Merchant's too, beside Melkor's: Combat and
    # Tactics' moonlight and starlight make a light matter at night; Daaki's 2026-12-09. Their lists 16 and 19)
    Gift("Bowyer", (weapon(JAVELIN), weapon(DARTS), TORCH_ITEM, LANTERN_ITEM), (283,), 0x0B),
    Gift("Armor Merchant", (TORCH_ITEM, LANTERN_ITEM), (284,), 0x0B),
    # the metal two-handed sword and lotulis at Melkor's, Gedron's merchant (who sold nothing of use):
    # the Weapon Merchant's and Jark's lists are full (DataTests: the shop's 34, the object's records)
    Gift("Melkor", tuple(weapon(w) for w in (METAL_TWOHAND_SWORD, METAL_LOTULIS, OBSIDIAN_LOTULIS, BONE_GREAT_SWORD))
         + (TORCH_ITEM, LANTERN_ITEM),
         (233,), 0x03),
    Gift("Merzol", (weapon(OBSIDIAN_AXE),), (180,), 0x29),  # the slave pens' gladiator
    Gift("Chaero", (weapon(OBSIDIAN_SHORT_SWORD),), (41,), 0x1D),
    Gift("Tari", (weapon(OBSIDIAN_MACE),), (60, 243), 0x28),  # the warrens' Tari, every one
    # ... and the high warren's three gate guards, who carried nothing (Daaki's pick, 2026-12-22): a bone axe, till
    # then the Wild Muls' (who fought with their own two clubs, and never used it), the club every Tari's figure has, and the
    # other Tari's leather chest
    Gift("Tari", (weapon(BONE_AXE), weapon(weaponchoice.PLAIN[KIND("club")]), LEATHER_CHEST_ITEM), (65,), 0x28),
    Gift("Renegade", (weapon(BONE_SHORT_SWORD),), (289,)),  # (every one)
    # the wild muls, gladiators by the look of them: the game's bone cahulaks in place of their two wooden clubs (Daaki's
    # ask, 2026-12-22), still two swings a round, and held as the champions' mul holds his
    Gift("Wild Mul", (weapon(weaponchoice.PLAIN[KIND("cahulaks")]),), (290,), instead=(CLUB_TYPE, 0), drop=(CLUB_TYPE,)),
    # (every one; they carried nothing: a bone great axe (the user's choice, 2026-11-10; a bone axe
    # before), and leather chest and arm armour, as Merzol wears)
    Gift("Scar's henchman", (weapon(BONE_GREAT_AXE), LEATHER_CHEST_ITEM, LEATHER_ARM_ITEM), (HENCHMAN,)),
    # Scar (object 87, the arena's and the break-out's): a pair of plain obsidian cahulaks in place of
    # his obsidian long sword (the user's choice)
    Gift("Scar", (weapon(OBSIDIAN_CAHULAKS),), (SCAR,), instead=(45, 0)),
    # ... and his leather chest and arm armour made a full leather suit with a helm: a step above
    # Merzol (chest and arm), below the champions after him (scale, or leather with a shield)
    Gift("Scar", (LEATHER_LEGS_ITEM, LEATHER_HELM_ITEM), (SCAR,)),
    # the defilers (both kinds, made by scripts) carried nothing, so left no body: a dagger each,
    # one kind obsidian (the game's plain one), the other bone
    Gift("Defiler", (weapon(weaponchoice.PLAIN[KIND("dagger")]),), (258,)),
    Gift("Defiler", (weapon(BONE_DAGGER),), (296,)),
    # the metal ones, on people who fight with the like
    Gift("Tobrian", (weapon(METAL_DAGGER),), (104,), 0x1A),  # (a stone dagger)
    Gift("Templar", (weapon(METAL_MACE),), (131,), 0x14),  # the slavers' camp's (a bone mace)
    # Zeefram, the Subterranean Temple's gate guard, who carried nothing (Daaki's pick, 2026-12-22): the metal polearm
    # one Castle Guard had and never used (he fights with his long sword). The guard's own object is kept, with no
    # gift, so that a save whose Upper Castle names it still finds it
    Gift("Zeefram", (weapon(METAL_POLEARM),), (223,), 0x2D),
    # ... and more who had no weapon or no armour (Daaki's picks, 2026-12-22): in the slave pens Mirlon, Dinos (the cook:
    # a kitchen knife) and the old Trustee, who fight if attacked; Demothi, whose figure holds a blade; Seref, on the
    # road with his Drajian Guards (his Polearm +1: MAGIC); the Rogue Shaman (his Galefang: MAGIC)
    Gift("Mirlon", (weapon(BONE_SHORT_SWORD), LEATHER_CHEST_ITEM), (88,), PENS),
    Gift("Trustee", (weapon(weaponchoice.PLAIN[KIND("club")]),), (89,), PENS),
    Gift("Dinos", (weapon(BONE_DAGGER),), (183,), PENS),
    Gift("Demothi", (weapon(BONE_SHORT_SWORD), LEATHER_CHEST_ITEM), (191,), 0x07),
    Gift("Seref", (LEATHER_CHEST_ITEM, LEATHER_ARM_ITEM), (SEREF,), 0x1A),
    Gift("Rogue Shaman", (LEATHER_CHEST_ITEM,), (77,), 0x0F),
    # ... and those whose figures hold a weapon, but who carried none (Daaki's pick, 2026-12-22): Karas and the nine
    # gladiators Arant holds, the warren chief's daughter, Mow, the Druid of the Steaming Waters, Balkazar's image; the
    # preservers, Jasmine and the Sage, a dagger, all their class may use (Jasmine's figure held a sword: npcloadouts.py)
    Gift("Karas", (weapon(BONE_AXE),), (23,), 0x04),
    Gift("Gladiator", (weapon(BONE_AXE),), (83,), 0x04),
    Gift("Chief Daughter", (weapon(weaponchoice.PLAIN[KIND("club")]),), (8,)),
    Gift("Mow", (weapon(weaponchoice.PLAIN[KIND("club")]),), (25,), 0x27),
    Gift("Druid of Waters", (weapon(weaponchoice.PLAIN[KIND("quarterstaff")]),), (17,), 0x21),
    Gift("Balkazar's Image", (weapon(weaponchoice.PLAIN[KIND("quarterstaff")]),), (72,), 0x0D),
    Gift("Jasmine", (weapon(BONE_DAGGER),), (19,)),
    Gift("Sage", (weapon(BONE_DAGGER),), (78,), 0x07),
    Gift("Castle Guard", (), (55,), 0x1C, clone=(121, 2560)),  # (one of six)
    # Wake of the Ravager's weapons on people of the like (the backport's report, its section 3):
    # the arena's gladiators (181, three in the pens' region) a double spear in place of the club,
    # one of them (its own object) a trikal; Scar's three henchmen in the champions' bout the bone
    # great axe the user chose (2026-11-10; one of them, its own object, had a two-handed sword until
    # the user chose the axe for all three, 2026-12-05: the object is kept, so that a save whose pens
    # name it still finds it); the Village Heroes and Elite Guards of Teaquetzl a javelin in place of the bow
    # (their arrows left in the pack); the Silt Runners darts in place of the sling, and the White
    # Sand Outlaws (the Slave Hunters, KITS: they had nothing) darts beside their swords; the armed
    # Drajian Guard (214, and those armed like him: ARMED_LIKE) and the pens' Templar with an
    # obsidian long sword (321) a lotulis in place of it. Each of those weapons takes both hands, so
    # the gladiators and the Templar lose the shield they carried with the one-handed one (Daaki's
    # report, 2026-12-05: Merzol's gladiators held a double spear and a shield)
    # (... and Merzol's leather chest, beside their bone arm armour: 2026-12-22)
    Gift("Gladiator", (weapon(DOUBLE_SPEAR), LEATHER_CHEST_ITEM), (ARENA_GLADIATOR,), instead=(CLUB_TYPE, 0), drop=(SHIELD_TYPE,)),
    Gift("Gladiator", (weapon(TRIKAL), LEATHER_CHEST_ITEM), (ARENA_GLADIATOR,), PENS, clone=(ARENA_GLADIATOR_TRIKAL, 2610),
         instead=(CLUB_TYPE, 0), drop=(SHIELD_TYPE,)),
    # (the object only: no region, so the pens' entity stays the henchmen's own object. As a clone it
    # was left behind by the game's scripts, which move, turn and count "object 229": Scar's bout had
    # two henchmen, Daaki's report of 2026-12-07; a saved game's is made one of them again, mend_kin)
    Gift("Scar's henchman", (weapon(BONE_GREAT_AXE), LEATHER_CHEST_ITEM, LEATHER_ARM_ITEM), (HENCHMAN,),
         clone=(HENCHMAN_SWORD, 2611)),
    Gift("Village Hero", (weapon(JAVELIN),), (294,), instead=(BOW, 0)),
    Gift("Elite Guard", (weapon(JAVELIN),), (272,), instead=(BOW, 0)),
    Gift("Silt Runner", (weapon(DARTS),), (291,), instead=(SLING_TYPE, 0)),
    Gift("Slave Hunter", (weapon(DARTS),), (199, 201)),
    Gift("Drajian Guard", (weapon(LOTULIS),), (214,), instead=(OBSIDIAN_LONG_SWORD, 0)),
    Gift("Templar", (weapon(LOTULIS),), (321,), instead=(OBSIDIAN_LONG_SWORD, 0), drop=(SHIELD_TYPE,)),
)
CHAYAS_CHEST = 2249  # (her script's)
WEAPON_RACK, PENS_RACK = 1647, 131  # (the slave pens' rack, its entity in PENS)
# Object 2563 is never one of ours: with an object of that number in SEGOBJEX, the game won't let
# an item be put down on another in a character's pack (the swap is refused, whatever the items
# and whoever's pack; 2400 and 2599 tested as fine). The pens' rack was 2563 from 1.2.0 to 2.5.0;
# in a save from then that has been to the pens the game, finding no object 2563, leaves it off
# the map (renumbering it in the save doesn't bring it back: something else there keeps 2563).
NOT_AN_OBJECT = 2563
PENS_RACK_OBJECT = 2599
ARANT = 22  # (the gladiators' captor)
ARANT_SPEARMAN = 2628  # (Arant's guard with the Double Spear +2)
RACK_TYPE = 0x6C  # (the weapon racks' item type)
DAGOLAR, BALKAZAR = 26, 14  # (Dagolar: the one with Dag's Dagger, object 26; his double is 27)
# Wake of the Ravager's magic weapons (the user's, 2026-11-25), placed by the walkthrough's way through the
# game, the weaker early: each on one of a group (an object of its own, CLONE: its region's entity
# pointed at it), but the body in the Upper Castle (object 2265, by the earth elemental, with the Bow
# +2), its own. The Double Spear +1 on a guard at the Fields' gate (one of six); the Trikal +1 on one of
# the Elven Slavers' Templar's guards; the Lotulis +1 on one of the Hot Springs' Templar's eight; the
# Javelin +1 on one of the Silt Sea Ssurans with the statue piece (theirs only if they are killed); the
# Lotulis +2 on one of the Lower Castle's guards (a +2 weapon before the vrocks that need one); the
# Great Sword +2 on the Upper Castle's body; the Trikal +2 on one of the Ssuran Ruins' four Magera
# at the way into Wyrm Belly; the Double Spear +2 on one of Arant's guards at the gladiators' camp; the
# Great Sword +3 in the chest of Balkazar's treasure room (by the Belt of Might; the chest's object
# shared with the Silt Sea's chests)
FIELDS, SLAVERS, HOT_SPRINGS, SSURANS, LOWER_CASTLE = 0x26, 0x14, 0x23, 0x05, 0x1D
UPPER_CASTLE, SSURAN_RUINS, GLADIATORS, WYRM_SCHOOL = 0x1C, 0x0F, 0x04, 0x0D
UPPER_CASTLE_BODY, TREASURE_CHEST = 2265, 1063
RAVAGER_MAGIC: Tuple[Gift, ...] = (
    Gift("Guard", (weapon(*DOUBLE_SPEAR_1),), (59,), FIELDS, clone=(84, 2622)),
    Gift("Slaver Guard", (weapon(*TRIKAL_1),), (123,), SLAVERS, clone=(283, 2623)),
    Gift("Guard", (weapon(*LOTULIS_1),), (98,), HOT_SPRINGS, clone=(168, 2624)),
    Gift("Ssurran", (weapon(*JAVELIN_1),), (84,), SSURANS, clone=(431, 2625)),
    Gift("Guard", (weapon(*LOTULIS_2),), (108,), LOWER_CASTLE, clone=(17, 2626)),
    Gift("Body", (weapon(*TWOHAND_SWORD_2),), (UPPER_CASTLE_BODY,), UPPER_CASTLE),
    Gift("Magera", (weapon(*TRIKAL_2),), (71,), SSURAN_RUINS, clone=(49, 2627)),
    Gift("Arant's Guard", (weapon(*DOUBLE_SPEAR_2),), (82,), GLADIATORS, clone=(349, ARANT_SPEARMAN)),
    Gift("Treasure chest", (weapon(*TWOHAND_SWORD_3),), (TREASURE_CHEST,), WYRM_SCHOOL, clone=(337, 2629)),
    # the obsidian lotulis +1 and the bone great sword +1 (the user's, 2026-11-25): each on a foe
    # of his own object (RGNFF's people, no clone): Dakaren, Jasmine's captor at the Silt Sea (with
    # his Shimmer Armor), and Dagger, the White Sand Outlaws' chief (with the Boots of Speed, MAGIC)
    Gift("Dakaren", (weapon(*BONE_GREAT_SWORD_1),), (DAKAREN,)),
    Gift("Dagger", (weapon(*OBSIDIAN_LOTULIS_1),), (DAGGER,)),
)
MAGIC: Tuple[Gift, ...] = (
    Gift("Bowyer", (weapon(*STAFF_SLING_1), weapon(*BOW_1)), (283,), 0x0B),
    Gift("Undermt Folk", (weapon(*PICK_1),), (51,), 0x1E, clone=(169, 2561)),  # (one of the four miners)
    Gift("Churrr", (weapon(*CLUB_1),), (9,), 0x28),  # (the warrens' fighter, with his club)
    Gift("Arant", (weapon(*SHORT_SWORD_2),), (22,), 0x04),  # (the gladiators' captor; the Isles move it: areastory.GIFTS)
    # bracers of defense on the wizards (AC 6, Mikquetzl's till 2026-11-18, the champions' defiler's:
    # champions.py)
    Gift("Wyrmias", (bracers(4), URNST_GIRDLE_ITEM), (WYRMIAS,), 0x03),
    Gift("Balkazar", (bracers(4),), (BALKAZAR,), 0x0D),
    Gift("Dagolar", (bracers(5),), (DAGOLAR,)),
    # the circlet sold by Kel (the game's magic items' merchant), the crown worn by Keldar
    # (with the Veiled Robe, robes.py: the Ashen Robe is Kalzith's, kalzith.py)
    Gift("Kel", (ARROWBANE_ITEM, VEILED_ROBE, MR_AMULET_ITEM), (107,), 0x1A),
    Gift("Seref", (weapon(*GAME_POLEARM_1),), (SEREF,), 0x1A),
    Gift("Dagger", (SPEED_BOOTS,), (DAGGER,)),  # (the Isles move them: areastory.GIFTS)
    Gift("Keldar", (CROWN_ITEM,), (28,), 0x27),
    # the Boots of Elvenkind in the caravan's buried chest (made by the dig's script); the cloak
    # is the Elven Leader's gift (his script: elvenleader.py)
    Gift("Buried chest", (ELVEN_BOOTS,), (CARAVAN_CHEST,), 0x1A),
    # the Searing Blade on the Hot Springs' Templar
    Gift("Templar", (SEARING_BLADE,), (34,), 0x23),
    # the axes: Drakejaw on one of the Magera guarding the wagon's prisoners (five of them there, with
    # four more elsewhere, share an object), Glasshewer on the elven slavers' Templar (with his Chain
    # Arm Armor), Headsman in the arena Announcer's stash
    Gift("Magera", (weapon(*BONE_AXE_1),), (71,), 0x08, clone=(122, 2562)),
    Gift("Templar", (weapon(*OBSIDIAN_AXE_2),), (131,), 0x14),
    Gift("Announcer", (weapon(*GREAT_AXE_2),), (91,)),
    # Galefang on the Rogue Shaman (with his Shaman Followers), Mindshard on Maris (carrying psionic
    # scrolls), Stillwater in the chest Chaya gives as her apology (its object made by her script,
    # with the Sling +2, the Grapes of Bless and the obelisk's gem), Linebreaker on the Troop
    # Leader; the slave pens' weapon rack an object of its own (the Lower Castle's rack is the same
    # object), with its two bone polearms and a metal javelin (the user's, 2026-11-25): Spellthorn comes
    # onto it only once Semyon has told of the shipment (semyon.ship), so the data gives it nothing of
    # that (a save from 2.13.4 or earlier has it there)
    Gift("Rogue Shaman", (weapon(*AIR_DAGGER_2),), (77,), 0x0F),
    Gift("Maris", (weapon(*OBSIDIAN_SHORT_SWORD_1),), (228,), 0x22),
    Gift("Chaya's chest", (weapon(*BONE_SHORT_SWORD_1),), (CHAYAS_CHEST,)),
    Gift("Troop Leader", (weapon(*POLEARM_2), BACK_GIRDLE_ITEM), (TROOP_LEADER,), 0x21),
    Gift("Weapon Rack", (weapon(METAL_JAVELIN),), (WEAPON_RACK,), PENS, clone=(PENS_RACK, PENS_RACK_OBJECT)),
    # the magic shields: Gutterward on a skeleton in the warrens (its own object), Ironbulwark on
    # the Guardian of Balkazar's fortress
    Gift("Skeleton", (WOODEN_SHIELD_1,), (SKELETON,), WARRENS, clone=(WARRENS_SKELETON, 2585)),
    Gift("Guardian", (METAL_SHIELD_3, CHITINWARD[1]), (GUARDIAN,), BALKAZARS),
    # Nightsliver on the Lava Rift's Hermit, in place of his stone dagger; Skycutter on a thri-kreen
    # hunting the Gemfields (its own object); Dunesong with Windlash at the Bowyer's (above)
    Gift("Hermit", (weapon(*OBSIDIAN_DAGGER_2),), (HERMIT,), LAVA_RIFT, instead=(STONE_DAGGER, 0)),
    Gift("Thrikreen", (weapon(*CHATKCHA_2), CHITINWARD[2]), (THRIKREEN,), GEMFIELDS, clone=(GEMFIELDS_KREEN, 2598)),
    # (the Chitinward spread over Shattered Lands' thri-kreen, the user's, 2026-12-08: the chest the
    # champions' Tohr-kreen's, champions.py; the arms with Ironbulwark on the Guardian, the Wyrm School's
    # sentry with the Chatkcha +1; the legs with Skycutter on its Gemfields hunter)
    # the magic cahulaks: Emberlash on Uzoma (the Hot Springs' Drajian patrol; his metal axe kept, the
    # cahulaks in his hands: people.py readies the best melee weapon), Ironwhirl on the Subterranean
    # Temple's weapon rack (with the game's Mace +2 and metal axe)
    Gift("Uzoma", (weapon(*OBSIDIAN_CAHULAKS_1),), (UZOMA,)),
    Gift("Weapon rack", (weapon(*METAL_CAHULAKS_2),), (TEMPLE_RACK,), TEMPLE),
) + RAVAGER_MAGIC
HAYNEEDLE_ITEM = weapon(*BONE_DAGGER_1)  # (Merzol's hay stash's: haystash.py)


def gythka_2(rec: bytes) -> bytes:
    out = bytearray(rec)
    out[game.ITEM_PLUS] = 2
    struct.pack_into("<H", out, weaponchoice.ITEM_VALUE, 2 * PLUS_VALUE)
    return bytes(out)


def is_gythka_1(rec: bytes) -> bool:
    return len(rec) >= game.ITEM_SIZE and struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == game.GYTHKA_TYPE \
        and rec[game.ITEM_PLUS] == 1


def gythka_chunks(chunks, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The Elven Leader's Gythka +1 made +2: the one he carries, and his script's (object
    ELVEN_GYTHKA's own record, an item)."""
    changed: Dict[Tuple[str, int], bytes] = {}
    key = ("RDFF", ELVEN_LEADER)
    if key in chunks:
        changed[key] = dataitems.with_item_changed(out.get(key, chunks[key]), is_gythka_1, gythka_2)
    key = ("RDFF", ELVEN_GYTHKA)
    if key in chunks:
        recs, end = dataitems.records(out.get(key, chunks[key]))
        if recs and recs[0].kind == dataitems.ITEM and is_gythka_1(recs[0].data):
            recs[0] = recs[0]._replace(data=gythka_2(recs[0].data))
            changed[key] = dataitems.chunk(recs, end)
    return {k: v for k, v in changed.items() if v != chunks[k]}
ELVEN_CLOAK_OBJECT = 2546  # (its picture's object: the item the Elven Leader's script makes)
# the header numbers of the Loader's own item types: the game's item type each is made from (npcitems.TYPES),
# whose items' header number (dataitems.numbers: the first seen) a new item of the type takes
BASE_TYPES = {game.MOONLIGHT_TYPE: 45, game.TORCH_TYPE: 42, game.LANTERN_TYPE: 42, game.SHORT_SWORD_TYPE: 63, game.CLOAK_TYPE: 65, game.BONE_HELM_TYPE: 5, game.BONE_SHORT_SWORD_TYPE: 81,
              game.BONE_AXE_TYPE: 22, game.OBSIDIAN_SHORT_SWORD_TYPE: 45, game.OBSIDIAN_AXE_TYPE: 22,
              game.METAL_SHORT_SWORD_TYPE: 63, game.BRACERS_TYPE: 7, game.METAL_DAGGER_TYPE: 33,
              game.METAL_MACE_TYPE: 20, game.METAL_GREAT_AXE_TYPE: 2, game.METAL_PICK_TYPE: 112,
              game.METAL_POLEARM_TYPE: 19, game.CIRCLET_TYPE: 36, game.CROWN_TYPE: 36, game.PLATE_CHEST_TYPE: 57,
              game.PLATE_ARMS_TYPE: 58, game.PLATE_LEGS_TYPE: 59, game.ELVEN_CLOAK_TYPE: 65, game.ELVEN_BOOTS_TYPE: 68,
              game.AIR_DAGGER_TYPE: 33, game.BONE_GREAT_AXE_TYPE: 2, game.OBSIDIAN_GREAT_AXE_TYPE: 2,
              game.BONE_DAGGER_TYPE: 17, game.ROBE_TYPE: 65, game.METAL_SHIELD_TYPE: 4,
              game.METAL_CAHULAKS_TYPE: 21, game.OBSIDIAN_CAHULAKS_TYPE: 21,
              # Wake of the Ravager's: the obsidian Long Sword (45), the Gythka (44), the Quarterstaff
              # (3), the Polearm (19) and the Chatkcha (48)
              game.TWOHAND_SWORD_TYPE: 45, game.LOTULIS_TYPE: 44, game.DOUBLE_SPEAR_TYPE: 3,
              game.TRIKAL_TYPE: 19, game.JAVELIN_TYPE: 48, game.DARTS_TYPE: 48,
              game.METAL_TWOHAND_SWORD_TYPE: 45, game.METAL_LOTULIS_TYPE: 44, game.METAL_JAVELIN_TYPE: 48,
              game.OBSIDIAN_LOTULIS_TYPE: 44, game.BONE_GREAT_SWORD_TYPE: 45,
              # the girdles: the Belt (42); the Amulet of Magic Resistance: the Necklace (36); the Boots of
              # Speed: the Boots (68), as npcitems.TYPES makes their types
              game.BACK_GIRDLE_TYPE: 42, game.URNST_GIRDLE_TYPE: 42, game.MR_AMULET_TYPE: 36,
              game.SPEED_BOOTS_TYPE: 68,
              # the Chitinward: the leather chest, arm and leg armour (6, 7, 8)
              game.KREEN_CHEST_TYPE: 6, game.KREEN_ARMS_TYPE: 7, game.KREEN_LEGS_TYPE: 8}


# The cahulaks (with the new magic weapons): a Cahulaks +1 on Arant, who holds the captured gladiators (Daaki's pick, 2026-12-22: a copy of
# the game's, its shining icon with it, without its Cause Light Wounds: a plain +1). Legcrusher had it until then; his two clubs are a plain bone polearm, to keep the beasts he trains at a distance; the elven caravan's buried Cahulaks
# +1 made +2, with an object and a glow of its own (icons.ICONS' "Cahulaks +2"); the arena's dead body, which kept a plain bone gythka once Kreenfang went to the
# champions, plain bone cahulaks.
CAHULAKS_PLUS_OBJECT = 30003  # (the game's Cahulaks +1: its object, its icon's)
LEGCRUSHER_CLUB = 18
CAHULAKS_PLUS2_VALUE = 11600 + PLUS_VALUE


def _is_object(obj: int):
    return lambda rec: -struct.unpack_from("<h", rec, 0)[0] == obj


def _is_type(kind: int):
    return lambda rec: struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == kind


def cahulaks_chunks(chunks, out: Dict[Tuple[str, int], bytes], champions_on: bool) -> Dict[Tuple[str, int], bytes]:
    from . import arms, champions, dataitems, icons, npcitems
    new: Dict[Tuple[str, int], bytes] = {}
    chest = ("RDFF", CARAVAN_CHEST)
    plus1 = next((r for r in dataitems.items_of(out.get(chest, chunks.get(chest, b"")))
                  if _is_object(CAHULAKS_PLUS_OBJECT)(r)), None) if chest in chunks else None
    if plus1 is None:
        return new
    numbers = header_numbers(chunks)

    def plus2(rec: bytes) -> bytes:
        rec = bytearray(rec)
        struct.pack_into("<H", rec, 0, icons.PICTURES["Cahulaks +2"])  # (its own object: its own glow)
        rec[game.ITEM_PLUS] = 2
        struct.pack_into("<H", rec, arms.ITEM_VALUE, CAHULAKS_PLUS2_VALUE)
        return bytes(rec)
    new[chest] = dataitems.with_item_changed(out.get(chest, chunks[chest]), _is_object(CAHULAKS_PLUS_OBJECT), plus2)
    key = ("RDFF", npcitems.LEGCRUSHER)
    if key in chunks:
        rdff = out.get(key, chunks[key])
        rdff = dataitems.with_items_removed(rdff, _is_type(LEGCRUSHER_CLUB))
        new[key] = dataitems.with_items(rdff, [weapon(weaponchoice.PLAIN[KIND("polearm")])], numbers)
    key = ("RDFF", ARANT)
    if key in chunks:
        plain1 = bytearray(plus1)
        plain1[ITEM_SPELL] = 0  # (no Cause Light Wounds: a plain +1)
        struct.pack_into("<H", plain1, ITEM_SPELL_SHOWN, 0)
        new[key] = dataitems.with_items(out.get(key, chunks[key]), [bytes(plain1)], numbers)
    body = ("RDFF", arms.BODY)
    plain = champions.game_item(chunks, game.CAHULAKS_TYPE)
    if champions_on and body in chunks and plain is not None:
        gythka = lambda rec: struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == game.GYTHKA_TYPE \
            and rec[game.ITEM_PLUS] == 0
        new[body] = dataitems.with_item_replaced(out.get(body, chunks[body]), gythka, plain, numbers)
    return new


def header_numbers(chunks) -> Dict[int, int]:
    out = dataitems.numbers(chunks)
    for kind, base in BASE_TYPES.items():
        if base in out:
            out.setdefault(kind, out[base])
    return out


def object_chunks(chunks, gifts: Sequence[Gift], extra: Sequence[Tuple[int, Sequence[bytes]]] = ()) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of SEGOBJEX: the objects of GIFTS (and EXTRA: (object, items)) with
    their items, each clone a new object (its OJFF and its RDFF, renumbered), with them."""
    numbers = header_numbers(chunks)
    wanted: Dict[int, List[bytes]] = {}
    out: Dict[Tuple[str, int], bytes] = {}

    def given(base: bytes, gift: Gift) -> bytes:
        if not gift.instead:
            return dataitems.with_items(base, gift.items, numbers)
        kind, plus = gift.instead
        swapped = dataitems.with_item_replaced(base, lambda r: struct.unpack_from("<H", r, game.ITEM_TYPE)[0] == kind
                                               and r[game.ITEM_PLUS] == plus, gift.items[0], numbers)
        if gift.drop:
            swapped = dataitems.with_items_removed(swapped, lambda r: struct.unpack_from("<H", r, game.ITEM_TYPE)[0] in gift.drop)
        return dataitems.with_items(swapped, gift.items[1:], numbers) if gift.items[1:] else swapped
    for gift in gifts:
        for obj in gift.objects:
            if gift.clone:
                new = gift.clone[1]
                if ("OJFF", obj) not in chunks or ("RDFF", obj) not in chunks:
                    continue
                if ("OJFF", new) in chunks or ("RDFF", new) in chunks:
                    # (the number taken already, in a changed SEGOBJEX: that object kept, no clone, #859)
                    _log.warning("world gear: object %d is in the game's file already; no clone of %d made there",
                                 new, obj)
                    continue
                out[("OJFF", new)] = chunks[("OJFF", obj)]
                base = out.get(("RDFF", new), dataitems.renumbered(chunks[("RDFF", obj)], new))
                out[("RDFF", new)] = given(base, gift)
            elif gift.instead:
                if ("RDFF", obj) in chunks:
                    out[("RDFF", obj)] = given(out.get(("RDFF", obj), chunks[("RDFF", obj)]), gift)
            else:
                wanted.setdefault(obj, []).extend(gift.items)
    for obj, items in extra:
        wanted.setdefault(obj, []).extend(items)
    for obj, items in wanted.items():  # (after any swap of the same object's: INSTEAD's)
        if ("RDFF", obj) in chunks:
            out[("RDFF", obj)] = dataitems.with_items(out.get(("RDFF", obj), chunks[("RDFF", obj)]), items, numbers)
    return out


# People the party fights whom the game gave nothing to fight with (they struck with their fists),
# 2026-11-09: each given what the armed of their kind carry (a copy of that object's own items) or,
# with none of their kind armed, the game's plain items of the types named (the first of each type
# in its data, as champions.game_item). Their scripts make them from these objects (a create copies
# the object, items and all).
#  - the Drajian Guards escorting Seref on the road (213; script 171) and the slave village's
#    soldiers (195; script 152, "Slay them before..."): the armed Drajian Guard's (214);
#  - the Lower Castle's unarmed Guard (281; "Guards! Guards! I caught them!"): the other Guards' (108);
#  - Arant's Lazy guard (267), among his armed guards at the camp: theirs (82);
#  - the White Sand Outlaws who burst from the sand (Slave Hunters 199, 201; script 133, "swords
#    readied"), and their chiefs Hototo (200) and Dagger (202): a bone long sword and leather chest
#    armour, the chiefs leather arm armour too;
#  - the Psionicist of the final battle (257; script 62): a stone dagger;
#  - the Tohr-kreen of the arena's waves (292), whose picture holds a gythka in every frame: one.
# (Jake and Mow are Dagolar's guises: script 48 puts Dagolar, armed, in their place; Egrus is dead.)
ARMED_LIKE = ((213, 214), (195, 214), (281, 108), (267, 82))
LONG_SWORD_BONE, LEATHER_CHEST, LEATHER_ARMS, STONE_DAGGER_TYPE, GYTHKA_BONE = 0x51, 6, 7, 0x21, 0x2C
KITS = {199: (LONG_SWORD_BONE, LEATHER_CHEST), 201: (LONG_SWORD_BONE, LEATHER_CHEST),
        200: (LONG_SWORD_BONE, LEATHER_CHEST, LEATHER_ARMS), 202: (LONG_SWORD_BONE, LEATHER_CHEST, LEATHER_ARMS),
        257: (STONE_DAGGER_TYPE,), 292: (GYTHKA_BONE,)}


# The game's Gythka +3 (its object 2271) is given only as King Tectuktitlay's gift on the arena's
# 1000th trip: Hototo, chief of the White Sand Outlaws (200; script 133's ambush), carries one too
# (the user's decision, 2026-11-09), the gift kept. With the magic items.
HOTOTO, GYTHKA_3_OBJECT = 200, 2271


def game_object_item(chunks, obj: int) -> Optional[bytes]:
    """The item record of the game's stand-alone item object OBJ (its first record), or None."""
    if ("RDFF", obj) not in chunks:
        return None
    recs, _ = dataitems.records(chunks[("RDFF", obj)])
    return recs[0].data if recs and len(recs[0].data) == game.ITEM_SIZE else None


def fighters(chunks, gifts: Sequence[Gift] = ()) -> List[Tuple[int, Sequence[bytes]]]:
    """(object, items) for ARMED_LIKE and KITS, each only if it has no items of its own yet; an
    ARMED_LIKE's items as its like's are after GIFTS' swaps (INSTEAD) of them."""
    from .champions import game_item
    out: List[Tuple[int, Sequence[bytes]]] = []
    for obj, like in ARMED_LIKE:
        if ("RDFF", obj) in chunks and ("RDFF", like) in chunks and not dataitems.items_of(chunks[("RDFF", obj)]):
            items = dataitems.items_of(chunks[("RDFF", like)])
            for gift in gifts:
                if gift.instead and not gift.clone and like in gift.objects:
                    kind, plus = gift.instead
                    at = next((n for n, r in enumerate(items) if struct.unpack_from("<H", r, game.ITEM_TYPE)[0] == kind
                               and r[game.ITEM_PLUS] == plus), None)
                    if at is not None:
                        items = items[:at] + [gift.items[0]] + items[at + 1:]
            out.append((obj, items))
    for obj, kinds in KITS.items():
        if ("RDFF", obj) in chunks and not dataitems.items_of(chunks[("RDFF", obj)]):
            items = [game_item(chunks, kind) for kind in kinds]
            if all(items):
                out.append((obj, items))
    return out


def data_chunks(chunks, on: Dict[str, bool]) -> Dict[Tuple[str, int], bytes]:
    """The objects with the new items of the content switched ON (on unless False): the plain
    weapons (world_gear), the magic ones and the rest (world_magic: with the cloak's own object,
    for the Elven Leader's script), the slave pens' people's and the bone scale set (pens_gear:
    the set with the chest piece in the pens' chest), Kreenfang and Shadowseeker (magic_arms)."""
    from . import arms, bonescale, npcitems
    gifts: List[Gift] = []
    extra: List[Tuple[int, Sequence[bytes]]] = []
    if on.get("world_gear", True) is not False:
        gifts += GIFTS
        extra += fighters(chunks, GIFTS)  # (those the party fights with nothing to fight with)
        # a torch in the slave pens' chest (the bone scale's), the first a party loots (Daaki's 2026-12-09: more lights)
        extra.append((PENS_CHEST, (TORCH_ITEM,)))
    if on.get("world_magic", True) is not False:
        gifts += MAGIC
        extra.append((1568, (LIGHT_COIN_ITEM,)))
        gythka = game_object_item(chunks, GYTHKA_3_OBJECT)
        if gythka is not None:
            extra.append((HOTOTO, [gythka]))
        # (each chief fights with his magic weapon, which never breaks: no spare long sword behind it, Daaki's 2026-12-22)
        chiefs = (DAGGER, HOTOTO) if gythka is not None else (DAGGER,)
        extra = [(obj, [r for r in items if not _is_type(LONG_SWORD_BONE)(r)]) if obj in chiefs else (obj, items)
                 for obj, items in extra]
    magic_arms = on.get("magic_arms", True) is not False
    if on.get("pens_gear", True) is not False:
        extra.append((bonescale.CHEST_OBJECT, bonescale.PIECES))
        extra += npcitems.pens(magic_arms)
    try:
        out = object_chunks(chunks, gifts, extra)
    except (ValueError, struct.error):
        return {}
    from . import greyscale  # (Arant's Grey's Scale +2: its types' AC is scale's, itemtables.TYPE_FIXES, whatever is on)
    try:
        out.update(greyscale.object_chunks(chunks, out))
    except (ValueError, struct.error):
        pass
    if on.get("pens_gear", True) is not False:  # (the poison needle of Pehtucl's chest: pehtuclchest.py)
        from . import pehtuclchest
        out.update(pehtuclchest.object_chunks(chunks, out))
    numbers = header_numbers(chunks)
    lights = [TORCH_ITEM, LANTERN_ITEM] if on.get("world_gear", True) is not False else []
    if on.get("world_magic", True) is not False:
        lights += [LIGHT_COIN_ITEM, LIGHT_LANTERN_ITEM, DARK_LANTERN_ITEM]
    for item in lights:
        kind, = struct.unpack_from("<H", item, game.ITEM_TYPE)
        obj = -struct.unpack_from("<h", item)[0]
        out["RDFF", obj] = dataitems.item_object(item, numbers.get(kind, 0))
    from . import kurzakweapons  # (what Kurzak's script sells for a broken weapon, whatever is on)
    out.update(kurzakweapons.object_chunks({**chunks, **out}, numbers))
    from . import champions
    try:  # (a dead thri-kreen's body, for any that dies carrying something: DSCLOG's PROBE_WORN)
        out.update(champions.body_chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass
    if magic_arms:  # (Kreenfang the champions' Tohr-kreen's: the arena's dead body has plain cahulaks for
                    #   its gythka, cahulaks_chunks; with no champions, Kreenfang itself)
        try:
            out.update(champions.object_chunks(chunks))
            champions_on = True
        except (KeyError, ValueError, IndexError, struct.error):
            out.update(arms.kreenfang_chunks(chunks))  # (no champions: Kreenfang on the body, as before)
            champions_on = False
        try:
            out.update(cahulaks_chunks(chunks, out, champions_on))
        except (ValueError, struct.error):
            pass  # (an object's record not as expected: the cahulaks where the game has them)
    if on.get("world_magic", True) is not False:
        out[("RDFF", ELVEN_CLOAK_OBJECT)] = dataitems.item_object(ELVEN_CLOAK, header_numbers(chunks).get(65, 0))
        out[("RDFF", HAYNEEDLE_OBJECT)] = dataitems.item_object(
            HAYNEEDLE_ITEM, header_numbers(chunks).get(game.BONE_DAGGER_TYPE, 0))
        out.update(gythka_chunks(chunks, out))
        from . import tome  # (the Tome of Understanding, Father Garyn's gift: garyn.py)
        for book in tome.BOOKS:  # (and the Relic Trader's manual)
            try:
                out.update(tome.object_chunks(chunks, header_numbers(chunks).get(tome.SCROLL_TYPE, 0), book))
            except KeyError:
                pass  # (a number of its taken in this copy of the game: no such book)
    from . import itemprices
    out.update(itemprices.repriced_chunks(chunks, out))  # (last: the game's own items and the ones given above)
    return out


# A clone is a person of the game's kind to its scripts no longer: they name people by object
# ("object 229": every one of Scar's henchmen), and the game matches the map thing's object number
# (THING_OBJECT) and the creature's (CREATURE_OBJECT, which its moves to another region look for,
# and a save keeps), both the clone's own. So Scar's third henchman stayed in the pens when the
# arena's script took the others to his bout (Daaki's report, 2026-12-07; played: the thing's number
# alone mended still left him there). The other clones' groups are named the same way by their
# scripts (the arena's gladiators in Merzol's fight and the escape, the guards, Ssurans, Magera,
# miners, thri-kreen turned hostile or taken off the map by object). The clone's object only makes
# the person: each pass, every person of a clone's object is given their kind's number back (KIN),
# the items made from the clone's object staying with them (the creature's own lists); the objects
# stay in SEGOBJEX for that. (Chests, racks and the skeleton are no people: no script moves theirs
# as a group, and the skeletons' search script could give twice.)
NOT_PEOPLE = (TREASURE_CHEST, WEAPON_RACK, SKELETON)
CREATURE_COUNT = 512  # (the game's creature records: game.creature's)


def kin(gifts: Sequence[Gift]) -> Dict[int, int]:
    """Each clone's object (of GIFTS' people) -> its kind's."""
    return {g.clone[1]: g.objects[0] for g in gifts if g.clone and g.objects[0] not in NOT_PEOPLE}


KIN = kin(GIFTS + MAGIC)


def mend_kin(gd, table: Optional[Dict[int, int]] = None) -> List[int]:
    """Each person of a clone's object (TABLE, KIN) made their kind's, so that the game's scripts find
    them with the rest: the map thing's number (THING_OBJECT) and the creature's (CREATURE_OBJECT,
    negated: what the scripts' moves look for, and the save keeps); the things changed."""
    table = KIN if table is None else table
    base = gd.ds * 16 + game.THING_OBJECT
    data = gd.guest.read(base, game.THINGS * 32)
    creatures = table_pointer(gd.guest, gd.ds, game.CREATURES_PTR)  # (TableGone as an area loads: the next pass)
    records = gd.guest.read(creatures, CREATURE_COUNT * game.CREATURE_SIZE)
    done = []
    for thing, index in sorted(gd.combatants().items()):
        obj, = struct.unpack_from("<h", data, thing * 32)
        at = index * game.CREATURE_SIZE + game.CREATURE_OBJECT
        own = -struct.unpack_from("<h", records, at)[0] if at + 2 <= len(records) else None
        kind = table.get(obj, table.get(own))
        if kind is None:
            continue
        if obj in table:
            gd.guest.write(base + thing * 32, struct.pack("<h", kind))
        if own in table:
            gd.guest.write(creatures + at, struct.pack("<h", -kind))
        done.append(thing)
    return done


def region_chunks(region: int, rgn: Dict[Tuple[str, int], bytes], gifts: Sequence[Gift]) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of a region's file (RGNxx.GFF, its chunks RGN): its entity table
    with each of GIFTS' clones there pointed to its new object."""
    key = ("ETAB", region)
    if key not in rgn:
        return {}
    etab = rgn[key]
    for gift in gifts:
        if gift.clone and gift.region == region:
            etab = dataitems.with_entity_object(etab, gift.clone[0], gift.clone[1], gift.objects[0])
    return {key: etab} if etab != rgn[key] else {}


def region_file(region: int) -> str:
    return f"RGN{region:02X}.GFF"


def write_region(source: str, dest: str, region: int, gifts: Sequence[Gift]) -> None:
    """The game's region file (SOURCE, only read) with GIFTS' clones in it, to DEST."""
    from .gff import read_gff
    from .icons import with_chunks
    with opened(source) as f:
        data = f.read()
    out = with_chunks(data, region_chunks(region, read_gff(data), gifts))
    gff.write_atomic(dest, out)  # (no .tmp left by a failed write)


def regions(gifts: Sequence[Gift]) -> List[int]:
    """The regions whose files the Loader copies (for a clone)."""
    return sorted({g.region for g in gifts if g.clone and g.region is not None})
