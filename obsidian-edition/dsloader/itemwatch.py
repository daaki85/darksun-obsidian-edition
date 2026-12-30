"""Items that go missing (itemwatch.py): the party's items watched, and a report written when
one is gone from the whole party, like the crash reports, so a disappearance can be looked
into afterwards (an Inix Hide armour once vanished with nothing to show why).

The watch takes a snapshot of every party member's items each second (GameData.party_items:
the item's number in the game's item table, who has it and where). An item whose number is
in no member's list for GONE_WAIT seconds is gone from the party. The report says what the
Loader can tell about where it went: the item's record now (the same item outside the party,
as when it was dropped, sold, given or stolen; or a record freed or reused, as when it was
destroyed, used up or discarded by the game), the owner's items before and after, the whole
party's, the game's time, region and fight state, the switches, and the dice log's and the
dialogue's last lines. It is saved as crash-logs/item-YYYY-MM-DD-HHMMSS.txt and the dice log
says so. An item that comes back within GONE_WAIT (moved between screens) is not news; nor is
one that turns up with another member (handed over), under its own number or, as the game may
move it, under another (the same item, a new number, within the wait: ARRIVED).

Only a loss with nothing ordinary to show for it is written as a report; the rest pass in
silence but a sale, which gives its price: an item that
still exists outside the party (dropped, put in a chest, given, sold or stolen), one that is used
up or taken by a script (fruit and quest items, arrows, scrolls, a wand's last charge), one a spell made (Shillelagh,
the spell's Flame Blade, Spiritual Hammer), one sold (the party's money went up), and a weapon
that broke (a Broken Weapon came in its place). A change of area renumbers every item at once:
the old items are matched with the new (BULK_MATCH), and one with no match is news. A game
loaded (the game's clock gone back, or on further than play takes it with the party somewhere
else, or too few items matched) starts the watch afresh; a rest, the clock on hours with the
party where it was, doesn't: what goes as the party rests is news.
"""

import collections
import struct
import time
from typing import Deque, Dict, List, NamedTuple, Optional, Tuple

from . import game as game_mod, purchases, restrict, sell
from .game import ItemSeen

# GPL 8 drops this object on the ground. It may be picked up long after
# the search, by someone else. No such object in Wake (ravlog.rav_items).
HAY_GEM = struct.pack("<h", -1500)
CHECK_INTERVAL = 1.0   # seconds between snapshots
GONE_WAIT = 2.0        # seconds an item must be missing before it counts as gone
JOINED_KEEP = 3.0      # seconds after someone joins in which what they turn up with is their own
# A game loaded with the same party, from later on: the clock moved on past what play does in a
# second (game seconds) with the party not where it was (a rest jumps hours too, but leaves the
# party in its place: the watch goes on through it)
CLOCK_JUMP = 600
ARRIVED_KEEP = 10.0    # seconds an item new to the party is kept in mind, to match a hand-over (the
                       # Loader busy, the vanish may be confirmed well after the item reappeared)
MOST_GONE = 3          # (at least this many, and over half the party's items)
# Most items under new numbers at once is an area change (the game gives the party's items new
# records in the next area's table: every one renumbered) or a game loaded. Once the new set
# holds still (the same numbers at two looks), the old items are matched with the new by who
# has them, where and what they are: at least this share matched, an area change, and an item
# with no match is news; fewer, a game loaded. Not settled in BULK_WAIT seconds: a load too.
BULK_MATCH, BULK_WAIT = 0.5, 30.0
DICE_LINES, TALK_LINES = 300, 80   # context kept for the report, as the crash report keeps it
# item types whose going is ordinary: fruit and quest items (60, 61, 87, 104), arrows (62),
# scrolls (96), psionic scrolls (99), grain (110) and the wands (70 to 73), used up or taken by
# scripts (which free the item's record, as Detonate and acid do); and the items spells make,
# Shillelagh (28), Flame Blade (29) and Spiritual Hammer (30), gone when the spell ends
USED_UP = frozenset((60, 61, 62, 70, 71, 72, 73, 87, 96, 99, 104, 110))
SPELL_MADE = frozenset((28, 29, 30))
BROKEN = frozenset((93, 107))  # (a Broken Weapon: the game's, in place of one that broke)


