"""Selling a party member's plain gear in one go (the user's ask, 2026-11-11, after looting: S).

On a shop's screen, S offers for everything plain in the backpack of the party member on show: a
weapon (melee, missile or thrown), armour, a shield, or anything worn (a cloak, boots, a belt, a
helm), with no plus and no magical power. What is worn or held is never sold, nor ammunition or
anything of metal (the user's choices), anything magic, keys, scrolls, food, water, gems, what the
shop won't buy (a price of 9999), or a thing with a name of its own (special: the Chitinward, which has no
plus; the user's report, 2026-12-30).

DSCLOG's SELL_KEY counts the key (SELL_SEQ, header +1852) with the member on show (SELL_MEMBER, +1854:
the game's 3931h:25Bh) and the merchant (+1856, DS:179Ch), and lets it on to the shop, which stays open
(the user's ask, 2026-12-06: S shut it before). The dice log answers in SELL_BOX (the tail's, right
after SAVE_TEXT: box_at) with the total the shop would pay (offer: "I'll give you 95$"), or words for
nothing to sell; DSCLOG's SELL_ASK puts it on the box a shop asks with when an item is sold (TAKE IT,
LEAVE IT). TAKE IT: sell() sells it all, each thing paid for as the game's shop pays (83CCAh on): its
price (+06h), times its count (+02h) when its type stacks (the type's +0Fh bit 2), 60% of the price
with Shops as in AD&D (prices.sell_price, DSCLOG's SELL_PRICE), added to the party's money; and freed,
as the game frees what it buys (ring.unlink). SB_DONE then says so, and the shop's screen is drawn
again. The dice log says what went and for how much, with the purse's sound."""

import struct
from typing import Dict, List, Optional, Tuple

from . import game, guestmem, lightart, pickpocket, prices, restrict, ring, shines
from .game import GameData

TSR_SELL_SEQ, TSR_SELL_MEMBER, TSR_SELL_MERCHANT, TSR_SHOP_AT = 1852, 1854, 1856, 1858  # (DSCLOG's header)
TSR_TAIL_SEG, TSR_SAVE_OFF = 1834, 1888  # (... the tail's segment and SAVE_TEXT's offset in it)
SAVE_TEXT_BYTES = 64 + 48  # (SAVE_TEXT: SAVE_FILE and SAVE_NAME; SELL_BOX right after it)
SB_OFFER, SB_KIND, SB_TAKE, SB_DONE, SB_TEXT = 0, 2, 4, 6, 8  # (SELL_BOX's words, then its text)
SB_TEXT_LEN = 24  # (with its NUL)
OFFER, NOTHING = 1, 0  # (SB_KIND)
OFFER_TEXT = "I'll give you {}$"  # (the game's own offer for an item sold, DS:2F1Ah)
NOTHING_TEXT = "NO PLAIN GEAR TO SELL"  # (where the game says SOLD!)
# DS offsets, rebound by ravlog.rav_items. The shop board is WIND 13500 in both games.
SHOP_FLAG, FLAG_SIZE, WINDOWS, MERCHANT = 0x11B2, 2, 0xA12F, 0x179C
NOT_FOR_SALE = 9999
STACKS = 0x02  # (a type's +0Fh: a stack, its count at the item's +02h)
COUNT = 0x02
VALUE = 0x06
GEAR = restrict.MELEE | restrict.MISSILE | restrict.SHIELD | restrict.THROWN
WORN_AT = 0x09
AMMUNITION = 11  # (a type's worn place, +09h: the quiver's; arrows, bolts, sling stones: never sold, the user's choice)


SHOP_WINDOW = 13500  # (the shop screen's window, both games)


def shop_open(gd: GameData) -> bool:
    """A shop has the floor, whether its own window or its question about a thing on the pointer is on top."""
    return int.from_bytes(gd.guest.read(gd.ds * 16 + SHOP_FLAG, FLAG_SIZE), "little") == 1


ON_SHOW = (0x3931, 0x25B)  # the party member whose pack a shop shows, a word: its segment from the load segment, its place there


def on_show(gd: GameData) -> int:
    """The party member whose pack the shop's screen shows."""
    member, = struct.unpack("<H", gd.guest.read((gd.load_seg + ON_SHOW[0]) * 16 + ON_SHOW[1], 2))
    return member if member < game.PARTY_SIZE else 0


