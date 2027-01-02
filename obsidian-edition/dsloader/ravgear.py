"""The mod's new items in Wake of the Ravager: its plain weapons and the Bone Helm, and magic weapons for
the weapon specs the sequel has too few of (Daaki, 2026-11-25).

The sequel has no short sword at all and no magic pick, and one magic great axe, cahulaks, staff sling
and polearm each, found late or only as random loot (ITEMS-RAVAGER.md's "By weapon spec in the sequel" has where). Of
the mod's new plain items in Shattered Lands (ITEMS.md's "new" rows) it has only an obsidian axe and an
obsidian great axe of its own. Here:

- PLAIN: the mod's plain weapons the sequel lacks (bone, metal and obsidian short swords, bone and metal
  daggers, metal and obsidian maces, a bone axe, bone and metal great axes, a metal pick and polearm,
  metal and obsidian cahulaks) and the Bone Helm, of the mod's item types the Loader already adds to the
  sequel (ravager.mod_type) or the sequel's own (its obsidian mace's, 74);
- MAGIC: fourteen magic weapons, named as the sequel names its own (the game adds the material: "Metal
  Short Sword"; its own plus shows in no name), from early Tyr to its late regions;
- WHERE: the people and things that carry or sell them. A shop's stock is its seller's items (the
  Weaponer, the Armorers, the Salespersons, Notaku), a person's loot their items, a body's or a crate's
  its contents: each such object's record (OBJEX.GFF's RDFF) has the new items after its own, in its pack
  (the list whose first item's header flags are PACK; the sequel's people hold their weapon in a list of
  17 and wear armour in one of 16), so the game makes them with the object.

Their pictures are Shattered Lands' (the Loader's own icons, icons.new_chunks, made from the player's
SEGOBJEX.GFF; the magic ones a few pixels of the blade or head in a cycled run, as the mod's
own), each colour the nearest of the sequel's stable ones (ravitems.picture): nothing from either game is
in the repository. Each picture is an object of its own: the party transfer's number for the same
Shattered Lands object (ravitems.own_object, so a transfer that brings one makes the same), or OWN_ICONS'
for the magic ones drawn here. New games only: a saved game keeps the people and things it has made (shopstock.py tops up its sellers).

BOOKS: spellbooks of the mod's six new wizard spells (ravspells, 320-325), with the new spells' switch. In
Shattered Lands Kalzith sells Cat's Grace (kalzith.SCROLLS, 6000) and a defiler's body may hold a scroll of any
of them (defilerscrolls, champions.SCROLL_SPELLS: Fogbolt, Spook, Reflected Image); the sequel's one seller of
spellbooks is Notaku in Tyr (his own a 3rd-level book), so he sells all six, at the sequel's and Shattered Lands'
price, 3000 a level, and three of the sequel's wizards who carry a spellbook carry one more (BOOK_WHERE). Each
book is an object of its own (BOOK_OBJECT on, as a shop shows items of one object as one), a copy of the
sequel's spellbook of its level (31002, 31010: the book's picture, BMP 1969, its OJFF's), in the numbers the
game teaches from (31000-31199: a 313xx object is a one-use scroll, cast); its power, the spell + 1, is what it
teaches (DSCLOG2's NS_SCROLL).
"""

import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple, Union

from . import arms, dataitems, game, gff, icons, itemart, lightart, npcitems, ravitems, ravspells, ring, worldgear
from .files import opened

WORN = 16  # (a person's list of what they wear, a shield last)
PACK, NEXT_FLAGS = 4, 2  # (the item lists' first record's header flags: the pack's; each next item's)
ITEM_CHARGES = 0x0E  # (a word in the sequel's item record, a byte in Shattered Lands')
ITEM_SPELL, ITEM_VALUE, ITEM_POWER, ITEM_PLUS = 0x02, 0x06, 0x10, 0x16  # (the sequel's item record: words, a byte)
OWN_ICONS = 19900  # (the pictures drawn here: objects 19900 on, free: ravitems' OWN_HIGH range ends at 16003 for
# Shattered Lands' highest, 32003; 13000 on drew another picture in the game, a grey ring)
SHORT_SWORD_NAME = 0x144  # (the mod's "Short Sword", names.NAMES: ravager.mod_name)
MELEE_PLUS = 20800  # (the mod's price of a magic melee weapon, a plus: ITEMS.md's Prices)


class Picture(NamedTuple):
    """An item's picture: Shattered Lands object SL's (as icons.new_chunks makes the Loader's), or, with
    MAKE, that picture drawn over (its own object, OWN_ICONS + its place in DRAWN)."""
    sl: int
    make: Optional[Callable] = None


class Gear(NamedTuple):
    """An item: its sequel type, its name (the sequel's own, by its letters, or the mod's entry), its
    value, its plus, its picture and the sequel object whose item record it is made from; with POWER, its
    power (the spell + 1, at the record's +2 and +10h), else none (the LIKE's +2 kept)."""
    type: int
    name: object  # (bytes: the sequel's name of those letters; int: the mod's name entry)
    value: int
    plus: int
    picture: Picture
    like: int
    power: Optional[int] = None


def _mod(sl_type: int) -> int:
    from . import ravager
    return ravager.mod_type(sl_type)


def _blade(p, x, y):
    return p in icons.BLADE


def _every_other(test):
    return lambda p, x, y: test(p, x, y) and (x + y) % 2 == 0


def _shine(run, test):
    return lambda rows: icons.glow(rows, test, run)


# The plain items: (its key, Gear). The pictures: the Loader's Shattered Lands objects (icons.ICONS).
OBSIDIAN_MACE_TYPE = 74  # (the sequel's: its Mace +1 of Shocking Grasp's; ravager._RAV_OWN_KINDS)
PLAIN: Dict[str, Gear] = {
    "bone short sword": Gear(_mod(game.BONE_SHORT_SWORD_TYPE), SHORT_SWORD_NAME, 30, 0, Picture(2419), 614),
    "metal short sword": Gear(_mod(game.METAL_SHORT_SWORD_TYPE), SHORT_SWORD_NAME, 300, 0, Picture(2427), 614),
    "obsidian short sword": Gear(_mod(game.OBSIDIAN_SHORT_SWORD_TYPE), SHORT_SWORD_NAME, 50, 0, Picture(2488), 614),
    "bone dagger": Gear(_mod(game.BONE_DAGGER_TYPE), b"DAGGER", 6, 0, Picture(2578), 612),
    "metal dagger": Gear(_mod(game.METAL_DAGGER_TYPE), b"DAGGER", 50, 0, Picture(2504), 612),
    "metal mace": Gear(_mod(game.METAL_MACE_TYPE), b"MACE", 200, 0, Picture(2506), 610),
    "obsidian mace": Gear(OBSIDIAN_MACE_TYPE, b"MACE", 40, 0, Picture(2486), 610),
    "bone axe": Gear(_mod(game.BONE_AXE_TYPE), b"AXE", 15, 0, Picture(2421), 629),
    "bone great axe": Gear(_mod(game.BONE_GREAT_AXE_TYPE), b"GREAT AXE", 30, 0, Picture(2574), 608),
    "metal great axe": Gear(_mod(game.METAL_GREAT_AXE_TYPE), b"GREAT AXE", 300, 0, Picture(2508), 608),
    "metal pick": Gear(_mod(game.METAL_PICK_TYPE), b"PICK", 150, 0, Picture(2510), 628),
    "metal polearm": Gear(_mod(game.METAL_POLEARM_TYPE), b"POLEARM", 250, 0, Picture(2512), 606),
    "metal cahulaks": Gear(_mod(game.METAL_CAHULAKS_TYPE), b"CAHULAKS", 200, 0, Picture(2670), 611),
    "obsidian cahulaks": Gear(_mod(game.OBSIDIAN_CAHULAKS_TYPE), b"CAHULAKS", 15, 0, Picture(2674), 611),
    "bone helm": Gear(_mod(game.BONE_HELM_TYPE), b"HELM", 20, 0, Picture(2437), 830),
}