class PutDown(NamedTuple):
    """An item that left the party whole, so that it is no gift when it comes back."""
    was: ItemSeen
    region: Optional[int]  # the area it was left in
    stay: int              # (the party's stay there: the next area change gives every item another number)
    stands: bool           # its record seen whole outside the party (False: it went with a member who left)
    in_shop: bool = False  # (taken onto the pointer in a shop: SELL pays for it whenever the player says so)


class ItemWatch:
    def __init__(self, folder: Optional[str] = None):
        self.folder = folder              # where reports go (None: the crash-logs folder)
        self._looted = set()
        self._seen: Dict[int, ItemSeen] = {}
        self._missing: Dict[Tuple, Tuple[ItemSeen, float]] = {}
        self._next = 0.0
        self._clock: Optional[int] = None  # (the game's clock at the last look)
        self._place: Optional[tuple] = None  # (the region and the party's leader's spot at the last look)
        self._money: Optional[int] = None  # (the party's money at the last look)
        self._gains: List[Tuple[float, int]] = []  # (each rise in the party's money: when, by how much)
        self._purchases = purchases.Purchases()
        self._s_sold = False              # (S sold what goes next: its own line names it all)
        self._quiet_until = 0.0           # (... till when)
        self._broke_at: Dict[int, float] = {}  # (member: when a Broken Weapon last came to them)
        self._arrived: Dict[Tuple[int, ...], List[float]] = {}  # (items new to the party, by kind: when each came)
        self._put_down: Dict[Tuple[int, ...], List[PutDown]] = {}  # (items that left the party whole, by kind)
        self._region: Optional[int] = None  # (the area at the last look)
        self._stay = 0                    # (goes up at each change of area)
        self._members: Dict[Tuple[int, str], float] = {}  # (the party's people, and when each was first seen)
        self._bulk: Optional[Tuple[Dict[int, ItemSeen], float]] = None  # (the items before most were renumbered, and when)
        self._bulk_last: Optional[frozenset] = None  # (the numbers at the last look meanwhile)
        self._started = False             # (a first look made since the last reset)
        self.dice: Deque[str] = collections.deque(maxlen=DICE_LINES)
        self.talk: Deque[str] = collections.deque(maxlen=TALK_LINES)
        self.reports: List[str] = []      # the paths written (tests read them)

    def reset(self) -> None:
        """Forget everything (a game was loaded: the party's items are a new set)."""
        self._looted.clear()
        self._seen.clear()
        self._missing.clear()
        self._clock = self._money = self._place = None
        self._gains.clear()
        self._broke_at.clear()
        self._arrived.clear()
        self._put_down.clear()
        self._region = None
        self._members.clear()
        self._bulk = self._bulk_last = None
        self._started = False
        self._purchases = purchases.Purchases()

    def bought(self, data, now: float) -> List[str]:
        """Every pass, before check: the line for what the party has just bought in a shop, if anything."""
        # (no packs is not the same as packs not looked at yet: a party may carry nothing)
        known = self._seen or (self._started and self._bulk is None)
        got = self._purchases.look(data, now, self._seen if known else None)
        if got is None:
            return []
        for item in got.items:  # (theirs, though still on the pointer: no gift once put down, and SELL may take it)
            self._left_behind(item, stands=True, in_shop=True)
        return [purchases.line(got)]

    def looted(self, index: int, member: int, record: bytes) -> None:
        """T already announced this arrival. A recent talk can still be in the gift window."""
        self._looted.add((index, member, _same(record)))

    def sales_told(self) -> None:
        """S sold gear, and its own line says what for how much."""
        self._s_sold = True

    def _sale(self, was: ItemSeen, gains: set, now: float, data) -> List[str]:
        """The line for one thing sold in a shop (the money went up by what it pays), or none."""
        paid = gains & sale_prices(was.record, was.kind, data)
        if not paid or now < self._quiet_until:
            return []
        return [f"{was.owner} sells {was.label} for {max(paid)} ceramic piece{'s' * (max(paid) != 1)}"]

    def _late_sale(self, current: Dict[int, ItemSeen], gain: int, now: float, data) -> List[str]:
        """The line for a thing held on the pointer in a shop for longer than GONE_WAIT, then sold with SELL for GAIN
        (#1916), or none."""
        for downs in self._put_down.values():
            for down in reversed(downs):
                if down.in_shop and down.stay == self._stay and down.was.index not in current and \
                        gain in sale_prices(down.was.record, down.was.kind, data):
                    downs.remove(down)
                    return self._sale(down.was, {gain}, now, data)
        return []

    def remember(self, lines: List[str]) -> None:
        self.dice.extend(lines)

    def remember_talk(self, entries) -> None:
        for e in entries:
            for line in (e.text, *e.replies, e.chosen and "You chose: " + e.chosen):
                if line:
                    self.talk.append(line)

    def check(self, data, now: float, settings: Optional[dict] = None, *, talking: bool = False) -> List[str]:
        """Report unexplained losses and name items received during a talk or search."""
        if now < self._next:
            return []
        self._next = now + CHECK_INTERVAL
        try:
            items = data.party_items()
        except Exception:                 # (a half-loaded game: try again next time)
            return []
        # (one the game is freeing this instant, its +0 word zeroed while it is still in its owner's list, as an
        # area is left: taken as last seen, or the change of area below would find no match for it, 2026-12-24)
        current = {i.index: self._seen[i.index] if i.index in self._seen and _being_freed(self._seen[i.index], i) else i
                   for i in items}
        if self._s_sold:
            self._s_sold, self._quiet_until = False, now + GONE_WAIT + 2 * CHECK_INTERVAL
        clock, money = _read(data.game_time), self._purchases.purse  # (in a shop, the money its purchases were told by)
        if money is None:
            money = _read(getattr(data, "money", None))
        place = (_read(data.region), _read(getattr(data, "party_position", None)))
        if clock is not None and self._clock is not None:
            rested = clock > self._clock and place == self._place and None not in place
            if clock < self._clock or (clock - self._clock > CLOCK_JUMP and not rested):
                self.reset()              # (the clock gone back, or on further than play takes it: a game loaded)
        if place[0] != self._region:
            self._region, self._stay = place[0], self._stay + 1
        self._look_at_members(data, now)
        gone = [index for index, was in self._seen.items() if not _still(was, current)]
        if self._bulk is None and len(gone) >= MOST_GONE and 2 * len(gone) > len(self._seen):
            self._bulk = (dict(self._seen), now)  # (most renumbered at once: an area change, or a load)
            self._seen, self._bulk_last = {}, None
            self._missing.clear()
        spent = self._purchases.take_spent()
        gain = money - self._money + spent if money is not None and self._money is not None else 0
        if gain > 0:
            self._gains.append((now, gain))
        bought = spent > 0 or money is not None and self._money is not None and money < self._money
        self._clock, self._money, self._place = clock, money, place
        looted, self._looted = self._looted, set()
        if self._bulk is not None:
            return self._settle(data, current, now, settings)
        if not self._started:             # the first look, or after a reset
            self._seen, self._started = current, True
            return []
        arrivals = [i for n, i in current.items() if n not in self._seen]
        gifts = [i for i in arrivals if (i.index, i.member, _same(i.record)) not in looted]
        out = []
        if bought:
            for item in gifts:
                self._taken_up(data, item)
        elif gifts:
            out = self._received_items(data, current, gifts, now, talking)
        if gain > 0:
            out += self._late_sale(current, gain, now, data)
        for i in arrivals:
            self._arrived.setdefault(_same(i.record), []).append(now)
            if i.type in BROKEN:
                self._broke_at[i.member] = now
        # (what happened as an item went: within the wait it took to count as gone)
        recent = lambda at: at is not None and now - at <= GONE_WAIT + CHECK_INTERVAL
        self._gains = [(at, gain) for at, gain in self._gains if recent(at)]
        gains = {gain for _, gain in self._gains}
        broke = {m for m, at in self._broke_at.items() if recent(at)}
        self._arrived = {k: kept for k, ats in self._arrived.items()
                         if (kept := [at for at in ats if now - at <= ARRIVED_KEEP])}
        # (the items as last seen, and those still inside GONE_WAIT: by number, owner and kind,
        # so that a number another item has taken since doesn't hide the one that had it)
        watched = {_ident(was): was for was in self._seen.values()}
        for key, (was, _) in self._missing.items():
            watched.setdefault(key, was)
        for key, was in watched.items():
            if _still(was, current):
                self._missing.pop(key, None)
                continue
            since = self._missing.setdefault(key, (was, now))[1]
            if now - since < GONE_WAIT:
                continue
            del self._missing[key]
            if changed_in_place(was, current):
                continue              # (made another item where it was: the Loader's starting gear)
            if left_party(data, was):
                self._left_behind(was, stands=False)
                continue
            try:
                record = data.item_record(was.index)
            except Exception:
                record = b""
            if outside(was, record):
                out += self._sale(was, gains, now, data)
                if was.index not in current and not gains & sale_prices(was.record, was.kind, data):
                    # (dropped, or held on the pointer: no gift if it comes back)
                    self._left_behind(was, stands=True, in_shop=bool(_read(lambda: sell.shop_open(data))))
                continue              # (not lost: and it leaves any arrival for a copy that was, Codex's review of #959)
            if self._handed_over(was, since):
                continue              # (handed over: the same item with another member, a new number, come
                # as or after this one went; its own pickup before it went is no hand-over, Codex's #883)
            out += self._sale(was, gains, now, data)
            out += self._gone(data, was, current, now, settings, bool(gains & sale_prices(was.record, was.kind, data)), was.member in broke,
                              record)
        self._seen = current              # (what the next look compares with; the rest wait in _missing)
        return out

    def _look_at_members(self, data, now: float) -> None:
        """Who is in the party, and since when (those of the first look have always been there)."""
        here = {(m, data.creature_name(m)) for m in range(game_mod.PARTY_SIZE) if _read(lambda: data.in_party(m))}
        since = now if self._started else float("-inf")
        self._members = {who: self._members.get(who, since) for who in here}

    def _left_behind(self, was: ItemSeen, stands: bool, in_shop: bool = False) -> None:
        self._put_down.setdefault(_same(was.record), []).append(PutDown(was, self._region, self._stay, stands, in_shop))

    def _taken_up(self, data, item: ItemSeen) -> bool:
        """ITEM is one the party had put down (each stands for one return). A like item still lying where it was
        left is another (Codex's #1871), as is one left in another area."""
        left = self._put_down.get(_same(item.record), [])
        for down in sorted(left, key=lambda d: d.was.index != item.index):
            if down.stands:
                if down.stay == self._stay:
                    if down.was.index != item.index and lies_outside(data, down.was):
                        continue
                elif down.region != self._region:
                    continue
            left.remove(down)
            return True
        return False

    def _received_items(self, data, current: Dict[int, ItemSeen], arrivals: List[ItemSeen], now: float,
                        talking: bool) -> List[str]:
        # Match a returning item or a hand-over with its earlier copy even
        # under a new number. Leave the loss watch's arrival records alone.
        # (gone also when another item has its number already)
        gone = {_ident(was): was for was in [w for w, _ in self._missing.values()] +
                [i for n, i in self._seen.items() if n not in current or _same(current[n].record) != _same(i.record)]}
        missing: Dict[Tuple[int, ...], List[ItemSeen]] = {}
        for was in gone.values():
            missing.setdefault(_same(was.record), []).append(was)
        out = []
        for item in arrivals:
            key = _same(item.record)
            back = next((was for was in sorted(missing.get(key, []), key=lambda w: w.index != item.index)
                         if was.index == item.index or not lies_outside(data, was)), None)
            if back is not None:
                missing[key].remove(back)
                continue
            if self._taken_up(data, item):
                continue
            # (someone who joins during a talk brings their own things)
            if now - self._members.get((item.member, item.owner), now) <= JOINED_KEEP:
                continue
            if not talking and item.record[:2] != HAY_GEM:
                continue
            if item.type in BROKEN or item.type in SPELL_MADE:
                continue
            out.append(f"{item.owner} receives {item.label}")
        return out

    def _handed_over(self, was: ItemSeen, since: float) -> bool:
        """An arrival of the same item, as or after WAS went (since), taken up by it: each arrival stands
        for one hand-over, so two copies gone and one come back leave one reported (Codex's #956)."""
        ats = self._arrived.get(_same(was.record), [])
        here = [at for at in ats if at >= since]
        if not here:
            return False
        ats.remove(min(here))
        return True

    def _settle(self, data, current: Dict[int, ItemSeen], now: float, settings: Optional[dict]) -> List[str]:
        """While most of the items are under new numbers: once the new set holds still, the old
        matched with it (BULK_MATCH: an area change, the unmatched reported; else a load)."""
        before, since = self._bulk
        numbers = frozenset(current)
        settled = bool(current) and numbers == self._bulk_last
        self._bulk_last = numbers
        if not settled:
            if now - since > BULK_WAIT:
                self.reset()              # (no settling: a load, or a game left)
            return []
        self._bulk = self._bulk_last = None
        self._seen, self._started = current, True
        before = {index: was for index, was in before.items() if not left_party(data, was)}
        unmatched = renumbered(before, current)
        if len(before) - len(unmatched) < BULK_MATCH * len(before):
            self._put_down.clear()
            return []                     # (another set of items: a game loaded)
        out: List[str] = []
        for was in unmatched:
            if ordinary_loss(was, b"", False, False):
                continue
            fate = "no item like it was found after the change of area, which gives every item a new number"
            out += self._report(data, was, None, fate, current, now, settings)
        return out

    def _report(self, data, was: ItemSeen, record: Optional[bytes], fate: str, current: Dict[int, ItemSeen], now: float,
                settings: Optional[dict]) -> List[str]:
        where = f"{was.owner}'s {was.slot}" if was.slot else f"{was.owner}'s pack"
        text = item_report(was, record, fate, current, data, now, settings, list(self.dice), list(self.talk))
        try:
            from . import gamereports
            path = gamereports.write_crash_report(text, time.time(), self.folder or gamereports.CRASH_DIR, "item")
            saved = f"An item report is saved in {path}."
        except OSError as e:
            path = f"(could not be saved: {e})"
            saved = f"The Loader couldn't save an item report: {e}."
        self.reports.append(path)
        return [f"{was.label} is gone from {where}: {fate}. {saved}"]

    def _gone(self, data, was: ItemSeen, current: Dict[int, ItemSeen], now: float,
              settings: Optional[dict], sold: bool = False, broke: bool = False,
              record: Optional[bytes] = None) -> List[str]:
        if record is None:
            try:
                record = data.item_record(was.index)
            except Exception:
                record = b""
        if ordinary_loss(was, record, sold, broke):
            return []
        return self._report(data, was, record, describe_fate(was, record), current, now, settings)


