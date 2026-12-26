"""Moonlight, the high templar's sword (areas/sl/draj-pyramid.json): the owner's, 2026-12-23. Tectuktitlay, the
Master of the Two Moons, empowered it: +2 by day and +4 at night (stealth.night's hours, 18:00 to 06:00) to hit and
damage, and at night a second damage die, so 1d8+2 and 2d8+4, or 1d12+2 and 2d12+4 against the large. It sheds the
Eternal Light Coin's light in the hand of whoever wields it (nighttint.continual, stealth.carried_light).

It is an item type of its own (game.MOONLIGHT_TYPE, npcitems.TYPES; the sequel's ravager.MOONLIGHT_OWN), so the hour's
plus goes into its item records and the hour's dice into its type's record as the game runs, and the game's own item
box, rolls and the combat log all have them. The helpers know the type as a long sword (KIND_OF_TYPE) and roll as
many dice against the large as its record says (MOON_SWORD in SIZE_DICE and SL_CHANGE).
"""

import struct

from . import game, itemgate, ravager, stealth

DAY, NIGHT = (2, 1), (4, 2)  # (its plus, how many dice)
TYPE_DICE = 0x0D  # (in an item type's record; the sequel's is 4 bytes nearer its start: ravager.wotr_type)


def type_number(sequel: bool) -> int:
    return ravager.MOONLIGHT_OWN if sequel else game.MOONLIGHT_TYPE


def is_one(item: bytes, sequel: bool) -> bool:
    """Whether item record ITEM is Moonlight."""
    return len(item) >= game.ITEM_SIZE and struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == type_number(sequel)


def wielded(item: bytes, sequel: bool) -> bool:
    """... and in its owner's hand."""
    return is_one(item, sequel) and item[game.ITEM_SLOT] in game.WEAPON_HANDS


class Hours:
    """Keeps every Moonlight in the game at the hour's plus and dice."""

    def __init__(self, sequel: bool = False):
        self.sequel = sequel

    def ranges(self, gd):
        """What a pass may write: (address, size) of the type's dice, then of the item table. (The sequel's own
        records, 16 bytes each: only a read of them comes in Shattered Lands' layout, ravlog.ReadOnlyGuest.)"""
        types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
        at = (type_number(True) * ravager.TYPE_SIZE + TYPE_DICE - 4 if self.sequel
              else type_number(False) * game.ITEM_TYPE_SIZE + TYPE_DICE)
        items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
        return [(types + at, 1), (items, itemgate.ITEM_RECORDS * game.ITEM_SIZE)]

    def update(self, gd) -> None:
        plus, dice = NIGHT if stealth.night(gd) else DAY
        (dice_at, _), (items, size) = self.ranges(gd)
        record = gd.item_type_record(struct.pack("<H", type_number(self.sequel)).rjust(game.ITEM_TYPE + 2, b"\0"))
        if record[TYPE_DICE] == DAY[1] + NIGHT[1] - dice:  # (the other hour's: never another table's byte)
            gd.guest.write(dice_at, bytes([dice]))

        def stale(table):
            for at in range(0, len(table) - game.ITEM_SIZE + 1, game.ITEM_SIZE):
                item = table[at:at + game.ITEM_SIZE]
                if is_one(item, self.sequel) and item[game.ITEM_PLUS] != plus:
                    yield at

        if next(stale(gd.guest.read(items, size)), None) is None:
            return
        itemgate.hold(gd)  # (no record changes hands between the read and the write; the pass's step lets go)
        for at in list(stale(gd.guest.read(items, size))):
            gd.guest.write(items + at + game.ITEM_PLUS, bytes([plus]))