# The magic weapons: the plain ones' (or the sequel's own) with a plus. Their pictures: the mod's
# Shattered Lands magic weapons of the same kind and material where there is one (Headsman's metal
# great axe, Linebreaker's metal polearm, the old Spellthorn's bone polearm, Emberlash's obsidian cahulaks,
# Deepbiter's stone pick, Windlash's staff sling), else the plain one's, every other pixel of its blade
# or head in a cycled run (a +3's whole blade): never the fire by default (the user's ask, 2026-11-29), but
# the colour the sequel's own of the kind shines in (its Great Axe's violet, its Cahulaks' fire), else one of
# the four spread among the kind's (the short swords and picks, which the sequel hasn't).
_PICK_METAL = set(icons.PICK_TO_METAL.values())
_TEAL_BONE = set(icons.TEAL_TO_BONE.values())
_CAHULAKS = range(210, 214)
SEQUEL_STONE_PICK, SEQUEL_CAHULAKS, SEQUEL_STAFF_SLING = 79, 24, 98  # (the sequel's own types)
MAGIC: Dict[str, Gear] = {
    "short sword +1": PLAIN["metal short sword"]._replace(
        plus=1, value=MELEE_PLUS, picture=Picture(2427, _shine(icons.GREEN, _every_other(_blade)))),
    "short sword +2": PLAIN["obsidian short sword"]._replace(
        plus=2, value=2 * MELEE_PLUS,
        picture=Picture(2488, _shine(icons.MIND, _every_other(lambda p, x, y: p in icons.BLADE or p in (208, 209, 210))))),
    "short sword +3": PLAIN["metal short sword"]._replace(
        plus=3, value=3 * MELEE_PLUS, picture=Picture(2427, _shine(icons.WATER, _blade))),
    "pick +1": PLAIN["metal pick"]._replace(
        plus=1, value=MELEE_PLUS, picture=Picture(2510, _shine(icons.MIND, _every_other(lambda p, x, y: p in _PICK_METAL)))),
    "pick +2": Gear(SEQUEL_STONE_PICK, b"PICK", 2 * MELEE_PLUS, 2, Picture(2496), 628),
    "pick +3": PLAIN["metal pick"]._replace(
        plus=3, value=3 * MELEE_PLUS, picture=Picture(2510, _shine(icons.WATER, lambda p, x, y: p in _PICK_METAL))),
    "great axe +1": PLAIN["metal great axe"]._replace(plus=1, value=MELEE_PLUS, picture=Picture(2558)),
    "great axe +2": PLAIN["bone great axe"]._replace(
        plus=2, value=2 * MELEE_PLUS, picture=Picture(2574, _shine(icons.MIND, _every_other(lambda p, x, y: p in _TEAL_BONE)))),
    "cahulaks +1": Gear(SEQUEL_CAHULAKS, b"CAHULAKS", 11600, 1,
                        Picture(0x10000 - 0xFB5C, _shine(icons.FIRE, _every_other(lambda p, x, y: p in _CAHULAKS))), 611),
    "cahulaks +2": PLAIN["obsidian cahulaks"]._replace(plus=2, value=2 * MELEE_PLUS, picture=Picture(2676)),
    "polearm +1": PLAIN["metal polearm"]._replace(plus=1, value=MELEE_PLUS, picture=Picture(2570)),
    "polearm +2": Gear(80, b"POLEARM", 2 * MELEE_PLUS, 2, Picture(2572), 606),
    "staff sling +1": Gear(SEQUEL_STAFF_SLING, b"STAFF SLING", 2800, 1, Picture(2498), 706),
    "staff sling +2": Gear(SEQUEL_STAFF_SLING, b"STAFF SLING", 3500, 2, Picture(2498), 706),
}
# The shops' plain leather Bracer made Bracers of Defense AC 8 (the user's, 2026-11-29; the ones the sequel's people
# carry are the AC 9 pair, ravager.bracers_objects's, so its money isn't flooded): the mod's type (ravager.bracers_objects makes its magic Bracers
# the mod's too), name and price, the AC 8 pair's laced leather picture shining (icons.ICONS)
BRACERS_AC8 = "bracers of defense ac 8"
MAGIC[BRACERS_AC8] = Gear(_mod(game.BRACERS_TYPE), worldgear.BRACERS_NAME, worldgear.bracers_price(8), 2,
                          Picture(2736), 825)
# A Ring of Protection +3 and a Cloak of Protection +2 (the user's ask, 2026-11-30), as Shattered Lands' Ring and
# Cloak of Protection +1 (ring.py, npcitems.CLOAK_ITEM) with a bigger plus: the ring the sequel's Ring (45, as the
# party transfer makes Shattered Lands' rings: DSCLOG2's PROT_RING), the cloak the mod's (103, PROT_CLOAK), each
# counted for AC and saves by DSCLOG2's PROTECTION as AD&D has it; the names, pictures and glows Shattered Lands'
# (Ring/Protection, Cloak/Protectn; the ring's water, the cloak's violet); 15,000 a plus, as SL's +1s.
RING_OF_PROTECTION, CLOAK_OF_PROTECTION = "ring of protection +3", "cloak of protection +2"
PROTECTION_PLUS = 15000  # (ITEMS.md's Prices: SL's Ring and Cloak of Protection +1)
SEQUEL_RING, SEQUEL_PLAIN_RING, SEQUEL_PLAIN_CLOAK = 45, 959, 1615  # (the sequel's Ring type, a plain Ring and Cloak)
SL_RING_OF_PROTECTION, SL_CLOAK_OF_PROTECTION = 2431, 2429  # (icons.ICONS' objects)
MAGIC[RING_OF_PROTECTION] = Gear(SEQUEL_RING, ring.NAME_ENTRY,
                                 3 * PROTECTION_PLUS, 3, Picture(SL_RING_OF_PROTECTION), SEQUEL_PLAIN_RING)