ITEM_VALUE = 0x06  # an item's price, in its record (npcitems.ITEM_VALUE)
# The game frees an item (A0:1CD6h, then 1A0A:0A3Ah) by zeroing the word at its +0 and linking it
# into the free list (+4); its type, name and the rest stay as they were. It does so for Detonate's
# blast and acid, the last arrow or charge, a spell's weapon ending, the scripts' TAKE (5Ch, to
# no one) and DROP (2Fh: the item becomes a thing on the map), and new characters' gear
ITEM_ID = 0x00


def freed(was: ItemSeen, record: bytes) -> bool:
    """The item's record freed since it was seen: its +0 word zeroed (the rest may be unchanged)."""
    return len(record) >= game_mod.ITEM_SIZE and not struct.unpack_from("<H", record, ITEM_ID)[0] \
        and bool(struct.unpack_from("<H", was.record, ITEM_ID)[0])


def _being_freed(was: ItemSeen, now: ItemSeen) -> bool:
    """The same member's same item, freed (its +0 word zeroed) but not yet out of their list."""
    return now.member == was.member and freed(was, now.record) and _same(now.record)[1:] == _same(was.record)[1:]


def sale_prices(record: bytes, kind: bytes = b"", data=None) -> set:
    """What the party's money goes up by when a shop buys the item: its price (the game's), or
    60% of it (the CHA rule's: prices.sell_price), at the rate of the merchant DATA's game has in the shop
    (sell.merchant_pays), times its count where its KIND is one that comes in stacks."""
    from . import prices
    if len(record) < ITEM_VALUE + 2:
        return set()
    value = struct.unpack_from("<H", record, ITEM_VALUE)[0]
    paid = {value, prices.sell_price(value)} - {0}
    if data is not None:
        paid = _read(lambda: {sell.merchant_pays(data, n) for n in paid}) or paid
    if len(kind) > restrict.TYPE_KIND_FLAGS and kind[restrict.TYPE_KIND_FLAGS] & sell.STACKS:
        paid = {n * struct.unpack_from("<H", record, sell.COUNT)[0] for n in paid}
    return paid


