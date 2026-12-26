"""Magic weapons and gear that give light, each as far as a torch or a lantern (Daaki's picks, 2026-12-24).

Those that burn, as the flame tongue lights "as brightly as a torch" (Dungeon Master's Guide p. 185): a torch's from a
weapon that sets fire to what it hits, in a hand or readied to throw (Shattered Lands' Dark Flame, the Searing Blade,
the Chatkcha +1 of each game), and from the blade of the Flame Blade or Magma Blade spell while it lasts; a lantern's
from Wake of the Ravager's Fire Ruby at the neck, which the game's own story has shining "with a brilliant ruddy light".
And two that shine in the Eternal Light Coin's blue-white: Shattered Lands' ring Light of Dawn on a finger, in both
games, as far as a lantern, and Wake's Crystal Sword in the hand, as far as a torch.

Put away, each is dark (nighttint.carriers and bearers, stealth.carried_light). They are ordinary lights: magical
darkness puts them out. The kinds are worldlights' (dos/light_sizes.inc). Moonlight's is moonlight.py's.
"""

import struct
from typing import Optional, Tuple

from . import game, sizes, worldlights

TORCH, LANTERN = 1, 2  # (worldlights' kinds)
READIED = (*game.WEAPON_HANDS, game.MISSILE_SLOT)
NECK = game.EQUIP_SLOTS.index("neck")
# An item's power is its spell's number and one (game.item_power): Burning Hands, Focus Heat and Produce Fire
SL_FIRE, RAV_FIRE = frozenset((2, 117, 121)), frozenset((2, 175, 181))
SL_BLADES, RAV_BLADES = frozenset((29,)), frozenset((sizes.RAV_FLAME_TYPE, 69))  # (item types: Flame Blade; and Magma)
LIGHT_OF_DAWN = 30008  # (Shattered Lands' object; in the sequel, the Loader's own of it)
CRYSTAL_SWORD = 35  # (the sequel's item type, of that sword alone)
FIRE_RUBY = 30001  # (the sequel's object)
DICE = slice(0x0C, 0x0E)  # (an item type's: a weapon has both, not a shield, a wand or a scroll)


def light(item: bytes, typ: Optional[bytes], sequel: bool) -> Optional[Tuple[int, str]]:
    """The (kind, name) of the light ITEM gives where it is worn or wielded, None for none. TYP: its type's record."""
    slot = item[game.ITEM_SLOT]
    if sequel and slot == NECK and struct.unpack_from("<h", item)[0] == -FIRE_RUBY:
        return LANTERN, "Fire Ruby"
    if slot in game.FINGERS and is_light_of_dawn(-struct.unpack_from("<h", item)[0], sequel):
        return worldlights.COOL_LANTERN, "Light of Dawn"
    if slot not in READIED:
        return None
    kind, = struct.unpack_from("<H", item, game.ITEM_TYPE)
    if sequel and kind == CRYSTAL_SWORD:
        return worldlights.COOL_TORCH, "Crystal Sword"
    if kind in (RAV_BLADES if sequel else SL_BLADES):
        return TORCH, "fire blade"
    if game.item_power(item) in (RAV_FIRE if sequel else SL_FIRE) and typ and all(typ[DICE]):
        return TORCH, "fire weapon"
    return None


def shed(gd, creature: int, sequel: bool) -> Optional[Tuple[int, str]]:
    """The widest such light of CREATURE's (light's), of two as wide the blue-white one, None for none."""
    reach = worldlights.reach()
    found = (light(item, typ, sequel) for _, item, typ in gd._worn(creature))
    return max(filter(None, found), key=lambda one: (reach[one[0]], one[0]), default=None)


def is_light_of_dawn(obj: int, sequel: bool) -> bool:
    """Whether object OBJ is the ring: in the sequel the Loader's own of it, or the one for a ring that a map renamed."""
    from . import ravitems
    return ravitems.plain(obj) == ravitems.own_object(LIGHT_OF_DAWN) if sequel else obj == LIGHT_OF_DAWN