MAGIC[CLOAK_OF_PROTECTION] = Gear(_mod(game.CLOAK_TYPE), npcitems.CLOAK, 2 * PROTECTION_PLUS, 2, Picture(SL_CLOAK_OF_PROTECTION),
                                  SEQUEL_PLAIN_CLOAK)
# A third robe after Shattered Lands' Ashen (+1) and Veiled (+2) Robes (robes.py; the user's ask, 2026-11-30): a
# Robe +3, the mod's robe type (127, DSCLOG2's PROT_ROBE), which the robes' rules tell apart by the plus alone: AC 3
# better on top of the rest, +1 on every save and a wizard slot more at spell levels 1-3, as the Veiled Robe's (any
# plus of 2 or more: robes.save, robes.slots, PROT_SAVE, VEILED_SLOT); for those who go without armour (the type's
# classes: preservers, psionicists, druids). Its name the Dusk Robe (ravager.RAV_NAMES, the user's, 2026-11-30),
# the Veiled Robe's picture and glow, 60,000 (the Veiled Robe's 40,000 and 20,000 for the plus more).
ROBE, ROBE_VALUE, SL_VEILED_ROBE = "robe +3", 60000, 2582  # (icons.ICONS' Veiled Robe)
MAGIC[ROBE] = Gear(_mod(game.ROBE_TYPE), b"Dusk Robe", ROBE_VALUE, 3, Picture(SL_VEILED_ROBE), SEQUEL_PLAIN_CLOAK)
# The Chitinward, the thri-kreen's own armour (the user's, 2026-11-30: a lesser set in Shattered Lands, a greater
# in the sequel, both a thri-kreen's alone, worldgear.CHITINWARD): the greater +1 (the user's, 2026-12-22; +2 up
# to 2.21.7), its chest of Free Action (the power of the Urik team's Armor +3, 834's, whose record the three are
# made from), 8,000 as the games' Drake Armor (+1 with a power), each limb 6,000, twice plain metal's (the user's,
# 2026-12-22: lowered from 30,000 and 20,000);
# the mod's types (ravager.KREEN_OWN on) and names. The greater shell is amber-bronze. The joint and
# the cycling green pixels keep their original colours.
KREEN_LIKE = 834
FREE_ACTION_POWER = 175 + 1  # (ravobjects.FREE_ACTION_POWER: Free Action, DATA 175, the spell + 1)
CHITIN_AMBER = {69: 204, 70: 207, 53: 179, 54: 180, 55: 181, 56: 182, 57: 184}


def amber_shell(rows):
    return icons.recolour(rows, CHITIN_AMBER)


GREATER_CHITINWARD = ("chitinward chest +1", "chitinward arms +1", "chitinward legs +1")
for _key, _type, _name, _pic, _value, _power in zip(
        GREATER_CHITINWARD, game.KREEN_TYPES, (worldgear.CHITINWARD_CHEST, worldgear.CHITINWARD_ARMS,
                                               worldgear.CHITINWARD_LEGS),
        worldgear.CHITINWARD_PICTURES, (8000, 6000, 6000), (FREE_ACTION_POWER, 0, 0)):
    MAGIC[_key] = Gear(_mod(_type), _name, _value, 1, Picture(_pic, amber_shell), KREEN_LIKE, _power)
# The Warden's Plate (Daaki's, 2026-12-21: scattered over the sequel): Shattered Lands' set as it is there
# (worldgear.WARDENS_PLATE: plate +1, its types the mod's, names, prices and pictures, the objects the party transfer
# makes for a set brought across), the chest of Resist Fire and the helm, the sequel's metal helm (its Helms' of Gaze
# Reflection and Domination), of Cloak of Bravery.
METAL_HELM, METAL_HELM_LIKE = 56, 837
RESIST_FIRE_POWER, CLOAK_OF_BRAVERY_POWER = 0x8B, 0xA8  # (the sequel's Shield +1's, 835, and Jasmine's, 683)
WARDENS_CHEST, WARDENS_ARMS, WARDENS_LEGS, WARDENS_HELM = WARDENS_PLATE = (
    "warden's chest", "warden's arms", "warden's legs", "warden's helm")
for _key, _type, _name, _pic, _value, _like, _power in (
        (WARDENS_CHEST, _mod(game.PLATE_CHEST_TYPE), worldgear.WARDENS_CHEST, 2538, 36000, KREEN_LIKE, RESIST_FIRE_POWER),
        (WARDENS_ARMS, _mod(game.PLATE_ARMS_TYPE), worldgear.WARDENS_ARMS, 2540, 27000, KREEN_LIKE, 0),
        (WARDENS_LEGS, _mod(game.PLATE_LEGS_TYPE), worldgear.WARDENS_LEGS, 2542, 27000, KREEN_LIKE, 0),
        (WARDENS_HELM, METAL_HELM, worldgear.WARDENS_HELM, 2544, 30000, METAL_HELM_LIKE, CLOAK_OF_BRAVERY_POWER)):
    MAGIC[_key] = Gear(_type, _name, _value, 1, Picture(_pic), _like, _power)
# Shadowseeker, Shattered Lands' short sword +1 of Detect Invisibility (arms.py: Kurzak's), the sequel's own party's
# Ar'Anda's in place of the Longsword +1 the game starts her with, which her psionicist class may not use (the
# user's, 2026-12-04; defaultparty.rav_blades): the mod's short sword type (Kurzak's, 102 in the sequel), its name,
# price and power (Detect Invisible, the sequel's 13 as Shattered Lands' 13), and its picture the Loader's (night
# steel), the object the party transfer makes for a Shadowseeker brought across (ravitems.own_object). Placed nowhere:
# GIVEN's pictures are made all the same.
SHADOWSEEKER = "shadowseeker"
SL_SHADOWSEEKER = 2448  # (icons.ICONS' Shadowseeker)
MAGIC[SHADOWSEEKER] = Gear(_mod(game.SHORT_SWORD_TYPE), arms.SWORD_NAME, arms.SWORD_VALUE, 1, Picture(SL_SHADOWSEEKER),
                           614, arms.SWORD_SPELL)
GIVEN = (SHADOWSEEKER,)  # (the items the Loader gives in the game itself, not placed: their pictures always made)
LIGHTS = {
    "torch": Gear(_mod(game.TORCH_TYPE), b"TORCH", 1, 0, Picture(lightart.TORCH), 1610, 0),
    "hooded lantern": Gear(_mod(game.LANTERN_TYPE), worldgear.LANTERN_NAME, 10, 0, Picture(lightart.LANTERN), 1610, 0),
    "lantern of continual light": Gear(_mod(game.LANTERN_TYPE), worldgear.LIGHT_LANTERN_NAME, 500, 0,
                                       Picture(lightart.LIGHT_LANTERN), 1610, 0),
    "lantern of continual darkness": Gear(_mod(game.LANTERN_TYPE), worldgear.DARK_LANTERN_NAME, 2500, 0,
                                          Picture(lightart.DARK_LANTERN), 1610, 0),
    "eternal light coin": Gear(70, worldgear.LIGHT_COIN_NAME, 500, 0, Picture(lightart.COIN), 967, 0),
}
GEAR: Dict[str, Gear] = {**PLAIN, **MAGIC, **LIGHTS}