def _same(record: bytes) -> Tuple[int, ...]:
    """What tells an item from another whatever its number, owner and place: its picture, type,
    name and plus (the rest of its record the game may change as the item moves)."""
    if len(record) < game_mod.ITEM_SIZE:
        return ()
    return (struct.unpack_from("<H", record, 0)[0], struct.unpack_from("<H", record, game_mod.ITEM_TYPE)[0],
            struct.unpack_from("<H", record, game_mod.ITEM_NAME)[0], record[game_mod.ITEM_PLUS])


def _key(i: ItemSeen) -> Tuple:
    """An item as an area change leaves it: who has it, where, and what it is."""
    return (i.member, i.record[game_mod.ITEM_SLOT] if len(i.record) > game_mod.ITEM_SLOT else None, _same(i.record))


def _ident(i: ItemSeen) -> Tuple:
    return (i.index, i.member, _same(i.record))


def _still(was: ItemSeen, current: Dict[int, ItemSeen]) -> bool:
    """The item still there under its number (not another item that number now names)."""
    now = current.get(was.index)
    return now is not None and now.member == was.member and _same(now.record) == _same(was.record)


def changed_in_place(was: ItemSeen, current: Dict[int, ItemSeen]) -> bool:
    """The item's record made into another item where it was: its number still the same member's,
    the record not freed. The Loader's starting gear does this (a new character's bone long sword
    made the bow its weapon spec asks for, a kit's weapon or shield for the game's): the item wasn't
    lost (an item report once said "the game freed it and reused the number")."""
    now = current.get(was.index)
    return now is not None and now.member == was.member and bool(struct.unpack_from("<H", now.record, ITEM_ID)[0])