# The merchant's own rate on what the party sells, a word the shop's script sets (Wake of the Ravager alone, 915B8h: its segment
# from the load segment and its place there): Tyr's stalls pay 90%, -110.
SELL_RATE: Optional[Tuple[int, int]] = None


def merchant_pays(gd: GameData, value: int) -> int:
    """What an item sold at VALUE brings at this merchant's rate, as the game works it out."""
    if SELL_RATE is None:
        return value
    seg, off = SELL_RATE
    rate, = struct.unpack("<h", gd.guest.read((gd.load_seg + seg) * 16 + off, 2))
    if rate == 0:
        return value
    if -100 <= rate <= 100:
        return max(1, value + abs(rate))  # (either sign adds: the game's own)
    return max(1, value * (rate if rate > 0 else 200 + rate) // 100)


def shop_in_front(gd: GameData) -> bool:
    """The shop's screen itself is up, with nothing over it (SHOP_FLAG is 1 in a talk too)."""
    if not shop_open(gd):
        return False
    count, off, seg = struct.unpack("<HHH", gd.guest.read(gd.ds * 16 + WINDOWS - 2, 6))
    return bool(count and seg) and gd.guest.read(seg * 16 + off + 8, 2) == struct.pack("<H", SHOP_WINDOW)


def pending(gd: GameData, hdr: int, seq: int, member: int) -> bool:
    """Only while this shop still has the floor and its helper is waiting for this S.

    SHOP_AT is cleared by the key and rearmed when the loop resumes. A stale
    TAKE IT must never move gear, even if the Loader was busy until another visit.
    """
    read, base = gd.guest.read, gd.ds * 16
    if not shop_in_front(gd):
        return False
    merchant, = struct.unpack("<H", read(base + MERCHANT, 2))
    return struct.unpack("<4H", read(hdr + TSR_SELL_SEQ, 8)) == (seq, member, merchant, 0)


def box_at(gd: GameData, tsr_hdr: int, save_off: int = TSR_SAVE_OFF) -> int:
    """SELL_BOX's address: the helper's tail, right after SAVE_TEXT (its offset at the header's SAVE_OFF:
    DSCLOG's +1888, DSCLOG2's +1914)."""
    seg, = struct.unpack("<H", gd.guest.read(tsr_hdr + TSR_TAIL_SEG, 2))
    off, = struct.unpack("<H", gd.guest.read(tsr_hdr + save_off, 2))
    return seg * 16 + off + SAVE_TEXT_BYTES


# Script 85 tests for ring 1510. The necklace in 15 and the ring in 124 and 180 are gifts.
QUEST_OBJECTS = frozenset({1093, 1094, 1381, 1382, 1510, 1605, 30035, 30039, 30050,
                           30101, 30102, 30107, 30108, 30109})


# Special things whose records have neither a plus nor a power, beside those with a story (shines.story): Koeatl's Cloak,
# the Serpent Ring, Seeker and Dapartea's Helm, and the lights that magic keeps lit. Shattered Lands' objects.
SPECIAL_OBJECTS = frozenset({1600, 1602, 1604, 1606, lightart.COIN, lightart.LIGHT_LANTERN, lightart.DARK_LANTERN})
SPECIAL_NAMES = frozenset({"fine bow"})  # (the Spellarcher's: the champion's has a plain bow's object)
SEQUEL = False  # (True in Wake of the Ravager: ravlog.rav_items)


def special(obj: int) -> bool:
    """Object OBJ (of the game that runs) is a thing with a name of its own, whatever its plus and power."""
    if shines.has_story(obj, SEQUEL):
        return True
    if not SEQUEL:
        return obj in SPECIAL_OBJECTS
    from . import ravitems
    return ravitems.plain(obj) in {ravitems.own_object(ours) for ours in SPECIAL_OBJECTS}


def plain_gear(gd: GameData, rec: bytes) -> bool:
    """Gear (a weapon, armour, a shield, anything worn; not ammunition or metal) with no plus and no power,
    that the shop would buy; not a key, a quest object or a special thing."""
    obj = -struct.unpack_from("<h", rec)[0]
    if obj in QUEST_OBJECTS or special(obj):
        return False
    if struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] >= game.NO_ITEM:
        return False
    typ = gd.item_type_record(rec)
    if len(typ) < game.ITEM_TYPE_SIZE:
        return False
    if typ[WORN_AT] == AMMUNITION or restrict.material(typ) == restrict.METAL:
        return False  # (ammunition, and metal, rare and dear on Athas: kept, the user's choices)
    gear = typ[restrict.TYPE_FLAGS] & GEAR or typ[restrict.TYPE_KIND_FLAGS] & restrict.ARMOUR or typ[WORN_AT]
    plus = struct.unpack_from("b", rec, game.ITEM_PLUS)[0]
    value = struct.unpack_from("<H", rec, VALUE)[0]
    name = gd.item_name(struct.unpack_from("<H", rec, game.ITEM_NAME)[0]).lower()
    return bool(gear) and plus == 0 and game.item_power(rec) == 0 and 0 < value < NOT_FOR_SALE \
        and "key" not in name and name not in SPECIAL_NAMES