# The sequel's own items that no person, body, chest or script of it gives (the user's, 2026-11-29: findable, with
# the sequel's stats): {key: its object}, each placed as it is (its record, picture, name, plus and power the
# sequel's). Two are what SSI's own transfer (CHARTRAN) made of Draketooth and Dag's Dagger, which the Loader's
# transfer makes as they are in Shattered Lands (ravtransfer.weapon_pairs), so only SSI's ever gave them: the
# Wooden Longsword +1 of INT +3 (685) and the Stone Dagger +3 of movement +1 (688). The rest are the sequel's
# magic items in its Limbo region alone (its templates; OBJEX.GFF's every holder and every script's MAKE, GIVE,
# DROP and random pick, 2026-11-29). Left out: the Belt (836) and the Helms of STR +1 (844) and Gaze Reflection
# (837), what the transfer makes of Shattered Lands' Belt of Might, Helm of Might and Helm of Contemplation
# (ravtransfer.PAIR_FIXES: a second would come with a party from Shattered Lands); and SSI's pairs for Shattered Lands' own items (Dark Flame's Magic Weapon 684,
# the Cahulaks +1's 686, Balk's Staff's 687, Blackmace's 689, the rings, the gloves...). The Helm +3 (805), the
# clue book's "Cloud", is the air drakes' nest's (ravscripts' nest_helm), with the Lyre of the Winds. The second Ioun
# Stone (30012), movement +0 in the game, which changed nothing, is WIS +1 (ravobjects.ioun_record: its record here
# and its object both).
OWN: Dict[str, int] = {
    "wooden longsword +1": 685, "stone dagger +3": 688, "metal dagger +1": 731, "trikal +2": 653,
    "double spear +3": 664, "polearm +3": 666, "darts +1": 732, "javelin +2": 748, "javelin lightning": 30023,
    "arrow of harm": 30024, "arrow of binding": 30025, "shield +3": 843, "armor +3": 834,
    "scale armor +1 chest": 852, "scale armor +1 arms": 850, "scale armor +1 legs": 851, "ioun stone": 30013,
    "circlet of clarity": 30018, "gem": 30020, "ioun stone wis": 30012,
    # the psionic bracelets nobody could find (Daaki's, 2026-12-27: "Spread them over foes and chests")
    "bracelet of flesh armor": 31403, "bracelet of animal affinity": 31407, "bracelet of energy containment": 31408,
    "bracelet of intellect fortress": 31410, "bracelet of life drain": 31411, "bracelet of psionic blast": 31414,
    "bracelet of synaptic static": 31416,
}

# Who carries or sells what: {the sequel's object: keys}. The shops (their sellers, in Limbo until their
# scripts bring them out): the Weaponer (153, Tyr's melee-weapon stall), the ranged-weapon stall (323),
# the Armorers (152, 322), the Salespersons with weapons in their stock (155, 320, 321), the mines' shop
# (142, the Receptionist, who sells the party its pick), Notaku (58) and Sureshot (103, Humbleton forest).
# Torches and hooded lanterns: Notaku, the Salespersons (155, 320, 321) and the mines' shop (Daaki's 2026-12-09,
# Combat and Tactics' moonlight and starlight); a torch on the Crypt's Urik dead (3089) and a lantern in the deepest
# mine's crate (5164). The lanterns of Continual Light and Continual Darkness (Daaki's, 2026-12-22): the one on
# the Crypt's Urik dead (3089), the other worn by Solurnis (436), who fights in its dark.
# People met once: Draxans 107 and 202 (Tyr), 502 (the Pyramid), 209 (Volcano 3), the Runner (7, Yuan-ti
# Tunnels), the silt giants' Leader (195). Bodies and
# a crate: the dead team from Urik (3087-3089, the Crypt), a body in the Mosaic (2217), one in the Pyramid
# (3124), a crate in the deepest mine (5164). And people of a kind who fight with the like.
WEAPONS_ALL = ("bone short sword", "metal short sword", "obsidian short sword", "bone dagger", "metal dagger",
               "metal mace", "obsidian mace", "bone axe", "bone great axe", "metal great axe", "metal polearm",
               "metal cahulaks", "obsidian cahulaks")