def renumbered(before: Dict[int, ItemSeen], after: Dict[int, ItemSeen]) -> List[ItemSeen]:
    """The items of BEFORE with no match in AFTER, item for item, by who has them, where and what
    they are (then by who and what, for one moved within its owner's places)."""
    left = collections.Counter(_key(i) for i in after.values())
    loose = collections.Counter((i.member, _same(i.record)) for i in after.values())
    unmatched = []
    for was in sorted(before.values(), key=lambda i: i.index):
        if left[_key(was)] > 0:
            left[_key(was)] -= 1
            loose[(was.member, _same(was.record))] -= 1
        else:
            unmatched.append(was)
    out = []
    for was in unmatched:
        k = (was.member, _same(was.record))
        if loose[k] > 0:
            loose[k] -= 1
        else:
            out.append(was)
    return out


def _read(get) -> Optional[int]:
    try:
        return get() if get is not None else None
    except Exception:
        return None


def left_party(data, was: ItemSeen) -> bool:
    """The item's owner dropped from the party since, with all they had: their slot empty, or another's now."""
    return not data.in_party(was.member) or data.creature_name(was.member) != was.owner


def outside(was: ItemSeen, record: bytes) -> bool:
    """The item's record still the item, out of the party's hands (not freed, not another item)."""
    if len(record) < game_mod.ITEM_SIZE or freed(was, record):
        return False
    typ, name = struct.unpack_from("<HH", record, game_mod.ITEM_TYPE)[0], \
        struct.unpack_from("<H", record, game_mod.ITEM_NAME)[0]
    return record == was.record or (typ == was.type and name == struct.unpack_from("<H", was.record, game_mod.ITEM_NAME)[0])


