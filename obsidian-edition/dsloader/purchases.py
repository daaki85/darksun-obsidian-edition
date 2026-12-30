"""What the party buys in a shop, for the combat log (Daaki's card, 2026-12-30): the line beside a sale's.

A click on a merchant's thing takes its price off the party's money and puts the thing on the pointer (Shattered
Lands 8381Fh, Wake of the Ravager 90A7Bh); a click on a cell then puts it down. So while a shop is open every pass looks
at the thing on the pointer and at the money: the money down, and a new thing on the pointer (or, put down before the
Loader looked, one new in the party's packs), is a purchase. What was paid is what the money fell by, so the leader's
CHA, a festival's discount, a merchant's own rate and a stack's count are all in it. Nothing is written to the game."""

import struct
from typing import Dict, List, NamedTuple, Optional, Set, Tuple

from . import covered, game, sell
from .game import GameData, ItemSeen

WAIT = 2.0  # seconds after the money fell in which the thing bought may still turn up


class Bought(NamedTuple):
    items: List[ItemSeen]
    paid: int


def line(bought: Bought) -> str:
    """What the log says of it. Several things bought between two looks have one price between them."""
    who, names = bought.items[0].owner, [i.label for i in bought.items]
    price = f"{bought.paid} ceramic piece{'s' * (bought.paid != 1)}"
    if len(names) == 1:
        return f"{who} buys {names[0]} for {price}"
    return f"{who} buys {len(names)} things for {price}: {', '.join(names)}"


class Purchases:
    def __init__(self):
        self._spent = 0  # (all that was paid since take_spent)
        self.reset()

    def take_spent(self) -> int:
        """What was paid since the last call: a sale in the same moment is hidden by it in the money."""
        spent, self._spent = self._spent, 0
        return spent

    def reset(self) -> None:
        self.purse: Optional[int] = None  # (the party's money at the last look; None: no shop open)
        self._handled: Set[int] = set()   # (items that were on the pointer in this shop: none of them newly bought)
        self._owed: Optional[Tuple[int, float]] = None  # (paid for a thing not seen yet: how much, and when)

    def look(self, gd: GameData, now: float, packs: Optional[Dict[int, ItemSeen]]) -> Optional[Bought]:
        """What was bought since the last look, or None. PACKS: the party's items as last seen, by number; None: not
        looked at yet (empty: a party that carries nothing)."""
        if not sell.shop_in_front(gd):  # (in a talk that takes money and gives a thing, nothing is bought here)
            self.reset()
            return None
        # (the pointer first: the game takes the money before it hands the thing over)
        held, purse = covered.held_item(gd), gd.money()
        before, self.purse = self.purse, purse
        if before is not None and purse > before:
            self._handled.clear()  # (a sale: the merchant may sell that very thing back)
        elif before is not None and purse < before:
            self._spent += before - purse
            self._owed = (before - purse + (self._owed[0] if self._owed else 0), now)
        if self._owed is None:
            if held is not None:
                self._handled.add(held)
            return None
        items = self._new_things(gd, held, packs)
        if items:
            bought = Bought(items, self._owed[0])
            self._owed = None
            self._handled.update(i.index for i in items)
            return bought
        if now - self._owed[1] > WAIT:
            self._owed = None
        return None

    def _new_things(self, gd: GameData, held: Optional[int],
                    packs: Optional[Dict[int, ItemSeen]]) -> List[ItemSeen]:
        member = sell.on_show(gd)
        who = gd.creature_name(member)
        out = [i._replace(member=member, owner=who) for i in gd.party_items()
               if packs is not None and i.index not in packs and i.index not in self._handled and i.index != held]
        if held is not None and held not in self._handled:
            record = gd.item_record(held)
            kind = gd.item_type_record(record)
            out.append(ItemSeen(held, member, who, None, gd.item_label(record, kind),
                                struct.unpack_from("<H", record, game.ITEM_TYPE)[0], record, kind))
        return out