WHERE: Dict[int, Tuple[str, ...]] = {
    # shops
    153: WEAPONS_ALL,
    323: ("staff sling +1",),
    152: ("bone helm",),
    322: ("bone helm",),
    155: ("metal pick", "torch", "hooded lantern"),
    320: ("bone short sword", "metal short sword", "bone axe", "metal cahulaks", "metal pick", "torch",
          "hooded lantern"),
    321: ("obsidian short sword", "obsidian mace", "bone great axe", "obsidian cahulaks", "torch", "hooded lantern"),
    142: ("metal pick", "pick +1", "torch", "hooded lantern"),  # (the mines' shop: a miner's lights)
    58: ("short sword +1", "metal dagger +1", "torch", "hooded lantern"),
    103: ("staff sling +2", "darts +1", "arrow of binding"),
    # magic weapons' carriers
    202: ("short sword +2",),
    3087: ("short sword +3",),
    5164: ("pick +2", "eternal light coin", "hooded lantern", WARDENS_ARMS),
    195: ("pick +3", "javelin lightning", "javelin +2", CLOAK_OF_PROTECTION, WARDENS_LEGS),
    107: ("great axe +1",),
    502: ("great axe +2",),
    7: ("cahulaks +2", "stone dagger +3"),
    209: ("polearm +2",),
    # the sequel's own items (OWN), each on someone a usual playthrough kills and loots, or a body on its path (the
    # user's, 2026-11-30: checked against the walkthrough): Solurnis, the yuan-ti's senior mage (El's Temple, killed
    # at the end), a mage's blade; the Runner (above, killed for his map), a runner's quick dagger; Notaku (above) and
    # Sureshot, Humbleton forest's archer (shops), the dagger, the darts and the forest's arrow of thorns; Raenika,
    # the pyramid's preserver (killed), the arena's trikal and double spear and the psionic Circlet of Clarity;
    # Keign (195, the wolf-headed giants' leader, killed for Drisha's key), both javelins; Senturnis, the yuan-ti hunters' leader (a fight with no way
    # round it), the shield; Tantris, the yuan-ti's leader (killed), the scale set, the Ioun Stone of WIS +1 and the arrow of Harm;
    # the Urik team's dead in the Crypt (3086, 3088), the polearm, the leather, the gem of Sunray and the Ioun Stone
    # of CON +1. Not Zorani (scared off),
    # a Mind Flayer of the Underdark (one a fight may skip), the Mosaic's dead (an optional side trip) or a
    # pyramid Gladiator or Draxan the walkthrough doesn't fight by name: their first placements (2026-11-29).
    # The greater Chitinward (2026-11-30): Gamemaster Yiss (531, a mind flayer, the Underdark's arena master), whom
    # the party kills for his piece of the tri-key (MAS 58's death trigger runs GPL 95 at 1100); the sequel has no
    # thri-kreen foe to carry it (its clue book's bestiary).
    531: GREATER_CHITINWARD,
    # The Warden's Plate, one piece each on the walkthrough's main path, on an object the game places once and no
    # script makes more of (a set of one): the helm on Raenika (496), the arms in the Underdark's kitchen crate
    # (5164), the legs on Keign (195), the chest of Resist Fire on the Templar who breaks the Volcano Core's bridge
    # (210). Not the Fire Ruby's Templar (209: GPL 21 makes up to three more of him in the Crypt) or the body by
    # the pyramid's fire ring (3124: it lies in the volcano's first level too).
    210: (WARDENS_CHEST,),
    436: ("wooden longsword +1", "lantern of continual darkness"),
    496: ("trikal +2", "double spear +3", "circlet of clarity", RING_OF_PROTECTION, WARDENS_HELM),
    464: ("shield +3", "bracelet of flesh armor"),
    438: ("scale armor +1 chest", "scale armor +1 arms", "scale armor +1 legs", "ioun stone wis", "arrow of harm"),
    3086: ("polearm +3", "ioun stone"),
    # The seven psionic bracelets no one gave (Daaki's pick of places, 2026-12-27), each on someone the game places
    # once: Senturnis (464, above), the Urik team's dead (3089, below), Kalaobuta (290), a preserver who attacks at the
    # way out of Tyr; Ptar (139), the druid who fights the halflings of Humbleton forest; and three mind flayers of the
    # Underdark: the kitchen's chef (533), the laboratory's with its key (537) and the Primarch (527).
    290: ("bracelet of life drain",),
    139: ("bracelet of animal affinity",),
    533: ("bracelet of intellect fortress",),
    537: ("bracelet of psionic blast",),
    527: ("bracelet of synaptic static",),
    # plain carriers: people the party fights (the user's rule, 2026-11-30: "on NPCs the party fights or in shops
    # the party has access to, or in treasure chests the party is able to loot"), the bodies and chests below. Not the
    # Humbleton halflings (the Halfling 98, Strongrip 102, Axestopper 87, Cleave 83, whom the party heals), Irma (a
    # prisoner the party frees), Jumah (whose help the Crypt needs), Dhukkar (a templar's servant the party talks
    # to), Arslan (the Veiled Alliance's), Alhena (the Jann's champion, who fights beside the party), a Veiled
    # Alliance guard (166) or a Thief (60) the walkthrough never fights: their first placements (2026-11-29),
    # moved to the Draxans, templars and gladiators of the same weapons, and the magic Cahulaks +1 and Polearm +1 too.
    122: ("metal mace", "metal dagger"),          # a Templar in Tyr (the walkthrough's at the pyramid's grate)
    # (each at most the weapons his two hands can hold: the spares nobody used went on 2026-12-22, Daaki's pick, some
    # to the bare people below; the Weaponer, 153, sells every kind)
    506: ("obsidian mace",),                      # a Templar in the Pyramid
    207: ("polearm +1",),                         # a Draxan with a polearm, Tyr
    516: ("metal cahulaks",),                     # a Gladiator with cahulaks, the Pyramid
    203: ("obsidian cahulaks", "cahulaks +1"),    # a Draxan with cahulaks
    201: ("bone helm", "obsidian short sword"),   # Draxans in the Crypt
    # people the party fights who carried nothing, and who strike no more often with a weapon than with a fist
    369: ("bone dagger",),       # the Pyramid garden's five defilers, with the Woman in White
    246: ("bone short sword",),  # the thief among the guards of the mind flayers' laboratory
    11: ("bone dagger",),        # Nnamdi, a preserver, whose figure holds one
    160: (ROBE,),                    # Fermin, the defiler at the Crypt's door (the walkthrough's old man, killed)
    3088: ("metal dagger", "armor +3", "gem"),
    3089: ("bone helm", "torch", "lantern of continual light", "bracelet of energy containment"),
    2217: ("bone short sword",),
    3124: ("obsidian short sword",),
}


class Book(NamedTuple):
    """A spellbook of SPELL (the sequel's number): its own OBJECT, a copy of the sequel's spellbook LIKE,
    priced VALUE."""
    spell: int
    object: int
    like: int
    value: int


BOOK_OBJECT = 31190  # (free in the sequel; in its taught numbers, 31000-31199: SPELLBOOKS)
SPELLBOOKS = range(31000, 31200)
BOOK_LIKE = {1: 31002, 2: 31010}  # (the sequel's spellbooks of 1st and 2nd level, 3000 and 6000)
BOOK_PRICE = 3000  # (a level: the sequel's books and Shattered Lands' scrolls, kalzith.SCROLLS)
BOOK_LEVELS = {ravspells.GRACE: 2}  # (the others 1st: DSCLOG2's NS_LEVEL)
BOOKS: Dict[str, Book] = {
    f"{name} book": Book(spell, BOOK_OBJECT + k, BOOK_LIKE[BOOK_LEVELS.get(spell, 1)],
                         BOOK_PRICE * BOOK_LEVELS.get(spell, 1))
    for k, (spell, name) in enumerate(ravspells.SPELLS.items())}
# Notaku (Tyr's Shadow Square) sells them; three of the sequel's wizards who carry a spellbook carry one more,
# as a defiler's body in Shattered Lands may (its arena champion's Fogbolt, Spook or Reflected Image)
BOOK_WHERE: Dict[int, Tuple[str, ...]] = {
    58: tuple(BOOKS),
    160: ("Reflected Image book",),  # Fermin
    290: ("Spook book",),            # Kalaobuta
    496: ("Fogbolt book",),          # Raenika
}


# The sequel's items in a shop made the mod's, in their place in the seller's list: {seller: ((the sequel's type,
# its plus, GEAR's key), ...)}: the plain Bracer of the Armorer (152) and the Salesperson (154)
REPLACED: Dict[int, Tuple[Tuple[int, int, str], ...]] = {
    152: ((20, 0, BRACERS_AC8),),
    154: ((20, 0, BRACERS_AC8),),
}


def replaced_items(rdff: bytes, rules: Sequence[Tuple[int, int, str]], objects: gff.Chunks, sequel_text: bytes) -> bytes:
    """An object's record with its items of RULES' type and plus each GEAR's key's (item_record), its slot and
    list kept; its copy of a type no item has any more left (the game reads the item's type from the table)."""
    recs, end = dataitems.records(rdff)
    out = []
    for r in recs:
        if r.kind == dataitems.ITEM and len(r.data) > ITEM_PLUS:
            kind, = struct.unpack_from("<H", r.data, ravitems.ITEM_TYPE)
            key = next((k for t, plus, k in rules if t == kind and r.data[ITEM_PLUS] == plus), None)
            if key is not None:
                item = bytearray(item_record(key, objects, sequel_text))
                item[0x13] = r.data[0x13]  # (its slot)
                r = r._replace(data=bytes(item))
        out.append(r)
    return dataitems.chunk(out, end)