def lies_outside(data, was: ItemSeen) -> bool:
    """The item is out of the party's hands now, under the number it had."""
    try:
        return outside(was, data.item_record(was.index))
    except Exception:
        return False


def ordinary_loss(was: ItemSeen, record: bytes, sold: bool, broke: bool) -> Optional[str]:
    """Why the item's going is nothing to report, or None (a report is written)."""
    if outside(was, record):
        return "it is outside the party (dropped, put away, given or stolen)"
    if was.type in USED_UP:
        return "used up (a wand's last charge too), or taken for a quest"
    if was.type in SPELL_MADE:
        return "a spell made it, and the spell is over"
    if broke:
        return "it broke (a Broken Weapon in its place)"
    if was.type in BROKEN:
        return "a broken weapon, no loss (Kurzak takes one when he sells another: kurzakweapons.py)"
    if sold:
        return "sold (the party's money went up)"
    return None


def describe_fate(was: ItemSeen, record: bytes) -> str:
    """What the item's record says now, in a few words."""
    if len(record) < game_mod.ITEM_SIZE:
        return "its record could not be read"
    if freed(was, record):
        return ("the game deleted it. It was destroyed (by Detonate's blast or acid), or a script took it or "
                "dropped it on the ground. The dice log and the dialogue below show which")
    if record == was.record:
        return "the item still exists outside the party, as it was (dropped, sold, given or stolen)"
    typ, = struct.unpack_from("<H", record, game_mod.ITEM_TYPE)
    name, = struct.unpack_from("<H", record, game_mod.ITEM_NAME)
    was_name, = struct.unpack_from("<H", was.record, game_mod.ITEM_NAME)
    if typ == was.type and name == was_name:
        return "the item still exists outside the party, its record changed (see the bytes below)"
    if not any(record):
        return "its record is empty, because the game deleted it (destroyed, used up or discarded)"
    return "its record now holds another item, because the game deleted this one and used its number again"