def price(gd: GameData, rec: bytes) -> int:
    """What the shop pays for REC, as DSCLOG's SELL_PRICE works it out (Shops as in AD&D: 60%), at the merchant's rate."""
    value = merchant_pays(gd, prices.sell_price(struct.unpack_from("<H", rec, VALUE)[0]))
    typ = gd.item_type_record(rec)
    if len(typ) > restrict.TYPE_KIND_FLAGS and typ[restrict.TYPE_KIND_FLAGS] & STACKS:
        value *= struct.unpack_from("<H", rec, COUNT)[0]  # (as stored, as the game's 83D6Bh)
    return value


def goods(gd: GameData, member: int) -> List[Tuple[int, bytes]]:
    """Party member MEMBER's plain gear in its backpack: (item number, record) each."""
    if not 0 <= member < game.PARTY_SIZE:
        return []
    it = ring.held(gd)  # (the game busy with its lists: ItemsBusy, in a later pass; read once held)
    thing, = struct.unpack_from("<h", gd.creature(member), pickpocket.PACK_LIST)
    return [(i, rec) for i, rec in it.chain(thing, inside=False)
            if rec[game.ITEM_SLOT] in pickpocket.BACKPACK and plain_gear(gd, rec)]


def offer(gd: GameData, member: int) -> Tuple[int, str]:
    """What the shop offers for MEMBER's plain gear: (SB_KIND, the box's words)."""
    total = sum(price(gd, rec) for _, rec in goods(gd, member))
    if not total:
        return NOTHING, NOTHING_TEXT
    return OFFER, OFFER_TEXT.format(total)


def write_offer(gd: GameData, box: int, seq: int, kind: int, text: str) -> None:
    """The offer for S number SEQ in SELL_BOX at BOX: its kind and words, then SB_OFFER (DSCLOG waits on it)."""
    words = text.encode("ascii", "replace")[:SB_TEXT_LEN - 1] + b"\0"
    gd.guest.write(box + SB_TEXT, words)
    gd.guest.write(box + SB_KIND, struct.pack("<H", kind))
    gd.guest.write(box + SB_OFFER, struct.pack("<H", seq))


def sell(gd: GameData, member: int) -> Tuple[List[str], int]:
    """Party member MEMBER's plain gear in its backpack sold: the dice log's lines and the money."""
    if not 0 <= member < game.PARTY_SIZE:
        return [], 0
    goods_now = goods(gd, member)
    if not goods_now:
        return [f"{gd.creature_name(member)} has no plain gear in the backpack to sell."], 0
    sold: Dict[str, List[int]] = {}  # name: [how many, paid]
    total = 0
    for item, rec in goods_now:
        paid = price(gd, rec)
        name = gd.item_label(rec, gd.item_type_record(rec))
        # each item paid for before it leaves, and every write put back if one is refused: a failed
        # write never leaves a thing gone unpaid (ChatGPT's review, 2026-11-11), nor half unlinked (#1142)
        with guestmem.undone_on_error(gd.guest):
            gd.add_money(paid)
            gone = ring.unlink(gd, ring.Items(gd), item, f"sold: {name}", empty=True)
        if not gone:
            gd.add_money(-paid)
            continue
        entry = sold.setdefault(name, [0, 0])
        entry[0] += 1
        entry[1] += paid
        total += paid
    who, count = gd.creature_name(member), sum(n for n, _ in sold.values())
    listed = ", ".join(f"{name} x{n} {paid}" if n > 1 else f"{name} {paid}" for name, (n, paid) in sold.items())
    return [f"{who} sells {count} things for {total} ceramic pieces: {listed}"], total