def placed(books: bool = True) -> Dict[int, Tuple[str, ...]]:
    """WHERE, with BOOK_WHERE's spellbooks after each object's gear if BOOKS."""
    out = dict(WHERE)
    if books:
        for obj, keys in BOOK_WHERE.items():
            out[obj] = out.get(obj, ()) + keys
    return out


def book_record(key: str, objects: gff.Chunks) -> bytes:
    """Spellbook KEY's item record (23 bytes, in no list and no slot), made from its Book.like's."""
    b = BOOKS[key]
    recs, _ = dataitems.records(objects[("RDFF", b.like)])
    item = bytearray(recs[0].data)
    struct.pack_into("<h", item, 0, -b.object)
    struct.pack_into("<H", item, ITEM_VALUE, b.value)
    struct.pack_into("<H", item, ITEM_SPELL, b.spell + 1)
    struct.pack_into("<H", item, ITEM_POWER, b.spell + 1)
    return bytes(item)


def book_chunks(key: str, objects: gff.Chunks) -> gff.Chunks:
    """Spellbook KEY's object: its OJFF (its Book.like's: the same picture) and RDFF (the like's, its item
    record book_record's)."""
    b = BOOKS[key]
    recs, end = dataitems.records(objects[("RDFF", b.like)])
    recs = [r._replace(data=book_record(key, objects)) if i == 0 else r for i, r in enumerate(recs)]
    return {("OJFF", b.object): objects[("OJFF", b.like)], ("RDFF", b.object): dataitems.chunk(recs, end)}


# The gear whose picture is drawn for it (itemart; Daaki's pick, 2026-12-23): {key: (its object, the picture)}. Up to
# 2.21.7 each showed Shattered Lands' item of its Picture, whose object a transferred party's own takes: an object
# apart, 19950 on, so the two look different.
ART: Dict[str, Tuple[int, str]] = {
    "cahulaks +2": (19950, "cahulaks-plus2-obsidian"), "polearm +1": (19951, "polearm-plus1"),
    "polearm +2": (19952, "polearm-plus2"), "pick +2": (19953, "pick-plus2"),
    "staff sling +1": (19954, "staff-sling-plus1"), "staff sling +2": (19955, "staff-sling-plus2"),
    ROBE: (19956, "dusk-robe"), RING_OF_PROTECTION: (19957, "protection-ring-3")}


# What the Loader gives in the game itself (Shadowseeker: defaultparty; a new warrior's weapon and a fire cleric's mace:
# ravfirstweapon.PLUS_ONE and ravlog.RAV_PLAIN_NEW), each with its picture where there is no Shattered Lands
# (given_chunks): the mod's drawing for the sequel by its name, or the sequel's object that shows the like of it
# Two new types reuse complete Wake objects. Never replace their records or icons.
NATIVE_WEAPONS = {"obsidian lotulis": 600, "bone two-handed sword": 604}
HANDED: Dict[str, Union[str, int]] = {
    SHADOWSEEKER: "shadowseeker", "polearm +1": ART["polearm +1"][1], "staff sling +1": ART["staff sling +1"][1],
    "short sword +1": 633, "great axe +1": 608, "pick +1": 628, "cahulaks +1": 611, "obsidian mace": 610,
    **{key: PLAIN[key].like for key in ("bone dagger", "bone short sword", "obsidian short sword", "bone axe",
                                        "bone great axe", "metal cahulaks", "obsidian cahulaks")},
    **NATIVE_WEAPONS}


def drawn() -> List[str]:
    """The keys of the items whose pictures are drawn here, in order (their objects OWN_ICONS on)."""
    return [k for k, g in GEAR.items() if g.picture.make is not None]


def picture_object(key: str) -> int:
    """The sequel object whose picture item KEY shows (a spellbook's its own object)."""
    if key in NATIVE_WEAPONS:
        return NATIVE_WEAPONS[key]
    if key in BOOKS:
        return BOOKS[key].object
    if key in OWN:
        return OWN[key]
    if key in ART:
        return ART[key][0]
    pic = GEAR[key].picture
    if pic.make is not None:
        return OWN_ICONS + drawn().index(key)
    own = ravitems.own_object(pic.sl)
    if own is None:
        raise ValueError(f"no object number for Shattered Lands' {pic.sl}")
    return own


def picture_objects() -> Set[int]:
    """The objects whose pictures the items of GEAR show, those of an older version's saves (OLD_ART, OLD_CHITINWARD) too."""
    old = (ravitems.own_object(gear.picture.sl) for gear in GEAR.values() if gear.picture.sl)
    return {*map(picture_object, GEAR), *filter(None, old)}


# Saves before #496 gave the greater pieces, +2 then, the lesser ones' (a transferred party's) object number: the
# plus told them apart. Match the type and the plus as well as that number before updating a loaded item.
OLD_CHITINWARD = {(-ravitems.own_object(GEAR[k].picture.sl), GEAR[k].type): picture_object(k)
                  for k in GREATER_CHITINWARD}
GREATER_SHELLS = {(picture_object(k), GEAR[k].type): GEAR[k].value for k in GREATER_CHITINWARD}


# The gear a saved game has on its old object: {(that, its type, its plus): its object now}. A transferred party's
# Linebreaker is the polearm +1's type and plus as well, so the name tells them apart (mended).
OLD_ART = {(ravitems.own_object(GEAR[k].picture.sl), GEAR[k].type, GEAR[k].plus): obj for k, (obj, _) in ART.items()}
FINE_BOW = ravitems.own_object(itemart.FINE_BOW)  # (the Spellarcher's bow's object: ravarrows.chunks)


def mended(item: bytes) -> Optional[Tuple[int, int, int]]:
    """The object, plus and price a saved game's ITEM should have, if not those it has: the Chitinward's
    (mended_shell), the drawn gear's own object (OLD_ART), the Fine Bow's and a letter's, and a price set right since
    (itemprices.py)."""
    shell = mended_shell(item)
    if shell is not None:
        return shell
    from . import itemprices, ravager
    picture, = struct.unpack_from("<h", item)
    kind, name = struct.unpack_from("<H", item, ravitems.ITEM_TYPE)[0], struct.unpack_from("<H", item, ravitems.ITEM_NAME)[0]
    plus, = struct.unpack_from("b", item, ITEM_PLUS)
    want = OLD_ART.get((-picture, kind, plus))
    if want is not None and name >= ravager.NAMES_GAME and kind not in (GEAR[ROBE].type, SEQUEL_RING):
        want = None  # (Shattered Lands' Linebreaker, Spellthorn, Deepbiter or Windlash, each by its name)
    if name == ravager.FINE_BOW_NAME and -picture != FINE_BOW:
        want = FINE_BOW
    want = ravitems.OLD_PAPERS.get(-picture, want)
    price = itemprices.sequel_price(item)
    if want is None and price is None:
        return None
    return (-picture if want is None else want, plus,
            struct.unpack_from("<H", item, ITEM_VALUE)[0] if price is None else price)