def item_report(was: ItemSeen, record: Optional[bytes], fate: str, current: Dict[int, ItemSeen], data,
                now: float, settings: Optional[dict], dice: List[str], talk: List[str]) -> str:
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time()))
    where = f"{was.owner}'s {was.slot} slot" if was.slot else f"{was.owner}'s pack (not worn)"
    number = f"item {was.index}" if record is not None else f"item {was.index} before the change of area"
    lines = [f"Obsidian Edition item report, {stamp}", "",
             f"{was.label} ({number}, type {was.type}) is gone from {where}.",
             f"What its record says now: {fate}.", ""]
    lines += _state_lines(data)
    lines += ["", "The item's record when last seen:", "  " + was.record.hex(" "),
              "The record at that number now:    ",
              "  " + ("(not looked at: the change of area gave every item a new number)" if record is None
                      else record.hex(" ") if record else "(unreadable)"),
              "Its type's record:", "  " + was.kind.hex(" ")]
    mine = [i for i in current.values() if i.member == was.member]
    lines += ["", f"{was.owner}'s items now:"] + (_item_lines(mine) or ["  (none)"])
    lines += ["", "The party's items now:"] + (_item_lines(list(current.values())) or ["  (none)"])
    if settings is not None:
        try:
            from . import launch
            lines += ["", "Switches (as set on the Options tab, else the default):"]
            lines += [f"  {key}: {value!r}" for key, value in sorted(launch.effective_switches(settings).items())]
        except Exception:
            pass
    lines += ["", "The dice log's last lines:", "\n".join(dice) or "(empty)",
              "", "The dialogue's last lines:", "\n".join(talk) or "(empty)", ""]
    return "\n".join(lines)


def _state_lines(data) -> List[str]:
    out = []
    for label, get in (("Game time", lambda: game_mod.game_time(data.game_time()) if data.game_time() is not None else None),
                       ("Region", lambda: f"{data.region()} (RGN{data.region():02X}.GFF)"),
                       ("In a fight", lambda: "yes" if data.in_combat() else "no"),
                       ("Whose turn", lambda: data.combatant_name(data.whose_turn()) if data.in_combat() and data.whose_turn() is not None else None)):
        try:
            value = get()
        except Exception:
            value = None
        if value is not None:
            out.append(f"{label}: {value}")
    return out


def _item_lines(items: List[ItemSeen]) -> List[str]:
    return [f"  {i.owner}: {i.label} (item {i.index}, {i.slot if i.slot else 'carried'})"
            for i in sorted(items, key=lambda i: (i.member, i.slot is None, i.index))]
