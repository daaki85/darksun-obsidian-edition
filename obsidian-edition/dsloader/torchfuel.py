"""A torch's remaining game minutes travel with the item, in its charges byte."""

import struct

from . import game, lightart, lightslot, ring

CHARGES = 0x0E
MINUTES = 60


def fresh(record: bytes) -> bytes:
    item = bytearray(record)
    item[CHARGES] = MINUTES
    return bytes(item)


def burn(gd, picture: int, minutes: int):
    """Burn only equipped torches. Read their ownership again with the item gate held."""
    def torches():
        for member in range(game.PARTY_SIZE):
            for index, item, _ in gd._worn(member):
                if (0 <= index < ring.ITEM_RECORDS and item[game.ITEM_SLOT] in lightslot.SLOTS[lightart.TORCH] and item[CHARGES]
                        and struct.unpack_from("<h", item)[0] == -picture):
                    yield member, index, item[CHARGES]

    if next(torches(), None) is None:
        return []
    it = ring.held(gd)
    lines = []
    for member, index, fuel in list(torches()):
        left = max(0, fuel - minutes)
        if not left:
            if ring.unlink(gd, it, index, "burnt-out torch", empty=True):
                lines.append(f"{gd.creature_name(member)}'s torch burns out.")
        else:
            gd.guest.write(it.items + index * game.ITEM_SIZE + CHARGES, bytes([left]))
    return lines


def relight(gd, picture: int):
    """Refill surviving party torches across the worn, weapon and backpack lists."""
    def spent():
        for member in range(game.PARTY_SIZE):
            for index, item, _ in gd._worn(member):
                if (0 <= index < ring.ITEM_RECORDS and 0 < item[CHARGES] < MINUTES
                        and struct.unpack_from("<h", item)[0] == -picture):
                    yield index

    if next(spent(), None) is None:
        return []
    items = ring.held(gd)
    changed = False
    for index in spent():
        gd.guest.write(items.items + index * game.ITEM_SIZE + CHARGES, bytes([MINUTES]))
        changed = True
    return ["The party's torches are relit at the fire."] if changed else []