def mended_shell(item: bytes) -> Optional[Tuple[int, int, int]]:
    """The object, plus and price a saved game's Chitinward piece ITEM should have, if not those it has: a greater one (+2
    up to 2.21.7) +1, on its own object (before #496 the lesser one's); a lesser one, brought by a party from
    Shattered Lands (+1 up to 2.21.7), no plus."""
    plus, = struct.unpack_from("b", item, ITEM_PLUS)
    if plus <= 0:
        return None
    at = struct.unpack_from("<h", item)[0], struct.unpack_from("<H", item, ravitems.ITEM_TYPE)[0]
    greater = OLD_CHITINWARD.get(at)
    if greater is not None and plus == 1:
        return -at[0], 0, worldgear.CHITINWARD_VALUES[at[1] - _mod(game.KREEN_CHEST_TYPE)]
    picture = greater or -at[0]
    value = GREATER_SHELLS.get((picture, at[1]))
    return (picture, 1, value) if plus >= 2 and value is not None else None


def lost_charges(item: bytes) -> bool:
    """Whether a saved game's ITEM is a neck item whose charges the game wrote its power over as it was put on, before
    neck items stopped stacking (ravager.single, #1802)."""
    from . import ravager
    kind, = struct.unpack_from("<H", item, ravitems.ITEM_TYPE)
    charges, power = struct.unpack_from("<HH", item, ITEM_CHARGES)
    return kind == ravager.NECK_TYPE and charges == power != 0


def fruit_spell(item: bytes) -> Optional[int]:
    """The spell that a saved game's ITEM should show, if it is a magic fruit that shows another than it holds: Abelard
    took 1 off the word at +02h, as off a pile's count, and left it in the pack (ravscripts' abelard_fruit, #1998)."""
    number, shown = struct.unpack_from("<hH", item)
    kind, = struct.unpack_from("<H", item, ravitems.ITEM_TYPE)
    power, = struct.unpack_from("<H", item, ITEM_POWER)
    return power if kind == ravitems.KEEPSAKE_TYPE and 31940 <= -number <= 31999 and 0 < shown != power != 0 else None


def first_charges(item: bytes, objects: gff.Chunks, sl_objects: Callable[[], gff.Chunks]) -> Optional[int]:
    """The charges that neck item ITEM had when new: its object's in the sequel (OBJECTS) if that has its power, else
    Shattered Lands' (SL_OBJECTS, read when it is needed), whose item a party brought over. None for an item in neither, and
    for one that had more when new: it may have been used down to its power's number."""
    left, = struct.unpack_from("<H", item, ITEM_CHARGES)
    number = -struct.unpack_from("<h", item)[0]
    own = ravitems._first_record(objects, number) if ("RDFF", number) in objects else None
    if own and own[ITEM_POWER:ITEM_POWER + 2] == item[ITEM_POWER:ITEM_POWER + 2]:
        first, = struct.unpack_from("<H", own, ITEM_CHARGES)
        return first if first < left else None
    if number < ravitems.OWN_HIGH:
        return None
    chunks = sl_objects()
    old = next((n for kind, n in chunks if kind == "RDFF" and ravitems.own_object(n) == number), None)
    record = ravitems._first_record(chunks, old) if old is not None else None
    return record[ITEM_CHARGES] if record and record[ITEM_CHARGES] < left else None


def name_number(name, sequel_text: bytes) -> int:
    """The sequel's name number for NAME (Gear.name)."""
    from . import ravager
    if isinstance(name, int):
        return ravager.mod_name(name)
    if name in ravager.RAV_NAMES:  # (the sequel's items' own names: ITEM_NAMES' last places)
        return ravager.rav_name(name)
    numbers = ravitems.sequel_names(sequel_text)
    if name not in numbers:
        raise ValueError(f"the sequel has no item name {name.decode('latin1')!r}")
    return numbers[name]


def item_record(key: str, objects: gff.Chunks, sequel_text: bytes) -> bytes:
    """Item KEY's record (23 bytes, in no list and no slot), made from its Gear.like's (a Book's: book_record)."""
    if key in BOOKS:
        return book_record(key, objects)
    if key in OWN:
        from .ravobjects import ioun_record, named
        recs, _ = dataitems.records(objects[("RDFF", OWN[key])])
        return named(ioun_record(bytes(recs[0].data)))  # (the Ioun Stone made WIS +1, a named one its name)
    g = GEAR[key]
    recs, _ = dataitems.records(objects[("RDFF", g.like)])
    item = bytearray(recs[0].data)
    struct.pack_into("<h", item, 0, -picture_object(key))
    struct.pack_into("<H", item, ITEM_VALUE, g.value)
    struct.pack_into("<H", item, ravitems.ITEM_TYPE, g.type)
    struct.pack_into("<H", item, ITEM_POWER, g.power or 0)
    if g.power is not None:
        struct.pack_into("<H", item, ITEM_SPELL, g.power)
    struct.pack_into("<H", item, ravitems.ITEM_NAME, name_number(g.name, sequel_text))
    item[ITEM_PLUS] = g.plus & 0xFF
    if key == "torch":
        from . import torchfuel
        return torchfuel.fresh(item)
    return bytes(item)


def with_pack_items(rdff: bytes, items: Sequence[bytes], place: int = PACK) -> bytes:
    """An object's record with ITEMS after the last item of its pack (a person's list of PACK, a
    container's contents), or as a new pack if it has none. PLACE WORN: of what the person wears instead."""
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    for item in items:
        heads = [i for i, r in enumerate(recs) if r.kind == dataitems.ITEM and r.level == dataitems.FIRST
                 and r.of == 0 and r.flags == place]
        if heads:
            last = heads[0]
            while True:
                nxt = next((i for i, r in enumerate(recs) if r.kind == dataitems.ITEM and r.level == dataitems.NEXT
                            and r.of == last), None)
                if nxt is None:
                    break
                last = nxt
            recs.append(dataitems.Record(dataitems.NEXT, last, dataitems.ITEM, 0, NEXT_FLAGS, item))
        else:
            recs.append(dataitems.Record(dataitems.FIRST, 0, dataitems.ITEM, 0, place, item))
    return dataitems.chunk(recs, end)


def picture_chunks(key: str, sl_objects: gff.Chunks, sl_palette, stable, item: bytes, type_table: bytes,
                   art: bool = True) -> gff.Chunks:
    """Item KEY's picture object: its OJFF (Shattered Lands' with its picture its own number), its BMP
    and an RDFF of ITEM (its record) and its type's (TYPE_TABLE's), as the party transfer's objects have.
    Without ART, the object an ART item had up to 2.21.7."""
    pic = GEAR[key].picture
    art = art and key in ART
    obj = picture_object(key) if art or key not in ART else ravitems.own_object(pic.sl)
    oj = sl_objects.get(("OJFF", pic.sl))
    if oj is None:
        raise ValueError(f"Shattered Lands has no object {pic.sl}")
    icon, = struct.unpack_from("<H", oj, ravitems.OJFF_ICON)
    bmp = sl_objects.get(("BMP ", icon))
    if bmp is None:
        raise ValueError(f"Shattered Lands' object {pic.sl} has no picture")
    if pic.make is not None:
        bmp = icons.encode(pic.make(icons.decode(bmp)))
    picture = itemart.chunk(ART[key][1], "wr") if art else ravitems.picture(bmp, sl_palette, stable)
    return _picture_object(obj, oj, picture, item, type_table, key in LIGHTS)


