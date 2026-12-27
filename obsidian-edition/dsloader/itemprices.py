"""Item prices out of line with the books or with the same item elsewhere, set right in both games.

The games price their bone and obsidian weapons on a scale of their own: 3 ceramic pieces for each gold piece of the
Player's Handbook's price in bone, 5 in stone and obsidian (a long sword, 15 gp, is 45 and 75), with metal at about a
third of the book. Armour is the Dark Sun rules' 1% of the book (a suit of scale 120). PRICES lists what stood off
that scale, or cost something else in another place (Daaki's choice, 2026-12-27: "Raise the low, cut the high").

Each table is {(item type, plus): {the price before: the price now}}, so that an item at any other price (a magic one
that shares its type and plus) is left as it is. The games' files have them mended as the copy is made
(repriced_chunks), and a save's as it is played (worldgear.mend_items, ravgear.mended).
"""

import struct
from typing import Callable, Dict, Optional, Tuple

from . import dataitems, game, greyscale, icons

Prices = Dict[Tuple[int, int], Dict[int, int]]

VALUE = 0x06  # an item record's price, in both games
PLAIN_CLOAK, KOEATLS_CLOAK, KOEATLS_PRICE = 65, 0x98, 100  # (its type, its name's entry, the game's own price)
SCROLL_TYPE = 96

SL_PRICES: Prices = {
    (game.CAHULAKS_TYPE, 0): {1: 12, 10: 12},  # bone (the 1995 boxed set's, p. 187)
    (33, 0): {1: 10},  # stone dagger
    (17, 0): {2: 10},  # obsidian dagger (a new character's)
    (game.BONE_DAGGER_TYPE, 0): {2: 6},
    (game.BONE_SHORT_SWORD_TYPE, 0): {10: 30},
    (game.OBSIDIAN_SHORT_SWORD_TYPE, 0): {20: 50},
    (game.BONE_AXE_TYPE, 0): {8: 15},
    (game.OBSIDIAN_AXE_TYPE, 0): {15: 25},
    (20, 0): {8: 24},  # bone mace (a new character's)
    (46, 0): {15: 40},  # obsidian mace
    (icons.PICK_TYPE, 0): {8: 35},  # stone pick (a new character's)
    (19, 0): {7: 30},  # bone polearm
    (game.BONE_GREAT_AXE_TYPE, 0): {12: 30},
    (game.OBSIDIAN_GREAT_AXE_TYPE, 0): {25: 50},
    (game.BONE_GREAT_SWORD_TYPE, 0): {100: 150},
    (game.TWOHAND_SWORD_TYPE, 0): {150: 250},  # obsidian
    (game.METAL_TWOHAND_SWORD_TYPE, 0): {500: 1650},
    (16, 0): {100: 10, 120: 12},  # wooden shield (and a fifth more, from Draj's smith at his dearer prices)
    (game.DARTS_TYPE, 0): {20: 1},
    (SCROLL_TYPE, 0): {400: 12000},  # Stoneskin: 3,000 a spell level, as every other scroll
}


def _mod(sl_type: int) -> int:
    from . import ravgear
    return ravgear._mod(sl_type)


def _sequel_prices() -> Prices:
    """Wake of the Ravager's. The mod's own types have Shattered Lands' prices, for its items are both games'."""
    out: Prices = {(_mod(kind), plus): dict(prices) for (kind, plus), prices in SL_PRICES.items() if kind >= game.GAME_TYPES}
    out.update({
        (24, 0): {1: 12, 10: 12},  # bone cahulaks
        (72, 0): {2: 10},  # obsidian dagger
        (67, 0): {8: 24},  # bone mace
        (74, 0): {15: 40},  # obsidian mace
        (79, 0): {8: 35},  # stone pick (one brought from Shattered Lands)
        (80, 0): {7: 30},  # bone polearm
        (48, 0): {15: 25},  # obsidian axe
        (51, 0): {500: 50, 25: 50},  # obsidian great axe
        (101, 0): {1500: 250, 150: 250},  # obsidian two-handed sword
        (34, 0): {250: 24},  # scale: the chest
        (5, 0): {200: 48},  # ... and the legs (the arms are 48)
        (92, 0): {100: 10, 120: 12},  # wooden shield
        (6, 0): {20: 1},  # arrows
        (38, 0): {20: 1},  # darts
        (99, 2): {8000: 45000},  # Metal Dagger +2: as the Axe +2 (the +1 is 20,000)
        (25, 1): {250: 1800},  # Chatkcha +1: Shattered Lands'
    })
    return out


SEQUEL_PRICES: Prices = _sequel_prices()


def sl_price(rec: bytes) -> Optional[int]:
    """The price Shattered Lands' item record REC should have, if not the one it has. By that game's own offsets: the
    party transfer asks with the sequel's layout attached too."""
    if len(rec) < greyscale.SL_ITEM_SIZE:
        return None
    kind, = struct.unpack_from("<H", rec, greyscale.SL_ITEM_TYPE)
    value, = struct.unpack_from("<H", rec, VALUE)
    plus = rec[greyscale.SL_ITEM_PLUS]
    if is_koeatls_cloak(rec):  # (stealth.reprice took it for a plain cloak up to 3.0.0)
        return KOEATLS_PRICE if value != KOEATLS_PRICE else None
    if kind == icons.PICK_TYPE and -struct.unpack_from("<h", rec)[0] == icons.BROKEN_WEAPON:
        return None  # (a pick of before 2.21.7: Kurzak's script tells it from a broken weapon by its price)
    return SL_PRICES.get((kind, plus), {}).get(value)


def is_koeatls_cloak(rec: bytes) -> bool:
    """Whether Shattered Lands' item record REC is Koeatl's Cloak: plain by its type, plus and price, but no plain one."""
    return struct.unpack_from("<H", rec, greyscale.SL_ITEM_TYPE)[0] == PLAIN_CLOAK \
        and struct.unpack_from("<H", rec, SL_NAME)[0] == KOEATLS_CLOAK


SL_NAME = 0x12  # (the name's entry in Shattered Lands' item record)


def sequel_price(item: bytes) -> Optional[int]:
    """The price the sequel's ITEM should have, if not the one it has."""
    from . import ravgear, ravitems
    kind, = struct.unpack_from("<H", item, ravitems.ITEM_TYPE)
    plus, = struct.unpack_from("b", item, ravgear.ITEM_PLUS)
    return SEQUEL_PRICES.get((kind, plus), {}).get(struct.unpack_from("<H", item, VALUE)[0])


def repriced(rec: bytes, price: int) -> bytes:
    """Item record REC at PRICE."""
    out = bytearray(rec)
    struct.pack_into("<H", out, VALUE, price)
    return bytes(out)


def repriced_chunks(chunks, out: Dict[Tuple[str, int], bytes],
                    price: Callable[[bytes], Optional[int]] = sl_price) -> Dict[Tuple[str, int], bytes]:
    """The objects of CHUNKS (OUT's copy where it has one) that hold an item PRICE has another price for, at it."""
    changed: Dict[Tuple[str, int], bytes] = {}
    for key in {k for k in (*chunks, *out) if k[0] == "RDFF"}:
        rdff = out.get(key, chunks.get(key))
        try:
            recs, end = dataitems.records(rdff)
        except (ValueError, struct.error):
            continue
        new = []
        for r in recs:
            now = price(r.data) if r.kind == dataitems.ITEM else None
            new.append(r if now is None else r._replace(data=repriced(r.data, now)))
        if new != list(recs):
            changed[key] = dataitems.chunk(new, end)
    return changed