def _picture_object(obj: int, oj: bytes, picture: bytes, item: bytes, type_table: bytes, whole: bool = False) -> gff.Chunks:
    """Object OBJ showing PICTURE: OJ (an object's OJFF) with that picture its own number, the BMP, and an RDFF of
    ITEM's type and name (WHOLE: ITEM's record as it is) and its type's record (TYPE_TABLE's)."""
    from . import ravager
    record = bytearray(oj)
    struct.pack_into("<H", record, ravitems.OJFF_ICON, obj)
    kind, = struct.unpack_from("<H", item, ravitems.ITEM_TYPE)
    rdff = ravitems.item_records(obj, 0, type_table[kind * ravager.TYPE_SIZE:(kind + 1) * ravager.TYPE_SIZE], kind,
                                 struct.unpack_from("<H", item, ravitems.ITEM_NAME)[0], 0)
    if whole:
        recs, end = dataitems.records(rdff)
        recs[0] = recs[0]._replace(data=item)
        rdff = dataitems.chunk(recs, end)
    return {("OJFF", obj): bytes(record), ("BMP ", obj): picture,
            ("RDFF", obj): rdff}


def given_chunks(objects: gff.Chunks, sequel_text: bytes) -> gff.Chunks:
    """The picture objects of the items the Loader itself puts in the party's hands (HANDED), for a player without
    Shattered Lands, whose files the other new items' pictures need: the mod's own drawing for the sequel where the item
    has one, else the sequel's picture of a like weapon. Without them Ar'Anda's Shadowseeker and a new warrior's weapon
    were in the hand and the weapon lines but in no box (played, 2026-12-26)."""
    from . import ravager
    table = ravager.mod_types_table(objects[ravager.TYPES_CHUNK][:ravager.GAME_TYPES * ravager.TYPE_SIZE])
    out: gff.Chunks = {}
    for key, shown in HANDED.items():
        if key in NATIVE_WEAPONS:
            continue
        like = GEAR[key].like if isinstance(shown, str) else shown
        oj = objects[("OJFF", like)]
        icon, = struct.unpack_from("<H", oj, ravitems.OJFF_ICON)
        picture = itemart.chunk(shown, "wr") if isinstance(shown, str) else objects[("BMP ", icon)]
        out.update(_picture_object(picture_object(key), oj, picture, item_record(key, objects, sequel_text), table))
    return out


def given_from_files(objects: gff.Chunks, sequel_dir: str) -> gff.Chunks:
    """given_chunks() with the names of the sequel in SEQUEL_DIR (its RESOURCE.GFF)."""
    from . import ravager, ravtransfer
    with opened(ravtransfer.game_file(sequel_dir, ravager.RESOURCE_FILE)) as f:
        return given_chunks(objects, gff.read_gff(f.read())[("TEXT", 1000)])


def chunks(objects: gff.Chunks, sl_objects: gff.Chunks, sl_palette, stable, sequel_text: bytes,
           where: Optional[Dict[int, Tuple[str, ...]]] = None, books: bool = True) -> gff.Chunks:
    """OBJEX.GFF's chunks to add or replace: the items' pictures, the spellbooks' objects (with BOOKS) and the
    objects of WHERE (default placed(BOOKS)) with their new items. OBJECTS: the sequel's OBJEX.GFF; SL_OBJECTS:
    Shattered Lands' SEGOBJEX.GFF with the Loader's own (icons.new_chunks); SEQUEL_TEXT: RESOURCE.GFF's TEXT 1000."""
    from . import ravager
    where = placed(books) if where is None else where
    out: gff.Chunks = {}
    used = {k for keys in where.values() for k in keys} | {k for rules in REPLACED.values() for _, _, k in rules} | set(GIVEN)
    table = ravager.mod_types_table(objects[ravager.TYPES_CHUNK][:ravager.GAME_TYPES * ravager.TYPE_SIZE])
    for key in GEAR:
        if key in used:
            made = sl_objects, sl_palette, stable, item_record(key, objects, sequel_text), table
            out.update(picture_chunks(key, *made))
            if key in ART:  # (a saved game's still has the old object until RavDiceLog._mend_items: never a hole)
                out.update({k: v for k, v in picture_chunks(key, *made, art=False).items() if k not in out})
    # Saves before #496 gave the greater pieces the lesser ones' object numbers: copied there, so such a piece always
    # has an object to draw (no transfer, no lesser ones) until RavDiceLog._mend_items repoints it on load. A
    # real transfer's lesser objects take these numbers over when ravager.objects_fixed combines the files.
    for key in GREATER_CHITINWARD:
        if key in used:
            old = ravitems.own_object(GEAR[key].picture.sl)
            for kind in ravitems.OBJECT_KINDS:
                out[kind, old] = out[kind, picture_object(key)]
    for key in BOOKS:
        if key in used:
            out.update(book_chunks(key, objects))
    for obj, keys in sorted(where.items()):
        rdff = objects.get(("RDFF", obj))
        if rdff is None:
            raise ValueError(f"the sequel has no object {obj}")
        out[("RDFF", obj)] = with_pack_items(rdff, [item_record(k, objects, sequel_text) for k in keys])
    for obj, rules in sorted(REPLACED.items()):
        rdff = out.get(("RDFF", obj), objects.get(("RDFF", obj)))
        if rdff is not None:
            out[("RDFF", obj)] = replaced_items(rdff, rules, objects, sequel_text)
    return out


def from_files(objects: gff.Chunks, sl_dir: str, sequel_dir: str, books: bool = True) -> gff.Chunks:
    """chunks() from the Shattered Lands in SL_DIR and the sequel in SEQUEL_DIR (its RESOURCE.GFF and region
    palettes, for the pictures' colours and the names), the spellbooks with BOOKS."""
    from . import art, ravager, ravtransfer  # (each file's name in either case, Codex's #886)

    def read(path):
        with opened(path) as f:
            return gff.read_gff(f.read())
    sl_objects = read(ravtransfer.game_file(sl_dir, icons.OBJECTS_FILE))
    sl_objects.update(icons.new_chunks(sl_objects))
    gpl = read(ravtransfer.game_file(sl_dir, "GPLDATA.GFF"))
    sl_palette = next(art.palette_colours(v) for k, v in sorted(gpl.items()) if k[0] == "PAL " and len(v) >= 768)
    resources = read(ravtransfer.game_file(sequel_dir, ravager.RESOURCE_FILE))
    regions = ravitems.region_palettes(sequel_dir)
    return chunks(objects, sl_objects, sl_palette, ravitems.stable_colours(resources, regions),
                  resources[("TEXT", 1000)], books=books)
